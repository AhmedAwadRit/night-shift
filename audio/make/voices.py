"""Every syllable anybody in the shop can say, spoken by the original code.

    python audio/make/voices.py <scratch folder>
    python audio/make/voices.py --pack               only the bank, from audio/out/voices

A line of talk is put together from these while the game runs, with the browser version's own
rules for pitch, pace and mood, so anybody can say anything and still sound like themselves.
All of them are in voices.bank, named moth/0, moth/1 and so on; the rows of `voices.json` say
in the same order what each one is."""
import json
import math
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')).replace('\\', '/')
sys.path.insert(0, f'{ROOT}/audio/lib')
import bank  # noqa: E402
from shelf import save_json, write  # noqa: E402

SR = 44100
OUT = f'{ROOT}/audio/out/voices'
# Silence in front of every syllable, so that the game can start one early and still have it
# fall exactly where it should (throats.gd).
LEAD = 0.06
# middle pitch, spread, seconds a syllable takes: the original's table
THROAT = {'person': (150, 9, 0.105), 'moth': (392, 4, 0.09), 'reservoir': (300, 5, 0.105), 'beetroot': (440, 4, 0.085), 'pigeons': (310, 3, 0.15), 'frost': (990, 4, 0.13), 'statue': (82, 2, 0.19), 'fossil': (62, 2, 0.21), 'signal': (233, 0, 0.095)}
VOWELS = {'person': 'aeiouy', 'moth': 'aeiouy', 'reservoir': 'aaa', 'beetroot': 'aeiouy', 'pigeons': 'aaa', 'frost': 'a', 'statue': 'aouy', 'fossil': 'aeouy', 'signal': 'aeiouy'}
NOTES = [0, 3, 5, 7, 10, 12, 15]
STEP = 3
LENS = (0.92, 1.42)


def frac(a, i):
    v = math.sin(a * 12.9898 + i * 78.233) * 43758.5453
    return v - math.floor(v)


def zones(sp):
    if sp == 'signal':
        return NOTES
    half = THROAT[sp][1] / 2
    lo, hi = -half - 5.5, half + 10.8
    k = math.ceil((hi - lo) / STEP)
    a = (lo + hi) / 2 - (k - 1) * STEP / 2
    return [round(a + i * STEP, 2) for i in range(k)]


def pack():
    cuts = json.load(open(f'{OUT}/cuts.json', encoding='utf-8'))
    quiet = np.zeros(round(LEAD * SR), np.int16)
    fresh = {}
    for sp, rows in cuts.items():
        x = sf.read(f'{OUT}/{sp}.wav', dtype='int16')[0]
        fresh.update({f'{sp}/{i}': (np.concatenate([quiet, x[a:a + n]]), False) for i, (a, n) in enumerate(rows)})
    bank.update(f'{ROOT}/native/assets/audio/voices.bank', bank.take_in(fresh), list(fresh))


def folk():
    """Three more are made out of the ordinary person's."""
    subprocess.run([sys.executable, f'{ROOT}/audio/make/folk.py'], check=True)


def main():
    if sys.argv[1:] == ['--pack']:
        pack()
        return folk()
    scratch = sys.argv[1].rstrip('/\\').replace('\\', '/')
    calm = [k / 7 for k in range(1, 60000) if frac(k / 7 + 1, 0) < 0.14]  # a signal's note comes from here; the rest do not mind
    jobs, plan = [], {}
    n = 0
    for sp, (f, _, pace) in THROAT.items():
        rows = []
        for mood in ('plain', 'upset') if sp == 'beetroot' else ('plain',):
            for z in zones(sp):
                for vi, v in enumerate(VOWELS[sp]):
                    for li, l in enumerate(LENS):
                        rows.append({'v': v, 'vi': vi, 'z': z, 'l': li, 'mood': mood, 'f': f * 2 ** (z / 12), 'len': pace * l, 'seed': calm[n % len(calm)]})
                        n += 1
        if sp not in ('statue', 'fossil'):
            rows += [{'v': 's', 'f': 1, 'len': 1, 'seed': 1}] * 4
        rows += [{'v': 't', 'f': 1, 'len': 1, 'seed': 1}] * 4
        if sp == 'signal':
            rows += [{'v': 'end', 'f': 1, 'len': 1, 'seed': 1}] * 3
        plan[sp] = rows
        slot = max(0.3, pace * LENS[1] * (2.6 if sp == 'frost' else 1.4) + 0.15)
        jobs.append({'id': f'bank/{sp}', 'kind': 'bank', 'sp': sp, 'slot': slot, 'secs': slot * len(rows), 'list': [{k: r[k] for k in ('v', 'f', 'len', 'seed', 'mood') if k in r} for r in rows]})
    jf = f'{scratch}/jobs_bank.json'
    json.dump(jobs, open(jf, 'w'))
    r = subprocess.run(['node', f'{ROOT}/audio/browser/render.mjs', jf, f'{scratch}/orig', scratch, '5234'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    print(r.stdout.strip()[-300:], r.stderr[-400:])
    book, cuts = {}, {}
    for j in jobs:
        sp = j['sp']
        x, _ = sf.read(f'{scratch}/orig/{j["id"]}.wav', dtype='float32')
        x = x.mean(1)
        parts, marks, cut, at = [], [], [], 0
        peak = np.abs(x).max()
        for i, row in enumerate(plan[sp]):
            a = round((i * j['slot'] + 0.004) * SR)
            y = x[a:round((i + 1) * j['slot'] * SR)]
            big = np.nonzero(np.abs(y) > peak * 0.0012)[0]
            y = y[max(0, big[0] - 24):big[-1] + 60].copy()
            lead = min(200, len(y) // 8)
            y[-lead:] *= np.linspace(1, 0, lead)
            y[:12] *= np.linspace(0, 1, 12)
            parts.append(y)
            marks.append([row['v'] if row['v'] in ('s', 't', 'end') else row['vi'], row.get('z', 0), row.get('l', 0), 1 if row.get('mood') == 'upset' else 0])
            cut.append([at, len(y)])
            at += len(y)
        y = np.concatenate(parts)
        g = 10 ** (-1.5 / 20) / np.abs(y).max()
        write(f'{OUT}/{sp}.wav', y * g)
        cuts[sp] = cut
        book[sp] = {'db': round(-20 * math.log10(g), 2), 'syllables': marks, 'vowels': VOWELS[sp], 'lens': LENS}
        print(f'{sp:10s} {len(marks):4d} syllables {len(y) / SR:6.1f}s  gain {20 * math.log10(g):5.1f} dB  shortest {min(n for _, n in cut) / SR * 1000:.0f} ms, longest {max(n for _, n in cut) / SR * 1000:.0f} ms')
    save_json(f'{OUT}/cuts.json', cuts)
    pack()
    save_json(f'{ROOT}/native/audio/data/voices.json', book)
    folk()


main()
