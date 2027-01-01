"""The rest of the actions: what people do while they wait, small jobs of the clerk, on and off the
bus. acts.py brings these in; look there for how an action is written."""
import numpy as np

import kit as K
from acts import COUNTER, TRAY, action, carried, fold, grab, palms, slab, stand, stand_off, take_high

UP = np.array((0, 1., 0))
SIDES = (('l', 1), ('r', -1))


def ease(a, breath=0., spread=0.):
    """Arms that hang and have nothing to do."""
    for s, m in SIDES:
        arm = getattr(a, s)
        arm.fwd, arm.out, arm.bend = 5 + 1.5 * breath, 8 + spread, 14 + 1.5 * breath
        arm.spin, arm.palm, arm.up, arm.front, arm.fist = 16, 25, -3 + 2.5 * breath, 6, .24


def tired(a, back=0.):
    """Where everybody is between two things: a little bent, chin down."""
    a.hips.y, a.hips.pitch = -.02, -4.
    a.chest.pitch, a.head.pitch = 11 + back, 8.
    a.fr.z = a.fr.z + .04
    a.fl.yaw, a.fr.yaw = 11, 18


def hand(arm, at, thumbs, fingers, elbow, hold):
    arm.to, arm.thumbs, arm.fingers, arm.elbow, arm.hold = at, np.asarray(thumbs, float), np.asarray(fingers, float), np.asarray(elbow, float), hold


def path(k, *keys):
    """A place that moves: (second, x, y, z)."""
    return np.stack([k(*[(q[0], q[i]) for q in keys]) for i in (1, 2, 3)], -1)


def mix(w, a, b):
    w = np.reshape(w, (-1, 1))
    return np.asarray(a, float) * (1 - w) + np.asarray(b, float) * w


# ---------------------------------------------------------------- loops

@action
def idle_tired():
    """Four in the morning. The chin goes down by itself, further each time, and jerks up again."""
    a = K.Act(8., loop=True)
    k = a.k
    stand(a, k((0, .75), (4.9, .8), (5.5, -.7), (7.4, -.7)), tilt=6., lean=.004 * a.wave(1., 4.))
    breath = a.wave(1., 4., at=1.)
    nod = k((0, 0), (1.6, .35), (2.6, .30), (4.3, 1), (4.62, 1.02), (4.80, -.22), (5.4, .0), (7.2, .1))
    h, c, d = a.hips, a.chest, a.head
    h.y, h.pitch = -.03 - .018 * nod, -5.
    c.pitch = 18 + 9 * a.late(nod, .1) - 2 * breath
    d.pitch = 14 + 34 * nod
    d.roll = k((0, 0), (4.3, 9), (4.8, -3), (5.6, 0))
    d.yaw = k((4.7, 0), (5.1, 16), (5.8, -12), (6.8, 0))
    a.fl.knee, a.fr.knee = 4, 7
    a.fr.z = a.fr.z + .05
    a.fl.yaw, a.fr.yaw = 10, 22
    ease(a, breath)
    for s, m in SIDES:
        arm = getattr(a, s)
        arm.up, arm.front = -8 + 3 * breath, 12
        arm.fwd = 9 + 4 * a.late(nod, .2)
    return a


@action
def browse():
    """In front of a shelf: bends to it, reads along with a finger, stands back to think, and goes
    closer to something else."""
    a = K.Act(6.6, loop=True)
    k = a.k
    near = k((0, 0), (.5, 1), (2.7, 1.), (3.3, -.15), (4.6, -.1), (5.1, .8), (6.0, .75), (6.45, 0))
    along = k((.4, 0), (.8, -1), (1.7, .1), (2.6, 1), (3.4, .3), (5.0, -.8), (6.0, -.6))
    stand(a, k((0, .3), (.8, -.6), (2.6, .55), (3.5, .7), (5.1, -.6), (6.2, -.3)), tilt=4.5, lean=.02 * near)
    h, c, d = a.hips, a.chest, a.head
    h.y, h.pitch = -.018 - .03 * np.clip(near, 0, 1), -4 + 9 * near
    c.pitch, c.yaw = 10 + 19 * near, -13 * along
    c.roll = 5 * along
    d.pitch = 9 + 8 * near + k((3.0, 0), (3.6, -9), (4.4, -4), (5.0, 0))
    d.yaw, d.roll = -16 * a.late(along, .1), k((2.8, 0), (3.5, 11), (4.4, 10), (4.9, 0))
    a.fr.z = a.fr.z + .06
    a.fl.heel = 18 * np.clip(near, 0, 1)
    ease(a)
    point = np.clip(k((.3, 0), (.7, 1), (2.5, 1), (2.95, 0), (6.6, 0)), 0, 1)
    a.r.fist = .2 + .55 * point
    a.r.point = .9 * point
    # the finger goes along the row; then the hand goes to the chin
    chin = np.clip(k((2.9, 0), (3.5, 1), (4.4, 1), (4.9, 0)), 0, 1)
    row = np.stack([-.06 - .17 * along, .90 + .02 * np.sin(a.t * 9), .50 + .02 * near], -1)
    think = np.stack([-.05 - .04 * along, np.full(a.frames, 1.13), .285 + 0 * near], -1)
    hand(a.r, mix(chin, row, think), mix(chin, (.3, .9, 0), (.3, .75, -.35)), mix(chin, (.1, -.15, .95), (.55, .6, -.1)), (-.8, -.7, .1), np.maximum(point, chin))
    # the other arm keeps the elbow company
    hand(a.l, stand_off(a, (-.075, .985, .235), lag=0., how=1.), (.1, .9, .3), (-.95, .1, .2), (.8, -.75, -.1), chin)
    a.l.fist = .24 + .2 * chin
    return a


@action
def tap():
    """Arms folded, one foot counting the seconds, a look at the ceiling."""
    a = K.Act(4.8, loop=True)
    k = a.k
    stand(a, .75, tilt=6., lean=-.02)
    beat = np.zeros(a.frames)
    for at in (.30, .62, .94, 1.26, 1.9, 2.22, 2.54, 3.4, 3.72, 4.04, 4.36):
        beat = np.maximum(beat, np.exp(-((a.t - at) / .085) ** 2))
    h, c, d = a.hips, a.chest, a.head
    h.y, h.pitch = -.016, -5.
    c.pitch = 7 - 2 * a.wave(1., 2.4) + 1.5 * a.late(beat, .05)
    c.yaw = k((0, -5), (2.6, -7), (3.2, 5), (4.4, 3))
    d.pitch = 5 + k((.2, 4), (1.3, 5), (1.9, -20), (2.8, -21), (3.3, 6), (4.4, 7))
    d.yaw = k((.2, 0), (1.2, -6), (1.9, -24), (2.8, -14), (3.3, 14), (4.3, 9))
    d.roll = k((1.4, 0), (2.0, 9), (2.8, 9), (3.3, 0))
    a.fr.z, a.fr.yaw, a.fl.yaw = a.fr.z + .13, 30, 8
    a.fr.toe = 26 * beat
    a.fr.knee = 4
    a.hips.yaw = -6
    fold(a, .5 * a.wave(1., 2.4))
    return a


