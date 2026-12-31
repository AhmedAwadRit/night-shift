"""How the Fossil moves. Like a bird that weighs something: the head stays where it is while the rest
arrives, the tail pays for everything the head does, and the toes come down flat and dry. It talks with
its whole jaw. The arms are always trying, and never reach."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
import gait as G  # noqa: E402
from flesh import V, soft, unit  # noqa: E402
from motion import Act, lean, mul, nod, turn, twist  # noqa: E402

RIG = None                              # given by fossil.py
STEP = .52
US = 56                                 # how far round to its left the clerk is
TAIL = [[f'tail_{i}' for i in range(1, 10)]]


def col(a, hips=0, chest=0, neck=0, neck2=0, head=0, side=0, turn=0, look=0, tip=0, by=(0, 0, 0)):
    """The line from the hips to the nose. Nods; a lean; a turn; the head's look to its left, and tilt."""
    f = lambda x: np.asarray(x, float)
    a.move('hips', G.full(a, by[0], -f(by[1]), by[2]))
    a.turn('hips', mul(nod(hips), lean(f(side)), twist(.6 * f(turn))))
    a.turn('chest', mul(nod(chest), twist(.4 * f(turn))))
    a.turn('neck', mul(nod(neck), twist(.24 * f(look))))
    a.turn('neck_2', mul(nod(neck2), twist(.34 * f(look))))
    a.turn('head', mul(nod(head), lean(tip), twist(.42 * f(look))))
    return a


def tail(a, side=0.0, up=0.0, wave=0.0, cycles=1, hz=(4.6, 3.0), damp=.42, share=.45):
    """side: how far the tip is round to its left. up: raised. wave: a slow one that runs down it."""
    n = lambda x: np.broadcast_to(np.asarray(x, float), a.frames)
    for i in range(9):
        k = (.6 + .11 * i) / 9
        w = wave * np.sin(math.tau * (cycles * a.t / a.T - .085 * i)) * (.35 + .09 * i)
        a.turn(f'tail_{i + 1}', mul(twist(-n(side) * k - w), nod(-n(up) * k + .35 * w)))
    a.loose(TAIL, hz, damp, .30, share)
    return a


def claw(a, s, by=(0, 0, 0), heel=0):
    """A foot on its toes: where they are (out, forward, up), and how far the heel has come up over them."""
    r = a.rig
    F, T = r.head[r.i[f'leg_{s}_3']], r.head[r.i[f'toe_{s}']]
    d = T - F
    p = np.radians(np.broadcast_to(np.asarray(heel, float), a.frames))
    y, z = d[1] * np.cos(p) - d[2] * np.sin(p), d[1] * np.sin(p) + d[2] * np.cos(p)
    o, f, u = (np.asarray(x, float) for x in by)
    G.foot(a, s, (o, f - (d[1] - y), u + (d[2] - z)), heel, pole=(.10, -1, .15))
    return a.turn(f'toe_{s}', nod(-np.broadcast_to(np.asarray(heel, float), a.frames)))


def feet(a, l=(0, 0, 0), r=(0, 0, 0), heel=(0, 0)):
    return claw(claw(a, 'l', (l[0], l[1] + .055, l[2]), heel[0]), 'r', (r[0], r[1] - .060, r[2]), heel[1])


def rest(a, jaw=0.0, breath=0.0, flare=1.0):
    """What hangs, what opens, what glows."""
    a.turn('jaw', nod(np.asarray(jaw, float) + 0 * a.t))
    b = 1 + np.asarray(breath, float) + 0 * a.t
    a.size('ribs', (b, b, b))
    e = np.asarray(flare, float) + 0 * a.t
    for s in 'lr':
        a.size(f'ember_{s}', (e, e, e))
    G.dangle(a, ['card'], 2.0, .10, .85, .3)
    return a.tidy()


def ref():
    if not ref.kept:
        ref.kept.append(idle())
    return ref.kept[0]


ref.kept = []


# ---------------------------------------------------------------- over and over

