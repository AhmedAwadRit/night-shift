"""The six radio tunes and the four quiet ones, played by the original code, one player at a time.

    python audio/make/music.py <scratch folder> [song or scene ...]
    python audio/make/music.py --pack                only the banks, from audio/out/music

Every part of a tune is the same length and starts at the same moment, so the game can play
them together and bring players in and out. A file is the whole tune and the rest after it:
start the next one when it ends and the timing is right."""
import json
import os
import shutil
import subprocess
import sys

import numpy as np
import soundfile as sf

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')).replace('\\', '/')
sys.path.insert(0, f'{ROOT}/audio/lib')
import bank  # noqa: E402

OUT = f'{ROOT}/audio/out/music'
BANKS = f'{ROOT}/native/assets/audio/music'
TABLE = f'{ROOT}/native/audio/data/music.json'
SR = 44100
HEAD = 1.48  # the first note falls at 1.5 s; players are up to 6 ms early
REST = 2.4
SHOP = {  # beats a minute, eighths in a bar, bars in the A and in the B part
    'bayFour': None, 'lampWorks': None, 'reservoir': None, 'allotments': None, 'twentyTwo': None, 'coldStores': None}
PARTS = ['bass', 'comp', 'lead', 'under', 'fills', 'drums', 'warm', 'tamb', 'hurry']
TOGETHER = ['bass', 'comp', 'lead', 'under', 'fills', 'drums']
# What reception does to a tune once it is familiar. Numbers are the original's.
ODD = {
    'keys': ({'lead': 'organ', 'comp': 'keys'}, {'lead': ['lead'], 'under': ['under'], 'comp': ['comp']}),
    'whistle': ({'lead': 'whistle'}, {'lead': ['lead'], 'under': ['under']}),
    'slow': ({'speed': 0.86, 'shift': -2}, {'all': TOGETHER, 'warm': ['warm'], 'tamb': ['tamb'], 'hurry': ['hurry']}),
    'box': ({'lead': 'celesta', 'comp': 'vibes', 'speed': 0.93, 'drums': 0.5}, {'all': TOGETHER, 'warm': ['warm'], 'tamb': ['tamb'], 'hurry': ['hurry']}),
}
SCENES = {
    'title': ('bayFour', {'groove': 'still', 'lead': 'celesta', 'comp': 'vibes', 'drums': 0, 'pad': 1, 'speed': 0.6, 'form': 'AB'}, {'pad': ['pad'], 'ground': ['bass', 'comp'], 'tune': ['lead', 'under', 'fills']}),
    'dawn': ('allotments', {'groove': 'still', 'lead': 'nylon', 'comp': 'nylon', 'drums': 0, 'pad': 0.7, 'speed': 0.68}, {'all': None}),
    'day_allotments': ('allotments', {'drums': 0.8, 'speed': 0.95}, {'all': None}),
    'day_lampWorks': ('lampWorks', {'drums': 0.8, 'speed': 0.95}, {'all': None}),
    'day_twentyTwo': ('twentyTwo', {'drums': 0.8, 'speed': 0.95}, {'all': None}),
    'ending': ('bayFour', {'groove': 'slow', 'lead': 'vibes', 'comp': 'keys', 'drums': 0.45, 'pad': 1.1, 'speed': 0.6}, {'all': None}),
    # The only one the browser version did not have: the tune of the title, as somebody would whistle
    # it behind a mop. The radio finds it when a certain listener is in the shop.
    'own': ('bayFour', {'groove': 'still', 'lead': 'whistle', 'comp': 'nylon', 'drums': 0, 'pad': 0.45, 'speed': 0.6, 'form': 'AB'}, {'all': None}),
}


def tunes(facts):
    out = {}
    for k, s in facts['songs'].items():
        out[k] = (s['bpm'], s['bar'], len(s['A']), len(s['B']))
    return out


def length(t, speed=1.0, form='AABA'):
    bpm, bar, a, b = t
    return sum({'A': a, 'B': b}[p] for p in form) * bar * 30 / (bpm * speed)


def ogg(path, x, q):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with sf.SoundFile(path, 'w', SR, x.shape[1], format='OGG', subtype='VORBIS', compression_level=1 - q) as f:
        for i in range(0, len(x), 65536):
            f.write(x[i:i + 65536])


def pack(tune, entry):
    """One bank for each tune: bass, comp, keys_lead, slow_all and so on."""
    names = [('' if how == 'plain' else how + '_') + p for how, d in entry['sets'].items() for p in d['parts']]
    # The shop's radio moves on to another tune; a scene keeps its own.
    bank.update(f'{BANKS}/{tune}.bank', bank.take_in({n: (f'{OUT}/{tune}/{n}.ogg', tune in SCENES) for n in names}), names)