@action
def worry():
    """Hands that wash each other, weight that cannot find a place, eyes on the door."""
    a = K.Act(4.4, loop=True)
    k = a.k
    w = stand(a, k((0, .5), (.8, -.5), (1.6, .45), (2.7, -.6), (3.7, .5)), tilt=5.)
    h, c, d = a.hips, a.chest, a.head
    breath = a.wave(1., 1.1)
    h.y, h.pitch = -.03 + .006 * a.wave(1., .8), 1.
    c.pitch, c.yaw = 19 - 1.5 * breath, -5 * a.late(w, .1)
    d.pitch = 2 + k((.3, 10), (1.0, 12), (1.5, -6), (2.3, -5), (2.8, 12), (3.9, 9))
    d.yaw = k((.3, 0), (1.1, -4), (1.45, 38), (2.3, 34), (2.75, -8), (3.6, -30), (4.1, -4))
    a.fl.yaw, a.fr.yaw = 2, 4
    a.fl.knee = a.fr.knee = -3.
    m = stand_off(a, (0, .965, .245), lag=.05, how=1.)
    s = np.sin(a.t * 2 * np.pi / .55)
    for name, g in SIDES:
        arm = getattr(a, name)
        at = m + np.stack([g * (.036 + .012 * s), .022 * g * s, .016 * np.cos(a.t * 2 * np.pi / .55) * g], -1)
        hand(arm, at, (g * .3, .85, .2), (-g * .75, .15 + .25 * s.mean(), .55), (g * .8, -.75, -.1), 1.)
        arm.fist, arm.thumb, arm.up, arm.front = .5, .4, 7 + 2 * breath, 14
    return a


SEAT = .46


def _seated(a, weight=0., sag=0.):
    """On a bench: `SEAT` high, the figure's own place is the middle of it, feet on the floor in front."""
    a.hips.y = SEAT + .095 - K.RIG.place('pelvis')[1] - .008 * sag
    a.hips.z = -.06 - .02 * sag
    a.hips.pitch = -14 - 7 * sag
    a.hips.roll = 3 * weight
    for s, m in SIDES:
        f = getattr(a, f'f{s}')
        f.x, f.z = m * .115, .345
        f.yaw, f.knee = 9., 5.


@action
def sit():
    """The last bus has gone. Elbows on the knees, hands hanging between them; a long breath, a look
    up at the clock, and down again."""
    a = K.Act(7., loop=True)
    k = a.k
    breath = a.wave(1., 3.5, at=1.)
    up = k((0, 0), (2.9, 0), (3.5, 1), (4.7, .95), (5.4, -.05), (6.2, 0))
    _seated(a, weight=k((0, .4), (3.2, .5), (3.8, -.4), (6.3, -.3)), sag=.8 - .5 * up)
    h, c, d = a.hips, a.chest, a.head
    c.pitch = 37 - 21 * up - 1.8 * breath
    c.yaw, c.roll = 5 * up, -2 * a.hips.roll / 3
    d.pitch = 27 - 34 * a.late(up, -.05) + 1.5 * breath
    d.yaw = k((.4, -5), (2.6, -7), (3.4, 26), (4.6, 24), (5.3, 0))
    d.roll = k((0, 4), (2.8, 5), (3.5, -4), (4.8, -4), (5.6, 4))
    a.fl.z, a.fr.z = .36, .32
    bounce = np.clip(k((1.0, 0), (1.25, 1), (2.4, 1), (2.6, 0), (7, 0)), 0, 1) * (np.sin(a.t * 2 * np.pi * 3.) * .5 + .5)
    a.fr.heel = 6 + 13 * bounce
    for s, m in SIDES:
        arm = getattr(a, s)
        # forearms on the thighs near the knee, hands hanging in between
        at = np.stack([m * (.060 + .035 * up), .515 + .025 * up + .01 * breath, .335 - .05 * up], -1)
        hand(arm, at, (-m * .5, .75, .35), (-m * .35, -.62, .62), (m * .95, -.05, -.35), 1.)
        arm.fist, arm.thumb, arm.front, arm.up = .3 + .1 * a.wave(1., 3.5), .3, 14, -4 + 3 * breath
    b, n = slab((0, 0, -.01), (.9, SEAT, .44), 3000)
    a.prop(b, (104, 92, 78), n)
    a.notes['down'] = dict(l=[0, 0], r=[0, 0])
    a.notes['seat'] = SEAT
    return a


# ---------------------------------------------------------------- waiting for something

@action
def watch():
    """A watch that is not there on most nights either. Sleeve back, bend to it, shake it, listen."""
    a = K.Act(2.5)
    k = a.k
    tired(a)
    see = k((0, 0), (.12, -.1), (.42, 1), (1.7, 1), (2.15, 0), (2.5, 0))
    a.weight = k((0, 0), (.4, .5), (1.8, .5), (2.5, 0))
    shake = np.where((a.t > .98) & (a.t < 1.36), np.sin((a.t - .98) * 2 * np.pi / .127), 0)
    h, c, d = a.hips, a.chest, a.head
    c.pitch, c.yaw = 11 + 7 * see, 7 * see
    d.pitch = 8 + 22 * k((0, 0), (.36, 1), (.95, 1), (1.42, .75), (1.8, .4), (2.2, 0), (2.5, 0))
    d.yaw = 13 * see
    d.roll = k((1.3, 0), (1.5, -17), (1.78, -17), (2.1, 0))
    ease(a)
    w = np.clip(see * 1.15, 0, 1)
    hand(a.l, np.stack([.10 - .015 * see, 1.02 + .045 * k((1.35, 0), (1.5, 1), (1.8, 1), (2.1, 0)) + .022 * shake, .33 + 0 * see], -1), (.25, .35, -.9), (-.95, .12, .1), (.75, -.6, -.1), w)
    a.l.fist = .2 + .45 * w
    r = np.clip(k((.12, 0), (.40, 1), (.78, 1), (1.05, 0), (2.5, 0)), 0, 1)
    pull = k((.40, 0), (.62, 1))
    hand(a.r, np.stack([.055 + .055 * pull, 1.045 + 0 * r, .335 - .01 * r], -1), (.5, .4, -.6), (.75, -.1, .5), (-.8, -.7, -.1), r)
    a.r.fist = .2 + .35 * r
    a.mark('look', .42)
    return a


@action
def look_bus():
    """Was that it? Up on the toes, a hand over the eyes, round to the window. It was not."""
    a = K.Act(2.7)
    k = a.k
    tired(a)
    hear = k((0, 0), (.16, 1), (1.75, 1), (2.15, 0), (2.7, 0))
    tall = k((0, 0), (.22, -.35), (.52, 1), (1.45, 1), (1.72, -.3), (2.2, 0), (2.7, 0))
    p = np.clip(tall, 0, 1)
    a.weight = k((0, 0), (.4, .45), (1.6, .4), (2.3, 0), (2.7, 0))
    h, c, d = a.hips, a.chest, a.head
    h.y = -.02 + .055 * p - .05 * np.clip(-tall, 0, 1)
    h.yaw = 13 * a.late(hear, .1)
    h.pitch = -4 + 3 * p
    a.fl.heel, a.fr.heel = 32 * p, 36 * p
    c.yaw = 24 * a.late(hear, .06)
    c.pitch = 11 - 5 * p + k((1.55, 0), (1.95, 12), (2.5, 0))
    d.yaw = 34 * hear + k((.7, 0), (.95, 8), (1.25, -6), (1.5, 0))
    d.pitch = 8 - 13 * p + k((1.55, 0), (1.95, 19), (2.5, 0))
    ease(a)
    w = np.clip(k((.18, 0), (.50, 1), (1.58, 1), (1.95, 0), (2.7, 0)), 0, 1)
    brow = K.rot(K.turn(K.Y, a.full(c.yaw) + 12), np.array((-.125, 1.465, .255))) + UP * .055 * p[:, None]
    down = k((0, 1), (.18, .8), (.48, 0), (1.42, 0), (1.70, 1), (2.7, 1))
    brow = mix(down, brow, (-.30, .96, .34))
    hand(a.r, brow, K.rot(K.turn(K.Y, a.full(c.yaw)), np.array((.15, .15, -.97))), K.rot(K.turn(K.Y, a.full(c.yaw)), np.array((.95, .12, .25))), (-.95, -.25, .1), w)
    a.r.fist, a.r.thumb, a.r.up = .2 * (1 - w) + .06, .2, 10 * w - 3
    a.l.fwd, a.l.out = 5 - 9 * p, 8 + 9 * p
    # let down
    for s, m in SIDES:
        getattr(a, s).up = getattr(a, s).up - k((1.6, 0), (1.95, 7), (2.6, 0))
    a.mark('look', .5)
    return a