def idle():
    a = Act(RIG, 8, loop=True)
    b, late = a.wave(3), a.wave(3, .12)
    go = a.keys((0, 1), (2.2, 1.05), (2.4, .25), (4.3, .15), (4.5, .95), (6.0, 1.1), (7.2, 1))
    tilt = a.keys((0, 0), (4.6, 0), (4.8, 14), (5.7, 14), (5.9, 0))
    col(a, .6 * b, .8 * b, 2 + .8 * late, 1 * late, 4 - 1.5 * late, .8 * a.wave(1), 2 * a.wave(1, .2), US * go, tilt - 3, (.008 * a.wave(1), 0, -.012 + .005 * b))
    G.hands(a, (.004 * b, .010 * a.wave(1), .010 * b), (.004 * b, .012 * a.wave(1, .4), .010 * late), (4 * late, 6 * a.wave(2)))
    feet(a)
    tail(a, 10 * a.wave(1, .3), 0, 3.6, 1)
    return rest(a, 1.5 + 1.5 * late, .012 * b, 1 + .10 * a.wave(5) * a.wave(3))


def walk():
    a = Act(RIG, 1.2, loop=True)
    u = 2 * a.t / a.T
    s, c2 = np.sin(math.tau * u), np.cos(math.tau * 2 * (u - .08))
    col(a, 1.5 - 1.2 * c2, 1.2 * c2, 5 + 4 * np.cos(math.tau * 2 * (u - .16)), -3 - 3 * np.cos(math.tau * 2 * (u - .16)), 2 - 2.0 * np.cos(math.tau * 2 * (u - .20)), -2.6 * s, 7 * np.cos(math.tau * u), 12 - 7 * np.cos(math.tau * u), 2 * s, (.022 * s, .015, -.040 + .022 * c2))
    G.hands(a, (0, .016 * c2, .012 * c2), (0, -.012 * c2, .014 * c2), (8 * c2, -8 * c2))
    down, far = .56, 2 * STEP * .56
    for j, q in enumerate('lr'):
        p = (u + .5 * j) % 1
        st, sw = np.clip(p / down, 0, 1), np.clip((p - down) / (1 - down), 0, 1)
        e = soft(sw)
        y = far / 2 - np.where(p < down, st * far, far * (1 - e))
        off = np.clip((st - .55) / .45, 0, 1) ** 1.5
        heel = np.where(p < down, 44 * off - 6 * np.clip(1 - st * 5, 0, 1), 44 + 26 * np.sin(math.pi * sw * .8) - 50 * e)
        up = np.where(p < down, 0, .13 * np.sin(math.pi * sw ** .85))
        claw(a, q, (-.030, y + .01, up), heel)
        curl = np.where(p < down, 0, 34 * np.sin(math.pi * np.clip(sw * 1.25, 0, 1)))
        a.turn(f'toe_{q}', nod(curl))
    a.notes.update(stride=4 * STEP)
    a.mark('step_l', [0, .6]).mark('step_r', [.3, .9])
    for i in range(9):                                          # it swings against the hips, and the tip hears of it last
        w = u - .035 * i
        a.turn(f'tail_{i + 1}', mul(twist(3.0 * np.cos(math.tau * w) * (.6 + .09 * i)), nod(-.8 - .8 * np.cos(math.tau * 2 * (w - .08)))))
    return rest(a, 2 + 2 * c2, .008 * c2)


