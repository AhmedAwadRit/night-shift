"""What guests do of their own accord: at a shelf, at the counter, and for each of the eight
regulars a way to stand and one gesture nobody else has. Anybody might stand or do so: what a
regular really is stays with the floor. more.py says how an action is written."""
import numpy as np

import kit as K
from acts import action, stand, stand_off
from more import SIDES, ease, hand, look_bus, path, tired

READ = (.3, .9, 0), (.1, -.15, .95), (-.8, -.7, .1)              # a hand that points: thumb, fingers, elbow


def reaches(a, at):
    a.notes['hand'] = [round(float(v), 3) for v in at]


def on_off(k, *t):
    """0, up, stays, down: four seconds."""
    return np.clip(k((0, 0), (t[0], 0), (t[1], 1), (t[2], 1), (t[3], 0), (t[3] + 1, 0)), 0, 1)


# ---------------------------------------------------------------- at a shelf

@action
def label():
    """What is in it. A finger under the words, two lines, and the head goes along. It is in it."""
    a = K.Act(2.8)
    k = a.k
    tired(a)
    near = k((0, 0), (.12, -.12), (.50, 1), (2.0, 1), (2.42, -.1), (2.8, 0))
    line = k((0, -1), (.52, -1), (1.12, 1), (1.30, -1), (1.88, .8), (2.8, .8))
    a.weight, a.lean = k((0, 0), (.5, -.55), (2.0, -.4), (2.5, 0), (2.8, 0)), .025 * near
    c, d = a.chest, a.head
    c.pitch, c.yaw = 11 + 15 * near, 7 * near - 4 * line * near
    d.pitch = 8 + 8 * near + k((1.95, 0), (2.12, 11), (2.3, -3), (2.5, 0), (2.8, 0))
    d.yaw, d.roll = -11 * line * np.clip(near, 0, 1), 5 * near
    a.fl.heel = 16 * np.clip(near, 0, 1)
    ease(a)
    w = on_off(k, .08, .42, 1.95, 2.4)
    at = np.array((-.05, .98, .62))
    hand(a.r, np.stack([at[0] - .075 * line, at[1] - .03 * k((1.12, 0), (1.30, 1)), at[2] + 0 * w], -1), *READ, w)
    a.r.fist, a.r.point = .24 + .52 * w, .9 * w
    a.mark('touch', .5)
    a.mark('held', 1.95)
    reaches(a, at)
    return a


@action
def turn_over():
    """Tips it back to see what is underneath, the head on one side; lets it down, and gives it a
    push so that nobody will know."""
    a = K.Act(2.9)
    k = a.k
    tired(a)
    near = k((0, 0), (.10, -.12), (.40, 1), (2.2, .9), (2.55, -.08), (2.9, 0))
    tip = k((.40, 0), (.78, 1), (1.45, .85), (1.72, 0), (2.9, 0))
    push = k((1.72, 0), (1.9, -.3), (2.05, 1), (2.25, 0), (2.9, 0))
    a.weight, a.lean = k((0, 0), (.45, -.5), (1.4, -.7), (2.2, 0), (2.9, 0)), .03 * near
    c, d = a.chest, a.head
    a.hips.y = -.02 - .035 * np.clip(tip, 0, 1)
    c.pitch, c.yaw, c.roll = 11 + 11 * near + 5 * tip, 9 * near, 7 * tip
    d.pitch, d.roll, d.yaw = 8 + 9 * near + 5 * tip, 20 * a.late(tip, .06), -7 * tip
    a.fl.heel = 20 * np.clip(near, 0, 1)
    ease(a)
    w = on_off(k, .05, .32, 2.12, 2.55)
    at = np.array((-.06, 1.0, .62))
    q = K.turn(K.X, -34 * tip)
    hand(a.r, at + np.stack([0 * w, .035 * tip, -.05 * tip + .03 * push], -1), K.rot(q, np.array((.1, .92, -.1))), K.rot(q, np.array((.42, -.1, .9))), (-.8, -.65, -.2), w)
    a.r.fist, a.r.thumb = k((0, .24), (.36, .05), (.5, .5), (1.7, .5), (1.85, .02), (2.9, .24)), k((0, .2), (.5, .6), (1.7, .6), (1.85, .1), (2.9, .2))
    a.l.out, a.l.fwd = 8 + 8 * tip, 5 - 9 * tip
    a.mark('touch', .4)
    a.mark('held', 2.1)
    reaches(a, at)
    return a


