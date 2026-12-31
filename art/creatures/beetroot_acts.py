"""How Beetroot moves. Small quick steps with its knees together, hands that will not let go of each
other, leaves that hear of everything half a second later, and a root that comes last. It has no neck:
when it looks, all of it turns."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
import gait as G  # noqa: E402
from flesh import V, unit  # noqa: E402
from motion import Act, lean, mul, nod, turn, twist  # noqa: E402

RIG = None                              # given by beetroot.py
STEP = .40
US = 36                                 # how far round to its left the light is
AZ = (20, 66, 108, 150, 196, 238, 282, 326)
LEAF = [[f'leaf_{i}_{k}' for k in (1, 2, 3)] for i in range(1, 9)]
TAIL = [[f'tail_{i}' for i in range(1, 6)]]


def leaves(a, open_=0.0, stir=1.0, lit=0.0, hz=(3.0, 1.7), damp=.17, back=0.0):
    """open_: leaning out (+) or shut (-). lit: all of them towards its left front, where the lamps are.
    back: streaming behind it. Each stirs by itself."""
    n = lambda x: np.broadcast_to(np.asarray(x, float), a.frames)
    for i, az in enumerate(AZ):
        g = math.radians(az)
        out = turn((math.cos(g), math.sin(g), 0), n(open_) + stir * 3.5 * np.sin(math.tau * (a.t / a.T * max(1, round(a.T * .3)) * (1 + i % 2) - i * .37)))
        a.turn(LEAF[i][0], mul(turn((.80, .60, 0), 15 * n(lit)), nod(-n(back)), out))
        a.turn(LEAF[i][1], mul(turn((.80, .60, 0), 8 * n(lit)), nod(-.4 * n(back))))
    a.loose(LEAF, hz, damp, .45)
    return a


def tail(a, side=0.0, up=0.0, hz=(2.4, 1.1), damp=.3):
    n = lambda x: np.broadcast_to(np.asarray(x, float), a.frames)
    for i, k in enumerate((.10, .18, .24, .26, .22)):
        a.turn(f'tail_{i + 1}', mul(twist(n(side) * k), nod(-n(up) * k)))
    a.loose(TAIL, hz, damp, .3)
    return a


def eyes(a, look=0.0, up=0.0, wide=0.0, blinks=()):
    """look: to its left. wide: lids up (+) or half down (-)."""
    shut = sum((np.exp(-((a.t - b) / .055) ** 2) for b in blinks), 0 * a.t)
    for s in 'lr':
        a.turn(f'eye_{s}', mul(twist(np.asarray(look, float) + 0 * a.t), nod(-np.asarray(up, float) + 0 * a.t)))
        a.turn(f'lid_{s}', nod(np.maximum(70 * shut, 0) - 24 * np.asarray(wide, float) * (1 - shut)))
    return a


def wring(a, amount=1.0, hz=.8, l=(0, 0, 0), r=(0, 0, 0)):
    """The hands turn over one another."""
    n = max(1, round(hz * a.T)) if a.loop else hz * a.T
    c, s = a.wave(n, .25) * amount, a.wave(n) * amount
    return G.hands(a, (l[0] + .012 * c, l[1] + .012 * s, l[2] + .016 * s), (r[0] - .012 * c, r[1] - .010 * s, r[2] - .016 * s), (8 * s, -8 * s))


def stand(a, l=(0, 0, 0), r=(0, 0, 0), pitch=(0, 0), yaw=(0, 0), **k):
    """One foot before the other, or from the side it has only one leg."""
    return G.stand(a, (l[0], l[1] - .085, l[2]), (r[0], r[1] + .095, r[2]), pitch, yaw, **k)


def body(a, hips=0, chest=0, neck=0, head=0, side=0, turn=0, look=0, *more):
    """No neck: near half of every look comes from the whole of it."""
    return G.body(a, hips, chest, neck, head, side, turn + .45 * np.asarray(look, float), .55 * np.asarray(look, float), *more)


def ref():
    if not ref.kept:
        ref.kept.append(idle())
    return ref.kept[0]


ref.kept = []


# ---------------------------------------------------------------- over and over

def idle():
    a = Act(RIG, 7, loop=True)
    b, late = a.wave(3), a.wave(3, .12)
    go = a.keys((0, .75), (2.0, .8), (2.4, .15), (3.4, .1), (3.8, .9), (5.6, .95), (6.6, .75))
    body(a, .8 * b, -1.0 * b + 1, 0, .8 * late, 1.6 * a.wave(1), US * go, 6 * go, 1.5 * a.wave(1, .3), (.010 * a.wave(1), 0, -.012 + .005 * b))
    wring(a)
    stand(a)
    a.turn('jaw', nod(1.5 * a.wave(1, .2)))
    eyes(a, 8 * a.wave(1, .1), 0, 0, (.9, 2.2, 3.6, 5.9))
    tail(a, 10 * a.wave(1, .2))
    return leaves(a).tidy()


def walk():
    a = Act(RIG, .9, loop=True)
    u = 2 * a.t / a.T
    s = np.sin(math.tau * (u + .02))
    fall = np.cos(math.tau * 2 * (u - .10))
    body(a, 6, -2 - .8 * fall, 0, 1.5 * np.cos(math.tau * 2 * (u - .2)), -6.0 * s, 6 * np.cos(math.tau * u), -3 * np.cos(math.tau * u), 2 * s, (.030 * s, .02, -.030 - .014 * fall))
    G.hands(a, (.01, .02 * s, .010 * fall), (.01, -.02 * s, .010 * fall))
    G.walk(a, STEP, .52, (.060, .060), (26, 26), .0, times=2)
    a.turn('jaw', nod(2 * fall))
    eyes(a, 0, 0, .4, (.4,))
    tail(a, 16 * s, 2 * fall, (3.2, 2.4), .4)
    return leaves(a, 6, 1.0, 0, (5.2, 3.6), .2, 9).tidy()


def wait():
    """It counts its fingers and gets a different number. Then it notices the light, and all its leaves
    are already there."""
    a = Act(RIG, 6, loop=True)
    b, late = a.wave(3), a.wave(3, .12)
    sun = a.keys((0, 0), (2.4, .05), (3.3, 1), (4.7, 1), (5.4, .05))
    shy = a.keys((0, .3), (.7, 1), (1.9, 1), (2.6, 0), (5.2, 0))
    body(a, 1.5 * shy, 3 * shy - 1.0 * b - 6 * sun, 0, 4 * shy - 7 * sun + .8 * late, 1.5 * a.wave(1) - 4 * sun, US * (.85 + .25 * sun), 8 + 6 * sun, -4 * sun, (.012 * a.wave(1) + .02 * sun, 0, -.014 + .005 * b + .014 * sun))
    wring(a, 1 - .7 * sun, 1.0, (0, 0, .025 * sun), (0, 0, .02 * sun))
    stand(a, pitch=(6 * sun, 6 * sun), l=(0, 0, .012 * sun), r=(0, 0, .012 * sun))
    a.turn('jaw', nod(4 * sun))
    eyes(a, 6 * a.wave(3) * shy, -10 * shy + 12 * sun, .5 * sun, (.4, 2.2, 5.3))
    tail(a, 14 * a.wave(1, .2))
    return leaves(a, 5 * sun, 1.0, sun, (2.2, 1.3), .3).tidy()


def talk():
    a = Act(RIG, 3, loop=True)
    b = a.wave(1)
    say = a.keys((0, 0), (.12, 1), (.30, .2), (.45, .9), (.62, .1), (.95, 1), (1.12, .3), (1.3, .8), (1.5, 0), (1.95, .9), (2.15, .1), (2.4, 0))
    part = a.keys((0, 0), (.6, .2), (.95, 1), (1.6, .9), (2.2, 0))
    body(a, 2 * say, -1.5 * say + 1.5 * part, 0, -4 * say, 2 * b, US * (.95 + .1 * b), 8, 4 * b, (0, 0, -.012 + .008 * say))
    wring(a, 1 - part, 1.0, (.14 * part, .02 * part, .07 * part), (.12 * part, .02 * part, .05 * part))
    stand(a)
    a.turn('jaw', nod(26 * say)).move('jaw', (0 * a.t, 0 * a.t, -.020 * say))
    eyes(a, 4 * b, 4 * say, .5 * part, (.7, 2.6))
    tail(a, 10 * a.wave(1, .2))
    return leaves(a, 4 * say, 1.2, .3, (3.2, 2.0), .16).tidy()


def sit():
    """Its feet do not reach. It has got the long root up beside it, out of people's way."""
    a = Act(RIG, 6, loop=True)
    b, late = a.wave(2), a.wave(2, .12)
    sun = a.keys((0, 1), (3.0, 1), (3.8, .3), (5.0, .3), (5.7, 1))
    body(a, -2 + .6 * b, -1.0 * b - 3 * sun, 0, -5 * sun + late, 1.5 * a.wave(1), US * (.6 + .4 * sun), 6 * sun, -3 * sun, (0, -.02, .125 + .004 * b))
    wring(a, .7, .5, (0, .02, .01), (0, .02, .01))
    kick = a.wave(3), a.wave(3, .4)
    stand(a, (0, .26 + .05 * kick[0], .16 + .02 * kick[0]), (0, .26 + .05 * kick[1], .15 + .02 * kick[1]), (30 + 8 * kick[0], 30 + 8 * kick[1]), pole=(0, -1, .8))
    a.notes.update(down=dict(l=[0, 0], r=[0, 0]))
    eyes(a, 8 * a.wave(1), 6 * sun, 0, (1.2, 3.6, 5.4))
    leaves(a, 6 * sun, 1.0, sun, (2.2, 1.3), .3)
    for i, d in enumerate(((.55, .80, -.10), (.98, .20, -.03), (.80, -.60, .02), (.55, -.80, -.05), (.75, -.60, -.10)), 1):
        a.aim(f'tail_{i}', np.array(d) + V(0, 0, 1) * (.02 * a.wave(2, .1 * i))[:, None])
    return a.tidy()