def wait():
    """It tries for the bell. It nearly always does."""
    a = Act(RIG, 7, loop=True)
    b, late = a.wave(3), a.wave(3, .12)
    try_ = a.keys((0, 0), (1.6, 0), (2.1, 1), (2.5, .75), (2.9, 1.12), (3.3, .8), (3.6, 1.18), (4.1, 0))
    look = a.keys((0, 1), (1.5, 1), (1.8, .5), (4.1, .5), (4.35, -.35), (5.6, -.35), (5.9, 1))
    sad = a.keys((0, 0), (4.1, 0), (4.4, 1), (5.6, 1), (6.0, 0))
    col(a, .5 * b - 8 * try_, .7 * b - 6 * try_, 2 + 10 * sad - 6 * try_, 8 * sad, 4 + 12 * sad - 6 * try_, .8 * a.wave(1), 8 * try_, US * look, -3 + 8 * sad, (.008 * a.wave(1), .03 * try_, -.012 + .004 * b + .045 * try_))
    grab = np.sin(math.tau * a.t * 3.4) * np.clip(try_, 0, 1)
    G.hands(a, (.03 * try_, .13 * try_ + .02 * sad, .15 * try_ + .02 * grab), (.004 * b, .03 * try_ + .03 * sad, .03 * try_ + .05 * sad), (-34 * try_ + 16 * grab, 6 * a.wave(2) - 24 * sad))
    feet(a, heel=(10 * try_, 10 * try_))
    tail(a, 10 * a.wave(1, .3) - 14 * try_, -10 * try_ - 12 * sad, 3.0, 1)
    return rest(a, 1.5 + 1.5 * late + 5 * try_, .012 * b, 1 - .25 * sad)


def talk():
    a = Act(RIG, 3, loop=True)
    say = np.clip(np.sin(math.tau * a.t * 4) * .5 + .5, 0, 1) * a.keys((0, 0), (.1, 1), (1.0, .8), (1.2, 0), (1.5, 0), (1.62, 1), (2.4, .9), (2.6, 0))
    big = a.keys((0, 0), (.1, 1), (1.0, .8), (1.2, 0), (1.5, 0), (1.62, 1), (2.4, .9), (2.6, 0))
    b = a.wave(1)
    col(a, 0, 1 - 2 * big, 2 - 3 * big, -3 * big, 6 - 9 * say, 0, 4, US * 1.04 + 3 * b, -3 + 5 * a.wave(1, .3), (.008 * b, .01, -.012))
    G.hands(a, (.012 * big, .04 * big + .02 * say, .05 * big + .02 * say), (.012 * big, .05 * big - .02 * say, .04 * big + .02 * b), (-14 * say, 12 * say - 8 * big))
    feet(a)
    tail(a, 14 * b, 4 * big, 3.0, 1)
    return rest(a, 2 + 19 * say, .012 * big, 1 + .12 * say)


def sit():
    """On its haunches, like a hen, with the tail brought round so nobody treads on it."""
    a = Act(RIG, 8, loop=True)
    b, late = a.wave(3), a.wave(3, .12)
    go = a.keys((0, .8), (3.0, .85), (3.2, .1), (5.4, .1), (5.6, .8))
    col(a, -16 + .5 * b, 9 + .7 * b, 6 + .8 * late, 3, 9 - late, 0, 3 * a.wave(1, .2), US * go, -3 + 4 * a.wave(1), (0, -.02, -.285 + .004 * b))
    G.hands(a, (.004 * b, .012 * a.wave(1), .012 * b), (0, .012 * a.wave(1, .4), .012 * late), (4 * late, 6 * a.wave(2)))
    claw(claw(a, 'l', (.03, .20, .0), 4), 'r', (.03, .16, 0), 4)
    a.notes.update(down=dict(l=[0, 0], r=[0, 0]))
    for i in range(9):
        t = math.radians(-6 + 17 * i)
        a.aim(f'tail_{i + 1}', np.array([math.sin(t), math.cos(t), -.10 - .02 * i]) + V(0, 0, 1) * (.05 * np.sin(math.tau * (a.t / a.T - .08 * i)))[:, None])
    return rest(a, 1.5 + 1.5 * late, .012 * b)


# ---------------------------------------------------------------- once

