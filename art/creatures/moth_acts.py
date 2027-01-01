"""How the Moth moves. Its body copies the person above it; its wings, antennae and spare hands have
never quite agreed to that. Seconds and degrees throughout."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
from flesh import V, unit  # noqa: E402
from motion import Act, flipped, lean, mul, nod, turn, twist  # noqa: E402

RIG = HINGE = None      # given by moth.py, which knows the bones
STRIDE = 4 * .34        # how far one loop of the walk goes: four steps, as far apart as the rules put its prints

# How it stands when nothing happens. At the counter customers face anything from -45 to -90, so the
# player sees its left side, from under the floor, a little from the front or a little from behind.
# From all of these the near wing shows its pattern and the far one fans out behind it only if they are
# not held alike; and of two antennae held alike you would see one.
WL, WR = 38, 62                       # wings: degrees back from half open
AL, AR = (-4, 7), (26, -4)            # antennae: forward, outward
TO_US = 58                            # how far it hops round to face the player

ANT = [[f'ant_{s}_{i}' for i in range(1, 6)] for s in 'lr']
TAIL = [[f'tail_{i}' for i in range(1, 6)]]
RUFF = [['ruff_f'], ['ruff_b'], ['ruff_l'], ['ruff_r']]
WOOL = [['wool_1', 'wool_2', 'wool_3']]


def rest(bone):
    return RIG.head[RIG.i[bone]]


# ---------------------------------------------------------------- parts of it

def wings(a, left, right=None, up=0, up_r=None, soft=1.0, loose=(6.0, 3.6)):
    """Swing each wing back (+) or forward (-) from half open, and raise it. Only the hinge is told;
    the fold and the tip come after it, and the hind wing after the front one."""
    right = left if right is None else right
    up_r = up if up_r is None else up_r
    for s, x, r in (('l', left, up), ('r', right, up_r)):
        x, r = np.broadcast_to(x, a.frames) * 1.0, np.broadcast_to(r, a.frames) * 1.0
        f = (lambda q: q) if s == 'l' else flipped
        l1, l2 = a.follow(x, loose[0], .30), a.follow(x, loose[1], .26)
        r1 = a.follow(r, loose[0], .34)
        a.turn(f'fore_{s}_1', f(mul(turn(HINGE, x), turn((0, 1, 0), -r))))
        a.turn(f'fore_{s}_2', f(mul(turn(HINGE, .16 * x + (l1 - x) * .55 * soft), turn((0, 1, 0), -(r1 - r) * .5 * soft))))
        a.turn(f'fore_{s}_3', f(turn(HINGE, .12 * x + (l2 - x) * .50 * soft)))
        h = a.follow(x, loose[0] * .8, .5)
        h = np.minimum(np.where(h > 0, h * .9, h * 1.1), x * np.where(x > 0, .94, 1.06) - .5)
        a.turn(f'hind_{s}_1', f(mul(turn(HINGE, h), turn((0, 1, 0), -a.follow(r, loose[0] * .8, .5) * .5))))
        a.turn(f'hind_{s}_2', f(turn(HINGE, .14 * x + (l2 - x) * .40 * soft)))
        a.turn(f'hind_{s}_3', f(turn(HINGE, .08 * x + (a.follow(x, loose[1] * .8, .28) - x) * .35 * soft)))


def shiver(a, amount, hz=6.2):
    """It begins at the roots of the wings and runs out to the tips, each part later and wider than
    the one before. amount: 1 is delight, a third of it is a thought."""
    k = np.broadcast_to(amount, a.frames)
    for bone, wide, late in (('fore_%s_1', 2.6, .0), ('fore_%s_2', 5.0, .035), ('fore_%s_3', 8.0, .075), ('hind_%s_1', 2.2, .02), ('hind_%s_2', 5.0, .06), ('hind_%s_3', 7.0, .10)):
        d = wide * np.interp(a.t - late * 3, a.t, k) * np.sin(math.tau * hz * (a.t - late))
        for s, f in (('l', lambda q: q), ('r', flipped)):
            a.turn(bone % s, f(turn(HINGE, d)))


def feelers(a, left, right=None, curl=0, show=(0, 0), fold=(0, 0)):
    """Antennae. left, right: (forward, outward). curl: how much of it happens near the tip.
    show: each comb turned on its own stalk. fold: bent forward at the root alone; 104 with
    show -40 lays them across the eyes."""
    right = left if right is None else right
    stalk = unit(RIG.tail[RIG.i['ant_l_2']] - rest('ant_l_1'))
    for s, (fw, out), face, bend in (('l', left, show[0], fold[0]), ('r', right, show[1], fold[1])):
        for i, k in enumerate((.56, .20, .12, .08, .04)):
            q = mul(lean(-np.asarray(out) * k), nod(np.asarray(fw) * k + np.asarray(curl) * (0, .1, .25, .3, .35)[i]))
            if i == 0:
                q = mul(nod(bend), q, turn(stalk, face))
            a.turn(f'ant_{s}_{i + 1}', np.broadcast_to(q if s == 'l' else flipped(q), (a.frames, 4)))


def tail(a, back=0, side=0, roll=0.10):
    """The tail hangs. back: swings out behind it. side: to its left. roll: each ring later than the last."""
    for i in range(5):
        late = int(round(i * roll * 30))
        shift = (lambda x: np.roll(np.broadcast_to(x, a.frames), late)) if a.loop else (lambda x: np.concatenate([np.full(late, np.broadcast_to(x, a.frames)[0]), np.broadcast_to(x, a.frames)[:a.frames - late]]))
        a.turn(f'tail_{i + 1}', mul(nod(shift(back) * (.30, .22, .18, .16, .14)[i]), lean(shift(side) * (.18, .2, .2, .2, .22)[i])))


def flare(a, d):
    """The collar stands up (+) or lies flat (-)."""
    a.turn('ruff_f', nod(-np.asarray(d) * .7)).turn('ruff_b', nod(np.asarray(d) * .9)).both('ruff_l', lean(np.asarray(d)))


def stand(a, rise=0, lift_l=0, lift_r=0, yaw=0):
    """Feet stay where they are, whatever the hips do. rise: heels up, toes down. lift: a whole foot.
    yaw: both feet put down again further round to its left."""
    for s, k, up in (('l', 1, lift_l), ('r', -1, lift_r)):
        toe = RIG.tail[RIG.i[f'leg_{s}_3']] + np.stack(np.broadcast_arrays(0., 0., np.broadcast_to(up, a.frames)), -1)
        flat = rest(f'leg_{s}_3') - RIG.tail[RIG.i[f'leg_{s}_3']]
        foot(a, s, toe, np.degrees(math.atan2(flat[2], np.hypot(*flat[:2]))) + np.degrees(np.broadcast_to(rise, a.frames) / .235), yaw)


def foot(a, s, toe, angle, yaw=0):
    """Put a foot down: where its toe is, how steeply the foot stands on it, how far round it is."""
    k, L = (1 if s == 'l' else -1), .235
    r, y = np.radians(np.broadcast_to(angle, a.frames)), np.radians(np.broadcast_to(yaw, a.frames))
    heel = toe + L * np.stack([-.12 * k * np.cos(r), np.cos(r) * .99, np.sin(r)], -1)
    spin = lambda v: np.stack([v[..., 0] * np.cos(y) - v[..., 1] * np.sin(y), v[..., 0] * np.sin(y) + v[..., 1] * np.cos(y), v[..., 2] + 0 * y], -1)
    a.reach(f'leg_{s}_1', f'leg_{s}_2', spin(heel), pole=spin(V(.35 * k, -1, .15)))
    a.aim(f'leg_{s}_3', spin(toe - heel))


def hands(a, pair, left=(0, 0, 0), right=None, palm=0, carry=True):
    """Move a pair of hands from where they rest, in units: (out, forward, up). They stay level when
    the chest nods or leans, and go round with it when it turns. Whatever it carries sits between the
    upper two (the bone `hold`) and goes with them."""
    right = left if right is None else right
    R, T = a.carried('chest')
    y = np.arctan2(R[:, 1, 0], R[:, 0, 0])
    both = []
    for s, k, d in (('l', 1, left), ('r', -1, right)):
        o, f, u = [np.broadcast_to(x, a.frames) * 1.0 for x in d]
        to = np.stack([o * k * np.cos(y) + f * np.sin(y), o * k * np.sin(y) - f * np.cos(y), u], -1)
        a.reach(f'{pair}_{s}_1', f'{pair}_{s}_2', R @ rest(f'{pair}_{s}_3') + T + to)
        a.turn(f'{pair}_{s}_3', nod(np.broadcast_to(palm, a.frames)))
        both.append(to)
    if pair == 'arm' and carry:
        a.move('hold', np.einsum('fba,fb->fa', R, (both[0] + both[1]) / 2))


def soften(a, ant=(4.2, 2.3), tail_hz=(2.4, 1.5), ruff=5.0, ant_share=1.0):
    a.loose(ANT, ant, .22, .30, ant_share)
    a.loose(TAIL, tail_hz, .30, .30)
    a.loose(RUFF, ruff, .30, .4)
    hang(a)
    return a.tidy()


def hang(a):
    """The end of the wool hangs straight down, whatever the hand does, and swings after it."""
    for b in WOOL[0]:
        a.aim(b, V(.02, 0, -1))
    a.loose(WOOL, (3.4, 2.2), .16, .45)


def once(a, first=5, last=10):
    """Begin and end as idle begins."""
    return a.settle(idle().at(0), first, last).tidy()


# ---------------------------------------------------------------- loops

_idle = None


def idle():
    """Breath, a slow settling of the wings, a look at the nearest lamp. The right wing is the lazy one."""
    global _idle
    if _idle:
        return _idle
    a = Act(RIG, 6, loop=True)
    breath, late = a.wave(2), a.wave(2, .12)
    a.move('hips', (.014 * a.wave(1), .004 * a.wave(1, .3), -.040 + .004 * breath))
    a.turn('hips', mul(lean(-1.3 * a.wave(1)), twist(1.6 * a.wave(1, .2))))
    a.turn('chest', mul(nod(-1.5 - 1.6 * breath), lean(1.9 * a.wave(1, .05)), twist(-1.5 * a.wave(1, .25))))
    a.turn('neck', nod(-3 + .9 * late))
    look = a.keys((0, 2), (1.3, 1), (2.1, 15), (3.7, 13), (4.4, -5), (5.4, 0))
    a.turn('head', mul(twist(look), nod(a.keys((0, -6), (1.3, -6), (2.2, -13), (3.7, -14), (4.4, -4), (5.4, -6))), lean(a.keys((0, 0), (1.4, -1), (2.4, 7), (3.7, 5), (4.6, -2), (5.6, 0)))))
    tail(a, 3 + 3.2 * a.wave(2, .2), 4 * a.wave(1, .15), .12)
    flare(a, 3 * late)
    hands(a, 'arm', (.006 * breath, .006 * a.wave(1, .3), .010 * late), (.006 * late, .008 * a.wave(1, .8), .012 * breath), 5 * a.wave(1, .4))
    rub = a.keys((0, 0), (1.0, 0), (1.3, 1), (2.6, 1), (3.0, 0), (4.4, 0), (4.6, .8), (5.3, .7), (5.7, 0))
    hands(a, 'mid', (0, .010 * rub * a.wave(12), .012 * rub * a.wave(12, .25)), (0, -.010 * rub * a.wave(12), -.012 * rub * a.wave(12, .25)), 8 * rub * a.wave(12))
    left = WL + a.keys((0, 0), (1.1, 2), (1.9, -22), (2.6, -27), (4.2, -3), (4.9, 6), (5.4, 1))
    right = WR + a.keys((0, 0), (1.3, 3), (2.2, -26), (2.9, -32), (4.6, -4), (5.2, 6), (5.7, 0))
    wings(a, left, right, 1.5 * breath + a.keys((0, 0), (2.3, 5), (3.0, 4), (4.6, -2)), 1.5 * late + a.keys((0, 0), (2.6, 4), (4.9, -1)))
    feelers(a, (AL[0] + 4 * a.wave(2, .3) + a.keys((0, 0), (2.4, -8), (3.6, -6), (4.3, 10), (5.3, 0)), AL[1] + 4 * a.wave(3, .1)),
            (AR[0] + 5 * a.wave(1, .1) + a.keys((0, 0), (1.9, 0), (2.6, -26), (3.3, -26), (3.5, -10), (3.75, -32), (4.3, 0)), AR[1] + 4 * a.wave(2, .7) + a.keys((0, 0), (2.0, 0), (2.7, 9), (3.8, 8), (4.4, 0))))
    stand(a)
    _idle = soften(a)
    return a


def walk():
    """It trips along: a step every .34, where the rules print them, so six a second. Nothing above
    the knees joins in. The wings carry it, now more on one side and now on the other, and it floats."""
    a = Act(RIG, 2 / 3, loop=True)
    u = a.t / a.T                                                   # one round is four steps
    down = .46
    a.notes.update(stride=STRIDE)
    side, rise = np.sin(math.tau * (u + .06)), -np.cos(math.tau * 2 * (u - .06))
    a.move('hips', (.020 * side, -.01, -.012 + .014 * rise))
    a.turn('hips', mul(nod(3), twist(-4 * np.cos(math.tau * 2 * u)), lean(-2.6 * side)))
    a.turn('chest', mul(nod(3 - 1.5 * rise), twist(5 * np.cos(math.tau * (u - .1))), lean(3.4 * np.sin(math.tau * (u - .02)))))
    a.turn('neck', nod(-4))
    a.turn('head', mul(nod(-7 + 1.4 * np.sin(math.tau * 2 * (u - .1))), twist(-3 * np.cos(math.tau * (u - .16))), lean(-1.8 * side)))
    tail(a, 6 + 3 * rise, 9 * np.sin(math.tau * (u - .14)), .04)
    flare(a, 4 - 4 * rise)
    hands(a, 'arm', (.0, .010 * side, .008 * rise), (.0, -.010 * side, .008 * rise), 4 * rise)
    hands(a, 'mid', (.0, 0, .006 * rise), None, 3 * rise)
    # Like the arms of somebody on a rope: one side gives, the other takes.
    beat = np.cos(math.tau * 2 * (u - .22))
    wings(a, 17 - 9 * beat - 11 * side, 17 - 9 * beat + 11 * side, 5 + 6 * np.cos(math.tau * 2 * (u - .15)) + 7 * side, 5 + 6 * np.cos(math.tau * 2 * (u - .15)) - 7 * side)
    feelers(a, (-10 + 4 * a.wave(1, .1), 6), (0 + 4 * a.wave(1, .6), 4))
    for s, k, p in (('l', 1, 2 * u % 1), ('r', -1, (2 * u + .5) % 1)):
        st, sw = np.clip(p / down, 0, 1), np.clip((p - down) / (1 - down), 0, 1)
        far = STRIDE / 2 * down
        y = -.17 - far / 2 + np.where(p < down, st * far, far * (1 - sw * sw * (3 - 2 * sw)))
        z = np.where(p < down, 0, .060 * np.sin(math.pi * sw ** .8))
        ang = np.where(p < down, 44 + 14 * np.clip((st - .4) / .6, 0, 1) ** 1.5, 58 + 12 * np.sin(math.pi * np.clip(sw * 1.7, 0, 1)) - 14 * np.clip((sw - .3) / .7, 0, 1) ** 1.2)
        foot(a, s, np.stack([np.full(a.frames, .080 * k), y, .015 + z], -1), ang)
    a.mark('step_l', [0, a.T / 2]).mark('step_r', [a.T / 4, a.T * 3 / 4])
    return soften(a, (9.0, 6.5), (6.0, 4.5), 9.0)


def wait():
    """Attentive. Then there is the light. Then it remembers where it is."""
    a = Act(RIG, 5.2, loop=True)
    breath, late = a.wave(2), a.wave(2, .12)
    drift = a.keys((0, 0), (.9, .02), (2.2, .75), (3.0, 1), (3.35, 1), (3.62, -.16), (4.1, .05), (4.6, 0))      # 1: lost in the light
    a.move('hips', (-.040 + .008 * a.wave(1), -.014 * drift, -.012 + .004 * breath + .012 * drift))
    a.turn('hips', mul(lean(1.5 + .6 * a.wave(1)), twist(-2 + 3 * drift)))
    a.turn('chest', mul(nod(2 - 1.4 * breath - 5 * drift), lean(-2 + 2 * drift), twist(2 * drift)))
    a.turn('neck', nod(-1 - 5 * a.follow(drift, 2.2, .8)))
    a.turn('head', mul(twist(-3 + 15 * drift), nod(1 - 17 * drift + .8 * late), lean(-2 + 9 * drift)))
    tail(a, 2 + 2.6 * a.wave(2, .2) + 5 * drift, 3 * a.wave(1, .1), .12)
    flare(a, 2.5 * late + 5 * drift)
    hands(a, 'arm', (.012 * drift, .035 * drift, .008 * late + .045 * drift), (.004 * drift, .010 * drift, .008 * breath + .015 * drift), -8 * drift)
    wind = 1 - np.clip(drift, 0, 1)
    hands(a, 'mid', (0, .016 * wind * a.wave(8), .016 * wind * a.wave(8, .25)), (0, -.010 * wind * a.wave(8), -.010 * wind * a.wave(8, .25)), 9 * wind * a.wave(8))
    slow = a.follow(drift, 1.8, .7)
    wings(a, WL + 1 - 4 * slow + 1.6 * breath, WR + 1 - 9 * slow + 1.4 * late, 1.2 * breath + 4 * slow, 1.2 * late + 4 * slow)
    shiver(a, a.keys((0, 0), (3.55, 0), (3.75, .55), (4.1, .4), (4.5, 0)))
    feelers(a, (-10 - 4 * drift + 3 * a.wave(2, .3), 7 + 4 * drift + 2.5 * a.wave(3)), (44 - 24 * drift + 3 * a.wave(3, .6), -10 - 4 * drift + 2.5 * a.wave(2, .4)))
    stand(a, .012 * np.clip(drift, 0, 1))
    return soften(a)


def talk():
    """It talks with its antennae, one for each half of the sentence. At the long words the tongue
    comes a little undone, and at the end both wings shrug."""
    a = Act(RIG, 2.8, loop=True)
    one, two = a.keys((0, 0), (.25, 1), (.55, .2), (.8, .9), (1.2, 0)), a.keys((1.2, 0), (1.45, 1), (1.75, .25), (1.95, .8), (2.3, 0))
    shrug = a.keys((0, 0), (2.1, 0), (2.3, 1), (2.65, 0))
    both, late = one + two, a.wave(1, .2)
    a.move('hips', (.012 * (one - two), -.012 * both, -.040 + .006 * both + .010 * shrug))
    a.turn('hips', mul(lean(1.5 * (two - one)), twist(3 * (one - two))))
    a.turn('chest', mul(nod(1 + 3 * both - 4 * shrug), lean(2 * (one - two)), twist(4 * (one - two))))
    a.turn('neck', nod(-2 + 2 * both))
    a.turn('head', mul(nod(-3 + 7 * both - 8 * shrug), lean(7 * (one - two)), twist(4 * (one - two))))
    tail(a, 3 + 3 * late, 5 * (one - two), .10)
    flare(a, 3 * both + 9 * shrug)
    # The hands help: one offers, then the other.
    hands(a, 'arm', (.050 * one, .055 * one, .040 * one + .03 * shrug), (.050 * two, .055 * two, .040 * two + .03 * shrug), -16 * both, carry=False)
    hands(a, 'mid', (0, .012 * both * a.wave(9), .012 * both * a.wave(9, .25)), None, 4 * a.wave(3))
    wings(a, WL - 4 * one - 14 * shrug, WR - 4 * two - 20 * shrug, 2 * both + 7 * shrug)
    feelers(a, (AL[0] + 40 * one + 4 * late, AL[1] + 6 * one), (AR[0] + 26 * two - 4 * late, AR[1] + 8 * two), 14 * both)
    for i, k in enumerate((.3, .45, .6)):
        a.turn(f'tongue_{i + 1}', nod(-46 * k * a.keys((0, 0), (.7, 0), (.85, 1), (1.1, .1), (1.85, .1), (2.0, .9), (2.3, 0))))
    stand(a)
    return soften(a)


def sit():
    """On a bench it does what a moth does on a wall at noon: it folds up. Feet on the edge of the
    seat, wings shut over everything like a coat. Now and then one antenna comes out to see whether
    the lamp is still on."""
    a = Act(RIG, 6, loop=True)
    breath, late = a.wave(2), a.wave(2, .12)
    out = a.keys((0, 0), (2.6, 0), (3.1, 1), (4.2, .9), (4.4, 1.05), (4.9, 0))
    a.move('hips', (0, .05, -.375 + .004 * breath))
    a.turn('hips', nod(4 + .6 * late))
    a.turn('chest', mul(nod(9 - 1.8 * breath - 3 * out), twist(2 * out)))
    a.turn('neck', nod(6 - 5 * out))
    a.turn('head', mul(nod(9 - 16 * out), lean(5 * out), twist(10 * out)))
    # The tail lies on the seat and round to its left.
    for i in range(5):
        a.turn(f'tail_{i + 1}', mul(nod((24, 20, 14, 8, 4)[i] + .8 * late), lean((6, 14, 20, 24, 26)[i])))
    flare(a, 5 + 2 * late)
    hands(a, 'arm', (.012, -.02, -.055 + .004 * late), None, 24)
    hands(a, 'mid', (.03, .055, -.01 + .004 * breath), None, 10)
    wings(a, 74 - 5 * out + .8 * breath, 76 - 2 * out + .8 * late, -9)
    feelers(a, (-62 + 62 * out + 2 * breath, -16 + 22 * out), (-66 + 2 * late, -18), 10 - 10 * out)
    for s, k in (('l', 1), ('r', -1)):
        foot(a, s, np.stack(np.broadcast_arrays(.085 * k, -.255, .455 + 0 * a.t), -1), 40)
    a.notes.update(down=dict(l=[0, 0], r=[0, 0]))      # on the seat, not on the floor
    return soften(a)


# ---------------------------------------------------------------- once

def accept():
    """Four hands. The upper two take it, the shy two come up from below, and both antennae read it."""
    a = Act(RIG, 1.8)
    go = a.keys((0, 0), (.14, -.16), (.42, 1), (.62, 1), (1.05, -.12), (1.5, 0))
    pull = a.keys((0, 0), (.6, 0), (1.05, 1), (1.4, .85), (1.8, 0))
    under = a.keys((0, 0), (.22, -.1), (.55, 1), (.66, 1), (1.1, -.05), (1.5, 0))
    a.move('hips', (0, -.045 * go + .01 * pull, -.040 - .012 * np.abs(go)))
    a.turn('hips', nod(3 * go))
    a.turn('chest', mul(nod(-1.5 + 9 * go + 3 * pull), lean(1.5 * pull)))
    a.turn('neck', nod(-3 + 2 * go + 6 * pull))
    a.turn('head', mul(nod(-6 + 4 * go + 15 * pull), lean(6 * pull), twist(-3 * pull)))
    tail(a, 3 - 8 * go + 3 * pull, 0, .06)
    flare(a, 8 * pull)
    hands(a, 'arm', (-.045 * go - .05 * pull, .235 * go - .03 * pull, .050 * go + .01 * pull), (-.050 * go - .05 * pull, .225 * go - .03 * pull, .045 * go), -14 * go + 10 * pull)
    hands(a, 'mid', (-.01 * under + .01 * pull, .215 * under - .01 * pull, .045 * under + .03 * pull), (-.01 * under + .01 * pull, .205 * under - .01 * pull, .04 * under + .03 * pull), -10 * under)
    wings(a, WL + 8 * go + 14 * pull, WR + 12 * go + 12 * pull, 3 * go)
    feelers(a, (AL[0] + 12 * go + 56 * pull, AL[1] - 8 * pull), (AR[0] - 8 * go + 26 * pull, AR[1] + 3 * pull), 14 * pull)
    stand(a, .02 * np.clip(go, 0, 1))
    a.mark('touch', .5)
    return once(soften(a, (5.0, 2.8)), 3, 12)


def happy():
    """Two small hops round to where the player is, hands together, and a shiver that begins at the
    roots of the wings and runs out to the tips. The rules send a served customer off after 1.15 s,
    so everything that matters has happened by then."""
    a = Act(RIG, 2.4)
    joy = a.keys((0, 0), (.10, -.15), (.34, .95), (.5, 1), (1.45, 1), (2.0, .15), (2.4, 0))
    shake = a.keys((0, 0), (.16, 0), (.42, 1), (1.15, .9), (1.6, .25), (1.9, 0))
    round_ = a.keys((0, 0), (.09, 0), (.24, .5), (.29, .5), (.45, 1.05), (.53, 1), (1.5, 1), (1.74, 0), (2.4, 0))
    air = lambda at, half, high: high * np.clip(1 - ((a.t - at) / half) ** 2, 0, 1)
    b = lambda late: np.sin(math.tau * 6.2 * (a.t - late))
    a.move('hips', (0, 0, -.040 - .035 * a.keys((0, 0), (.08, 1), (.17, 0), (.27, .8), (.36, 0), (.5, .5), (.65, 0)) + .030 * joy + .004 * shake * b(0) + air(.17, .075, .050) + air(.37, .085, .060) + air(1.62, .11, .035)))
    a.turn('hips', twist(TO_US * round_))
    a.turn('chest', mul(twist(7 * round_), nod(-1.5 - 6 * joy)))
    a.turn('neck', nod(-3 - 3 * joy))
    a.turn('head', mul(twist(-6 * round_), nod(-6 - 7 * joy), lean(9 * a.keys((0, 0), (.4, 0), (.7, 1), (1.05, -.8), (1.4, .4), (1.9, 0)))))
    tail(a, 3 + 9 * joy + 3 * shake * b(.1), 6 * a.keys((0, 0), (.3, 1), (.6, -1), (.9, .7), (1.2, -.5), (1.6, 0)), .05)
    flare(a, 16 * joy + 5 * shake * b(.05))
    hands(a, 'arm', (-.088 * joy, -.030 * joy, .115 * joy + .004 * shake * b(.03)), None, -10 * joy)
    hands(a, 'mid', (.0, .010 * joy, .035 * joy), None, -8 * joy)
    base_l = a.keys((0, WL), (.1, WL + 8), (.4, 3), (1.3, 4), (1.75, 2), (2.4, WL))
    base_r = a.keys((0, WR), (.1, WR + 6), (.4, 3), (1.3, 4), (1.75, 12), (2.4, WR))
    wings(a, base_l, base_r, 9 * joy)
    shiver(a, shake)
    # Its head is up, so both must come forward or they point away from an eye that looks up from the floor.
    perk = 3 * shake * b(.12)
    feelers(a, (AL[0] + 64 * joy + perk, AL[1] + 3 * joy), (AR[0] + 34 * joy - perk, AR[1] + 34 * joy), -30 * joy)
    stand(a, .040 * np.clip(joy, 0, 1), air(.18, .075, .048) + air(.38, .085, .056) + air(1.64, .11, .035), air(.16, .075, .048) + air(.36, .085, .056) + air(1.60, .11, .035), TO_US * round_)
    return once(soften(a, (6.0, 3.0)), 3, 12)


def upset():
    """Too bright. It pulls both antennae down over its eyes like the brim of a hat and holds them
    there; the wings close behind it. Then it lifts one, to see whether the light is still on."""
    a = Act(RIG, 2.8)
    hide = a.keys((0, 0), (.12, -.1), (.42, 1), (1.75, .94), (2.2, .35), (2.8, 0))
    peek = a.keys((0, 0), (1.15, 0), (1.45, 1), (1.75, .15), (2.0, .3), (2.8, 0))
    shake = a.keys((0, 0), (.35, 0), (.55, 1), (.95, .5), (1.3, 0))
    b = np.sin(math.tau * 5.5 * a.t)
    a.move('hips', (.004 * shake * b, .035 * hide, -.040 - .070 * hide))
    a.turn('hips', nod(5 * hide))
    a.turn('chest', mul(nod(-1.5 + 13 * hide), twist(1.6 * shake * b)))
    a.turn('neck', nod(-3 + 8 * hide - 5 * peek))
    a.turn('head', mul(nod(-6 + 13 * hide - 10 * peek), lean(-6 * hide + 9 * peek), twist(9 * peek)))
    tail(a, 3 - 20 * hide, 0, .05)
    flare(a, 11 * hide)
    up = hide - .72 * peek
    feelers(a, (AL[0] * (1 - hide), AL[1] * (1 - hide) + 12 * peek), (AR[0] * (1 - hide), AR[1] * (1 - hide)), 60 * hide - 40 * peek, show=(-40 * up, -40 * hide), fold=(104 * up, 104 * hide))
    # The upper hands hold them down. The shy pair goes under the chin.
    R, T = a.carried('chest')
    for s, k in (('l', 1), ('r', -1)):
        w = np.clip(hide, 0, 1)[:, None]
        at = a.where(f'ant_{s}_3') * .6 + a.where(f'ant_{s}_4') * .4 + V(.045 * k, .015, -.085)
        a.reach(f'arm_{s}_1', f'arm_{s}_2', (R @ rest(f'arm_{s}_3') + T) * (1 - w) + at * w, pole=V(k, -.2, -.55))
        R2, _ = a.carried(f'arm_{s}_2')
        away = np.einsum('fab,b->fa', R2, RIG.tail[RIG.i[f'arm_{s}_3']] - rest(f'arm_{s}_3'))
        a.aim(f'arm_{s}_3', away * (1 - w) + V(-.45 * k, -.10, .85) * .13 * w)
    hands(a, 'mid', (-.03 * hide, -.01 * hide, .165 * hide), None, 15 * hide)
    wings(a, WL + 33 * hide - 6 * peek + 2.2 * shake * b, WR + 6 * hide - 4 * peek + 2.2 * shake * b, -13 * hide)
    stand(a)
    return once(soften(a, (7.0, 4.0)), 3, 12)


def startle():
    """A hop and half a turn to its left, where the player is when it stands at the counter; by the
    time it lands all four eyes are open. Then it is embarrassed, and hops back."""
    a = Act(RIG, 1.9)
    snap = a.keys((0, 0), (.067, -.22), (.2, 1.08), (.3, .97), (1.12, 1), (1.7, 0), (1.9, 0))
    jolt = a.keys((0, 0), (.067, .3), (.167, -1), (.4, -.75), (1.05, -.3), (1.6, 0))
    hop = a.keys((0, 0), (.067, -.05), (.2, 1.06), (.3, 1), (1.2, 1), (1.4, 0), (1.9, 0))
    air = lambda at, half, high: high * np.clip(1 - ((a.t - at) / half) ** 2, 0, 1)
    b = np.sin(math.tau * 6.5 * a.t) * a.keys((0, 0), (.2, 0), (.3, 1), (.95, .5), (1.15, 0))
    a.move('hips', (0, -.030 * jolt, -.040 - .030 * np.clip(-jolt, 0, 1) + air(.14, .08, .075) + air(1.3, .11, .045)))
    a.turn('hips', mul(twist(TO_US * hop), nod(4 * jolt)))
    a.turn('chest', mul(twist(9 * hop), nod(-1.5 + 8 * jolt)))
    a.turn('neck', nod(-3 + 3 * jolt))
    a.turn('head', mul(twist(-13 * hop), nod(-6 - 5 * jolt), lean(5 * a.keys((0, 0), (.5, 0), (.9, 1), (1.7, 0)))))
    tail(a, 3 + 16 * np.clip(snap, 0, 1.2), 0, .04)
    flare(a, 24 * snap)
    hands(a, 'arm', (.115 * snap, .02 * snap, .155 * snap), (.105 * snap, .03 * snap, .175 * snap), -34 * snap, carry=False)
    hands(a, 'mid', (.07 * snap, .03 * snap, .06 * snap), None, -20 * snap)
    wings(a, WL - (WL + 12) * snap + 1.3 * b, WR - (WR + 12) * snap + 1.3 * b, 14 * snap, None, 1.1, (6.5, 4.4))
    whip = a.keys((0, 0), (.067, 0), (.2, 1), (.5, -.3), (1.7, 0))
    feelers(a, (AL[0] - 26 * whip, AL[1] + 9 * snap), (AR[0] - 58 * whip, AR[1] + 18 * snap))
    stand(a, .03 * np.clip(snap, 0, 1), air(.14, .08, .070) + air(1.33, .11, .042), air(.13, .08, .070) + air(1.29, .11, .042), TO_US * hop)
    a.mark('sound:land', .2)
    return once(soften(a, (6.0, 3.0)), 2, 12)


def own():
    """Pulls an antenna down through a careful hand, lets it go, and then there is the light."""
    a = Act(RIG, 6.2)
    bow = a.keys((0, 0), (.45, 1), (2.2, 1), (2.42, 0), (6.2, 0))              # the left antenna is held
    lit = a.keys((0, 0), (2.7, 0), (3.6, .8), (4.7, 1), (5.15, .95), (5.45, -.08), (6.2, 0))
    comb = a.keys((0, .1), (.5, .16), (1.25, .92), (1.4, .92), (1.62, .3), (2.2, 1.0), (6.2, 1.0))
    slow = a.follow(lit, 1.6, .8)
    a.move('hips', (.022 * lit - .008 * bow, -.050 * lit, -.040 + .016 * lit))
    a.turn('hips', mul(twist(9 * lit), lean(-2 * lit), nod(3 * lit)))
    a.turn('chest', mul(twist(8 * lit - 2 * bow), nod(-1.5 + 3 * bow - 3 * lit), lean(-3 * bow - 3 * lit)))
    a.turn('neck', mul(nod(-3 + 5 * bow - 7 * slow), twist(5 * lit)))
    a.turn('head', mul(twist(8 * bow + 13 * lit), nod(-6 + 14 * bow - 15 * lit), lean(-13 * bow + 6 * lit)))
    tail(a, 3 + 8 * lit, -5 * lit, .08)
    flare(a, 8 * lit)
    feelers(a, (AL[0] + 99 * bow + 14 * lit, AL[1] - 19 * bow + 13 * lit), (AR[0] - 36 * bow + 24 * lit, AR[1] + 10 * bow + 14 * lit), 34 * bow)
    # The hand follows the antenna it is cleaning.
    line = [a.where(f'ant_l_{i}') for i in range(1, 6)] + [a.where('ant_l_5', RIG.tail[RIG.i['ant_l_5']])]
    line = np.stack(line, 1)
    k = np.clip(comb, 0, 1) * 5
    i = np.clip(k.astype(int), 0, 4)
    f = np.arange(a.frames)
    on = line[f, i] * (1 - (k - i))[:, None] + line[f, i + 1] * (k - i)[:, None]
    R, T = a.carried('chest')
    home = R @ rest('arm_l_3') + T
    grab = np.clip(a.keys((0, 0), (.14, .05), (.5, 1), (2.2, 1), (2.75, 0), (6.2, 0)), 0, 1)[:, None]
    lift = np.stack([.02 * lit, -.10 * lit, .10 * lit], -1)
    a.reach('arm_l_1', 'arm_l_2', home * (1 - grab) + (on + V(.055, -.02, -.105)) * grab + lift, pole=V(1, .1, -.7))
    R2, _ = a.carried('arm_l_2')
    a.aim('arm_l_3', np.einsum('fab,b->fa', R2, RIG.tail[RIG.i['arm_l_3']] - rest('arm_l_3')) * (1 - grab) + V(-.45, .1, .9) * .1 * grab)
    a.reach('arm_r_1', 'arm_r_2', R @ rest('arm_r_3') + T + np.stack([-.01 * lit, -.03 * bow - .13 * lit, .05 * bow + .12 * lit], -1))
    a.turn('arm_r_3', nod(-14 * lit))
    a.move('hold', (0, -.11 * lit, .11 * lit))
    hands(a, 'mid', (0, .01 * lit, .02 * lit), None, 0)
    wings(a, WL + 4 * bow + 7 * slow, WR - 5 * bow + 15 * slow, 2 * slow, 2 * slow)
    stand(a, .030 * np.clip(lit, 0, 1))
    a.mark('touch', .5).mark('release', 2.2)
    return once(soften(a, (5.0, 2.4)), 4, 14)


def flutter():
    """3.6 seconds, as long as its scene in the shop. The game carries it up to the tube by 1.2 and
    down from 2.8. Up there it forgets everything, legs included, until the tube goes out."""
    a = Act(RIG, 3.6)
    air = np.clip(a.keys((0, 0), (.16, 0), (.42, 1), (3.15, 1), (3.5, 0), (3.6, 0)), 0, 1)
    crouch = a.keys((0, 0), (.14, 1), (.3, -.3), (.5, 0), (3.3, 0), (3.47, .9), (3.6, .25))
    want = a.keys((0, 0), (.5, .4), (1.1, 1), (1.24, 1), (1.42, -.35), (1.8, -.1), (2.4, .1), (2.9, 0), (3.6, 0))
    beat_hz = 3.75
    ph = math.tau * beat_hz * (a.t - .20)
    amp = a.keys((0, 0), (.12, 0), (.32, 1.1), (1.0, .95), (1.2, .6), (1.36, .25), (1.55, 1.15), (1.9, .85), (2.8, .8), (3.3, 1.0), (3.5, .1), (3.6, 0))
    s, c = np.sin(ph), np.cos(ph)
    a.move('hips', (.02 * air * np.sin(a.t * 2.1), 0, -.040 - .075 * crouch + .022 * amp * air * np.sin(ph - 1.9)))
    a.turn('hips', mul(nod(8 * air - 5 * want), twist(5 * air * np.sin(a.t * 1.7))))
    a.turn('chest', nod(-1.5 + 7 * crouch - 9 * want))
    a.turn('neck', nod(-3 - 7 * want))
    a.turn('head', mul(nod(-6 + 6 * crouch - 16 * want + 12 * np.clip(-want, 0, 1)), lean(6 * air * np.sin(a.t * 2.6 + 1))))
    tail(a, 3 + 14 * air + 7 * amp * air * np.sin(ph - 2.4), 6 * air * np.sin(a.t * 2.4), .05)
    flare(a, 10 * air + 6 * amp * s)
    hands(a, 'arm', (.03 * air, .07 * np.clip(want, 0, 1), .30 * np.clip(want, 0, 1) + .05 * air), (.03 * air, .05 * np.clip(want, 0, 1), .22 * np.clip(want, 0, 1) + .04 * air), -30 * np.clip(want, 0, 1))
    hands(a, 'mid', (.02 * air, .03 * air, .04 * air), None, -6 * air)
    # Down stroke: forward and flat. Up stroke: back, folded, leading edge first.
    wings(a, WL * (1 - air) + air * 14 + 40 * amp * c, WR * (1 - air) + air * 14 + 40 * amp * c, air * 10 + 24 * amp * np.cos(ph - .5), None, 1.0, (8.0, 5.2))
    for side_, f in (('l', lambda q: q), ('r', flipped)):
        span = unit(RIG.tail[RIG.i['fore_l_3']] - rest('fore_l_1'))
        a.turn(f'fore_{side_}_1', f(turn(span, -13 * amp * s)))
        a.turn(f'hind_{side_}_1', f(turn(span, -9 * amp * np.sin(ph - .4))))
    feelers(a, (AL[0] - 6 * air - 8 * want, AL[1] + 4 * air), (AR[0] - 36 * air - 8 * want, AR[1] + 14 * air), -8 * air)
    # Feet: on the floor, then not, then on the floor.
    stand(a, .05 * np.clip(-crouch, 0, 1))
    held = {n: a.pose[n].copy() for n in a.pose if n.startswith('leg')}
    for side_, k, l in (('l', 1, 0), ('r', -1, .7)):
        kick = np.sin(ph * .5 + l) * 4 + np.sin(a.t * 3.1 + l * 2) * 5
        loose = dict(zip((1, 2, 3), (mul(nod(-16 + kick), lean(-5 * k)), nod(34 + 8 * np.sin(a.t * 2.7 + l * 3)), nod(np.full(a.frames, 34.)))))
        for i, q in loose.items():
            n = f'leg_{side_}_{i}'
            p = held[n]
            q = np.where((p * q).sum(-1, keepdims=True) < 0, -q, q)
            a.pose[n] = unit(p * (1 - air[:, None]) + q * air[:, None])
    a.mark('release', .3).mark('touch', 1.2).mark('sound:land', 3.45)
    return once(soften(a, (4.5, 2.4), (2.6, 1.6)), 2, 5)


def feed():
    """Only ever once to the same person. 6.4 seconds, for native/view/kills/moth.gd, which puts the clerk
    within its four hands. It rears up, folds everything it has round them, drinks, and opens again."""
    a = Act(RIG, 6.4)
    up = a.keys((0, 0), (.1, -.2), (.42, 1), (.62, 1), (.95, 0), (3.95, 0), (4.3, 1), (5.2, .7), (6.4, .4))       # reared up
    shut = np.clip(a.keys((0, 0), (.58, 0), (.95, 1.04), (1.1, 1), (3.85, 1), (4.12, -.1), (4.5, 0), (6.4, 0)), -.1, 1.1)
    sip = np.clip(a.keys((0, 0), (1.15, 0), (1.45, 1), (3.75, 1), (4.0, .5), (5.0, 0), (6.4, 0)), 0, 1)
    gulp = sip * np.sin(math.tau * 1.9 * (a.t - 1.2))
    full = a.keys((0, 0), (1.5, 0), (3.8, 1), (6.4, 1))
    b = np.sin(math.tau * 6.2 * a.t) * a.keys((0, 0), (4.3, 0), (4.5, 1), (5.4, .5), (6.0, 0))
    a.move('hips', (0, -.05 * shut + .05 * up, -.040 + .055 * up - .020 * shut + .008 * gulp))
    a.turn('hips', nod(-7 * up + 6 * shut))
    a.turn('chest', nod(-1.5 - 9 * up + 11 * shut + 2.2 * gulp))
    a.turn('neck', nod(-3 - 8 * up + 15 * sip + 3 * gulp))
    a.turn('head', mul(nod(-6 - 9 * up + 21 * sip + 4 * gulp), lean(9 * np.sin(a.t * 2.1) * np.clip(1 - sip - up, 0, 1))))
    tail(a, 3 + 20 * up - 20 * sip - 5 * gulp + 9 * full, 3 * b, .05)
    flare(a, 26 * up + 12 * sip + 6 * gulp)
    hands(a, 'arm', (.13 * up - .055 * shut, .03 * up + .02 * shut, .20 * up + .07 * shut), (.12 * up - .050 * shut, .04 * up + .01 * shut, .17 * up + .05 * shut), -34 * up + 24 * shut, carry=False)
    hands(a, 'mid', (.10 * up + .05 * shut, .02 * up, .07 * up - .05 * shut), None, -20 * up + 16 * shut)
    wings(a, WL - (WL + 16) * up - (WL + 84) * shut + 1.5 * gulp + 1.6 * b, WR - (WR + 16) * up - (WR + 84) * shut + 1.5 * gulp - 1.6 * b, 16 * up - 7 * shut, None, 1.0, (6.5, 4.4))
    for i, k in enumerate((.95, .8, .62)):
        a.turn(f'tongue_{i + 1}', nod((-46 * k - 5 * gulp) * sip))
    feelers(a, (AL[0] - 20 * up + 30 * sip + 6 * gulp, AL[1] + 9 * up), (AR[0] - 36 * up + 24 * sip - 6 * gulp, AR[1] + 16 * up), 20 * sip)
    stand(a, .05 * np.clip(up, 0, 1))
    a.mark('release', .6).mark('touch', .95)
    a.notes.update(ends='open')
    return soften(a, (5.0, 2.8), (3.0, 1.9))


ACTIONS = dict(idle=idle, walk=walk, wait=wait, talk=talk, sit=sit, accept=accept, happy=happy, upset=upset, startle=startle, own=own, flutter=flutter, feed=feed)
