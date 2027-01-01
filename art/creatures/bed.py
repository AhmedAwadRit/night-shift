"""A bed that stands up, because whoever lies in it does. The floor shows it behind the sleepwalkers: an
iron head and foot, a mattress, a pillow behind the head, and a blanket tucked in all the way down.

Whoever is in it is their own reflection, and needs nothing from here."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, block, dome, grid, hose  # noqa: E402
from frost import Two  # noqa: E402
from motion import Act, nod  # noqa: E402

MATERIALS, SLOTS, STAND, LOOKS = ('emit', 'two_emit'), (('', False), ('', True)), {'still': {}}, (1, 2)
W = {'hips': 1.0}
WIDE, LOW, TALL, BACK = .88, .07, 1.72, .205                     # the mattress: how wide, from where to where, how far back its face is
SHEET = 1.06                                                     # how high the blanket comes


def quilt(x, z):
    """How far forward the blanket stands: over somebody in the middle, flat at the sides."""
    u = np.clip(np.abs(x) / .42, 0, 1)
    body = .275 * (1 - u ** 2.6) ** .62 * np.interp(z, [.06, .16, .34, .48, .66, .95, 1.10], [1.12, 1.18, 1.02, 1.16, 1.14, 1.02, .98])
    fold = .012 * np.sin(z * 16 + x * 9) + .010 * np.sin(x * 26 - z * 7)
    return BACK - .03 - body * 1.66 - fold * (1 - u ** 4)


def build(seed=5):
    fl = Flesh(128, seed)
    # the mattress, with a seam all round
    block(fl, (0, BACK + .075, (LOW + TALL) / 2), (WIDE, .15, TALL - LOW), W, 'mattress')
    # the pillow: fat in the middle, dented where the head is
    a, b = np.linspace(-1, 1, 11), np.linspace(-1, 1, 7)
    for k in (1, -1):
        P = np.array([[V(.315 * x * (1 - .05 * z * z), BACK - .045 - k * .075 * ((1 - x ** 4) * (1 - z ** 4)) ** .5 + (.045 * math.exp(-(x / .36) ** 2 - (z / .7) ** 2) if k > 0 else 0), 1.455 + .185 * z * (1 - .07 * x * x)) for x in a] for z in b])
        grid(fl, P, W, 'pillow', (0, BACK - .045, 1.455))
    # the blanket, and the sheet folded over the top of it
    X = np.linspace(-WIDE / 2 - .012, WIDE / 2 + .012, 17)
    Z = np.array([.045, .10, .17, .26, .38, .50, .62, .74, .86, .96, SHEET])
    top = lambda x: .028 * math.cos(x * 9) - .05 * abs(x)
    P = np.array([[V(x, quilt(x, z), z + (top(x) if z == SHEET else .7 * top(x) if z == .96 else 0)) for x in X] for z in Z])
    grid(fl, P, W, 'blanket', np.stack([0 * Z, 0 * Z + .6, Z], -1), mat=1)
    Q = np.array([[V(x, quilt(x, z) - o, z + top(x)) for x in X] for z, o in ((SHEET - .135, .016), (SHEET - .07, .020), (SHEET - .008, .018), (SHEET + .006, .004), (SHEET - .01, -.012))])
    grid(fl, Q, W, 'sheet', (0, .6, SHEET - .07), mat=1)
    for k in (1, -1):                                                # what is tucked in, at the sides
        S = np.array([[V(k * (WIDE / 2 + .012), y, z) for y in (quilt(WIDE / 2, z), BACK + .05, BACK + .115)] for z in Z[:-1]])
        grid(fl, S, W, 'blanket', (0, BACK, .5), tucked=1)
    # the iron: a tall end behind the head, a low one at the feet, balls on the posts
    for z0, h, bars in ((TALL + .02, .30, 4), (LOW - .035, -.0, 0)):
        for x in (-WIDE / 2 - .02, WIDE / 2 + .02):
            if h:
                hose(fl, [V(x, BACK - .06, z0), V(x, BACK + .22, z0)], .021, W, 'iron', 7, root=True)
    y0 = BACK - .22
    for x in (-WIDE / 2 - .022, WIDE / 2 + .022):
        hose(fl, [V(x, BACK + .20, TALL + .025), V(x, y0, TALL + .025)], .0205, W, 'iron', 7, root=True)
        dome(fl, V(x, y0 - .022, TALL + .025), (0, -1, 0), .036, W, 'brass', 4, 9, 1, cover=160)
        hose(fl, [V(x, BACK + .20, .030), V(x, y0 - .06, .030)], .0205, W, 'iron', 7, root=True)
        dome(fl, V(x, y0 - .082, .030), (0, -1, 0), .036, W, 'brass', 4, 9, 1, cover=160)
    for y in (y0 + .03, BACK + .02):
        hose(fl, [V(-WIDE / 2 - .02, y, TALL + .025), V(0, y - .03 * (y < BACK - .1), TALL + .025), V(WIDE / 2 + .02, y, TALL + .025)], .0165, W, 'iron', 6)
        hose(fl, [V(-WIDE / 2 - .02, y - .05, .030), V(WIDE / 2 + .02, y - .05, .030)], .0165, W, 'iron', 6)
    for x in np.linspace(-.26, .26, 5):
        hose(fl, [V(x, y0 + .03, TALL + .025), V(x, BACK + .04, TALL + .025)], .0115, W, 'iron', 5)
    return fl


RIG = Two({'hips': (None, (0, .1, .5), (0, .1, .8))})

TICK = ('#4e5a66', '#7a8894', '#a8b2b6', '#d0d4cc', '#eceadc')
LINEN = ('#66788a', '#93a5b2', '#bccad0', '#dfe6e2', '#f8f8ee')
WOOL = {1: ('#1c2a4e', '#2c4276', '#4460a0', '#6a86c0', '#9cb2da'), 2: ('#4a2420', '#763a30', '#a45646', '#c67e68', '#e0aa94')}
BAND = {1: ('#8a7a30', '#c8b04c', '#eedc88'), 2: ('#4a6a5c', '#7ca08c', '#b4d0bc')}
IRON = ('#12161e', '#262e3a', '#46525e', '#70808a', '#a6b4b8')
BRASS = ('#4a300c', '#8c6418', '#cc9c30', '#f4d070')


def paint(fl, rays=40, look=1):
    from coat import Coat, noise
    c = Coat(fl, rays)
    P, z, x = c.p, c.z, c.x
    n, big = noise(P, .030, 1), noise(P, .16, 2)
    air = c.open - .55
    q = c.of('mattress')
    c.lay(TICK, 2.5 + 2 * air + (n - .5), q, .4).shine(.34, q)
    c.lay(('#3a5070', '#587294', '#7c94b0'), 1.2 + 1.4 * air, q & ((x / .052) % 1 < .30), .3)
    q = c.of('pillow')
    c.lay(LINEN, 3.0 + 2.6 * air + (big - .5) * 1.4, q, .4).shine(.46, q)
    q = c.of('blanket')
    c.lay(WOOL[look], 2.1 + 2.6 * air + (big - .5) * 1.5 + (n - .5) * .5, q, .5).shine(.40, q)
    for at, w in ((.215, .030), (.275, .012), (.760, .030), (.820, .012)):
        c.lay(BAND[look], 1.0 + 1.4 * air + (n - .5), q & (np.abs(z - at) < w), .4)
    c.lay(WOOL[look], .6, q & (np.abs(((x + .39) / .26) % 1 - .5) > .485) & (np.abs(c.s) < .97), .3)
    q = c.of('sheet')
    c.lay(LINEN, 3.3 + 2.0 * air + (big - .5), q, .4).shine(.50, q)
    c.lay(LINEN, 1.9, q & (np.abs(c.t - .10) < .03), .3)
    q = c.of('iron')
    c.lay(IRON, 2.2 + 2.0 * air + 1.2 * np.clip(c.n[..., 2], 0, 1) + (n - .5), q, .4).shine(.30, q)
    q = c.of('brass')
    c.lay(BRASS, 1.9 + 1.6 * np.clip(c.n[..., 2] - c.n[..., 1] * .5, -.5, 1) + (n - .5), q, .4).shine(.50, q)
    return c


def idle():
    a = Act(RIG, 1, loop=True)
    return a.turn('hips', nod(0 * a.t)).tidy()


ACTIONS = dict(idle=idle)
CLOSE = {'all': ((0, .1, .95), 2.2)}

if __name__ == '__main__':
    import show
    show.main('bed', *sys.argv[1:])
