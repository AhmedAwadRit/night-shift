"""Small real noises that many sounds are put together from."""
import numpy as np

from shelf import clip
from snd import *

_bits = {}


def bits(k, dur, count, a=0.0, b=None, lo=150):
    """The liveliest stretches of a long recording, each beginning where something begins."""
    key = (k, dur, count, a, b, lo)
    if key in _bits:
        clip(k)  # so that it is written down as used here too
        return _bits[key]
    x = hp(clip(k, a, b), lo)
    e = follow(x, 0.006)
    w = n(dur)
    c = np.cumsum(np.concatenate([[0], e ** 2]))
    power = (c[w:] - c[:-w]) / w
    rise = np.maximum(0, e[n(0.012):] - e[:-n(0.012)])[:len(power)]
    score = np.sqrt(power[:len(rise)]) + 2.5 * rise
    out = []
    while len(out) < count and score.max() > 0:
        i = int(score.argmax())
        out.append(i)
        score[max(0, i - int(w * 0.8)):i + int(w * 0.8)] = 0
    _bits[key] = [fade(x[max(0, i - n(0.004)):i + w], 0.003, dur * 0.35) for i in out]
    return _bits[key]


def bit(ks, dur, i, lo=150, count=12, r=1.0):
    """One such stretch, a different one each time, from any of several recordings."""
    k = ks[i % len(ks)]
    k, a, b = k if isinstance(k, tuple) else (k, 0.0, None)
    x = bits(k, dur, count, a, b, lo)
    y = level(x[(i // len(ks)) % len(x)], 0)
    return speed(y, r) if r != 1.0 else y


# Real things meeting real surfaces: recording, start, end.
WOOD = [(406271, 0, 0.16), (406272, 0, 0.16), (406273, 0, 0.14), (406275, 0, 0.16), (406276, 0, 0.16), (406277, 0, 0.18), (406278, 0, 0.16)]
SET = [(422649, 0.415, 0.6), (422649, 0.485, 0.66), (422649, 0.285, 0.42)]
GLASS = [(353105, 0.235, 0.38), (32912, 1.935, 2.1), (272022, 0.178, 0.34)]
CUP = [(272022, 0.178, 0.34), (272022, 0.055, 0.15)]
HEAVY = [(215473, 0.05, 0.42), (215472, 2.42, 2.9), (215473, 4.64, 4.95), (215472, 6.8, 7.4), (215476, 5.37, 5.82), (215473, 7.82, 8.12)]

CANS = [398981, 398984, 405646, 405647]
JARS = [(416285, 1.2, 3.0), (419471, 0.3, 11.8), (416288, 0.1, 1.2)]
WIRE = [(78967, 0.4, 10.8)]
CLOTH = [(208689, 2.0, 5.1), (208689, 5.2, 8.7), (208689, 9.3, 10.9), (208689, 11.0, 15.3)]


def knock(table, i, r=1.0, hi=8000, lo=60, d=0.0):
    """One thing meeting another."""
    k, a, b = table[i % len(table)]
    x = hp(clip(k, a, b, 0.0008, 0.07), lo)
    x = speed(x, r) if r != 1.0 else x
    return level(lp(x, hi, 1), d)


def chatter(ks, i, count, secs, lo=700, dur=0.09, r=1.0, dying=6.0):
    """Tins or bottles touching as whatever holds them is moved."""
    g = rng(3000 + i)
    at = np.sort(g.uniform(0, secs, count))
    return mix(*[(bit(ks, dur, i * 5 + j, lo, r=r * g.uniform(0.9, 1.12)), a, -dying * a / max(secs, 0.01) + g.uniform(-7, 0)) for j, a in enumerate(at)])


def small_speaker(x, lo=380, hi=3400, drive=2.0):
    """Out of something cheap in a plastic case."""
    x = bp(level(x, 0), lo, hi, 2)
    x = peak(peak(x, 1100, 1.4, 5), 2600, 2.2, 6)
    return soft(level(x, 0), drive)


def patch(ks, secs, over, seed=0, lo=0.0, hi=1.0):
    """A long unbroken bed out of stretches of one recording, put in a new order."""
    out = np.zeros(0)
    r = rng(seed)
    order = []
    while len(out) < n(secs) + n(over):
        if not order:
            order = list(r.permutation(len(ks)))
        p = ks[order.pop()]
        if not len(out):
            out = p.copy()
            continue
        o = min(n(over), len(p) // 2, len(out) // 2)
        w = np.sin(np.linspace(0, np.pi / 2, o))
        out[-o:] = out[-o:] * w[::-1] + p[:o] * w
        out = np.concatenate([out, p[o:]])
    return loop(out, secs, over)


def slices(x, secs, step):
    k, s = n(secs), n(step)
    return [x[a:a + k] for a in range(0, len(x) - k, s)]