@action
def price():
    """Down to the little sign, hands on the knees. How much? Up again faster than down, and a hand
    to where the money is."""
    a = K.Act(2.6)
    k = a.k
    tired(a)
    down = k((0, 0), (.10, -.1), (.50, 1), (1.05, 1), (1.22, -.55), (1.6, -.4), (2.2, 0), (2.6, 0))
    p, q = np.clip(down, 0, 1), np.clip(-down, 0, 1)
    a.weight, a.lean = k((0, 0), (.5, .2), (1.2, -.6), (2.1, -.4), (2.6, 0)), .03 * p - .05 * q
    h, c, d = a.hips, a.chest, a.head
    h.y, h.pitch = -.02 - .075 * p, -4 + 11 * p
    c.pitch = 11 + 26 * p - 22 * q
    d.pitch = 8 + 2 * p - 10 * q + k((1.5, 0), (1.95, 12), (2.4, 0), (2.6, 0))
    d.yaw = a.loose(k((1.35, 0), (1.52, 12), (1.72, -12), (1.92, 7), (2.1, 0), (2.6, 0)), 5, .7)
    ease(a)
    w = on_off(k, .15, .48, 1.0, 1.24)
    for s, g in SIDES:
        arm = getattr(a, s)
        hand(arm, np.array((g * .15, .56, .21)), (-g * .8, .3, .4), (g * .1, -.75, .6), (g * .8, .1, -.6), w)
    pat = on_off(k, 1.3, 1.62, 2.05, 2.5)
    a.r.to = a.r.to * (1 - pat[:, None]) + stand_off(a, (-.06, 1.12, .20), lag=0., how=1.) * pat[:, None]
    a.r.thumbs, a.r.fingers = np.where(pat[:, None] > .02, (.2, .9, .1), a.r.thumbs), np.where(pat[:, None] > .02, (.85, .25, -.2), a.r.fingers)
    a.r.elbow = np.where(pat[:, None] > .02, (-.85, -.7, -.1), a.r.elbow)
    a.r.hold = np.maximum(w, pat)
    a.r.fist = .24 - .14 * pat
    return a


def mirrored(a):
    """The same action by somebody left-handed."""
    m = np.array((-1., 1, 1))
    a.l, a.r, a.fl, a.fr = a.r, a.l, a.fr, a.fl
    for b in (a.hips, a.chest, a.head, a.fl, a.fr):
        b.x, b.yaw = -np.asarray(b.x), -np.asarray(b.yaw)
        if hasattr(b, 'roll'):
            b.roll = -np.asarray(b.roll)
    for arm in (a.l, a.r):
        for n in ('to', 'thumbs', 'fingers', 'elbow'):
            if getattr(arm, n) is not None:
                setattr(arm, n, np.asarray(getattr(arm, n), float) * m)
    a.weight = -np.asarray(a.weight)
    return a


@action
def look_bus_r():
    """The bus on the other side."""
    return mirrored(look_bus())


# ---------------------------------------------------------------- at the counter

@action
def sigh():
    """In, all the way up to the shoulders. And out, down to the knees."""
    a = K.Act(2.3)
    k = a.k
    tired(a)
    air = k((0, 0), (.55, 1), (.72, 1.02), (1.10, -1), (1.5, -.75), (2.3, 0))
    p, q = np.clip(air, 0, 1.1), np.clip(-air, 0, 1)
    a.weight = k((0, 0), (.6, .15), (1.15, -.55), (1.7, -.4), (2.3, 0))
    h, c, d = a.hips, a.chest, a.head
    h.y = -.02 + .014 * p - .03 * q
    c.pitch = 11 - 9 * p + 10 * q
    d.pitch = 8 - 11 * p + 15 * a.late(q, .08)
    d.yaw = k((1.05, 0), (1.3, 9), (1.6, -7), (1.9, 0), (2.3, 0))
    d.roll = 7 * q
    ease(a)
    for s, g in SIDES:
        arm = getattr(a, s)
        arm.up, arm.front = -3 + 15 * p - 7 * q, 6 + 6 * q
        arm.out, arm.fwd = 8 + 7 * p, 5 + 7 * a.late(q, .1)
    a.mark('sigh', .8)
    return a


@action
def hail():
    """Excuse me. A hand, not too high, and up on the toes behind it. Down again as if it had never
    been."""
    a = K.Act(2.1)
    k = a.k
    tired(a)
    up = k((0, 0), (.10, -.12), (.40, 1.04), (.52, 1), (1.35, .94), (1.75, -.05), (2.1, 0))
    p = np.clip(up, 0, 1)
    wag = np.sin((a.t - .5) * 2 * np.pi / .40) * on_off(k, .42, .55, 1.05, 1.3)
    a.weight = k((0, 0), (.4, .5), (1.4, .4), (1.9, 0), (2.1, 0))
    a.lean = .02 * p
    h, c, d = a.hips, a.chest, a.head
    h.y = -.02 + .030 * p - .02 * np.clip(-up, 0, 1)
    a.fl.heel, a.fr.heel = 16 * p, 24 * p
    c.pitch, c.roll = 11 - 8 * p, 5 * p
    d.pitch, d.roll = 8 - 12 * p + k((1.4, 0), (1.7, 10), (2.05, 0), (2.1, 0)), -6 * p + 3 * wag
    ease(a)
    w = on_off(k, .04, .22, 1.52, 1.95)
    hand(a.r, path(k, (0, -.23, .75, .10), (.16, -.29, 1.02, .30), (.40, -.33, 1.64, .20), (1.32, -.33, 1.60, .21), (1.55, -.32, 1.14, .30), (1.95, -.23, .76, .11), (2.1, -.23, .75, .10)) + K.X * (-.035 * wag)[:, None],
         np.stack([.9 + 0 * w, .22 * wag, -.25 + 0 * w], -1), np.stack([-.22 * wag, .95 + 0 * w, .12 + 0 * w], -1), (-.9, -.5, .05), w)
    a.r.fist, a.r.thumb, a.r.up = .24 - .20 * w, .15, -3 + 9 * p
    a.mark('up', .4)
    return a