# ---------------------------------------------------------------- once

def accept():
    """The hands let go of each other for it, and close round it at once."""
    a = Act(RIG, 1.8)
    go = a.keys((0, 0), (.10, -.15), (.46, 1), (.66, 1), (1.15, .1), (1.6, 0))
    hug = a.keys((0, 0), (.62, 0), (1.0, 1), (1.4, .8), (1.8, 0))
    body(a, 5 * go, 7 * go - 4 * hug, 0, 6 * hug, 0, US * (.75 - .55 * go), 6 * (1 - go), 0, (0, .02 * go, -.012 + .012 * go))
    G.hands(a, (.03 * go, .03 * go - .02 * hug, .20 * go + .06 * hug), (.05 * go, .02 * go - .02 * hug, .22 * go + .06 * hug), (-14 * go, -14 * go))
    stand(a, (0, 0, .015 * go), (0, 0, .015 * go), (8 * go, 8 * go))
    a.turn('jaw', nod(10 * go))
    eyes(a, 0, -8 * go, .8 * go - .5 * hug, (1.15,))
    tail(a, 0, 5 * go)
    leaves(a, 12 * hug - 10 * go, .4, 0, (3.0, 1.8), .16, 8 * go)
    return G.ends(a, ref()).mark('touch', .5)


