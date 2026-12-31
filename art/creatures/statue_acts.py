"""How the Statue does not move. It stands in a pose. You look away, or you blink, and it stands in
another. What gives it away is the watch on its hand, which is still swinging. Only when it has to go
somewhere does it move, the way you walk a fridge: corner, corner, corner."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
import gait as G  # noqa: E402
from flesh import V, soft, unit  # noqa: E402
from motion import Act, lean, mul, nod, turn, twist  # noqa: E402

RIG = None                              # given by statue.py
STEP = .62
LEFT, RIGHT = V(.366, .100, 1.800), V(-.115, -.330, 1.120)          # its wrists as it was made

# chest and head: (nod, lean to its right, turn to its left). Wrists: where they are.
POSES = dict(
    still=dict(chest=(0, 0, 0), head=(9, 5, 36)),
    turned=dict(chest=(-1, 1, 9), head=(1, -4, 66), l=(.40, .05, 1.70), r=(-.17, -.36, 1.06)),
    think=dict(chest=(6, 0, 4), head=(15, 7, 26), l=(.36, .02, .90), r=(-.045, -.185, 1.425), palm=-46),
    light=dict(chest=(-7, -2, 6), head=(-24, 4, 30), l=(.315, .02, 1.915), r=(-.46, -.24, 1.36), palm=-30),
    watch=dict(chest=(3, 1, -4), head=(27, 4, -13), l=(.40, .10, 1.62), r=(-.075, -.325, 1.235), palm=-12),
    throw=dict(chest=(20, 9, -36), head=(4, -6, 70), l=(.22, -.40, 1.05), r=(-.42, .33, 1.44), palm=30),
    greet=dict(chest=(-2, -4, 14), head=(3, 9, 50), l=(.44, -.12, 1.80), r=(-.10, -.20, 1.17), palm=-10),
    hide=dict(chest=(9, 3, 5), head=(21, 6, 14), l=(.015, -.205, 1.655), r=(-.150, -.150, 1.50), palm=-60),
    dread=dict(chest=(-9, 5, 12), head=(-6, 12, 42), l=(.215, -.200, 1.825), r=(-.115, -.260, 1.735), palm=-84),
    take=dict(chest=(9, 0, 0), head=(25, 2, 6), l=(.40, .14, 1.64), r=(-.10, -.425, .985), palm=-6),
    took=dict(chest=(3, 0, 5), head=(22, 5, 20), l=(.40, .12, 1.70), r=(-.045, -.265, 1.23), palm=-28),
    ask=dict(chest=(2, -1, 10), head=(-2, -5, 56), l=(.42, .06, 1.62), r=(-.17, -.455, 1.17), palm=-10),
    tell=dict(chest=(0, 4, 12), head=(-7, 8, 50), l=(.415, -.02, 1.83), r=(-.33, -.34, 1.30), palm=-24),
    say=dict(chest=(7, -2, 14), head=(10, 3, 58), l=(.33, -.20, 1.58), r=(-.09, -.29, 1.20), palm=-20),
    back=dict(chest=(-11, 2, 10), head=(-4, 3, 48), l=(.26, -.16, 1.78), r=(-.21, -.33, 1.46), palm=-74),
    pushed=dict(chest=(11, 2, 0), head=(12, 2, 14), l=(.215, -.305, 1.290), r=(-.10, -.435, 1.02), palm=10),
)


def stand(name):
    """One pose, as turns of bones."""
    if name not in stand.kept:
        p = POSES[name]
        a = Act(RIG, 1 / 30, loop=True)
        three = lambda q, k: mul(nod(q[0] * k), lean(q[1] * k), twist(q[2] * k))
        a.turn('chest', three(p['chest'], 1))
        a.turn('neck', three(p['head'], .40))
        a.turn('head', three(p['head'], .60))
        for s, rest in (('l', LEFT), ('r', RIGHT)):
            at = V(*p.get(s, rest))
            if s in p:
                a.reach(f'arm_{s}_1', f'arm_{s}_2', at, V(1 if s == 'l' else -1, .75, -.5))
        a.turn('arm_r_3', nod(p.get('palm', 0)))
        stand.kept[name] = {b: q[0] for b, q in a.pose.items()}
    return stand.kept[name]


stand.kept = {}


def poses(a, *when):
    """(second, pose): it is in one, and then it is in the next, and nobody has seen it."""
    who = np.zeros(a.frames, int)
    names = [n for _, n in when]
    for i, (at, _) in enumerate(when):
        who = np.where(a.t >= at - 1e-6, i, who)
    for b in sorted({b for n in names for b in stand(n)}):
        q = np.array([stand(n).get(b, V(1, 0, 0, 0)) for n in names])[who]
        a.turn(b, q)
    return a


def done(a, swing=True):
    """The watch hangs, whoever holds it. After a change it swings for a while."""
    R, _ = a.carried('arm_r_3')
    G.dangle(a, ['watch'], 1.15, .035, 1.0, .0)
    return a.tidy()


# ---------------------------------------------------------------- over and over

def idle():
    return done(poses(Act(RIG, 16, loop=True), (0, 'still'), (5.0, 'turned'), (10.5, 'watch'), (13.4, 'still')))


def wait():
    """Holds it for hours. We have not got hours."""
    return done(poses(Act(RIG, 18, loop=True), (0, 'still'), (3.6, 'think'), (8.8, 'turned'), (11.6, 'greet'), (15.4, 'still')))


def talk():
    """No lips. A pose for every sentence."""
    return done(poses(Act(RIG, 6, loop=True), (0, 'ask'), (1.6, 'tell'), (3.0, 'say'), (4.5, 'turned')))


def sit():
    """It stands."""
    return done(poses(Act(RIG, 16, loop=True), (0, 'still'), (6.0, 'think'), (12.0, 'turned')))


def fridge(a, n, far, lift=.050, tip=8.5, swing=11.5, down=.46):
    """The plinth: corner, corner. n: steps in the loop. far: from one to the next."""
    u = n * a.t / a.T
    k, p = np.floor(u).astype(int), u % 1
    side = np.where(k % 2 == 0, 1.0, -1.0)                                       # it has just come down on its left, or its right
    sw = np.clip((p - down) / (1 - down), 0, 1)
    e = soft(sw)
    up = np.sin(math.pi * np.clip(sw * 1.06, 0, 1)) ** .8
    thud = np.exp(-p * 16) * np.cos(p * 46)
    y = far * down / 2 - np.where(p < down, far * p, far * down * (1 - e))         # stands still on the moving floor, then goes
    yaw = side * swing * (1 - 2 * e)
    ln = side * tip * up - side * 1.3 * thud * (p < down)
    # It tips over the corner that stays: a lean alone would drive that corner into the floor.
    a.turn('hips', mul(nod(2.2 * up - .8 * thud), lean(ln), twist(yaw)))
    a.move('hips', G.full(a, side * .36 * (1 - np.cos(np.radians(ln))) * 0, -y, .36 * np.abs(np.sin(np.radians(ln))) + lift * .35 * up))
    return a


def walk():
    a = Act(RIG, 2.16, loop=True)
    poses(a, (0, 'still'))
    fridge(a, 4, STEP)
    a.notes.update(stride=4 * STEP, down=dict(l=[0, 0], r=[0, 0]))
    a.mark('step_l', [0, 1.08]).mark('step_r', [.54, 1.62])
    return done(a)


def mop():
    """Thorough. All of it goes round with the mop, and none of it bends."""
    a = Act(RIG, 2.0, loop=True)
    poses(a, (0, 'pushed'))
    s = a.wave(1)
    hard = np.sign(s) * np.abs(s) ** .6
    a.turn('hips', mul(lean(-2.4 * a.wave(1, .22)), twist(13 * hard)))
    a.move('hips', G.full(a, .05 * hard, -.02 * a.wave(2, .1), .36 * np.abs(np.sin(np.radians(2.4 * a.wave(1, .22))))))
    return done(a)


# ---------------------------------------------------------------- once

def once(T, *when):
    a = Act(RIG, T)
    return poses(a, (0, 'still'), *when, (T - .10, 'still'))


def accept():
    return done(once(2.0, (.42, 'take'), (1.05, 'took'))).mark('touch', .5)


def happy():
    """It trembles. That is a great deal, for marble."""
    a = once(2.6, (.12, 'light'))
    k = np.clip(np.minimum((a.t - .2) / .2, (2.3 - a.t) / .5), 0, 1)
    f = np.sin(12 * a.t) * k
    a.turn('hips', mul(lean(1.5 * f), twist(2.6 * np.sin(12 * a.t + 1) * k)))
    a.move('hips', G.full(a, 0, 0, .36 * np.abs(np.sin(np.radians(1.5 * f)))))
    return done(a)


def upset():
    return done(once(3.2, (.20, 'hide')))


def startle():
    a = once(1.9, (.06, 'back'))
    r = np.exp(-a.t * 5) * np.sin(a.t * 26) * (a.t > .06)                        # the plinth rocks and comes to rest
    a.turn('hips', nod(-2.6 * r))
    a.move('hips', G.full(a, 0, 0, .36 * np.abs(np.sin(np.radians(2.6 * r)))))
    return done(a)


def own():
    """What it does when it thinks nobody is looking."""
    return done(once(9.0, (.8, 'throw'), (3.0, 'light'), (5.2, 'think'), (7.2, 'watch')))


def freeze():
    """It heard VINEGAR. Now it is a statue."""
    return done(once(15.0, (.10, 'dread')))


ACTIONS = dict(idle=idle, walk=walk, wait=wait, talk=talk, sit=sit, mop=mop, accept=accept, happy=happy, upset=upset, startle=startle, own=own, freeze=freeze)
