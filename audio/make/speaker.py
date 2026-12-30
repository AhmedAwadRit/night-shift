"""The radio's little speaker, for Godot.

    python audio/make/speaker.py

The browser version sent `tin` of the band through a small speaker (high-pass 190 Hz, +4 dB at
1500 Hz, low-pass 4600 Hz) and the rest past it. Godot can not split a bus in two, but four of
its shelf filters in a row can be made to do the same. This finds the settings and writes
native/audio/data/speaker.json: for each amount of tin a gain, and [hz, gain, resonance] of two
low and two high shelves."""
import json
import os

import numpy as np
from scipy.optimize import least_squares

SR = 44100
F = np.geomspace(45, 15000, 120)
Z = np.exp(-2j * np.pi * F / SR)
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'native', 'audio', 'data', 'speaker.json')


def db(v):
    return 20 * np.log10(np.abs(v) + 1e-9)


def ev(b, a):
    return (b[0] + b[1] * Z + b[2] * Z * Z) / (a[0] + a[1] * Z + a[2] * Z * Z)


def browser(kind, f, q, g=0):
    """WebAudio's own filters. It takes the Q of a low or high pass in dB."""
    A = 10 ** (g / 40)
    w = 2 * np.pi * f / SR
    c = np.cos(w)
    al = np.sin(w) / (2 * q) if kind == 'peak' else np.sin(w) / (2 * 10 ** (q / 20))
    if kind == 'high':
        return ev([(1 + c) / 2, -(1 + c), (1 + c) / 2], [1 + al, -2 * c, 1 - al])
    if kind == 'low':
        return ev([(1 - c) / 2, 1 - c, (1 - c) / 2], [1 + al, -2 * c, 1 - al])
    return ev([1 + al * A, -2 * c, 1 - al * A], [1 + al / A, -2 * c, 1 - al / A])


def godot(kind, f, A, res):
    """AudioEffectLowShelfFilter and AudioEffectHighShelfFilter, checked against the engine."""
    w = 2 * np.pi * f / SR
    c, s = np.cos(w), np.sin(w)
    be = np.sqrt(A) / np.sqrt(res)
    k = 1 if kind == 'low' else -1
    b = [A * ((A + 1) - k * (A - 1) * c + be * s), k * 2 * A * ((A - 1) - k * (A + 1) * c), A * ((A + 1) - k * (A - 1) * c - be * s)]
    a = [(A + 1) + k * (A - 1) * c + be * s, -k * 2 * ((A - 1) + k * (A + 1) * c), (A + 1) + k * (A - 1) * c - be * s]
    return ev(b, a)


def chain(p):
    g, f1, a1, r1, f2, a2, r2, f3, a3, f4, a4 = p
    return db(godot('low', 2 ** f1, 2 ** a1, 2 ** r1)) + db(godot('high', 2 ** f2, 2 ** a2, 2 ** r2)) + db(godot('low', 2 ** f3, 2 ** a3, 0.5)) + db(godot('high', 2 ** f4, 2 ** a4, 0.5)) + g


L = np.log2
LO = [-6, L(60), -5, -3, L(1500), -5, -3, L(200), -2, L(1200), -2]
HI = [8, L(600), 1, 1.5, L(14000), 1, 1.5, L(1800), 1, L(9000), 1]
speaker = browser('high', 190, 1) * browser('peak', 1500, 0.8, 4) * browser('low', 4600, 1)
out = {}
for tin in (0.1, 0.2, 0.35, 0.45, 0.92):  # dawn, title, jukebox, day, the shop's own radio
    want = db(1 - tin + tin * speaker)
    A = np.sqrt(1 - tin)
    r = min((least_squares(lambda p: chain(p) - want, [2 * tin, L(200), L(A), -0.5, L(4600), L(A), -0.5, L(a), -0.2 * tin, L(b), -0.2 * tin], bounds=(LO, HI), max_nfev=200) for a, b in ((700, 3200), (500, 2600))), key=lambda r: r.cost)
    p, e = r.x, chain(r.x) - want
    v = lambda i, res=None: [round(2 ** p[i]), round(float(2 ** p[i + 1]), 3), round(float(2 ** p[i + 2]), 3) if res is None else res]
    out[str(tin)] = {'db': round(float(p[0]), 2), 'low': [v(1), v(7, 0.5)], 'high': [v(4), v(9, 0.5)]}
    print(tin, f'off by {np.sqrt((e ** 2).mean()):.2f} dB on average, {np.abs(e).max():.2f} at worst ({F[np.abs(e).argmax()]:.0f} Hz)')
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
