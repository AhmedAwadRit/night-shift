"""Small habits: one for every stranger and for each of the four who come back to talk, three more
ways to be disappointed, one knuckle on the counter, filling a shelf out of a box, and the clerk
looking down at new clothes. None of it says what anybody is. more.py says how an action is written."""
import numpy as np

import kit as K
from acts import action, stand_off
from more import SIDES, ease, hand, path, tired
from own import on_off, reaches


def taps(a, size, *at):
    return sum(np.exp(-((a.t - t) / size) ** 2) for t in at)


# ---------------------------------------------------------------- the clerk

@action
def stock():
    """Out of the box on the left arm and on to the shelf, two at a time, three times over."""
    a = K.Act(1.02)
    k = a.k
    tired(a)
    go = k((0, 0), (.14, 1), (.90, .95), (1.02, .3))
    out = k((0, 0), (.14, 1), (.30, 0), (.48, 1), (.64, 0), (.82, 1), (1.02, 0))
    a.weight, a.lean = k((0, 0), (.15, -.4), (1.02, -.3)), .02 * go
    c, d = a.chest, a.head
    c.pitch, c.yaw = 9 + 7 * go + 5 * out, -6 + 15 * out
    d.pitch, d.yaw = 9 + 9 * go - 3 * out, -7 + 9 * a.late(out, -.04)
    a.fl.heel = 12 * np.clip(go, 0, 1)
    ease(a)
    at = np.array((-.06, .90, .62))
    w = np.clip(k((0, 0), (.09, 1), (.94, 1), (1.02, .5)), 0, 1)
    box = np.array((-.10, .93, .34))
    hand(a.r, box + (at - box) * np.reshape(out, (-1, 1)) + K.Y * (.07 * np.sin(np.pi * np.clip(out, 0, 1)))[:, None], (.2, .9, .0), (.35, -.35, .85), (-.85, -.6, -.3), w)
    a.r.fist, a.r.thumb = .5 - .3 * np.clip(out, 0, 1), .5 - .4 * np.clip(out, 0, 1)
    a.mark('touch', .14)
    a.mark('held', .9)
    reaches(a, at)
    return a


@action
def look_over():
    """New clothes. Down one side, a quarter turn at the hips, down the other; a tug at the front.
    They will do."""
    a = K.Act(3.0)
    k = a.k
    tired(a)
    see = np.clip(k((0, 0), (.30, 1), (2.1, 1), (2.55, 0), (3.0, 0)), 0, 1)
    way = k((0, 0), (.12, -.15), (.55, 1), (1.0, .95), (1.42, -1), (1.88, -.9), (2.35, 0), (3.0, 0))
    tug = on_off(k, 1.85, 2.02, 2.16, 2.45)
    a.weight = k((0, 0), (.55, -.7), (1.0, -.7), (1.45, .7), (1.9, .6), (2.4, 0), (3.0, 0))
    h, c, d = a.hips, a.chest, a.head
    h.yaw, c.yaw = 14 * way, 17 * a.late(way, .07)
    c.pitch, c.roll = 10 + 4 * see, -5 * way
    d.yaw, d.roll = 16 * a.late(way, .05), 7 * way
    d.pitch = 8 + 24 * see + k((2.25, 0), (2.42, -5), (2.56, 7), (2.72, 0), (3.0, 0))
    a.fr.heel, a.fl.heel = 20 * np.clip(a.late(way, .05) * -1, 0, 1), 20 * np.clip(a.late(way, .05), 0, 1)
    ease(a)
    for s, g in SIDES:
        arm = getattr(a, s)
        mine = np.clip(g * way, 0, 1)
        arm.out, arm.fwd, arm.bend = 8 + 19 * see + 9 * mine, 4 - 10 * mine, 14 + 15 * see
        arm.palm = 25 - 25 * see
    m = stand_off(a, (0, .93, .235), lag=0., how=1.)
    for s, g in SIDES:
        arm = getattr(a, s)
        hand(arm, m + np.stack([g * .11 + 0 * tug, -.035 * tug, 0 * tug], -1), (-g * .3, .85, .3), (-g * .55, -.55, .4), (g * .95, -.5, -.2), tug)
        arm.fist, arm.thumb = .24 + .4 * tug, .2 + .5 * tug
    a.notes['placed'] = True
    return a