def happy():
    """It goes straight to its leaves."""
    a = Act(RIG, 2.2)
    up = a.keys((0, 0), (.15, -.6), (.36, 1), (.56, -.4), (.78, .5), (1.0, -.2), (1.25, 0))
    big = a.keys((0, 0), (.20, 0), (.50, 1), (1.5, .9), (2.1, 0))
    air = .09 * np.maximum(up, 0)
    shake = np.sin(math.tau * a.t * 3.2) * big
    body(a, 3 * np.maximum(-up, 0), -5 * big, 0, -8 * big, 4 * shake, US * (.75 + .3 * big), 6 + 4 * big, 5 * shake, (0, 0, -.012 + air + .06 * np.minimum(up, 0)))
    G.hands(a, (.24 * big, -.02 * big, .30 * big + .03 * shake), (.24 * big, .02 * big, .28 * big - .03 * shake), (-50 * big, -50 * big))
    stand(a, (0, 0, air), (0, 0, air), (30 * np.maximum(up, 0), 30 * np.maximum(up, 0)))
    a.turn('jaw', nod(16 * big))
    eyes(a, 0, 8 * big, -.9 * big, (.25, 1.6))
    tail(a, 40 * shake, 10 * big)
    leaves(a, 16 * shake + 10 * big - 14 * np.maximum(-up, 0), .6, .6 * big, (3.6, 2.4), .12)
    return G.ends(a, ref())


def upset():
    """The leaves come down over its eyes like a blanket."""
    a = Act(RIG, 2.8)
    shut = a.keys((0, 0), (.25, 1), (1.9, .95), (2.45, .1), (2.8, 0))
    peep = a.keys((0, 0), (1.1, 0), (1.35, 1), (1.65, 1), (1.85, 0))
    fear = np.sin(math.tau * a.t * 8) * shut
    body(a, 4 * shut, 7 * shut + .6 * fear, 0, 8 * shut - 8 * peep, -3 * shut, US * (.75 - .2 * shut + .3 * peep), 6, 2 * peep, (0, -.03 * shut, -.012 - .055 * shut))
    G.hands(a, (.05 * shut, .015 * shut, .26 * shut - .06 * peep + .004 * fear), (.05 * shut, .015 * shut, .28 * shut - .02 * peep - .004 * fear), (-50 * shut, -50 * shut))
    stand(a, (-.02 * shut, 0, 0), (-.02 * shut, 0, 0), yaw=(-14 * shut, 14 * shut))
    a.turn('jaw', nod(-5 * shut))
    eyes(a, 10 * peep, 4 * peep, -1.6 * shut + 1.8 * peep, (.3,))
    tail(a, 60 * shut, 0)
    leaves(a, 62 * shut - 12 * peep + 2 * fear, .3, 0, (2.8, 1.6), .22)
    return G.ends(a, ref())