@action
def bell():
    """It stands just too far away for anybody. All of them on one foot, the flat hand twice; a
    moment; and once more."""
    a = K.Act(2.4)
    k = a.k
    tired(a)
    go = k((0, 0), (.12, -.15), (.50, 1), (1.45, 1), (1.95, -.06), (2.4, 0))
    p = np.clip(go, 0, 1)
    hit = sum(np.exp(-((a.t - t) / .055) ** 2) for t in (.60, .84, 1.36))
    a.weight = k((0, 0), (.45, 1), (1.45, 1), (2.0, .1), (2.4, 0))
    a.lean = .05 * p
    h, c, d = a.hips, a.chest, a.head
    h.y = -.02 + .012 * p
    c.pitch, c.yaw, c.roll = 11 + 7 * p, -13 * p, -13 * p
    d.pitch, d.yaw = 8 + 4 * p - k((.95, 0), (1.12, 15), (1.3, 3), (1.7, 0), (2.4, 0)), 20 * p - k((.9, 0), (1.08, 26), (1.25, 24), (1.4, 0), (2.4, 0))
    d.roll = 7 * p
    # the other foot comes off the floor to make up for it
    a.fr.y, a.fr.x = .10 * on_off(k, .20, .50, 1.45, 1.85), a.fr.x - .05 * p
    a.fr.heel, a.fl.heel = 26 * p, 8 * p
    ease(a)
    at = np.array((.42, 1.08, .46))
    w = on_off(k, .06, .34, 1.48, 1.95)
    hand(a.l, at + np.stack([0 * w, .085 * (1 - np.clip(hit, 0, 1)), 0 * w], -1), (-.5, .15, .85), (.55, -.10, .85), (.85, -.5, -.25), w)
    a.l.fist, a.l.thumb = .24 - .20 * w, .1
    a.r.out, a.r.fwd = 8 + 24 * p, 5 - 10 * p
    a.mark('touch', .60)
    a.mark('held', 1.40)
    a.notes['side'] = 'l'
    reaches(a, at)
    return a


@action
def knock():
    """No bell here. Three times with the knuckles on the counter, and the chin after it."""
    a = K.Act(1.8)
    k = a.k
    tired(a)
    go = k((0, 0), (.10, -.12), (.34, 1), (1.05, .95), (1.45, -.05), (1.8, 0))
    hit = sum(np.exp(-((a.t - t) / .045) ** 2) for t in (.42, .60, .78))
    a.weight, a.lean = k((0, 0), (.4, -.5), (1.1, -.4), (1.6, 0), (1.8, 0)), .035 * go
    c, d = a.chest, a.head
    c.pitch, c.yaw = 11 + 8 * go + 2 * hit, 9 * go
    d.pitch, d.roll = 8 - 9 * go + 3 * a.late(hit, .05), -9 * k((.8, 0), (1.0, 1), (1.3, .8), (1.6, 0), (1.8, 0))
    a.fl.heel = 15 * np.clip(go, 0, 1)
    ease(a)
    at = np.array((-.08, 1.08, .52))
    w = on_off(k, .04, .26, .95, 1.42)
    hand(a.r, at + np.stack([0 * w, .075 * (1 - np.clip(hit, 0, 1)), 0 * w], -1), (.75, .55, .1), (.35, -.35, .85), (-.85, -.5, -.2), w)
    a.r.fist, a.r.thumb = .24 + .62 * w, .2 + .5 * w
    a.mark('touch', .42)
    a.mark('held', .82)
    reaches(a, at)
    return a


# ---------------------------------------------------------------- how the regulars stand
# Loops, in the place of `idle` and `wait`. Stoop, gaze and the rest come on top (manner.gd).