@action
def knuckle():
    """One finger, one knock. Up by .30 and waiting there, down at .40, and away from .62 on: the
    game stops it at the first two for as long as a sign of the alphabet lasts."""
    a = K.Act(1.1)
    k = a.k
    tired(a)
    go = np.clip(k((0, 0), (.30, 1), (.62, 1), (1.02, 0), (1.1, 0)), 0, 1)
    hit = np.clip(k((0, 0), (.32, 0), (.40, 1), (.48, 1), (.58, 0), (1.1, 0)), 0, 1)
    a.weight, a.lean = -.35 * go, .03 * go
    c, d = a.chest, a.head
    c.pitch, c.yaw = 11 + 5 * go + 2.5 * hit, 8 * go
    d.pitch, d.roll = 8 - 7 * go + 5 * hit, -4 * go
    ease(a)
    at = np.array((-.07, 1.08, .52))
    hand(a.r, at + np.stack([0 * go, .085 * (1 - hit), -.01 * (1 - hit)], -1), (.75, .55, .1), (.35, -.35, .85), (-.85, -.5, -.2), go)
    a.r.fist, a.r.thumb, a.r.point = .24 + .58 * go, .2 + .5 * go, .45 * go
    a.mark('touch', .40)
    a.mark('held', .62)
    reaches(a, at)
    return a


# ---------------------------------------------------------------- arms of stone, at rest

@action
def carved_low():
    """The other way to have them: both straight down."""
    a = K.Act(.4, loop=True)
    for arm in (a.l, a.r):
        arm.out, arm.bend, arm.fwd, arm.palm, arm.fist, arm.thumb = 4., 2., -2., 0., .12, .1
    a.notes['layer'] = True
    return a


# ---------------------------------------------------------------- disappointed

@action
def shrug():
    """Both palms up, the shoulders by the ears. Then all of it dropped, and the hands hit the legs."""
    a = K.Act(1.9)
    k = a.k
    tired(a)
    up = k((0, 0), (.12, -.15), (.42, 1), (.95, .95), (1.16, -.22), (1.4, 0), (1.9, 0))
    p = np.clip(up, 0, 1)
    a.weight = k((0, 0), (.4, .35), (1.0, .3), (1.5, -.2), (1.9, 0))
    c, d = a.chest, a.head
    a.hips.y = -.02 + .01 * p - .025 * np.clip(-up * 4, 0, 1)
    c.pitch = 11 - 4 * p + 9 * np.clip(-up * 4, 0, 1)
    d.roll, d.yaw = 13 * p, 9 * k((.4, 0), (.6, 1), (.8, -1), (1.0, 0), (1.9, 0))
    d.pitch = 8 - 4 * p + 12 * k((1.0, 0), (1.25, 1), (1.6, .6), (1.9, 0))
    ease(a)
    for s, g in SIDES:
        arm = getattr(a, s)
        arm.up, arm.out, arm.fwd, arm.bend = -3 + 19 * p, 8 + 20 * p, 5 + 13 * p, 14 + 62 * p
        arm.palm, arm.spin, arm.fist = 25 - 110 * p, 16 - 40 * p, .24 - .2 * p
    return a


@action
def huff():
    """Chin up, arms folded, and away with the whole head. Nobody has ever been so treated. A look
    back out of the corner, to see whether it was seen."""
    a = K.Act(2.7)
    k = a.k
    tired(a)
    w = on_off(k, .05, .42, 2.05, 2.5)
    away = k((0, 0), (.14, .2), (.55, -1), (1.25, -1), (1.42, -.35), (1.72, -.35), (1.9, -1), (2.5, 0), (2.7, 0))
    a.weight = k((0, 0), (.5, .7), (2.0, .7), (2.6, 0), (2.7, 0))
    c, d = a.chest, a.head
    c.pitch, c.yaw = 11 - 9 * w, 12 * away
    d.yaw, d.pitch = 31 * away, 8 - 15 * w
    a.fr.heel = 14 * taps(a, .05, .75, .98, 1.2)
    ease(a)
    m = stand_off(a, (0, 1.115, .235), lag=0., how=1.)
    hand(a.r, m + (.10, .0, .02), (.1, .95, .1), (.95, .1, -.1), (-.8, -.75, .2), w)
    hand(a.l, m + (-.10, -.055, .05), (-.1, .9, .2), (-.95, .0, .0), (.8, -.75, .25), w)
    a.r.fist = a.l.fist = .24 + .2 * w
    a.l.up = a.r.up = -3 + 7 * w
    a.notes['placed'] = True
    return a


