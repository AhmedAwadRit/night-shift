"""Every action of the library, by name."""
import numpy as np

import kit as K
from gait import feet

ALL = {}


def action(f):
    ALL[f.__name__.rstrip('_')] = f
    return f


# ---------------------------------------------------------------- shared parts

def stand(a, weight, lean=0., wide=.0, tilt=5.):
    """On two feet with the weight where `weight` says (1 the left foot, -1 the right): the hip over
    that foot goes up, the other knee gives, and the shoulders tip back the other way, later."""
    a.weight, a.lean = weight, lean
    w = a.full(weight)
    a.hips.roll = w * tilt
    a.hips.x = 0.
    a.chest.roll = a.late(w, .10) * -tilt * .75
    a.head.roll = a.late(w, .2) * tilt * .5
    a.fl.x, a.fr.x = a.fl.x + wide, a.fr.x - wide
    return w


def tube(p, q, r, n=700, seed=1):
    """Points on a rod, for the strips: the same rod at every frame it is given ends for."""
    g = np.random.default_rng(seed)
    p, q = np.atleast_2d(p), np.atleast_2d(q)
    s, t = g.random(n)[None, :, None], g.random(n) * 2 * np.pi
    d = K.unit(q - p)
    x = K.unit(np.cross(d, K.Z + .01 * K.X))
    y = np.cross(d, x)
    ring = np.cos(t)[None, :, None] * x[:, None] + np.sin(t)[None, :, None] * y[:, None]
    return p[:, None] * (1 - s) + q[:, None] * s + ring * r, ring


def slab(at, size, n=1500, seed=2, turned=None):
    """Points on a box standing on a spot."""
    g = np.random.default_rng(seed)
    w, h, d = size
    u = g.random((n, 3)) - .5
    f = g.integers(0, 6, n)
    k = f // 2
    u[np.arange(n), k] = np.where(f % 2, .5, -.5)
    nor = np.zeros((n, 3))
    nor[np.arange(n), k] = np.where(f % 2, 1, -1)
    p = u * (w, h, d) + (0, h / 2, 0)
    at = np.atleast_2d(np.asarray(at, float))
    if turned is not None:
        p, nor = K.rot(turned[:, None], p), K.rot(turned[:, None], np.broadcast_to(nor, (len(turned),) + nor.shape))
        return at[:, None] + p, nor
    return (at[:, None] + p if len(at) > 1 else at + p), nor


GRIP_R, GRIP_L = 1.06, .79                                       # how far up the pole the two hands are


def mop_in_hands(a, head, top, slide=0.):
    """Both hands on the pole. `head` is the middle of the mop on the floor, `top` the way the pole
    leans: a place it passes through. The right hand is the upper one, the left slides up and down a
    little below it, both with the thumb up the pole. So the mop hangs from the right fist: its head
    is GRIP_R down the grip's own y."""
    d = K.unit(top - head)
    for arm, far, thumbs, side in ((a.r, GRIP_R, d, 1), (a.l, GRIP_L + slide, d, -1)):
        arm.to, arm.thumbs = head + d * np.reshape(far, (-1, 1)), thumbs
        arm.fingers = np.array((.9 * side, 0, .35))
        arm.elbow = np.array((-.85 * side, -.75, -.35))
        arm.hold = 1.
        arm.fist, arm.thumb = .95, .8
    a.pole = head, d
    rod, n = tube(head + d * .04, head + d * 1.35, .017, 900)
    a.prop(rod, (214, 172, 96), n)
    r = np.random.default_rng(4)
    ang, rad = r.random(1400) * 2 * np.pi, np.sqrt(r.random(1400)) * .17
    flat = np.stack([np.cos(ang) * rad, .012 + .06 * (1 - rad / .17) ** 1.5, np.sin(ang) * rad], 1)
    a.prop(head[:, None] * (1, 0, 1) + flat, (226, 222, 206), np.broadcast_to(K.Y, (a.frames, 1400, 3)))


# ---------------------------------------------------------------- standing about

@action
def idle():
    """Nothing to do and too tired to do it well: hangs off one hip, breathes, looks at the floor a
    while, hauls the weight across to the other leg and hangs there instead."""
    a = K.Act(7.2, loop=True)
    k = a.k
    w = stand(a, k((.0, .82), (3.1, .86), (3.75, -.80), (6.5, -.84)), lean=k((3.2, -.004), (3.5, .010), (3.9, -.004)), tilt=6.5)
    breath = a.wave(1., 3.6, at=1.5)
    h, c, d = a.hips, a.chest, a.head
    h.y = -.018 + k((3.0, 0), (3.22, -.014), (3.45, .012), (3.85, -.016), (4.2, 0), (6.4, 0), (6.6, -.014), (6.85, .010), (7.1, -.014))
    h.pitch = -5.
    h.yaw = a.late(w, 0) * -5
    c.pitch = 15 - 2.2 * breath + k((3.3, 0), (3.6, 3.5), (4.3, 0))
    c.yaw = a.late(w, .18) * 5
    d.pitch = 12 + k((.3, 4), (1.6, 13), (2.7, 12), (3.4, 2), (4.4, -3), (5.6, 0), (6.4, 7)) - 1.0 * a.late(breath, .25)
    d.yaw = k((.2, -4), (1.5, -9), (2.8, -7), (3.5, 6), (4.3, 21), (5.5, 19), (6.2, 2))
    a.fl.z, a.fr.z = a.fl.z - .015, a.fr.z + .055
    a.fl.yaw, a.fr.yaw = 10, 24
    a.fl.knee, a.fr.knee = 2, 8
    a.fr.heel = np.clip(a.late(w, .05), 0, 1) * 7
    a.fl.heel = np.clip(-a.late(w, .05), 0, 1) * 9
    drag = a.loose(a.full(w), 1.3, .35)
    for arm, s in ((a.l, 1), (a.r, -1)):
        arm.fwd = 6 + 2.0 * a.late(breath, .2) + a.loose(c.pitch, 1.6, .3) * .25 - 3 * s * drag
        arm.out = 8 + s * drag * -3.5
        arm.bend = 13 + 2 * a.late(breath, .4)
        arm.spin, arm.palm = 18, 28
        arm.wrist = 12 + 3 * a.late(breath, .5)
        arm.up = -5 + 3.2 * breath
        arm.front = 7.
        arm.fist = .26
    return a


@action
def wait():
    """At the counter, being patient about it: hands folded low in front, back on the heels, forward
    on the toes, a look along the counter, and the weight goes over to the other leg."""
    a = K.Act(6.4, loop=True)
    k = a.k
    w = stand(a, k((0, -.55), (.7, -.1), (2.2, .1), (3.0, .72), (5.2, .78), (5.9, -.5)), tilt=5.5,
              lean=k((.35, 0), (.62, .014), (1.0, -.068), (1.34, -.064), (1.72, .076), (2.02, .070), (2.5, -.008), (3.0, 0)))
    h, c, d = a.hips, a.chest, a.head
    breath = a.wave(1., 3.2, at=2.9)
    rock = k((.5, 0), (.98, -1), (1.32, -1), (1.7, 1), (2.0, 1), (2.45, 0))
    h.pitch = -4 + rock * -3
    h.y = -.016 + k((.4, 0), (.62, -.016), (1.0, .0), (1.45, -.012), (1.75, .020), (2.02, .018), (2.4, -.018), (2.75, 0), (5.3, 0), (5.55, -.012), (6.0, 0))
    c.pitch = 11 - 1.8 * breath + a.late(rock, .1) * 5
    c.yaw = k((.3, 0), (2.9, -2), (3.4, -9), (4.9, -8), (5.6, 1))
    d.pitch = 6 + k((.5, 2), (1.1, 5), (1.8, -3), (2.6, 4), (3.4, 0), (4.6, 1), (5.4, 6))
    d.yaw = k((.4, 0), (2.5, 2), (3.05, -30), (4.45, -33), (5.0, 8), (5.7, 4))
    a.fl.toe = np.clip(-rock, 0, 1) * 24
    a.fr.toe = np.clip(-a.late(rock, .03), 0, 1) * 21
    a.fl.heel = np.clip(rock, 0, 1) * 34
    a.fr.heel = np.clip(a.late(rock, .04), 0, 1) * 31 + np.clip(a.late(w, .05), 0, 1) * 8
    a.fl.yaw, a.fr.yaw = 12, 18
    fold(a, breath)
    return a