@action
def stand_light():
    """As if the floor were warm: feet together, never quite down on the heels, the hands holding
    each other up under the chin."""
    a = K.Act(5.6, loop=True)
    k = a.k
    w = stand(a, k((0, .45), (1.5, -.5), (2.9, .4), (4.3, -.45)), tilt=3.5, wide=-.03)
    air = a.wave(1., 2.8, at=.7)
    a.hips.y, a.hips.pitch = -.006 + .010 * air, -3.
    a.fl.heel, a.fr.heel = 17 + 6 * air + 4 * w, 17 + 6 * air - 4 * w
    a.fl.yaw, a.fr.yaw = 3, 5
    a.chest.pitch, a.chest.yaw = 7 - 2 * air, 6 * a.late(w, .3)
    a.head.pitch, a.head.yaw = 4, -9 * a.late(w, .5)
    a.head.roll = a.head.roll + k((0, 6), (2.0, -4), (3.7, 7))
    m = stand_off(a, (0, 1.075, .235), lag=.05, how=1.)
    rub = np.sin(a.t * 2 * np.pi / .7) * np.clip(k((.8, 0), (1.1, 1), (2.2, 1), (2.6, 0), (5.2, 0)), 0, 1)
    for s, g in SIDES:
        arm = getattr(a, s)
        hand(arm, m + np.stack([g * .040 + 0 * w, .012 * g * rub, .010 * g * rub], -1), (-g * .2, .9, -.2), (-g * .55, .55, .5), (g * .95, -.7, .05), 1.)
        arm.fist, arm.thumb, arm.up = .30, .2, 2 + 2 * air
    a.notes['placed'] = True
    return a


@action
def stand_full():
    """A lot to carry and all of it in front. Both hands under it, the feet out, and slowly over to
    the other side with it."""
    a = K.Act(6.8, loop=True)
    k = a.k
    w = stand(a, k((0, .8), (2.4, .72), (3.4, -.78), (5.8, -.72)), tilt=4., wide=.035, lean=-.015)
    slosh = a.loose(w, .8, .22)
    breath = a.wave(1., 3.4, at=1.2)
    a.hips.y, a.hips.pitch, a.hips.yaw = -.035 - .008 * breath, -9., 4 * slosh
    a.fl.yaw, a.fr.yaw, a.fl.knee, a.fr.knee = 24, 26, 7, 7
    a.chest.pitch, a.chest.yaw = 9 - 3 * breath, -4 * slosh
    a.head.pitch = 6 + 3 * a.late(breath, .3)
    a.head.yaw = k((.4, 0), (1.4, 10), (2.6, 8), (4.2, -9), (5.6, -7))
    m = stand_off(a, (0, .905, .275), lag=.08, how=1.)
    for s, g in SIDES:
        arm = getattr(a, s)
        hand(arm, m + np.stack([g * .055 + .012 * slosh, .010 * breath, 0 * w], -1), (g * .3, .8, .45), (-g * .9, -.1, .3), (g * .9, -.6, -.25), 1.)
        arm.fist, arm.thumb, arm.up = .22, .2, -5 + 3 * breath
    a.notes['placed'] = True
    return a


@action
def stand_small():
    """As little room as possible: toes in, knees together, both fists in the front of the cardigan.
    Up to see over the counter, and down before anybody has noticed."""
    a = K.Act(4.2, loop=True)
    k = a.k
    w = stand(a, k((0, .3), (1.0, .1), (2.1, -.35), (3.2, .35)), tilt=3., wide=-.012)
    peek = np.clip(k((.45, 0), (.80, 1), (1.45, 1), (1.72, -.1), (2.2, 0)), -.1, 1)
    a.hips.y, a.hips.pitch = -.025 + .058 * peek, 1.
    a.fl.heel, a.fr.heel = 31 * np.clip(peek, 0, 1), 31 * np.clip(peek, 0, 1)
    a.fl.yaw, a.fr.yaw, a.fl.knee, a.fr.knee = -7, -6, -6, -6
    a.chest.pitch, a.chest.yaw = 11 - 7 * peek, k((1.8, 0), (2.5, 6), (3.5, -6))
    a.head.pitch = 3 - 9 * peek
    a.head.yaw = k((.7, 0), (.95, 17), (1.2, -16), (1.5, 0), (2.4, 21), (2.9, 20), (3.2, -12), (3.8, -8))
    m = stand_off(a, (0, 1.035, .225), lag=.03, how=1.)
    for s, g in SIDES:
        arm = getattr(a, s)
        hand(arm, m + np.stack([g * .085 + 0 * w, .012 * peek, 0 * w], -1), (-g * .25, .9, .1), (-g * .8, -.05, -.45), (g * .9, -.7, -.05), 1.)
        arm.fist, arm.thumb, arm.up = .92, .8, 3 + 5 * peek
    a.notes['placed'] = True
    return a


