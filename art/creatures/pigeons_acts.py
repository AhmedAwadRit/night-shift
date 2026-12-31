"""How the pigeons move. Heads snap and then are still: that is the whole pigeon. Everybody has a clock
of their own, and now and then all of them agree by accident. The pile sways a little more the higher
you go, and whoever is on top opens a wing to stay there."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
import gait as G  # noqa: E402
from flesh import V, soft, unit  # noqa: E402
from motion import Act, lean, mul, nod, turn, twist  # noqa: E402

RIG = None                              # given by pigeons.py
STEP = .24
US = 58                                 # how far round to its left the clerk is
SMALL = .02
AWAY = {f'wing_{i}_{q}': (SMALL,) * 3 for i in range(7) for q in ('l1', 'l2', 'r1', 'r2')}


def place(i):
    from pigeons import PLACE, frame
    return PLACE[i][3], *frame(i)[1:]


def n_(a, x):
    return np.broadcast_to(np.asarray(x, float), a.frames)


def snaps(a, seed, wide=52, up=12, every=1.0):
    """Where a head looks: one of five ways, held, then another in two frames. Closes in a loop."""
    g = np.random.default_rng(seed)
    at, t = [], .15 + g.random() * .5
    while t < a.T - .2:
        at.append(t)
        t += every * g.choice((.28, .45, .8, 1.3, 1.9))
    val = [(g.choice((-1, -.55, 0, .4, .8)) * wide, g.choice((-.6, 0, 0, .5, 1)) * up) for _ in range(len(at) + 1)]
    if a.loop and at:
        val[-1] = val[0]
    y, p = np.full(a.frames, val[0][0], float), np.full(a.frames, val[0][1], float)
    for k, s in enumerate(at):
        e = np.clip((a.t - s) * 15, 0, 1)
        y, p = y + (val[k + 1][0] - val[k][0]) * e, p + (val[k + 1][1] - val[k][1]) * e
    return y, p


def one(a, i, by=(0, 0, 0), yaw=0, pitch=0, roll=0, squat=0, neck=0, look=(0, 0), wing=0, flap=0, tail=0, feet=None, fly=None, tuck=0):
    """One bird. by: moved (its own left, forward, up). pitch: bows. squat: down on its feet. neck: -1 drawn
    in, 1 stretched. look: head (to its left, up). wing: 0 folded, 1 open. flap: degrees up, inner and
    outer. feet: where they go, (left foot, right foot) as (forward, up) along the way everybody walks."""
    deg, R, s = place(i)
    b = f'bird_{i}'
    yaw, pitch, roll, squat, neck, wing = (n_(a, x) for x in (yaw, pitch, roll, squat, neck, wing))
    X, Y = V(1, 0, 0) @ R.T, V(0, 1, 0) @ R.T
    if fly is None:
        a.turn(b, mul(twist(yaw), turn(X, pitch), turn(Y, roll)))
        a.move(b, G.full(a, by[0], -n_(a, by[1]), n_(a, by[2]) - squat) @ R.T)
    else:
        a.put(b, *fly)
    nk = unit(V(0, -.088, .117)) @ R.T
    a.move(f'neck_{i}', nk * (neck * .050 * s)[:, None])
    y, p = n_(a, look[0]), n_(a, look[1])
    a.turn(f'neck_{i}', mul(twist(.3 * y), turn(X, -.55 * pitch - .25 * p - 10 * neck)))
    a.turn(f'head_{i}', mul(twist(.7 * y), turn(X, -.45 * pitch - .75 * p + 10 * neck)))
    a.turn(f'tail_{i}', turn(X, n_(a, tail) - .3 * pitch))
    for k, q in enumerate('lr'):
        m = f'stand_{i}_{q}'
        if feet is None:
            a.turn(m, mul(turn(Y, -roll), turn(X, -pitch + n_(a, tuck))))
            a.move(m, (0 * a.t, 0 * a.t, squat))
        else:
            f, u = feet[k]
            c, d = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
            f, u = n_(a, f), n_(a, u)
            a.turn(m, mul(turn(X, -pitch + 260 * u), twist(-.6 * yaw * 0)))
            a.move(m, np.stack([-f * d, -f * c, u + squat], -1))
        side = 1 if q == 'l' else -1
        in_, out_ = (n_(a, z) for z in (flap if isinstance(flap, tuple) else (flap, 0)))
        J = V(.185 * side, 0, 0) * s @ R.T
        q1, q2 = turn(Y, -side * in_), turn(Y, -side * (in_ + out_))
        rad = np.radians(in_)
        Jt = (np.stack([np.cos(rad) * .185 * side, 0 * rad, np.sin(rad) * .185], -1) * s @ R.T)
        w = np.maximum(wing, SMALL)
        a.turn(f'wing_{i}_{q}1', q1).size(f'wing_{i}_{q}1', (w, w, w))
        a.turn(f'wing_{i}_{q}2', q2).move(f'wing_{i}_{q}2', Jt * w[:, None] - J).size(f'wing_{i}_{q}2', (w, w, w))
    f = np.maximum(np.clip(1.25 - 2.5 * wing, 0, 1), SMALL)
    a.size(f'fold_{i}', (f, f, f))
    return a


def pile(a, amount=1.0, cycles=1):
    """Everybody stands on somebody who is not quite still."""
    for k, b in enumerate(('chest', 'neck', 'head')):
        a.turn(b, mul(lean(amount * (.9 + .5 * k) * a.wave(cycles, .10 * k)), nod(amount * .7 * a.wave(cycles * 2, .3 + .1 * k)), twist(amount * 1.6 * a.wave(cycles, .4 + .13 * k))))
    return a


def purse(a):
    a.loose([['purse']], 2.6, .10, .3)
    return a.tidy()


def to(i, deg):
    """How far a bird turns its head to look that many degrees to the left of where all of them face."""
    d = deg - place(i)[0]
    return float(np.clip((d + 180) % 360 - 180, -115, 115))


def ref():
    if not ref.kept:
        ref.kept.append(idle())
    return ref.kept[0]


ref.kept = []


# ---------------------------------------------------------------- over and over

def idle():
    a = Act(RIG, 8, loop=True)
    pile(a)
    for i in range(7):
        y, p = snaps(a, 11 + i * 7, every=1.1 if i != 6 else .8)
        br = a.wave(3 + i % 2, .21 * i)
        kw = dict(look=(y, p), neck=.10 * br, yaw=3 * a.wave(1, .13 * i), pitch=1.2 * br, squat=.004 * br + .004)
        if i == 3:                                               # asleep, and once it dreams
            tw = a.keys((0, 0), (5.0, 0), (5.1, 1), (5.3, 0), (5.45, .7), (5.6, 0))
            kw |= dict(look=(14, -8 + 12 * tw), neck=-.85 + .4 * tw, squat=.030 + .004 * br)
        if i == 6:                                               # on top: a wing out, to stay there
            w = a.keys((0, 0), (3.1, 0), (3.22, 1), (3.75, 1), (3.95, 0))
            kw |= dict(wing=w * .8, flap=(24 * w + 26 * np.sin(a.t * 27) * w, -10 * w), roll=5 * w, squat=.02 * w + .004, look=(np.where(np.abs(a.t - 6.4) < .8, to(6, US), y), p))
        if i == 1:                                               # shifts its feet: it has the weight
            u = a.keys((0, 0), (6.2, 0), (6.3, 1), (6.45, 0), (6.6, 1), (6.75, 0))
            kw |= dict(feet=((0, .025 * u * (a.t < 6.45)), (0, .025 * u * (a.t > 6.45))))
        one(a, i, **kw)
    return purse(a)


def walk():
    """Only the bottom two walk. Everybody's head does."""
    a = Act(RIG, 1.2, loop=True)
    n, far = 4, 2.24 / 4
    u = n * a.t / a.T
    a.turn('chest', mul(lean(2.6 * np.sin(math.tau * u)), nod(3.5)))
    a.turn('neck', mul(lean(1.6 * np.sin(math.tau * (u - .12))), nod(-1.5 + 1.2 * np.sin(math.tau * 2 * u))))
    a.turn('head', mul(lean(1.8 * np.sin(math.tau * (u - .22))), nod(-2 + 1.5 * np.sin(math.tau * 2 * (u - .1)))))

    def bob(ph):
        p = (u - ph) % 1                                         # held back while the body goes on, then thrown forward
        return np.where(p < .62, 1 - 2 * p / .62, -1 + 2 * soft((p - .62) / .38))
    for i in range(7):
        h = bob((0, .5, .10, .6, .2, .7, .32)[i])
        kw = dict(neck=.25 + .55 * h, pitch=2 + 3 * h, look=(0, -4 * h))
        if i < 2:
            def step(ph):
                p = (u - ph) % 1
                sw = np.clip((p - .5) / .5, 0, 1)
                return np.where(p < .5, far * .25 - far * .5 * p / .5, -far * .25 + far * .5 * soft(sw)), .055 * np.sin(math.pi * sw)
            o = (0, .5)[i] * .5
            kw |= dict(yaw=(-46, 8)[i], roll=5 * np.sin(math.tau * (u - o)), squat=.012 + .010 * np.cos(math.tau * 2 * (u - o)), feet=(step(o), step(o + .5)))
        else:
            kw |= dict(squat=.012 + .008 * np.cos(math.tau * 2 * (u - .1 * i)), roll=3 * np.sin(math.tau * (u - .1 * i)))
        if i == 4:
            kw |= dict(look=(-34, -4 * h))
        if i == 3:
            kw |= dict(neck=-.5 + .2 * h, look=(0, 6))
        one(a, i, **kw)
    a.notes.update(stride=2.24, down=dict(l=[0, 0], r=[0, 0]))
    a.mark('step_l', [round(1.2 * k / 4, 4) for k in range(4)]).mark('step_r', [round(1.2 * (k + .5) / 4, 4) for k in range(4)])
    return purse(a)