def fold(a, breath=0., high=0.):
    """Arms folded over the belly: the right hand round the left arm, the left tucked under."""
    m = stand_off(a, (0., .985 + high, .15), lag=.06, how=1.)
    yaw = K.rot(a_yaw(a), np.array((0, 0, 1.)))
    side = np.stack([yaw[:, 2], 0 * yaw[:, 0], -yaw[:, 0]], -1)      # to the figure's left
    up = np.array((0, 1., 0))
    a.r.to = m + side * .125 + up * .022 + yaw * .028
    a.l.to = m - side * .115 - up * .018 - yaw * .012
    a.r.thumbs, a.r.fingers = up * .9 + yaw * .25, side * .95 - yaw * .35 - up * .1
    a.l.thumbs, a.l.fingers = up * .9 + yaw * .2, -side * .95 - yaw * .4 + up * .05
    a.l.elbow, a.r.elbow = np.array((.75, -.75, -.1)), np.array((-.75, -.75, -.1))
    for arm in (a.l, a.r):
        arm.hold, arm.fist, arm.thumb = 1., .42, .3
        arm.up, arm.front = -1 + 2.6 * breath, 12.


def a_yaw(a):
    return K.turn(K.Y, a.full(a.chest.yaw))


def stand_off(a, at, lag=.1, how=.8):
    """A place in front of the chest that goes along with it, a little late: where folded hands or a
    carried thing hang. `at` is where it is when the figure stands straight."""
    b = K.Act(a.T, a.loop)
    for n in ('hips', 'chest', 'head', 'fl', 'fr', 'weight', 'lean'):
        setattr(b, n, getattr(a, n))
    b.solve()
    q, p = b.chest_turn, b.at('spine_03')
    way = K.rot(K.between(np.broadcast_to((1., 0, 0, 0), q.shape), q, how), np.asarray(at, float) - K.RIG.place('spine_03'))
    return a.late(p + way, lag)


# ---------------------------------------------------------------- the mop

@action
def mop():
    """A figure of eight from the hips: the weight goes across first, the chest winds after it, the
    pole follows, and the mop comes last and flicks round at the ends."""
    a = K.Act(1.4, loop=True)
    k, T = a.k, a.T
    s = lambda at, n=1: np.sin((a.t / T * n - at) * 2 * np.pi)       # noqa: E731
    x = .345 * (s(0) + .10 * s(0, 3))                                # hangs at the ends, whips through the middle
    head = np.stack([x, 0 * x, .60 + .085 * s(0, 2) - .55 * x * x], 1)
    top = np.stack([-.10 + .15 * s(-.045), .97 + .022 * s(-.1, 2), .27 + .035 * s(-.05, 2)], 1)
    a.weight, a.lean = .80 * s(-.16), .012
    a.fl.x, a.fr.x = a.fl.x + .075, a.fr.x - .075
    a.fl.z, a.fr.z = a.fl.z + .085, a.fr.z - .075
    a.fl.yaw, a.fr.yaw = 10, 26
    a.fl.knee, a.fr.knee = 6, 8
    a.fl.heel = 15 * np.clip(-s(-.13), 0, 1) ** 1.5
    a.fr.heel = 20 * np.clip(s(-.13), 0, 1) ** 1.5
    h, c, d = a.hips, a.chest, a.head
    h.y = -.052 + .014 * s(-.02, 2)
    h.yaw = 17 * s(-.12)
    h.roll = 5 * s(-.15)
    h.pitch = 10.
    c.yaw = -3 + 24 * s(-.05)
    c.roll = -6 * s(-.06)
    c.pitch = 25 + 3 * s(.02, 2)
    d.pitch = 34 + 2 * s(.0, 2)
    d.yaw = 17 * s(.03)
    d.roll = -5 * s(.0)
    a.l.up = a.r.up = 2.
    mop_in_hands(a, head, top, slide=.075 * (1 + s(.5)))
    a.notes['mop'] = True
    return a


@action
def mop_walk():
    """Pushing it along: a stroke to a stride, the mop out to the side of the foot that lands."""
    a = K.Act(.7, loop=True)
    k, T = a.k, a.T
    feet(a, 1.76, down=.56, front=.375, lift=.05, strike=12, push=44, narrow=-.02, knee=8, out=11)
    s = lambda at, n=1: np.sin((a.t / T * n - at) * 2 * np.pi)       # noqa: E731
    x = .30 * s(-.17)
    head = np.stack([x, 0 * x, .66 + .05 * s(-.17, 2) - .45 * x * x], 1)
    top = np.stack([-.11 + .13 * s(-.21), .94 + .018 * s(0, 2), .33 + .02 * s(.1, 2)], 1)
    half = T / 2
    h, c, d = a.hips, a.chest, a.head
    h.y = k((.06, -.125), (.22, -.070), (.35, -.105), every=half)
    h.z = -.03 + k((.05, -.010), (.21, .010), every=half)
    h.x = k((.16, .040), (.51, -.040))
    h.yaw = k((.0, -7), (.35, 7))
    h.roll = k((.09, 6), (.44, -6))
    h.pitch = 14.
    c.yaw = -2 + k((.05, 19), (.40, -19))
    c.roll = k((.14, -5), (.49, 5))
    c.pitch = 31 + k((.10, 3), (.27, 0), every=half)
    d.pitch = 26 + k((.14, 4), (.31, 0), every=half)
    d.yaw = k((.10, 10), (.45, -10))
    a.l.up = a.r.up = 2.
    mop_in_hands(a, head, top)
    a.notes['mop'] = True
    return a


# ---------------------------------------------------------------- going somewhere

@action
def walk():
    """Somebody at the end of a long day with a bus to catch: the head goes first, the weight drops
    into every step and is hauled out again, the arms are only along for the ride, and one of them
    has given up."""
    a = K.Act(.8, loop=True)
    k = a.k
    half = a.T / 2
    feet(a, 1.40, down=.61, front=.32, strike=25, push=42, over=23, lift=.028, kick=.052)
    h, c, d = a.hips, a.chest, a.head
    h.y = k((.07, -.095), (.25, -.030), (.40, -.070), every=half)
    h.z = -.015 + k((.05, -.012), (.24, .012), every=half)
    h.x = k((.18, .038), (.58, -.034))
    h.yaw = k((.0, -10), (.40, 10))
    h.roll = k((.10, 6.5), (.30, 1), (.50, -5.5), (.70, -1))
    h.pitch = 7 + k((.08, 3), (.26, 0), every=half)
    c.yaw = 2 + k((.04, 11), (.44, -13))
    c.roll = 1.5 + k((.16, -5), (.56, 4))
    c.pitch = 19 + k((.12, 4.5), (.32, 0), (.52, 3.5), (.72, .3))
    d.pitch = 12 + k((.17, 7), (.37, -1), (.57, 5), (.77, -.5))
    d.yaw = k((.12, 3), (.52, -4))
    d.roll = -1 + k((.22, -3), (.62, 3))
    for arm, at, much in ((a.l, .42, 1.12), (a.r, .02, .78)):
        arm.fwd = 3 + much * k((at, 24), (at + half, -25))
        arm.bend = a.loose(k((at + .05, 27), (at + half, 11)), 4.5, .5)
        arm.wrist = a.loose(k((at, 4), (at + half, 22)), 3.2, .4)
        arm.out = 8 + k((at + .03, -2), (at + half, 5))
        arm.spin = k((at, 26), (at + half, 10))
        arm.palm = k((at, 40), (at + half, 20))
        arm.up = -5 + k((.10, -3.5), (.28, 3.5), every=half)
        arm.front = 5 + k((at, 6), (at + half, -4))
        arm.fist = .28
    a.r.bend = a.r.bend + 9
    a.r.up = a.r.up - 2
    return a


@action
def run():
    """The clerk between shelf and counter: not a runner. Short quick steps, chest first, elbows out,
    apron pockets full."""
    a = K.Act(.6, loop=True)
    k = a.k
    half = a.T / 2
    feet(a, 2.46, down=.37, front=.31, lift=.05, strike=-7, push=46, over=30, narrow=.035, kick=.17, knee=5, slap=.07)
    h, c, d = a.hips, a.chest, a.head
    h.y = k((.10, -.105), (.27, -.018), every=half)
    h.z = -.03 + k((.04, -.012), (.20, .014), every=half)
    h.x = k((.12, .022), (.42, -.022))
    h.yaw = k((.0, -13), (.30, 13))
    h.roll = k((.10, 6), (.40, -6))
    h.pitch = 12 + k((.10, 4), (.25, 0), every=half)
    c.yaw = k((.03, 17), (.33, -17))
    c.roll = k((.12, -5), (.42, 5))
    c.pitch = 25 + k((.13, 5), (.28, 0), every=half)
    d.pitch = 12 + k((.16, 6), (.01, -1), every=half)
    d.yaw = k((.08, 4), (.38, -4))
    d.roll = k((.16, -3), (.46, 3))
    for arm, at in ((a.l, .31), (a.r, .01)):
        arm.fwd = 1 + k((at, 40), (at + half, -40))
        arm.bend = a.loose(k((at + .04, 88), (at + half, 62)), 5, .5)
        arm.wrist = a.loose(k((at, 0), (at + half, 26)), 4, .35)
        arm.out = 15 + k((at, -3), (at + half, 7))
        arm.spin = k((at, 34), (at + half, 6))
        arm.palm = 22.
        arm.up = 3 + k((.12, -5), (.27, 5), every=half)
        arm.front = 4 + k((at, 8), (at + half, -6))
        arm.fist, arm.thumb = .55, .4
    return a