@action
def stand_perch():
    """One foot is enough. The other is put away for later; now and then it is not quite enough."""
    a = K.Act(7.6, loop=True)
    k = a.k
    tuck = np.clip(k((.7, 0), (1.15, 1), (6.2, 1), (6.7, 0), (7.5, 0)), 0, 1)
    slip = a.loose(k((3.5, 0), (3.72, 1), (3.95, 0), (7.4, 0)), 2.2, .3)
    w = stand(a, k((.3, .25), (.85, 1), (6.2, 1), (6.9, .25)), tilt=3.)
    a.hips.y, a.hips.pitch = -.006, -4.
    a.fr.y, a.fr.x, a.fr.z = .20 * tuck, a.fr.x + .065 * tuck, a.fr.z - .045 * tuck
    a.fr.heel, a.fr.knee, a.fl.yaw, a.fr.yaw = 34 * tuck, 6, 5, 6
    a.chest.pitch, a.chest.roll = 3 - 2 * a.wave(1., 3.8), a.chest.roll + 8 * slip
    a.head.pitch, a.head.roll = 6, a.head.roll - 6 * slip
    for s, g in SIDES:
        arm = getattr(a, s)
        arm.fwd, arm.out, arm.bend, arm.spin, arm.palm = -7., 5 + 20 * np.abs(slip), 7., 6., 15.
        arm.up, arm.fist = 2 + 7 * np.abs(slip), .15
    return a


@action
def stand_wide():
    """Somebody who has stood on worse floors than this. Fists on the hips, everything a little
    behind the heels, and one foot that thinks of a song."""
    a = K.Act(7.0, loop=True)
    k = a.k
    w = stand(a, k((0, .5), (3.0, .55), (3.9, -.5), (6.3, -.45)), tilt=3., wide=.06, lean=-.022)
    breath = a.wave(1., 3.5, at=1.)
    a.hips.y, a.hips.pitch = -.022, -8.
    a.fl.yaw, a.fr.yaw = 20, 23
    toe = sum(np.exp(-((a.t - t) / .09) ** 2) for t in (.9, 1.4, 1.65, 1.9, 2.4))
    a.fr.toe = 20 * toe
    a.chest.pitch, a.chest.yaw = 5 - 3 * breath, -5 * a.late(w, .2)
    a.head.pitch = 4 - 2 * breath + k((3.0, 0), (3.6, -8), (4.8, -6), (5.6, 0))
    a.head.yaw = k((.2, 0), (2.8, -4), (3.7, 24), (5.0, 21), (6.2, 0))
    for s, g in SIDES:
        arm = getattr(a, s)
        m = stand_off(a, (g * .215, .985, .055), lag=.02, how=.6)
        hand(arm, m, (g * .25, .7, -.6), (-g * .55, -.45, .7), (g * 1., -.12, -.35), 1.)
        arm.fist, arm.thumb, arm.up = .75, .5, 1 + 3 * breath
    a.notes['placed'] = True
    return a


@action
def stand_still():
    """All of it on one leg and the head turned away. Then nothing. Then, when nobody can have been
    looking, the same on the other."""
    a = K.Act(10., loop=True)
    k = a.k
    w = stand(a, k((0, .95), (3.9, .95), (5.1, -.95), (8.8, -.95)), tilt=9., wide=.005)
    side = a.late(w, .15)
    a.hips.y, a.hips.pitch, a.hips.yaw = -.012, -5., -7 * w
    a.fl.heel, a.fr.heel = 24 * np.clip(-w, 0, 1), 24 * np.clip(w, 0, 1)
    a.fl.yaw, a.fr.yaw = 10 + 14 * np.clip(-w, 0, 1), 10 + 14 * np.clip(w, 0, 1)
    a.chest.pitch, a.chest.yaw = 4, 10 * side
    a.head.pitch, a.head.yaw = 5, 24 * a.late(w, .3)
    ease(a)
    return a


@action
def stand_kept():
    """Everything drawn in: the hands small under the scarf with the ends of it, the head everywhere
    at once."""
    a = K.Act(5.2, loop=True)
    k = a.k
    w = stand(a, k((0, .55), (1.1, .5), (1.5, -.5), (3.0, -.55), (3.4, .1), (4.2, .5)), tilt=4.5)
    hop = np.abs(np.sin(a.t * 2 * np.pi / 1.3)) * np.clip(k((2.0, 0), (2.4, 1), (4.2, 1), (4.7, 0)), 0, 1)
    a.hips.y, a.hips.pitch = -.040 + .012 * hop, 4.
    a.fl.knee = a.fr.knee = 3
    a.fl.heel, a.fr.heel = 12 * hop, 15 * hop
    a.chest.pitch, a.chest.yaw = 13, 4 * a.late(w, .1)
    a.head.pitch = 2 + k((.3, 0), (.6, 8), (1.4, 8), (1.6, -4), (3.4, -3), (3.7, 7), (4.8, 5))
    a.head.yaw = k((.2, 0), (.35, 26), (1.3, 25), (1.45, -30), (2.5, -29), (2.65, 6), (3.3, 7), (3.45, -13), (4.6, -11), (4.8, 0))
    m = stand_off(a, (0, 1.10, .235), lag=.03, how=1.)
    pick_ = np.sin(a.t * 2 * np.pi / .52)
    for s, g in SIDES:
        arm = getattr(a, s)
        hand(arm, m + np.stack([g * .050 + 0 * w, .010 * g * pick_, .006 * pick_], -1), (-g * .45, .7, .3), (-g * .25, -.45, .85), (g * .75, -.95, -.05), 1.)
        arm.fist, arm.thumb, arm.up, arm.front = .55, .6, 3., 9.
    a.notes['placed'] = True
    return a