def wait():
    """One sees to its feathers. In the middle of it all seven look the same way, at nothing, and stop."""
    a = Act(RIG, 7, loop=True)
    pile(a)
    all_ = (a.t > 3.6) & (a.t < 4.9)
    for i in range(7):
        y, p = snaps(a, 50 + i * 5, every=.9)
        br = a.wave(3 + i % 2, .21 * i)
        d = .03 * i
        hit = np.clip((a.t - 3.6 - d) * 15, 0, 1) * np.clip((4.9 + d * 2 - a.t) * 15, 0, 1)
        y, p = y * (1 - hit) + to(i, US) * hit, p * (1 - hit) + 6 * hit
        kw = dict(look=(y, p), neck=.10 * br + .5 * hit, yaw=3 * a.wave(1, .13 * i), pitch=1.2 * br, squat=.004 * br + .004)
        if i == 4:
            pr = a.keys((0, 1), (.9, 1), (1.05, .4), (1.2, 1), (2.6, 1), (2.8, 0), (6.4, 0), (6.7, 1)) * (1 - hit)
            kw |= dict(look=(y * (1 - pr) + 150 * pr, p * (1 - pr) + (-34 + 9 * np.sin(a.t * 21)) * pr), neck=.10 * br - .3 * pr, wing=.0)
        if i == 3:
            kw |= dict(look=(14 * (1 - hit) + to(3, US) * hit, -8 * (1 - hit) + 6 * hit), neck=-.85 + 1.2 * hit, squat=.030 * (1 - hit))
        one(a, i, **kw)
    return purse(a)


