"""The wholesaler's van, which brings what was ordered. It stands right before the shop, so it is built
with more care than what goes by on the far lane (cars.py).
    python tools/native/bl.py art/street/van.py [ship]

It drives towards its own +x and stands on its own zero; wheels have a radius of .3, as in cars.py.
Nodes: body (head and tail lamps are its _emit), wheel_0 .. wheel_3, blink (the four hazard lamps),
back_0 and back_1 (the rear doors, origin at the hinge, foot of the door: back_0 on the +z side opens
with a positive turn about y, back_1 with a negative one, 100 degrees at most), and load with
load_0 .. load_4, the crates in the order in which one would take them out."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from street import *
from street import ARGS, Faces, H, Matrix, Pix, T, Vector, bpy, drop_faces, face_x, face_z, fine, hang, lay, marks, math, np, rgb, shift, ship, trial, wears, weld
from street import Skinned as Coat
import prints

GREEN = ['#08140f', '#0f241a', '#173626', '#224a34', '#326447', '#4d8362']
GLASS = ['#070d10', '#0e191d', '#1a2a2f', '#2c4247', '#48626a', '#6c8789']
R, ARCH, CREASE, HALF = .3, .365, .665, .84
AXLES = (-1.3, 1.36)
# Roof, windscreen, bonnet, nose: (x, h)
LINE = [(-2.05, 1.84), (-1.96, 1.885), (-.6, 1.905), (.62, 1.885), (.86, 1.83), (1.36, 1.07), (1.47, 1.03), (1.86, .95), (2.0, .895), (2.05, .82)]
BACK = -2.05
GATE = .745, .54, 1.68                          # the opening behind: half its width, foot, head
BULK = -.42                                     # the wall behind the driver
SKINNY = .012                                   # how far the rear doors stand proud
WIN = .47, 1.19, 1.13, 1.62                     # cab window: back, front at its foot, foot, head
BAND = .80, 1.10

top = lambda x: float(np.interp(x, [p[0] for p in LINE], [p[1] for p in LINE]))


def section(x):
    """Half of the van sawn through at x, from the crease up to the middle of the roof: (x, h, z)."""
    t = top(x)
    k = min(1, max(0, (t - 1.05) / .6))
    p = 1 - .10 * max(0, (x - 1.45) / .6) ** 2 - .015 * max(0, (-x - 1.9) / .15)
    w = float(np.interp(x, [.62, .86, 1.36, 2.0, 2.05], [0, .02, .055, .03, 0]))
    low = min(1.06, CREASE + .62 * (t - .05 - CREASE))
    return [(x, CREASE, HALF * p), (x, low, HALF * p), (x, t - .04 - .13 * k, (HALF - .01 - .035 * k) * p), (x, t - .012 - .04 * k, (HALF - .04 - .045 * k) * p),
            (x, t, (HALF - .14 - .06 * k) * p), (x + w * .7, t + .004 + .010 * k, .36 * p), (x + w, t + .006 + .014 * k, 0)], p


def sill(x, h):
    """A point on the side below the crease."""
    (_, _, z), *_ = section(x)[0]
    return (x, h, z * (.95 + .05 * min(1, max(0, (h - .2) / (CREASE - .2)))))


def shell():
    F = Faces()
    arc = [math.radians(t) for t in range(0, 181, 30)]
    arches = {a: [(a - ARCH * math.cos(t), R + ARCH * math.sin(t)) for t in arc] for a in AXLES}
    xs = marks([p[0] for p in LINE], *[[p[0] for p in a] for a in arches.values()])
    for a, b in zip(xs, xs[1:]):
        k = next((q for q in arches if abs(q - (a + b) / 2) < ARCH), None)
        foot = [.2, .2] if k is None else [float(np.interp(x, [p[0] for p in arches[k]], [p[1] for p in arches[k]])) for x in (a, b)]
        A, B = section(a)[0], section(b)[0]
        for s in (1, -1):
            m = lambda p: (p[0], p[1], p[2] * s)
            F.add([m(sill(a, foot[0])), m(sill(b, foot[1])), m(B[0]), m(A[0])], (0, 0, s))
            for i in range(6):
                # In two halves: where a face is bent, whoever measures its shade would else halve it the other way and call it dark.
                way = (.3, .4, s) if i < 4 else (.5, 1, 0)
                F.add([m(A[i]), m(B[i]), m(B[i + 1])], way).add([m(A[i]), m(B[i + 1]), m(A[i + 1])], way)
    # The nose
    x, N = LINE[-1][0], section(LINE[-1][0])[0]
    rows = [sill(x, .2), *N]
    for p, q in zip(rows[:5], rows[1:6]):
        F.add([p, q, (x, q[1], -q[2]), (x, p[1], -p[2])], (1, 0, 0))
    F.add([N[4], N[5], N[6], (x, N[5][1], -N[5][2]), (x, N[4][1], -N[4][2])], (1, 0, 0))
    # Behind: a frame round the opening
    z, h0, h1 = GATE
    x, N = BACK, section(BACK)[0]
    for s in (1, -1):
        m = lambda p: (x, p[1], p[2] * s)
        o, lo, hi = m(sill(x, .2)), (x, h0, z * s), (x, h1, z * s)
        F.add([o, m(N[0]), lo], (-1, 0, 0)).add([lo, m(N[0]), m(N[1]), hi], (-1, 0, 0)).add([m(N[1]), m(N[2]), hi], (-1, 0, 0))
        F.add([hi, m(N[2]), m(N[3]), m(N[4]), m(N[5]), (x, N[6][1], 0), (x, h1, 0)], (-1, 0, 0))
    o = sill(x, .2)
    F.add([o, (x, h0, z), (x, h0, -z), (x, .2, -o[2])], (-1, 0, 0))
    body = F.done('shell', 32)
    # Where the wheels turn, closed on every side, and a green mudguard round each.
    L, G = Faces(), Faces()
    for a, pts in arches.items():
        pts = [(a - ARCH, .2), *pts, (a + ARCH, .2)]
        for s in (1, -1):
            m = lambda x, h, d=0.0: (x, h, s * (sill(x, h)[2] + d))
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                L.add([m(x0, y0), m(x1, y1), (x1, y1, s * .62), (x0, y0, s * .62)], (a - (x0 + x1) / 2, R - (y0 + y1) / 2, 0))
            L.add([(x, y, s * .62) for x, y in pts], (0, 0, s))
            far = lambda x, y: (a + (x - a) * 1.13, R + (y - R) * 1.13)
            for (x0, y0), (x1, y1) in zip(pts[1:-1], pts[2:-1]):
                (u0, v0), (u1, v1) = far(x0, y0), far(x1, y1)
                G.add([m(x0, y0, .022), m(x1, y1, .022), m(u1, v1, .016), m(u0, v0, .016)], (0, 0, s))
                G.add([m(u0, v0, .016), m(u1, v1, .016), m(u1, v1, -.004), m(u0, v0, -.004)], ((u0 + u1) / 2 - a, (v0 + v1) / 2 - R, 0))
                G.add([m(x0, y0, .022), m(x1, y1, .022), m(x1, y1, -.004), m(x0, y0, -.004)], (a - (x0 + x1) / 2, R - (y0 + y1) / 2, 0))
    return [body, L.done('liner', 40), G.done('guard', 50)]


def room():
    """The load space: five walls that look inwards, and the boxes over the rear wheels."""
    z, h0, h1 = GATE
    F = Faces()
    a, b = BACK, BULK
    F.add([(a, h0, z), (b, h0, z), (b, h0, -z), (a, h0, -z)], (0, 1, 0)).add([(a, h1, z), (b, h1, z), (b, h1, -z), (a, h1, -z)], (0, -1, 0))
    for s in (1, -1):
        F.add([(a, h0, z * s), (b, h0, z * s), (b, h1, z * s), (a, h1, z * s)], (0, 0, -s))
    F.add([(b, h0, z), (b, h0, -z), (b, h1, -z), (b, h1, z)], (-1, 0, 0))
    o = [F.done('room')]
    for s in (1, -1):
        o.append(T.slab('wheelbox', (AXLES[0] - .42, AXLES[0] + .42), (h0 + .001, .71), tuple(sorted((s * .545, s * (z - .001))))))
    return o


def door(k):
    """One leaf, shut. s: which side it is hinged on."""
    s = 1 if k == 0 else -1
    z, h0, h1 = GATE
    x = BACK - SKINNY
    side = lambda a, b: tuple(sorted((a * s, b * s)))
    o = [T.slab(f'door_{k}', (x, x + .05), (h0 + .005, h1 - .005), side(.004, z - .004), bevel=.006)]
    for h in (.70, 1.13, 1.58):
        o.append(T.slab('strap', (x - .014, x + .002), (h - .016, h + .016), side(z - .17, z - .006)))
    o.append(T.slab('handle', (x - .030, x + .002), (.90, .935), side(.05, .19)))
    o.append(T.slab('rod', (x - .012, x + .002), (h0 + .03, h1 - .05), side(.032, .050)))
    if k == 0:
        o.append(T.slab('lap', (x - .010, x + .002), (h0 + .006, h1 - .006), (-.016, .026)))
    return o, T.at(x, h0 + .005, s * (z - .004))


# ---------------------------------------------------------------- what it brings

GOODS = [[('wood', 15, .18, .22, .31), ('cream', 9, .15, .16, .27)], [('red', 9, .17, .20, .20), ('putty', 14, .16, .24, .205)], [('mint', 9, .16, .15, .31), ('wood', 14, .17, .25, .28)],
         [('navy', 14, .17, .18, .30), ('cream', 8, .16, .22, .26)], [('wood', 13, .18, .24, .29), ('amber', 7, .13, .14, .27)]]
#        x, foot, z, which way it is turned
CRATES = [(-1.79, .775, -.275, 4), (-1.80, .546, .272, -2), (-1.80, .546, -.272, 0), (-1.37, .546, .262, 2), (-1.385, .546, -.268, -3)]


def crate(k):
    """The shop's own kind (art/fixtures/crate.py), as far as one sees it in a dark van. Its long side across."""
    w, d, h, t, lip = .18, .26, .23, .018, .05
    F = Faces()
    ring = lambda q, y: [(-w + q, y, -d + q), (w - q, y, -d + q), (w - q, y, d - q), (-w + q, y, d - q)]
    A, B, C, D = ring(0, 0), ring(0, h), ring(t, h), ring(t, h - lip)
    for i in range(4):
        j = (i + 1) % 4
        m = np.array([(A[i][0] + A[j][0]) / 2, 0, (A[i][2] + A[j][2]) / 2])
        F.add([A[i], A[j], B[j], B[i]], m).add([B[i], B[j], C[j], C[i]], (0, 1, 0)).add([C[i], C[j], D[j], D[i]], -m)
    F.add(D, (0, 1, 0))
    F.add(A, (0, -1, 0))
    o = [F.done(f'crate_{k}')]
    for i, (_, _, a, b, high) in enumerate(GOODS[k]):
        z = (-.125, .115)[i]
        o.append(T.slab(f'goods_{k}{i}', (-a / 2 - .01 * i, a / 2 - .01 * i), (h - lip + .001, high), (z - b / 2, z + b / 2)))
    x, y, z, turn = CRATES[k]
    for q in o:
        q.data.transform(Matrix.Translation(T.at(x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z'))
    return o, T.at(x, y, z)


# ---------------------------------------------------------------- everything else that is fixed to it

def fittings():
    o = [T.slab('pan', (-1.97, 1.96), (.17, .25), (-.70, .70))]
    add = lambda *a, **k: o.append(T.slab(*a, **k))
    both = lambda s, a, b: tuple(sorted((s * a, s * b)))
    add('bumper', (2.0, 2.12), (.27, .385), (-.77, .77), bevel=.02)
    add('bumper', (-2.14, -2.0), (.25, .36), (-.81, .81), bevel=.02)
    add('plate', (2.11, 2.128), (.28, .375), (-.2, .2))
    add('plate', (-2.07, -2.04), (.41, .51), (-.2, .2))
    add('grille', (2.03, 2.056), (.49, .77), (-.45, .45))
    for h in (.525, .580, .635, .690, .745):
        add('slat', (2.05, 2.074), (h - .011, h + .011), (-.43, .43))
    for s in (1, -1):
        add('hook', (2.11, 2.15), (.25, .42), both(s, .40, .455))
        ring = H.lathe('ring', [(.108, 0), (.112, .024), (.090, .040)], 12, smooth=35)
        lens = wears(H.lathe('lens', [(.091, .037), (.056, .050), (0, .055)], 12, smooth=60), 'white_emit')
        for q in (ring, lens):
            o.append(shift(face_x(q), 2.045, .645, s * .575))
        o.append(wears(T.slab('red', (-2.078, -2.03), (.405, .515), both(s, .44, .645)), 'red_emit'))
        add('mirror', (1.065, 1.11), (1.12, 1.36), both(s, .91, 1.03), bevel=.014)
        for h in (1.155, 1.315):
            add('arm', (1.08, 1.10), (h - .009, h + .009), both(s, .79, .92))
        add('gutter', (-1.99, .70), (1.688, 1.710), both(s, .775, .812))
        add('latch', (.49, .62), (1.005, 1.035), both(s, .835, .868))
        add('strip', (-.90, .96), (.475, .515), both(s, .82, .846))
        add('flap', (AXLES[0] - .43, AXLES[0] - .41), (.13, .36), both(s, .63, .82))
        add('rail', (-1.78, .42), (1.945, 1.972), both(s, .50, .53))
        for x in (-1.6, -.68, .25):
            add('foot', (x - .03, x + .03), (1.885, 1.948), both(s, .50, .53))
        for h in (.70, 1.58):
            add('barrel', (BACK - .030, BACK + .002), (h - .03, h + .03), both(s, GATE[0] + .001, GATE[0] + .034))
    for x in (-1.6, -.68, .25):
        add('rail', (x - .014, x + .014), (1.950, 1.968), (-.50, .50))
    o.append(shift(H.lathe('vent', [(.10, 0), (.10, .03), (.135, .035), (.12, .065), (0, .08)], 8, smooth=40), -1.16, 1.905, 0))
    # Wipers, at rest
    (x0, y0), (x1, y1) = (1.36, 1.07), (.86, 1.83)
    glass = lambda t, z: (x0 + (x1 - x0) * t + .055 * (1 - t * .6) * (1 - (z / .7) ** 2) + .016, y0 + (y1 - y0) * t + .010, z)
    for z in (-.50, .08):
        o.append(H.tube('wiper', [T.at(*glass(*p)) for p in ((.05, z), (.12, z + .22), (.16, z + .44))], .0095, seg=4, smooth=1))
    o.append(H.tube('pipe', [T.at(-1.7, .2, -.42), T.at(-2.13, .2, -.42)], .03, seg=6))
    return o


def blinkers():
    o = []
    for s in (1, -1):
        both = lambda a, b: tuple(sorted((s * a, s * b)))
        o.append(T.slab('amber', (1.955, 2.072), (.435, .525), both(.50, .772), bevel=.010))
        o.append(T.slab('amber', (-2.082, -1.965), (.405, .515), both(.65, .836), bevel=.010))
    return [wears(q, 'amber_emit') for q in o]


# ---------------------------------------------------------------- words

LETTERS = dict(T='##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..', E='##### #.... #.... ####. #.... #.... #####', R='####. #...# #...# ####. #.#.. #..#. #...#', M='#...# ##.## #.#.# #.#.# #...# #...# #...#',
               I='### .#. .#. .#. .#. .#. ###', N='#...# ##..# ##..# #.#.# #..## #..## #...#', U='#...# #...# #...# #...# #...# #...# .###.', S='.#### #.... #.... .###. ....# ....# ####.',
               W='#...# #...# #...# #.#.# #.#.# ##.## #...#', H='#...# #...# #...# ##### #...# #...# #...#', O='.###. #...# #...# #...# #...# #...# .###.', L='#.... #.... #.... #.... #.... #.... #####',
               A='.###. #...# #...# ##### #...# #...# #...#')


def sign(word, colour, k, gap=1, shade=None):
    """Five by seven, k texels to a dot; a shadow one texel down and to the right, as a sign painter gives it."""
    rows = [LETTERS[c].split() for c in word]
    p = Pix(sum(len(r[0]) + gap for r in rows) - gap, 7)
    x = 0
    for r in rows:
        p.art(x, 0, r, {'#': colour})
        x += len(r[0]) + gap
    p = p.big(k)
    if shade is None:
        return p
    q = Pix(p.w + 1, p.h + 1)
    dark = Pix(p.w, p.h)
    dark.a[p.a[..., 3] > 127] = (*rgb(shade), 255)
    return q.blit(dark, 1, 1).blit(p, 0, 0)


# ---------------------------------------------------------------- paint

def box_to(u, v, u0, u1, v0, v1, r):
    """How far a place is outside a rectangle with round corners; below 0 inside."""
    a, b = np.abs(u - (u0 + u1) / 2) - (u1 - u0) / 2 + r, np.abs(v - (v0 + v1) / 2) - (v1 - v0) / 2 + r
    return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r


def both_of(a, b, r):
    """Inside both, with the corner between them rounded."""
    a, b = a + r, b + r
    return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r


def paint(s):
    x, h, z = s.gx, s.z, s.gz
    n, m, big = s.blotch(.5, 3), s.blotch(.09, 11), s.blotch(.22, 6)
    cream, green, sl, glass = fine('cream', 4), fine(GREEN, 4), fine('slate', 4), fine(GLASS, 4)
    dots = lambda d: np.floor(s.px(d)) == 0
    s.paint(sl, 2, form=2, dither=0)
    b = s.of('shell')
    side = b & (np.abs(s.ny) > .7)
    nose, tail = b & (s.nx > .7), b & (s.nx < -.7)
    up = b & (s.nz > .6)
    # Cream, a little greyer towards the road
    v = 8.2 + (n - .5) * 1.6 - 2.0 * np.clip((.62 - h) / .4, 0, 1)
    s.paint(cream, v, b, form=3.2, contact=4, edge=2, dither=0)
    s.paint(cream, v + .4, b & (x > .80) & (s.nx < .93), form=3.2, contact=4, edge=0, dither=0)      # a light edge that runs aslant comes out as a row of teeth
    s.line(cream, v + 2.2, side & dots(h - CREASE))
    hi = np.interp(x, [-2.1, 1.0, 1.55, 2.1], [BAND[1], BAND[1], .90, .80])
    lo = np.interp(x, [-2.1, 1.0, 1.55, 2.1], [BAND[0], BAND[0], .745, .735])
    flank = (b & (np.abs(s.ny) > .45)) | tail
    band = flank & (h > lo) & (h < hi)
    s.paint(green, 11 + (n - .5) * 1.6, band, form=3, contact=4, edge=2, dither=0)
    s.line(green, 15, flank & dots(h - hi + 1 / 64)).line(green, 6, flank & dots(h - lo))
    s.line(green, 10, flank & (dots(h - hi - .030) | dots(h - lo + .045)))
    # Seams: cab door, a panel joint behind it, the sill
    seam = lambda k: s.line(cream, 2.2, k & ~band).line(green, 4, k & band)
    slant = (x - WIN[1]) * .837 + (h - WIN[2]) * .547                                           # how far in front of the cab window's slanting edge
    seam(side & dots(x - .385) & (h > .26) & (h < 1.68))
    seam(side & dots(x - 1.245) & (h > .71) & (h < 1.06))
    seam(side & dots(h - .265) & (x > .385) & (x < .97))
    s.line(cream, v + 2.6, side & dots(x - .370) & (h > .28) & (h < 1.66) & ~band)
    for q in (-1.97, -.40):
        s.line(cream, v - 2.2, side & dots(x - q) & (h > .22) & (h < 1.68) & ~band)
    s.line(cream, 4.4, side & dots(h - 1.195) & (x < .36) & (x > -1.96) & (np.mod(np.floor(s.px(x)), 9) == 0))        # rivets
    filler = side & (s.ny > 0) & (np.hypot(x + .55, h - .60) < .045)                                # where the diesel goes, on the road side
    s.line(cream, 3, filler).line(cream, 8, filler & (np.hypot(x + .55, h - .60) < .030))
    # Bonnet and roof
    bonnet = up & (x > 1.37)
    s.line(cream, 3, bonnet & (dots(np.abs(z) - .52) | dots(x - 1.44)))
    s.line(cream, v + 3, bonnet & dots(np.abs(z) - .20))
    vent = bonnet & (np.abs(z) < .44) & (np.abs(z) > .24) & (x > 1.50) & (x < 1.62)
    s.line(sl, 3, vent & (np.mod(np.floor(s.px(x)), 2) == 0))
    roof = up & (x < .80)
    for q in (-.66, -.34, .34, .66):
        s.line(cream, v + 2.6, roof & dots(z - q) & (x < .5)).line(cream, v - 2.0, roof & dots(z - q - .0156) & (x < .5))
    for q in (-1.16, -.1):
        s.line(cream, v - 2.4, roof & dots(x - q))
    s.line(cream, v - .5, roof & (big + .3 * (m - .5) > .70))                                       # what the rain left
    s.line(cream, v - 1.6, roof & (s.blotch(.035, 14) > .90) & (big > .45))
    # The road comes up the sides
    low = (b & (s.nz < .6)) & (h < .30 + .30 * (m - .25) * (.5 + big))
    s.line(cream, 4.5, low).line(cream, 2.5, low & (h < .24 + .30 * (m - .25) * (.5 + big)))
    for q, w in ((-1.72, .10), (-.88, .08), (.28, .07), (.95, .05)):                                # and runs down from the gutter
        run = side & (np.abs(x - q - .01 * np.sin(h * 30)) < .008) & (h < 1.66) & (h > 1.66 - w * 3 - .3 * m)
        s.line(cream, v - 1.2, run & ~band)
    rust = (side | tail) & (h < .30) & (s.blotch(.045, 21) > .80)
    s.line('wood', 3.2, rust).line('wood', 2, rust & (s.blotch(.045, 21) > .88))
    # Words
    k = 64
    for w in (1, -1):
        for word, c, size, foot, shade in (('TERMINUS', GREEN[2], 3, 1.235, '#b09f80'), ('WHOLESALE', '#f3ebd5', 2, .838, GREEN[0])):
            a = sign(word, c, size, shade=shade)
            mid = -.795
            s.decal(a, at=T.at(mid - w * (a.w - 1) / k / 2, foot, w * .82), right=(w, 0, 0), density=k, depth=.08)

    # Glass: the street in it and nobody behind it. The driver has got out.
    def pane(where, d, t, rim=.018):
        where = where & (d < rim)
        s.line(sl, 1.4, where)
        s.line(sl, 6, where & (d > rim - 1.1 / 64) & (s.nz > -.2) & (h > h[where].mean() if where.any() else False))
        g = where & (d < -.018)
        s.paint(glass, 7 + t * 6, g, form=2, contact=0, edge=0, dither=0)
        c = np.mod(x * 1.0 + h * .8 + z * .7, 1.3)
        s.line(glass, 17, g & (c < .10)).line(glass, 14, g & (c > .15) & (c < .19))
        return g
    t = np.clip((h - 1.1) / .7, 0, 1)
    d = both_of(box_to(x, h, WIN[0], 1.5, WIN[2], WIN[3], .05), slant, .05)
    g = pane(side, d, t)
    s.line(sl, 2, g & (np.abs(x - .955) < .014)).line(sl, 7, g & dots(x - .970))                 # quarter light
    s.line(glass, 2.5, g & (h < 1.30) & (x > .50) & (x < .66)).line(glass, 2.5, g & (np.abs(x - .575) < .05) & (h < 1.40) & (h > 1.325))    # an empty seat
    front = b & (s.nx > .45) & (h > 1.07) & (x < 1.45)
    across = np.abs(z) / (1 - .09 * t)
    d = box_to(across, h, -.655, .655, 1.135, 1.775, .07)
    g = pane(front, d, t)
    s.line(glass, 2, g & (h < 1.20) & (m > .2))                                                      # the top of the dashboard
    wheel = np.hypot((z + .30) / .17, (h - 1.20) / .12)
    s.line(glass, 1, g & (np.abs(wheel - 1) < .11) & (h > 1.19))
    for q in (.24, -.34):
        s.line(glass, 4.6, g & (np.minimum(box_to(z, h, q - .13, q + .13, 1.1, 1.38, .05), box_to(z, h, q - .07, q + .07, 1.395, 1.475, .03)) < 0) & (h > 1.24) & (np.abs(wheel - 1) >= .11))   # two seats, and heads that are not there
    s.line('cream', 3, g & (z > .47) & (z < .56) & (h > 1.19) & (h < 1.28)).line('red', 2, g & (z > .48) & (z < .55) & (np.abs(h - 1.245) < .012))          # a delivery note behind the screen

    # The rear doors, both faces
    dr = s.of('door_0', 'door_1')
    out, inn = dr & (s.nx < -.5), dr & (s.nx > .5)
    s.paint(cream, 7.6 + (n - .5) * 1.6, dr, form=3, contact=3, edge=2.4, dither=0)
    bd = out & (h > BAND[0]) & (h < BAND[1])
    s.paint(green, 11 + (n - .5) * 1.6, bd, form=3, contact=3, edge=2, dither=0)
    s.line(green, 15, out & dots(h - BAND[1] + 1 / 64)).line(green, 6, out & dots(h - BAND[0]))
    s.line(green, 10, out & (dots(h - BAND[1] - .030) | dots(h - BAND[0] + .045)))
    s.line(cream, 4.5, out & (h < .60 + .12 * (m - .3)))
    s.line('cream', 1, out & (h < .78) & (s.blotch(.07, 31) > .74))
    az = np.abs(z)
    d = box_to(az, h, .15, .59, 1.20, 1.56, .05)
    pane(out, d, t)
    s.paint(fine('putty', 4), 9.5 + (n - .5), inn, form=2, contact=3, edge=2, dither=0)
    d2 = box_to(az, h, .10, .64, .62, 1.10, .04)
    s.line('putty', 1.2, inn & (np.abs(d2) < .009)).line(fine('putty', 4), 7.5, inn & (d2 < -.009))
    s.line('putty', 3.6, inn & (np.abs(d2 - .016) < .008) & (h < .75))
    pane(inn, d, t * .6 + .2)
    s.line('wood', 2, inn & (s.blotch(.07, 33) > .80) & (h < .9))
    s.paint(sl, 11, s.of('handle', 'rod', 'latch', 'barrel'), form=5, contact=3, edge=3, dither=0)
    s.paint(green, 9, s.of('strap'), form=3, contact=3, edge=3, dither=0)
    s.paint(sl, 2, s.of('lap'), form=2, contact=2, edge=1.5, dither=0)

    # Inside
    r = s.of('room')
    pt = fine('putty', 4)
    s.paint(pt, 9 + (n - .5) * 1.5 - 1.4 * np.clip((x + 1.5) / 1.1, 0, 1), r, form=2, contact=5, edge=0, dither=0)
    wall = r & (np.abs(s.nz) < .5)
    for q in (.86, 1.20, 1.50):                                                                       # laths to tie things to
        s.line('wood', 2.3, wall & (np.abs(h - q) < .030)).line('wood', 3.2, wall & dots(h - q - .016)).line('wood', .6, wall & dots(h - q + .045))
    along = np.where(np.abs(s.nx) > .5, z, x)
    s.line(pt, 5, wall & (np.mod(np.floor(s.px(along)), 33) == 0))
    s.scratches(26, wall & (h < 1.1), along, h, pt, 5.5, length=(.06, .3), seed=5)
    fl = r & (s.nz > .5)
    i, each, gap = s.boards(.149, seed=7, axis=z)
    wd = fine('wood', 4)
    s.paint(wd, 4.6 + each * .9 + (s.blotch(.3, 9) - .5) * 2, fl, form=1, contact=4, edge=0, dither=0)
    s.line(wd, 1, fl & (gap < 1))
    s.scratches(30, fl, x, z, wd, 7.5, length=(.1, .5), lean=.1, seed=8)
    s.line(sl, 11, fl & (x < BACK + .05)).line(sl, 6, fl & (x < BACK + .05) & (np.mod(np.floor(s.px(z)), 4) == 0))
    s.paint(pt, 8, s.of('wheelbox'), form=5, contact=4, edge=3, dither=0)

    # Everything bolted on
    s.paint(['#070b0c', '#0c1214', '#141c1e'], .7, s.of('pan', 'liner', 'flap'), form=.5, dither=0)
    s.paint(green, 9.5 + (n - .5), s.of('guard'), form=5, contact=3, edge=4, dither=0)
    s.line(green, 6.5, s.of('guard') & (h < .36 + .2 * (m - .3)))
    s.paint(sl, 13, s.of('bumper', 'hook', 'ring'), form=6, contact=3, edge=3, dither=0)
    s.line('wood', 2.6, s.of('bumper') & (s.blotch(.05, 17) > .80))
    s.line(sl, 4, s.of('bumper') & (x < -2) & (s.nz > .7) & (np.mod(np.floor(s.px(z)), 3) == 0) & (np.abs(z) < .6))     # tread on the step
    s.paint(sl, 1, s.of('grille'), form=1, contact=2, edge=1, dither=0)
    s.paint(sl, 13, s.of('slat'), form=5, contact=2, edge=3, dither=0)
    s.paint(sl, 4, s.of('gutter', 'arm', 'foot', 'mirror', 'strip', 'wiper', 'pipe'), form=4, contact=2, edge=3, dither=0)
    s.line(glass, 15, s.of('mirror') & (s.nx < -.8) & (np.abs(np.abs(z) - .97) < .046) & (np.abs(h - 1.24) < .105))
    s.paint(sl, 9, s.of('rail', 'vent'), form=5, contact=3, edge=3, dither=0)
    s.paint(fine('cream', 4), 9, s.of('plate'), form=1, dither=0)
    # No number anybody could read: strokes and a gap
    c = np.floor(s.px(z + .17))
    s.line(sl, 2, s.of('plate') & (np.abs(s.nx) > .7) & (np.abs(h - np.where(x > 0, .3275, .46)) < .026) & (np.mod(c, 5) < 3.5) & (c != 9) & (np.abs(z) < .165))
    s.flat('#e8c074', s.of('lens')).flat('#fff0c4', s.of('lens') & (np.hypot(np.abs(z) - .575, h - .645) < .058))
    s.flat('#7a1712', s.of('red')).flat('#d23a24', s.of('red') & (h > .465))
    a = s.of('amber')
    s.flat('#c97a1c', a).flat('#ffb84a', a & (np.abs(h - np.where(x > 0, .48, .46)) < .026)).flat('#a5630f', a & (np.mod(np.floor(s.px(along)), 4) == 0))

    # The crates
    for j in range(len(CRATES)):
        y = fine(prints.YELLOW, 4)
        c = s.of(f'crate_{j}')
        cx, foot, cz, _ = CRATES[j]
        s.paint(y, 13 + (n - .5) * 2, c, form=3, contact=4, edge=3, dither=0)
        out = c & (np.abs(s.nz) < .5) & (np.hypot((x - cx) / .165, (z - cz) / .245) > 1.0)
        a = np.where(np.abs(s.nx) > np.abs(s.ny), z - cz, x - cx)
        e = h - foot
        half = np.where(np.abs(s.nx) > np.abs(s.ny), .26, .18)
        s.line(y, 3, out & (e > .150) & (e < .185) & (np.abs(a) < half - .035) & (np.mod(np.floor(s.px(a + 1)), 8) > 1))
        s.line(y, 5, out & dots(e - .013))
        s.line(y, 15, out & dots(e - .215))
        for w in (1, -1):
            q = Pix(23, 5)
            q.text(0, 0, 'GASPAR', '#1b5549')
            s.stamp(c, q, at=T.at(cx + w * .18, foot + .052, cz + w * .18), right=(0, w, 0), density=64, depth=.05)
        s.paint(y, 3, c & (s.nz > .7) & (e < .2), form=0, contact=2, edge=0, dither=0)
        for i, (ramp, v, *_) in enumerate(GOODS[j]):
            g = s.of(f'goods_{j}{i}')
            s.paint(fine(ramp, 4), v, g, form=4, contact=3, edge=3, dither=0)
            s.line('cream', 2, g & (np.abs(z - cz - (-.125, .115)[i]) < .018))


# What lies against the van, and so is never seen: (a part, the way that face looks).
UNSEEN = dict(slat=(-1, 0, 0), strap=(1, 0, 0), rod=(1, 0, 0), handle=(1, 0, 0), lap=(1, 0, 0), plate=None, grille=(-1, 0, 0), foot=(0, 0, 1), latch=None, strip=None, gutter=None, red=(1, 0, 0), goods=(0, 0, -1), pan=(0, 0, 1))


def bare(objs):
    for o in objs:
        name = ''.join(c for c in o.name.split('.')[0].split('_')[0] if not c.isdigit())
        if name not in UNSEEN:
            continue
        way = UNSEEN[name]
        if way is None:                                                                           # towards the middle of the van
            c = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
            way = (-math.copysign(1, c.x), 0, 0) if name == 'plate' else (0, -math.copysign(1, c.y), 0)
        drop_faces(o, lambda f: f.normal.dot(Vector(way)) > .9)
    return objs


def build():
    o = bare([*shell(), *room(), *fittings()])
    doors = [door(0), door(1)]
    crates = [crate(k) for k in range(len(CRATES))]
    for q, _ in doors + crates:
        bare(q)
    amber = blinkers()
    wheel = H.lathe('wheel', [(.28, -.17), (R, -.15), (R, -.02), (.28, 0), (.19, .004), (.17, -.03), (.07, -.01), (0, 0)], 12, smooth=35)
    wheel.location = (0, 0, 9)                                                                    # out of everybody's shadow
    s = Coat([*o, *amber, *[q for d, _ in doors for q in d], *[q for c, _ in crates for q in c], wheel], 64, T, rays=28, reach=.16)
    wheel.location = (0, 0, 0)
    paint(s)
    sl = fine('slate', 4)
    k = s.of('wheel')
    r, a = np.hypot(s.x, s.y), np.degrees(np.arctan2(s.y, s.x))
    s.paint(sl, 2, k, form=2.4, dither=0)
    s.line(sl, .5, k & (r > .285) & (np.mod(a, 20) < 7))
    s.paint(fine('cream', 4), 6.5, k & (r < .19), form=4, contact=1, edge=2, dither=0)
    s.line(sl, 3, k & (r > .105) & (r < .15) & (np.mod(a, 45) < 18))
    s.paint(sl, 13, k & (r < .07), form=5, contact=0, edge=3, dither=0)
    s.done('van')
    root = H.empty('van')
    hang(weld(o, 'body', origin=(0, 0, 0)), root)
    hang(weld(amber, 'blink', origin=(0, 0, 0)), root)
    for i, (d, at) in enumerate(doors):
        hang(weld(d, f'back_{i}', origin=at), root)
    load = hang(H.empty('load'), root)
    for i, (c, at) in enumerate(crates):
        hang(weld(c, f'load_{i}', origin=at), load)
    n = 0
    for a in AXLES:
        for q in (-1, 1):
            w = lay(wheel, name=f'wheel_{n}')
            face_z(w, q)
            w.location = T.at(a, R, q * (HALF - .012))
            hang(w, root)
            n += 1
    bpy.data.objects.remove(wheel)
    return [root]


if __name__ == '__main__':
    H.begin()
    (ship if 'ship' in ARGS else trial)('van', build())