@action
def deflate():
    """All the air goes out of somebody, from the top down. What is left nods."""
    a = K.Act(2.6)
    k = a.k
    tired(a)
    low = np.clip(k((0, 0), (.18, -.12), (.80, 1), (1.9, 1), (2.5, 0), (2.6, 0)), -.2, 1)
    p = np.clip(low, 0, 1)
    a.weight = k((0, 0), (.8, -.5), (1.9, -.6), (2.6, 0))
    h, c, d = a.hips, a.chest, a.head
    h.y = -.02 - .045 * a.late(p, .12)
    a.fl.knee = a.fr.knee = 6 * p
    c.pitch = 11 + 15 * a.late(low, .06)
    d.pitch = 8 + 23 * low + 7 * taps(a, .09, 1.35, 1.66)
    ease(a)
    for arm in (a.l, a.r):
        arm.up, arm.front, arm.fwd, arm.bend = -3 - 8 * p, 4 + 8 * p, 5 + 3 * p, 14 - 6 * p
    return a


# ---------------------------------------------------------------- one for each stranger

@action
def back():
    """Both hands on the small of the back, and everything between them and the chin is stretched."""
    a = K.Act(2.9)
    k = a.k
    tired(a)
    w = on_off(k, .05, .48, 2.05, 2.6)
    bend = np.clip(k((0, 0), (.4, 0), (.95, 1), (1.7, 1), (2.15, 0), (2.9, 0)), 0, 1)
    a.weight = k((0, 0), (.9, .15), (1.4, -.15), (2.9, 0))
    h, c, d = a.hips, a.chest, a.head
    h.pitch, h.z = -4 - 7 * bend, -.01 + .035 * bend
    c.pitch, c.roll = 11 - 20 * bend, 5 * bend * a.wave(1., 1.3, at=.9)
    d.pitch = 8 - 16 * a.late(bend, .08)
    ease(a)
    for s, g in SIDES:
        arm = getattr(a, s)
        hand(arm, np.stack([g * .115 + 0 * w, .885 + 0 * w, -.115 + .03 * bend], -1), (g * .2, .95, .2), (-g * .7, -.6, -.2), (g * .95, -.1, -.6), w)
    a.notes['face'] = ['shut', 'shut', .85, 1.75]
    a.notes['placed'] = True
    return a


@action
def pockets():
    """Left side, right side, chest. Left side again: there."""
    a = K.Act(2.7)
    k = a.k
    tired(a)
    hunt = 1.5 * k((0, 0), (.30, 1), (.62, -1), (1.02, .1), (1.45, 1), (1.9, .8), (2.4, 0), (2.7, 0))
    a.weight = .5 * hunt
    c, d = a.chest, a.head
    c.yaw, c.pitch = 9 * hunt, 11 + 5 * np.abs(hunt)
    d.yaw, d.pitch = 17 * a.late(hunt, -.03), 8 + 17 * np.clip(k((0, 0), (.25, 1), (1.55, 1), (1.85, 0), (2.7, 0)), 0, 1)
    ease(a)
    q = stand_off(a, (0, .9, .2), lag=0., how=1.) - (0, .9, .2)
    l, r = on_off(k, .04, .24, 1.75, 2.2), on_off(k, .30, .54, 1.12, 1.5)
    pat = .085 * (1 - np.clip(taps(a, .05, .30, .44, .62, .76, 1.02, 1.45, 1.60), 0, 1))
    hand(a.l, q + np.stack([.205 + pat, .84 + 0 * pat, .12 + 0 * pat], -1), (.1, .5, .8), (-.1, -.85, .3), (.8, .1, -.7), l)
    chest = np.clip(k((.80, 0), (.98, 1), (2.7, 1)), 0, 1)[:, None]
    hand(a.r, q + np.stack([-.205 - pat, .84 + 0 * pat, .12 + 0 * pat], -1) * (1 - chest) + (q + np.stack([.03 + 0 * pat, 1.15 + 0 * pat, .20 + pat], -1)) * chest, (.1, .8, .5), (.5, -.3, .4), (-.9, -.5, -.2), r)
    a.l.fist = a.r.fist = .14
    a.notes['placed'] = True
    return a