# ---------------------------------------------------------------- things in the hands

TRAY = np.array((0., .905, .335))                                # where a carried thing stands, on both palms


def palms(a, at, wide=.052, w=1.):
    """Both hands under something, palms up, fingers going in under it."""
    q = a_yaw(a)
    side, on = K.rot(q, np.array((1., 0, 0))), K.rot(q, np.array((0, 0, 1.)))
    for arm, m in ((a.l, 1), (a.r, -1)):
        arm.to = at + m * side * wide - on * .02
        arm.thumbs, arm.fingers = m * side + K.Y * .15 + on * .1, on * .9 - m * side * .45 + K.Y * .12
        arm.elbow = np.array((m * .5, -.8, -.5))
        arm.hold, arm.fist, arm.thumb = w, .30, .1


def carried(a, at, size=(.2, .32, .2), colour=(190, 90, 96), turned=None, show=None):
    """A stand-in for a product, for the strips."""
    p, n = slab(K.f3(at, a.frames), size, 2600, turned=turned if turned is not None else a_yaw(a))
    a.things.append((at, turned))
    if show is not None:
        p = np.where(np.asarray(show)[:, None, None], p, -9.)
    a.prop(p, colour, n)


@action
def hold():
    """Something bought, carried in front on both palms, leaning back from it a little."""
    a = K.Act(2.4, loop=True)
    breath = a.wave(1.)
    a.weight, a.lean = .25 * a.wave(1.), 0.
    a.hips.y, a.hips.pitch = -.018, -5.
    a.chest.pitch, a.head.pitch = 7 - 1.4 * breath, 11 - a.late(breath, .2)
    a.hips.roll, a.chest.roll = 2.5, -2.
    a.fr.z, a.fr.yaw, a.fl.yaw = a.fr.z + .04, 16, 9
    at = stand_off(a, TRAY, lag=.1, how=.9) + K.Y * .006 * a.late(breath, .1)[:, None]
    palms(a, at)
    a.l.up = a.r.up = 2 + 1.5 * breath
    a.notes['layer'] = True
    carried(a, at)
    return a


@action
def hold_two():
    """One thing on each palm, elbows in, chin up to see over them."""
    a = K.Act(2.4, loop=True)
    breath = a.wave(1.)
    a.weight, a.lean = -.2 * a.wave(1.), 0.
    a.hips.y, a.hips.pitch = -.020, -6.
    a.chest.pitch, a.head.pitch = 4 - 1.2 * breath, 8 - a.late(breath, .2)
    a.fl.z, a.fl.yaw, a.fr.yaw = a.fl.z + .04, 14, 12
    at = stand_off(a, TRAY + (0, .015, -.03), lag=.1, how=.9)
    palms(a, at, wide=.165)
    for arm in (a.l, a.r):
        arm.up, arm.elbow = 4 + 1.5 * breath, np.array((.9 if arm is a.l else -.9, -.8, -.35))
        arm.fingers = arm.fingers * (.2, 1, 1)
    a.notes['layer'] = True
    carried(a, at + (.165, 0, 0)), carried(a, at - (.165, 0, 0), (.16, .24, .16), (90, 140, 190))
    return a


@action
def crate():
    """A crate of stock against the belly: leaning back, knees soft, shoulders dragged down."""
    a = K.Act(2.0, loop=True)
    breath = a.wave(1.)
    a.weight, a.lean = 0., -.012
    a.fl.x, a.fr.x = a.fl.x + .03, a.fr.x - .03
    a.hips.y, a.hips.pitch = -.045 + .004 * breath, -12.
    a.chest.pitch, a.head.pitch = -2 - 1.2 * breath, 6.
    at = stand_off(a, (0, .65, .335), lag=.08, how=.9)
    for arm, m in ((a.l, 1), (a.r, -1)):
        arm.to = at + (m * .248, .21, .0)                     # the handles of fixtures/crate.glb
        arm.thumbs, arm.fingers = np.array((m * .75, .55, .25)), np.array((-m * .45, -.25, .85))
        arm.elbow, arm.hold, arm.fist, arm.thumb = np.array((m * .8, -.5, -.7)), 1., .62, .3
        arm.up = -5 + 1.5 * breath
    a.notes['layer'] = True
    carried(a, at, (.52, .23, .36), (150, 110, 70))
    return a


@action
def carved():
    """Arms of stone, for whoever has such: the left hangs dead straight, the right hand is held out."""
    a = K.Act(.4, loop=True)
    a.l.out, a.l.bend, a.l.fwd, a.l.palm, a.l.fist, a.l.thumb = 4., 2., -2., 0., .12, .1
    a.r.to = np.array((-.20, .985, .40))
    a.r.hold, a.r.fist, a.r.thumb = 1., .10, .05
    a.r.thumbs, a.r.fingers = np.array((-.95, .12, .2)), np.array((.16, .06, 1.))      # the palm up
    a.r.elbow = np.array((-.45, -.8, -.4))
    a.notes['layer'] = True
    return a


@action
def basket():
    """A shopping basket at the end of the left arm; that shoulder is lower for it."""
    a = K.Act(3.0, loop=True)
    breath = a.wave(1.)
    a.weight, a.lean = -.45, 0.
    a.hips.y, a.hips.pitch, a.hips.roll = -.016, -4., -3.
    a.chest.pitch, a.chest.roll, a.head.pitch, a.head.roll = 9 - 1.5 * breath, 6., 8., -3.
    a.fl.z = a.fl.z + .03
    a.l.up, a.l.fwd, a.l.out, a.l.bend, a.l.fist, a.l.thumb, a.l.palm, a.l.wrist = -8., 7., 20., 12., .95, .8, 12., 2.
    a.r.up, a.r.out, a.r.bend, a.r.fwd, a.r.spin, a.r.palm = -2 + 2 * breath, 9., 16., 6., 14., 24.
    a.notes['layer'] = True
    a.solve()
    carried(a, a.at('grip_l') - (0, .36, 0), (.34, .20, .26), (90, 150, 110))
    return a


# ---------------------------------------------------------------- the clerk's hands at work. The game does the thing at once,
# so the hand is there within a fifth of a second and the rest can be cut short

def lunge(a, go, back=0., deep=1., foot=.20, reach=1.):
    """A step in with the right foot and the weight thrown after it: `go` 0..1 how far in."""
    step = np.clip(go, 0, 1)
    a.fr.z = a.fr.z + foot * step
    lift = np.gradient(a.full(step)) * K.FPS
    a.fr.y = np.clip(np.abs(lift) * .012, 0, .05)
    a.fl.heel = 34 * np.clip(go, 0, 1) ** 1.3
    a.fr.yaw, a.fl.yaw = 9, 16
    a.fl.z = a.fl.z - .03
    a.hips.z = -.01 + (.155 * go - .05 * back) * reach
    a.hips.x = -.015 - .02 * go
    a.hips.y = -.02 - .055 * np.clip(go, 0, 1) * deep
    a.hips.pitch = -3 + 14 * np.clip(go, 0, 1) - 4 * back
    return step