def talk():
    """The one on top does the talking. The rest think about it."""
    a = Act(RIG, 3, loop=True)
    pile(a, .7)
    say = a.keys((0, 0), (.12, 1), (.30, 0), (.46, 1), (.62, .1), (.78, .9), (1.0, 0), (1.5, 0), (1.62, 1), (1.8, .1), (1.95, 1), (2.15, 0))
    for i in range(7):
        y, p = snaps(a, 90 + i * 3, every=.8)
        br = a.wave(2, .21 * i)
        kw = dict(look=(y * .5, 14 + .4 * p), neck=.15 + .1 * br, pitch=1.0 * br, squat=.004)
        if i == 6:
            kw = dict(look=(to(6, US) + 5 * a.wave(1), -10 * say + 4), neck=.55 - .6 * say, pitch=15 * say, squat=.012 * say, yaw=8 * a.wave(1), tail=-12 * say)
        if i in (2, 5):                                          # these two agree
            kw |= dict(look=(y * .4, 10 - 26 * np.clip(np.sin((a.t - .1 * i) * 13), 0, 1) * (np.abs(a.t - 1.25) < .45)))
        if i == 1:                                               # this one does not
            kw |= dict(look=(34 * np.sign(np.sin((a.t - 2.0) * 16)) * (np.abs(a.t - 2.4) < .40) + y * .4 * (np.abs(a.t - 2.4) >= .40), 8))
        if i == 3:
            kw |= dict(look=(14, -8), neck=-.85, squat=.03)
        one(a, i, **kw)
    return purse(a)


