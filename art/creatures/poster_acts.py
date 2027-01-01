"""How Anyone moves. Paper: what the feet do gets to the top a moment later. It never walks square on, it
goes edge first as a sheet in the wind does, and it stops with its front to you, in case you have seen them."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
import gait as G  # noqa: E402
from flesh import V, soft  # noqa: E402
from motion import Act, lean, mul, nod, twist  # noqa: E402

RIG = None                              # given by poster.py
STEP = .25
US = 54                                 # how far round to its left the one behind the counter is
STRIPS = range(7)


def sheet(a, bow=(0, 0, 0, 0), turn=US, side=0, curl=0, l=0, r=0, ripple=0, hz=.5, by=(0, 0, 0)):
    """The sheet: how far each of its four parts bows, how far round it stands, how far its two edges
    come forward (l, r, both: curl), and the little wave that is always going up it."""
    f = lambda x: np.asarray(x, float) + 0 * a.t
    bow = [x + y for x, y in zip(bow, (0, 3, 4, 6))]                                  # it always hangs forwards a little, from its staple
    w = lambda k: f(ripple) * np.sin(math.tau * (round(hz * a.T) / a.T * a.t - .17 * k))
    a.move('hips', G.full(a, by[0], -f(by[1]), by[2]))
    a.turn('hips', mul(twist(f(turn)), nod(f(bow[0])), lean(.4 * f(side))))
    for k, b in enumerate(('chest', 'neck', 'head'), 1):
        a.turn(b, mul(nod(f(bow[k]) + w(k)), lean(.2 * f(side)), twist(.6 * w(k + 1.5))))
    for s, k, x in (('l', -1, l), ('r', 1, r)):
        a.turn(f'arm_{s}_1', mul(twist(k * (f(curl) + f(x)) * .5), nod(.5 * w(1.6 + .4 * k))))
        a.turn(f'arm_{s}_2', mul(twist(k * (f(curl) + f(x)) * .7), nod(1.2 * w(2.6 + .5 * k))))
    return a


def feet(a, turn=US, l=(0, 0, 0), r=(0, 0, 0), pitch=(0, 0)):
    """Its two corners, where the sheet has put them by turning round. Each then (left, forward, up)."""
    t = np.radians(np.asarray(turn, float) + 0 * a.t)
    o = G.rest(a, 'hips')
    for s, k, d, p in (('l', 1, l, pitch[0]), ('r', -1, r, pitch[1])):
        v = G.rest(a, f'leg_{s}_3') - o
        x, y = v[0] * np.cos(t) - v[1] * np.sin(t) - v[0], v[0] * np.sin(t) + v[1] * np.cos(t) - v[1]
        G.foot(a, s, ((x + d[0]) * k, -y + d[1], d[2]), p, np.degrees(t), pole=(0, -1, .1))
    return a


def hang(a, wind=.3):
    G.dangle(a, [f'strip_{i}_1' for i in STRIPS], 2.2, .12, .80, wind)
    a.loose([[f'strip_{i}_2'] for i in STRIPS], 3.0, .16, wind)
    return a


def ref():
    if not ref.kept:
        ref.kept.append(idle())
    return ref.kept[0]


ref.kept = []


def idle():
    a = Act(RIG, 8, loop=True)
    b = a.wave(2)
    sheet(a, (1 + .4 * b, -1 + .5 * a.wave(2, .1), 2, 3), US + 1.5 * a.wave(1), .8 * a.wave(1, .2), 3 * a.wave(1, .4), ripple=2.2, hz=.5, by=(0, 0, -.010))
    feet(a)
    return hang(a).tidy()


def walk():
    a = Act(RIG, .96, loop=True)
    u = a.t / a.T
    c2 = np.cos(math.tau * 2 * (u - .08))
    A = 34 + 7 * np.sin(math.tau * (u + .05))
    late = lambda d: np.cos(math.tau * 2 * (u - d))
    sheet(a, (7 + 1.5 * c2, -5 + 3 * late(.2), -7 + 4 * late(.3), -6 + 5 * late(.4)), A, 2.5 * np.sin(math.tau * u), -7, 7 * np.sin(math.tau * (u - .2)), 7 * np.sin(math.tau * (u - .7)), by=(.008 * np.sin(math.tau * u), 0, -.040 + .014 * c2))
    down = .58
    far = 2 * STEP * down
    at, tip = {}, {}
    for j, s in enumerate('lr'):
        p = (u + .5 * j) % 1
        st, sw = np.clip(p / down, 0, 1), np.clip((p - down) / (1 - down), 0, 1)
        e = sw * sw * (3 - 2 * sw)
        off = np.clip((st - .6) / .4, 0, 1) ** 1.6
        at[s] = (0, far / 2 - np.where(p < down, st * far, far * (1 - e)), np.where(p < down, .040 * off, .040 * (1 - sw) ** 2 + .055 * np.sin(math.pi * sw ** .8)))
        tip[s] = np.where(p < down, 24 * off, 24 * (1 - 1.5 * e))
    a.notes.update(stride=2 * STEP)
    feet(a, 34, at['l'], at['r'], (tip['l'], tip['r']))
    return hang(a, .5).tidy()


def wait():
    """A draught comes in by the door. It holds its strips down, and looks who came in with it."""
    a = Act(RIG, 9, loop=True)
    b = a.wave(2)
    g = a.keys((0, 0), (3.4, 0), (3.8, 1), (4.3, .55), (4.7, .9), (5.8, .2), (6.8, 0), (9, 0))
    look = a.keys((0, 0), (4.0, 0), (4.8, 1), (6.2, 1), (7.4, 0), (9, 0))
    fl = np.sin(math.tau * 3 * a.t)
    sheet(a, (1 + .4 * b - 3 * g, -1 - 5 * g, 2 - 8 * g + 2 * g * fl, 3 - 9 * g + 4 * g * np.sin(math.tau * 3 * a.t - .9)), US - 26 * look, .8 * a.wave(1), 3 * a.wave(1, .4) - 9 * g, 6 * g * fl, ripple=2.2, hz=.5, by=(0, 0, -.010))
    feet(a)
    return hang(a, .8).tidy()


def talk():
    a = Act(RIG, 3.0, loop=True)
    k, q = a.wave(2), a.wave(3, .1)
    sheet(a, (1.5 + k, 1 + 1.5 * a.wave(2, .08), 3 + 3 * q, 5 + 4 * a.wave(3, .2)), US + 2.5 * a.wave(1), 1.2 * a.wave(1, .2), 2, 16 * np.clip(a.wave(2, .15), 0, 1), 9 * np.clip(a.wave(1, .5), 0, 1), ripple=1.5, hz=.67, by=(0, 0, -.012))
    feet(a)
    return hang(a).tidy()


def sit():
    """Folded once, along the line. What hangs, hangs over the edge."""
    a = Act(RIG, 9, loop=True)
    b = a.wave(2)
    T = 30
    sheet(a, (-5 + .4 * b, 2 + .6 * a.wave(2, .1), 6, 7), T + 2 * a.wave(1), .8 * a.wave(1, .2), 5 + 3 * a.wave(1, .4), ripple=2.2, hz=.5, by=(0, -.02, .112))
    k = .010 * a.wave(3)
    feet(a, T, (0, .150 + k, .150), (0, .150 - k, .150), (-20, -20))
    for i in STRIPS:
        a.turn(f'strip_{i}_1', nod(-64 + 3 * a.wave(1, .1 * i)))
        a.turn(f'strip_{i}_2', nod(52 + 4 * a.wave(2, .09 * i)))
    a.notes.update(down=dict(l=[0, 0], r=[0, 0]))
    return a.tidy()


# ---------------------------------------------------------------- once

def accept():
    """It bends round what it is given. Warm paper."""
    a = Act(RIG, 2.3)
    go = a.keys((0, 0), (.5, 1), (.75, 1), (1.5, .5), (2.1, 0))
    wrap = a.keys((0, 0), (.25, 0), (.62, 1), (1.6, .8), (2.2, 0))
    sheet(a, (1 + 10 * go, -1 + 20 * go, 2 + 20 * go, 3 + 12 * go), US + 16 * go, 0, 30 * wrap, 34 * go, by=(0, .02 * go, -.010 - .030 * go))
    feet(a)
    hang(a)
    return G.ends(a, ref()).mark('touch', .5)


def happy():
    """It goes out like a sail."""
    a = Act(RIG, 2.4)
    big = a.keys((0, 0), (.2, -.5), (.5, 1), (1.7, .9), (2.3, 0))
    fl = np.sin(math.tau * 3.2 * a.t)
    up = np.clip(np.sin(math.tau * 1.6 * (a.t - .3)), 0, 1) * np.clip(big, 0, 1)
    sheet(a, (1 - 3 * big, -1 - 6 * big, 2 - 9 * big + 3 * big * fl, 3 - 10 * big + 5 * big * np.sin(math.tau * 3.2 * a.t - .9)), US, 3 * np.sin(math.tau * .8 * a.t) * big, -18 * big, 12 * big * fl, -12 * big * fl, by=(0, 0, -.010 + .060 * up - .02 * np.clip(-big, 0, 1)))
    feet(a, US, (0, 0, .055 * up), (0, 0, .055 * up), (22 * up, 22 * up))
    hang(a, .6)
    return G.ends(a, ref())


def upset():
    """What a wet sheet does."""
    a = Act(RIG, 3.4)
    low = a.keys((0, 0), (1.0, 1), (2.4, 1), (3.2, 0))
    sheet(a, (1 + 5 * low, -1 + 11 * low, 2 + 22 * low, 3 + 30 * low), US, 2 * low, 16 * low, ripple=1.5, by=(0, -.01 * low, -.010 - .040 * low))
    feet(a)
    hang(a)
    return G.ends(a, ref())


def startle():
    a = Act(RIG, 1.6)
    j = a.keys((0, 0), (.09, 1), (.4, .6), (1.0, .2), (1.5, 0))
    fl = np.sin(math.tau * 6 * a.t) * np.exp(-2.2 * a.t) * soft(a.t / .08)
    sheet(a, (1 - 4 * j, -1 - 9 * j + 4 * fl, 2 - 13 * j + 9 * fl, 3 - 15 * j + 13 * np.sin(math.tau * 6 * a.t - 1) * np.exp(-2.2 * a.t) * soft(a.t / .08)), US, 0, -14 * j, 14 * fl, -14 * fl, by=(0, -.03 * j, -.010 + .05 * j * (a.t < .4)))
    feet(a)
    hang(a, .7)
    return G.ends(a, ref())


def own():
    """It folds itself over and reads what it says. It knows what it says."""
    a = Act(RIG, 6.4)
    d = a.keys((0, 0), (.5, -.08), (1.7, 1), (2.1, .94), (4.5, 1), (5.9, 0))
    read = np.sin(math.tau * .7 * (a.t - 1.8)) * soft((a.t - 1.8) / .5) * soft((4.6 - a.t) / .5)
    sheet(a, (1 + 2 * d, -1 + 26 * d, 2 + 52 * d, 3 + 58 * d + 3 * read), US - 8 * d, 0, 6 * d + 2 * read, by=(0, -.04 * np.clip(d, 0, 1), -.010 - .01 * np.clip(d, 0, 1)))
    feet(a)
    hang(a)
    return G.ends(a, ref())


ACTIONS = dict(idle=idle, walk=walk, wait=wait, talk=talk, sit=sit, accept=accept, happy=happy, upset=upset, startle=startle, own=own)