def grab(name, at, T=.72, pitch=30., deep=1., touch=.20, base=None, look=30., twist=22.):
    """Off the shelf with the right hand, on to both palms, back to standing."""
    a = K.Act(T)
    k = a.k
    go = k((0, 0), (.07, -.12), (touch, 1), (touch + .07, 1.02), (.46, .08), (.60, -.03), (T, 0))
    lunge(a, go, k((0, 0), (.3, 0), (.50, 1), (T, .5)), deep)
    lead = k((0, 0), (.06, -.10), (touch, 1), (touch + .08, 1.0), (.48, .06), (T, 0))
    h, c, d = a.hips, a.chest, a.head
    h.yaw = 9 * lead
    c.yaw = k((0, 0), (.07, -8), (touch, twist), (touch + .09, twist - 2), (.46, -3), (T, 0))
    c.pitch = 9 + (pitch - 9) * lead + k((.3, 0), (.52, -5), (T, 0))
    c.roll = -5 * lead
    d.pitch = 9 + (look - 9) * lead + k((.34, 0), (.52, 8), (T, 2))
    d.yaw = k((0, 0), (.05, 4), (touch, -2), (.5, 0))
    at = np.asarray(at, float)
    tray = TRAY + (0, .0, .0)
    show = a.t >= touch - 1e-6
    # the thing: stands where it stood, comes free with a little hop, and swings in on to the palms
    move = k((touch + .03, 0), (touch + .10, .10), (.46, 1.03), (.56, .99), (T, 1))
    hop = k((touch, 0), (touch + .10, .035), (.34, .05), (.47, -.012), (.58, .0))
    foot = at - (0, .165, -.075)                                     # its base, when the hand has it by the near side
    base = foot + (tray - foot) * move[:, None] + K.Y * hop[:, None]
    wrap = k((touch + .1, 0), (.44, 1))
    # right hand: out in an arc to the near side of it, thumb up; then round underneath
    out = np.stack([k((0, -.22), (.07, -.25), (touch, at[0])), k((0, .72), (.07, .80), (.14, at[1] + .05), (touch, at[1])), k((0, .10), (.07, .06), (touch, at[2]))], -1)
    held = base + (0, .165, -.075)
    r = np.where(show[:, None], held, out)
    under = base + (-.052, 0, -.02)
    a.r.to = r * (1 - wrap[:, None]) + under * wrap[:, None]
    a.r.thumbs = np.array((.10, .92, -.1)) * (1 - wrap[:, None]) + np.array((-1, .15, .1)) * wrap[:, None]
    a.r.fingers = np.array((.42, -.1, .9)) * (1 - wrap[:, None]) + np.array((.45, .12, .9)) * wrap[:, None]
    a.r.elbow = np.array((-.7, -.7, -.35))
    a.r.hold = k((0, 0), (.06, .75), (.13, 1), (T, 1))
    a.r.fist = k((0, .2), (.10, .02), (touch, .12), (touch + .05, .52), (.40, .5), (.5, .30))
    a.r.thumb = k((0, .2), (.1, 0), (touch + .05, .6), (.5, .1))
    # left hand: thrown back for balance, then under the thing as it arrives
    a.l.to = base + (.052, 0, -.02)
    a.l.thumbs, a.l.fingers, a.l.elbow = np.array((1, .15, .1)), np.array((-.45, .12, .9)), np.array((.5, -.8, -.5))
    a.l.hold = k((touch + .02, 0), (.42, 1), (T, 1))
    a.l.fwd = k((0, 4), (.07, 10), (touch, -24), (.4, 20))
    a.l.out = k((0, 8), (touch, 24), (.4, 10))
    a.l.bend = k((0, 14), (touch, 34), (.4, 60))
    a.l.fist = k((0, .2), (.45, .30))
    a.mark('touch', touch)
    a.mark('held', .46)
    a.notes['hand'] = [round(float(v), 3) for v in at]
    carried(a, base)
    return a


@action
def take():
    """A thing off the upper shelf of the rack: one step in, one arm out."""
    return grab('take', (-.045, .83, .665), pitch=34)


@action
def give():
    """Over the counter, which comes up to the chest: belly to the edge, up on the toes, arms out as
    far as they go, a shove at the end of it. The rest of the way the thing slides by itself."""
    a = K.Act(.95)
    k = a.k
    go = k((0, 0), (.10, -.22), (.31, 1), (.43, 1.05), (.66, .10), (.80, -.05), (.95, 0))
    step = np.clip(go, 0, 1)
    a.fr.z = a.fr.z + .13 * step
    a.fr.y = np.clip(np.abs(np.gradient(a.full(step)) * K.FPS) * .012, 0, .05)
    a.fl.z = a.fl.z - .03
    a.fl.heel, a.fr.heel = 46 * step ** 1.3, 20 * step ** 2
    a.fr.yaw, a.fl.yaw = 9, 16
    lead = k((0, 0), (.09, -.18), (.30, 1), (.43, 1.06), (.66, .06), (.95, 0))
    h, c, d = a.hips, a.chest, a.head
    h.z = -.01 + .205 * go
    h.x = -.015 - .02 * go
    h.y = -.02 + .036 * step - .03 * k((0, 0), (.10, 1), (.24, 0), (.62, 0), (.74, 1), (.95, 0))
    h.pitch, h.yaw = -3 + 7 * step, 4 * lead
    c.pitch = 8 + 21 * lead + k((.45, 0), (.68, -4), (.95, 0))
    c.yaw = k((0, 0), (.1, -5), (.34, 6), (.7, 0))
    # the chin goes up over the thing, to see where it is going
    d.pitch = 9 + k((0, 0), (.12, 7), (.34, -9), (.52, -5), (.66, 9), (.95, 2))
    d.roll = k((.3, 0), (.46, 6), (.62, 5), (.95, 0))
    at = np.array((0., 1.01, .88))
    off = .37
    way = k((0, 0), (.10, -.08), (.30, .90), (off, 1), (.44, 1.0))
    base = TRAY + (at - TRAY) * way[:, None] + K.Y * k((0, 0), (.08, -.03), (.18, .105), (.25, .08), (.31, .006), (.34, 0))[:, None]
    palms(a, base)
    side = k((.08, 0), (.24, 1))[:, None]
    for arm, m in ((a.l, 1), (a.r, -1)):
        # from under it to its sides on the way, or they would be between it and the counter; then they
        # open, and come back over the edge before they drop
        arm.to = arm.to + side * np.array((m * .055, .063, .0)) + np.stack(
            [m * k((off, 0), (.46, .05), (.66, .02)), k((off, 0), (.47, .05), (.58, .075), (.70, -.02)), k((off, .0), (.41, .02), (.50, -.12), (.62, -.42), (.70, -.62))], -1)
        arm.thumbs = arm.thumbs * (1 - side) + np.array((-m * .1, 1., -.25)) * side
        arm.fingers = arm.fingers * (1 - side) + np.array((-m * .12, .12, 1.)) * side
        arm.hold = k((0, 1), (.62, 1), (.84, 0))
        arm.fist = k((0, .3), (.24, .12), (off, .10), (.46, .0), (.8, .24))
        arm.up = k((0, 1), (.34, 7), (.7, -3), (.95, -3))
        arm.fwd, arm.bend = k((.45, 34), (.80, 2), (.95, 4)), k((.45, 50), (.84, 12), (.95, 15))
        arm.out = 9.
    a.mark('release', off)
    a.notes['hand'] = [round(float(v), 3) for v in at]
    carried(a, np.where((a.t <= off)[:, None], base, base[round(off * K.FPS)]))
    return a


@action
def put():
    """On to a shelf: carried in, pushed home, one pat."""
    a = K.Act(.80)
    k = a.k
    go = k((0, 0), (.06, -.10), (.20, 1), (.30, 1.02), (.54, .10), (.68, -.03), (.80, 0))
    lunge(a, go, 0)
    lead = k((0, 0), (.06, -.10), (.20, 1), (.30, 1.04), (.36, .97), (.56, .06), (.80, 0))
    h, c, d = a.hips, a.chest, a.head
    h.yaw = 9 * lead
    c.pitch, c.yaw, c.roll = 9 + 25 * lead, 20 * lead, -5 * lead
    d.pitch, d.yaw = 9 + 20 * k((0, 0), (.16, 1), (.34, 1), (.5, .3), (.8, 0)), 0
    at = np.array((-.045, .83, .665))
    end = at - (0, .165, -.075)
    way = k((0, 0), (.06, -.06), (.20, 1))
    base = TRAY + (end - TRAY) * way[:, None] + K.Y * k((0, 0), (.13, .06), (.20, 0))[:, None]
    wrap = k((0, 1), (.12, 0))
    pat = k((.20, 0), (.27, .055), (.33, -.004), (.38, .05), (.5, 0))
    a.r.to = (base + (0, .165, -.075)) * (1 - wrap[:, None]) + (base + (-.052, 0, -.02)) * wrap[:, None]
    a.r.to = a.r.to - K.Z * pat[:, None]
    a.r.thumbs = np.array((.10, .92, -.1)) * (1 - wrap[:, None]) + np.array((-1, .15, .1)) * wrap[:, None]
    a.r.fingers = np.array((.42, -.1, .9)) * (1 - wrap[:, None]) + np.array((.45, .12, .9)) * wrap[:, None] + np.array((0, .8, 0)) * k((.2, 0), (.27, 1))[:, None]
    a.r.elbow = np.array((-.7, -.7, -.35))
    a.r.hold = k((0, 1), (.38, 1), (.60, 0))
    a.r.fist = k((0, .3), (.12, .5), (.20, .45), (.25, .06), (.6, .24))
    a.r.fwd, a.r.bend = k((.38, 30), (.7, 2), (.8, 4)), k((.38, 40), (.7, 11), (.8, 15))
    a.l.to = base + (.052, 0, -.02)
    a.l.thumbs, a.l.fingers, a.l.elbow = np.array((1, .15, .1)), np.array((-.45, .12, .9)), np.array((.5, -.8, -.5))
    a.l.hold = k((0, 1), (.03, 1), (.14, 0))
    a.l.fwd, a.l.out, a.l.bend = k((.05, 20), (.20, -20), (.55, 6), (.8, 4)), k((.05, 10), (.2, 22), (.6, 8)), k((.05, 60), (.2, 32), (.6, 14))
    a.mark('release', .20)
    a.notes['hand'] = [round(float(v), 3) for v in at]
    carried(a, np.where((a.t <= .2)[:, None], base, end))
    return a