@action
def stand_beat():
    """One leg stands, the other has the drums. Thumbs in the pockets, the hips a little behind the
    music."""
    a = K.Act(4.0, loop=True)
    beat = np.exp(-((((a.t + .25) % .5) - .25) / .085) ** 2)
    sway = a.wave(1., 1.)
    slow = a.wave(1., 4.)
    stand(a, .62 + .16 * sway, tilt=6.)
    a.hips.y, a.hips.pitch, a.hips.yaw = -.024 - .008 * beat, -5., 4 * sway
    a.fr.z, a.fr.yaw, a.fl.yaw = a.fr.z + .09, 27, 8
    a.fr.heel, a.fr.knee = 21 * (1 - beat), 6
    a.chest.pitch, a.chest.yaw = 9 + 2 * beat, -5 * a.late(sway, .1) + 4 * slow
    a.head.pitch, a.head.yaw = 6 + 10 * a.late(beat, .03), 9 * slow
    a.head.roll = 5 * a.late(sway, .15)
    for s, g in SIDES:
        arm = getattr(a, s)
        m = stand_off(a, (g * .205, .90, .10), lag=.0, how=.4)
        hand(arm, m, (-g * .5, .5, .7), (-g * .15, -.9, .3), (g * .75, -.1, -.75), 1.)
        arm.fist, arm.thumb = .5, .1
        arm.up = -2 + 5 * g * a.late(sway, .05)
    a.notes['placed'] = True
    return a


# ---------------------------------------------------------------- one thing nobody else does

@action
def hair():
    """One long hair over the brow, drawn down slowly between two fingers until it springs back. Up
    there: a lamp."""
    a = K.Act(3.2)
    k = a.k
    tired(a)
    w = on_off(k, .04, .42, 1.75, 2.35)
    draw = np.clip(k((0, 0), (.50, 0), (1.55, 1), (3.2, 1)), 0, 1)
    up = k((1.55, 0), (1.95, 1), (2.6, .9), (3.0, 0), (3.2, 0))
    a.weight = k((0, 0), (.5, .5), (1.6, .3), (2.0, -.4), (2.8, 0), (3.2, 0))
    c, d = a.chest, a.head
    a.fl.heel, a.fr.heel = 14 * np.clip(up, 0, 1), 18 * np.clip(up, 0, 1)
    a.hips.y = -.02 + .02 * np.clip(up, 0, 1)
    c.pitch, c.yaw = 11 + 3 * w - 7 * up, 5 * w
    d.pitch = 8 + 13 * draw * w - 22 * up
    d.roll = 9 * w * (1 - draw) - 8 * up
    d.yaw = -6 * w + 10 * up
    ease(a)
    hand(a.r, path(k, (0, -.22, .74, .10), (.22, -.30, 1.10, .32), (.50, -.10, 1.49, .26), (.90, -.09, 1.46, .34), (1.30, -.10, 1.33, .42), (1.55, -.12, 1.20, .44), (1.68, -.17, 1.22, .45), (2.35, -.24, .78, .13), (3.2, -.22, .74, .10)), (.5, .65, -.55), (.75, .45, -.1), (-.95, -.4, .1), w)
    a.r.fist, a.r.thumb = k((0, .24), (.45, .35), (.55, .6), (1.52, .6), (1.62, .0), (2.4, .2), (3.2, .24)), k((0, .2), (.55, .8), (1.52, .8), (1.62, 0), (3.2, .2))
    a.l.out, a.l.bend = 8 + 5 * w, 14 + 10 * w
    a.notes['placed'] = True
    return a


@action
def belly():
    """A flat hand on the belly, two pats. Listens. It is all right; one more."""
    a = K.Act(3.4)
    k = a.k
    tired(a)
    w = on_off(k, .04, .40, 2.75, 3.2)
    pat = sum(np.exp(-((a.t - t) / .06) ** 2) for t in (.60, .84, 2.52))
    hear = on_off(k, 1.0, 1.32, 2.15, 2.5)
    a.weight, a.lean = k((0, 0), (.5, .3), (1.3, .7), (2.2, .6), (3.0, 0), (3.4, 0)), -.02 * w
    h, c, d = a.hips, a.chest, a.head
    h.y, h.pitch = -.02 - .015 * w, -4 - 5 * w
    c.pitch, c.roll = 11 - 3 * w + 6 * hear, 4 * hear
    d.pitch, d.roll = 8 + 11 * w + 11 * hear - 4 * pat, 17 * hear
    ease(a)
    m = stand_off(a, (0, 1.0, .265), lag=0., how=1.)
    hand(a.r, m + np.stack([-.035 + 0 * w, .015 + 0 * w, .055 * (1 - np.clip(pat, 0, 1)) * (1 - hear)], -1), (.1, .85, .3), (.95, .1, .15), (-.9, -.6, -.1), w)
    hand(a.l, m + (.06, -.085, .0), (.3, .8, .4), (-.95, -.05, .25), (.9, -.7, -.2), w)
    a.r.fist = a.l.fist = .24 - .16 * w
    a.notes['placed'] = True
    return a


