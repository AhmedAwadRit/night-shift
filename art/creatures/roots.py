"""What the Beetroot has under the floor. One root, a chain like the manager's arm (limb.gd) without a hand."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
import beetroot as B  # noqa: E402
from flesh import Flesh, V, hose, soft, tuft, unit  # noqa: E402
from frost import Two  # noqa: E402
from motion import Act  # noqa: E402

MATERIALS = ('', 'cut_two')
SLOTS = (('', False), ('', True))
STAND = {'still': {}}
LOOKS = (1,)
LINKS, LINK = 16, .14
END = LINKS * LINK


def weight(y):
    k = np.clip(-y / LINK - .5, 0, LINKS - 1)
    i = int(k)
    f = float(soft(k - i))
    return {f'a_{i}': 1 - f, (f'a_{i + 1}' if i + 1 < LINKS else 'hand'): f}


def build(seed=4):
    fl = Flesh(112, seed)
    g = fl.rng
    n = 49
    y = -np.linspace(0, END + .12, n)
    t = np.linspace(0, 1, n)
    r = .062 * (1 - t) ** .8 + .006 + .006 * np.sin(t * 40) * (1 - t) + .004 * np.sin(t * 91)
    r[-1] = 0
    for i in range(0, n - 1, 16):
        j = min(n, i + 17)
        hose(fl, [V(.010 * math.sin(q * 17), q, .010 * math.cos(q * 13)) for q in y[i:j]], r[i:j], lambda u, i=i, j=j: weight(y[0] + (y[-1] - y[0]) * (i + u * (j - 1 - i)) / (n - 1)), 'root', 8 if i < 30 else 6, up=(0, 0, 1), root=i == 0, tip=j == n)
    for k in range(26):
        q = g.uniform(.08, .95)
        a = g.uniform(0, math.tau)
        o = V(math.cos(a), 0, math.sin(a))
        rr = np.interp(q, t, r)
        yy = y[0] + (y[-1] - y[0]) * q
        tuft(fl, V(0, yy, 0) + o * rr * .8, o, unit(o * .6 + V(0, -.9, 0)), g.uniform(.06, .15), .045, weight(yy), 'hair', lift=.5, drop=.1, big=False, smooth=0, mat=1)
    return fl


RIG = Two({**{f'a_{i}': (f'a_{i - 1}' if i else None, (0, -i * LINK, 0), (0, -(i + 1) * LINK, 0)) for i in range(LINKS)}, 'hand': (f'a_{LINKS - 1}', (0, -END, 0), (0, -END - .12, 0))})


def paint(fl, rays=24, look=1):
    from coat import Coat, noise
    c = Coat(fl, rays)
    P, t = c.p, c.t
    n, big = noise(P, .03, 1), noise(P * V(1, .5, 1), .12, 2)
    v = 3.0 + (big - .5) * 2.0 + (c.open - .6) * 2.2 + (n - .5) + 1.0 * (np.sin(P[..., 1] * 60 + 3 * big) > .6) + 2.2 * np.clip((-P[..., 1] - 1.3) / 1.0, 0, 1)
    q = c.of('root')
    c.lay(B.REDS[1], v, q, .6)
    c.lay(B.SOIL, 1.6 + (n - .5) * 3, q & (noise(P, .09, 12) + .3 * n > .84), .7)
    h = c.of('hair')
    own, mid = c.locks(h, .55)
    c.clear(np.where((mid > .35) & (c.color[..., 3] > .5), 1, 0), h)
    c.lay(B.REDS[1], 4.2 + own * 1.4 + 1.6 * t, h, .4)
    return c


ACTIONS = {'still': lambda: Act(RIG, .2)}
CLOSE = {'all': ((0, -1.2, 0), 2.6)}

if __name__ == '__main__':
    import show
    show.main('roots', *sys.argv[1:])