@action
def adjust():
    """The collar, tugged from both sides at once, a roll of the shoulders; everything back where
    it should be, or nearly."""
    a = K.Act(2.1)
    k = a.k
    tired(a)
    w = np.clip(k((0, 0), (.08, 0), (.36, 1), (1.32, 1), (1.72, 0), (2.1, 0)), 0, 1)
    tug = k((.40, 0), (.50, -1), (.66, .15), (.80, -1.1), (.96, 0), (2.1, 0))
    roll_ = k((.92, 0), (1.10, 1), (1.34, -.6), (1.55, 0), (2.1, 0))
    a.weight = k((0, 0), (.3, -.3), (.95, .35), (1.5, .2), (2.1, 0))
    h, c, d = a.hips, a.chest, a.head
    h.y = -.02 + .010 * roll_
    c.pitch = 11 - 8 * w + 3 * tug - 5 * roll_
    c.roll = 7 * k((.92, 0), (1.08, 1), (1.3, -1), (1.55, 0), (2.1, 0))
    d.pitch = 8 - 13 * w - 3 * tug
    d.roll = k((.8, 0), (1.05, -12), (1.3, 12), (1.6, 0), (2.1, 0))
    d.yaw = k((.3, 0), (.55, 7), (.85, -7), (1.2, 0), (2.1, 0))
    ease(a)
    m = stand_off(a, (0, 1.165, .215), lag=.0, how=1.)
    for s, g in SIDES:
        arm = getattr(a, s)
        hand(arm, m + np.stack([g * (.105 + 0 * tug), .045 * tug, .015 * tug], -1), (-g * .2, .9, -.25), (-g * .85, .1, -.4), (g * .95, -.6, .05), w)
        arm.fist, arm.thumb = .24 + .55 * w, .2 + .5 * w
        arm.up = -3 + 16 * np.clip(roll_, 0, 1) + 5 * w
    return a


@action
def startle():
    """The whole of them goes up at once and comes down somewhere behind. Then a hand on the heart."""
    a = K.Act(1.9)
    k = a.k
    tired(a)
    jump = k((0, 0), (.09, 1), (.17, .75), (.27, -.75), (.48, -.4), (1.1, -.1), (1.9, 0))
    p, q = np.clip(jump, 0, 1), np.clip(-jump, 0, 1)
    back = k((0, 0), (.10, -.6), (.24, -1), (.8, -.8), (1.5, 0), (1.9, 0))
    h, c, d = a.hips, a.chest, a.head
    a.fl.y = a.fr.y = .075 * np.clip((p - .35) * 1.6, 0, 1)
    a.fl.heel, a.fr.heel = 26 * p, 22 * p
    h.y = -.02 + .06 * p - .085 * q
    h.z = .035 * back
    h.pitch = -4 + 11 * back * -.4
    c.pitch = 11 + 13 * back + 12 * q
    c.yaw = k((.0, 0), (.12, -12), (.5, -8), (1.3, 0), (1.9, 0))
    d.pitch = 8 - 21 * p + 9 * q
    d.yaw = k((0, 0), (.14, 10), (.55, 13), (.8, -18), (1.15, -14), (1.5, 0), (1.9, 0))
    ease(a)
    fling = k((0, 0), (.10, 1), (.26, .7), (.52, .1), (1.9, 0))
    for s, m in SIDES:
        arm = getattr(a, s)
        arm.out, arm.fwd, arm.bend = 8 + 50 * fling, 5 + 27 * fling, 14 + 48 * fling
        arm.up = -3 + 21 * p + 11 * q
        arm.fist, arm.palm = .24 - .22 * fling, 25 - 60 * fling
    heart = np.clip(k((.30, 0), (.56, 1), (1.25, 1), (1.7, 0), (1.9, 0)), 0, 1)
    puff = .012 * np.sin(np.clip(a.t - .6, 0, 9) * 2 * np.pi * 2.1)
    m = stand_off(a, (.035, 1.13, .205), lag=.0, how=1.)
    hand(a.r, m + K.Z * puff[:, None], (.25, .9, .05), (.92, .12, -.2), (-.85, -.65, .1), heart)
    a.mark('up', .09)
    return a


@action
def yawn():
    """It starts in the chest. One arm goes up with it, the other hand is late for the mouth."""
    a = K.Act(3.2)
    k = a.k
    tired(a)
    big = k((0, 0), (.35, .15), (1.15, 1), (1.75, 1.04), (2.25, -.15), (2.7, 0), (3.2, 0))
    p = np.clip(big, 0, 1.1)
    a.weight = k((0, 0), (1., .45), (1.9, .4), (2.6, 0), (3.2, 0))
    h, c, d = a.hips, a.chest, a.head
    h.y, h.pitch = -.02 + .028 * p - .03 * np.clip(-big, 0, 1), -4 - 4 * p
    c.pitch, c.roll = 11 - 19 * p + 30 * np.clip(-big, 0, 1), -9 * p
    d.pitch = 8 - 25 * a.late(p, .06) + k((2.0, 0), (2.35, 16), (2.8, 0), (3.2, 0))
    d.roll = 8 * p
    a.fl.heel, a.fr.heel = 14 * p, 20 * p
    ease(a)
    arm = np.clip(k((.45, 0), (1.05, 1), (1.85, 1), (2.35, 0), (3.2, 0)), 0, 1)
    hand(a.l, path(k, (0, .22, .72, .08), (.5, .36, .98, .30), (.8, .46, 1.36, .28), (1.15, .36, 1.70, .06), (1.8, .39, 1.73, .0), (2.08, .60, 1.34, .16), (2.35, .38, .90, .18), (3.2, .22, .72, .08)), (.3, -.1, .95), (.15, .95, .2), (.95, .1, -.1), arm)
    a.l.fist = .24 + .6 * arm
    a.l.up = -3 + 15 * arm
    mouth = np.clip(k((.95, 0), (1.35, 1), (1.95, 1), (2.4, 0), (3.2, 0)), 0, 1)
    m = stand_off(a, (-.03, 1.36, .275), lag=0., how=.8)
    hand(a.r, m, (.2, .55, -.75), (.72, .62, -.15), (-.85, -.6, .1), mouth)
    a.r.fist = .24 - .1 * mouth
    return a