def accept():
    """The arms cannot come to it, so all of it does."""
    a = Act(RIG, 1.9)
    go = a.keys((0, 0), (.12, -.15), (.47, 1), (.66, 1), (1.2, .1), (1.7, 0))
    smell = a.keys((0, 0), (.70, 0), (1.0, 1), (1.35, 1), (1.7, 0))
    sniff = np.sin(math.tau * a.t * 6) * smell
    col(a, 9 * go, 9 * go, 2 - 4 * go + 10 * smell, 10 * smell, 4 + 14 * smell + 3 * sniff, 0, 2 * go, US * (1 - .75 * go) * (1 - .8 * smell), -3, (0, .05 * go, -.012 - .055 * go))
    G.hands(a, (-.02 * go - .02 * smell, .09 * go + .03 * smell, .03 * go + .07 * smell), (-.02 * go - .02 * smell, .09 * go + .03 * smell, .03 * go + .07 * smell), (-22 * go, -22 * go))
    feet(a)
    tail(a, 0, 26 * go, 1.5, 1)
    rest(a, 2 + 8 * go * (1 - smell) + 3 * smell, .015 * sniff, 1 + .15 * smell)
    return G.ends(a, ref()).mark('touch', .5)


def happy():
    """The whole tail. It would knock over a shelf if there were anything on it."""
    a = Act(RIG, 2.3)
    big = a.keys((0, 0), (.25, 1), (1.7, 1), (2.15, 0))
    wag = np.sin(9 * a.t) * big
    hop = np.maximum(0, np.sin(math.tau * (a.t - .2) * 1.7)) * big * (a.t > .2) * (a.t < 1.75)
    col(a, -4 * big, -5 * big, 2 - 6 * big, -5 * big, 4 - 12 * big + 6 * hop, -3 * wag, 9 * wag, US * (1 + .06 * big) - 8 * wag, -3 + 8 * wag, (.02 * wag, 0, -.012 + .055 * hop))
    G.hands(a, (.03 * big, .05 * big + .03 * np.sin(20 * a.t) * big, .06 * big + .03 * np.sin(20 * a.t) * big), (.03 * big, .05 * big - .03 * np.sin(20 * a.t) * big, .06 * big - .03 * np.sin(20 * a.t) * big), (-20 * big, -20 * big))
    feet(a, (0, 0, .05 * hop), (0, 0, .05 * hop), (22 * hop, 22 * hop))
    for i in range(9):
        a.turn(f'tail_{i + 1}', mul(twist(13 * np.sin(9 * a.t - .38 * i) * big), nod(-3 * big)))
    rest(a, 2 + 15 * big + 4 * hop, .03 * big, 1 + .25 * big)
    return G.ends(a, ref())


def upset():
    """It wants to put its hands over its eyes. It cannot get them there."""
    a = Act(RIG, 3.0)
    low = a.keys((0, 0), (.45, 1), (2.2, 1), (2.75, 0))
    try_ = a.keys((0, 0), (.6, 0), (.85, 1), (1.05, .6), (1.25, 1.1), (1.6, .8), (1.9, 0)) * 1.0
    col(a, 8 * low, 9 * low, 2 + 22 * low, 18 * low, 4 + 26 * low + 5 * try_, -2 * low, 0, US * (1 - .72 * low), -3 - 6 * low, (0, -.02 * low, -.012 - .085 * low))
    G.hands(a, (-.02 * try_, .05 * try_ + .01 * low, .13 * try_ - .02 * low), (-.02 * try_, .05 * try_, .13 * try_ - .02 * low), (-62 * try_ + 20 * low, -62 * try_ + 20 * low))
    feet(a)
    tail(a, 34 * low, -46 * low, 0, 1)
    rest(a, 1 - 1 * low, 0, 1 - .45 * low)
    return G.ends(a, ref())



