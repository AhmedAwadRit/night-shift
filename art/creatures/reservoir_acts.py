"""How Reservoir moves. Everything in it is late: the top of it stops, then the middle, then what it
stands in, and last of all Alan. There is no limb in it that decides; it leans and the water follows."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
from flesh import V, along, soft, unit  # noqa: E402
from motion import Act, lean, mul, nod, turn, twist  # noqa: E402

RIG = None              # given by reservoir.py
STRIDE = 4 * .42        # four of its prints
HEM, WEEDS, BUBS = 8, 3, 6
LONG = .47              # Alan, nose to tail
JOINTS = (.10, .27, .43, .58, .73, .88)


class Way:
    """A line through water, in even steps. around: it closes on itself."""

    def __init__(self, points, around=True, fine=400):
        p = np.asarray(points, float)
        if around:
            n = len(p)
            q = along(np.concatenate([p[-2:], p, p[:3]]), np.linspace(2 / (n + 4), (n + 2) / (n + 4), fine + 1))
        else:
            q = along(p, np.linspace(0, 1, fine + 1))
        self.p, self.around = q, around
        self.d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        self.L = self.d[-1]

    def at(self, d):
        d = np.asarray(d, float)
        if self.around:
            return np.stack([np.interp(d % self.L, self.d, self.p[:, k]) for k in range(3)], -1)
        first, last = unit(self.p[1] - self.p[0]), unit(self.p[-1] - self.p[-2])
        r = np.stack([np.interp(d, self.d, self.p[:, k]) for k in range(3)], -1)
        return r + np.minimum(d, 0)[..., None] * first + np.maximum(d - self.L, 0)[..., None] * last


AHEAD = V(.030, -.290, 1.09)     # where he hangs, nose to the front: there is just room for him
# Once round the lily's stalk, up under the shoulders and back to where he hung.
ROUND = Way([(.030, -.290, 1.09), (-.095, -.215, 1.13), (-.150, -.050, 1.18), (-.075, .080, 1.18), (.080, .070, 1.10), (.130, -.045, 1.03), (.085, -.195, 1.05)])


# Down the stalk to the church, once round its spire, and up again.
HIDE = Way([(.030, -.290, 1.09), (-.075, -.235, 1.02), (-.095, -.090, .84), (-.045, .060, .66), (.060, .085, .56), (.110, -.010, .50), (.040, -.105, .47), (-.075, -.060, .50), (-.080, .065, .60),
            (.020, .110, .78), (.115, .020, .94), (.100, -.160, 1.04)])
# The puddle it makes when it falls down.
POND = Way([(.030, -.290, .045), (-.230, -.330, .045), (-.390, -.080, .045), (-.250, .240, .045), (.080, .330, .045), (.370, .130, .045), (.330, -.190, .045)])


def swim(a, far, beat=1.6, wide=1.0, off=(0, 0, 0), pitch=0.0, way=ROUND, ahead=None, up=None):
    """Alan. far: laps he has done, over time; at whole laps he hangs in front, nose out, as straight as
    the belly lets him. beat: tail beats a second. off: drifting, pitch: nose up (+), in units over his
    length. up: how far this way lies above where it is drawn (a pool on its way back to being a body)."""
    ahead = AHEAD if ahead is None else V(*ahead)
    far = np.broadcast_to(far, a.frames) * 1.0
    beats = np.cumsum(np.broadcast_to(beat, a.frames)) / 30
    if a.loop:
        beats = beats * max(1, round(beats[-1])) / beats[-1]
    f = far % 1
    # How much he is hanging rather than going: his tail is still in the bend when his nose arrives.
    d = np.minimum(f, 1 - f) * way.L
    hang = 1 - soft(np.where(f < .5, d / .10, d / .16))
    hang = np.where((f > .5) & (d > .16), 0, hang)[:, None]
    s = np.array([0, *JOINTS, 1.02])
    P = []
    for q in s:
        go = way.at(f * way.L - q * LONG)
        still = np.broadcast_to(ahead, (a.frames, 3)) + V(-.10 * q * q, q * LONG, .015 * math.sin(math.pi * q))
        P.append(go * (1 - hang) + still * hang)
    P = np.array(P)
    if up is None:                                          # he goes where the chest goes
        R, T = a.carried('chest')
        P = np.einsum('fab,kfb->kfa', R, P) + T
    else:
        P = P + (0, 0, 1) * np.broadcast_to(up, a.frames)[:, None]
    d = unit(P[2] - P[0])
    side = unit(np.cross(d, (0, 0, 1)))
    o = np.stack([np.broadcast_to(x, a.frames) for x in off], -1)
    for k, q in enumerate(s):
        P[k] = P[k] + side * ((.004 + .042 * q ** 1.6) * wide * np.sin(math.tau * (beats - .72 * q)))[:, None] + o + (0, 0, 1) * (np.broadcast_to(pitch, a.frames) * (.45 - q))[:, None]
    for k in range(6):
        a.put(f'alan_{k + 1}', P[k + 1], P[k + 2] - P[k + 1] if k < 5 else P[k + 2] - P[k])
    return a


def fins(a, l=0, r=None, hz=1.5):
    """Breast fins row by themselves; l and r fold them back (-) or lift them out (+)."""
    r = l if r is None else r
    n = max(1, round(hz * a.T)) if a.loop else hz * a.T
    for b, x, k, late in (('fin_l', l, 1, 0), ('fin_r', r, -1, .5)):
        row = a.wave(n, late)
        a.turn(b, mul(turn((0, 1, 0), -k * (x + 16 * row)), twist(k * (8 * a.wave(n, late + .25) + .25 * np.asarray(x)))))
    return a


def rings(a, wide=.026, hz=.42, down=.17, squash=0.0):
    """Swellings that run down it like the ones in a hose."""
    n = max(1, round(hz * a.T)) if a.loop else hz * a.T
    for i in range(1, 8):
        s = wide * (1.15 if i < 4 else .9 if i < 6 else .55) * a.wave(n, (8 - i) * down)
        a.size(f'w_{i}', (1 + s + squash, 1 + s * .8 + squash, 1 + 0 * a.t))
    return a


def hem(a, wide=.016, hz=.3, back=0.0, spread=0.0, side=0.0):
    """The edge of what it stands in, creeping out and in. back: dragged behind it, spread: how much
    further out all round."""
    n = max(1, round(hz * a.T)) if a.loop else hz * a.T
    for i in range(HEM):
        g = math.tau * i / HEM
        o = V(math.sin(g), -math.cos(g), 0)
        r = wide * (a.wave(n, i * .37) + .5 * a.wave(2 * n, i * .61)) + spread
        drag = np.maximum(0, o[1]) * back - .35 * np.maximum(0, -o[1]) * back
        a.move(f'hem_{i + 1}', (o[0] * r + side, o[1] * r + drag, 0 * a.t))
    return a


def weed(a, back=0.0, side=0.0, wide=6.0, hz=.24):
    n = max(1, round(hz * a.T)) if a.loop else hz * a.T
    for i in range(1, WEEDS + 1):
        for k in range(3):
            late = i * .23 + k * .16
            a.turn(f'weed_{i}_{k + 1}', mul(nod(-back * (.4, .7, .9)[k] + wide * .7 * (.5, .9, 1.3)[k] * a.wave(n, late)), lean(side * (.4, .7, .9)[k] + wide * (.5, .9, 1.3)[k] * a.wave(n, late + .3))))
    return a


def air(a, quick=1.0, back=0.0):
    """Bubbles go up. Each takes its own time, and none is there when the loop closes on it."""
    for i in range(1, BUBS + 1):
        at = RIG.head[RIG.i[f'bub_{i}']]
        laps = max(1, round(a.T * quick * (.26 + .05 * (i % 3)))) if a.loop else a.T * quick * .3
        u = (a.t / a.T * laps + i * .173) % 1
        z = .30 + 1.32 * u ** 1.15
        x = at[0] * .8 + .022 * np.sin(math.tau * (u * 3 + i * .3)) * (1 - .3 * u)
        y = at[1] - .02 + .018 * np.cos(math.tau * (u * 2.4 + i * .2)) - .06 * u
        a.move(f'bub_{i}', (x - at[0], y - at[1], z - at[2]))
        a.size(f'bub_{i}', np.clip(np.minimum(u / .05, (1 - u) / .03), .02, 1)[:, None] * (.75 + .5 * u)[:, None])
    return a


def drips(a, every=(1, 1, 1), late=(.10, .55, .32), rise=0.0):
    """From the left elbow, the right one, and the fingers. A drop gathers, lets go, and is gone."""
    for i in range(3):
        b = f'drip_{i + 1}'
        n = every[i]
        u = ((a.t / a.T * n - late[i]) % 1) * a.T / n if a.loop else a.t - late[i]
        grow, fall = np.clip(u / .7, 0, 1), np.maximum(0, u - .75)
        z = -4.9 * fall ** 2
        h = RIG.head[RIG.i[b]][2] + .02
        gone = (h + z < .015) | (u < 0)
        a.move(b, (0 * a.t, 0 * a.t, np.maximum(z, -h + .02) + rise))
        a.size(b, np.where(gone, .02, .25 + .75 * grow)[:, None] * (1, 1, 1) * np.stack([1 - .25 * np.clip(fall * 5, 0, 1), 1 - .25 * np.clip(fall * 5, 0, 1), 1 + .7 * np.clip(fall * 5, 0, 1)], -1))
    return a


def leaf(a, n=0.0, l=0.0, wide=4.0, hz=.3):
    """The leaf and the flower ride on top of it, and are the last to hear about anything."""
    k = max(1, round(hz * a.T)) if a.loop else hz * a.T
    a.turn('pad', mul(nod(n + wide * a.wave(k, .2)), lean(l + wide * .8 * a.wave(k, .55)), twist(5 * a.wave(max(1, k // 2), .1))))
    a.turn('bloom', mul(nod(-.4 * n + 3 * a.wave(k, .45)), lean(-.4 * np.asarray(l) + 4 * a.wave(k, .8))))
    return a


def trunk(a, hips=0, chest=0, neck=0, head=0, side=0, turn_=0, up=0.0, on=0.0):
    """Lean, bottom to top; the skirt gives way the other way, so that it stands where it stood."""
    side, turn_ = np.asarray(side, float), np.asarray(turn_, float)
    a.move('hips', (0 * a.t, 0 * a.t + on, 0 * a.t + up))
    a.turn('hips', mul(nod(hips), lean(.4 * side), twist(.2 * turn_)))
    a.turn('chest', mul(nod(chest), lean(.4 * side), twist(.3 * turn_)))
    a.turn('neck', mul(nod(neck), lean(.2 * side), twist(.2 * turn_)))
    a.turn('head', mul(nod(head), lean(.3 * side), twist(.3 * turn_)))
    a.turn('skirt_1', nod(-.9 * np.asarray(hips, float)))
    return a


def hold(a, l=(0, 0, 0), r=(0, 0, 0), turn_l=0, turn_r=0):
    """Where its hands are, from where they rest behind and before it: out, forward, up."""
    for s, d, k, w in (('l', l, 1, turn_l), ('r', r, -1, turn_r)):
        d = [np.broadcast_to(x, a.frames) for x in d]
        if s == 'l':                                        # it lies on the back
            d[1] = d[1] + .048
        # led by the chest, so it leans with it
        R, T = a.carried('chest')
        at = RIG.head[RIG.i[f'arm_{s}_3']]
        goal = np.einsum('fab,b->fa', R, at) + T + np.stack([k * d[0], -d[1], d[2]], -1)
        a.reach(f'arm_{s}_1', f'arm_{s}_2', goal, (k * .9, .5, -.35))
        a.turn(f'arm_{s}_3', mul(nod(-w), twist(0)))
    return a


# ---------------------------------------------------------------- over and over

def lap(a, *points):
    """How many rounds Alan has done, over time. Never backwards, and no corners."""
    x = np.interp(a.t, *zip(*points))
    n = 5
    k = np.hanning(2 * n + 3)[1:-1]
    return np.convolve(np.pad(x, n, 'edge'), k / k.sum(), 'valid')


def quick(x):
    """More tail for more speed."""
    return 1.2 + 2.6 * np.clip(np.gradient(x) * 30 / .8, 0, 1.6)


def idle():
    """Nothing happens, wetly. It breathes down its own length; now and then Alan does his round."""
    a = Act(RIG, 8, loop=True)
    b, late = a.wave(2), a.wave(2, .14)
    trunk(a, .6 * b, -.8 * b, .6 * late, 1.4 * late, 1.2 * a.wave(1), 2 * a.wave(1, .3))
    hold(a, (0, .003 * b, .008 * b), (0, .008 * late, .010 * late), 2 * b, 2 * late)
    rings(a)
    hem(a)
    weed(a)
    leaf(a)
    air(a)
    drips(a, (2, 1, 1))
    fins(a)
    x = lap(a, (0, 0), (4.6, 0), (5.2, .10), (6.8, .90), (7.5, 1), (8, 1))
    return swim(a, x, quick(x), 1.0, (0, .006 * a.wave(3), .030 * a.wave(1, .1)), .05 * a.wave(1, .4))


def walk():
    """It carries itself like a full bowl: the top quite still, the feet of it running underneath. Water
    has knees when it hurries, one on the left and one on the right."""
    a = Act(RIG, 1, loop=True)
    a.notes.update(stride=STRIDE)
    two, four = a.wave(2), a.wave(4)
    trunk(a, 5 + .8 * four, -3 - .6 * a.wave(4, .15), -1, -3 + .8 * a.wave(4, .3), 1.6 * two, 3 * two, .006 * a.wave(4, .1))
    hold(a, (0, -.01 + .006 * four, .006 * four), (0, .01 + .006 * a.wave(4, .2), .008 * a.wave(4, .2)), 0, 0)
    rings(a, .022, 2, .20)
    # The surge: each side swells forward in turn, hits the floor, and runs out behind.
    for i in range(HEM):
        g = math.tau * i / HEM
        x, y = math.sin(g), -math.cos(g)
        own = a.wave(2, .5 if x < -.01 else 0) if abs(x) > .01 else .4 * four
        go, up = np.maximum(own, -.3), np.maximum(a.wave(2, (.5 if x < -.01 else 0) - .12), 0) ** 2
        front, back = max(0, -y), max(0, y)
        a.move(f'hem_{i + 1}', (x * (-.045 + .030 * go), .050 * back + .060 * back * a.wave(4, .2 + .1 * abs(x)) * .5 - .075 * go * (front + .3) + .050 * front, (.030 * front + .012) * up))
    for b, k in (('w_1', 1.0), ('w_2', .55)):
        a.move(b, (.020 * k * two, .012 - .010 * k * np.abs(two), 0 * a.t))
    a.turn('skirt_1', twist(4 * two))
    weed(a, 16, 3 * two, 4, 2)
    leaf(a, -4, 0, 3, 2)
    air(a, 1)
    drips(a, (1, 1, 1), (.1, .6, .4))
    fins(a, -8, None, 2)
    swim(a, 0 * a.t, 3, 1.5, (0, .030 + .010 * a.wave(1), .010 * a.wave(1, .2)), .02 + .02 * a.wave(1, .5))
    return a.mark('step_l', [0, .5]).mark('step_r', [.25, .75])


def wait():
    """Its hand goes round on its belly. Alan looks out at whoever is late, and knocks."""
    a = Act(RIG, 6, loop=True)
    b, late = a.wave(2), a.wave(2, .15)
    bow = a.keys((0, 0), (1.2, .2), (2.2, 1), (3.8, .9), (4.8, .1))
    trunk(a, .5 * b, -.6 * b + 1.5 * bow, 1 + 2 * bow, 2 + 5 * bow + late, 1.5 * a.wave(1) + 2 * bow, 3 * a.wave(1, .2))
    r = a.wave(3), a.wave(3, .25)
    hold(a, (0, .004 * b, .010 * b), (-.022 * r[1], .010, .030 * r[0] - .01), 0, 6 * r[0])
    rings(a, .024)
    for i, k in ((4, .012), (5, .010), (3, .008)):        # where the hand is, the water follows it round
        a.size(f'w_{i}', (1 + k * r[0], 1 + k * r[1], 1 + 0 * a.t))
    hem(a)
    weed(a)
    leaf(a, 1.5 * bow, 2 * bow)
    air(a)
    drips(a, (1, 2, 1))
    knock = sum(np.exp(-((a.t - s) / .055) ** 2) for s in (2.55, 2.90, 5.05))
    fins(a, 4 * bow)
    return swim(a, 0 * a.t, 1.5 + 1.5 * (knock > .1), 1 - .2 * bow, (0, .012 * a.wave(2) - .030 * knock + .015, .040 * a.wave(1, .15) - .010), .05 * a.wave(1, .5) - .02 * bow)


def talk():
    """What it says comes up from below: swellings run up its throat, and bubbles, and the free hand
    shows how big. Alan, meanwhile, looks at you."""
    a = Act(RIG, 3, loop=True)
    b = a.wave(2)
    say = a.keys((0, 0), (.25, 1), (.55, .5), (.85, 1), (1.3, .2), (1.65, .9), (2.1, .7), (2.5, .05))
    hand = a.keys((0, 0), (.45, 1), (1.0, .8), (1.5, 1.1), (2.3, .25), (2.7, 0))
    trunk(a, 1 * b, -1.2 * b - 1.5 * say, -1.5 * say, -4 * say + 2 * a.wave(3), 2 * a.wave(1), -5 * hand)
    hold(a, (0, .004 * b, .008 * b), (.10 * hand, .085 * hand, .055 * hand + .010 * a.wave(3)), 0, -22 * hand)
    for i in range(1, 8):
        s = (.014, .020, .030, .042, .055, .11, .055)[i - 1] * say * a.wave(6, .13 * i) + .02 * (i > 4) * say
        a.size(f'w_{i}', (1 + s, 1 + s, 1 + 0 * a.t))
    hem(a)
    weed(a)
    leaf(a, -3 * say, 0, 4, .7)
    air(a, 3.0)
    drips(a)
    fins(a, 6 * say, None, 2)
    return swim(a, 0 * a.t, 1.7, .9, (0, .010 * a.wave(1), .020 * a.wave(1, .3)), .03 * a.wave(1, .6))


def sit():
    """It is put down like a bag of water: as wide as the bench lets it be, and over the edge a little."""
    a = Act(RIG, 6, loop=True)
    b, late = a.wave(2), a.wave(2, .16)
    y = .46
    a.move('pool', (0 * a.t, .03 + 0 * a.t, y - .005 + 0 * a.t))
    a.move('w_1', (0 * a.t, 0 * a.t, -.105 + 0 * a.t))
    a.move('skirt_1', (0 * a.t, 0 * a.t, .10 + 0 * a.t))
    trunk(a, 1 * b, 2 - 1 * b, 3 + late, 5 + 1.5 * late, 1.5 * a.wave(1), 2 * a.wave(1, .3), -.115 + .004 * b, .02)
    a.move('chest', (0 * a.t, 0 * a.t, -.155 + 0 * a.t))
    for i, (w, h) in enumerate(((1.12, .30), (1.42, .22), (1.45, .55), (1.15, .86), (1.05, .95)), 1):
        s = w + .020 * a.wave(2, (6 - i) * .16)
        a.size(f'w_{i}', (s, s * .96, h + 0 * a.t))
    a.size('town', (1.05 + 0 * a.t, 1.05 + 0 * a.t, .55 + 0 * a.t))
    hold(a, (.02, -.10, -.005 + .006 * b), (.0, -.02, -.03 + .008 * late), 0, 10)
    for i in range(HEM):       # the front of it hangs over the edge of the seat
        g = math.tau * i / HEM
        o = V(math.sin(g), -math.cos(g))
        n = a.wave(2, i * .37)
        over = max(0, -o[1]) ** 1.5
        a.move(f'hem_{i + 1}', (-.05 * o[0] + .010 * n * o[0], .11 * over + .008 * n * o[1] - .06 * max(0, o[1]), -(.15 + .012 * a.wave(2, .2 + i * .2)) * over))
        a.turn(f'hem_{i + 1}', nod(62 * over))
    weed(a, 0, 8, 5)
    leaf(a, 2)
    air(a)
    for i in range(1, BUBS + 1):
        a.size(f'bub_{i}', np.where(a.where(f'bub_{i}')[:, 2] < .62, .02, 1)[:, None] * V(1, 1, 1))
    drips(a, (1, 1, 1), (.2, .6, .4), -.12)
    fins(a)
    x = lap(a, (0, 0), (2.4, 0), (3.0, .10), (4.8, .90), (5.6, 1), (6, 1))
    swim(a, x, quick(x), 1, (0, 0 * a.t, .015 * a.wave(1)), .03 * a.wave(1, .4))
    a.notes.update(down=dict(l=[0, 0], r=[0, 0]))
    return a


def mop():
    """Somebody else would need a mop."""
    a = Act(RIG, 2, loop=True)
    x, late, later = a.wave(1), a.wave(1, .10), a.wave(1, .19)
    out = np.abs(a.wave(1, .02))
    trunk(a, 3 + 2 * a.wave(2), -2, 0, 4 - 2 * out, -5 * late, 10 * late, -.030 - .012 * a.wave(2, .1))
    a.turn('hips', lean(4 * x))
    a.turn('skirt_1', mul(twist(-26 * late), lean(-9 * x)))
    a.move('pool', (.13 * x, -.05 * a.wave(2, .12), 0 * a.t))
    a.turn('pool', twist(-34 * later)).turn('town', twist(26 * later)).move('town', (-.10 * x, 0 * a.t, 0 * a.t))
    a.move('w_2', (.06 * x, 0 * a.t, 0 * a.t))
    hold(a, (0, .01 * x, .01 * out), (.02, .02 + .01 * x, .01 * out), 0, 0)
    rings(a, .030, .5, .16)
    a.size('w_1', (1.10 + .05 * a.wave(2), 1.06 - .04 * a.wave(2), 1 + 0 * a.t))
    hem(a, .020, 1, 0, .035 + .015 * out)
    weed(a, 0, -30 * late, 5, 1)
    leaf(a, 0, 6 * later, 3, .5)
    air(a)
    drips(a)
    fins(a, 0, None, 1.5)
    return swim(a, 0 * a.t, 2, 1.2, (-.030 * late, .015 + .010 * a.wave(2), .012 * a.wave(1, .3)), .02 * a.wave(1, .5))


# ---------------------------------------------------------------- once

def still(a, wide=1.0, quick_=1.0):
    """What goes on whatever happens, starting as idle starts."""
    env = np.clip(np.minimum(a.t / .3, (a.T - a.t) / .3), 0, 1)
    ref = idle_start()
    for i in range(1, 8):
        s = .026 * (1.15 if i < 4 else .9 if i < 6 else .55) * np.sin(math.tau * (a.t * .375 * (1 + (quick_ - 1) * env) - (8 - i) * .17)) * (1 + (wide - 1) * env)
        s0 = ref.sizes[f'w_{i}'][0, 0] - 1
        e = np.clip(np.minimum(a.t, a.T - a.t) / .4, 0, 1)
        s = s * e + s0 * (1 - e)
        a.size(f'w_{i}', (1 + s, 1 + s, 1 + 0 * a.t))
    e = np.clip(np.minimum(a.t, a.T - a.t) / .5, 0, 1)
    for i in range(HEM):
        g = math.tau * i / HEM
        s = .016 * (np.sin(math.tau * (a.t * .3 - i * .37)) + .5 * np.sin(math.tau * (a.t * .6 - i * .61))) * e
        a.move(f'hem_{i + 1}', ref.shift[f'hem_{i + 1}'][0] * (1 - e)[:, None] + np.stack([math.sin(g) * s, -math.cos(g) * s, 0 * s], -1))
    for i in range(1, WEEDS + 1):
        for k in range(3):
            b, late = f'weed_{i}_{k + 1}', i * .23 + k * .16
            x = 6 * (.5, .9, 1.3)[k]
            n = lambda t, l: np.sin(math.tau * (t * .25 - l))
            a.turn(b, mul(nod(.7 * x * (n(a.t, late) * e + n(0, late) * (1 - e))), lean(x * (n(a.t, late + .3) * e + n(0, late + .3) * (1 - e)))))
    for i in range(1, BUBS + 1):       # they go up as in idle, only the ends have to meet
        b = f'bub_{i}'
        u0 = (i * .173) % 1
        laps = max(1, round(a.T * .3 * quick_))
        u = (u0 + a.t / a.T * laps) % 1
        at = RIG.head[RIG.i[b]]
        a.move(b, (at[0] * .8 + .022 * np.sin(math.tau * (u * 3 + i * .3)) * (1 - .3 * u) - at[0], -.02 + .018 * np.cos(math.tau * (u * 2.4 + i * .2)) - .06 * u, .30 + 1.32 * u ** 1.15 - at[2]))
        a.size(b, (np.clip(np.minimum(u / .05, (1 - u) / .03), .02, 1) * (.75 + .5 * u))[:, None])
    for i in range(3):
        b = f'drip_{i + 1}'
        a.move(b, ref.shift[b][0]).size(b, ref.sizes[b][0])
    return a


_ref = []


def idle_start():
    if not _ref:
        _ref.append(idle())
    return _ref[0]


def settle(a, *bones):
    """Bring bones that were posed by hand back to where idle has them at both ends."""
    ref, e = idle_start(), np.clip(np.minimum(a.t, a.T - a.t) / .25, 0, 1)
    e = e * e * (3 - 2 * e)
    for b in bones or [n for n in RIG.names if not n.startswith(('w_', 'hem_', 'weed_', 'bub_', 'drip_'))]:
        q0 = ref.pose[b][0] if b in ref.pose else V(1, 0, 0, 0)
        if b in a.pose or b in ref.pose:
            q = a.pose.get(b, np.tile(V(1, 0, 0, 0), (a.frames, 1)))
            q = np.where((q * q0).sum(-1, keepdims=True) < 0, -q, q)
            a.pose[b] = unit(q * e[:, None] + q0 * (1 - e)[:, None])
        if b in a.shift or b in ref.shift:
            a.shift[b] = a.shift.get(b, np.zeros((a.frames, 3))) * e[:, None] + (ref.shift[b][0] if b in ref.shift else 0) * (1 - e)[:, None]
    return a


def accept():
    """Both hands come round for it, and the water they are made of comes after. Alan is there first."""
    a = Act(RIG, 1.8)
    go = a.keys((0, 0), (.12, -.08), (.46, 1), (.66, 1), (1.15, .10), (1.6, 0))
    pull = a.keys((0, 0), (.62, 0), (1.05, 1), (1.35, .9), (1.8, 0))
    round_ = np.sin(math.pi * np.clip(go, 0, 1))
    trunk(a, 3 * go, 2 + 7 * go - 2 * pull, 2 * pull, 9 * pull - 3 * go, 2 * pull, 7 * go, -.012 * go)
    hold(a, (-.065 * go + .17 * round_ + .02 * pull, .69 * go - .05 * pull, .045 * go + .03 * pull), (-.115 * go, .085 * go - .05 * pull, -.140 * go), -14 * go, -10 * go)
    still(a, 1.8, 1.6)
    k = a.follow(np.maximum(go, 0), 1.6, .22) - np.maximum(go, 0)
    for i, w in ((4, .10), (5, .07), (3, .06)):
        a.size(f'w_{i}', (1 - w * k, 1 + w * k, 1 + 0 * a.t))
    leaf_(a, 5 * a.follow(go, 1.3, .25), -4 * pull)
    fins_(a, 10 * go)
    swim(a, 0 * a.t, 1.5 + 3 * (np.abs(np.gradient(go)) > .03), 1.2, (0, -.012 * go + .02 * pull, -.045 * go + .02 * pull), -.10 * go + .06 * pull)
    return settle(a).mark('touch', .5)


def leaf_(a, n, l=0):
    a.turn('pad', mul(nod(n), lean(l)))
    a.turn('bloom', mul(nod(-.4 * np.asarray(n)), lean(-.4 * np.asarray(l))))


def fins_(a, x, hz=2.0):
    for b, k, late in (('fin_l', 1, 0), ('fin_r', -1, .5)):
        a.turn(b, mul(turn((0, 1, 0), -k * (np.asarray(x) + 16 * np.sin(math.tau * (a.t * hz - late)))), twist(k * 8 * np.sin(math.tau * (a.t * hz - late - .25)))))


def happy():
    """The whole of it goes up and comes down with a splash. Alan does two rounds in the time of one, and
    when he is back in front he waves."""
    a = Act(RIG, 2.4)
    up = a.keys((0, 0), (.14, -.55), (.38, 1), (.60, .35), (.78, -.45), (1.0, .18), (1.25, 0))
    wave_ = a.keys((0, 0), (1.15, 0), (1.35, 1), (2.0, 1), (2.25, 0))
    trunk(a, -2 * up, -5 * up, -4 * up, -11 * up + 5 * wave_, 5 * np.sin(math.tau * a.t * 1.5) * np.clip(1 - a.t / 1.4, 0, 1), 10 * wave_, .150 * up)
    a.move('skirt_1', (0 * a.t, 0 * a.t, -.055 * up))
    lift = np.clip(a.keys((0, 0), (.16, 0), (.42, 1), (.95, .3), (1.3, 0)), 0, 1)
    hold(a, (.17 * lift, .30 * lift, .46 * lift), (.17 * lift, -.04 * lift, .30 * lift), 50 * lift, 50 * lift)
    still(a, 2.2, 3.0)
    late = [a.follow(up, 2.4 - .25 * i, .20) for i in range(8)]
    for i in range(1, 8):
        s = (-.24, -.20, -.14, -.10, -.09, -.08, -.05)[i - 1] * late[8 - i]
        a.size(f'w_{i}', (1 + s, 1 + s, 1 - s * 1.2))
    out = a.follow(np.maximum(-up, 0), 2.2, .20)
    for i in range(HEM):
        g = math.tau * i / HEM
        r = .16 * out * (1 + .4 * math.sin(i * 2.3))
        a.move(f'hem_{i + 1}', (math.sin(g) * r, -math.cos(g) * r, .02 * np.abs(out)))
    leaf_(a, -9 * a.follow(up, 1.8, .2), 6 * a.follow(up, 1.5, .2))
    a.size('bloom', (1 + .28 * lift)[:, None] * V(1, 1, 1))
    x = lap(a, (0, 0), (.12, .02), (1.02, 1.95), (1.15, 2), (2.4, 2))
    fins_(a, 0)
    a.turn('fin_l', turn((0, 1, 0), -(38 * wave_ + 26 * wave_ * np.sin(math.tau * a.t * 3))))
    swim(a, x, 1.5 + 3.5 * (a.t < 1.15), 1.1, (.03 * wave_, 0 * a.t, .02 * wave_), .06 * wave_)
    return settle(a).mark('sound:splash', .78)


def upset():
    """It closes: arms, shoulders, everything round the middle. The surface goes rough all over, and Alan
    goes down to the church and stays there until it is over."""
    a = Act(RIG, 2.8)
    shut = a.keys((0, 0), (.22, 1), (1.7, .92), (2.35, .15), (2.8, 0))
    back = a.keys((0, 0), (.20, 1), (.55, .75), (1.8, .7), (2.5, 0))
    trunk(a, -4 * back, 7 * shut - 3 * back, 5 * shut, 11 * shut, -4 * back, -8 * back, -.030 * shut, .03 * back)
    rough = np.sin(math.tau * a.t * 7) * shut
    hold(a, (.035 * shut, .60 * shut, .13 * shut + .004 * rough), (-.02 * shut, -.045 * shut, -.10 * shut + .004 * rough), -10 * shut, 0)
    still(a, 1, 1)
    for i in range(1, 8):
        s = .030 * shut * np.sin(math.tau * (a.t * 6.5 - i * .31)) - (.0, .02, .05, .07, .08, .05, .02)[i - 1] * shut
        a.size(f'w_{i}', (1 + s, 1 + s, 1 + 0 * a.t))
    for i in range(HEM):
        g = math.tau * i / HEM
        r = -.045 * shut + .014 * shut * np.sin(math.tau * (a.t * 5 + i * .43))
        a.move(f'hem_{i + 1}', (math.sin(g) * r, -math.cos(g) * r, .006 * shut * (1 + np.sin(math.tau * (a.t * 6 + i * .29)))))
    leaf_(a, -10 * back + 3 * rough, 9 * a.follow(back, 1.5, .2))
    fins_(a, -14 * shut, 3)
    d = lap(a, (0, 0), (.08, .02), (.62, .50), (1.75, .50), (2.6, .98), (2.8, 1))
    swim(a, d, 1.4 + 3 * (np.gradient(d) * 30 > .15), 1.0, (0, 0 * a.t, 0 * a.t), 0 * a.t, HIDE)
    return settle(a).mark('sound:choppy', .05)


def startle():
    """A slap from below: it stands up thin, hangs there, and falls back into itself."""
    a = Act(RIG, 1.9)
    up = a.keys((0, 0), (.10, 1), (.26, .85), (.46, -.5), (.68, .25), (.92, -.12), (1.2, 0))
    guard = a.keys((0, 0), (.14, 1), (1.05, .85), (1.7, 0))
    trunk(a, -5 * guard, -4 * guard + 3 * up, 0, 6 * guard - 8 * up, 0, 9 * guard, .13 * up, .02 * guard)
    a.move('skirt_1', (0 * a.t, 0 * a.t, -.05 * up))
    hold(a, (.07 * guard, .62 * guard, .10 * guard), (.02 * guard, -.02 * guard, .03 * guard), 10 * guard, 10 * guard)
    still(a, 1.5, 1.5)
    late = [a.follow(up, 3.0 - .28 * i, .20) for i in range(8)]
    for i in range(1, 8):
        s = (-.30, -.26, -.17, -.12, -.10, -.10, -.06)[i - 1] * late[8 - i]
        a.size(f'w_{i}', (1 + s, 1 + s, 1 - s * .9))
    for i in range(HEM):
        g = math.tau * i / HEM
        r = -.11 * a.follow(up, 2.1, .22) * (1 + .3 * math.sin(i * 1.9))
        a.move(f'hem_{i + 1}', (math.sin(g) * r, -math.cos(g) * r, .05 * np.maximum(up, 0) * (i % 2)))
    leaf_(a, 13 * a.follow(up, 1.9, .2), -8 * a.follow(up, 1.6, .2))
    fins_(a, 20 * guard, 3)
    x = lap(a, (0, 0), (.05, .05), (.62, .93), (.85, 1), (1.9, 1))
    swim(a, x, 1.5 + 4 * (a.t < .8), 1.2, (0, .02 * guard, 0 * a.t), .03 * guard)
    return settle(a).mark('sound:slosh', .46)


def own():
    """When nobody is looking it puts a hand flat on its own belly, and from the other side Alan comes and
    puts his nose against it."""
    a = Act(RIG, 6.2)
    go = a.keys((0, 0), (.9, 1), (4.6, 1), (5.7, 0))
    near = a.keys((0, 0), (1.5, 0), (2.4, 1), (4.2, 1), (5.0, 0))
    push = a.keys((0, 0), (2.3, 0), (2.5, 1), (2.8, .3), (3.3, 1), (3.6, .3), (4.2, .5), (4.7, 0))
    b = np.sin(math.tau * a.t * .3)
    trunk(a, -1.5 * go, 4 * go + .6 * b, 7 * go, 14 * go + 1.5 * b * go, 3 * go, 5 * go, -.008 * go)
    hold(a, (0, .004 * b, .006 * b), (-.135 * go, .025 * go - .012 * push, -.025 * go), 0, 6 * go)
    still(a, .8, .8)
    a.size('w_4', (1 - .02 * push, 1 + .02 * push, 1 + 0 * a.t))
    leaf_(a, 5 * a.follow(go, .8, .3), 3 * go)
    fins_(a, 8 * near, 1.2)
    x = lap(a, (0, 0), (.9, 0), (1.3, .08), (2.1, .92), (2.45, 1), (6.2, 1))
    swim(a, x, quick(x), 1 - .4 * near, (-.045 * near, .012 * near - .022 * push, -.025 * near), .02 * near)
    return settle(a).mark('touch', 2.5).mark('release', 4.4)


def lower(a, k, **to):
    """Bring bones down to a height (k: how far on the way), whatever the ones above them do."""
    done = {}
    for b in RIG.names:
        p = RIG.parent[RIG.i[b]]
        over = done.get(RIG.names[p], 0) if p >= 0 else 0
        done[b] = over
        if b in to:
            own = to[b] - RIG.head[RIG.i[b]][2] - over
            a.move(b, (0 * a.t, 0 * a.t, own * k))
            done[b] = over + own
    return a


def spill():
    """All of it at once, on the floor. What was inside goes on as if nothing had happened: the leaf
    floats, the flower floats, and Alan has never had so much room."""
    a = Act(RIG, 4.6)
    c = a.keys((0, 0), (.07, -.05), (.44, 1.03), (.62, .96), (.85, 1), (3.28, 1), (3.42, 1.02), (4.12, .10), (4.32, -.05), (4.6, 0))
    d = np.clip(c, 0, 1.03)
    n = 0 * a.t
    lower(a, d, hips=.05, chest=.07, neck=.09, head=.10, skirt_1=.045, skirt_2=.04, w_1=.028, w_2=.040, w_3=.054, w_4=.070, w_5=.086, w_6=.098, w_7=.108, pad=.115, bloom=.115, town=.02)
    a.move('w_7', (n, .10 * d, n)).move('w_4', (n, .05 * d, n))
    wash = a.follow(d, 1.5, .16) - d
    for i, w in enumerate((2.15, 2.50, 2.15, 1.38, 1.05, 1.3, .45), 1):
        s = 1 + (w - 1) * d + .22 * wash * (1 + .1 * i)
        thin = np.clip((c + .05) / 1.05, 0, 1)
        a.size(f'w_{i}', (s, s * 1.02, np.maximum(1 - .93 * thin - .12 * np.minimum(c, 0), .07)))
    a.size('town', (1 + .5 * d, 1 + .5 * d, np.maximum(1 - .98 * d, .02)))
    for i in range(HEM):
        g = math.tau * i / HEM
        r = (.40 + .06 * math.sin(i * 2.1)) * d + .22 * wash + .018 * np.sin(math.tau * (a.t * .8 + i * .37)) * d
        a.move(f'hem_{i + 1}', (math.sin(g) * r, -math.cos(g) * r, n))
    # Its arms are the last of it that is still somebody.
    trunk_free = np.clip(d, 0, 1)
    for s, k, at in (('l', 1, V(.47, -.17, .050)), ('r', -1, V(-.45, -.26, .050))):
        rest = RIG.head[RIG.i[f'arm_{s}_3']]
        goal = rest * (1 - trunk_free)[:, None] + at * trunk_free[:, None] + V(0, 0, 1) * (.10 * np.sin(math.pi * trunk_free))[:, None]
        a.reach(f'arm_{s}_1', f'arm_{s}_2', goal, np.stack([k * (1 - .2 * trunk_free), .5 + .4 * trunk_free, -.35 + .33 * trunk_free], -1))
    for i in range(1, WEEDS + 1):
        for k in range(3):
            a.turn(f'weed_{i}_{k + 1}', mul(nod((70, 14, 4)[k] * trunk_free * (1 if i % 2 else -1)), lean(6 * np.sin(math.tau * (a.t * .25 - i * .23)))))
    for i in range(1, BUBS + 1):
        a.size(f'bub_{i}', (1 - .98 * np.clip(d * 3, 0, 1))[:, None] * V(1, 1, 1)).move(f'bub_{i}', idle_start().shift[f'bub_{i}'][0])
    for i in range(3):
        b = f'drip_{i + 1}'
        a.move(b, idle_start().shift[b][0]).size(b, V(.02, .02, .02))
    drift = np.clip(d, 0, 1)
    a.move('pad', (-.13 * drift + .02 * np.sin(a.t * 1.7) * drift, .27 * drift, .008 * np.sin(a.t * 3.1) * drift))
    a.turn('pad', mul(twist(-40 * drift * np.clip(a.t / 4, 0, 1)), nod(3 * np.sin(a.t * 2.6) * drift)))
    a.move('bloom', (.12 * drift, -.10 * drift + .02 * np.sin(a.t * 1.3) * drift, .008 * np.sin(a.t * 2.7) * drift))
    a.turn('bloom', twist(30 * drift * np.clip(a.t / 4, 0, 1)))
    # Alan: falls with the rest, flaps twice, then goes round the shop's newest pond.
    x = lap(a, (0, 0), (.55, 0), (.95, .06), (3.35, 1.55), (4.05, 1.97), (4.3, 2), (4.6, 2))
    flap = np.clip(1 - np.abs(a.t - .72) / .22, 0, 1)
    fins_(a, 14 * drift, 3)
    swim(a, x, 1.6 + 2.6 * drift, 1.3 + .8 * flap, (n, n, n), 0 * a.t, POND, AHEAD - (0, 0, 1.045), up=1.045 * (1 - drift))
    return settle(a).mark('sound:splash', .42).mark('sound:slosh', 3.4)


ACTIONS = dict(idle=idle, walk=walk, wait=wait, talk=talk, sit=sit, mop=mop, accept=accept, happy=happy, upset=upset, startle=startle, own=own, spill=spill)