@action
def look_round():
    """Something behind. Eyes, head, shoulders, and only then the hips; one side, and to be sure
    the other."""
    a = K.Act(2.9)
    k = a.k
    tired(a)
    way = k((0, 0), (.10, -.06), (.42, 1), (1.05, 1.02), (1.50, -.8), (2.2, -.82), (2.6, 0), (2.9, 0))
    a.weight = k((0, 0), (.5, .6), (1.1, .5), (1.6, -.6), (2.2, -.5), (2.8, 0), (2.9, 0))
    h, c, d = a.hips, a.chest, a.head
    d.yaw = 37 * way
    d.pitch = 8 - 7 * np.abs(way)
    d.roll = -5 * way
    c.yaw = 27 * a.late(way, .07)
    h.yaw = 15 * a.late(way, .13)
    c.pitch = 11 - 3 * np.abs(way)
    h.y = -.02 - .012 * k((1.05, 0), (1.27, 1), (1.5, 0), (2.9, 0))
    a.fr.heel, a.fl.heel = 18 * np.clip(way, 0, 1), 18 * np.clip(-way, 0, 1)
    ease(a)
    a.l.fwd, a.r.fwd = 5 - 14 * a.late(way, .15), 5 + 14 * a.late(way, .15)
    a.l.out = a.r.out = 10.
    a.mark('look', .42)
    return a


# ---------------------------------------------------------------- customers

@action
def pick():
    """Off the shelf in passing: seen, taken, weighed in the hand. It will do."""
    a = grab('pick', (-.045, .83, .665), T=1.3, pitch=33)
    k = a.k
    weigh = k((.50, 0), (.66, 1), (.80, -.3), (.92, .7), (1.08, 0), (1.3, 0))
    a.head.pitch = a.head.pitch + k((.45, 0), (.65, 17), (.98, 15), (1.2, 0), (1.3, 0))
    a.head.roll = k((.45, 0), (.72, 11), (.98, 9), (1.2, 0), (1.3, 0))
    a.chest.yaw = a.full(a.chest.yaw) + k((.45, 0), (.7, -5), (1.2, 0), (1.3, 0))
    lift = UP * .030 * weigh[:, None]
    a.r.to, a.l.to = a.r.to + lift, a.l.to + lift
    at, turned = a.things[0]
    a.things[0] = (at + lift, turned)
    return a


@action
def reject():
    """No. Not that. Both hands come up between them and it, the head says it twice, and they are a
    step further away than they were."""
    a = K.Act(1.8)
    k = a.k
    tired(a)
    away = k((0, 0), (.08, .12), (.30, -1), (1.15, -.9), (1.55, .05), (1.8, 0))
    b = np.clip(-away, 0, 1)
    a.weight = k((0, 0), (.3, -.6), (1.1, -.5), (1.6, 0), (1.8, 0))
    a.lean = -.045 * b
    h, c, d = a.hips, a.chest, a.head
    h.y, h.pitch = -.02 - .02 * b, -4 - 4 * b
    a.fr.z = a.fr.z - .10 * k((.05, 0), (.24, 1), (1.3, 1), (1.6, 0), (1.8, 0))
    a.fr.y = .045 * k((.04, 0), (.14, 1), (.24, 0), (1.32, 0), (1.45, 1), (1.6, 0), (1.8, 0))
    c.pitch, c.yaw = 11 - 13 * b, 17 * b
    no = a.loose(k((.24, 0), (.38, 1), (.58, -1), (.78, .9), (.98, -.6), (1.15, 0), (1.8, 0)), 5, .7)
    d.yaw, d.pitch = 27 * no + 7 * b, 8 + 3 * b
    d.roll = -7 * b
    ease(a)
    w = np.clip(k((.02, 0), (.24, 1), (1.10, 1), (1.5, 0), (1.8, 0)), 0, 1)
    push = k((.02, -.2), (.28, 1), (.46, .55), (.66, 1.05), (.86, .6), (1.2, .5), (1.8, 0))
    m = stand_off(a, (0, 1.06, .30), lag=0., how=.9)
    for s, g in SIDES:
        arm = getattr(a, s)
        hand(arm, m + np.stack([g * (.135 + .04 * push) - .05 * b, .035 * push, .085 * push], -1), (-g * .75, .2, -.1), (g * .1, .96, .25), (g * .85, -.75, -.1), w)
        arm.fist, arm.thumb = .24 * (1 - w) + .02, .1
        arm.up = -3 + 13 * w
    return a


@action
def bye():
    """Not a wave exactly: the hand comes up as far as the shoulder, opens, and thinks better of it."""
    a = K.Act(1.7)
    k = a.k
    tired(a)
    w = np.clip(k((0, 0), (.06, 0), (.34, 1), (1.02, 1), (1.42, 0), (1.7, 0)), 0, 1)
    a.weight = k((0, 0), (.4, -.4), (1.1, -.35), (1.7, 0))
    c, d = a.chest, a.head
    c.yaw, c.roll = -9 * w, 5 * w
    c.pitch = 11 - 4 * w
    d.pitch = 8 - 7 * w + k((.40, 0), (.58, 14), (.80, 0), (1.7, 0))
    d.roll = -7 * w
    ease(a)
    flap = k((.34, 0), (.47, 1), (.62, -.5), (.78, .8), (.96, 0), (1.7, 0))
    hand(a.r, np.stack([-.315 - .05 * flap, 1.20 + .02 * w, .30 + 0 * w], -1), np.stack([.75 + 0 * w, .25 * flap + .1, -.35 + 0 * w], -1), np.stack([-.38 * flap, .95 + 0 * w, .15 + 0 * w], -1), (-.8, -.8, -.1), w)
    a.r.fist, a.r.up = .24 - .22 * w, -3 + 9 * w
    return a


def _rail(a, w, at):
    """A hand on the pole by the door. Near the body: the leaves of the door leave 0.44 to each side."""
    hand(a.r, at, (.1, .95, .15), (.0, .05, .99), (-.05, -.95, -.35), w)
    a.r.fist, a.r.thumb = .2 + .6 * np.clip(w, 0, 1), .2 + .5 * np.clip(w, 0, 1)


@action
def alight():
    """Down off the bus: a hand on the pole, the left foot feels for the ground, the weight comes
    after it all at once, and a look round to see where this is."""
    a = K.Act(1.5)
    k = a.k
    tired(a)
    drop = k((0, 0), (.16, -.3), (.34, .3), (.47, 1), (.66, .35), (.95, 0), (1.5, 0))
    q = np.clip(drop, 0, 1)
    h, c, d = a.hips, a.chest, a.head
    a.weight = k((0, -.8), (.30, -.6), (.47, .7), (.8, .2), (1.5, 0))
    h.y = -.02 - .105 * q + .02 * np.clip(-drop, 0, 1)
    h.pitch = -4 + 9 * q
    a.fl.z = a.fl.z + k((0, 0), (.18, .16), (.40, .17), (.85, .10), (1.1, .0), (1.5, 0))
    a.fl.y = k((0, .02), (.16, .085), (.42, 0), (.86, 0), (.98, .03), (1.1, 0), (1.5, 0))
    a.fl.toe = 0.
    a.fl.heel = k((.0, 10), (.2, 34), (.40, 18), (.52, 0), (1.5, 0))
    a.fr.heel = k((0, 0), (.36, 30), (.47, 42), (.7, 8), (.9, 0), (1.5, 0))
    c.pitch = 11 + 15 * a.late(q, .05) - 4 * k((.7, 0), (1., 1), (1.5, 0))
    c.yaw = k((0, -8), (.45, 8), (.9, 0), (1.5, 0))
    d.pitch = 8 + k((0, 22), (.34, 24), (.62, 10), (.85, -9), (1.25, -4), (1.5, 0))
    d.yaw = k((.55, 0), (.85, -28), (1.1, -24), (1.35, 16), (1.5, 6))
    ease(a)
    _rail(a, np.clip(k((0, 1), (.40, 1), (.68, 0), (1.5, 0)), 0, 1), path(k, (0, -.25, 1.17, .37), (.30, -.26, 1.18, .39), (.42, -.26, 1.10, .39), (.7, -.21, .86, .26), (1.5, -.23, .75, .06)))
    a.l.out, a.l.fwd, a.l.bend = 8 + 5 * q, 5 - 17 * q, 14 + 22 * q
    a.mark('step_l', .43)
    return a