PERCH = [(.33, -.16, .445, 20), (-.32, -.15, .445, -12), (-.10, -.19, .445, 4), (.17, .16, .455, 150), (.12, -.17, .445, 46), (-.15, .15, .455, -30), (.02, .02, .790, 24)]


def sit():
    """Along the edge of the seat, as on a gutter. Two behind. One on them."""
    a = Act(RIG, 8, loop=True)
    for i in range(7):
        x, y, z, deg = PERCH[i]
        s = place(i)[2]
        t = math.radians(deg) + .05 * a.wave(1, .13 * i)
        ahead = np.stack([np.sin(t), -np.cos(t), .02 * a.wave(3, .2 * i)], -1)
        br = a.wave(3 + i % 2, .21 * i)
        at = np.stack([n_(a, x), n_(a, y), z + (.205 - .055 + (.05 if i == 6 else 0)) * s + .004 * br], -1)
        yy, p = snaps(a, 130 + i * 7, every=1.2)
        back = deg - place(i)[0]
        kw = dict(look=(yy, p), neck=-.25 + .10 * br, squat=.055 if i != 6 else 0)
        if i == 3:
            kw |= dict(look=(14, -8), neck=-.95)
        if i == 6:
            yy = np.where(np.abs(a.t - 5) < 1.2, float(np.clip(US - deg, -110, 110)), yy)
            kw |= dict(look=(yy, p))
        one(a, i, fly=(at, ahead), **kw)
    a.notes.update(down=dict(l=[0, 0], r=[0, 0]))
    return purse(a)


# ---------------------------------------------------------------- once

def accept():
    """All seven look at it. The one on top takes it, for everybody."""
    a = Act(RIG, 1.8)
    pile(a, .5)
    go = a.keys((0, 0), (.12, -.2), (.46, 1), (.60, 1), (1.05, .1), (1.6, 0))
    peck = np.clip(np.sin((a.t - 1.0) * 24), 0, 1) * (a.t > 1.0) * (a.t < 1.5)
    a.turn('head', nod(5 * go))
    for i in range(7):
        see = np.clip((a.t - .06 * i) * 15, 0, 1) * np.clip((1.45 - a.t) * 8, 0, 1)
        kw = dict(look=(to(i, 4) * see, (-22 if i > 3 else 12) * see), neck=.7 * see, squat=.004, pitch=(6 - 5 * peck) * see)
        if i == 6:
            kw = dict(look=(to(6, 0) * see, -16 * go), neck=.2 + .8 * go, pitch=34 * go - 6 * peck, squat=.02 * go, by=(0, .05 * go, 0), wing=.7 * np.clip(go, 0, 1), flap=(20 + 24 * np.sin(a.t * 30), -8), tail=-20 * go)
        one(a, i, **kw)
    return G.ends(purse(a), ref()).mark('touch', .5)


