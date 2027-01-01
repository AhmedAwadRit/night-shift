"""How Taps moves. Hardly. It sways as towers do, all of it and very little; the lamp inside floats and
stays where it was pointed. The rocks take small careful steps. All the talking is in the iron arm."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
import gait as G  # noqa: E402
from flesh import V, soft, unit  # noqa: E402
from motion import Act, lean, mul, nod, turn, twist  # noqa: E402

RIG = None                              # given by lighthouse.py
STEP = .36
US = 62                                 # how far round to its left the clerk is


def top(a, hips=0, chest=0, neck=0, side=0, turn=0, look=0, tip=0, by=(0, 0, 0), vane=0):
    """The tower bends a little in each of its three parts. look: where the lens points; the room goes half of the way."""
    f = lambda x: np.asarray(x, float) + 0 * a.t
    a.move('hips', G.full(a, by[0], -f(by[1]), by[2]))
    a.turn('hips', mul(nod(f(hips)), lean(.4 * f(side)), twist(.5 * f(turn))))
    a.turn('chest', mul(nod(f(chest)), lean(.3 * f(side)), twist(.5 * f(turn))))
    a.turn('neck', mul(nod(f(neck)), lean(.3 * f(side) + f(tip))))
    a.turn('lens', twist(f(look)))
    a.turn('vane', twist(f(vane) + 9 * np.sin(math.tau * a.t / a.T) + 4 * np.sin(math.tau * 3 * a.t / a.T)))
    return a


def arm(a, out=0, ahead=0, up=0, hook=0):
    """The iron arm: where its hook is, from where it hangs. The hook hangs straight whatever the arm does."""
    f = lambda x: np.asarray(x, float) + 0 * a.t
    R, T = a.carried('neck')
    a.reach('arm_l_1', 'arm_l_2', R @ G.rest(a, 'arm_l_3') + T + np.stack([f(out), -f(ahead), f(up)], -1), V(1, .1, .6))
    a.aim('arm_l_3', np.stack([0 * a.t, -np.sin(np.radians(f(hook) + 4)), -np.cos(np.radians(f(hook) + 4))], -1))
    return a


def ref():
    if not ref.kept:
        ref.kept.append(idle())
    return ref.kept[0]


ref.kept = []


def idle():
    a = Act(RIG, 10, loop=True)
    b = a.wave(2)
    top(a, .5 * b, .5 * a.wave(2, .08), .5 * a.wave(2, .16), 1.0 * a.wave(1), 0, US + 5 * a.wave(1, .3), 0, (.004 * a.wave(1), 0, -.006 + .003 * b))
    arm(a, .006 * b, .010 * a.wave(1, .2), .004 * b, 5 * a.wave(3))
    return G.stand(a).tidy()


def walk():
    a = Act(RIG, 1.10, loop=True)
    u = a.t / a.T
    s, c2 = np.sin(math.tau * (u + .02)), np.cos(math.tau * 2 * (u - .10))
    top(a, 1.6 + .7 * c2, .8 * np.cos(math.tau * 2 * (u - .18)), .8 * np.cos(math.tau * 2 * (u - .26)), -3.4 * s, 5 * np.cos(math.tau * u), 14 - 5 * np.cos(math.tau * u), 1.2 * np.sin(math.tau * (u - .16)), (.022 * s, 0, -.020 + .010 * c2))
    arm(a, .012 * s, .030 * np.cos(math.tau * (u - .1)), .012 * np.cos(math.tau * 2 * (u - .2)), 15 * np.cos(math.tau * (u - .22)))
    G.walk(a, STEP, down=.58, high=(.045, .045), roll=(12, 12))
    return a.tidy()


def wait():
    """Three ships out. It looks down the road for each of them, and then at you."""
    a = Act(RIG, 12, loop=True)
    b = a.wave(3)
    out = a.keys((0, US), (2.0, US), (2.8, -34), (4.4, -34), (4.9, -62), (6.2, -62), (6.7, -18), (7.8, -18), (8.8, US + 4), (11, US))
    far = a.keys((0, 0), (2.2, 0), (3.0, 1), (7.6, 1), (8.6, 0))
    top(a, .5 * b, .5 * a.wave(3, .08) - 1.5 * far, .5 * a.wave(3, .16) - 2 * far, .8 * a.wave(1) + 1.6 * far, -10 * far, out, 0, (.004 * a.wave(1), 0, -.006 + .003 * b + .004 * far))
    arm(a, .006 * b, .02 * far, .03 * far, 5 * a.wave(4) * (1 - .5 * far))
    return G.stand(a).tidy()


def talk():
    """One finger on the counter. The game has the right rhythm; this is only a hand that knocks."""
    a = Act(RIG, 2.4, loop=True)
    hit = np.zeros(a.frames)
    for at in (.30, .55, .80, 1.25, 1.50, 1.95):
        hit = np.maximum(hit, np.exp(-((a.t - at) / .055) ** 2))
    b = a.wave(1)
    top(a, .6 + .5 * hit, .8 + .5 * hit, 1.5 + .6 * hit, .8 * b, 9, US - 6 + 2 * b, 0, (.004 * b, .004, -.007))
    arm(a, -.030, .165, .110 - .085 * hit, 22 - 26 * hit)
    a.notes.update(taps=True)
    return G.stand(a).tidy()


def knock():
    """One knock and back: for the game to send its letters with."""
    a = Act(RIG, .5)
    up = a.keys((0, 0), (.09, 1), (.22, 1), (.48, 0))
    hit = np.exp(-((a.t - .16) / .045) ** 2)
    top(a, .5 * hit, .5 * hit, .6 * hit, 0, 4 * up, US, 0, (0, 0, -.006))
    arm(a, -.030 * up, .165 * up, .110 * up - .085 * hit, 22 * up - 26 * hit)
    G.stand(a)
    return G.ends(a, ref(), first=.06, last=.10).mark('touch', .16)


def sit():
    a = Act(RIG, 10, loop=True)
    b = a.wave(3)
    top(a, -4 + .4 * b, 1.5 + .5 * a.wave(3, .1), 1 + .5 * a.wave(3, .2), .8 * a.wave(1), 0, US * .8 + 12 * a.wave(1, .3), 0, (0, -.01, .212 + .002 * b))
    arm(a, .006 * b, .02, .004 * b, 5 * a.wave(3))
    k = 7 * a.wave(3, .1)
    G.stand(a, (0, .235 + .008 * a.wave(3, .1), .245), (0, .235 - .008 * a.wave(3, .1), .245), (-18 + k, -18 - k))
    a.notes.update(down=dict(l=[0, 0], r=[0, 0]))
    return a.tidy()


# ---------------------------------------------------------------- once

def accept():
    """It lifts what it is given the way it lifted coal."""
    a = Act(RIG, 2.3)
    go = a.keys((0, 0), (.48, 1), (.66, 1), (1.3, .55), (2.0, 0))
    lift = a.keys((0, 0), (.62, 0), (1.15, 1), (1.6, 1), (2.15, 0))
    top(a, 3.5 * go, 3.5 * go, 3 * go - 3 * lift, 0, 6 * go, US * (1 - .8 * go), 0, (0, .01 * go, -.006 - .008 * go))
    arm(a, -.190 * go - .10 * lift, .185 * go + .03 * lift, -.085 * go * (1 - lift) + .12 * lift, 12 * np.sin(math.tau * 1.6 * a.t) * lift)
    G.stand(a)
    return G.ends(a, ref()).mark('touch', .5)


def happy():
    """Twice round with the lamp, and on tiptoe, for a rock."""
    a = Act(RIG, 2.8)
    big = a.keys((0, 0), (.3, 1), (2.2, 1), (2.7, 0))
    k = np.sin(math.tau * 1.6 * (a.t - .1)) * big
    top(a, -1.5 * big, -1.5 * big, -2 * big, 3.2 * k, 0, US + 360 * soft((a.t - .25) / 2.0), 0, (.012 * k, 0, -.006 + .020 * np.abs(k)), 200 * soft(a.t / 2.6) * 1.8)
    arm(a, .02 * big, .06 * big, .20 * big + .05 * k, 20 * k)
    G.stand(a, (0, 0, .012 * np.clip(k, 0, 1)), (0, 0, .012 * np.clip(-k, 0, 1)))
    G.ends(a, ref())
    return a


def upset():
    """It looks at its own feet. From up there that takes a while."""
    a = Act(RIG, 3.4)
    low = a.keys((0, 0), (.8, 1), (2.5, 1), (3.2, 0))
    top(a, 3 * low, 4.5 * low, 7 * low, 0, -4 * low, US * (1 - .7 * low), 2 * low, (0, 0, -.006 - .016 * low))
    arm(a, -.05 * low, .02 * low, -.05 * low, 6 * np.sin(math.tau * 1.1 * a.t) * low)
    G.stand(a)
    return G.ends(a, ref())


def startle():
    a = Act(RIG, 1.8)
    j = a.keys((0, 0), (.08, 1), (.36, .7), (1.0, .25), (1.6, 0))
    ring = np.sin(math.tau * a.t * 5) * np.exp(-a.t * 2.8) * (a.t > .05)
    top(a, -2.5 * j + 1.5 * ring, -2.5 * j + 2 * ring, -3 * j + 2.5 * ring, 1.5 * ring, 0, US * (1 + .1 * j), 0, (0, -.02 * j, -.006 + .020 * np.clip(ring, 0, 1)), 60 * ring)
    arm(a, .05 * j, .05 * j, .26 * j + .03 * ring, 40 * ring)
    G.stand(a)
    return G.ends(a, ref())


def own():
    """Once, all the way round, and every wet tile in the shop is lit for a moment."""
    a = Act(RIG, 7.0)
    go = np.clip((a.t - .5) / 5.6, 0, 1)
    ang = US + 360 * (go - np.sin(math.tau * go) / math.tau * .55)
    up = a.keys((0, 0), (.8, 1), (6.0, 1), (6.8, 0))
    d = np.radians(ang)
    top(a, .9 * up * np.cos(d), .9 * up * np.cos(d), .7 * up * np.cos(d), 1.6 * up * np.sin(d), 0, ang, 0, (0, 0, -.006 + .006 * up))
    arm(a, .006 * up, .01 * up, .02 * up, 5 * np.sin(math.tau * a.t / 2.33) * up)
    G.stand(a)
    return G.ends(a, ref())


ACTIONS = dict(idle=idle, walk=walk, wait=wait, talk=talk, knock=knock, sit=sit, accept=accept, happy=happy, upset=upset, startle=startle, own=own)
