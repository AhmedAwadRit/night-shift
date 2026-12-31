"""How Signal moves. It is steel: nothing in it bends but the leads, so what is alive is when it moves,
not how far. Three feet land one after another and then there is a rest. The set is heavy and arrives
late. One aerial is always held behind its ear, and what is on depends on where that aerial is."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
import gait as G  # noqa: E402
from flesh import V  # noqa: E402
from motion import Act, lean, mul, nod, turn, twist  # noqa: E402

RIG = None                              # given by mast.py
STEP = .42
US = 62                                 # how far round to its left the clerk is
CORD = [[f'cord_{i}' for i in range(1, 6)]]
PICTURES = ('card', 'blink', 'glad', 'wide', 'snow', 'hiss', 'rain', 'glove', 'line')
OUT = {'l': (1, .35, .1), 'r': (1, .35, .1), 'm': (0, -1, .1)}


def show(a, *what):
    """What is on: (from second, picture). 'noise' is snow that never stands still."""
    name = np.full(a.frames, PICTURES.index('card'))
    f = np.arange(a.frames)
    for at, n in sorted(what, key=lambda q: q[0]):
        later = a.t >= at - 1e-6
        name = np.where(later, np.where(f // 2 % 2 == 0, PICTURES.index('snow'), PICTURES.index('hiss')) if n == 'noise' else PICTURES.index(n), name)
    for i, n in enumerate(PICTURES):
        front = (name == i).astype(float)
        a.move(f'pic_{n}', (0 * a.t, .06 * (1 - front) if i == 0 else -.06 * front, 0 * a.t))
    return a


def lamp(a, on=None):
    """The red light on top: on for a bit more than half of the time, or as told."""
    if on is None:
        n = max(1, round(a.T / 1.6))
        on = (n * a.t / a.T) % 1 < .56
    k = np.where(np.broadcast_to(on, a.frames), 1.0, .25)
    a.size('beacon', (k, k, k))
    return a


def speak(a, v):
    """The speakers push the words out."""
    v = np.asarray(v, float) + 0 * a.t
    for s in 'lr':
        a.size(f'cup_{s}', (1 + 1.1 * v, 1 + .10 * v, 1 + .10 * v))
    return a


def feet(a, m=(0, 0, 0), l=(0, 0, 0), r=(0, 0, 0), pitch=(0, 0, 0)):
    for s, by, p in zip('mlr', (m, l, r), pitch):
        G.foot(a, s, by, p, pole=OUT[s])
    return a


def hang(a, sway=0.0, lift=0.0, damp=.3):
    """The lead behind it, and the ears on the set."""
    n = lambda x: np.broadcast_to(np.asarray(x, float), a.frames)
    for i, k in enumerate((.10, .20, .25, .25, .20)):
        a.turn(f'cord_{i + 1}', mul(twist(n(sway) * k), nod(-n(lift) * k)))
    a.loose(CORD, (2.2, 1.2), damp, .3)
    a.loose([['ear_l'], ['ear_r']], (6.5, 6.5), .10, .3)
    return a


def beat(a, n, sharp=6):
    """0 most of the time, a quick dip n times in the loop."""
    p = (n * a.t / a.T) % 1
    return np.exp(-p * sharp) * np.clip(p * 14, 0, 1)


def ref():
    if not ref.kept:
        ref.kept.append(idle())
    return ref.kept[0]


ref.kept = []


# ---------------------------------------------------------------- over and over

def idle():
    """There is a song on. The head knows it."""
    a = Act(RIG, 8, loop=True)
    song = beat(a, 10) * a.keys((0, .4), (1, 1), (4.6, 1), (5.2, 0), (6.2, 0), (7, .4))
    G.body(a, 1.5 + .6 * a.wave(2), 1.5, 3, 7 + 6 * song, 1.5 * a.wave(1), 5 * a.wave(1, .2), US + 5 * a.wave(1, .1), -7 + 2 * a.wave(1, .3), (.012 * a.wave(1), 0, -.010 - .008 * song))
    G.hands(a, (.010 * a.wave(1, .1), 0, .010 * song), (0, .012 * a.wave(1), .012 * a.wave(2)), (0, 3 * a.wave(2)))
    a.turn('arm_l_3', twist(5 * a.wave(1, .35)))
    feet(a)
    a.turn('dish', twist(55 * a.wave(1)))
    show(a, (2.3, 'blink'), (2.45, 'card'), (5.2, 'noise'), (5.5, 'card'), (6.6, 'blink'), (6.75, 'card'))
    speak(a, .22 * song)
    return hang(lamp(a), 8 * a.wave(1)).tidy()


def walk():
    """Left, middle, right, and a rest."""
    a = Act(RIG, 4 / 3, loop=True)
    u = 2 * a.t / a.T
    land = sum(np.exp(-((u - p) % 1) * 7) * np.clip(((u - p) % 1) * 12, 0, 1) for p in (.03, .28, .53))
    s = np.sin(math.tau * u)
    G.body(a, 5 + 1.5 * np.cos(math.tau * u), -1.5 + 1.2 * land, 2, 6 + 5 * a.follow(land, 3.2, .3), -3.4 * s, 3 * np.cos(math.tau * u), 16 + 3 * s, -4 + 3 * s, (.022 * s, .02, -.045 - .018 * land))
    G.hands(a, (.01 * s, .0, .012 * land), (.01, .05 * s, .020 * land), (0, 5 * s))
    G.walk(a, STEP, .60, (.085, .085), (12, 12), .0, times=2, pole=OUT['l'])
    p = (u - .25) % 1
    down, far = .60, 2 * STEP * .60
    st, sw = np.clip(p / down, 0, 1), np.clip((p - down) / (1 - down), 0, 1)
    e = sw * sw * (3 - 2 * sw)
    y = -.05 + far / 2 - np.where(p < down, st * far, far * (1 - e))
    G.foot(a, 'm', (0, y, np.where(p < down, 0, .10 * np.sin(math.pi * sw ** .8))), np.where(p < down, 0, 12 * np.sin(math.pi * sw)), pole=OUT['m'])
    a.turn('dish', twist(35 * a.wave(1)))
    show(a, (.9, 'blink'), (1.0, 'card'))
    speak(a, 0)
    return hang(lamp(a), 14 * s, 3 * land).tidy()


def wait():
    """It loses the picture, and looks for it with the aerial until it has it again."""
    a = Act(RIG, 7, loop=True)
    hunt = a.keys((0, 0), (1.6, 0), (2.4, 1), (3.0, .5), (3.6, 1.3), (4.3, .8), (5.0, .8), (6.2, 0))
    lost = a.keys((0, 0), (1.5, 0), (1.9, 1), (4.0, 1), (4.4, 0))
    tap = beat(a, 7, 9) * a.keys((0, 1), (1.3, 1), (1.7, 0), (5.6, 0), (6.4, 1))
    G.body(a, 1.5, 1.5 - 2 * hunt, 3 - 3 * lost, 7 - 9 * lost + 3 * tap, 1.5 * a.wave(1) - 3 * hunt, 5 * a.wave(1, .2), US - 14 * lost + 4 * a.wave(1), -7 + 16 * lost * np.sin(a.t * 2.2), (.012 * a.wave(1) + .02 * hunt, 0, -.010 + .006 * hunt))
    G.hands(a, (.13 * hunt, -.03 * hunt, .10 * hunt), (0, .012 * a.wave(1), .012 * a.wave(2)), (0, 3 * a.wave(2)))
    a.turn('arm_l_3', mul(lean(-22 * hunt), twist(40 * hunt * np.sin(a.t * 1.9))))
    feet(a, (0, 0, .045 * tap), pitch=(-14 * tap, 0, 0))
    a.turn('dish', twist(50 * a.wave(2) * (1 - .4 * lost)))
    show(a, (1.1, 'blink'), (1.25, 'card'), (1.9, 'noise'), (3.0, 'card'), (3.1, 'noise'), (4.1, 'line'), (4.2, 'wide'), (5.0, 'card'), (6.1, 'blink'), (6.25, 'card'))
    speak(a, .3 * lost * (np.sin(a.t * 40) > 0) * (a.t < 4))
    return hang(lamp(a), 8 * a.wave(1)).tidy()


def talk():
    """No mouth. The rings round its ears go in and out."""
    a = Act(RIG, 3, loop=True)
    say = a.keys((0, 0), (.10, 1), (.24, .25), (.36, .9), (.52, .1), (.66, .8), (.80, .2), (.92, 1), (1.12, 0), (1.45, 0), (1.55, .9), (1.70, .3), (1.84, 1), (2.0, .2), (2.16, .7), (2.36, 0))
    b = a.wave(1)
    G.body(a, 2.5, 1.5 + 1.0 * say, 3, 5 + 3.5 * a.follow(say, 4, .4), 1.5 * b, 5 + 3 * b, US + 4 + 4 * b, -6 + 5 * a.wave(1, .3), (.010 * b, .01, -.010))
    G.hands(a, (0, 0, .012 * say), (.02, .05 + .03 * b, .03 + .05 * say), (0, -6 * say))
    feet(a)
    a.turn('dish', twist(40 * b))
    show(a, (1.2, 'blink'), (1.35, 'card'))
    speak(a, say)
    return hang(lamp(a), 6 * b).tidy()


def sit():
    """Folded like a deck chair, watching what is on."""
    a = Act(RIG, 8, loop=True)
    b = a.wave(2)
    song = beat(a, 10) * a.keys((0, 1), (3.4, 1), (4.0, 0), (6.6, 0), (7.2, 1))
    G.body(a, -4 + .4 * b, 3, 4, 8 + 5 * song, 1.0 * a.wave(1), 4 * a.wave(1, .2), US - 8 + 6 * a.wave(1), -9 + 3 * a.wave(1, .3), (0, -.03, -.205))
    G.hands(a, (.01 * a.wave(1), 0, .01 * song), (.02, .06, -.02 + .012 * b), (0, 8))
    feet(a, (0, .24, .028 * song), (.06, .40, 0), (.06, .36, 0), (-10 * song, 0, 0))
    a.notes.update(down=dict(l=[0, 0], r=[0, 0]))
    a.turn('dish', twist(55 * a.wave(1)))
    show(a, (1.9, 'blink'), (2.05, 'card'), (4.2, 'rain'), (6.2, 'noise'), (6.4, 'card'))
    speak(a, .22 * song)
    lamp(a)
    # The lead goes off the seat behind it and down.
    for i, d in enumerate(((.10, .55, .25), (.15, .92, -.05), (.10, .55, -.80), (.12, .35, -.90), (.20, .85, -.30)), 1):
        a.aim(f'cord_{i}', np.array(d) + V(1, 0, 0) * (.05 * a.wave(1, .1 * i))[:, None])
    a.loose([['ear_l'], ['ear_r']], (6.5, 6.5), .10, .3)
    return a.tidy()


# ---------------------------------------------------------------- once

def accept():
    """The front aerial goes down under it and lifts it like a fork."""
    a = Act(RIG, 1.8)
    go = a.keys((0, 0), (.10, -.12), (.46, 1), (.62, 1), (1.1, .5), (1.6, 0))
    up = a.keys((0, 0), (.55, 0), (.95, 1), (1.6, 0))
    look = a.keys((0, 0), (.40, 1), (1.0, 1), (1.6, 0))
    G.body(a, 1.5 + 5 * go, 1.5 + 5 * go - 3 * up, 3, 7 + 10 * look - 6 * up, 0, 5 * go, US * (1 - .55 * look), -7 + 7 * look, (0, .03 * go, -.010 - .012 * go))
    G.hands(a, (0, 0, .02 * up), (-.06 * go, .10 * go, -.13 * go + .16 * up), (0, 10 * go - 24 * up))
    feet(a)
    a.turn('dish', twist(40 * go))
    show(a, (.34, 'wide'), (.8, 'blink'), (.92, 'card'))
    speak(a, .5 * a.keys((0, 0), (.95, 0), (1.05, 1), (1.2, .1), (1.32, .8), (1.5, 0)))
    hang(lamp(a))
    return G.ends(a, ref()).mark('touch', .5)


def happy():
    """And we're back."""
    a = Act(RIG, 2.4)
    big = a.keys((0, 0), (.30, 1), (1.7, .9), (2.2, 0))
    hop = np.maximum(0, np.sin(math.tau * (a.t - .22) * 1.9)) * big * (a.t > .22) * (a.t < 1.8)
    G.body(a, 1.5 - 2 * big, 1.5 - 4 * big, 3 - 5 * big, 7 - 14 * big + 5 * hop, 0, 5 * big, US * (1 + .06 * big), -7 + 12 * np.sin(math.tau * a.t * .95) * big, (0, 0, -.010 + .035 * hop))
    G.hands(a, (.12 * big, -.02 * big, .10 * big + .03 * hop), (.16 * big, -.04 * big, .26 * big + .05 * hop), (0, -46 * big))
    a.turn('arm_l_3', lean(-14 * big))
    feet(a, (0, 0, .05 * hop), pitch=(-14 * hop, 0, 0))
    a.turn('dish', twist(360 * a.keys((0, 0), (.3, 0), (1.7, 1), (2.4, 1))))
    show(a, (.16, 'line'), (.26, 'glad'), (1.95, 'blink'), (2.08, 'card'))
    speak(a, .8 * hop)
    lamp(a, (a.t * 5 % 1 < .55) | (a.t < .2) | (a.t > 2.0))
    hang(a, 10 * np.sin(math.tau * a.t), 8 * hop)
    return G.ends(a, ref())


