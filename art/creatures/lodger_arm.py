"""An arm of the Lodger, by itself, for when it comes up out of the stain. Made as the manager's is, a hand on a
chain (manager.py), but there is no sleeve and no manners to it: three elbows, wet, and long."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
import lodger  # noqa: E402
import manager as M  # noqa: E402
from flesh import Flesh, V, clothe, grid, hose, mix, nets, soft, unit  # noqa: E402
from frost import Two  # noqa: E402
from motion import Act  # noqa: E402

MATERIALS = ('wet',)
SLOTS = (('', False),)
STAND = {'still': {}}
LOOKS = (1,)
LINKS = M.LINKS = 12
M.WRIST = -LINKS * M.LINK
M.ROOTS = {k: (o * V(.86, 1, 1), d * V(1.5, 1, 1), tuple(x * 1.12 for x in L)) for k, (o, d, L) in M.ROOTS.items()}
M.THICK = {k: v * .80 for k, v in M.THICK.items()}
ELBOWS = (2.0, 5.2, 8.4)


def build(seed=6):
    fl = Flesh(72, seed)
    n = 46
    t = np.linspace(0, 1, n)
    y = .30 * (1 - t) + (M.WRIST - .05) * t
    at = -y / M.LINK
    r = .070 + .012 * np.sin(at * 1.7)
    for e in ELBOWS:
        r = r + .034 * np.exp(-((at - e) / .30) ** 2) - .012 * np.exp(-((at - e - .8) / .4) ** 2)
    r[-3:] = (.074, .078, .070)

    def w(u):
        k = np.clip(-(y[0] + (y[-1] - y[0]) * u) / M.LINK - .5, 0, LINKS - 1)
        i = int(k)
        f = float(soft(k - i))
        o = {f'a_{i}': 1 - f}
        o[f'a_{i + 1}' if i + 1 < LINKS else 'hand'] = f
        return o
    for i in range(0, n - 1, 15):
        j = min(n, i + 16)
        hose(fl, [V(.012 * math.sin(a * 2.3), b, .010 * math.sin(a * 1.9)) for a, b in zip(at[i:j], y[i:j])], r[i:j], lambda u, i=i, j=j: w((i + u * (j - 1 - i)) / (n - 1)), 'skin', 9, up=(0, 0, 1), root=i == 0, tip=j == n)
    M.hand(fl)
    return fl


RIG = Two(M.bones())


def paint(fl, rays=36, look=1):
    from coat import Coat, noise
    c = Coat(fl, rays)
    P, t = c.p, c.t
    n, big = noise(P, .045, 1), noise(P * V(1, .5, 1), .20, 2)
    v = 2.9 + 2.6 * (c.open - .58) + (n - .5) * .9 + (big - .5) * 1.1 + .4 * c.n[..., 2]
    q = c.of('skin', 'palm', 'finger')
    c.lay(lodger.SKIN, v, q, .5)
    vein = (np.abs(noise(P * V(1.4, .3, 1.4), .10, 5) - .5) < .035) & q
    c.lay(lodger.SKIN, v - 1.2, vein, .5)
    for e in ELBOWS:
        k = c.of('skin') & (np.abs(-P[..., 1] / M.LINK - e) < .22)
        c.lay(lodger.SKIN, v + .7 - 1.5 * (np.sin(P[..., 1] * 90) > .5), k, .5)
    for name, (o, d, L) in M.ROOTS.items():
        for J in M.joints(name)[1:-1]:
            e = np.linalg.norm(P - M.at(J), axis=-1)
            c.lay(lodger.SKIN, v - 1.0, c.of('finger', which=name) & (e < M.THICK[name]) & (np.sin(P[..., 1] * 150) > .2), .5)
    c.lay(('#141a18', '#2c3630', '#56604c', '#8a8e6c'), 2.2 * (1 - t) + n, c.of('nail'), .4)
    return c


ACTIONS = {'still': lambda: Act(RIG, .2)}
CLOSE = {'hand': (M.at((0, -.42, 0)), 2.0), 'arm': (M.at((0, 1.4, 0)), 3.6)}

if __name__ == '__main__':
    import show
    show.main('lodger_arm', *sys.argv[1:])