@action
def board():
    """Up into the bus: the pole first, a foot on the step, and hauled after it."""
    a = K.Act(1.3)
    k = a.k
    tired(a)
    h, c, d = a.hips, a.chest, a.head
    up = k((0, 0), (.14, -.4), (.52, 1), (.80, .3), (1.3, 0))
    p, q = np.clip(up, 0, 1), np.clip(-up, 0, 1)
    a.weight = k((0, 0), (.18, .7), (.52, -.6), (.85, .1), (1.3, 0))
    h.y, h.pitch = -.02 - .05 * q + .028 * p, -4 + 10 * p
    h.z = .05 * p
    a.fr.y = k((.05, 0), (.24, .20), (.40, .15), (.62, .04), (.8, 0), (1.3, 0))
    a.fr.z = a.fr.z + k((.05, 0), (.26, .20), (.44, .21), (.75, .04), (.9, 0), (1.3, 0))
    a.fl.heel = k((.2, 0), (.50, 44), (.72, 20), (.9, 0), (1.3, 0))
    a.fl.y = k((.5, 0), (.70, .07), (.9, 0), (1.3, 0))
    c.pitch, c.yaw = 11 + 13 * p, -12 * p
    d.pitch, d.yaw = 8 - 9 * p, k((.55, 0), (.85, 22), (1.1, 18), (1.3, 5))
    ease(a)
    _rail(a, np.clip(k((0, 0), (.20, 1), (.66, 1), (.92, 0), (1.3, 0)), 0, 1), path(k, (0, -.24, .8, .16), (.2, -.27, 1.20, .43), (.38, -.30, 1.14, .52), (.55, -.32, 1.03, .52), (.72, -.31, .92, .34), (.95, -.27, .80, .12), (1.3, -.23, .75, .06)))
    a.l.fwd, a.l.out = 5 + 18 * q - 16 * p, 8 + 3 * p
    a.mark('step_r', .44)
    return a


# ---------------------------------------------------------------- the clerk's small jobs

@action
def inspect():
    """Something is not right with it. Up to the eyes, turned over, held away again; it is what it is."""
    a = K.Act(2.4)
    k = a.k
    tired(a)
    near = k((0, 0), (.10, -.1), (.42, 1), (1.62, 1), (1.98, -.05), (2.4, 0))
    turn = k((.55, 0), (.86, 1), (1.12, .9), (1.45, -.7), (1.75, 0), (2.4, 0))
    a.weight = k((0, 0), (.5, .5), (1.2, .4), (1.6, -.4), (2.4, 0))
    c, d = a.chest, a.head
    c.pitch = 9 + 3 * near
    d.pitch = 9 + 19 * near
    d.roll, d.yaw = 13 * turn, 5 * turn
    at = TRAY + np.stack([0 * near, .125 * near, .055 * near + 0 * turn], -1)
    q = K.mul(K.turn(K.Y, 34 * turn), K.turn(K.X, -16 * near))
    for s, g in SIDES:
        arm = getattr(a, s)
        # by its sides, so that it can be turned
        side = K.rot(q, np.array((g * .10, .13, -.01)))
        w = np.clip(k((.05, 0), (.34, 1), (1.72, 1), (2.05, 0), (2.4, 0)), 0, 1)
        under = at + (g * .052, 0, -.02)
        hand(arm, mix(w, under, at + side), mix(w, (g, .15, .1), (0, .95, .15)), mix(w, (-g * .45, .12, .9), (-g * .3, .05, .95)), (g * .7, -.8, -.2), 1.)
        arm.fist, arm.thumb = .30 + .1 * w, .1 + .4 * w
    a.mark('look', .42)
    carried(a, at, turned=q)
    return a


@action
def coin():
    """The money off the counter: swept to the edge with a flat hand, caught by the other, and let
    go of into the drawer."""
    a = K.Act(1.5)
    k = a.k
    tired(a)
    go = k((0, 0), (.08, -.1), (.30, 1), (.62, .7), (.95, .35), (1.5, 0))
    a.lean = .03 * go
    h, c, d = a.hips, a.chest, a.head
    h.pitch, c.pitch = -4 + 5 * go, 11 + 13 * go
    c.yaw = k((0, 0), (.30, 9), (.62, -4), (1.0, 14), (1.5, 0))
    d.pitch, d.yaw = 8 + 16 * k((0, 0), (.2, 1), (1.05, 1), (1.35, 0), (1.5, 0)), k((.6, 0), (.95, 14), (1.3, 0), (1.5, 0))
    ease(a)
    at = np.array((-.10, 1.035, .60))
    w = np.clip(k((0, 0), (.16, 1), (1.12, 1), (1.42, 0), (1.5, 0)), 0, 1)
    hand(a.r, path(k, (0, -.22, .80, .12), (.17, -.20, 1.12, .40), (.30, *at), (.62, -.03, 1.035, .47), (.74, -.05, 1.10, .42), (1.5, -.22, .75, .12)), (.9, .2, .1), (.25, -.2, .93), (-.85, -.55, -.2), np.clip(k((0, 0), (.16, 1), (.78, 1), (1.12, 0), (1.5, 0)), 0, 1))
    a.r.fist = k((0, .2), (.2, .05), (.8, .06), (1.2, .24), (1.5, .24))
    hand(a.l, path(k, (0, .20, .78, .12), (.30, .05, .97, .40), (.62, .02, .97, .41), (.72, .04, .95, .40), (.98, .17, 1.10, .54), (1.12, .17, 1.11, .54), (1.5, .22, .75, .12)), mix(k((.86, 0), (1.0, 1), (1.5, 1)), (.95, .2, 0), (.5, -.75, .1)), (-.3, .1, .9), (.8, -.7, -.2), w)
    a.l.fist = k((0, .2), (.3, .32), (.64, .34), (.72, .6), (.94, .6), (1.0, .0), (1.15, .1), (1.5, .24))
    a.mark('touch', .30)
    a.mark('held', .70)
    a.mark('drawer', 1.0)
    a.notes['hand'] = [round(float(v), 3) for v in at]
    return a


