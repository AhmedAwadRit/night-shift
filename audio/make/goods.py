"""Everything on sale, being picked up, put down and handed over.

Each kind of packaging has three ingredients: how it rustles or clicks in the hand (recorded),
what it sounds like landing (a struck object of the right size and stiffness), and what moves
inside it. A gesture is those three in the right order."""
import numpy as np
from shelf import clip, sound
from snd import *

_bits = {}


def bits(k, dur, count, a=0.0, b=None, lo=150):
    """The liveliest stretches of a long recording, each beginning where something begins."""
    key = (k, dur, count, a, b, lo)
    if key not in _bits:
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


def land(table, i, ms=2.0, hard=0.6, secs=0.22, wander=0.05):
    """The thing meeting the shelf: a set of dull resonances, never quite the same twice."""
    r = rng(500 + i)
    return level(modes(secs, [(f * r.uniform(1 - wander, 1 + wander), d * r.uniform(0.8, 1.2), g + r.uniform(-2, 2)) for f, d, g in table], tap(ms * r.uniform(0.8, 1.3), i, hard), i), 0)


CRINKLE = [(391128, 0.4, 3.6), 388572]
SOFTBAG = [389548, (389667, 1.0, 12.0)]
THIN = [(390175, 0.15, 1.6), (390171, 0.2, 1.3), (391500, 1.0, 9.0)]
PAPER = [(429509, 1.0, 19.0), (332112, 0.2, 2.4), (429508, 1.3, 27.0)]
CARD = [(334214, 0.1, 4.9), (364734, 0.05, 2.1), (398894, 0.2, 6.4)]
FOIL = [(337520, 0.0, 3.0), (337523, 0.1, 4.6), (337521, 2.0, 14.5)]
PILLS = [(394784, 7.5, 13.0), (236294, 0.95, 2.6), (394784, 14.5, 25.0)]
GRAIN = [(235561, 0.1, 10.2)]
ICE = [(406250, 0.15, 1.65), (406248, 0.9, 3.5)]
SLOSH = [(235625, 0.3, 7.6)]

THUD = [(118, 0.09, 0), (205, 0.07, -3), (390, 0.045, -9)]
# name: hand sounds, their weight; landing; inside, its weight
KIND = {
    'bottle': dict(hand=THIN, h=-9, dur=0.13, lo=250, land=[(172, 0.08, 0), (318, 0.05, -4), (730, 0.03, -9), (1650, 0.02, -14), (2900, 0.014, -19)], ms=2.6, hard=0.45, inside=SLOSH, w=-13, long=0.4, what='water in thin plastic'),
    'can': dict(hand=[398981, 398984, 405646], h=-17, dur=0.09, lo=900, land=[(205, 0.06, 0), (1180, 0.05, -10), (2230, 0.06, -11), (3560, 0.05, -14), (5170, 0.035, -18)], ms=0.9, hard=0.7, inside=SLOSH, w=-24, long=0.3, what='a full aluminium can'),
    'jar': dict(hand=[(416285, 1.2, 3.0), (419471, 0.3, 11.8)], h=-20, dur=0.1, lo=900, land=[(160, 0.08, -1), (420, 0.05, -6), (1870, 0.08, -13), (2960, 0.11, -14), (4720, 0.08, -18), (6900, 0.05, -23)], ms=0.8, hard=0.8, inside=SLOSH, w=-20, long=0.35, what='onions in glass, metal lid'),
    'box': dict(hand=CARD, h=-7, dur=0.13, lo=220, land=[(240, 0.06, 0), (410, 0.05, -2), (690, 0.035, -7), (1300, 0.02, -14)], ms=3.4, hard=0.6, what='a small card box'),
    'pills': dict(hand=CARD, h=-10, dur=0.12, lo=300, land=[(330, 0.045, 0), (560, 0.04, -3), (980, 0.025, -9)], ms=2.6, hard=0.6, inside=PILLS, w=-8, long=0.17, what='a box with tablets in it'),
    'packet': dict(hand=CRINKLE, h=-2, dur=0.2, lo=350, land=[(150, 0.05, -4), (300, 0.04, -7)], ms=7, hard=0.9, what='a crisp packet'),
    'paper': dict(hand=PAPER, h=-2, dur=0.24, lo=260, land=[(125, 0.07, 0), (230, 0.05, -4), (480, 0.03, -10)], ms=7, hard=0.9, what='a folded newspaper'),
    'soft': dict(hand=PAPER, h=-15, dur=0.2, lo=200, dark=1500, land=[(82, 0.06, 0), (140, 0.05, -4)], ms=12, hard=0.7, what='wool in a paper band'),
    'wrap': dict(hand=[THIN[0], THIN[1], CRINKLE[0]], h=-4, dur=0.17, lo=400, land=[(190, 0.05, -3), (370, 0.04, -5), (820, 0.025, -10)], ms=4, hard=0.7, what='a wedge of thin moulded plastic'),
    'foil': dict(hand=FOIL, h=-6, dur=0.2, lo=400, land=[(260, 0.06, 0), (470, 0.045, -4), (900, 0.03, -10)], ms=3.4, hard=0.6, what='a roll of foil in its box'),
    'salt': dict(hand=CARD, h=-13, dur=0.11, lo=300, land=[(205, 0.07, 0), (360, 0.05, -3), (700, 0.03, -10)], ms=3.4, hard=0.6, inside=GRAIN, w=-12, long=0.2, what='a card drum of salt'),
    'seeds': dict(hand=SOFTBAG, h=-8, dur=0.2, lo=300, land=[(105, 0.08, 0), (190, 0.06, -4)], ms=11, hard=0.9, inside=GRAIN, w=-9, long=0.32, r=0.62, what='seed shifting in a bag'),
    'ice': dict(hand=SOFTBAG, h=-9, dur=0.2, lo=400, land=[(110, 0.09, 0), (260, 0.06, -3), (900, 0.03, -10)], ms=8, hard=0.9, inside=ICE, w=-7, long=0.3, r=0.85, what='ice cubes in a bag'),
    'peas': dict(hand=SOFTBAG, h=-7, dur=0.2, lo=400, land=[(130, 0.07, 0), (270, 0.05, -4)], ms=9, hard=0.9, inside=ICE, w=-14, long=0.26, r=1.5, what='frozen peas in a bag'),
    'cup': dict(hand=PAPER, h=-19, dur=0.1, lo=300, land=[(310, 0.05, 0), (690, 0.04, -3), (1350, 0.022, -9), (2600, 0.012, -16)], ms=2.2, hard=0.5, inside=SLOSH, w=-20, long=0.3, what='a full paper cup'),
    'small': dict(hand=[THIN[2], CARD[0]], h=-8, dur=0.09, lo=500, land=[(520, 0.035, 0), (1150, 0.025, -3), (2400, 0.015, -8), (4200, 0.01, -13)], ms=1.4, hard=0.7, what='something light on a card'),
}