@action
def warm():
    """Hands together in front of the mouth, a breath into them, and rubbed until it has gone."""
    a = K.Act(2.9)
    k = a.k
    tired(a)
    w = on_off(k, .05, .46, 2.25, 2.7)
    blow = np.clip(k((0, 0), (.4, .6), (.66, 1), (1.12, 1), (1.4, 0), (2.9, 0)), 0, 1)
    rub = np.sin(a.t * 2 * np.pi / .2) * on_off(k, 1.36, 1.46, 2.1, 2.25)
    a.weight = k((0, 0), (.6, .4), (1.5, -.3), (2.3, .2), (2.9, 0))
    c, d = a.chest, a.head
    c.pitch = 11 + 7 * blow
    d.pitch = 8 + 13 * blow
    ease(a)
    m = stand_off(a, (0, 1.17, .30), lag=0., how=1.) + K.Y * (.085 * blow)[:, None] - K.Z * (.03 * blow)[:, None]
    for s, g in SIDES:
        arm = getattr(a, s)
        hand(arm, m + np.stack([g * .034 + 0 * w, .022 * g * rub, .018 * g * rub], -1), (-g * .2, .55, -.75), (-g * .30, .80, .35), (g * .9, -.75, .0), w)
        arm.up, arm.fist = -3 + 9 * w, .24 - .12 * w
    a.notes['placed'] = True
    return a


@action
def rock():
    """Hands behind the back, heels, toes, heels. Somebody who used to wait for a living."""
    a = K.Act(3.0)
    k = a.k
    tired(a)
    w = on_off(k, .05, .50, 2.35, 2.85)
    r = np.sin((a.t - .55) * 2 * np.pi / .9) * on_off(k, .5, .8, 2.1, 2.4)
    a.weight, a.lean = 0., .055 * r
    h, c, d = a.hips, a.chest, a.head
    a.fl.heel = a.fr.heel = 24 * np.clip(r, 0, 1)
    a.fl.toe = a.fr.toe = 20 * np.clip(-r, 0, 1)
    h.pitch = -4 - 2 * r
    c.pitch = 11 - 7 * w + 2 * r
    d.pitch, d.yaw = 8 - 8 * w, 14 * k((0, 0), (.9, 1), (1.7, -1), (2.5, 0), (3.0, 0))
    ease(a)
    for s, g in SIDES:
        hand(getattr(a, s), (g * .035, .83 + .02 * (g > 0), -.155), (g * .1, .9, -.3), (-g * .85, -.4, .1), (g * .9, .0, -.75), w)
    a.notes['placed'] = True
    return a


@action
def nails():
    """One finger at the teeth, the other arm holding the elbow. Looked at. Back it goes."""
    a = K.Act(3.1)
    k = a.k
    tired(a)
    w = on_off(k, .05, .46, 2.5, 2.95)
    look = on_off(k, 1.15, 1.36, 1.75, 1.96)
    nib = taps(a, .05, .72, .88, 1.03, 2.12, 2.28)
    a.weight = k((0, 0), (.5, .6), (2.4, .6), (3.1, 0))
    c, d = a.chest, a.head
    c.pitch, c.yaw = 11 + 6 * w, 4 * w
    d.pitch = 8 + 9 * w + 7 * look + 3 * nib
    d.yaw = -6 * look + 15 * k((1.95, 0), (2.1, 1), (2.45, -1), (2.7, 0), (3.1, 0))
    ease(a)
    q = stand_off(a, (0, 1.3, .2), lag=0., how=1.) - (0, 1.3, .2)
    hand(a.r, q + (-.035, 1.335, .245) + np.stack([0 * look, -.10 * look, .09 * look], -1), (.55, .55, -.6), (.6, .6, -.25), (-.55, -.95, .2), w)
    hand(a.l, q + (-.135, 1.05, .225), (-.1, .9, .2), (-.9, .05, .15), (.75, -.8, .1), w)
    a.r.fist, a.r.point, a.r.thumb = .24 + .4 * w, .55 * w, .2 + .4 * w
    a.l.up = a.r.up = -3 + 8 * w
    a.notes['placed'] = True
    return a


