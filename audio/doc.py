"""Writes the table of every sound into docs/native/AUDIO_DESIGN.md, from what the sounds say
about themselves. Run it after making or changing any:  python audio/doc.py"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')
PAGE = ROOT + '/docs/native/AUDIO_DESIGN.md'
OPEN, SHUT = '<!-- sounds -->', '<!-- /sounds -->'
FAMILIES = {
    'till': 'The till, money and paper', 'goods': 'Goods in the hand', 'making': 'Made by hand', 'fittings': 'Machines and fittings',
    'floor': 'The floor and feet', 'doors': 'Doors, lights and power', 'bus': 'The bus and the road',
    'world': 'Weather, street and building', 'guests': 'People standing about',
    'cues': 'What the game tells you', 'screen': 'Tickets, paper and buttons',
}
FROM = {'recorded': 'recordings', 'original': 'browser code', 'original+recorded': 'both', 'synthesised': 'computed'}


def load(p):
    return json.load(open(f'{ROOT}/{p}', encoding='utf-8'))


def main():
    made, lib, src = load('audio/made.json'), load('native/audio/data/sounds.json'), load('audio/outside/sources.json')
    out = []
    for fam, title in FAMILIES.items():
        names = sorted(n for n, d in made.items() if d['family'] == fam and n in lib)
        out += [f'### {title}', '', '| Name | Plays | Made of | From | Files | Loud |', '|---|---|---|---|---|---|']
        for n in names:
            d, k = made[n], lib[n]
            links = ' '.join(f"[{c}]({src[c]['link']})" for c in d['clips'])
            more = ' (goes round)' if k.get('loop') else ''
            size = f"{len(k['files'])} × {k['secs']:.1f} s" if len(k['files']) > 1 else f"{k['secs']:.1f} s"
            cell = lambda s: str(s).replace('|', '/').replace('\n', ' ')
            out.append(f"| `{n}` | {cell(d['when'])} | {cell(d['made'])}{'. ' + links if links else ''} | {FROM[d['from']]} | {size}{more} | {d['loud']:g} |")
        out.append('')
    count = {v: sum(1 for d in made.values() if FROM[d['from']] == v) for v in FROM.values()}
    head = [f"{len(lib)} sounds in {sum(len(k['files']) for k in lib.values())} takes: {count['recordings']} from recordings alone, {count['browser code']} from the browser version's code alone, {count['both']} from both, {count['computed']} computed. {len(src)} outside recordings, every one CC0: titles, makers and checksums in `audio/outside/sources.json`. The numbers in the table lead to them.", '']
    text = open(PAGE, encoding='utf-8').read()
    a, b = text.index(OPEN) + len(OPEN), text.index(SHUT)
    with open(PAGE, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text[:a] + '\n' + '\n'.join(head + out) + text[b:])
    print(head[0])


if __name__ == '__main__':
    main()