@action
def take_low():
    """The bottom shelf: right down on the haunches, one knee nearly on the floor, and up again
    with a push off it."""
    a = grab('take_low', (-.05, .40, .62), T=.92, pitch=58, touch=.24, look=46, twist=26)
    k = a.k
    down = k((0, 0), (.06, -.08), (.24, 1), (.33, 1.0), (.58, .10), (.72, -.04), (.92, 0))
    a.hips.y = -.02 - .265 * np.clip(down, 0, 1) - .02 * np.clip(-down, 0, 1)
    a.hips.z = -.01 + .06 * down
    a.hips.pitch = -3 + 24 * np.clip(down, 0, 1)
    a.fr.z = K.RIG.place('foot_r')[2] + .23 * np.clip(down, 0, 1)
    a.fl.z = K.RIG.place('foot_l')[2] - .03 - .06 * np.clip(down, 0, 1)
    a.fl.heel = 52 * np.clip(down, 0, 1) ** 1.2
    a.fr.knee, a.fl.knee = 14, 10
    a.marks.pop('held')
    a.mark('held', .56)
    return a


@action
def take_high():
    """The top of the fridge: on the toes of one foot, fingertips walk it to the edge, and it is
    caught more than taken."""
    a = K.Act(1.05)
    k = a.k
    touch, fall, catch = .26, .42, .56
    up = k((0, 0), (.09, -.25), (touch, 1), (fall, 1.02), (catch, .25), (.72, -.18), (.88, .05), (1.05, 0))
    p = np.clip(up, 0, 1)
    h, c, d = a.hips, a.chest, a.head
    a.fr.z = a.fr.z + .16 * k((0, 0), (.06, 0), (.2, 1), (.6, 1), (.8, 0))
    a.fr.y = k((.05, 0), (.12, .045), (.2, 0), (.62, 0), (.71, .035), (.8, 0))
    a.fr.heel = 38 * p
    a.fl.heel, a.fl.y = 46 * p, .0
    a.fl.z = a.fl.z - .02
    h.y = -.022 + .075 * p - .075 * np.clip(-up, 0, 1)
    h.z = -.01 + .15 * k((0, 0), (.08, -.1), (touch, 1), (fall, 1), (.75, 0))
    h.x = -.03 * p
    h.pitch = -5 - 3 * p
    c.pitch = 8 - 3 * p + k((fall, 0), (.62, 9), (.85, 0), (1.05, 0))
    c.roll, c.yaw = -11 * p * -1, 14 * p
    d.pitch = 8 - 34 * p + k((fall, 0), (.58, 22), (.8, 4), (1.05, 1))
    d.yaw = -4 * p
    at = np.array((-.075, 1.52, .60))
    shelf = np.array((-.04, 1.45, .70))
    edge = shelf + (0, .0, -.13)
    # it is teased out in two tugs, then drops, and the knees give as it lands
    s = a.t
    g = np.clip((s - fall) / (catch - fall), 0, 1)
    base = shelf + (edge - shelf) * k((touch, 0), (touch + .06, .45), (touch + .10, .42), (fall, 1))[:, None]
    base = base + (TRAY - edge) * np.stack([g, g * g, g], -1)
    base = base + K.Y * k((catch, 0), (catch + .08, -.055), (.76, .012), (.9, 0), (1.05, 0))[:, None]
    r = base + (-.035, .07, -.10)
    out = np.stack([k((0, -.21), (.09, -.24), (touch, at[0])), k((0, .73), (.09, .84), (.18, 1.36), (touch, at[1])), k((0, .10), (.09, .16), (.18, .42), (touch, at[2]))], -1)
    late = k((fall, 0), (catch + .06, 1))[:, None]
    under = base + (-.052, 0, -.02)
    a.r.to = np.where((s < touch)[:, None], out, r) * (1 - late) + under * late
    a.r.thumbs = np.array((.35, .3, -.6)) * (1 - late) + np.array((-1, .15, .1)) * late
    a.r.fingers = np.array((.15, .9, .42)) * (1 - late) + np.array((.45, .12, .9)) * late
    a.r.elbow = np.array((-.8, -.45, .1))
    a.r.hold = k((0, 0), (.07, .8), (.14, 1), (1.05, 1))
    a.r.fist = k((0, .2), (.12, .0), (touch, .10), (.31, .34), (.36, .16), (fall, .4), (catch, .12), (.66, .3))
    a.r.up = 14 * p
    a.l.to = base * (1 - k((fall - .04, 1), (catch - .03, 0))[:, None]) + (TRAY + (0, .02, -.02)) * k((fall - .04, 1), (catch - .03, 0))[:, None] + (.052, 0, -.02)
    a.l.thumbs, a.l.fingers, a.l.elbow = np.array((1, .15, .1)), np.array((-.45, .12, .9)), np.array((.5, -.8, -.5))
    a.l.hold = k((touch - .04, 0), (fall, 1), (1.05, 1))
    a.l.fwd, a.l.out, a.l.bend = k((0, 4), (touch, -8), (fall, 24)), k((0, 8), (touch, 26), (fall, 8)), k((0, 14), (touch, 26), (fall, 66))
    a.l.fist = k((touch, .2), (fall, .05), (catch + .03, .34), (.8, .30))
    a.mark('touch', touch)
    a.mark('held', catch)
    a.notes['hand'] = [round(float(v), 3) for v in at]
    carried(a, base)
    return a


@action
def scan():
    """Across the glass: up from the palms, over, a flick of the wrist where it beeps, and on."""
    a = K.Act(.95)
    k = a.k
    beep = .36
    go = k((0, 0), (.12, .55), (.30, 1), (.48, .9), (.72, .05), (.95, 0))
    over = k((0, 0), (.13, .9), (.26, .75), (.46, -1), (.60, -.8), (.80, 0))
    h, c, d = a.hips, a.chest, a.head
    a.weight, a.lean = .5 * over * -1, .03 * go
    h.y, h.pitch, h.yaw = -.024, -3 + 7 * go, 7 * over
    c.pitch, c.yaw, c.roll = 8 + 17 * go, 15 * over, -4 * over
    d.pitch, d.yaw = 9 + 15 * k((0, 0), (.12, .4), (.30, 1), (.52, .9), (.75, .2), (.95, .2)), 6 * a.late(over, .05)
    d.roll = k((.3, 0), (beep, -7), (.56, 0))
    a.fr.z = a.fr.z + .035
    a.fl.heel, a.fr.heel = 12 * np.clip(-over, 0, 1), 14 * np.clip(over, 0, 1)
    glass = np.array((-.02, 1.06, .60))
    way = np.stack([.20 * over, .055 * np.abs(over) ** 1.5 + k((.0, .0), (.12, .06), (.3, .0), (.95, 0)), -.02 * np.abs(over)], -1)
    g = np.clip(go, 0, 1)[:, None]
    base = TRAY * (1 - g) + (glass + way) * g
    tip = k((0, 0), (.14, 12), (beep - .04, -38), (beep + .06, -46), (.62, 0))    # rolled over so that the code sees the glass
    q = K.mul(K.turn(K.Y, a.full(c.yaw)), K.turn(K.Z, tip))
    wrap = k((0, 1), (.10, 0), (.62, 0), (.82, 1))[:, None]
    side = base + K.rot(q, np.array((-.105, .14, -.01)))
    under = base + (-.052, 0, -.02)
    a.r.to = side * (1 - wrap) + under * wrap
    a.r.thumbs = K.rot(q, np.array((.15, .95, .1))) * (1 - wrap) + np.array((-1, .15, .1)) * wrap
    a.r.fingers = K.rot(q, np.array((.35, -.05, .9))) * (1 - wrap) + np.array((.45, .12, .9)) * wrap
    a.r.elbow, a.r.hold, a.r.fist, a.r.thumb = np.array((-.8, -.6, -.3)), 1., k((0, .3), (.1, .34), (.7, .34), (.85, .3)), k((0, .1), (.1, .5), (.7, .5), (.85, .1))
    # the left stays by, palm up, for when it comes back
    a.l.to = TRAY + (.075, -.01, -.02) + np.stack([0 * over, .02 * go, .06 * go], -1)
    a.l.thumbs, a.l.fingers, a.l.elbow = np.array((1, .15, .1)), np.array((-.45, .12, .9)), np.array((.5, -.8, -.5))
    a.l.hold, a.l.fist = 1., k((0, .3), (.2, .12), (.7, .12), (.85, .3))
    a.mark('beep', beep)
    a.notes['hand'] = [round(float(v), 3) for v in glass]
    carried(a, base, (.17, .28, .14), turned=q)
    return a