@action
def hitch():
    """Trousers: both thumbs in the belt, a hop of the hips, one side more, and out with the belly."""
    a = K.Act(2.3)
    k = a.k
    tired(a)
    w = on_off(k, .05, .38, 1.35, 1.85)
    up = k((0, 0), (.42, -.6), (.62, 1), (.86, -.2), (1.04, .9), (1.3, .6), (1.8, 0), (2.3, 0))
    a.weight = k((0, 0), (.45, 0), (.62, .6), (1.04, -.7), (1.6, 0), (2.3, 0))
    h, c, d = a.hips, a.chest, a.head
    h.y, h.pitch = -.03 + .028 * np.clip(up, -1, 1), -4 - 6 * np.clip(up, 0, 1)
    h.roll = 7 * k((.4, 0), (.62, 1), (1.04, -1), (1.4, 0), (2.3, 0))
    c.pitch = 11 - 8 * w
    d.pitch = 8 + 9 * w - 10 * k((1.1, 0), (1.45, 1), (1.9, 0), (2.3, 0))
    ease(a)
    for s, g in SIDES:
        arm = getattr(a, s)
        hand(arm, np.stack([g * .175 + 0 * w, .90 + .032 * up, .115 + 0 * w], -1), (-g * .2, .35, .9), (-g * .3, -.9, .1), (g * .7, -.25, -.75), w)
        arm.fist, arm.thumb = .24 + .4 * w, .2
        arm.up = -3 + 7 * np.clip(up, 0, 1) * w
    a.notes['placed'] = True
    return a


@action
def neck():
    """A hand on the back of the neck, and the head rolled round against it. It cracks."""
    a = K.Act(3.2)
    k = a.k
    tired(a)
    w = on_off(k, .05, .55, 2.45, 2.95)
    u = np.clip((a.t - .7) / 1.5, 0, 1) * 2 * np.pi
    on = on_off(k, .55, .85, 2.1, 2.45)
    a.weight = k((0, 0), (.6, -.5), (2.4, -.5), (3.2, 0))
    c, d = a.chest, a.head
    c.pitch, c.roll = 11 + 3 * w, -3 * w
    d.pitch, d.roll = 8 + 10 * w + 12 * np.cos(u) * on, 17 * np.sin(u) * on
    ease(a)
    q = stand_off(a, (-.06, 1.395, -.045), lag=0., how=1.)
    # round by the side, not through the shoulder
    over = np.clip(k((0, 0), (.30, 0), (.62, 1), (2.35, 1), (2.66, 0), (3.2, 0)), 0, 1)[:, None]
    by = path(k, (0, -.24, .74, .10), (.32, -.47, 1.22, .20), (.62, -.30, 1.50, .06), (2.35, -.30, 1.50, .06), (2.66, -.47, 1.20, .20), (3.05, -.25, .76, .11), (3.2, -.24, .74, .10))
    hand(a.r, by * (1 - over) + q * over, (.2, -.75, -.55), (.9, .25, -.35), np.array((-.35, -.2, -.9)) * (1 - over) + np.array((-.75, .55, .6)) * over, on_off(k, .02, .3, 2.45, 2.95))
    a.r.up, a.r.fist = -3 + 15 * w, .24 + .12 * w
    a.notes['face'] = ['shut', 'shut', .75, 2.1]
    a.notes['placed'] = True
    return a


@action
def coins():
    """The change in one palm, pushed about with a finger. Counted. Counted once more."""
    a = K.Act(3.2)
    k = a.k
    tired(a)
    w = on_off(k, .05, .45, 2.6, 3.05)
    tick = taps(a, .055, .68, .90, 1.12, 1.62, 1.80, 1.98, 2.16)
    a.weight = k((0, 0), (.5, .5), (1.4, .4), (1.7, -.4), (2.6, -.3), (3.2, 0))
    c, d = a.chest, a.head
    c.pitch = 11 + 7 * w
    d.pitch = 8 + 21 * w - 9 * k((1.2, 0), (1.34, 1), (1.52, 0), (3.2, 0)) + 3 * tick
    d.roll = 5 * w
    ease(a)
    m = stand_off(a, (.02, 1.03, .305), lag=0., how=1.)
    hand(a.l, m, (.9, .25, .2), (-.35, .1, .92), (.75, -.85, -.2), w)
    hand(a.r, m + np.stack([-.03 - .012 * np.sin(a.t * 9), .095 - .045 * np.clip(tick, 0, 1), .02 + 0 * w], -1), (.5, .5, .2), (.5, -.65, .5), (-.9, -.55, -.1), w)
    a.l.fist, a.r.fist, a.r.point = .24 - .06 * w, .24 + .45 * w, .8 * w
    a.notes['placed'] = True
    return a


