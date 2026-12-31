"""How Frost moves. It is heavy and in no hurry, it never blinks, its right knee is no good, and what
hangs from it hangs straight down and rings a little after everything it does."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
import gait as G  # noqa: E402
from flesh import V, unit  # noqa: E402
from motion import Act, lean, mul, nod, turn, twist  # noqa: E402

RIG = None                              # given by frost.py
STEP = .56
HANGS = [f'{n}_{q}' for n, qs in (('hem', 'flbr'), ('cape', 'flbr'), ('hair', 'lrb')) for q in qs] + [f'sleeve_{s}_{i}' for s in 'lr' for i in (1, 2)]
US = 54                                 # how far it looks round to its left, where the light is


def ice(a, hit=0.0, hz=3.0, damp=.13, flare=0.0):
    """Everything that hangs, and the splinters on its back. hit: a knock, as a height over time.
    flare: the curtains stand out from it, as hair does."""
    flare = np.broadcast_to(flare, a.frames)
    G.dangle(a, HANGS, hz, damp)
    a.turn('beard_1', nod(-8 * flare)).loose([['beard_1', 'beard_2']], (3.4, 2.6), .16)
    for b in HANGS:
        if b.startswith('sleeve'):
            continue
        q = {'f': nod(-1), 'b': nod(1), 'l': lean(1), 'r': lean(-1)}[b[-1]]
        ax = unit(q[1:])
        a.turn(b, turn(ax, 24 * flare * (1.3 if b.startswith('hem') else 1)))
    hit = np.broadcast_to(np.asarray(hit, float), a.frames)
    for i in range(1, 6):
        d = (a.follow(hit, 7.5 - .5 * i, .07) - hit) * 130
        a.turn(f'cry_{i}', mul(nod(d), lean(d * (.5 if i % 2 else -.5))))
    return a


def ref():
    if not ref.kept:
        ref.kept.append(idle())
    return ref.kept[0]


ref.kept = []


# ---------------------------------------------------------------- over and over

def idle():
    """It breathes, slow and deep, and listens to the freezers."""
    a = Act(RIG, 8, loop=True)
    b, late = a.wave(2), a.wave(2, .12)
    look = US * a.keys((0, .55), (2.4, .6), (3.4, .1), (5.6, .05), (6.8, .5))
    G.body(a, -1.2 + .4 * b, -1.4 - 1.5 * b, 1 + .8 * late, 2 + .9 * late, 1.2 * a.wave(1), 2 * a.wave(1, .2), look, 2 * a.wave(1, .4), (.012 * a.wave(1), 0, .006 * b))
    G.hands(a, (.004 * b, .004 * late, .010 * late), (.006 * b, .004 * late, .012 * b))
    G.stand(a)
    for i in range(1, 6):
        a.turn(f'cry_{i}', nod(-.6 * a.wave(2, .05 * i)))
    G.dangle(a, HANGS, 2.2, .2)
    a.loose([['beard_1', 'beard_2']], (2.4, 1.9), .2)
    return a.tidy()


def walk():
    """The weight goes over to one side, the other leg is brought round; on the right knee it does not
    stay longer than it must. After each step the ice comes to rest a moment later than the rest of it."""
    a = Act(RIG, .8, loop=True)
    u = a.t / a.T
    s = np.sin(math.tau * (u + .02))                         # + : over the left leg
    fall = np.cos(math.tau * 2 * (u - .10))                  # each landing
    sore = np.maximum(0, np.cos(math.tau * (u - .62)))       # standing on the right one
    G.body(a, 5 + 1.0 * fall, -2 - 1.4 * np.cos(math.tau * 2 * (u - .16)), -1, 1 + 2.0 * np.cos(math.tau * 2 * (u - .22)), -7.0 * s + 2.0 * sore, 9 * np.cos(math.tau * (u - .02)), 5 * s, 4.5 * s,
           (.055 * s, .02, -.066 - .014 * fall - .022 * sore))
    swing = np.cos(math.tau * (u - .5))
    G.hands(a, (.02, .16 * swing, .03 * np.abs(swing)), (.03, -.20 * swing, .04 * np.abs(swing)), (-8 * swing, 8 * swing))
    G.walk(a, STEP, .55, (.085, .055), (18, 9))
    return ice(a, .018 * fall, 4.6, .2).tidy()


def wait():
    """It looks at whoever is late. Nobody has ever been so patient."""
    a = Act(RIG, 7, loop=True)
    b, late = a.wave(2), a.wave(2, .12)
    shift = a.keys((0, 0), (2.6, .1), (3.4, 1), (5.6, .95), (6.4, .1))
    look = US * a.keys((0, 1), (2.2, 1.05), (2.9, .5), (3.6, .55), (4.6, 1.1), (6.2, 1))
    G.body(a, -1.0 + .4 * b, -1.2 - 1.5 * b + 2 * shift, 1 + .8 * late, 3 + .9 * late + 3 * shift, 1 - 4.0 * shift, 3 + 2 * a.wave(1, .2), look, -3 + 5 * shift, (.008 + .045 * shift, 0, .006 * b - .010 * shift))
    tap = np.maximum(0, np.sin(math.tau * a.t * 1.6)) ** 2 * a.keys((0, 0), (3.9, 0), (4.2, 1), (5.3, 1), (5.6, 0))
    G.hands(a, (.004 * b, .012 * shift, .012 * late + .02 * shift), (.010 * shift, .02 * shift, .012 * b), (-14 * tap, 0))
    G.stand(a)
    return ice(a, 0, 2.2, .2).tidy()


def talk():
    """A voice from far back in the cave. The beard moves; the hand says how cold it was."""
    a = Act(RIG, 3, loop=True)
    b = a.wave(1)
    say = a.keys((0, 0), (.20, 1), (.50, .3), (.75, 1), (1.05, .1), (1.45, .9), (1.75, .4), (2.0, .8), (2.4, .05))
    hand = a.keys((0, 0), (.5, 1), (1.0, .75), (1.45, 1.1), (2.2, .2), (2.6, 0))
    G.body(a, -1 - 1.5 * hand, -1 - 1.2 * b, 1 - 2 * say, 2 - 5 * say + 2 * hand, 1.5 * b, 5 * hand, US * (.9 + .12 * a.wave(1, .3)), 3 * a.wave(1, .15), (0, 0, .004 * b))
    G.hands(a, (.10 * hand, .06 * hand, .15 * hand), (.01 * hand, .02 * hand, .01 * b), (-26 * hand, 0))
    G.stand(a)
    a.turn('beard_1', nod(-13 * say)).turn('beard_2', nod(-7 * say))
    return ice(a, 0, 2.6, .2).tidy()


def sit():
    """The bench is glad when it is over. Both hands on the knees, one of them on the right one."""
    a = Act(RIG, 7, loop=True)
    b, late = a.wave(2), a.wave(2, .12)
    rub = a.keys((0, 0), (3.0, 0), (3.5, 1), (5.6, 1), (6.2, 0))
    G.body(a, 4 + .4 * b, 5 - 1.6 * b + 4 * rub, 2 + .8 * late, 2 + late + 7 * rub, -2 * rub, 3 - 7 * rub, US * (.9 - 1.1 * rub), 0, (0, .03, .035 + .004 * b))
    G.hands(a, (-.12, .02, -.04 + .006 * late), (-.26, .34 + .02 * rub * a.wave(14), .20 + .02 * rub * a.wave(14, .25)), (6, -34), (1, .4, -.2))
    G.stand(a, (.03, .30, 0), (.03, .34, 0), pole=(.35, -1, .8))
    a.notes.update(down=dict(l=[0, 0], r=[0, 0]))
    return ice(a, 0, 2.2, .2).tidy()


def mop():
    """It goes nice and hard. The sleeve is the broom."""
    a = Act(RIG, 2, loop=True)
    x, late = a.wave(1), a.wave(1, .10)
    G.body(a, 12 + 1.5 * a.wave(2), 9 - 1.5 * a.wave(2, .1), 2, -6, -5 * late, 17 * x, 6 + 10 * late, 2 * late, (.05 * x, -.07, -.075 - .012 * a.wave(2)))
    G.hands(a, (-.06 + .10 * x, .05, -.13 - .02 * a.wave(2)), (-.10 - .10 * x, .22, -.02 - .02 * a.wave(2)), (24, 10))
    G.stand(a, (.05, .10, 0), (.05, -.10, 0))
    return ice(a, 0, 3.4, .16).tidy()


# ---------------------------------------------------------------- once

def accept():
    """Both hands, and very gently: it knows what happens to things."""
    a = Act(RIG, 1.8)
    go = a.keys((0, 0), (.12, -.08), (.48, 1), (.68, 1), (1.2, .12), (1.65, 0))
    near = a.keys((0, 0), (.60, 0), (1.05, 1), (1.4, .85), (1.8, 0))
    G.body(a, -1 + 6 * go, -1 + 6 * go - 3 * near, 1, 2 + 7 * near - 3 * go, 0, -4 * go, US * (.55 - .25 * go), 2 * near, (0, .02 * go, -.012 * go))
    G.hands(a, (-.20 * go - .10 * near, .06 * go - .05 * near, .03 * go + .10 * near), (-.30 * go - .16 * near, .34 * go + .10 * near, .26 * go + .14 * near), (-10 * go, -20 * go), None)
    G.stand(a)
    ice(a, .01 * go, 3.0, .14)
    return G.ends(a, ref()).mark('touch', .5)


def happy():
    """Two jumps, and all of it rings."""
    a = Act(RIG, 2.0)
    up = a.keys((0, 0), (.16, -.55), (.36, 1), (.56, -.45), (.74, .75), (.94, -.35), (1.16, .06), (1.4, 0))
    arms = np.clip(a.keys((0, 0), (.14, 0), (.40, 1), (.95, .85), (1.45, 0)), 0, 1)
    air = np.maximum(up, 0) * .135
    G.body(a, 3 * np.maximum(-up, 0), -4 * arms, -4 * arms, -8 * arms, 5 * np.sin(math.tau * a.t * 1.6) * arms, 6 * arms, US * (.55 + .5 * arms), 7 * np.sin(math.tau * a.t * 1.6) * arms, (0, 0, air + .11 * np.minimum(up, 0)))
    G.hands(a, (.10 * arms, -.06 * arms, .62 * arms), (.10 * arms, .10 * arms, .92 * arms), (-60 * arms, -100 * arms), (1, .3, .2))
    G.stand(a, (0, 0, air), (0, 0, air), (24 * np.maximum(up, 0), 20 * np.maximum(up, 0)))
    ice(a, .5 * air, 3.4, .10, .8 * np.maximum(-a.follow(up, 2.6, .2), 0))
    return G.ends(a, ref()).mark('sound:thud', [.56, .94])


def upset():
    """Warm. It draws everything in, away from it, and looks at what is coming off its own hand."""
    a = Act(RIG, 2.8)
    shut = a.keys((0, 0), (.24, 1), (1.9, .95), (2.4, .1), (2.8, 0))
    see = a.keys((0, 0), (.7, 0), (1.05, 1), (1.8, 1), (2.3, 0))
    cold = np.sin(math.tau * a.t * 9) * shut
    G.body(a, -5 * shut, 11 * shut, 6 * shut, 12 * shut + 6 * see, -4 * shut + .8 * cold, -7 * shut + 5 * see, US * (.55 + .2 * shut), 6 * see, (0, -.05 * shut, -.055 * shut))
    G.hands(a, (-.26 * shut + .05 * see, -.02 * shut, .16 * shut + .14 * see + .004 * cold), (-.38 * shut, .30 * shut, .42 * shut + .005 * cold), (-34 * see, -40 * shut), None)
    G.stand(a)
    ice(a, .0012 * cold, 4.0, .1, -.25 * shut)
    return G.ends(a, ref())


def startle():
    """All of it stands on end."""
    a = Act(RIG, 1.7)
    j = a.keys((0, 0), (.09, 1), (.30, .8), (.9, .55), (1.5, 0))
    pop = a.keys((0, 0), (.07, 1), (.22, .1), (.4, 0))
    G.body(a, -7 * j, -6 * j, -3 * j, -4 * j, 0, 6 * j, US * (.55 + .4 * j), 0, (0, -.05 * j, .05 * pop - .03 * j))
    G.hands(a, (.16 * j, .06 * j, .02 * j), (.12 * j, .16 * j, .34 * j), (-40 * j, -60 * j), (1, .3, .2))
    G.stand(a, (0, 0, .05 * pop), (0, 0, .05 * pop))
    ice(a, .06 * pop, 5.0, .10, a.follow(j, 3.4, .16))
    return G.ends(a, ref())


def own():
    """There is a place in its side where the ice is clear. It looks to see whether they are still there."""
    a = Act(RIG, 6.4)
    go = a.keys((0, 0), (1.1, 1), (4.8, 1), (5.9, 0))
    pat = a.keys((0, 0), (1.5, 0), (1.8, 1), (2.2, .1), (2.6, 1), (3.0, .1), (4.4, .3), (4.9, 0))
    b = np.sin(math.tau * a.t * .28)
    G.body(a, -1 - 1 * go, -1 + 7 * go - 1.2 * b, 1 + 6 * go, 2 + 19 * go, 2 * go, 3 * go, US * (.55 + .12 * go), -6 * go, (0, 0, -.008 * go + .004 * b))
    G.hands(a, (-.045 * go - .05 * pat, -.02 * go, -.095 * go + .008 * b), (0, .01 * go, .01 * b), (-10 * go, 0), None)
    G.stand(a)
    ice(a, 0, 2.2, .2)
    return G.ends(a, ref()).mark('touch', 1.8).mark('release', 4.9)


def stamp():
    """Left, right, left: on the floor, on the heat, on whoever brought it. The rest of it cannot keep up."""
    a = Act(RIG, 3.2)
    hits = [.34, .72, 1.10, 1.48, 1.86, 2.24]
    lift = {'l': 0 * a.t, 'r': 0 * a.t}
    knock, over = 0 * a.t, 0 * a.t
    for i, h in enumerate(hits):
        s, k = 'lr'[i % 2], 1 - .09 * i
        q = np.clip((a.t - (h - .30)) / .30, 0, 1)
        up = np.sin(math.pi * q ** 1.5) * (a.t < h)
        lift[s] = lift[s] + .26 * k * (1 if s == "l" else .8) * up
        over = over + (-1 if s == 'l' else 1) * k * up
        knock = knock + k * np.where(a.t >= h, np.exp(-(a.t - h) / .05), 0)
    fists = a.keys((0, 0), (.25, 1), (2.2, .9), (2.8, 0))
    shake = np.sin(math.tau * a.t * 9) * fists
    G.body(a, 2 * fists, 4 * fists + 3 * knock, 0, -4 * fists + 5 * knock, -9 * over + 1.2 * shake, 7 * over, US * (.55 + .3 * fists), -6 * over, (-.075 * over, 0, -.05 * fists - .045 * knock + .02 * np.abs(over)))
    beat = np.abs(over)
    G.hands(a, (.04 * fists, .04 * fists, .22 * fists + .22 * beat - .12 * knock), (.04 * fists, .30 * fists, .42 * fists + .22 * beat - .12 * knock), (-20 * fists, -60 * fists), (1, .3, .1))
    G.stand(a, (.03 * np.minimum(lift["l"] / .1, 1), .15 * np.minimum(lift["l"] / .1, 1), lift["l"]), (0, .04 * np.minimum(lift['r'] / .1, 1), lift['r']), (30 * lift['l'] / .2 * .5, 10 * lift['r'] / .2))
    ice(a, .035 * knock, 4.4, .09, .35 * a.follow(knock, 4.5, .2))
    return G.ends(a, ref()).mark('sound:thud', hits)


ACTIONS = dict(idle=idle, walk=walk, wait=wait, talk=talk, sit=sit, mop=mop, accept=accept, happy=happy, upset=upset, startle=startle, own=own, stamp=stamp)