def upset():
    """The picture goes. The set hangs from the neck, and both aerials with it."""
    a = Act(RIG, 2.9)
    low = a.keys((0, 0), (.45, 1), (2.0, 1), (2.65, 0))
    try_ = a.keys((0, 0), (1.25, 0), (1.4, 1), (1.6, 0))
    G.body(a, 1.5 + 4 * low, 1.5 + 7 * low, 3 + 9 * low - 5 * try_, 7 + 17 * low - 10 * try_, -2 * low, 5 * low, US * (1 - .12 * low), -7 - 9 * low, (0, -.01 * low, -.010 - .05 * low))
    G.hands(a, (.02 * low, -.05 * low, -.26 * low + .05 * try_), (.02 * low, -.10 * low, -.26 * low), (0, 48 * low))
    a.turn('arm_l_3', mul(lean(-30 * low), nod(-34 * low)))
    feet(a)
    a.turn('dish', nod(26 * low))
    show(a, (.12, 'noise'), (1.0, 'line'), (1.38, 'wide'), (1.52, 'noise'), (1.8, 'line'), (2.3, 'blink'), (2.5, 'card'))
    speak(a, .5 * low * (np.sin(a.t * 47) > .2) * (a.t < 1.0))
    lamp(a, (a.t < .15) | ((a.t > 1.38) & (a.t < 1.52)) | (a.t > 2.35))
    hang(a)
    return G.ends(a, ref())


