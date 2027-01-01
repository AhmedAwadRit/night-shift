"""How Cardigan moves. On two back wheels, with small steps, rocking on tired springs; the top half comes
along a moment later because there is rubber in between. Everything about it folds, squeaks and settles.
It cannot frown, but it has wipers."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
import gait as G  # noqa: E402
from flesh import V, soft, unit  # noqa: E402
from motion import Act, lean, mul, nod, turn, twist  # noqa: E402

RIG = None                              # given by oldbus.py
STEP = .34
US = 66                                 # how far round to its left the clerk is


def face(a, brows=0.0, wipe=0.0, jaw=0.0, lip=0.0, mirrors=(0, 0)):
    """brows: inner ends up is worry. wipe: 0 lying, 1 all the way over. jaw: open. lip: the radiator lifts."""
    b, w, j = (np.asarray(x, float) + 0 * a.t for x in (brows, wipe, jaw))
    a.turn('brow_l', lean(-b + 78 * w)).turn('brow_r', lean(b - 62 * w))
    a.turn('jaw', nod(j)).move('jaw', G.full(a, 0, 0, -.0016 * j))
    a.turn('lip', nod(-np.asarray(lip, float) + 0 * a.t))
    a.turn('mirror_l', twist(-np.asarray(mirrors[0], float) + 0 * a.t)).turn('mirror_r', twist(np.asarray(mirrors[1], float) + 0 * a.t))
    return a


def ref():
    if not ref.kept:
        ref.kept.append(idle())
    return ref.kept[0]


ref.kept = []


def idle():
    a = Act(RIG, 8, loop=True)
    b, late = a.wave(2), a.wave(2, .12)
    go = a.keys((0, 1), (2.6, 1.04), (3.1, .25), (5.2, .2), (5.7, 1), (8, 1))
    G.body(a, .5 * b, .8 * b, 1.0 * late, 3 + 1.2 * late, .5 * a.wave(1), 2 * a.wave(1, .2), US * go, 3 - 2 * go, (.006 * a.wave(1), 0, -.008 + .004 * b))
    G.hands(a, (.004 * b, .008 * a.wave(1), .006 * b), (.004 * b, .010 * a.wave(1, .4), .006 * late), (4 * late, 4 * a.wave(1)))
    G.stand(a)
    blink = a.keys((0, 0), (2.7, 0), (3.0, .35), (3.3, 0), (6.6, 0), (6.9, .30), (7.2, 0))
    return face(a, 3 + 2 * late, blink, 1.2 + .8 * late, 1.5 * b, (3 * a.wave(1), 2 * b)).tidy()


def walk():
    a = Act(RIG, 1.36, loop=True)
    u = a.t / a.T
    s, c2 = np.sin(math.tau * (u + .02)), np.cos(math.tau * 2 * (u - .10))
    late = np.sin(math.tau * (u - .10))
    G.body(a, 3 + 1.0 * c2, 1.5 * np.cos(math.tau * 2 * (u - .18)), 1.5 * np.cos(math.tau * 2 * (u - .24)), 2.5 + 2.4 * np.cos(math.tau * 2 * (u - .30)), -4.2 * s, 4 * np.cos(math.tau * u), 5 - 3 * np.cos(math.tau * u), 3.5 * late, (.026 * s, 0, -.022 + .010 * c2))
    G.hands(a, (.010, .050 * np.cos(math.tau * (u + .5)), .008 * c2), (.010, .050 * np.cos(math.tau * u), .008 * c2), (-8 * np.cos(math.tau * u), 8 * np.cos(math.tau * u)))
    G.walk(a, STEP, down=.60, high=(.030, .030), roll=(20, 20))
    for j, q in enumerate('lr'):                                       # a wheel that is lifted goes round a little by itself
        p = (u + .5 * j) % 1
        sw = np.clip((p - .60) / .40, 0, 1)
        a.turn(f'wheel_{q}', nod(-24 * np.sin(math.pi * sw)))
    return face(a, 4 + 2 * c2, 0, 1.5 + 2.2 * np.clip(c2, 0, 1), 2.5 * c2, (4 * s, 4 * late)).tidy()


def wait():
    """Looks down the road. Sees to its doors. Looks at the clock. It was always the one who was late."""
    a = Act(RIG, 9, loop=True)
    b, late = a.wave(3), a.wave(3, .12)
    road = a.keys((0, 0), (1.4, 0), (1.9, 1), (3.6, 1), (4.1, 0), (9, 0))
    arms = a.keys((0, 0), (4.3, 0), (4.9, 1), (7.4, 1), (8.1, 0))
    sigh = a.keys((0, 0), (5.3, 0), (5.9, -1), (6.7, 1), (7.8, 0))
    G.body(a, .5 * b + 1.5 * sigh, .8 * b + 3 * sigh, 1.0 * late + 3 * sigh, 3 + 1.2 * late + 5 * sigh - 4 * road, .5 * a.wave(1) - 3 * road, 8 * road, US * (1 - 1.9 * road), 2, (.008 * a.wave(1) - .02 * road, 0, -.010 + .004 * b - .012 * np.clip(sigh, 0, 1)))
    G.hands(a, (-.22 * arms, .10 * arms, .12 * arms + .006 * b), (-.20 * arms, .13 * arms, .07 * arms + .006 * late), (-20 * arms, -20 * arms))
    G.stand(a)
    wipe = a.keys((0, 0), (2.4, 0), (2.7, .8), (3.0, 0), (3.3, .8), (3.6, 0))
    return face(a, 3 + 5 * np.clip(sigh, 0, 1) + 4 * road, wipe, 1 + 5 * np.clip(-sigh, 0, 1), 3 * sigh, (12 * road, 6 * road)).tidy()


def talk():
    a = Act(RIG, 3.2, loop=True)
    big = a.keys((0, 0), (.1, 1), (1.3, .8), (1.5, 0), (1.9, 0), (2.02, 1), (2.8, .9), (3.0, 0))
    say = np.clip(np.sin(math.tau * 5 * a.t / 1.6) * .5 + .5, 0, 1) * big
    b = a.wave(1)
    G.body(a, .6 * b, 1.5 * b, 1, 3 - 3 * big + 2.5 * say, .6 * b, 5, US * 1.05 + 3 * b, 2 + 3 * a.wave(1, .3), (.005 * b, .005, -.008))
    G.hands(a, (.02 * big, .05 * big + .012 * say, .05 * big + .03 * b * big), (.01 * big, .03 * big, .02 * big), (-16 * big + 8 * say, 0))
    G.stand(a)
    return face(a, 4 + 6 * big, 0, 1 + 11 * say, 7 * say, (4 * say, 3 * say)).tidy()


def sit():
    """The seat is higher than it is used to. Its wheels do not reach."""
    a = Act(RIG, 9, loop=True)
    b, late = a.wave(3), a.wave(3, .12)
    go = a.keys((0, .7), (3.2, .75), (3.7, -.25), (6.0, -.3), (6.5, .7))
    G.body(a, -7 + .5 * b, 3 + .8 * b, 3 + late, 4 + 1.2 * late, .4 * a.wave(1), 2 * a.wave(1, .2), US * go, 2, (0, -.02, .165 + .003 * b))
    G.hands(a, (-.14, .07, .02 + .005 * b), (-.14, .09, .02 + .005 * late), (-14, -14))
    k = 9 * a.wave(3, .1)
    G.stand(a, (0, .255 + .012 * a.wave(3, .1), .190), (0, .255 - .012 * a.wave(3, .1), .190), (-26 + k, -26 - k))
    a.notes.update(down=dict(l=[0, 0], r=[0, 0]))
    return face(a, 2 + 2 * late, a.keys((0, 0), (6.1, 0), (6.4, .35), (6.7, 0)), 1.2 + .8 * late, 1.5 * b, (3 * a.wave(1), 2 * b)).tidy()


# ---------------------------------------------------------------- once

def accept():
    """Both doors open, and it bends to them."""
    a = Act(RIG, 2.0)
    go = a.keys((0, 0), (.12, -.12), (.48, 1), (.70, 1), (1.25, .35), (1.75, 0))
    near = a.keys((0, 0), (.70, 0), (1.15, 1), (1.45, 1), (1.85, 0))
    G.body(a, 5 * go, 8 * go, 4 * go, 3 + 9 * go + 8 * near, 0, 3 * go, US * (1 - .8 * np.clip(go + near, 0, 1)), 2, (0, .02 * go, -.008 - .020 * go))
    G.hands(a, (-.12 * go - .13 * near, .17 * go + .10 * near, .20 * go + .20 * near), (-.12 * go - .13 * near, .17 * go + .10 * near, .20 * go + .20 * near), (-34 * np.clip(go + near, 0, 1), -34 * np.clip(go + near, 0, 1)))
    G.stand(a)
    face(a, 3 + 7 * near, 0, 1 + 6 * go * (1 - near), 5 * near, (5 * go, 5 * go))
    return G.ends(a, ref()).mark('touch', .5)


def happy():
    """Every door it has, open and shut, and the springs."""
    a = Act(RIG, 2.5)
    big = a.keys((0, 0), (.25, 1), (1.85, 1), (2.35, 0))
    w = np.sin(math.tau * 2.2 * (a.t - .15)) * big
    up = np.abs(np.sin(math.tau * 1.1 * (a.t - .15))) * big
    G.body(a, -3 * big, -5 * big, -3 * big, 3 - 9 * big + 3 * w, 3.5 * np.sin(math.tau * 1.1 * a.t) * big, 0, US * (1 + .05 * big), 2 + 6 * np.sin(math.tau * 1.1 * a.t - .6) * big, (.012 * w, 0, -.012 - .012 * big + .050 * up))
    G.hands(a, (.10 * big + .05 * w, .10 * big, .30 * big + .05 * w), (.10 * big + .05 * w, .10 * big, .30 * big - .05 * w), (-50 * big, -50 * big))
    G.stand(a)
    face(a, 3 + 12 * big, .32 * np.clip(w, 0, 1), 1 + 8 * big + 3 * w, 8 * big, (18 * w, 18 * w))
    return G.ends(a, ref())


def upset():
    """You have to ask, at its age."""
    a = Act(RIG, 3.4)
    low = a.keys((0, 0), (.55, 1), (2.6, 1), (3.15, 0))
    wipe = a.keys((0, 0), (.8, 0), (1.15, 1), (1.5, 0), (1.85, 1), (2.2, 0))
    shake = np.sin(math.tau * 1.3 * a.t) * low
    G.body(a, 3 * low, 7 * low, 9 * low, 3 + 15 * low, 0, -3 * low, US * (1 - .75 * low) + 5 * shake, 2 - 4 * low, (0, 0, -.008 - .030 * low))
    G.hands(a, (-.20 * low, .09 * low, .06 * low), (-.20 * low, .11 * low, .03 * low), (-10 * low, -10 * low))
    G.stand(a)
    face(a, 3 + 15 * low * (1 - wipe), wipe, 1 * (1 - low), -5 * low, (-14 * low, -14 * low))
    return G.ends(a, ref())


def startle():
    """All the brakes at once."""
    a = Act(RIG, 1.7)
    j = a.keys((0, 0), (.08, 1), (.34, .8), (1.0, .35), (1.5, 0))
    ring = np.sin(math.tau * a.t * 7) * np.exp(-a.t * 3.4) * (a.t > .05)
    G.body(a, -7 * j + 2 * ring, -7 * j + 2 * ring, -6 * j + 3 * ring, 3 - 6 * j + 6 * ring, 1.5 * ring, 0, US * (1 + .10 * j), 2 + 5 * j, (0, -.03 * j, -.008 - .025 * j + .012 * ring))
    G.hands(a, (.12 * j, .03 * j, .26 * j + .02 * ring), (.12 * j, .03 * j, .26 * j - .02 * ring), (-50 * j, -50 * j))
    G.stand(a)
    face(a, 3 + 17 * j, 0, 1 + 15 * j, 9 * j + 4 * ring, (30 * j + 14 * ring, 30 * j - 14 * ring))
    return G.ends(a, ref())


def own():
    """It rubs the lamp that is out, steps back from it, and waits. No."""
    a = Act(RIG, 7.0)
    up = a.keys((0, 0), (.9, 1), (3.0, 1), (3.8, 0))
    rub = np.sin(math.tau * 2.2 * a.t) * np.clip(np.minimum((a.t - 1.0) / .2, (2.9 - a.t) / .2), 0, 1)
    see = a.keys((0, 0), (3.2, 0), (3.8, 1), (5.2, 1), (5.9, 0))
    no = a.keys((0, 0), (5.1, 0), (5.5, 1), (6.2, 1), (6.8, 0))
    G.body(a, 1 * up, 5 * up - 3 * see + 4 * no, 4 * up + 3 * no, 3 + 8 * up - 9 * see + 12 * no, 0, -6 * up, US * (1 - .7 * up) * (1 - .35 * see), 2 + 4 * up + 3 * see, (0, 0, -.008))
    # the right hand, to a place on a head that moves
    R, T = a.carried('head')
    at = np.einsum('fab,b->fa', R, V(-.19, -.705, 1.285)) + T + np.stack([.045 * rub, 0 * rub, .030 * np.cos(math.tau * 2.2 * a.t) * np.abs(rub)], -1)
    G.hands(a, (0, .012 * see, .01 * see), (0, 0, 0))
    rest_ = a.where('arm_r_3')
    k = soft(up)[:, None]
    a.reach('arm_r_1', 'arm_r_2', rest_ * (1 - k) + at * k, V(-1, .2, -.6))
    a.turn('arm_r_3', nod(-70 * soft(up)))
    G.stand(a)
    face(a, 3 + 6 * see + 9 * no, .0 * up, 1 + 2 * see, 2 * see - 4 * no, (0, 16 * up))
    return G.ends(a, ref())


def starts():
    """It turns over. It turns over. It catches, and settles into a hum, and everything on it joins in."""
    a = Act(RIG, 5.0)
    try_ = a.keys((0, 0), (.3, 0), (.4, 1), (.9, .8), (1.05, 0), (1.5, 0), (1.6, 1), (2.15, .8), (2.3, 0))
    on = a.keys((0, 0), (2.55, 0), (2.65, 1.5), (3.1, 1), (4.4, .8), (4.95, 0))
    buzz = np.sin(math.tau * 9 * a.t) * (1.0 * try_ + .8 * on)
    slow = np.sin(math.tau * 3.1 * a.t) * try_
    glad = a.keys((0, 0), (2.7, 0), (3.1, 1), (4.3, 1), (4.9, 0))
    G.body(a, .9 * buzz + 2 * slow, 1.2 * buzz + 2 * slow - 4 * glad, .8 * buzz - 3 * glad, 3 + 1.2 * buzz + 5 * try_ - 8 * glad, .8 * buzz, 0, US * (1 - .5 * try_), 2 + 2 * glad, (.004 * buzz, 0, -.008 + .006 * buzz + .014 * glad))
    G.hands(a, (-.20 * (try_ + on).clip(0, 1) * (1 - glad), .08 * try_ + .08 * glad, .16 * try_ + .20 * glad + .008 * buzz), (-.20 * (try_ + on).clip(0, 1) * (1 - glad), .08 * try_ + .08 * glad, .12 * try_ + .20 * glad - .008 * buzz), (-30 * glad, -30 * glad))
    G.stand(a)
    face(a, 3 + 7 * try_ + 11 * glad, .25 * np.clip(slow, 0, 1), 1 + 3 * np.abs(buzz) + 5 * glad, 3 * buzz + 6 * glad, (12 * buzz, -12 * buzz))
    return G.ends(a, ref()).mark('sound:cough', [.4, 1.6]).mark('sound:hum', 2.6)


ACTIONS = dict(idle=idle, walk=walk, wait=wait, talk=talk, sit=sit, accept=accept, happy=happy, upset=upset, startle=startle, own=own, starts=starts)