@action
def till():
    """Two keys, a think, the big one from a height; the drawer jumps out into the belly as it does
    every time, and is shut with the hip of the hand."""
    a = K.Act(1.45)
    k = a.k
    at = np.array((.17, 1.12, .60))
    t1, t2, big, shut = .22, .34, .60, 1.02
    turn = k((0, 0), (.17, 1), (1.08, 1), (1.45, 0))
    hit = k((.60, 0), (.69, 1), (.80, .55), (.92, .5), (1.02, 0), (1.45, 0))
    h, c, d = a.hips, a.chest, a.head
    a.weight, a.lean = k((0, 0), (.2, .45), (1.0, .35), (1.45, 0)), .028 * turn - .075 * hit
    h.y, h.yaw, h.pitch = -.02 - .02 * hit, 9 * turn, -3 + 5 * turn - 4 * hit
    c.yaw = 21 * turn + k((big - .14, 0), (big - .05, -7), (big, 5), (.8, 0))
    c.pitch = 8 + 13 * turn + k((big - .14, 0), (big - .06, -8), (big + .01, 7), (.70, -15), (.90, -5), (shut, 5), (1.28, 0))
    c.roll = -3 * turn
    d.yaw, d.pitch = 27 * k((0, 0), (.13, 1), (1.02, 1), (1.3, 0)), 9 + 19 * turn + k((.40, 0), (.50, -9), (big, 8), (.72, 14), (.9, 6), (1.28, 0))
    d.roll = k((.38, 0), (.48, 8), (big, 0))
    a.fr.heel = 16 * turn
    a.fr.z = a.fr.z - .02
    keys = [(-.02, .0, .0), (.045, .0, .02), (.0, -.012, -.02)]
    y = k((0, -.38), (.12, .11), (t1, 0), (t1 + .055, .10), (t2, 0), (t2 + .07, .10), (big - .06, .23), (big, -.012), (big + .06, .06), (.86, .02), (shut, -.035), (1.12, -.03), (1.24, -.01), (1.32, -.10), (1.45, -.4))
    x = k((0, -.36), (.12, keys[0][0]), (t1 + .03, keys[0][0]), (t2 - .02, keys[1][0]), (t2 + .04, keys[1][0]), (big - .04, keys[2][0]), (.86, -.04), (shut, -.06), (1.12, -.06), (1.26, -.20), (1.45, -.36))
    z = k((0, -.5), (.12, -.03), (t1, 0), (t2, .02), (big - .06, -.09), (big, -.02), (.72, -.14), (.90, -.17), (shut, .0), (1.1, -.01), (1.24, -.23), (1.32, -.36), (1.45, -.48))
    a.r.to = at + np.stack([x, y, z], -1)
    a.r.hold = k((0, 0), (.09, 1), (1.26, 1), (1.44, 0))
    flat = k((.8, 0), (.92, 1), (1.35, 1))[:, None]
    a.r.thumbs = np.array((.95, .1, .15)) * (1 - flat) + np.array((.8, .55, -.1)) * flat
    a.r.fingers = np.array((.2, -.55, .85)) * (1 - flat) + np.array((.3, .5, .8)) * flat
    a.r.elbow = np.array((-.85, -.45, -.3))
    a.r.fist = k((0, .2), (.1, .75), (big - .1, .75), (big, .8), (.8, .3), (.92, .04), (1.12, .05), (1.45, .2))
    a.r.point = k((0, 0), (.1, .85), (big + .05, .85), (.8, 0))
    a.r.fwd, a.r.bend = k((1.2, 34), (1.45, 4)), k((1.2, 40), (1.45, 14))
    # the left hand holds on to the counter, and flinches
    a.l.to = np.array((.33, 1.068, .44)) + np.stack([0 * hit, .055 * hit + k((0, .02), (.12, .075), (.2, 0), (1.05, 0), (1.15, .03), (1.24, .0)), -.05 * hit + k((1.05, 0), (1.24, -.18))], -1)
    a.l.thumbs, a.l.fingers, a.l.elbow = np.array((-.85, .1, .45)), np.array((.4, -.25, .85)), np.array((.8, -.5, -.4))
    a.l.hold, a.l.fist = k((0, 0), (.16, 1), (1.18, 1), (1.42, 0)), k((0, .2), (.16, .12), (.66, .12), (.7, .0), (.9, .15))
    a.l.fwd, a.l.bend = k((0, 4), (.16, 30), (1.12, 30), (1.45, 4)), k((0, 14), (.16, 40), (1.12, 40), (1.45, 14))
    for m in (t1, t2, big):
        a.mark('key', m)
    a.mark('drawer', big + .03)
    a.mark('shut', shut)
    a.notes['hand'] = [round(float(v), 3) for v in at]
    b, n = slab((.17, 1.10, .76), (.36, .16, .30), 3500)
    a.prop(b, (92, 104, 120), n)
    out = k((big + .02, 0), (big + .08, .20), (.74, .185), (shut - .04, .185), (shut + .02, 0), (1.45, 0))
    b, n = slab(np.array((.17, 1.02, .74)) - K.Z * out[:, None], (.30, .05, .28), 1800, turned=K.turn(K.Y, 0 * out))
    a.prop(b, (190, 170, 120), n)
    return a


# ---------------------------------------------------------------- customers at the counter. The place where things change hands
# is in front of them and to their right, because they stand half turned to the clerk

COUNTER = np.array((-.42, 1.05, .56))


@action
def look_down():
    """Something in the floor. The head goes first, the rest of the body follows it down to make
    sure, tilts, and comes up slower than it went."""
    a = K.Act(2.6)
    k = a.k
    see = k((0, 0), (.10, -.06), (.42, .62), (.62, .60), (.95, 1), (1.62, 1.03), (2.25, .02), (2.6, 0))
    h, c, d = a.hips, a.chest, a.head
    a.weight, a.lean = k((0, 0), (.5, .35), (1.1, -.2), (1.7, -.3), (2.6, 0)), .012 * see
    h.y, h.pitch = -.018 - .055 * see, -3 + 13 * see
    c.pitch, c.yaw = 9 + 34 * a.late(see, .05), k((.6, 0), (1.0, 6), (1.6, 7), (2.3, 0))
    d.pitch = 8 + k((0, 0), (.08, -5), (.30, 40), (.60, 42), (1.0, 48), (1.6, 49), (2.05, 26), (2.35, -4), (2.6, 0))
    d.roll = k((.55, 0), (.86, 13), (1.55, 14), (1.9, -4), (2.3, 0))
    d.yaw = k((.5, 0), (.9, -6), (1.35, 7), (1.6, 7), (2.1, 0))
    rest = k((.30, 0), (.86, 1), (1.62, 1), (2.05, 0))
    for arm, m in ((a.l, 1), (a.r, -1)):
        arm.to = np.stack([np.full(a.frames, m * .135), .600 - .02 * see, .165 + .02 * see], -1)
        arm.thumbs, arm.fingers, arm.elbow = np.array((-m * .85, .35, .3)), np.array((m * .3, -.65, .6)), np.array((m * .9, .1, -.4))
        arm.hold = rest
        arm.fwd, arm.bend = 5 + 16 * see, 14 + 12 * see
        arm.fist, arm.palm, arm.spin = .2 - .08 * rest, 20, 16
    a.mark('look', .42)
    return a