def startle():
    """Every piece of metal on it, at once, outwards."""
    a = Act(RIG, 1.7)
    j = a.keys((0, 0), (.08, 1), (.35, .8), (1.0, .4), (1.5, 0))
    ring = np.sin(math.tau * a.t * 9) * np.exp(-a.t * 3.2) * (a.t > .06)
    G.body(a, 1.5 - 5 * j, 1.5 - 5 * j + 2 * ring, 3 - 4 * j, 7 - 12 * j + 6 * ring, 2 * ring, 6 * j, US * (1 + .1 * j), -7 + 7 * j + 4 * ring, (0, -.03 * j, -.010 + .03 * j))
    G.hands(a, (.16 * j, .02 * j, .06 * j + .02 * ring), (.20 * j, .02 * j, .20 * j + .02 * ring), (0, -40 * j))
    a.turn('arm_l_3', mul(lean(-18 * j), nod(10 * ring)))
    feet(a, (0, .05 * j, 0), (.03 * j, 0, 0), (.03 * j, 0, 0))
    a.turn('dish', nod(-30 * j + 14 * ring))
    show(a, (.06, 'wide'), (1.15, 'blink'), (1.3, 'card'))
    speak(a, a.keys((0, 0), (.08, 1.3), (.3, .3), (.6, 0)))
    lamp(a, (a.t < .9) | (a.t > 1.4))
    hang(a, 0, 22 * j)
    return G.ends(a, ref())


