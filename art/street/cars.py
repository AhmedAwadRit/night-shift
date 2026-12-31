"""What goes by on the far lane: dark, plain, of the bus's own years. Nobody in this town has
bought a car since.
    python tools/native/bl.py art/street/cars.py [ship]

car_0 a small saloon, car_1 a delivery van, car_2 an estate with a rack, car_3 a taxi off duty. They
drive towards their own +x and stand on their own zero, which the game puts on the road. Wheels
have a radius of .3, as street.gd turns them."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from street import *
from street import Skinned as Coat
from street import ARGS, Faces, H, P, Pix, T, bpy, drop_faces, face_z, fine, hang, lay, marks, math, np, random, ship, trial, wears, weld

R, ARCH, CREASE = .3, .365, .665
#        shoulder: (x, h) from tail to nose; house: foot and roof at the back, roof and foot at the front, roof height; glass begins
SPECS = [
    dict(paint=('navy', 8), half=.77, line=[(-1.86, .74), (-1.8, .86), (-1.1, .9), (.72, .88), (1.7, .79), (1.84, .70)], house=(-1.2, -.72, .28, .86), roof=1.34, axles=(-1.13, 1.17), pillars=(-.64, -.08), glass=-9),
    dict(paint=('putty', 5), half=.84, line=[(-2.05, 1.0), (-2.0, 1.02), (0, 1.02), (1.45, 1.0), (1.98, .92), (2.08, .80)], house=(-2.04, -1.98, 1.02, 1.62), roof=1.9, axles=(-1.3, 1.36), pillars=(.42,), glass=.42),
    dict(paint=('plum', 3), half=.79, line=[(-2.0, .74), (-1.96, .88), (-1.2, .9), (.7, .88), (1.74, .79), (1.88, .70)], house=(-1.93, -1.72, .3, .84), roof=1.36, axles=(-1.2, 1.2), pillars=(-1.0, -.3), glass=-9),
    dict(paint=('petrol', 5), half=.79, line=[(-1.98, .76), (-1.93, .9), (-1.15, .93), (.72, .9), (1.8, .81), (1.96, .72)], house=(-1.3, -.8, .25, .84), roof=1.41, axles=(-1.2, 1.24), pillars=(-.68, -.1), glass=-9),
]


def body(c):
    F = Faces()
    X, Y = [p[0] for p in c['line']], [p[1] for p in c['line']]
    top = lambda x: float(np.interp(x, X, Y))
    pinch = lambda x: 1 - .07 * max(0, (abs(x) / max(X) - .72) / .28) ** 1.5
    put = lambda x, h, s: (x, h, s * pinch(x) * c['half'] * float(np.interp(h, [.18, CREASE, 1.1], [.95, 1, .93])))
    arc = [math.radians(t) for t in range(0, 181, 30)]
    arches = {a: [(a - ARCH * math.cos(t), R + ARCH * math.sin(t)) for t in arc] for a in c['axles']}
    xs = marks(X, *[[p[0] for p in a] for a in arches.values()])
    for a, b in zip(xs, xs[1:]):
        m = (a + b) / 2
        k = next((q for q in arches if abs(q - m) < ARCH), None)
        foot = [(R if k is None else 0) + 0 for _ in (0, 1)]
        foot = [.2, .2] if k is None else [float(np.interp(x, [p[0] for p in arches[k]], [p[1] for p in arches[k]])) for x in (a, b)]
        for s in (1, -1):
            F.add([put(a, foot[0], s), put(b, foot[1], s), put(b, CREASE, s), put(a, CREASE, s)], (0, 0, s))
            F.add([put(a, CREASE, s), put(b, CREASE, s), put(b, top(b), s), put(a, top(a), s)], (0, .2, s))
        F.add([put(a, top(a), 1), put(b, top(b), 1), put(b, top(b), -1), put(a, top(a), -1)], (0, 1, 0))
    for x, w in ((X[0], -1), (X[-1], 1)):
        for h0, h1 in ((.2, CREASE), (CREASE, top(x))):
            F.add([put(x, h0, 1), put(x, h0, -1), put(x, h1, -1), put(x, h1, 1)], (w, 0, 0))
    shell = F.done('shell', 30)
    G = Faces()
    b0, r0, r1, b1 = c['house']
    f, g = c['half'] * .9, c['half'] * (.9 if c['glass'] > -9 else .76)
    lift = c['roof']
    foot = lambda x: top(x) - .01
    for s in (1, -1):
        G.add([(b0, foot(b0), s * f), (b1, foot(b1), s * f), (r1, lift - .045, s * g), (r0, lift - .045, s * g)], (0, .3, s))
        G.add([(r0, lift - .045, s * g), (r1, lift - .045, s * g), (r1 - .08, lift, s * (g - .1)), (r0 + .08, lift, s * (g - .1))], (0, 1, s))
    G.add([(b0, foot(b0), f), (b0, foot(b0), -f), (r0, lift - .045, -g), (r0, lift - .045, g)], (-1, .3, 0))
    G.add([(b1, foot(b1), f), (b1, foot(b1), -f), (r1, lift - .045, -g), (r1, lift - .045, g)], (1, .3, 0))
    for x, y, w in ((r0, r0 + .08, -1), (r1, r1 - .08, 1)):
        G.add([(x, lift - .045, g), (x, lift - .045, -g), (y, lift, -(g - .1)), (y, lift, g - .1)], (w, 1, 0))
    G.add([(r0 + .08, lift, g - .1), (r1 - .08, lift, g - .1), (r1 - .08, lift, -(g - .1)), (r0 + .08, lift, -(g - .1))], (0, 1, 0))
    return shell, G.done('house', 25), put, top


def build(i):
    c = SPECS[i]
    shell, house, put, top = body(c)
    L0, L1 = c['line'][0][0], c['line'][-1][0]
    w = c['half']
    o = [shell, house, T.slab('pan', (L0 + .1, L1 - .1), (.17, .23), (-w + .12, w - .12))]
    for a in c['axles']:
        o.append(T.slab('well', (a - .36, a + .36), (.22, .68), (-w + .2, w - .2)))
    for x, s in ((L0, -1), (L1, 1)):
        a, b = sorted((x - s * .03, x + s * .07))
        o.append(T.slab('bumper', (a, b), (.3, .41), (-w * .96, w * .96), bevel=.014))
        o.append(T.slab('plate', tuple(sorted((x, x + s * .078))), (.31, .4), (-.2, .2)))
        for q in (1, -1):
            z = sorted((q * w * .56, q * w * .86))
            lamp = T.slab('lamp', tuple(sorted((x - s * .01, x + s * .018))), (.5, .66), z)
            o.append(wears(lamp, 'white_emit' if s > 0 else 'red_emit'))
    b0, r0, r1, b1 = c['house']
    for q in (1, -1):
        o.append(T.slab('ear', (b1 - .22, b1 - .14), (top(b1) + .03, top(b1) + .13), tuple(sorted((q * (w - .03), q * (w + .1))))))
    if i == 2:                                                  # a rack, and a mattress nobody has room for
        for x in (-1.5, -.7, .05):
            o.append(T.slab('rack', (x - .015, x + .015), (c['roof'] + .05, c['roof'] + .08), (-.52, .52)))
        for z in (-.52, .52):
            o.append(T.slab('rack', (-1.6, .15), (c['roof'] + .06, c['roof'] + .09), (z - .015, z + .015)))
        o.append(T.slab('load', (-1.52, -.05), (c['roof'] + .085, c['roof'] + .24), (-.45, .42), bevel=.04))
    if i == 3:
        o.append(T.slab('sign', (-.32, -.16), (c['roof'], c['roof'] + .14), (-.24, .24), bevel=.012))
    if i == 1:
        o.append(T.slab('rack', (-1.7, 1.0), (c['roof'], c['roof'] + .035), (-.5, -.46)))
        o.append(T.slab('rack', (-1.7, 1.0), (c['roof'], c['roof'] + .035), (.46, .5)))
    wheel = H.lathe('wheel', [(.28, -.17), (R, -.15), (R, -.02), (.28, 0), (.19, .004), (.17, -.03), (.07, -.01), (0, 0)], 12, smooth=35)
    s = Coat(o + [wheel], 64, T, rays=10, reach=.18)
    paint(s, c, i, top)
    root = H.empty(f'car_{i}')
    hang(weld(o, 'body', origin=(0, 0, 0)), root)
    n = 0
    for a in c['axles']:
        for q in (-1, 1):
            k = lay(wheel, name=f'wheel_{n}')
            face_z(k, q)
            k.location = T.at(a, R, q * (w - .015))
            hang(k, root)
            n += 1
    bpy.data.objects.remove(wheel)
    return [root]


def paint(s, c, i, top):
    x, h, z = s.gx, s.z, s.gz
    n, m = s.blotch(.5, i), s.blotch(.09, i + 7)
    ramp, v = fine(c['paint'][0], 4), c['paint'][1]
    sl = fine('slate', 4)
    s.paint(sl, 2, form=2, dither=0)
    b = s.of('shell')
    long = b & (np.abs(s.ny) > .7)
    s.paint(ramp, v + (n - .5) * 1.6, b, form=6, contact=4, edge=3, dither=0)
    s.line(ramp, v + 5, long & (np.floor(s.px(h - CREASE)) == 0))
    s.line(sl, 1.5, long & (h < .27))
    s.line('wood', 1, b & (h < .33 + (m - .5) * .22) & (m > .5))
    b0, r0, r1, b1 = c['house']
    doors = {0: (-.66, -.06, .74), 1: (.36, 1.3), 2: (-1.0, -.28, .72), 3: (-.68, -.08, .74)}[i]
    for q in doors:
        s.line(ramp, max(0, v - 5), long & (np.floor(s.px(x - q)) == 0) & (h > .28))
        s.line(sl, 12, long & (np.abs(x - q + .1 - .2 * (i == 1)) < .05) & (np.floor(s.px(h - .77 - .12 * (i == 1))) == 0) if q != doors[-1] or i == 1 else s.on & False)
    up = b & (s.nz > .6)
    s.line(ramp, max(0, v - 3), up & (np.abs(np.abs(z) - .3) < .008) & (x > b1))                   # bonnet and boot
    s.line(ramp, max(0, v - 4), up & (np.floor(s.px(x - b1 - .1)) == 0))
    ends = b & (np.abs(s.nx) > .7)
    s.line(sl, 1.5, ends & (x > 0) & (h > .47) & (h < .69) & (np.abs(z) < c['half'] * .9))
    s.line(sl, 9, ends & (x > 0) & (h > .5) & (h < .66) & (np.mod(np.floor(s.px(h)), 3) == 0) & (np.abs(z) < c['half'] * .5))
    # Glass: dark, with the street in it, and somebody's shape behind the wheel.
    g = s.of('house')
    s.paint(ramp, v + 1, g, form=6, contact=2, edge=2, dither=0)
    glass = fine(['#070d10', '#0e191d', '#1a2a2f', '#2c4247', '#48626a', '#6c8789'], 4)
    upright = g & (s.nz < .75) & (h > np.vectorize(top)(np.clip(x, c['line'][0][0], c['line'][-1][0])) + .035) & (h < c['roof'] - .075)
    t = np.clip((h - .9) / (c['roof'] - .95), 0, 1)
    lo, hi = b0 + (r0 - b0) * t + .07, b1 + (r1 - b1) * t - .07
    sides = upright & (np.abs(s.ny) > .6) & (x > np.maximum(lo, c['glass'])) & (x < hi)
    for q in c['pillars']:
        sides &= np.abs(x - q) > .028
    fronts = upright & (np.abs(s.nx) > .45) & (np.abs(z) < c['half'] * (.84 - .12 * t))
    if i == 1:
        fronts &= (x > 0) | (np.abs(np.abs(z) - .34) < .26) & (h > 1.2) & (h < 1.62)
    pane = sides | fronts
    s.paint(glass, 6 + t * 3, pane, form=2, contact=0, edge=0, dither=0)
    s.line(glass, 13, pane & (np.mod(x * 1.0 + h * .8 + z * .7, 1.3) < .1))
    s.line(glass, 11, pane & (np.mod(x * 1.0 + h * .8 + z * .7, 1.3) > .15) & (np.mod(x + h * .8 + z * .7, 1.3) < .19))
    d = b1 - .75 if i != 1 else b1 - .5                                                             # a head and a shoulder
    s.line(glass, 1, sides & (((x - d) / .1) ** 2 + ((h - c['roof'] + .24) / .12) ** 2 < 1))
    s.line(glass, 1, sides & (np.abs(x - d + .03) < .17) & (h < c['roof'] - .33))
    s.paint(sl, 13, s.of('bumper'), form=6, contact=3, edge=3, dither=0)
    s.paint(fine('cream', 4), 8 if i != 3 else 6, s.of('plate'), form=1, dither=0)
    s.line(sl, 2, s.of('plate') & (np.abs(s.nx) > .7) & (np.abs(h - .355) < .018) & (np.mod(np.floor(s.px(z)), 4) < 3) & (np.abs(z) < .17))
    s.paint(sl, 3, s.of('ear', 'rack'), form=4, contact=2, edge=3, dither=0)
    s.paint(['#070b0c', '#0c1214', '#141c1e'], .7, s.of('pan', 'well'), form=.5, dither=0)
    s.paint(fine('putty', 4), 9 + (n - .5) * 3, s.of('load'), form=5, contact=4, edge=3, dither=0)
    s.line(sl, 3, s.of('load') & ((np.abs(x + 1.2) < .02) | (np.abs(x + .4) < .02)))
    s.paint(fine('amber', 4), 5, s.of('sign'), form=3, contact=2, edge=2, dither=0)
    if i == 3:
        for sx, f in ((-.335, -1), (-.145, 1)):
            q = Pix(15, 5)
            q.text(0, 0, 'TAXI', ('petrol', 0))
            s.decal(q, at=T.at(sx, c['roof'] + .03, .117 * f), right=(0, f, 0), density=64, depth=.03)
    s.flat('#e8c074', s.of('white_emit')).flat('#fff0c4', s.of('white_emit') & (np.abs(h - .58) < .04) & (np.abs(np.abs(z) - c['half'] * .71) < .07))
    s.flat('#7a1712', s.of('red_emit')).flat('#d23a24', s.of('red_emit') & (h > .57)).flat('#a5630f', s.of('red_emit') & (np.abs(z) > c['half'] * .8))
    k = s.of('wheel')
    r = np.hypot(s.x, s.y)
    a = np.degrees(np.arctan2(s.y, s.x))
    s.paint(sl, 2, k, form=2.4, dither=0)
    s.line(sl, .5, k & (r > .285) & (np.mod(a, 20) < 7))
    s.paint(sl, 12, k & (r < .19), form=5, dither=0)
    s.line(sl, 3, k & (r > .085) & (r < .16) & (np.mod(a, 45) < 18))
    s.done(f'car_{i}')


if __name__ == '__main__':
    for i in range(len(SPECS)):
        H.begin()
        (ship if 'ship' in ARGS else trial)(f'car_{i}', build(i))
