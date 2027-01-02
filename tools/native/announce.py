"""Tells the Discord channel about a released version: its patch notes, a picture and both downloads.

    python tools/native/announce.py [demo-12]           shows what would be posted, and posts nothing
    python tools/native/announce.py [demo-12] --send    posts it. Needs the webhook's address in WEBHOOK

Without a name it takes the newest release. The notes are those of the release itself, from "## New" to the link under
them. GitHub runs this with --send (.github/workflows/announce.yml), since only GitHub knows the address. The address is
never printed: whoever has it can write in the channel."""
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
REPO = 'https://api.github.com/repos/AhmedAwadRit/night-shift/releases/'
PAGE = 'https://ahmedawadrit.github.io/night-shift/'
AGENT = 'NightShiftNews (https://github.com/AhmedAwadRit/night-shift, 1)'
# Out of site/pictures. One that shows what is new; a night in the shop if there is none.
PICTURES = {'demo-12': 'notes', 'demo-13': 'start'}
ORANGE = 0xE86A32


def release(tag):
    ask = urllib.request.Request(REPO + (f'tags/{tag}' if tag else 'latest'), headers={'User-Agent': AGENT})
    if os.environ.get('GH_TOKEN'):
        ask.add_header('Authorization', 'Bearer ' + os.environ['GH_TOKEN'])
    return json.load(urllib.request.urlopen(ask, timeout=30))


def message(r):
    """What Discord is sent, and the picture that goes with it."""
    found = re.search(r'^## (New.*?)\n(.*?)(?=^\*\*What it needs|\Z)', r['body'].replace('\r', ''), re.S | re.M)
    if not found:
        sys.exit(f'{r["tag_name"]} has no part that begins with "## New", so there are no patch notes to post')
    notes = f'### {found[1].strip()}\n{found[2].strip()}'
    if len(notes) > 4000:
        notes = notes[:3800].rsplit('\n', 1)[0] + f'\n\n[The rest of it]({r["html_url"]})'
    downloads = []
    for a in r['assets']:
        name = 'Windows' if 'Windows' in a['name'] else 'Mac' if 'Mac' in a['name'] else a['name']
        downloads.append({'name': name, 'inline': True,
                          'value': f'[Download]({a["browser_download_url"]}), {round(a["size"] / 1e6)} MB'})
    downloads.sort(key=lambda d: d['name'] != 'Windows')
    picture = ROOT / 'site/pictures' / (PICTURES.get(r['tag_name'], 'night') + '.webp')
    return {
        'content': f'**Night Shift {r["tag_name"].replace("-", " ")}** is out.',
        'allowed_mentions': {'parse': []},
        'embeds': [{
            'title': r['name'], 'url': r['html_url'], 'color': ORANGE, 'description': notes,
            'fields': downloads + [{'name': 'First time?', 'inline': False,
                                    'value': f'[How to start it, and the keys]({PAGE}#start). '
                                             'Games saved in an earlier demo go on in this one.'}],
            'image': {'url': 'attachment://' + picture.name},
        }],
    }, picture


def post(address, what, picture):
    edge = 'night-shift-' + os.urandom(12).hex()
    body = (f'--{edge}\r\nContent-Disposition: form-data; name="payload_json"\r\nContent-Type: application/json\r\n\r\n'
            f'{json.dumps(what)}\r\n--{edge}\r\nContent-Disposition: form-data; name="files[0]"; '
            f'filename="{picture.name}"\r\nContent-Type: image/webp\r\n\r\n').encode() \
        + picture.read_bytes() + f'\r\n--{edge}--\r\n'.encode()
    ask = urllib.request.Request(address + '?wait=true', body, {
        'User-Agent': AGENT, 'Content-Type': f'multipart/form-data; boundary={edge}'})
    return json.load(urllib.request.urlopen(ask, timeout=60))


def send(what, picture):
    address = os.environ.get('WEBHOOK', '').strip().split('?')[0].rstrip('/')
    if not address:
        sys.exit('no webhook address was given')
    if not re.fullmatch(r'https://(\w+\.)?discord(app)?\.com/api/(v\d+/)?webhooks/\d+/[\w-]+', address):
        sys.exit('what was given is not the address of a Discord webhook')
    for _ in range(4):
        try:
            return post(address, what, picture)
        except urllib.error.HTTPError as e:
            said = e.read().decode('utf-8', 'replace')
            try:
                said = json.loads(said)
            except ValueError:
                said = {'message': said[:200]}
            if e.code == 429:
                time.sleep(min(30, float(said.get('retry_after', 5)) + 0.5))
            elif said.get('code') == 220001 and 'thread_name' not in what:
                # The channel is a forum: everything posted there needs a heading.
                what['thread_name'] = what['embeds'][0]['title']
            else:
                sys.exit(f'Discord said no: {e.code}, {said.get("message")} {json.dumps(said.get("errors", ""))}')
    sys.exit('Discord kept asking to wait')


def main():
    names = [a for a in sys.argv[1:] if not a.startswith('-')]
    what, picture = message(release(names[0] if names else None))
    if '--send' not in sys.argv:
        print(json.dumps(what, indent=2, ensure_ascii=False), '\n', picture, picture.stat().st_size)
        return
    got = send(what, picture)
    e = got['embeds'][0]
    print('posted:', e['title'], '|', len(e['description']), 'letters |', [f['name'] for f in e['fields']],
          '| picture', e.get('image', {}).get('width'), 'wide | message', got['id'])


if __name__ == '__main__':
    main()
