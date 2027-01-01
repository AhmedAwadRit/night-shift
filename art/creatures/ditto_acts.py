"""How Ditto moves. As you do, a little later. The cloth is pushed from inside by knees that are not there;
whatever it does it does twice, because it was not sure whether that was the whole of it."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
import gait as G  # noqa: E402
from flesh import V, soft, unit  # noqa: E402
from motion import Act, lean, mul, nod, turn, twist  # noqa: E402

RIG = None                              # given by ditto.py
US = 60                                 # how far round to its left you are
BITS = range(9)


def cloth(a, hips=0, chest=0, neck=0, head=0, side=0, face=US, look=0, tip=0, by=(0, 0, 0), knee=(0, 0), shin=(0, 0), out=0, pull=0):
    """The apron. knee, shin: how far the skirt goes forward on its left and right, above and below.
    out: how wide it stands. pull: 1 and every square is home in the hem."""
    f = lambda x: np.asarray(x, float) + 0 * a.t
    a.move('hips', G.full(a, by[0], -f(by[1]), by[2]))
    a.turn('hips', mul(twist(f(face)), nod(f(hips)), lean(.5 * f(side))))
    a.turn('chest', mul(nod(f(chest)), lean(.5 * f(side)), twist(.4 * f(look))))
    a.turn('neck', mul(nod(f(neck)), twist(.6 * f(look)), lean(f(tip))))
    a.turn('head', nod(f(head)))
    b = lambda q, p=0: 1.6 * np.sin(math.tau * (round(.34 * a.T) * a.t / a.T - p)) * q
    kl, kr = f(knee[0]), f(knee[1])
    sl, sr = f(shin[0]), f(shin[1])
    o = f(out)
    a.turn('skirt_f_1', mul(nod(-.5 * (kl + kr) - o * .5 + b(1)), twist(.10 * (kr - kl))))
    a.turn('skirt_f_2', nod(-.5 * (sl + sr) + b(1.2, .2)))
    a.turn('skirt_l_1', mul(nod(-.62 * kl), lean(-o - b(1, .35))))
    a.turn('skirt_l_2', mul(nod(-.62 * sl), lean(-b(1.3, .5))))
    a.turn('skirt_r_1', mul(nod(-.62 * kr), lean(o + b(1, .1))))
    a.turn('skirt_r_2', mul(nod(-.62 * sr), lean(b(1.3, .3))))
    p = np.clip(f(pull), 0, 1)
    for i in BITS:
        n = 1 + i % 3
        t = lambda q: math.tau * (n * a.t / a.T * (1 if a.loop else .5) + .137 * i + q)
        d = HOME[i] * p[:, None] + (1 - p)[:, None] * np.stack([.020 * np.sin(t(0)), .018 * np.sin(t(.3)), .030 * np.sin(t(.15))], -1)
        a.move(f'bit_{i}', d)
        a.turn(f'bit_{i}', mul(twist((1 - p) * 22 * np.sin(t(.2))), lean((1 - p) * 26 * np.sin(t(.4)))))
    return a


HOME = []                               # given by ditto.py: how far each loose square is from its place in the hem


def strings(a, wave=1.0, l=(0, 0, 0), r=(0, 0, 0), fall=0, reach=0):
    """The two long ends. They stand up in the air like weed. l, r: where their last bend goes, from where
    it is at rest (out, forward, up). fall: 1 and they hang as strings hang. reach: 1, they are hands."""
    R, T = a.carried('hips')
    f = lambda x: np.asarray(x, float) + 0 * a.t
    fall = f(fall)
    for s, k, d in (('l', 1, l), ('r', -1, r)):
        n = lambda c, p: np.sin(math.tau * (c * (1 if a.loop else .5) * a.t / a.T + p + .23 * (k < 0)))
        w = f(wave) * (1 - fall)
        o = np.stack([(f(d[0]) + .035 * n(2, 0) * w) * k, -f(d[1]) + .030 * n(1, .3) * w, f(d[2]) + .020 * n(2, .2) * w], -1)
        at = G.rest(a, f'arm_{s}_3') + o
        down = V(.120 * k, .205, .260)
        at = at * (1 - fall)[:, None] + down * fall[:, None] + np.stack([.10 * k * np.sin(math.pi * fall), .10 * np.sin(math.pi * fall), 0 * fall], -1)
        a.reach(f'arm_{s}_1', f'arm_{s}_2', np.einsum('fij,fj->fi', R, at) + T, V(k, .35, .1))
        a.turn(f'arm_{s}_3', lean(-k * 16 * n(2, .45) * w))
        a.turn(f'bow_{s}', mul(lean(-k * (4 * n(2, .1) * w - 96 * fall)), nod(4 * n(1, .6) * w)))
    return a


def ref():
    if not ref.kept:
        ref.kept.append(idle())
    return ref.kept[0]


ref.kept = []


def idle():
    a = Act(RIG, 9, loop=True)
    b = a.wave(2)
    cloth(a, 1 + .6 * b, 1 + 1.0 * a.wave(2, .08), 2 + 1.2 * a.wave(2, .16), 2, 1.2 * a.wave(1), US + 1.5 * a.wave(1, .3), 4 * a.wave(1, .2), 2 * a.wave(1, .5), (.006 * a.wave(1), 0, .004 * b), (2, 2), (2, 2), 1 + b)
    return strings(a).tidy()


def walk():
    a = Act(RIG, .92, loop=True)
    u = a.t / a.T
    s, c2 = np.sin(math.tau * (u + .02)), np.cos(math.tau * 2 * (u - .10))
    k = lambda p: np.sin(math.tau * (u + p))
    cloth(a, 3 + .8 * c2, 2 + 1.2 * np.cos(math.tau * 2 * (u - .2)), 3 + 2 * np.cos(math.tau * 2 * (u - .28)), 2, -3.5 * s, 20 + 7 * np.cos(math.tau * u), 12 - 4 * np.cos(math.tau * u), 2 * s, (.014 * s, 0, .012 * c2),
          (10 + 24 * k(.20), 10 - 24 * k(.20)), (-8 + 15 * k(.05), -8 - 15 * k(.05)), 2)
    a.notes.update(stride=.62)
    strings(a, .5, (0, -.10 + .03 * c2, -.05), (0, -.10 + .03 * c2, -.05))
    return a.tidy()


def wait():
    """Something by the back door has lovely strings of its own."""
    a = Act(RIG, 10, loop=True)
    b = a.wave(2)
    see = a.keys((0, 0), (2.6, 0), (3.6, 1), (6.6, 1), (7.8, 0), (10, 0))
    fond = a.keys((0, 0), (3.8, 0), (4.6, 1), (6.0, 1), (7.2, 0), (10, 0))
    cloth(a, 1 + .6 * b + 2 * fond, 1 + a.wave(2, .08) + 5 * fond, 2 + 1.2 * a.wave(2, .16) + 7 * fond, 2, 1.2 * a.wave(1), US - 62 * see, 4 * a.wave(1, .2) - 24 * see, 2 * a.wave(1, .5) + 13 * fond, (.006 * a.wave(1), .02 * fond, .004 * b), (2, 2), (2, 2), 1 + b + 3 * fond)
    return strings(a, 1, (.05 * fond, .06 * fond, .02 * fond), (.05 * fond, .06 * fond, .02 * fond)).tidy()


def talk():
    """What you just did with your head. And once more."""
    a = Act(RIG, 3.6, loop=True)
    h = a.T / 2
    u = (a.t % h) / h
    nodd = np.sin(math.pi * np.clip(u / .36, 0, 1)) ** 2
    tilt = np.sin(math.pi * np.clip((u - .34) / .52, 0, 1)) ** 2
    cloth(a, 1 + 1.5 * nodd, 1 + 5 * nodd, 2 + 11 * nodd, 2 - 6 * nodd, 2 * tilt, US + 5 * tilt, 8 * tilt, 11 * tilt, (0, .006 * nodd, -.006 * nodd), (2 + 3 * nodd, 2), (2, 2), 1 + 2 * tilt)
    return strings(a, .6, (.10 * tilt, .16 * tilt, .04 * nodd), (.02 * tilt, .03 * tilt, .04 * nodd)).tidy()


def sit():
    """As an apron sits that is hung over somebody's knees: forward a little, over the edge, and straight down.
    The sides hang where they always do."""
    a = Act(RIG, 9, loop=True)
    b = a.wave(2)
    cloth(a, 0 + .6 * b, 3 + a.wave(2, .08), 4 + 1.2 * a.wave(2, .16), 2, 1.0 * a.wave(1), 18 + 2 * a.wave(1, .3), 14 + 6 * a.wave(1, .2), 3 * a.wave(1, .5), (0, -.02, -.285 + .004 * b), (56, 56), (-60 + 2 * a.wave(2, .3), -60 + 2 * a.wave(2, .6)), 2)
    for s, k in (('l', 1), ('r', -1)):                                               # short of the floor: drawn up a little to the side
        a.turn(f'skirt_{s}_1', mul(lean(-15 * k), nod(-24)))
        a.turn(f'skirt_{s}_2', mul(lean(12 * k), nod(26 + a.wave(2, .4))))
    for i in BITS:
        a.move(f'bit_{i}', V(0, -.12, .12) + np.stack([.02 * a.wave(1 + i % 3, .13 * i), 0 * a.t, .03 * a.wave(1 + i % 2, .2 * i)], -1))
    return strings(a).tidy()


# ---------------------------------------------------------------- once

def accept():
    """Both strings come round the front for it: that is how aprons hold things."""
    a = Act(RIG, 2.3)
    go = a.keys((0, 0), (.48, 1), (.70, 1), (1.4, .45), (2.1, 0))
    cloth(a, 1 + 5 * go, 1 + 6 * go, 2 + 7 * go, 2, 0, US * (1 - .75 * go), 0, 0, (0, .02 * go, -.01 * go), (2 + 6 * go, 2 + 6 * go), (2, 2), 1 + 2 * go)
    w = .30 * np.sin(math.pi * go)
    strings(a, 1 - go, (.03 * go + w * .5, .600 * go, -.740 * go), (.03 * go + w * .5, .600 * go, -.740 * go))
    return G.ends(a, ref()).mark('touch', .5)


def happy():
    """A skirt that goes round has to be tried."""
    a = Act(RIG, 2.6)
    go = soft((a.t - .2) / 1.7)
    big = a.keys((0, 0), (.25, .3), (.9, 1), (1.6, .9), (2.4, 0))
    cloth(a, 1, 1 - 4 * big, 2 - 5 * big, 2, 3 * np.sin(math.tau * 1.2 * a.t) * big, US + 360 * go, 0, 0, (0, 0, .05 * big * np.abs(np.sin(math.tau * 1.0 * a.t))), (2 + 10 * big, 2 + 10 * big), (2 + 8 * big, 2 + 8 * big), 1 + 24 * big)
    strings(a, 1, (.16 * big, 0, -.10 * big), (.16 * big, 0, -.10 * big))
    return G.ends(a, ref())


def upset():
    a = Act(RIG, 3.3)
    low = a.keys((0, 0), (.9, 1), (2.4, 1), (3.1, 0))
    cloth(a, 1 + 4 * low, 1 + 12 * low, 2 + 24 * low, 2 + 20 * low, 0, US - 6 * low, -6 * low, 4 * low, (0, 0, -.05 * low), (2 - 3 * low, 2 - 3 * low), (2 - 4 * low, 2 - 4 * low), 1 - 5 * low)
    strings(a, 1 - .7 * low, (.07 * low, .02 * low, -.34 * low), (.07 * low, .02 * low, -.34 * low))
    return G.ends(a, ref())


def startle():
    """For a moment it is not even an apron."""
    a = Act(RIG, 1.7)
    j = a.keys((0, 0), (.08, 1), (.35, .7), (.9, .25), (1.5, 0))
    sh = np.sin(math.tau * 7 * a.t) * np.exp(-3 * a.t) * soft(a.t / .06)
    cloth(a, 1 - 5 * j, 1 - 7 * j + 3 * sh, 2 - 8 * j + 5 * sh, 2 - 10 * j, 3 * sh, US, 0, 0, (0, -.04 * j, .06 * j), (2 + 6 * j, 2 + 6 * j), (2 + 10 * sh, 2 - 10 * sh), 1 + 16 * j, pull=0)
    for i in BITS:
        a.move(f'bit_{i}', -1.0 * HOME[i] * j[:, None])
    strings(a, 1, (.20 * j, 0, .06 * j), (.20 * j, 0, .06 * j))
    return G.ends(a, ref())


def own():
    """It gets it right. The hem closes, the strings remember, it stands as you stand. Then it thinks about it."""
    a = Act(RIG, 7.0)
    p = a.keys((0, 0), (.6, 0), (2.0, 1), (4.5, 1), (5.2, .0), (7, 0))
    fall = a.keys((0, 0), (1.0, 0), (2.4, 1), (4.7, 1), (6.2, 0), (7, 0))
    oh = np.exp(-((a.t - 4.55) / .16) ** 2)
    cloth(a, 1 - 1 * p, 1 - 2 * p - 3 * oh, 2 - 3 * p - 5 * oh, 2, 0, US, 0, 7 * np.exp(-((a.t - 5.4) / .5) ** 2), (0, 0, .015 * p), (2 - 1 * p, 2 - 1 * p), (2 - 1 * p, 2 - 1 * p), 1 - 1 * p + 6 * oh, pull=p)
    strings(a, 1, fall=fall)
    return G.ends(a, ref())


ACTIONS = dict(idle=idle, walk=walk, wait=wait, talk=talk, sit=sit, accept=accept, happy=happy, upset=upset, startle=startle, own=own)