@action
def bask():
    """Under the lamp, when nobody needs anything: heels up, face up, palms up, eyes shut. Then it
    remembers where it is."""
    a = K.Act(3.6)
    k = a.k
    tired(a)
    up = k((0, 0), (.14, -.2), (.70, 1), (2.45, 1.05), (2.66, -.35), (3.0, 0), (3.6, 0))
    p = np.clip(up, 0, 1.05)
    a.weight = k((0, 0), (.8, .1), (1.7, -.1), (2.7, .3), (3.6, 0))
    h, c, d = a.hips, a.chest, a.head
    h.y, h.pitch = -.02 + .062 * p - .04 * np.clip(-up, 0, 1), -4 - 3 * p
    a.fl.heel = a.fr.heel = 31 * p
    c.pitch = 11 - 15 * p
    d.pitch = 8 - 27 * a.late(p, .08)
    d.roll = 5 * a.wave(1., 1.6, at=.9) * p
    d.yaw = k((2.6, 0), (2.8, 30), (3.0, 26), (3.2, -24), (3.6, 0))
    ease(a)
    for s, g in SIDES:
        arm = getattr(a, s)
        arm.out, arm.fwd, arm.bend, arm.spin = 8 + 21 * p, 5 + 7 * p, 14 + 16 * p, 16 - 34 * p
        arm.palm, arm.fist, arm.up = 25 - 95 * p, .24 - .22 * p, -3 + 5 * p
    a.notes['face'] = ['shut', 'small_smile', .55, 2.55]
    return a


@action
def ruffle():
    """A shake that starts at the head and leaves at the coat tails. The shoulders are put back one
    after the other, and it was nothing."""
    a = K.Act(2.4)
    k = a.k
    tired(a)
    puff = k((0, 0), (.26, 1), (1.0, .8), (1.32, -.25), (1.7, 0), (2.4, 0))
    p = np.clip(puff, 0, 1)
    shake = np.sin((a.t - .2) * 2 * np.pi / .27) * on_off(k, .18, .34, .80, 1.1)
    a.weight = k((0, 0), (.3, .1), (1.2, -.3), (1.6, .25), (2.0, 0), (2.4, 0))
    h, c, d = a.hips, a.chest, a.head
    h.y, h.yaw = -.02 + .012 * p, 7 * a.late(shake, .14)
    c.pitch, c.yaw = 11 + 5 * p - 9 * np.clip(-puff, 0, 1), 15 * a.late(shake, .07)
    d.pitch, d.yaw, d.roll = 8 + 9 * p, 21 * shake, k((1.3, 0), (1.5, 15), (2.05, 14), (2.25, 0), (2.4, 0))
    ease(a)
    one = {'l': k((1.2, 0), (1.36, 1), (1.52, 0), (2.4, 0)), 'r': k((1.42, 0), (1.60, 1), (1.78, 0), (2.4, 0))}
    for s, g in SIDES:
        arm = getattr(a, s)
        arm.up = -3 + 13 * p + 13 * one[s]
        arm.out = 8 + 27 * p + 6 * g * a.late(shake, .12)
        arm.bend, arm.fwd = 14 + 26 * p, 5 - 11 * p
    return a


@action
def side():
    """An arm up, and a long look at its own ribs. A pat, a second one: still there."""
    a = K.Act(3.3)
    k = a.k
    tired(a)
    see = k((0, 0), (.14, -.1), (.62, 1), (2.4, 1), (2.85, -.05), (3.3, 0))
    p = np.clip(see, 0, 1)
    pat = sum(np.exp(-((a.t - t) / .065) ** 2) for t in (1.45, 1.75))
    a.weight = k((0, 0), (.6, -.7), (2.4, -.6), (3.0, 0), (3.3, 0))
    c, d = a.chest, a.head
    c.pitch, c.yaw, c.roll = 11 + 3 * p, 8 * p, 9 * p
    d.yaw, d.pitch = 40 * p, 8 + 21 * p + k((1.85, 0), (2.05, 8), (2.25, -4), (2.45, 0), (3.3, 0))
    ease(a)
    a.l.out, a.l.fwd, a.l.bend, a.l.spin = 8 + 60 * p, 5 + 17 * p, 14 + 55 * p, 16 + 25 * p
    a.l.up = -3 + 15 * p
    w = on_off(k, .75, 1.2, 1.95, 2.55)
    m = stand_off(a, (.125, 1.07, .20), lag=0., how=1.)
    hand(a.r, m + np.stack([.0 * w, 0 * w, .055 * (1 - np.clip(pat, 0, 1))], -1), (-.1, .9, .3), (.9, .05, -.35), (-.75, -.75, .15), w)
    a.r.fist = .24 - .16 * w
    a.notes['placed'] = True
    return a


