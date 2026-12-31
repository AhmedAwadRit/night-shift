"""What is further off, in two values and nothing else: no windows, no lights, no signs.
    python tools/native/bl.py art/street/far.py [ship]

`over` is across the road, for whoever looks out from the shop. `behind` is the town behind the
shop, for whoever looks at it from the road: near roofs darker than the sky, the places the buses
go to a little lighter. Only one of the two may be shown at a time: each would stand before the
other's camera. Neither is ever lit; do not give them to stage.wire()."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from street import *
from street import ARGS, Faces, H, hang, math, random, ship, trial, weld

NEAR, FAR = '#02070a', '#08181e'
FILL, TOP = '#040c0f', '#0a1b1f'
ROW, TOWN = 27.0, 50.0


def cutout(F, pts, z):
    """A flat shape facing the road: points (x, h), any order round."""
    F.add([(x, h, z) for x, h in pts], (0, 0, -1))


def bar(F, a, b, w, z):
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    nx, nh = -(b[1] - a[1]) / d * w / 2, (b[0] - a[0]) / d * w / 2
    cutout(F, [(a[0] + nx, a[1] + nh), (b[0] + nx, b[1] + nh), (b[0] - nx, b[1] - nh), (a[0] - nx, a[1] - nh)], z)


def roofs(F):
    """Backs of the next street: chimneys, aerials, a tree, the telephone wires."""
    g = random.Random(12)
    x, z = -34.0, ROW
    while x < 58:
        w, e, r = g.uniform(5.5, 8.5), g.uniform(3.6, 4.6), g.uniform(1.4, 2.2)
        if g.random() < .72:
            cutout(F, [(x, 0), (x + w, 0), (x + w, e), (x + w * .97, e), (x + w * .8, e + r), (x + w * .2, e + r), (x + w * .03, e), (x, e)], z)
            for t in (.24, .7):
                if g.random() < .75:
                    c = x + w * t
                    cutout(F, [(c, e + r * .5), (c + .7, e + r * .5), (c + .7, e + r + .75), (c, e + r + .75)], z)
                    for q in (.12, .42):
                        cutout(F, [(c + q, e + r + .7), (c + q + .18, e + r + .7), (c + q + .18, e + r + 1.0), (c + q, e + r + 1.0)], z)
            if g.random() < .5:
                c = x + w * .5
                bar(F, (c, e + r), (c, e + r + 1.7), .09, z)
                for q, l in ((1.6, .55), (1.35, .75), (1.1, .9)):
                    bar(F, (c - l / 2, e + r + q), (c + l / 2, e + r + q), .07, z)
        else:
            cutout(F, [(x, 0), (x + w, 0), (x + w, e + 1.6), (x, e + 1.6)], z)
            cutout(F, [(x + 1, e + 1.6), (x + 2.6, e + 1.6), (x + 2.6, e + 2.5), (x + 1, e + 2.5)], z)
        x += w + g.choice((0, 0, .5, 1.8))
    for a, b in ((-14, 3.2), (31, 2.4)):                       # bare trees, by hand: trunk and five limbs
        bar(F, (a, 0), (a + .1, 4.2), .42, z - 1)
        for dx, h0, dh in ((-1.9, 3.0, 3.1), (1.7, 3.4, 3.4), (-.9, 4.0, 3.9), (.9, 4.1, 3.2), (.1, 4.1, 4.4)):
            bar(F, (a, h0), (a + dx * b / 3, h0 + dh), .2, z - 1)
            bar(F, (a + dx * b / 6, h0 + dh * .5), (a + dx * b / 6 + .8 * (1 if dx > 0 else -1), h0 + dh * .5 + 1.1), .12, z - 1)
    ps = [(-26, 8.0), (-4, 8.3), (19, 8.1), (43, 8.4)]
    for x, h in ps:
        bar(F, (x, 0), (x, h), .22, z - 2)
        for q in (.35, .95):
            bar(F, (x - .9, h - q), (x + .9, h - q), .13, z - 2)
    for (a, ha), (b, hb) in zip(ps, ps[1:]):
        for q, s in ((.3, .8), (.9, -.8)):
            pts = [(a + (b - a) * t / 8 + s, (ha - q) * (1 - t / 8) + (hb - q) * t / 8 - 1.3 * 4 * (t / 8) * (1 - t / 8)) for t in range(9)]
            for p, r in zip(pts, pts[1:]):
                bar(F, p, r, .06, z - 2)


def town(F):
    """Where the lines end: flats, the lamp works, the cold stores, the museum, the mast."""
    z = TOWN
    box = lambda x, w, h, h0=0: cutout(F, [(x, h0), (x + w, h0), (x + w, h), (x, h)], z)
    for x, w, h in ((-46, 7, 12), (-38, 9, 9), (-28, 6, 15), (-21, 5, 13.2), (-15, 12, 8), (50, 7, 9), (60, 9, 13), (71, 7, 10)):
        box(x, w, h)
        box(x + w * .3, 1.6, h + 1.2, h)
    # The lamp works: saw-tooth roof, two chimneys.
    for i in range(5):
        cutout(F, [(-2 + i * 3.4, 0), (1.4 + i * 3.4, 0), (1.4 + i * 3.4, 9.6), (-2 + i * 3.4, 7.6)], z)
    for x, h in ((3.2, 17.5), (6.4, 15.6)):
        cutout(F, [(x - .75, 7), (x + .75, 7), (x + .5, h), (x + .66, h), (x + .66, h + .5), (x - .66, h + .5), (x - .66, h), (x - .5, h)], z)
    # The museum: steps, a gable, a small dome.
    box(15, 11, 8.4)
    cutout(F, [(16, 8.4), (25, 8.4), (20.5, 10.6)], z)
    cutout(F, [(20.5 + 2 * math.cos(math.radians(a)), 10.4 + 2.2 * math.sin(math.radians(a))) for a in range(0, 181, 30)], z)
    bar(F, (20.5, 12.4), (20.5, 14), .2, z)
    # The cold stores: one blind block with a hoist.
    box(34, 13, 12.5)
    box(45.5, 2.2, 14.6, 12)
    # The mast, on what there is of a hill.
    cutout(F, [(24, 0), (34, 0), (31, 5), (27, 5.6), (25, 4.4)], z)
    x, h0, h1 = 27.5, 5, 21
    half = lambda h: .2 + 1.3 * (h1 - h) / (h1 - h0)
    for s in (1, -1):
        bar(F, (x + s * half(h0), h0), (x + s * .2, h1), .2, z)
    n = 7
    for i in range(n):
        a, b = h0 + (h1 - h0) * (i / n) ** .85, h0 + (h1 - h0) * ((i + 1) / n) ** .85
        s = 1 if i % 2 else -1
        bar(F, (x - s * half(a), a), (x + s * half(b), b), .13, z)
        bar(F, (x - half(b), b), (x + half(b), b), .13, z)
    bar(F, (x, h1), (x, h1 + 4), .12, z)


def across(F, G):
    """Over the road: a wall, a hedge, sheds, a lorry asleep, and the edge of a field. F takes sides,
    G tops: from the shop one looks down on it all."""
    def block(x0, x1, z0, z1, h, h0=-.1, tip=0.0):
        F.add([(x0, h0, z1), (x1, h0, z1), (x1, h, z1), (x0, h, z1)], (0, 0, 1))
        F.add([(x1, h0, z0), (x1, h0, z1), (x1, h, z1), (x1, h + tip, z0)], (1, 0, 0))
        F.add([(x0, h0, z0), (x0, h0, z1), (x0, h, z1), (x0, h + tip, z0)], (-1, 0, 0))
        G.add([(x0, h, z1), (x1, h, z1), (x1, h + tip, z0), (x0, h + tip, z0)], (0, 1, 0))
    g = random.Random(5)
    x = -26.0
    while x < 34:                                                # wall in lengths, one of them down
        w = 5.8
        if not -9 < x < -4:
            block(x, x + w, -12.2, -11.95, 1.05)
            block(x + w - .3, x + w + .1, -12.3, -11.85, 1.3)
        x += 6
    x = -27.0
    while x < 34:
        w, h = g.uniform(1.6, 3.2), g.uniform(1.5, 2.5)
        if not 6 < x < 19:
            block(x, x + w, -14.4 + g.uniform(-.3, .3), -13.0 + g.uniform(-.2, .2), h, tip=-.3)
        x += w * .8
    for x, w, d, h in ((-18, 4.5, 4, 2.7), (-2, 3.2, 3, 2.3), (21, 6.5, 5, 3.1)):
        block(x, x + w, -16.5 - d, -16.5, h, tip=.8)
    block(7.6, 14.2, -16.6, -14.2, 3.0, .7)                       # the lorry: box, cab, wheels
    block(14.5, 16.2, -16.5, -14.3, 2.3, .4)
    block(7.6, 16.2, -16.3, -14.5, .7, .45)
    for x in (8.6, 9.8, 15.3):
        F.add([(x + .5 * math.cos(math.radians(a)), .42 + .5 * math.sin(math.radians(a)), -14.25) for a in range(0, 360, 45)], (0, 0, 1))


def build():
    root = H.empty('far')
    mats = {k: H.mat(k + '_emit', color=c) for k, c in (('near', NEAR), ('town', FAR), ('side', FILL), ('top', TOP))}

    def shape(F, k):
        o = F.done(k)
        o.data.materials.append(mats[k])
        return o
    A, B, C, D = Faces(), Faces(), Faces(), Faces()
    roofs(A)
    town(B)
    # The title looks up seven degrees at most: whatever is higher is not seen, and the sky must stay empty.
    for F, k in ((A, .74), (B, .50)):
        F.v = [(x, h * k, z) for x, h, z in F.v]
        F.at = {}
    # Yards, round the shop: ground as dark as the roofs, so that they stand on something.
    for x0, x1, z0, z1 in ((-60, -.4, .02, ROW), (11.6, 80, .02, ROW), (-.4, 11.6, 10.6, ROW)):
        A.add([(x0, -.005, z0), (x1, -.005, z0), (x1, -.005, z1), (x0, -.005, z1)], (0, 1, 0))
    across(C, D)
    hang(weld([shape(A, 'near'), shape(B, 'town')], 'behind', origin=(0, 0, 0)), root)
    hang(weld([shape(C, 'side'), shape(D, 'top')], 'over', origin=(0, 0, 0)), root)
    return [root]


if __name__ == '__main__':
    H.begin()
    (ship if 'ship' in ARGS else trial)('far', build())