def happy():
    """Crumbs. Nobody hops at the same time as anybody else."""
    a = Act(RIG, 2.2)
    pile(a, 1.2, 2)
    big = a.keys((0, 0), (.15, 1), (1.7, 1), (2.1, 0))
    for i in range(7):
        ph = (0, .5, .25, .8, .62, .12, .37)[i]
        u = (a.t * 2.6 + ph) % 1
        hop = np.sin(math.pi * np.clip(u / .6, 0, 1)) * big
        beat = np.clip(big * (hop > .05) if i in (4, 6, 0) else 0 * a.t, 0, 1)
        one(a, i, by=(0, 0, .055 * hop), look=(28 * np.sign(np.sin(a.t * 7 + i * 2)) * big, 10 * hop), neck=.6 * hop, pitch=-6 * hop + 8 * big * (1 - hop), squat=.010 * (1 - hop) * big, wing=.85 * beat, flap=(10 + 42 * np.sin(a.t * 26 + i), -12), tail=10 * hop)
    return G.ends(purse(a), ref())


def upset():
    """Seven necks go in. All of them look away, and it is not the same away."""
    a = Act(RIG, 2.8)
    pile(a, .5)
    low = a.keys((0, 0), (.4, 1), (2.0, 1), (2.6, 0))
    peep = a.keys((0, 0), (1.3, 0), (1.38, 1), (1.7, 1), (1.78, 0))
    a.turn('neck', lean(-3 * low))
    a.turn('head', lean(-4 * low))
    for i in range(7):
        turn_ = (70, -80, -60, 14, -95, 75, -100)[i]
        see = np.clip((a.t - .10 - .05 * i) * 15, 0, 1) * np.clip((2.35 + .04 * i - a.t) * 12, 0, 1)
        one(a, i, look=((turn_ * (1 - peep * (i in (4, 6))) + to(i, US) * peep * (i in (4, 6))) * see, -12 * see), neck=-1.0 * low, pitch=9 * low, squat=.040 * low, tail=-14 * low)
    return G.ends(purse(a), ref())


def startle():
    """Fourteen wings, up, and held there until it turns out to be nothing."""
    a = Act(RIG, 1.8)
    j = a.keys((0, 0), (.07, 1), (.34, .8), (1.0, .4), (1.5, 0))
    for i in range(7):
        open_ = a.keys((0, 0), (.03 + .012 * i, 0), (.13 + .012 * i, 1), (.62 + .10 * i, 1), (.80 + .10 * i, 0))
        one(a, i, by=(0, 0, .05 * a.keys((0, 0), (.09, 1), (.24, 0))), look=((to(i, US) if i % 2 == 0 else 0) * np.clip(j * 2, 0, 1), 8 * j), neck=1.1 * j, pitch=-14 * j, squat=0, wing=open_, flap=(58 * open_ + 10 * np.sin(a.t * 40) * open_ * (a.t < .6), 14 * open_), tail=16 * j)
    pile(a, .6)
    return G.ends(purse(a), ref(), first=.06)


def own():
    """They vote. The one on top puts it to them; four are for, and are counted. One was asleep."""
    a = Act(RIG, 6.6)
    pile(a, .6)
    count = a.keys((0, 0), (.6, 1), (5.6, 1), (6.2, 0))
    order = {0: 1.6, 2: 2.3, 5: 3.0, 4: 3.7}
    y6 = 0 * a.t
    for at, who in ((.5, 0), (1.7, 0), (2.4, 2), (3.1, 5), (3.8, 4), (4.5, 1), (5.2, 6)):
        w = {0: 60, 2: -20, 5: -70, 4: 75, 1: -40, 6: to(6, US)}[who]
        y6 = y6 + (w - y6) * np.clip((a.t - at) * 15, 0, 1)
    for i in range(7):
        y, p = snaps(a, 170 + i * 3, every=1.0)
        kw = dict(look=(y * .5 * (1 - count) + (to(i, US) * .3) * count, 16 * count), neck=.3 * count, squat=.004)
        if i in order:
            t0 = order[i]
            w = a.keys((0, 0), (t0, 0), (t0 + .14, 1), (4.7, 1), (4.95, 0))
            kw |= dict(wing=.75 * w, flap=(66 * w, 10), pitch=-7 * w)
        if i == 6:
            nods = np.clip(np.sin((a.t - 1.9) * math.tau / .7), 0, 1) * (a.t > 1.9) * (a.t < 4.6)
            kw = dict(look=(y6, -18 * count - 18 * nods + 26 * (a.t > 5.2) * (a.t < 6.0)), neck=.5 * count, pitch=8 * count, squat=.004)
        if i == 3:
            up = np.clip((a.t - 5.0) * 12, 0, 1) * np.clip((6.1 - a.t) * 6, 0, 1)
            kw = dict(look=(14 * (1 - up) + 40 * up * np.sign(np.sin(a.t * 9)), -8 + 14 * up), neck=-.85 + 1.5 * up, squat=.030 * (1 - up), wing=.7 * up * (a.t > 5.25), flap=(66 * up, 8))
        if i == 1:
            kw |= dict(look=(np.where((a.t > 4.4) & (a.t < 5.0), 30 * np.sign(np.sin(a.t * 17)), y * .4), 10 * count))
        one(a, i, **kw)
    return G.ends(purse(a), ref())