def hand(k, i, r=1.0):
    d = KIND[k]
    x = bit(d['hand'], d['dur'], i, d['lo'], r=r)
    return lp(x, d['dark'], 1) if 'dark' in d else x


def inside(k, i):
    d = KIND[k]
    if 'inside' not in d:
        return silence(0.02)
    return lp(bit(d['inside'], d['long'], i, 200, r=d.get('r', 1.0)), 9000, 1)


def rise(x, a=0.35):
    """Fingers close on it before it leaves the shelf."""
    k = max(2, int(len(x) * a))
    y = x.copy()
    y[:k] *= np.linspace(0.25, 1, k) ** 1.5
    return y


def pick(k, i):
    d = KIND[k]
    w = d.get('w', -60)
    return mix((land(d['land'], i + 40, d['ms'] * 0.7, d['hard'], 0.12), 0, -9), (rise(hand(k, i)), 0.012, d['h'] + 3), (inside(k, i), 0.05, w - 2))


def put(k, i):
    d = KIND[k]
    w = d.get('w', -60)
    r = rng(70 + i)
    a = 0.05
    return mix((fade(hand(k, i + 3), 0.01, 0.06), 0, d['h'] - 5), (land(d['land'], i, d['ms'], d['hard']), a, 0), (land(d['land'], i + 9, d['ms'] * 0.7, d['hard'], 0.14, 0.1), a + r.uniform(0.045, 0.085), r.uniform(-13, -8)), (inside(k, i + 2), a + 0.01, w))


def give(k, i):
    d = KIND[k]
    w = d.get('w', -60)
    r = rng(170 + i)
    return mix((rise(hand(k, i + 6)), 0, d['h'] + 2), (hand(k, i + 8, 1.06), r.uniform(0.1, 0.16), d['h'] - 1), (land(d['land'], i + 20, d['ms'] * 1.5, d['hard'] * 0.7, 0.12), r.uniform(0.09, 0.14), -13), (inside(k, i + 4), 0.06, w))


def _make(kind, verb, f, loud, when):
    @sound(f'{verb}_{kind}', loud=loud, takes=3, vary=(0.9, 2), limit=3, gap=0.03, when=when.format(kind), made=f'{KIND[kind]["what"][0].upper()}{KIND[kind]["what"][1:]}: handling recorded, weight from struck modes')
    def one(i):
        return f(kind, i)


for _k in KIND:
    _make(_k, 'pick', pick, -31, 'something in {} packaging is taken')
    _make(_k, 'put', put, -30, 'something in {} packaging is put down')
    _make(_k, 'give', give, -32, 'something in {} packaging changes hands')
