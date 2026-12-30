"""Puts numbers on what came out of the game, since nobody here can listen to it.

    measure.py library <all.wav>                 every sound against what the table asks for
    measure.py night <old.wav> <new.wav> [from]  the same stretch of a night, browser and native
    measure.py played <new.wav>                  a night by the rules: how loud, and what fills it
    measure.py bands <a.wav> [b.wav …]           where the energy lies, octave by octave

The recordings come from native/tests/audio/record.gd, which writes the .json they need beside
them. Loudness is LUFS (ITU-R BS.1770), of the loudest tenth of a second for short sounds."""
import json
import os
import sys

import numpy as np
import soundfile as sf

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')
sys.path.insert(0, ROOT + '/audio/lib')
import snd as S

SLIDERS = {'master': .8, 'music': .7, 'ambience': .7, 'effects': .9, 'voices': .8, 'interface': .8}
MAKE_UP = 3.9
OCTAVES = [31.5 * 2 ** k for k in range(10)]


def recorded(path):
    """What record.gd kept, with the master slider still to come."""
    x, sr = sf.read(path, dtype='float32')
    assert sr == S.SR
    side = os.path.splitext(path)[0] + '.json'
    m = json.load(open(side, encoding='utf-8')) if os.path.exists(side) else {'master': 1.0, 'marks': []}
    return x, m


def bands(x):
    x = x if x.ndim == 1 else x.mean(1)
    f, w, p = np.fft.rfftfreq(16384, 1 / S.SR), np.hanning(16384), 0
    for i in range(0, max(1, len(x) - 16384), 8192):
        y = x[i:i + 16384]
        p = p + np.abs(np.fft.rfft(y * w[:len(y)], 16384)) ** 2 / max(1, len(x) // 8192)
    # Counted so that the octaves add up to the power of the sound itself.
    p = p * 2 / (16384 * (w ** 2).sum())
    return np.array([10 * np.log10(p[(f >= c / 2 ** .5) & (f < c * 2 ** .5)].sum() + 1e-14) for c in OCTAVES])


def library(path):
    x, m = recorded(path)
    lib = json.load(open(ROOT + '/native/audio/data/sounds.json', encoding='utf-8'))
    made = json.load(open(ROOT + '/audio/made.json', encoding='utf-8'))
    marks = m['marks'] + [[None, len(x) / S.SR]]
    off = []
    for (name, a, *_), (_, b, *_) in zip(marks, marks[1:]):
        y, k = x[S.n(a):S.n(b)], lib[name]
        got = S.lufs(y) if k.get('loop') else S.loud(y, .1)
        want = made[name]['loud'] + MAKE_UP + 40 * np.log10(SLIDERS[k['bus']])
        off.append((got - want, name, got, want, k))
    d = np.array([o[0] for o in off])
    print(f'{len(d)} sounds: on average {d.mean():+.1f} dB from what was asked, spread {d.std():.1f}')
    for o in sorted(off, key=lambda o: o[0]):
        if abs(o[0] - np.median(d)) > 2.5:
            print(f'  {o[1]:20s} {o[0]:+5.1f}   got {o[2]:6.1f}  asked {o[3]:6.1f}   {o[4]["bus"]}{" loop" if o[4].get("loop") else ""}{" wide" if o[4].get("wide") else ""} vary {o[4]["vary"]}')


def night(old, new, start=0.0):
    y, m = recorded(new)
    y = y * m['master']
    x, _ = sf.read(old, dtype='float32', start=int(start * S.SR), stop=int(start * S.SR) + len(y))
    y = y[:len(x)]
    print(f'{len(x) / S.SR:.0f} s   old {S.lufs(x):.1f} LUFS, peak {S.true_peak(x):.1f}   new {S.lufs(y):.1f} LUFS, peak {S.true_peak(y):.1f}')
    w = S.n(3)
    p, q = (np.array([S.lufs(z[i:i + w]) for i in range(0, len(z) - w + 1, w)]) for z in (x, y))
    for k, what in ((10, 'quietest tenth'), (50, 'middle'), (90, 'loudest tenth')):
        print(f'  three seconds at a time, {what:15s} old {np.percentile(p, k):6.1f}   new {np.percentile(q, k):6.1f}')
    d = q - p
    print(f'  moment by moment the new is {np.median(d):+.1f} dB, and half the time within {np.percentile(np.abs(d - np.median(d)), 50):.1f} dB of that; they rise and fall together {np.corrcoef(p, q)[0, 1]:.2f}')
    a, b = bands(x), bands(y)
    print('  octave  ' + ' '.join(f'{c:6.0f}' for c in OCTAVES))
    for what, v in (('old', a), ('new', b), ('new-old', b - a)):
        print(f'  {what:8s}' + ' '.join(f'{e:6.1f}' for e in v))


def played(path):
    """A night by the rules: how loud it is from end to end, and what it is made of."""
    x, m = recorded(path)
    x = x * m['master']
    w = S.n(3)
    q = np.array([S.lufs(x[i:i + w]) for i in range(0, len(x) - w + 1, w)])
    print(f'{len(x) / S.SR:.0f} s   {S.lufs(x):.1f} LUFS, peak {S.true_peak(x):.1f}; three seconds at a time from {np.percentile(q, 10):.1f} to {np.percentile(q, 90):.1f}')
    lib = json.load(open(ROOT + '/native/audio/data/sounds.json', encoding='utf-8'))
    made = json.load(open(ROOT + '/audio/made.json', encoding='utf-8'))
    # Marks with five fields come from Players: name, when, where, dB, bus.
    begun = [k for k in m['marks'] if len(k) == 5 and k[0] in lib and not lib[k[0]].get('loop')]
    weight, times = {}, {}
    for name, *_ in begun:
        d = made[name]
        times[name] = times.get(name, 0) + 1
        loud = d['loud'] + 40 * np.log10(SLIDERS[lib[name]['bus']])
        weight[name] = weight.get(name, 0) + 10 ** (loud / 10) * min(d['secs'], 0.4)
    total = sum(weight.values())
    print(f'  {len(begun)} sounds started, {len(begun) / len(x) * S.SR * 60:.0f} a minute, {len(times)} different ones. What weighs most:')
    print('  ' + ', '.join(f'{n} {times[n]}× {100 * v / total:.0f} %' for n, v in sorted(weight.items(), key=lambda e: -e[1])[:14]))
    print('  most often: ' + ', '.join(f'{n} {k}' for n, k in sorted(times.items(), key=lambda e: -e[1])[:14]))


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    if a[0] == 'library':
        library(a[1])
    elif a[0] == 'night':
        night(a[1], a[2], float(a[3]) if len(a) > 3 else 0.0)
    elif a[0] == 'played':
        played(a[1])
    elif a[0] == 'bands':
        print(f"{'':26s}" + ' '.join(f'{c:6.0f}' for c in OCTAVES) + '    LUFS')
        for p in a[1:]:
            x, _ = sf.read(p, dtype='float32')
            print(f'{os.path.basename(p)[-26:]:26s}' + ' '.join(f'{e:6.1f}' for e in bands(x)) + f'  {S.lufs(x):6.1f}')