@action
def profile():
    """The head goes round as far as it will, the chin up, one heel off the floor. That is how it
    stays, for as long as it takes. It takes long."""
    a = K.Act(4.2)
    k = a.k
    tired(a)
    go = np.clip(k((0, 0), (.15, 0), (1.15, 1), (3.0, 1), (3.95, 0), (4.2, 0)), 0, 1)
    w = stand(a, go, tilt=8.)
    a.chest.pitch, a.chest.yaw = 11 - 9 * go, 21 * a.late(go, .12)
    a.head.pitch, a.head.yaw = 8 - 16 * go, 45 * a.late(go, .22)
    a.hips.yaw, a.hips.y = 9 * go, -.02 + .008 * go
    a.fr.heel, a.fr.yaw = 30 * go, 18 + 16 * go
    ease(a)
    return a


@action
def card():
    """Something from the inside pocket, held up to the glasses: two lines. It says what it always
    says. Back it goes, over the heart."""
    a = K.Act(3.6)
    k = a.k
    tired(a)
    w = on_off(k, .04, .36, 2.95, 3.4)
    near = on_off(k, .60, .92, 2.38, 2.75)
    line = k((0, -1), (.95, -1), (1.48, 1), (1.62, -1), (2.15, 1), (3.6, 1))
    a.weight = k((0, 0), (.5, -.4), (1.6, -.5), (2.6, .2), (3.2, 0), (3.6, 0))
    c, d = a.chest, a.head
    c.pitch = 11 + 7 * near
    d.pitch = 8 + 12 * w + 8 * near + k((2.12, 0), (2.27, 10), (2.42, -3), (2.6, 0), (3.6, 0))
    d.yaw = -9 * line * near + 6 * w * (1 - near)
    ease(a)
    q = stand_off(a, (0, 1.17, .28), lag=0., how=1.) - (0, 1.17, .28)
    hand(a.r, q + path(k, (0, -.10, .95, .22), (.40, .05, 1.13, .19), (.60, .05, 1.14, .20), (.92, -.03, 1.21, .325), (2.35, -.03, 1.20, .325), (2.72, .05, 1.14, .20), (2.95, .05, 1.12, .19), (3.6, -.10, .95, .22)), (.3, .75, -.55), (.6, .65, .2), (-.85, -.8, .0), w)
    hold = on_off(k, .62, .95, 2.32, 2.7)
    hand(a.l, q + (.095, 1.13, .325), (-.3, .75, -.5), (-.55, .65, .25), (.85, -.8, .0), hold)
    a.r.fist, a.r.thumb = .24 + .36 * w, .2 + .6 * w
    a.l.fist, a.l.thumb = .24 + .3 * hold, .2 + .5 * hold
    a.notes['placed'] = True
    return a


@action
def tune():
    """Two fingers on the headphones. It is better this way. No, that way. There: do not move."""
    a = K.Act(3.6)
    k = a.k
    tired(a)
    w = on_off(k, .04, .52, 2.75, 3.25)
    seek = k((0, 0), (.45, -.2), (.95, 1), (1.45, -1), (1.8, .15), (1.95, .3), (2.6, .3), (3.3, 0), (3.6, 0))
    found = on_off(k, 1.85, 2.0, 2.7, 3.0)
    a.weight = k((0, 0), (.45, .3), (.95, .8), (1.45, -.8), (1.9, .3), (2.7, .3), (3.6, 0))
    h, c, d = a.hips, a.chest, a.head
    h.yaw, c.yaw = 7 * seek, 19 * a.late(seek, .06)
    c.pitch, c.roll = 11 - 3 * w, 6 * seek
    beat = sum(np.exp(-((a.t - t) / .08) ** 2) for t in (2.2, 2.45, 2.7))
    d.yaw, d.pitch = 13 * a.late(seek, .12), 8 + 3 * w - 7 * found + 9 * beat
    d.roll = -11 * w
    a.hips.y = -.02 - .012 * np.abs(seek)
    ease(a)
    q = stand_off(a, (-.285, 1.51, .145), lag=0., how=1.)
    hand(a.r, q, (.35, -.2, .9), (.72, .25, -.65), (-.95, .1, .25), w)
    a.r.fist, a.r.point, a.r.up = .24 + .3 * w, .9 * w, -3 + 13 * w
    a.l.out, a.l.fwd, a.l.bend, a.l.palm = 8 + 13 * w, 5 + 7 * w, 14 + 20 * w, 25 + 50 * w
    a.l.fist = .24 - .2 * found
    a.notes['placed'] = True
    return a