@action
def receipt():
    """Torn off upwards with a flick, and held out without looking."""
    a = K.Act(1.4)
    k = a.k
    tired(a)
    go = k((0, 0), (.24, 1), (.42, .8), (.80, .9), (1.4, 0))
    c, d = a.chest, a.head
    a.lean = .02 * go
    c.pitch = 11 + 7 * go
    c.yaw = k((0, 0), (.24, 17), (.42, 12), (.72, -9), (.98, -8), (1.4, 0))
    d.pitch, d.yaw = 8 + k((0, 0), (.2, 13), (.42, 4), (.8, -3), (1.4, 0)), k((0, 0), (.2, 16), (.45, 8), (.72, -8), (1.4, 0))
    ease(a)
    at = np.array((.09, 1.19, .49))
    w = np.clip(k((0, 0), (.15, 1), (1.02, 1), (1.34, 0), (1.4, 0)), 0, 1)
    hand(a.r, path(k, (0, -.20, .80, .12), (.24, *at), (.30, .08, 1.18, .49), (.37, .02, 1.28, .42), (.72, -.10, 1.09, .60), (.98, -.10, 1.08, .60), (1.4, -.22, .75, .12)), (.3, .9, .1), (.35, -.05, .92), (-.85, -.6, -.2), w)
    a.r.fist, a.r.thumb = k((0, .2), (.22, .35), (.27, .7), (.9, .7), (1.0, .25), (1.4, .24)), k((0, .2), (.27, .8), (.95, .8), (1.05, .1), (1.4, .2))
    a.mark('touch', .24)
    a.mark('release', .96)
    a.notes['hand'] = [round(float(v), 3) for v in at]
    return a


@action
def fridge():
    """The door first: the left hand pulls it and keeps it open with the elbow, the right goes in to
    the back, where the cold ones are."""
    a = K.Act(1.5)
    k = a.k
    tired(a)
    touch = .56
    pull = k((0, 0), (.06, -.1), (.20, .55), (.40, 1), (1.0, .85), (1.3, .1), (1.5, 0))
    go = k((.26, 0), (.36, -.06), (touch, 1), (.66, 1.02), (.96, .06), (1.5, 0))
    h, c, d = a.hips, a.chest, a.head
    step = np.clip(go, 0, 1)
    a.fr.z = a.fr.z + .13 * step
    a.fr.y = np.clip(np.abs(np.gradient(a.full(step)) * K.FPS) * .012, 0, .05)
    a.fl.heel = 30 * step
    h.z, h.y = -.01 + .12 * go, -.02 - .03 * step
    c.pitch = 11 + 17 * go
    c.yaw = 13 * k((0, 0), (.20, -.5), (.40, -1), (touch, 1.6), (.7, 1.5), (.98, 0), (1.5, 0))
    c.roll = -5 * go
    d.pitch, d.yaw = 8 + 9 * go, k((0, 0), (.2, 14), (.42, 3), (1.5, 0))
    ease(a)
    grip = np.array((.24, 1.02, .55))
    hand(a.l, path(k, (0, .20, .75, .10), (.19, *grip), (.40, .39, 1.02, .30), (.95, .38, 1.02, .31), (1.12, .30, .96, .30), (1.5, .21, .74, .10)), (.1, .95, -.1), (.1, .0, .98), (.9, -.45, -.3), np.clip(k((0, 0), (.14, 1), (.92, 1), (1.16, 0), (1.5, 0)), 0, 1))
    a.l.fist = k((0, .2), (.17, .15), (.22, .8), (.45, .7), (.6, .2), (1.5, .24))
    at = np.array((-.045, 1.16, .70))
    foot = at - (0, .165, -.075)
    move = k((touch + .03, 0), (touch + .12, .12), (.98, 1.02), (1.1, 1), (1.5, 1))
    base = foot + (TRAY - foot) * move[:, None] + UP * k((touch, 0), (touch + .12, .04), (.85, .05), (1.0, 0), (1.5, 0))[:, None]
    show = (a.t >= touch - 1e-6)[:, None]
    out = path(k, (0, -.22, .72, .10), (.30, -.24, .92, .14), (.44, -.12, 1.17, .46), (touch, *at), (1.5, *at))
    wrap = k((.72, 0), (1.0, 1), (1.5, 1))[:, None]
    a.r.to = np.where(show, base + (0, .165, -.075), out) * (1 - wrap) + (base + (-.052, 0, -.02)) * wrap
    a.r.thumbs, a.r.fingers = mix(wrap, (.10, .92, -.1), (-1, .15, .1)), mix(wrap, (.42, -.1, .9), (.45, .12, .9))
    a.r.elbow, a.r.hold = np.array((-.7, -.7, -.35)), k((.24, 0), (.42, 1), (1.5, 1))
    a.r.fist, a.r.thumb = k((0, .2), (.4, .02), (touch, .12), (touch + .06, .52), (.9, .5), (1.05, .3), (1.5, .3)), k((0, .2), (.4, 0), (touch + .06, .6), (1.0, .1), (1.5, .1))
    # the left comes back for it
    both = k((.92, 0), (1.14, 1), (1.5, 1))[:, None]
    a.l.to = a.l.to * (1 - both) + (base + (.052, 0, -.02)) * both
    a.l.hold = np.maximum(a.full(a.l.hold), both[:, 0])
    a.l.thumbs, a.l.fingers = mix(both, (.1, .95, -.1), (1, .15, .1)), mix(both, (.1, 0, .98), (-.45, .12, .9))
    a.mark('open', .22)
    a.mark('touch', touch)
    a.mark('held', 1.1)
    a.notes['hand'] = [round(float(v), 3) for v in at]
    carried(a, base, show=show[:, 0])
    return a


CRATE = np.array((0., .80, .36))                                 # between the handles of the crate `crate` carries


def _crate_hands(a, at, w):
    for s, g in SIDES:
        arm = getattr(a, s)
        hand(arm, at + (g * .245, 0, 0), (g * .1, .25, .95), (-g * .2, -.95, .1), (g * .75, -.5, -.6), w)
        arm.fist, arm.thumb = .2 + .55 * np.clip(w, 0, 1), .2 + .4 * np.clip(w, 0, 1)


@action
def lift():
    """A full crate off the floor. Not with the back, says the poster in the stockroom; with the
    back, says the clerk."""
    a = K.Act(1.5)
    k = a.k
    tired(a)
    down = k((0, 0), (.10, -.08), (.40, 1), (.58, 1.03), (.78, .75), (1.08, -.09), (1.28, 0), (1.5, 0))
    p = np.clip(down, 0, 1)
    h, c, d = a.hips, a.chest, a.head
    a.fr.z = a.fr.z + .02 * p
    a.fl.x, a.fr.x = a.fl.x + .06, a.fr.x - .06
    a.fl.knee = a.fr.knee = 13 * p
    h.y = -.02 - .275 * p - .02 * np.clip(-down, 0, 1)
    h.z = -.01 - .070 * p + .02 * np.clip(-down, 0, 1)
    h.pitch = -4 + 40 * p + k((.9, 0), (1.12, -6), (1.4, 0), (1.5, 0))
    c.pitch = 9 + 48 * p - 6 * np.clip(-down * 8, 0, 1)
    d.pitch = 9 + 4 * p - 10 * k((.55, 0), (.75, 1), (1.05, 0), (1.5, 0))
    d.roll = k((.55, 0), (.75, 6), (1.05, 0), (1.5, 0))
    ease(a)
    strain = .005 * np.sin(a.t * 2 * np.pi * 9) * np.clip(k((.5, 0), (.6, 1), (.85, 1), (1.0, 0), (1.5, 0)), 0, 1)
    at = path(k, (0, 0, .70, .22), (.40, 0, .235, .42), (.60, 0, .235, .42), (.80, 0, .47, .41), (1.08, 0, .84, .36), (1.28, 0, .795, .36), (1.5, *CRATE)) + UP * strain[:, None]
    _crate_hands(a, at, np.clip(k((.06, 0), (.34, 1), (1.5, 1)), 0, 1))
    a.mark('touch', .42)
    a.mark('held', 1.1)
    a.notes['hand'] = [0., .235, .42]
    a.notes['both'] = True
    carried(a, np.where((a.t < .42)[:, None], np.array((0, .235, .42)), at) - UP * .21, (.46, .27, .32), (190, 150, 70))
    return a