def own():
    """The weather, to nobody. Then lost property. It points."""
    a = Act(RIG, 6.6)
    on = a.keys((0, 0), (.7, 1), (5.4, 1), (6.2, 0))
    rain = a.keys((0, 0), (.8, 0), (1.2, 1), (2.9, 1), (3.3, 0))
    lost = a.keys((0, 0), (3.2, 0), (3.7, 1), (5.2, 1), (5.7, 0))
    say = np.abs(np.sin(math.tau * a.t * 2.3)) * np.abs(np.sin(math.tau * a.t * .61 + .5)) * on
    G.body(a, 1.5, 1.5 - 3 * on, 3 - 4 * on, 7 - 9 * on + 2 * say + 7 * lost, 2 * on, 8 * on, US * (1 + .05 * on), -7 + 8 * on - 14 * lost, (.01 * on, 0, -.010 + .006 * on))
    G.hands(a, (.03 * on, 0, .02 * on), (-.10 * rain + .02 * lost, -.02 * rain, (.36 + .06 * np.sin(a.t * 3)) * rain + .16 * lost), (0, -62 * rain - 30 * lost))
    feet(a)
    a.turn('dish', twist(45 * np.sin(math.tau * a.t / 6.6)))
    show(a, (.75, 'blink'), (.85, 'rain'), (3.25, 'line'), (3.35, 'glove'), (5.35, 'blink'), (5.5, 'card'))
    speak(a, .8 * say)
    lamp(a, (a.t % 1.65) < .92)
    hang(a, 6 * np.sin(a.t))
    return G.ends(a, ref())