def scatter():
    """BANG. Out in every direction, round the lamps, and back on to each other's backs."""
    a = Act(RIG, 6.4)
    from pigeons import MID, out
    t = a.t
    g = np.random.default_rng(3)
    for i in range(7):
        deg, R, s = place(i)
        home = out(i, MID)
        off = .10 + .035 * (6 - i)
        e = soft((t - off) / .50) * (1 - soft((t - (5.55 + .05 * i)) / .62))
        way = -1 if i == 3 else 1
        ph = math.radians(-90 + deg) + 0.0
        w = way * (2.05 + .10 * i)
        r = 1.35 + .16 * i + .28 * np.sin(1.3 * t + i)
        T = np.maximum(t - off, 0)
        ang = ph + w * T
        orbit = np.stack([r * np.cos(ang), r * np.sin(ang), 1.25 + .13 * i + .22 * np.sin(1.9 * t + i * 1.7) + .25 * np.exp(-T * 2)], -1)
        at = home * (1 - e[:, None]) + orbit * e[:, None] + V(0, 0, 1) * (.30 * np.sin(math.pi * np.clip(e, 0, 1)) * (t < 2))[:, None]
        v = np.gradient(at, axis=0) * 30
        sp = np.linalg.norm(v * (1, 1, 0), axis=1)
        k = soft(sp / 1.2)[:, None] * soft(e * 3)[:, None]
        rest = V(0, -1, 0) @ R.T
        flat = unit(v * (1, 1, .55) + rest * 1e-3)
        ahead = unit(rest * (1 - k) + flat * k + V(0, 0, 1) * (.55 * np.sin(math.pi * soft((t - 5.5) / .9)))[:, None])
        side = np.cross(flat, (0, 0, 1))
        up = unit(V(0, 0, 1) - side * (way * .55 * k))
        beat = math.tau * (4 * t + g.random())
        wide = np.clip(e * 6, 0, 1) * np.clip((6.32 - t) * 7, 0, 1)
        glide = .35 + .65 * (np.sin(1.1 * t + i * 2.1) > -.4)
        strong = np.where((t < 1.2) | (t > 5.3), 1.25, glide)
        look = 20 * np.sign(np.sin(3.1 * t + i * 2)) * e
        one(a, i, fly=(at, ahead, up), look=(look, 0), neck=.5 * e, wing=wide, flap=((14 + 46 * np.sin(beat)) * strong, 26 * np.sin(beat - 1.1) * strong), tuck=62 * soft(e * 2) * (1 - soft((t - 5.3) / .5)), tail=-8 * e + 26 * soft((t - 5.3) / .5) * (t < 6.2))
    a.notes.update(down=dict(l=[0, 0], r=[0, 0]))
    return G.ends(purse(a), ref(), first=.06, last=.12)


ACTIONS = dict(idle=idle, walk=walk, wait=wait, talk=talk, sit=sit, accept=accept, happy=happy, upset=upset, startle=startle, own=own, scatter=scatter)