@action
def set_down():
    """And down again: the last hand's breadth by itself. Then the back, with both hands."""
    a = K.Act(1.6)
    k = a.k
    tired(a)
    down = k((0, 0), (.08, -.05), (.44, 1), (.56, 1.02), (.98, -.08), (1.25, 0), (1.6, 0))
    p = np.clip(down, 0, 1)
    h, c, d = a.hips, a.chest, a.head
    a.fl.x, a.fr.x = a.fl.x + .06, a.fr.x - .06
    a.fl.knee = a.fr.knee = 13 * p
    ache = np.clip(k((.86, 0), (1.12, 1), (1.32, 1), (1.6, 0)), 0, 1)
    h.y, h.z, h.pitch = -.02 - .275 * p, -.01 - .070 * p + .03 * ache, -4 + 40 * p - 5 * ache
    c.pitch = 9 + 48 * p - 15 * ache
    d.pitch = 9 + 4 * p - 13 * ache
    ease(a)
    at = path(k, (0, *CRATE), (.20, 0, .66, .39), (.40, 0, .29, .42), (.46, 0, .235, .42), (.56, 0, .25, .41), (1.6, 0, .25, .41))
    _crate_hands(a, at, np.clip(k((0, 1), (.47, 1), (.70, 0), (1.6, 0)), 0, 1))
    for s, g in SIDES:
        arm = getattr(a, s)
        # on the small of the back
        arm.to = arm.to * (1 - ache[:, None]) + (np.array((g * .115, .875, -.115)) + K.Z * .03 * ache[:, None]) * ache[:, None]
        arm.thumbs, arm.fingers = mix(ache, a.full(arm.thumbs[None].repeat(a.frames, 0)), (g * .2, .95, .2)), mix(ache, arm.fingers[None].repeat(a.frames, 0), (-g * .7, -.6, -.2))
        arm.elbow = mix(ache, arm.elbow[None].repeat(a.frames, 0), (g * .95, -.1, -.6))
        arm.hold = np.maximum(a.full(arm.hold), ache * (a.t > .75))
    a.mark('release', .46)
    a.notes['hand'] = [0., .235, .42]
    a.notes['both'] = True
    carried(a, np.where((a.t > .46)[:, None], np.array((0, .235, .42)), at) - UP * .21, (.46, .27, .32), (190, 150, 70))
    return a


@action
def tube():
    """The old remedy for a lamp that buzzes: on the toes, and a slap. A second one, because it
    stopped."""
    a = K.Act(1.5)
    k = a.k
    tired(a)
    up = k((0, 0), (.12, -.4), (.34, .9), (.44, 1), (.60, .82), (.78, 1.02), (1.0, .7), (1.2, -.12), (1.5, 0))
    p, q = np.clip(up, 0, 1), np.clip(-up, 0, 1)
    h, c, d = a.hips, a.chest, a.head
    h.y = -.02 + .07 * p - .055 * q
    h.x, h.pitch = -.03 * p, -4 - 3 * p
    a.fl.heel, a.fr.heel = 44 * p, 40 * p
    a.weight = k((0, 0), (.34, -.4), (1.0, -.3), (1.5, 0))
    c.pitch, c.yaw, c.roll = 11 - 11 * p + 6 * q, 13 * p, 10 * p
    d.pitch = 8 - 36 * p + k((.44, 0), (.49, 9), (.60, 0), (.78, 0), (.83, 9), (.95, 0), (1.5, 0))
    d.yaw = -5 * p
    ease(a)
    at = np.array((-.10, 1.70, .26))
    y = k((0, .78), (.12, .85), (.30, 1.55), (.44, at[1]), (.50, at[1] - .035), (.62, at[1] - .16), (.78, at[1]), (.84, at[1] - .03), (1.0, 1.50), (1.25, .95), (1.5, .75))
    z = k((0, .10), (.12, .24), (.24, .44), (.34, .38), (.44, at[2]), (.62, .27), (.78, at[2]), (1.0, .38), (1.2, .36), (1.5, .08))
    hand(a.r, np.stack([k((0, -.22), (.30, -.17), (.44, at[0]), (1.0, -.13), (1.5, -.22)), y, z], -1), (.75, .1, -.6), (.05, .8, .6), (-.85, -.35, .3), np.clip(k((.04, 0), (.26, 1), (1.02, 1), (1.36, 0), (1.5, 0)), 0, 1))
    a.r.fist, a.r.up = k((0, .2), (.3, .02), (1.0, .05), (1.4, .24), (1.5, .24)), -3 + 17 * p
    a.l.out, a.l.fwd, a.l.bend = 8 + 21 * p, 5 - 8 * p, 14 + 12 * p
    a.mark('touch', .44)
    a.mark('touch', .78)
    a.notes['hand'] = [round(float(v), 3) for v in at]
    return a


@action
def salt():
    """Across the doorway like seed: out of the crook of the left arm, two long throws from the hip."""
    a = K.Act(1.7)
    k = a.k
    tired(a)
    sweep = k((0, 0), (.18, 1), (.46, -1), (.62, -.9), (.86, 1), (1.14, -1.05), (1.32, -.8), (1.7, 0))
    a.weight = -.7 * a.late(sweep, -.03)
    h, c, d = a.hips, a.chest, a.head
    h.y, h.yaw = -.035 - .02 * np.abs(sweep), 11 * sweep
    c.pitch, c.yaw, c.roll = 17 + 4 * np.abs(sweep), 25 * a.late(sweep, .03), 4 * sweep
    d.pitch, d.yaw = 21., -7 * sweep
    a.fr.z, a.fl.heel = a.fr.z + .05, 16 * np.clip(-sweep, 0, 1)
    a.fr.heel = 14 * np.clip(sweep, 0, 1)
    ease(a)
    on = np.clip(k((0, 0), (.14, 1), (1.34, 1), (1.64, 0), (1.7, 0)), 0, 1)
    out = np.clip(-sweep, 0, 1)
    ins = np.clip(sweep, 0, 1)
    hand(a.r, np.stack([-.22 + .26 * ins - .10 * out, .93 + .07 * ins + .02 * out, .29 + .06 * ins + .11 * out], -1), mix(out, (.3, .85, .1), (.45, .85, 0)), mix(out, (.55, -.35, .6), (-.45, .1, .85)), (-.8, -.7, -.3), on)
    a.r.fist = k((0, .2), (.18, .75), (.33, .7), (.40, .05), (.66, .1), (.86, .75), (1.02, .7), (1.08, .05), (1.5, .24), (1.7, .24))
    hand(a.l, stand_off(a, (.125, .985, .235), lag=.02, how=1.), (.35, .75, .3), (-.9, .05, .3), (.8, -.75, -.1), on)
    a.l.fist = .24 + .2 * on
    a.mark('release', .38)
    a.mark('release', 1.06)
    return a