# ---------------------------------------------------------------- and for those who come back to talk

@action
def cough():
    """Into the fist, politely; it does not turn over. Again. Two pats on the chest: there it goes."""
    a = K.Act(3.3)
    k = a.k
    tired(a)
    hack = taps(a, .06, .62, .84, 1.28)
    w = on_off(k, .05, .42, 2.5, 3.0)
    down = np.clip(k((1.45, 0), (1.75, 1), (3.3, 1)), 0, 1)
    pat = taps(a, .06, 1.95, 2.2)
    a.weight = k((0, 0), (.5, .3), (1.4, .4), (2.0, 0), (3.3, 0))
    h, c, d = a.hips, a.chest, a.head
    h.y = -.02 - .018 * hack
    c.pitch = 11 + 7 * w * (1 - down) + 10 * hack
    d.pitch = 8 + 8 * w * (1 - down) + 10 * a.late(hack, .04) - 6 * on_off(k, 2.2, 2.4, 2.7, 3.0)
    ease(a)
    q = stand_off(a, (0, 1.2, .2), lag=0., how=1.) - (0, 1.2, .2)
    p = down[:, None]
    hand(a.r, q + np.array((-.02, 1.365, .265)) * (1 - p) + np.stack([.02 + 0 * w, 1.135 + 0 * w, .205 + .055 * (1 - np.clip(pat, 0, 1))], -1) * p, (.25, .85, -.3), (.9, .25, -.1), (-.85, -.6, .15), w)
    a.r.fist, a.r.thumb = .24 + .55 * w * (1 - down) - .1 * down * w, .2 + .5 * w * (1 - down)
    a.notes['placed'] = True
    a.notes['face'] = ['shut', 'o', .55, 1.4]
    return a


@action
def sweep():
    """Level, from one end of the road to the other, no faster here than there. And once more back."""
    a = K.Act(4.4)
    k = a.k
    tired(a)
    go = np.clip(k((0, 0), (.5, 1), (3.8, 1), (4.3, 0), (4.4, 0)), 0, 1)
    way = np.interp(a.t, (0, .7, 2.1, 2.4, 3.8, 4.4), (0, -1, 1, 1, -1, 0))
    way = a.late(way, 0)
    a.weight = .25 * way
    c, d = a.chest, a.head
    c.pitch, c.yaw = 11 - 9 * go, 13 * way
    d.pitch, d.yaw = 8 - 10 * go, 40 * way
    a.hips.y = -.02 + .01 * go
    ease(a)
    for arm in (a.l, a.r):
        arm.out, arm.bend = 8 - 3 * go, 14 - 5 * go
    return a


@action
def smooth():
    """The creases: both hands flat down the front, twice, and one corner that will not stay."""
    a = K.Act(3.0)
    k = a.k
    tired(a)
    w = on_off(k, .05, .38, 2.45, 2.85)
    go = k((0, 0), (.40, 0), (.92, 1), (1.12, 0), (1.62, 1), (3.0, 1))
    flick = taps(a, .06, 2.0, 2.2) * 1.0
    a.weight = k((0, 0), (.5, .2), (1.7, -.4), (2.4, -.3), (3.0, 0))
    c, d = a.chest, a.head
    c.pitch = 11 + 9 * w * np.clip(go, 0, 1)
    d.pitch, d.yaw = 8 + 13 * w + 8 * go * w, -13 * k((1.6, 0), (1.85, 1), (2.35, 1), (2.6, 0), (3.0, 0))
    ease(a)
    q = stand_off(a, (0, 1.0, .2), lag=0., how=1.) - (0, 1.0, .2)
    for s, g in SIDES:
        arm = getattr(a, s)
        side_ = .09 + .035 * go
        hand(arm, q + np.stack([g * side_ + (g < 0) * -.035 * flick, 1.13 - .29 * go, .215 - .005 * go + (g < 0) * .03 * flick], -1), (g * .2, .75, .45), (-g * .55, -.65, -.1), (g * .95, -.35, -.2), w)
        arm.fist = .24 - .18 * w
    a.notes['placed'] = True
    return a