def db(v):
    return 20 * np.log10(max(float(v), 1e-12))


def main():
    if sys.argv[1:] == ['--pack']:
        for tune, entry in json.load(open(TABLE, encoding='utf-8')).items():
            pack(tune, entry)
        return
    scratch = sys.argv[1].rstrip('/\\').replace('\\', '/')
    facts = json.load(open(f'{scratch}/orig/facts.json', encoding='utf-8'))
    T = tunes(facts)
    want = sys.argv[2:] or [*SHOP, *SCENES]
    log = {}
    lp = TABLE
    if os.path.exists(lp):
        log = json.load(open(lp, encoding='utf-8'))
    for w in want:
        jobs = []
        if w in SHOP:
            sets = [('', {}, {p: [p] for p in PARTS}), *((f'{k}_', s, parts) for k, (s, parts) in ODD.items())]
            song = w
        else:
            song, s, parts = SCENES[w]
            sets = [('', s, parts)]
        for pre, s, parts in sets:
            secs = length(T[song], s.get('speed', 1), s.get('form', 'AABA')) + REST
            for name, ps in [*parts.items(), ('CHECK', None)]:
                if name == 'CHECK' and (len(parts) == 1 or pre in ('keys_', 'whistle_')):
                    continue
                j = {'id': f'music/{w}/{pre}{name}', 'kind': 'band', 'set': {'songs': [song], 'tinny': 0.92, 'level': 0.62, **s}, 'secs': HEAD + secs + 0.1, 'seed': 5, '_secs': secs, 'room': w in SCENES}
                if w not in SHOP:
                    j['warm'] = j['hurry'] = 0
                if ps:
                    j['parts'] = ps
                jobs.append(j)
        jf = f'{scratch}/jobs_music_{w}.json'
        json.dump(jobs, open(jf, 'w'))
        r = subprocess.run(['node', f'{ROOT}/audio/browser/render.mjs', jf, f'{scratch}/orig', scratch, '5232'], capture_output=True, text=True, encoding='utf-8', errors='replace')
        print(w, r.stdout.strip().splitlines()[-1:] or r.stderr[-400:], flush=True)
        entry = {'song': song, 'bpm': T[song][0], 'bar': T[song][1], 'sets': {}}
        sums, check = {}, {}
        for j in jobs:
            name = j['id'].split('/')[-1]
            x, sr = sf.read(f"{scratch}/orig/{j['id']}.wav", dtype='float32')
            assert sr == SR
            a = round(HEAD * SR)
            n = round(j['_secs'] * SR)
            x = x[a:a + n].copy()
            f = round(0.06 * SR)
            x[-f:] *= np.linspace(1, 0, f, dtype='float32')[:, None]
            head, tail = '', name
            if '_' in name:
                head, tail = name.split('_', 1)
            if tail == 'CHECK':
                check[head] = x
                continue
            sums[head] = sums.get(head, 0) + x
            q = 0.2 if tail in ('tamb', 'hurry', 'drums') else 0.3
            if w in SCENES:
                q = 0.4
            # One level for all of it: the loudest whole band stays under full scale by itself.
            y = x * 0.7
            if np.abs(y).max() < 1e-5:
                print(f'  {name:16s} has nothing to play in this tune', flush=True)
                continue
            p = f'{OUT}/{w}/{name}.ogg'
            ogg(p, y, q)
            back, _ = sf.read(p, dtype='float32')
            e = entry['sets'].setdefault(head or 'plain', {'secs': round(n / SR, 4), 'parts': []})
            e['parts'].append(tail)
            print(f'  {name:16s} peak {db(np.abs(y).max()):6.1f} rms {db(np.sqrt((y ** 2).mean())):6.1f} end {db(np.abs(x[-f - 2205:-f]).max()):6.1f}  {os.path.getsize(p) / 1024:6.0f} KB  samples off {len(back) - len(y)}', flush=True)
        for h, c in check.items():
            d = c - sums[h]
            print(f'  {h or "plain"}: parts against the whole band {db(np.abs(d).max()):.1f} dB, whole band peak {db(np.abs(c).max() * 0.7):.1f}', flush=True)
        pack(w, entry)
        log[w] = entry
        shutil.rmtree(f'{scratch}/orig/music/{w}', ignore_errors=True)
        os.makedirs(os.path.dirname(lp), exist_ok=True)
        with open(lp, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(log, f, indent=1)
            f.write('\n')


main()