def startle():
    a = Act(RIG, 1.7)
    j = a.keys((0, 0), (.08, 1), (.35, .85), (1.0, .4), (1.5, 0))
    pop = a.keys((0, 0), (.09, 1), (.26, 0))
    ring = np.sin(math.tau * a.t * 8) * np.exp(-a.t * 3.5) * (a.t > .06)
    col(a, -10 * j, -7 * j, 2 - 14 * j, -10 * j, 4 + 12 * j + 6 * ring, 2 * ring, 0, US * (1 + .08 * j), -3 + 8 * j, (0, -.06 * j, -.012 + .07 * pop))
    G.hands(a, (.06 * j, .02 * j, .11 * j + .02 * ring), (.06 * j, .02 * j, .11 * j - .02 * ring), (-60 * j, -60 * j))
    feet(a, (.02 * j, 0, .06 * pop), (.02 * j, 0, .06 * pop), (16 * pop, 16 * pop))
    tail(a, 0, 42 * j, 0, 1)
    rest(a, 2 + 16 * j, .04 * j, 1 + .35 * j)
    return G.ends(a, ref())


def own():
    """The card again. It says how old, and where found, and it says a name. It reads it to the end."""
    a = Act(RIG, 7.0)
    up = a.keys((0, 0), (.9, 1), (5.4, 1), (6.3, 0))
    line = a.keys((0, 0), (1.2, 0), (2.2, 1), (2.35, 0), (3.3, 1), (3.45, 0), (4.0, .55), (5.0, .55), (5.3, 0)) - .5
    think = a.keys((0, 0), (4.1, 0), (4.4, 1), (5.2, 1), (5.6, 0))
    col(a, -3 * up, -4 * up, 2 - 13 * up, -2 + 16 * up, 4 + 50 * up - 5 * think, 0, 0, US * (1 - up) + 10 * line * up, -3 + 5 * up + 12 * think, (0, -.01 * up, -.012))
    G.hands(a, (-.012 * up, .045 * up, .030 * up), (-.012 * up, .045 * up, .030 * up), (-26 * up, -26 * up))
    feet(a)
    tail(a, 10 * np.sin(math.tau * a.t / 7), -6 * up, 3.0, 1)
    a.turn('jaw', nod(2 + 2.5 * np.abs(np.sin(a.t * 9)) * up * (1 - think)))
    a.turn('card', nod(-34 * up))
    e = 1 + .15 * up
    for s in 'lr':
        a.size(f'ember_{s}', (e, e, e))
    a.size('ribs', (1 + .012 * np.sin(a.t * 2.2),) * 3)
    return G.ends(a.tidy(), ref())


def roar():
    """TAR. For two seconds it is what it was."""
    a = Act(RIG, 2.6)
    back = a.keys((0, 0), (.35, 1), (.50, 1), (.72, -.35), (1.75, -.25), (2.3, 0))
    out = a.keys((0, 0), (.40, .15), (.66, 1), (1.70, 1), (2.05, .1), (2.3, 0))
    full = a.keys((0, 0), (.42, 1), (.8, .8), (1.7, .2), (2.2, 0))
    shake = np.sin(math.tau * a.t * 11) * out
    col(a, -18 * back, -8 * back + 1.5 * shake, 2 - 14 * back + 6 * out, -10 * back - 2 * out, 4 + 10 * back - 15 * out + 1.5 * shake, 1.5 * shake, 0, US * (.55 - .15 * out) + 14 * np.sin(a.t * 3.4) * out, -3 + 3 * shake, (0, -.05 * back + .05 * out, -.012 - .06 * out + .02 * back))
    G.hands(a, (.08 * out, .02 * out, .08 * out + .02 * shake), (.08 * out, .02 * out, .08 * out - .02 * shake), (-46 * out, -46 * out))
    feet(a, (.02 * out, .02 * out, 0), (.02 * out, -.02 * out, 0))
    tail(a, 12 * np.sin(a.t * 5) * out, 30 * out - 34 * np.maximum(back, 0), 0, 1)
    rest(a, 2 + 8 * np.maximum(back, 0) + 36 * out + 2 * shake, .16 * full, 1 + .6 * out)
    return G.ends(a, ref())


ACTIONS = dict(idle=idle, walk=walk, wait=wait, talk=talk, sit=sit, accept=accept, happy=happy, upset=upset, startle=startle, own=own, roar=roar)