@action
def apron():
    """Hands wiped down the front of it, and a tug at the knot. The apron is not cleaner for it, and
    nor are they."""
    a = K.Act(1.9)
    k = a.k
    tired(a)
    on = np.clip(k((0, 0), (.18, 1), (1.30, 1), (1.68, 0), (1.9, 0)), 0, 1)
    rub = k((.18, 0), (.36, 1), (.52, .1), (.70, 1), (.88, 0), (1.9, 0))
    a.weight = k((0, 0), (.4, .4), (.9, -.3), (1.9, 0))
    c, d = a.chest, a.head
    c.pitch = 11 + 7 * on + 3 * rub
    d.pitch = 8 + 21 * k((0, 0), (.2, 1), (.9, 1), (1.2, .2), (1.9, 0))
    d.roll = 5 * on
    a.hips.y = -.02 - .012 * rub
    tug = k((.95, 0), (1.12, 1), (1.24, .7), (1.4, 0), (1.9, 0))
    c.roll = 5 * tug
    ease(a)
    for s, g in SIDES:
        arm = getattr(a, s)
        wipe = np.stack([g * (.080 + .025 * rub), .925 - .17 * rub, .235 + .005 * rub], -1)
        behind = np.array((g * .17, .905, -.05))
        w = np.clip(k((.86, 0), (1.06, 1), (1.9, 1)), 0, 1)
        hand(arm, mix(w, wipe, behind) + np.stack([g * (.03 * tug + .09 * np.sin(np.pi * w)), 0 * tug, -.03 * tug], -1), mix(w, (-g * .2, .5, .7), (g * .1, .9, .3)), mix(w, (-g * .25, -.9, .1), (-g * .75, -.2, -.6)), (g * .95, -.25, -.5), on)
        arm.fist = .24 - .16 * on + .5 * tug
    return a


@action
def wave():
    """The one in the floor. Nobody else has the time to do it properly: right up, and wide."""
    a = K.Act(2.4)
    k = a.k
    tired(a)
    w = np.clip(k((0, 0), (.08, 0), (.42, 1), (1.72, 1), (2.15, 0), (2.4, 0)), 0, 1)
    down = k((1.72, 0), (1.98, 1), (2.4, 1))
    on = np.clip(k((0, 0), (.06, 0), (.24, 1), (1.88, 1), (2.22, 0), (2.4, 0)), 0, 1)
    rise = k((.06, 1), (.24, .45), (.42, 0), (2.4, 0))
    flap = np.sin((a.t - .42) * 2 * np.pi / .46) * np.clip(k((.36, 0), (.52, 1), (1.6, 1), (1.8, 0), (2.4, 0)), 0, 1)
    a.weight = k((0, 0), (.42, .6), (1.7, .5), (2.4, 0))
    c, d = a.chest, a.head
    a.hips.y = -.02 + .016 * w
    c.roll, c.pitch = 7 * w - 3 * a.late(flap, .06), 11 - 11 * w
    d.pitch, d.roll = 8 - 13 * w, -8 * w + 4 * a.late(flap, .1)
    a.fr.heel = 17 * w
    ease(a)
    hand(a.r, mix(np.maximum(down, rise), np.stack([-.30 - .115 * flap, 1.60 - .03 * np.abs(flap), .14 + 0 * w], -1), (-.32, .94, .34)) + K.Z * (.16 * np.sin(np.pi * np.clip(np.maximum(down, rise), 0, 1)))[:, None], np.stack([.85 + 0 * w, .4 * flap, -.3 + 0 * w], -1), np.stack([-.50 * a.late(flap, .04), .9 + 0 * w, .1 + 0 * w], -1), (-.95, -.3, .1), on)
    a.r.fist, a.r.up = .24 - .23 * w, -3 + 15 * w
    a.l.out = 8 + 6 * w
    a.mark('up', .42)
    return a


def _clock(a, k, at, press):
    """A card, a slot, a lever as old as the bus."""
    tired(a)
    go = k((0, 0), (.14, -.1), (.42, 1), (press + .12, 1), (a.T - .2, 0), (a.T, 0))
    hit = k((press - .16, 0), (press - .07, -.7), (press, 1), (press + .16, 0), (a.T, 0))
    h, c, d = a.hips, a.chest, a.head
    a.lean = .025 * go
    h.y = -.02 - .035 * np.clip(hit, 0, 1)
    c.pitch, c.yaw = 11 + 4 * go + 10 * np.clip(hit, 0, 1), 15 * go
    d.pitch = 8 + 5 * go - k((press + .1, 0), (press + .3, 14), (press + .6, 0), (a.T, 0))
    ease(a)
    return go, hit


@action
def clock_in():
    """Card in, lever down with the heel of the hand, and a look at the hour as if it could be
    another one."""
    a = K.Act(1.8)
    k = a.k
    at = np.array((-.06, 1.22, .52))
    go, hit = _clock(a, k, at, .86)
    a.head.roll = k((.95, 0), (1.15, 10), (1.5, 9), (1.8, 0))
    hand(a.r, path(k, (0, -.22, .74, .08), (.20, -.20, 1.05, .32), (.42, *at), (.56, at[0], at[1] - .05, at[2]), (.70, at[0], at[1] + .16, at[2] - .02), (.86, at[0], at[1] - .07, at[2]), (1.04, -.10, 1.12, .44), (1.5, -.22, .76, .12), (1.8, -.22, .74, .08)), (.45, .8, .1), (.15, -.1, .95), (-.85, -.6, -.2), np.clip(k((.04, 0), (.24, 1), (1.05, 1), (1.5, 0), (1.8, 0)), 0, 1))
    a.r.fist, a.r.thumb = k((0, .2), (.3, .4), (.58, .4), (.70, .1), (1.0, .12), (1.8, .24)), k((0, .2), (.3, .7), (.6, .6), (.7, .1), (1.8, .2))
    a.mark('touch', .54)
    a.mark('key', .86)
    a.notes['hand'] = [round(float(v), 3) for v in at]
    return a


@action
def clock_out():
    """The same, by somebody who is allowed to go home: the lever gets a pat, and the shoulders come
    down."""
    a = K.Act(2.1)
    k = a.k
    at = np.array((-.06, 1.22, .52))
    go, hit = _clock(a, k, at, .84)
    sigh = k((1.0, 0), (1.22, -.5), (1.52, 1), (1.85, .6), (2.1, 0))
    a.hips.y = a.hips.y - .025 * np.clip(sigh, 0, 1)
    a.chest.pitch = a.chest.pitch + 9 * sigh
    a.head.pitch = a.head.pitch + 13 * a.late(sigh, .08)
    hand(a.r, path(k, (0, -.22, .74, .08), (.20, -.20, 1.05, .32), (.42, *at), (.56, at[0], at[1] - .05, at[2]), (.70, at[0], at[1] + .13, at[2] - .02), (.84, at[0], at[1] - .06, at[2]), (.98, at[0], at[1] + .02, at[2]), (1.10, at[0], at[1] - .05, at[2]), (1.55, -.22, .76, .12), (2.1, -.22, .74, .08)), (.45, .8, .1), (.15, -.1, .95), (-.85, -.6, -.2), np.clip(k((.04, 0), (.24, 1), (1.12, 1), (1.55, 0), (2.1, 0)), 0, 1))
    a.r.fist = k((0, .2), (.3, .4), (.58, .4), (.70, .04), (1.1, .04), (1.6, .24), (2.1, .24))
    for s, g in SIDES:
        getattr(a, s).up = getattr(a, s).up - 7 * np.clip(sigh, 0, 1) + 6 * np.clip(-sigh, 0, 1)
    a.mark('touch', .54)
    a.mark('key', .84)
    a.notes['hand'] = [round(float(v), 3) for v in at]
    return a