@action
def talk():
    """Hands do half of it: a beat, a smaller one, both open for the point, and let drop."""
    a = K.Act(2.6, loop=True)
    k = a.k
    w = stand(a, k((0, .35), (.9, .45), (1.45, -.4), (2.2, -.35)), tilt=3.5)
    h, c, d = a.hips, a.chest, a.head
    beat = k((0, 0), (.16, -.35), (.34, 1), (.52, .45), (.70, .85), (.92, .3), (1.10, -.2), (1.36, 1.15), (1.70, .95), (2.05, .05), (2.45, 0))
    h.y, h.pitch = -.018 - .010 * k((0, 0), (.34, 1), (.55, 0), (.70, .6), (1.0, 0), (1.38, 1.2), (1.8, 0)), -4
    c.pitch = 9 + 5 * a.late(beat, .03)
    c.yaw = k((.1, 0), (.4, 8), (.95, 5), (1.45, -7), (1.9, -6), (2.4, 0))
    d.pitch = 6 + k((0, 0), (.20, -5), (.38, 9), (.55, 2), (.74, 8), (1.05, -4), (1.40, 9), (1.75, 3), (2.2, 0))
    d.roll = k((0, 0), (.45, 5), (1.0, 3), (1.45, -9), (1.95, -7), (2.4, 0))
    d.yaw = k((0, 0), (.4, -5), (1.1, -3), (1.5, 6), (2.2, 2))
    up = np.array((0, 1., 0))
    r = np.stack([-.20 - .085 * beat, .885 + .205 * beat, .27 + .085 * beat], -1)
    l = k((0, 0), (.95, 0), (1.12, -.1), (1.38, 1), (1.72, .92), (2.1, 0))
    a.r.to, a.r.hold = r, 1.
    a.r.thumbs, a.r.fingers = np.array((-.85, .45, .1)), np.array((.18, .30, .9))
    a.r.elbow = np.array((-.7, -.7, -.35))
    a.r.fist = a.loose(k((0, .3), (.34, .06), (.5, .3), (.70, .1), (1.0, .35), (1.36, .0), (1.8, .1), (2.3, .3)), 4, .5)
    a.l.to = np.stack([.20 + .10 * l, .80 + .29 * l, .16 + .18 * l], -1)
    a.l.thumbs, a.l.fingers = np.array((.85, .45, .1)), np.array((-.18, .30 , .9))
    a.l.elbow = np.array((.7, -.7, -.35))
    a.l.hold, a.l.fist = np.clip(l * 1.3, 0, 1), k((1.1, .25), (1.38, .02), (1.8, .1), (2.2, .25))
    a.l.fwd, a.l.bend, a.l.out = 6, 20, 9
    a.r.up, a.l.up = 7 * beat, 9 * l - 1
    return a


@action
def ask():
    """In towards the clerk, one hand opening over the counter, and it hangs there with the
    eyebrows until it has been heard."""
    a = K.Act(1.9)
    k = a.k
    go = k((0, 0), (.13, -.16), (.42, 1), (1.12, .94), (1.55, .05), (1.9, 0))
    h, c, d = a.hips, a.chest, a.head
    a.weight, a.lean = k((0, 0), (.13, .3), (.42, -.7), (1.15, -.6), (1.9, 0)), .035 * go
    h.y, h.pitch, h.yaw, h.roll = -.02 - .012 * go, -4 + 8 * go, -6 * go, -4 * go
    c.pitch, c.yaw, c.roll = 9 + 15 * go, -16 * a.late(go, .03), 4 * go
    d.pitch = 7 + k((0, 0), (.12, 6), (.40, -9), (.66, -3), (.80, -10), (1.2, -7), (1.6, 3), (1.9, 0))
    d.yaw, d.roll = -10 * go, k((.2, 0), (.52, -12), (1.15, -12), (1.55, 2), (1.9, 0))
    a.fl.heel = 20 * np.clip(go, 0, 1)
    a.fr.z = a.fr.z + .05
    shrug = k((.5, 0), (.70, 1), (.98, .9), (1.2, 0))
    a.r.to = np.stack([-.19 - .13 * go, .80 + .245 * go + .035 * shrug, .14 + .335 * go], -1)
    a.r.thumbs, a.r.fingers = np.array((-.85, .4, -.1)), np.array((-.25, .22, .9))
    a.r.elbow, a.r.hold = np.array((-.6, -.8, -.3)), k((0, 0), (.16, .9), (1.4, .9), (1.75, 0))
    a.r.fist = k((0, .25), (.30, .4), (.46, .0), (1.1, .08), (1.5, .25))
    a.r.fwd, a.r.bend = k((1.3, 24), (1.9, 4)), k((1.3, 40), (1.9, 14))
    a.r.up, a.l.up = 12 * shrug + 2 * go, 14 * shrug
    a.l.fwd, a.l.out, a.l.bend, a.l.palm = 5 + 6 * shrug, 8 + 11 * shrug, 14 + 30 * shrug, 20 - 60 * shrug
    a.l.fist = .22 - .15 * shrug
    a.mark('point', .46)
    return a


@action
def accept():
    """Takes it off the counter with the right hand, has a look at it, and tucks it in."""
    a = K.Act(1.7)
    k = a.k
    touch = .5
    go = k((0, 0), (.16, -.14), (touch, 1), (.60, 1.0), (.92, .08), (1.12, -.04), (1.7, 0))
    h, c, d = a.hips, a.chest, a.head
    a.weight, a.lean = k((0, 0), (.16, .4), (touch, -.75), (.62, -.7), (1.0, .35), (1.7, .2)), .03 * go
    h.y, h.pitch, h.yaw = -.02 - .012 * np.clip(go, 0, 1), -4 + 9 * go, -8 * go
    c.pitch, c.yaw, c.roll = 9 + 17 * go + k((.8, 0), (1.05, 3), (1.7, -2)), -21 * go, 6 * go
    d.pitch = 7 + k((0, 0), (.3, 12), (.6, 14), (.85, 20), (1.22, 21), (1.45, 0), (1.7, 3))
    d.yaw, d.roll = -20 * k((0, 0), (.28, 1), (.62, 1), (.95, 0)), k((.7, 0), (1.0, 9), (1.25, 8), (1.5, 0))
    a.fl.heel = 22 * np.clip(go, 0, 1)
    a.fr.z = a.fr.z + .05
    at = COUNTER
    base0 = np.array((at[0] - .02, 1.005, at[2] + .075))
    move = k((touch + .03, 0), (touch + .12, .12), (.92, 1.03), (1.04, .98), (1.2, 1))
    base = base0 + (TRAY - base0) * move[:, None] + K.Y * k((touch, 0), (touch + .12, .05), (.80, .055), (.95, -.014), (1.1, 0))[:, None]
    base = base + K.Y * k((.95, 0), (1.1, .04), (1.25, .04), (1.42, 0))[:, None]
    grip = np.array((.02, .13, -.075))
    out = np.stack([k((0, -.2), (.15, -.18), (touch, at[0])), k((0, .73), (.15, .82), (.36, 1.19), (touch, base0[1] + grip[1])), k((0, .09), (.15, .20), (.30, .40), (touch, at[2]))], -1)
    wrap = k((touch + .1, 0), (.90, 1))[:, None]
    show = (a.t >= touch - 1e-6)[:, None]
    a.r.to = np.where(show, base + grip, out) * (1 - wrap) + (base + (-.052, 0, -.02)) * wrap
    a.r.thumbs = np.array((.25, .92, .05)) * (1 - wrap) + np.array((-1, .15, .1)) * wrap
    a.r.fingers = np.array((-.1, -.15, .95)) * (1 - wrap) + np.array((.45, .12, .9)) * wrap
    a.r.elbow, a.r.hold = np.array((-.7, -.7, -.3)), k((0, 0), (.16, .9), (.3, 1), (1.7, 1))
    a.r.fist, a.r.thumb = k((0, .2), (.3, .03), (touch, .1), (touch + .07, .5), (.85, .5), (1.0, .3)), k((0, .2), (.3, 0), (touch + .07, .6), (.9, .1))
    a.l.to = base + (.052, 0, -.02)
    a.l.thumbs, a.l.fingers, a.l.elbow = np.array((1, .15, .1)), np.array((-.45, .12, .9)), np.array((.5, -.8, -.5))
    a.l.hold = k((touch, 0), (.90, 1), (1.7, 1))
    a.l.fwd, a.l.out, a.l.bend, a.l.fist = k((0, 4), (touch, -12), (.85, 24)), k((0, 8), (touch, 14)), k((0, 14), (touch, 24), (.85, 60)), k((touch, .15), (.8, .1), (.95, .3))
    a.mark('touch', touch)
    a.mark('held', .92)
    a.notes['hand'] = [round(float(v), 3) for v in (at[0], base0[1] + grip[1], at[2])]
    carried(a, base)
    return a