def crackle():
    """Something wet. It shakes until the street's fuse goes."""
    a = Act(RIG, 3.0)
    k = np.clip(np.minimum(a.t / .10, (3.0 - a.t) / .5), 0, 1)
    f = np.arange(a.frames)
    r = lambda n, hold=2: (np.sin((f // hold + 1) * (12.9898 + n * 7.233)) * 43758.5453 % 1 * 2 - 1) * k
    G.body(a, 1.5 + 5 * r(1), 1.5 + 5 * r(2), 3 + 5 * r(3), 7 - 6 * k + 12 * r(4), 4 * r(5), 7 * r(6), US * (1 - .3 * k) + 24 * r(7, 3), -7 + 16 * r(8), (.022 * r(9), .022 * r(10), -.010 - .03 * k + .015 * r(11)))
    G.hands(a, (.12 * k + .08 * r(12), .04 * r(13), .06 * k + .10 * r(14)), (.14 * k + .09 * r(15), .06 * r(16), .16 * k + .12 * r(17)), (0, -30 * k + 30 * r(18)))
    a.turn('arm_l_3', mul(lean(-16 * k + 24 * r(19)), nod(22 * r(20))))
    feet(a, (0, .03 * r(21, 3), .035 * np.maximum(r(22, 3), 0)), (.02 * r(23, 3), 0, .03 * np.maximum(r(24, 3), 0)), (.02 * r(25, 3), 0, .03 * np.maximum(r(26, 3), 0)))
    a.notes.update(down=dict(l=[0, 0], r=[0, 0]))
    a.turn('dish', mul(twist(120 * r(27, 3)), nod(30 * r(28))))
    show(a, (.05, 'noise'), (.6, 'wide'), (.67, 'noise'), (1.1, 'line'), (1.2, 'noise'), (1.55, 'rain'), (1.62, 'noise'), (1.9, 'glove'), (1.97, 'noise'), (2.3, 'line'), (2.65, 'blink'), (2.8, 'card'))
    speak(a, 1.2 * np.maximum(r(29), 0))
    lamp(a, (r(30) > 0) | (a.t > 2.7) | (a.t < .08))
    hang(a, 60 * r(31, 3), 14 * k)
    return G.ends(a, ref(), first=.10)


ACTIONS = dict(idle=idle, walk=walk, wait=wait, talk=talk, sit=sit, accept=accept, happy=happy, upset=upset, startle=startle, own=own, crackle=crackle)
