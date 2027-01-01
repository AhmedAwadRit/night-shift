"""Alan, when there is at last enough water. Everything fish are was always in him: he has not grown, the
shop has. White with the orange poured over, whiskers, and rather more teeth than one remembers."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, along, chain, dome, grid, hose, soft, unit  # noqa: E402
from frost import Two  # noqa: E402
from motion import Act, mul, nod, twist  # noqa: E402

MATERIALS = ('wet_emit', 'cut_two_emit')
SLOTS = (('', False), ('', True))
STAND = {'still': {}}
LOOKS = (1,)
# y, half width, half height up, half height down. Nose at -.50.
BODY = [(-.14, .150, .165, .160), (0, .172, .200, .180), (.16, .160, .195, .170), (.34, .118, .150, .128), (.50, .070, .095, .082), (.62, .038, .062, .055), (.68, .030, .062, .056)]
HEAD = [(-.14, .150, .165), (-.25, .140, .150), (-.36, .118, .122), (-.45, .088, .088), (-.505, .050, .050)]
JAW = [(-.14, .146, .160), (-.25, .134, .138), (-.36, .110, .105), (-.44, .080, .072), (-.485, .044, .040)]
LIP = .012                                                                         # where the two halves meet


def build(seed=3):
    fl = Flesh(112, seed)
    w = chain(['b_1', 'b_2', 'b_3', 'b_4', 'b_5'], [-.05, .16, .34, .50, .64])
    R = along([(*r,) for r in BODY], np.linspace(0, 1, 15))
    a = np.linspace(0, math.tau, 17)
    G = np.array([[V(math.sin(t) * r[1], r[0], (r[2] if math.cos(t) > 0 else r[3]) * math.cos(t)) for t in a] for r in R])
    grid(fl, G, lambda p, *_: w(p[1]), 'koi', inside=np.array([[0, r[0], 0] for r in R]), which=0)
    for rows, sign, bone, k in ((HEAD, 1, 'head', 1), (JAW, -1, 'jaw', 2)):
        H = along([(*r,) for r in rows], np.linspace(0, 1, 9))
        u = np.linspace(-90, 90, 11)
        c = [[V(math.sin(math.radians(t)) * r[1], r[0], LIP * sign * 0 + sign * math.cos(math.radians(t)) * r[2]) for t in u] for r in H]
        W = lambda p, *_, bone=bone: {bone: float(soft((-.13 - p[1]) / .06)), 'b_1': 1 - float(soft((-.13 - p[1]) / .06))}
        mid = np.array([[0, r[0], 0] for r in H])
        grid(fl, np.array(c), W, 'koi', inside=mid, which=k)
        # inside it is red, and goes back a long way
        c = [[V(math.sin(math.radians(t)) * r[1] * .93, r[0] + .004, sign * math.cos(math.radians(t)) * r[2] * .86) for t in u] for r in H]
        q = np.array(c)
        grid(fl, q[:, ::-1], W, 'throat', inside=mid + V(0, 0, sign * 3.), which=k)
        # a rim all round, and the teeth on it
        edge = [(s * r[1] * .985, r[0]) for s in (1,) for r in H[1:]] + [(-r[1] * .985, r[0]) for r in H[1:][::-1]]
        hose(fl, [V(x, y, 0) for x, y in edge], .013, {bone: 1}, 'lip', 5, up=(0, 0, 1), which=k)
        n = len(edge)
        for i in range(19):
            t = .04 + .92 * i / 18
            j = t * (n - 1)
            e = np.array(edge)
            x, y = np.interp(j, range(n), e[:, 0]), np.interp(j, range(n), e[:, 1])
            h = (.040 + .030 * ((i * 7 + k) % 3) / 2) * (1 if abs(t - .5) < .36 else .7)
            o = V(x * .93, y + .008, 0)
            hose(fl, [o, o - V(x * .06, -.004, sign * h * .6), o - V(x * .10, -.012, sign * h)], [.0125, .009, .001], {bone: 1}, 'tooth', 4, up=(1, 0, 0))
    for s in (1, -1):
        dome(fl, V(.108 * s, -.285, .070), (s, -.25, .35), .040, {'head': 1}, 'eye', 3, 10, .8, cover=95)
        hose(fl, [V(.050 * s, -.475, .020), V(.100 * s, -.520, -.030), V(.130 * s, -.500, -.120)], [.010, .007, .001], {'head': 1}, 'whisker', 4)
        v = np.array([[V(s * (.155 + .02 * i), .02 + .05 * j + .05 * i, -.090 - .022 * i * (1 - .25 * j)) for j in range(5)] for i in range(4)])
        grid(fl, v, {f'fin_{"l" if s > 0 else "r"}': 1}, 'fin', inside=V(0, 0, .5), mat=1, name='side')
    def sail(low, high, w_, name):
        v = np.array([[V(0, *(np.asarray(a) * (1 - t) + np.asarray(b) * t)) for a, b in zip(low, high)] for t in np.linspace(0, 1, 4)])
        grid(fl, v, w_, 'fin', inside=V(3, 0, 0), mat=1, name=name)
    sail([(-.06, .185), (.06, .195), (.18, .190), (.30, .160), (.40, .125)], [(.06, .300), (.17, .320), (.28, .290), (.38, .235), (.47, .175)], lambda p, *_: w(p[1]), 'back')
    sail([(.20, -.155), (.30, -.130)], [(.30, -.235), (.38, -.200)], lambda p, *_: w(p[1]), 'belly')
    sail([(.66, .050), (.66, .020), (.66, -.018), (.66, -.050)], [(.99, .235), (.88, .060), (.88, -.060), (.96, -.225)], lambda p, *_: {'b_5': 1 - .7 * float(soft((p[1] - .68) / .2)), 'b_6': .7 * float(soft((p[1] - .68) / .2))}, 'tail')
    return fl


RIG = Two({'root': (None, (0, 0, -.1), (0, 0, .1)), 'b_1': ('root', (0, -.05, 0), (0, .08, 0)), 'b_2': ('b_1', (0, .08, 0), (0, .25, 0)), 'b_3': ('b_2', (0, .25, 0), (0, .42, 0)), 'b_4': ('b_3', (0, .42, 0), (0, .58, 0)), 'b_5': ('b_4', (0, .58, 0), (0, .72, 0)), 'b_6': ('b_5', (0, .72, 0), (0, .95, 0)),
           'head': ('root', (0, -.14, 0), (0, -.45, 0)), 'jaw': ('root', (0, -.13, 0), (0, -.45, -.02)), 'fin_l': ('root', (.155, .03, -.09), (.25, .1, -.12)), 'fin_r': ('root', (-.155, .03, -.09), (-.25, .1, -.12))})


def paint(fl, rays=30, look=1):
    from coat import Coat, noise
    from reservoir import FIRE, FISH
    c = Coat(fl, rays)
    P, s, t = c.p, c.s, c.t
    k = c.of('koi')
    y, up = P[..., 1], P[..., 2] / .18
    n = noise(P, .05, 3)
    wob = noise(P, .17, 11) - .5
    c.lay(FISH, 2.7 + up * .9 - (y > .42) * .5 + (n - .5) * .7, k, .5)
    side = np.where(P[..., 0] > 0, 1, -1)
    pour = np.maximum.reduce([.15 - np.abs(y + .31) - .10 * (up < -.1), .135 - np.abs(y - .10 - .04 * side) - .10 * np.clip(-up - .1, 0, 1), .08 - np.abs(y - .44 + .02 * side)]) + wob * .20
    c.lay(FIRE, 2.5 + up * .9 + (n - .5), k & (pour > 0), .5)
    a = np.arctan2(P[..., 0], P[..., 2])
    net = (np.abs(((y * 26 + np.floor(a * 7) % 2 * .5) % 1) - .5) < .10) | (np.abs(((a * 7) % 1) - .5) < .08)
    c.color[k & net & (y > -.10) & (y < .58), :3] *= .80
    gill = k & (np.abs(y + .155 - .05 * (1 - up ** 2)) < .007) & (up > -.9) & (up < .8)
    c.lay(('#4a1a14', '#7a2c1c'), .6 + n, gill, .4)
    c.shine(.40, k)
    q = c.of('throat')
    deep = np.clip((-.14 - y) / .34, 0, 1)
    c.lay(('#1a0204', '#3a0608', '#6c1012', '#a02a26', '#c85a4c'), .4 + 3.2 * deep + (n - .5) * 1.2, q, .5)
    c.shine(.18, q)
    c.lay(('#7a3a2c', '#b8705a', '#e0a890'), 1.2 + (n - .5) * 1.5, c.of('lip'), .5).shine(.3, c.of('lip'))
    q = c.of('tooth')
    c.lay(('#9a8a60', '#dcd2a8', '#fffbe8'), 2.4 - 1.4 * (t < .25) + (n - .5) * .5, q, .3).shine(.45, q)
    e = c.of('eye')
    d = np.hypot(s, t)
    c.flat('#f3dca0', e).flat('#0a0a12', e & (d < .66)).flat('#ffffff', e & (np.hypot(s + .22, t - .25) < .2)).shine(.5, e)
    c.flat('#e8b090', c.of('whisker')).shine(.3, c.of('whisker'))
    f = c.of('fin')
    ray = np.sin(s * 23) > .1
    c.lay(('#b8603e', '#ffa070', '#ffd6b8', '#fff6ea'), .8 + t * 1.6 + ray * .8, f, .4).shine(.45, f)
    c.clear(np.where(t < .96 - .12 * (np.sin(s * 15) > .5), 1, 0), f)
    return c


def swim():
    a = Act(RIG, 1, loop=True)
    for i, k in enumerate((4, 8, 12, 16, 20, 22)):
        a.turn(f'b_{i + 1}', twist(k * a.wave(1, .10 * i)))
    a.turn('head', twist(-5 * a.wave(1, -.1))).turn('jaw', mul(twist(-5 * a.wave(1, -.1)), nod(3 + 3 * a.wave(2))))
    for s, k in (('l', 1), ('r', -1)):
        a.turn(f'fin_{s}', mul(nod(12 * a.wave(1, .2 * k)), twist(18 * k * a.wave(1, .3))))
    return a.tidy()


ACTIONS = dict(swim=swim)
CLOSE = {'all': ((0, .15, 0), 1.5), 'head': ((0, -.3, 0), .7)}

if __name__ == '__main__':
    import show
    show.main('alan', *sys.argv[1:])