@action
def pay():
    """Down into the pocket after it, up on one hip to get to the bottom; counted out with a slap."""
    a = K.Act(1.85)
    k = a.k
    put_ = 1.06
    dig = k((0, 0), (.24, 1), (.42, .82), (.52, 1.04), (.64, .9), (.80, 0), (1.85, 0))
    go = k((.62, 0), (.72, -.06), (put_, 1), (1.22, .96), (1.55, .04), (1.85, 0))
    h, c, d = a.hips, a.chest, a.head
    a.weight, a.lean = k((0, 0), (.22, .75), (.62, .7), (put_, -.65), (1.25, -.55), (1.85, 0)), .03 * go
    h.y, h.pitch, h.yaw, h.roll = -.02 - .01 * dig, -4 + 8 * go, 5 * dig - 8 * go, 5 * dig - 3 * go
    c.pitch, c.yaw, c.roll = 9 + 5 * dig + 15 * go, -7 * dig - 19 * go, 11 * dig + 4 * go
    d.pitch = 7 + k((0, 0), (.16, 17), (.55, 20), (.74, 4), (put_, 13), (1.25, 12), (1.5, -4), (1.85, 0))
    d.yaw, d.roll = -20 * dig - 16 * go, 4 * dig + k((.3, 0), (.5, 7), (.7, 0))
    a.fr.z, a.fr.heel, a.fl.heel = a.fr.z + .04, 16 * np.clip(dig, 0, 1), 20 * np.clip(go, 0, 1)
    pocket = np.array((-.205, .765, .045))
    at = np.array((COUNTER[0], 1.062, COUNTER[2]))
    path = np.stack([k((0, -.235), (.12, -.29), (.24, pocket[0]), (.66, pocket[0]), (.76, -.27), (put_, at[0]), (1.24, at[0] + .01), (1.85, -.23)),
                     k((0, .72), (.12, .86), (.24, pocket[1] - .01), (.40, pocket[1] + .03), (.52, pocket[1] - .025), (.64, pocket[1]), (.76, .93), (.92, 1.15), (put_, at[1]), (1.14, at[1] + .045), (1.21, at[1]), (1.32, at[1] + .05), (1.44, at[1] - .0), (1.85, .72)),
                     k((0, .08), (.12, .05), (.24, pocket[2]), (.64, pocket[2]), (.76, .20), (.88, .40), (put_, at[2]), (1.24, at[2] - .01), (1.85, .09))], -1)
    a.r.to = path
    down = k((.7, 0), (.95, 1), (1.85, 1))[:, None]
    a.r.thumbs = np.array((.55, .05, .8)) * (1 - down) + np.array((.95, .1, .1)) * down
    a.r.fingers = np.array((.15, -.95, .15)) * (1 - down) + np.array((-.05, -.18, .95)) * down
    a.r.elbow = np.array((-.85, -.2, -.6))
    a.r.hold = k((0, 0), (.12, 1), (1.35, 1), (1.8, 0))
    a.r.fist = k((0, .2), (.15, .02), (.3, .15), (.5, .1), (.62, .7), (.95, .7), (put_, .12), (1.3, .1), (1.6, .25))
    a.r.up = 6 * dig
    a.l.fwd, a.l.out, a.l.bend, a.l.up = 4 - 5 * go, 8 + 7 * dig + 3 * go, 14 + 12 * dig, 5 * dig
    a.mark('pocket', .26)
    a.mark('touch', put_)
    a.notes['hand'] = [round(float(v), 3) for v in at]
    return a


@action
def happy():
    """It takes a moment to arrive. Then both fists go up over the head, twice, on the toes; and
    come down under the chin, remembering where this is."""
    a = K.Act(2.2)
    k = a.k
    up = k((0, 0), (.20, -.55), (.40, 1), (.57, -.45), (.76, 1.12), (.95, -.35), (1.15, .1), (1.4, 0))
    glad = k((0, 0), (.18, .0), (.38, 1), (1.45, 1), (1.85, .1), (2.2, 0))
    p, q = np.clip(up, 0, 2), np.clip(-up, 0, 1)
    h, c, d = a.hips, a.chest, a.head
    a.weight, a.lean = k((0, 0), (.3, .12), (.56, -.3), (.95, .35), (1.5, .5), (2.2, 0)), .02 * p
    h.y = -.016 + .075 * p - .16 * q
    a.fl.heel, a.fr.heel = 46 * p, 42 * p
    a.fl.y = a.fr.y = .055 * np.clip((up - .5) * 2, 0, 1)
    h.pitch = -5 + 9 * q
    c.pitch = 9 - 12 * glad + 20 * q
    c.roll = k((.3, 0), (.45, -6), (.80, 7), (1.1, -3), (1.6, 0))
    d.pitch = 7 + k((0, 0), (.16, 12), (.40, -22), (.57, 0), (.78, -22), (.98, 2), (1.25, -9), (1.7, 5), (2.2, 0))
    d.roll = k((.3, 0), (.5, 7), (.80, -8), (1.15, 11), (1.6, 7), (2.0, 0))
    fold_ = k((.95, 0), (1.18, 1))[:, None]
    m = stand_off(a, (0, 1.05, .27), lag=.03, how=1.)
    n = stand_off(a, (0, 1.47, .11), lag=.02, how=.6)
    wild = k((.38, 1), (.57, .1), (.76, 1.1), (.95, .4), (1.1, 0))
    for arm, s in ((a.l, 1), (a.r, -1)):
        high = n + np.stack([s * (.285 + .045 * wild), -.13 + .27 * wild, .05 + 0 * wild], -1)
        arm.to = high * (1 - fold_) + (m + (s * .085, 0, 0)) * fold_
        arm.thumbs = np.array((-s * .5, .3, -.8)) * (1 - fold_) + np.array((-s * .25, .85, -.3)) * fold_
        arm.fingers = np.array((-s * .35, .85, .2)) * (1 - fold_) + np.array((-s * .7, .25, .55)) * fold_
        arm.elbow = np.array((s * 1., -.35, -.05))
        arm.hold = k((.10, 0), (.24, .5), (.38, 1), (1.45, 1), (1.88, 0))
        arm.fist, arm.thumb = k((0, .2), (.3, .95), (1.4, .9), (1.8, .22)), k((0, .2), (.3, .8), (1.7, .2))
        arm.up = 12 * glad + 8 * p
        arm.fwd, arm.bend, arm.out = 5 + 14 * glad, 14 + 40 * glad, 8
    a.mark('up', .40)
    a.mark('up', .76)
    return a


@action
def upset():
    """All the air goes in, and then all of it goes out: shoulders, knees, arms, last the head, which
    says no to the floor."""
    a = K.Act(2.7)
    k = a.k
    air = k((0, 0), (.34, 1), (.46, 1), (.80, -1.12), (1.05, -.92), (2.1, -.9), (2.7, 0))
    slump = np.clip(-air, 0, 2)
    puff = np.clip(air, 0, 1)
    h, c, d = a.hips, a.chest, a.head
    a.weight, a.lean = k((0, 0), (.5, .1), (.95, .55), (2.1, .6), (2.7, 0)), -.008 * puff
    h.y = -.016 + .012 * puff - .070 * slump
    h.pitch = -4 - 4 * puff - 5 * slump
    h.roll, c.roll = 4 * slump, -4 * slump
    c.pitch = 9 - 13 * puff + 23 * a.late(slump, .04)
    d.pitch = 7 - 14 * a.late(puff, .03) + 40 * a.late(slump, .13)
    no = a.loose(k((1.05, 0), (1.22, 1), (1.45, -1), (1.68, .8), (1.88, -.4), (2.05, 0)), 4, .7)
    d.yaw = 17 * no
    d.roll = 5 * slump
    c.yaw = 3 * a.late(no, .08)
    a.fl.knee, a.fr.knee = 6 * slump, 9 * slump
    a.fr.z = a.fr.z + .03
    swing = a.loose(k((0, 0), (.36, 0), (.46, 0), (.72, 1), (2.1, 1), (2.7, 0)), 1.6, .22)
    for arm, s in ((a.l, 1), (a.r, -1)):
        arm.up = 13 * puff - 9 * slump
        arm.front = 16 * slump
        arm.fwd = 5 - 4 * puff + 15 * swing
        arm.out = 8 + 6 * puff - 2 * slump
        arm.bend = 14 + 12 * puff - 6 * swing
        arm.wrist, arm.spin, arm.palm = 5 + 14 * a.late(swing, .08), 10 + 14 * slump, 15 + 18 * slump
        arm.fist = .2 + .35 * puff
        arm.hang = 1.
    a.mark('sigh', .52)
    return a


import more  # noqa: E402,F401  the rest of them, in a file of their own
import own  # noqa: E402,F401
import habit  # noqa: E402,F401
