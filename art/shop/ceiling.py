"""The ceiling, which only the floor ever sees.
    python tools/native/bl.py art/shop/ceiling.py [9x8 11x8 11x10] [ship]

ceiling_<size>.glb, for Stage.ceiling(): origin at the room's corner on the floor, nothing in it
throws a shadow, `fan` turns about its own upright axis. The burning tubes are the stage's; the
housings they sit in are here. From the play camera a thing up here is seen on the floor 1.9 to
the right and 3.6 nearer, so whatever is worth seeing hangs at z 0 to 4.4.

Stains are darker, never brown: on the floor that would look like dirt no mop can reach."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room import *
from room import SIZES, WAS_D, WAS_W, H, Pix, T, flat, math, np, ship, trial, weld

UP, S, D = 2.82, .6, 32              # height, a tile, texels a unit
PAINT = np.array([0x37, 0x54, 0x4f], float)
HOLE = (8, 2)                        # column and row of the tile that is gone
AJAR = (10, 1)                       # and of the one put back in a hurry
NEW = (5, 5)                         # and of the one that was bought for it


def spots(w, d):                     # Stage.tube_spots
    return [(x, (j + .5) / 2 * d) for j in range(2) for x in ((3.0, 6.1, 9.2) if w > 10 else (3.0, 7.1))]


def picture(w, d):
    r = np.random.default_rng(31)
    y, x = np.mgrid[0:d * D, 0:w * D]
    x, y = (x + .5) / D, (y + .5) / D
    i, j = (x / S).astype(int), (y / S).astype(int)
    k = 1 + (r.random((40, 40)) - .5)[j, i] * .22
    k = np.where((i == NEW[0]) & (j == NEW[1]), 1.32, k)
    # Pressed holes, in fours: a dot of one texel would only be noise down there.
    k -= np.where(((x % S * D).astype(int) % 6 < 2) & ((y % S * D).astype(int) % 6 < 2), .07, 0)
    # Water has come through here more than once, and dried from the outside in.
    for cx, cz, a in ((2.35, 3.3, .42), (7.35, 3.75, .3), (5.6, .5, .36)):
        t = np.arctan2(y - cz, x - cx)
        e = np.hypot(x - cx, (y - cz) * 1.15) / (a * (1 + .16 * np.sin(t * 3 + cx) + .09 * np.sin(t * 7)))
        k = np.where(e < 1, k * (.84 if a > .35 else .88), k)
        k = np.where((e > .84) & (e < 1), k * .78, k)
    rail = ((x + .025) % S < .05) | ((y + .025) % S < .05)
    k = np.where(rail, 1.27, k)
    # The dry cleaner's half never had tiles, only slats, the long way.
    if w > WAS_W:
        q = (x - WAS_W) % .2
        slat = 1.06 + (r.random(40) - .5)[np.maximum(0, (x - WAS_W) / .2).astype(int)] * .1
        slat = np.where(q < .035, .4, np.where(q < .07, 1.4, slat))
        slat = np.where((np.abs(y - 3.02) < .02) | (np.abs(y - 6.4) < .02), .5, slat)
        k = np.where(x > WAS_W, slat, k)
    # What was built on last is plain board, its joints filled and never painted a second time.
    if d > WAS_D:
        b = .98 + np.where(np.abs((x + .3) % 1.2 - .6) < .06, .14, 0) + np.where((np.abs((x + .3) % 1.2 - .6) > .56) & ((y * 5) % 1 < .2), -.2, 0)
        k = np.where(y > WAS_D, b, k)
    p = Pix(w * D, d * D, '#000000')
    c = np.clip(PAINT[None, None] * k[..., None], 0, 255)
    p.a[..., :3] = c.astype(p.a.dtype) if p.a.dtype != float else c
    p.a[..., 3] = 255
    return p


def sheet(w, d, m):
    """The tiles, but for the one that is gone and the one that hangs."""
    v, f, uv = [], [], []

    def quad(a, b, tilt=0.0):
        (x0, z0), (x1, z1) = a, b
        n = len(v)
        for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1)):
            v.append(T.at(x, UP - tilt * (z - z0) / (z1 - z0), z))
            uv.append((x / w, 1 - z / d))
        f.append((n, n + 1, n + 2, n + 3))

    zs, xs = [*np.arange(0, WAS_D, S), WAS_D], [*np.arange(0, WAS_W - .01, S), WAS_W]
    for j, (z0, z1) in enumerate(zip(zs, zs[1:])):
        for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
            if (i, j) == AJAR:
                quad((x0 + .02, z0), (x1 - .02, z1 - .03), .13)
            elif (i, j) != HOLE:
                quad((x0, z0), (x1, z1))
    if w > WAS_W:
        quad((WAS_W, 0), (w, WAS_D))
    if d > WAS_D:
        quad((0, WAS_D), (w, d))
    return H.mesh('tiles', v, f, uvs=uv, mat=m)


def hollow(cell, dark, joist):
    """Above a tile that is not there: a dark box, open below, with a beam and a pipe across it."""
    x, z = cell[0] * S, cell[1] * S
    a, b, t = x + .025, z + .025, UP + .34
    e, g = x + S - .025, z + S - .025
    P8 = [T.at(*q) for q in ((a, UP, b), (e, UP, b), (e, UP, g), (a, UP, g), (a, t, b), (e, t, b), (e, t, g), (a, t, g))]
    # Seen from inside, so every face looks into the box.
    o = [H.mesh('dark', P8, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], uvs=[(0, 0)] * 20, mat=dark)]
    o.append(T.slab('joist', (a, e), (UP + .1, t), (z + .36, z + .44), mat=joist))
    o.append(H.tube('pipe', [T.at(x + .16, UP + .09, b), T.at(x + .16, UP + .09, g)], .035, seg=6, mat=joist))
    return o


def housing(x, z, case, cap):
    o = [T.slab('tray', (x - .81, x + .81), (2.762, UP + .004), (z - .15, z + .15), mat=case)]
    for s in (-1, 1):                # the wings that throw the light down
        o.append(T.slab('wing', (x - .81, x + .81), (2.735, 2.77), (z + s * .16 - .012, z + s * .16 + .012), mat=case))
        o.append(T.slab('cap', (x + s * .785 - .03, x + s * .785 + .03), (2.7, 2.765), (z - .14, z + .14), mat=cap))
    o.append(T.slab('ballast', (x - .22, x + .22), (2.752, 2.764), (z - .035, z + .035), mat=cap))
    return o


def fan(at, blade, odd, hub, pale):
    """Three paddles, as the stage had it: four made a cross that looked painted on the floor.
    One of them came off another fan."""
    EDGE = ((.17, .03), (.25, .055), (.37, .12), (.6, .15), (.72, .125), (.78, .05))
    x, h, z = at
    o = []
    for n in range(3):
        t = n * math.tau / 3
        long, m = (1.0, blade) if n else (.93, odd)

        def put(a, b, lift):
            c, s = math.cos(t), math.sin(t)
            return T.at(x + a * c - b * s, h + lift - b * .2, z + a * s + b * c)
        v, f = [], []
        for lift in (0, .014):
            for r, half in EDGE:
                v += [put(r * long, -half, lift), put(r * long, half, lift)]
        k = len(EDGE) * 2
        for q in range(0, k - 2, 2):
            f += [(q, q + 1, q + 3, q + 2), (k + q, k + q + 2, k + q + 3, k + q + 1)]
            f += [(q, q + 2, k + q + 2, k + q), (q + 1, k + q + 1, k + q + 3, q + 3)]
        f += [(0, k, k + 1, 1), (k - 2, k - 1, 2 * k - 1, 2 * k - 2)]
        f = [q[::-1] for q in f]
        o.append(H.mesh('blade', v, f, uvs=[(0, 0)] * sum(map(len, f)), mat=m))
        iron = [put(.08, -.02, .02), put(.3, -.03, -.006), put(.3, .03, -.006), put(.08, .02, .02)]
        o.append(H.mesh('iron', iron, [(0, 1, 2, 3)], uvs=[(0, 0)] * 4, mat=pale))
    for r, a, b, m in ((.15, -.05, .06, hub), (.1, -.085, -.05, hub), (.05, -.115, -.085, pale)):
        o.append(H.tube('hub', [T.at(x, h + a, z), T.at(x, h + b, z)], r, seg=12, mat=m))
    return weld(o, 'fan', origin=tuple(T.at(x, h, z)))


def build(w, d):
    m = H.mat('ceiling_tiles', picture(w, d))
    case, cap = flat('tube_case', '#7fa594'), flat('tube_cap', '#456a60')
    dark, joist = flat('hollow_two', '#060c0d'), flat('joist', '#24403b')
    cord, pale = flat('lead', '#101b1c'), flat('pale', '#a9bfae')
    o = [sheet(w, d, m), *hollow(HOLE, dark, joist), *hollow(AJAR, dark, joist)]
    tubes = spots(w, d)
    for q in tubes:
        o += housing(*q, case, cap)
    # The lead somebody went up there for, out of the hole and along to the nearest tube.
    x, z = HOLE[0] * S + .1, HOLE[1] * S + .45
    ex, ez = min((tx + s * .8, tz) for tx, tz in tubes for s in (1,) if tx + .8 < x)
    o.append(H.tube('lead', [T.at(x, UP + .2, z), T.at(x - .04, UP - .1, z + .03), T.at((x + ex) / 2, UP - .2, (z + ez) / 2 + .05), T.at(ex + .12, UP - .1, ez), T.at(ex, UP - .04, ez)], .014, seg=5, mat=cord))
    # A grille that hums, and the detector with a rubber glove over it, long gone but for the band.
    gx, gz = 1.2, 2.4
    o.append(T.slab('grille', (gx + .04, gx + .56), (UP - .02, UP + .004), (gz + .04, gz + .56), mat=case))
    for n in range(5):
        o.append(T.slab('slot', (gx + .09, gx + .51), (UP - .026, UP - .018), (gz + .09 + n * .092, gz + .13 + n * .092), mat=cord))
    o.append(H.tube('smoke', [T.at(4.05, UP + .002, .95), T.at(4.05, UP - .055, .95)], .085, seg=10, mat=pale))
    if w > WAS_W:
        o.append(T.slab('cover', (WAS_W - .07, WAS_W + .07), (UP - .016, UP + .004), (0, WAS_D), mat=case))
    if d > WAS_D:                    # what holds the building up where its back wall used to be
        o.append(T.slab('beam', (0, w), (2.62, UP + .004), (WAS_D - .06, WAS_D + .12), mat=cap))
    fx, fz = tubes[0][0] + 2.05, d / 2
    o.append(H.tube('rod', [T.at(fx, UP, fz), T.at(fx, 2.55, fz)], .022, seg=6, mat=case))
    o.append(H.tube('rose', [T.at(fx, UP + .002, fz), T.at(fx, UP - .05, fz)], .09, seg=10, mat=case))
    return [weld(o, 'ceiling', origin=(0, 0, 0)), fan((fx, 2.5, fz), flat('fan_two', '#4d6f66'), flat('fan_odd_two', '#6d8f80'), flat('fan_hub', '#7fa091'), pale)]


if __name__ == '__main__':
    for size in [a for a in H.args if a in SIZES] or list(SIZES):
        H.begin()
        o = build(*SIZES[size])
        s = (ship if 'ship' in H.args else trial)(f'ceiling_{size}', o)
        print('CEIL', size, s['tris'], s['inside_out'])
        if os.environ.get('LOOK'):       # from the floor, looking up
            from peek import Shot, peek
            w, d = SIZES[size]
            peek(size, o, [Shot('up', T.at(w / 2, 2.8, d / 2), yaw=180, pitch=-62, k=2, view=11, wide=15)], lights=[(x, -z, .6, 16) for x in (2, 5.5, 9) for z in (2, 5, 8)], floor=False, out=os.environ['LOOK'])
