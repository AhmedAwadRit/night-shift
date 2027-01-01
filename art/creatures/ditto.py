"""Ditto. Not decided yet. Tonight it is an apron, because there was one behind the counter.

It has most of it: the bib, the pocket, the tag. What it has not got yet: strings know which way is down,
and these do not. A hem goes all the way round, and this one is still some squares short, and they are
in the air nearby. The piping set off from both ends and did not meet. And a lining is not the floor of
the shop; but it looked at the floor for a while, and there it is.

Nobody is in it. Nobody says anything about that."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, along, both, chain, hose, soft, unit  # noqa: E402
from frost import Two  # noqa: E402

CLOTH = 0
MATERIALS = ('cut_two_emit',)
SLOTS = (('', True),)
STAND = {'still': {}}
LOOKS = (1,)

HEM, WAIST, BIB, STRAP = .345, .960, 1.335, 1.520
ROUND = math.radians(116)                                                          # the skirt goes this far to either side
LONG = .245                                                                        # of one radian of it, laid flat
WIDE = 2 * ROUND * LONG
CELL = 6 / 128                                                                     # what it is made of: squares, as long as it is thinking
GAP = math.radians(64)                                                             # where it does not close
BITS = 9


def skirt_at(a, v):
    """a: how far round to its left, from the front. v: 0 at the hem, 1 at the waist."""
    a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float))
    w = (1 - v) ** .8
    x = (.172 + .118 * w) * np.sin(a)
    y = -(.128 + .098 * w) * np.cos(a)
    fold = .020 * w * np.sin(a * 5.3 + .8) + .012 * w * np.sin(a * 9.1 + 2)
    k = 1 + fold / .2
    return np.stack([x * k, y * k, HEM + (WAIST - HEM) * v + (.030 * np.sin(a * 2 + 1.1) + .022 * np.sin(a * 5 + .3)) * (1 - v)], -1)


def bib_at(s, v):
    """s: -1..1 across, v: 0 at the waist, 1 at the top."""
    s, v = np.broadcast_arrays(np.asarray(s, float), np.asarray(v, float))
    h = .196 - .070 * soft(v * 1.25)
    a = s * h / .175
    return np.stack([.175 * np.sin(a), -.128 + .175 * (1 - np.cos(a)) - .030 * np.sin(math.pi * v) - .010 * v, WAIST - .012 + (BIB - WAIST + .012) * v - .012 * v * s * s], -1)


ROUND_W = {'skirt_r': -78, 'skirt_f': 0, 'skirt_l': 78}


def hung(a, v):
    """The waist goes with the hips; below that each side has a mind of its own."""
    d = math.degrees(a)
    f = {n: max(0., 1 - abs(np.clip(d, -78, 78) - c) / 78) for n, c in ROUND_W.items()}
    low, lower = float(soft((.96 - v) / .40)), float(soft((.52 - v) / .40))
    o = {'hips': 1 - low}
    for n, x in f.items():
        o[f'{n}_1'] = x * low * (1 - lower)
        o[f'{n}_2'] = x * low * lower
    return {b: x for b, x in o.items() if x > 1e-4}


UP = chain(['hips', 'chest', 'neck'], [WAIST, WAIST + .15, BIB - .06])
KNOT = V(.012, .158, WAIST - .004)
TAIL = {s: [KNOT, V(.255 * k, .215, 1.270), V(.190 * k, .225, 1.620), V(.275 * k, .195, 1.765)] for s, k in (('l', 1), ('r', -1))}
TIE = chain([f'arm_{1}', 'arm_2', 'arm_3'], [.0, .48, .92])


def squares():
    """The ones that are still missing: where each belongs in the hem, and where it is instead."""
    g = np.random.default_rng(6)
    o = []
    for i in range(BITS):
        a = math.radians((-62, -30, 6, 34, 52, 63, 74, 88, 20)[i])
        v = (.035, .075, .03, .06, .11, .20, .05, .09, .0)[i]
        at = skirt_at(a, v)
        d = unit(V(at[0], at[1] * 1.3, 0))
        o.append((a, v, at, at + d * g.uniform(.05, .13) + V(0, 0, -g.uniform(.03, .15)), d))
    return o


def build(seed=6):
    fl = Flesh(128, seed)
    # ---- skirt and bib
    a, v = np.meshgrid(np.linspace(-ROUND, ROUND, 41), np.linspace(0, 1, 15))
    H = WAIST - HEM
    both(fl, skirt_at(a, v), lambda u, z: hung(u / LONG, z / H), a * LONG, v * H, .004, what=0)
    s, v = np.meshgrid(np.linspace(-1, 1, 11), np.linspace(0, 1, 11))
    both(fl, bib_at(s, v), lambda u, z: UP(WAIST + z), s * .172, v * (BIB - WAIST), .004, what=1)
    # the pocket, on the wrong side; what is in it is not a pen
    a, v = np.meshgrid(np.radians(np.linspace(-10, 42, 9)), np.linspace(.50, .78, 6))
    P = skirt_at(a, v)
    n = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
    both(fl, P + n * (.012 + .012 * np.sin(np.linspace(0, math.pi, 9)) * v)[..., None], lambda u, z: hung(u / LONG, z / H), a * LONG, v * H, .003, what=2)
    # the tag
    s, v = np.meshgrid(np.linspace(-.78, -.06, 4), np.linspace(.60, .80, 3))
    both(fl, bib_at(s, v) + V(0, -.014, 0), lambda u, z: UP(WAIST + z), (s + .42) * .172, v * (BIB - WAIST), .003, what=3)
    # ---- piping. It set off from either end.
    w = {'hips': 1}
    for k, stop, off in ((-1, 50, [V(.050, -.016, -.052), V(.118, -.030, -.060), V(.150, -.030, .010), V(.128, -.018, .050)]), (1, 80, [V(.020, -.050, -.020), V(.050, -.120, .018), V(.062, -.170, .078)])):
        A = np.radians(np.linspace(116 * k, stop, 22 if k < 0 else 7))
        hem = [(t, .012) for t in A]
        side = [(A[0], q) for q in np.linspace(.98, .06, 8)]
        path = side + hem
        P = np.array([skirt_at(t, q) for t, q in path])
        L = [hung(t, q) for t, q in path]
        P = np.concatenate([P, P[-1] + along([V(0, 0, 0), *off], np.linspace(.18, 1, 8))])
        L += [L[-1]] * 8
        hose(fl, P, [.0125] * (len(P) - 1) + [.008], lambda t, L=L, P=P: _at(L, P, t), 'pipe', 5)
    for k in (-1, 1):
        P = np.array([bib_at(k, q) for q in np.linspace(.0, 1, 7)])
        hose(fl, P, .0115, lambda t: UP(WAIST + t * (BIB - WAIST)), 'pipe', 5)
    hose(fl, [bib_at(q, 1) for q in np.linspace(-1, 1, 6)], .0125, {'neck': 1}, 'pipe', 5)
    # ---- the band, the strap round a neck
    hose(fl, [skirt_at(t, 1.0) * (1.03, 1.03, 1) for t in np.radians(np.linspace(-116, 116, 19))] + [KNOT], [.018] * 19 + [.014], w, 'band', 6, flat=1.5, root=True)
    hose(fl, [skirt_at(math.radians(-116), 1.0) * (1.03, 1.03, 1), KNOT], [.018, .014], w, 'band', 6, flat=1.5)
    c = [bib_at(-1, 1) + V(.006, 0, -.03), V(-.140, -.060, 1.420), V(-.118, .060, 1.500), V(0, .118, STRAP), V(.118, .060, 1.500), V(.140, -.060, 1.420), bib_at(1, 1) + V(-.006, 0, -.03)]
    hose(fl, along(c, np.linspace(0, 1, 19)), .0150, _strap, 'strap', 5, flat=1.3)
    # ---- the bow, and the two long ends. Up is down.
    hose(fl, [KNOT + V(-.030, .004, 0), KNOT + V(.030, .010, 0)], [.024, .026], w, 'knot', 7, root=True)
    for s, k in (('l', 1), ('r', -1)):
        loop = along([KNOT, KNOT + V(.110 * k, .030, .030), KNOT + V(.190 * k, .052, .130), KNOT + V(.150 * k, .060, .210), KNOT + V(.065 * k, .046, .130), KNOT + V(0, .012, .010)], np.linspace(0, 1, 15))
        hose(fl, loop, .0145, {f'bow_{s}': 1}, 'tie', 5, flat=1.5)
        T = along(TAIL[s], np.linspace(0, 1, 17))
        hose(fl, T, [.0145] * 15 + [.0165, .0175], lambda t, s=s: {b.replace('arm', f'arm_{s}'): x for b, x in TIE(t).items()}, 'tie', 5, flat=1.5)
    # ---- some of it has been looking at the mop
    for i, d in enumerate((-96, -84, -71, -58, -45)):
        p = skirt_at(math.radians(d), .02)
        o = unit(V(p[0], p[1], 0))
        q = .13 + .05 * math.sin(i * 2.3)
        hose(fl, [p + V(0, 0, .02), p + o * .014 - V(0, 0, .4 * q), p + o * (.010 + .012 * math.sin(i * 1.7)) - V(0, 0, q)], [.0150, .0175, .0140], hung(math.radians(d), 0), 'mop', 5)
    # ---- and the squares that are still to come
    for i, (_, _, home, at, d) in enumerate(squares()):
        x = unit(np.cross(V(0, 0, 1), d))
        h = CELL * (.62 if i % 3 else .5)
        q = np.array([[at - x * h - V(0, 0, h), at + x * h - V(0, 0, h)], [at - x * h + V(0, 0, h), at + x * h + V(0, 0, h)]])
        both(fl, q if np.cross(x, V(0, 0, 1)) @ d > 0 else q[:, ::-1], lambda u, z, i=i: {f'bit_{i}': 1}, np.array([[-h, h]] * 2), np.array([[-h] * 2, [h] * 2]), .004, what=4, bit=i)
    return fl


def _at(L, P, t):
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return L[int(np.abs(d / d[-1] - t).argmin())]


def _strap(t):
    k = float(soft((.5 - abs(t - .5)) / .42))
    return {'neck': 1 - k, 'head': k} if 0 < k < 1 else {'head' if k else 'neck': 1}


def bones():
    b = {'hips': (None, (0, 0, .90), (0, 0, 1.00)), 'chest': ('hips', (0, -.05, 1.00), (0, -.10, 1.17)), 'neck': ('chest', (0, -.10, 1.17), (0, -.13, BIB)), 'head': ('neck', (0, -.10, BIB), (0, .10, STRAP)), 'hold': (None, (0, -.44, .85), (0, -.44, .95))}
    for n, d in ROUND_W.items():
        t = math.radians(d)
        b |= {f'{n}_1': ('hips', skirt_at(t, .96), skirt_at(t, .50)), f'{n}_2': (f'{n}_1', skirt_at(t, .50), skirt_at(t, 0))}
    for s, k in (('l', 1), ('r', -1)):
        T = TAIL[s]
        b |= {f'arm_{s}_1': ('hips', T[0], T[1]), f'arm_{s}_2': (f'arm_{s}_1', T[1], T[2]), f'arm_{s}_3': (f'arm_{s}_2', T[2], T[3]), f'bow_{s}': ('hips', KNOT, KNOT + V(.17 * k, .05, .17))}
    for i, (_, _, home, at, d) in enumerate(squares()):
        b[f'bit_{i}'] = ('hips', at, at + V(0, 0, .06))
    return b


RIG = Two(bones())

# ---------------------------------------------------------------- paint
ORANGE = ('#54160c', '#86260f', '#b83c1a', '#e2562c', '#f27444', '#ff9e70')
PIPE = ('#3a1210', '#641e14', '#93301a', '#c04c22')
TILE = ('#0e2a28', '#17433e', '#24605a', '#3a8478', '#6cb4a2')
GROUT = '#0b1c1c'
YARN = ('#6a7270', '#9aa49c', '#c8cebe', '#eceedc', '#ffffff')
PAPER = ('#8a8b84', '#c4c2b0', '#e6e3d0', '#fbf9ee')


def paint(fl, rays=40, look=1):
    from coat import Coat, dice, noise
    c = Coat(fl, rays)
    P, z, s, t = c.p, c.z, c.s, c.t
    X, Y = c.place()
    n, big = noise(P, .030, 1), noise(P, .20, 2)
    air = c.open - .55
    F, B, what = c.of('front'), c.of('back'), c.note('what')
    u = np.where(B, -s, s)                                                           # one way round for both faces
    a = u * ROUND                                                                    # of the skirt
    ix, iy = np.floor((u + 1) / 2 * WIDE / CELL), np.floor(t * (WAIST - HEM) / CELL)
    sk, bb, po, tag, bit = [what == i for i in range(5)]
    # ---- cloth: the clerk's orange, in the clerk's folds
    pleat = np.sin(a * 5.3 + .8) * .5 + np.sin(a * 9.1 + 2) * .3
    v = 2.75 + 1.8 * air + (big - .5) * .7 + (n - .5) * .6 + pleat * np.where(sk, 1 - t, 0) * 1.1
    weave = ((X // 2 + Y // 2) % 2) * .22
    out = (F & ~tag) | (B & bit)
    c.lay(ORANGE, v + weave, out, .5).shine(.40, out)
    c.lay(ORANGE, v - 1.0, F & sk & (np.abs(t - .955) < .012), .4)
    c.lay(ORANGE, v + .5 - 1.6 * ((np.abs(s) > .90) | (t < .09) | (np.abs(t - .90) < .05)), F & po, .5)
    # it is squares as long as it is thinking: near the hem each has its own idea of orange
    own = dice(ix * 31 + iy * 7, 5)
    near = np.clip(1 - t / .42, 0, 1)
    c.lay(ORANGE, v + (own - .5) * 3.2 * near, F & sk & (own * near > .30), .3).shine(.42, F & sk & (own * near > .30))
    # ---- the lining is the floor, as far as it could make that out
    gx, gz = (P[..., 0] * .8 + P[..., 1] * .6) / .155, (P[..., 2] + .12 * P[..., 0]) / .155
    check = (np.floor(gx) + np.floor(gz)) % 2
    L = (B & (sk | bb)) | (F & bit & (c.note('bit') % 3 == 1))
    c.lay(TILE, 1.5 + 1.3 * check + 1.4 * air + (n - .5) * .7, L, .5).shine(.44, L)
    seam = (np.abs(gx % 1 - .5) > .46) | (np.abs(gz % 1 - .5) > .46)
    c.flat(GROUT, L & seam).shine(.2, L & seam)
    c.lay(('#3a8478', '#a8e0cc', '#ecfff4'), 1.2 + n, L & (check > 0) & (np.abs((gx % 1) - (gz % 1)) < .09), .4)         # wet, even
    # and where it forgets which side is which, it comes through
    th = F & sk & (dice(ix * 13 + iy * 57, 9) > .90 + .10 * np.clip(t * 1.6, 0, 1))
    c.lay(TILE, 2.6 + (n - .5), th, .5).shine(.46, th)
    # a pocket lined with night
    q = B & (po | tag)
    c.lay(('#0a1020', '#141e38', '#24345c'), 1.0 + n, q, .4).shine(.3, q)
    # ---- the tag says what tags say when you have only seen one from far away
    q = F & tag
    c.lay(PAPER, 2.3 + (n - .5), q, .4).shine(.62, q)
    c.flat('#2c3a44', q & ((np.abs(np.abs(s + .14 * t) - .30) < .15) & (np.abs(t - .52) < .26)))
    c.flat('#c0481c', q & (t > .90))
    # ---- what goes round it
    q = c.of('pipe')
    c.lay(PIPE, 1.7 + 1.4 * air + (n - .5) + .8 * c.n[..., 2], q, .4).shine(.34, q)
    q = c.of('band', 'strap', 'tie', 'knot')
    c.lay(ORANGE, 2.7 + 1.7 * air + (n - .5) + .5 * c.n[..., 2], q, .5).shine(.46, q)
    q = c.of('tie')
    c.lay(ORANGE, 4.4 + (n - .5), q & (t > .955), .4).shine(.5, q & (t > .955))
    q = c.of('mop')
    c.lay(YARN, 1.9 + 1.5 * air + 1.1 * np.sin((t * 9 + s * 1.5) * math.tau / 2) * .6 + (n - .5), q, .4).shine(.36, q)
    c.lay(ORANGE, 3, q & (t < .22 + .2 * (n - .5)), .6)
    # ---- what is not there yet
    gone = dice(ix * 17 + iy * 101, 3) < np.clip(1 - t / .26, 0, 1) ** 1.1 * .62
    gone &= iy < 7
    mouth = np.abs(a - GAP - .05 * np.sin(iy * 1.9)) < .27 * np.clip(1 - t / .66, 0, 1) ** .7
    c.clear((~((F | B) & sk & (gone | mouth))).astype(float), F | B)
    return c


import ditto_acts as acts  # noqa: E402

acts.RIG = RIG
acts.HOME = [home - at for _, _, home, at, _ in squares()]
ACTIONS = acts.ACTIONS

if __name__ == '__main__':
    import show
    show.main('ditto', *sys.argv[1:])