def startle():
    """All its leaves at once, straight up."""
    a = Act(RIG, 1.7)
    j = a.keys((0, 0), (.08, 1), (.32, .85), (1.0, .5), (1.5, 0))
    pop = a.keys((0, 0), (.08, 1), (.24, .05), (.4, 0))
    body(a, -4 * j, -7 * j, 0, -7 * j, 0, US * (.75 + .3 * j), 6, 0, (0, -.03 * j, -.012 + .10 * pop + .012 * j))
    G.hands(a, (.20 * j, .03 * j, .24 * j), (.20 * j, .05 * j, .28 * j), (-70 * j, -70 * j))
    stand(a, (.02 * j, 0, .09 * pop + .012 * j), (.02 * j, 0, .09 * pop + .012 * j), (14 * j, 14 * j))
    a.turn('jaw', nod(24 * j)).move('jaw', (0 * a.t, 0 * a.t, -.018 * j))
    eyes(a, 0, 0, 1.6 * j, (1.25,))
    tail(a, -20 * j, 40 * j, (3.6, 2.2))
    leaves(a, -30 * j, .4, 0, (4.6, 3.0), .12)
    return G.ends(a, ref())


def own():
    """When nobody needs anything it lets the light have it: heels up, eyes shut, every leaf turned."""
    a = Act(RIG, 6.0)
    sun = a.keys((0, 0), (1.6, 1), (4.6, 1), (5.7, 0))
    sway = np.sin(math.tau * a.t * .5) * sun
    body(a, -1 * sun, -8 * sun, 0, -12 * sun, -5 * sun + 1.5 * sway, US * (.75 + .5 * sun), 6 + 10 * sun, -5 * sun, (.03 * sun, .01 * sun, -.012 + .035 * sun))
    G.hands(a, (.16 * sun, -.02 * sun, .06 * sun + .01 * sway), (.14 * sun, .0, .05 * sun - .01 * sway), (-30 * sun, -30 * sun))
    stand(a, (0, 0, .030 * sun), (0, 0, .030 * sun), (18 * sun, 18 * sun))
    a.turn('jaw', nod(5 * sun))
    eyes(a, 0, 10 * sun, -2.2 * a.keys((0, 0), (1.7, .1), (2.2, 1), (4.3, 1), (4.6, 0)), ())
    tail(a, 24 * sway)
    leaves(a, 10 * sun, .8, 1.5 * sun, (1.8, 1.1), .35)
    return G.ends(a, ref())


def panic():
    """Not a jar. It runs with everything it has got, and the root behind it like a kite."""
    a = Act(RIG, 5.2)
    k = np.clip(np.minimum(a.t / .25, (5.2 - a.t) / .3), 0, 1)
    hz = 3.6
    u = a.t * hz
    s, fall = np.sin(math.tau * u) * k, np.cos(math.tau * 2 * (u - .1)) * k
    look = 40 * np.sin(math.tau * a.t * .55) * k
    body(a, 13 * k, -3 * k, 0, -6 * k + 2 * fall, -7 * s, 8 * np.cos(math.tau * u) * k + .4 * look, look, 0, (.03 * s, .03 * k, -.012 - .02 * k + .020 * fall))
    G.hands(a, (.26 * k + .05 * s, .05 * k, .52 * k + .10 * np.sin(math.tau * a.t * 5.5) * k), (.26 * k - .05 * s, .05 * k, .52 * k - .10 * np.sin(math.tau * a.t * 5.5) * k), (-90 * k, -90 * k), (1, .2, .1))
    for i, q in enumerate('lr'):
        p = (u + .5 * i) % 1
        st, sw = np.clip(p / .42, 0, 1), np.clip((p - .42) / .58, 0, 1)
        y = np.where(p < .42, .22 - .44 * st, -.22 + .44 * sw * sw * (3 - 2 * sw))
        z = np.where(p < .42, .05 * np.clip((st - .5) * 2, 0, 1), .05 * (1 - sw) + .13 * np.sin(math.pi * sw))
        G.foot(a, q, (0, y * k, z * k), (np.where(p < .42, 30 * np.clip((st - .4) / .6, 0, 1), 30 + 20 * np.sin(math.pi * sw) - 40 * sw)) * k)
    a.notes.update(down=dict(l=[0, 0], r=[0, 0]))
    a.turn('jaw', nod((22 + 6 * fall) * k)).move('jaw', (0 * a.t, 0 * a.t, -.022 * k))
    eyes(a, .3 * look, 0, 1.6 * k, ())
    tail(a, 34 * s, 46 * k, (3.4, 2.4), .25)
    leaves(a, 6 * k, .5, 0, (5.0, 3.2), .16, 34 * k)
    return G.ends(a, ref())


ACTIONS = dict(idle=idle, walk=walk, wait=wait, talk=talk, sit=sit, accept=accept, happy=happy, upset=upset, startle=startle, own=own, panic=panic)
