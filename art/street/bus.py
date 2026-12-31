"""The bus: an orange city bus of about 1978, ours, nobody's in particular.
    python tools/native/bl.py art/street/bus.py [ship]

It drives towards +x. Its doors are on the shop's side (z +), where the game expects them:
people get off at x .3 and on at 3.75. Names and hinges are the ones native/view/street/street.gd
takes it apart by. `body` kneels and sways with all that hangs in it; the wheels stay on the road.
What is inside shines by itself (inside_emit), so its picture is painted as bright as it should be."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from street import *
from street import ARGS, Faces, H, P, Papers, Pix, T, bpy, face_x, face_z, fine, hang, lay, marks, math, np, plate, random, rounded, rubber, shift, ship, swatch, trial, wears, weld
from street import Skinned as Coat
import cabin
import wording

TAIL, NOSE, HALF = -5.2, 5.2, 1.25
FRONT, REAR = 2.55, -3.1                 # axles
HUB, TYRE = .36, .48
ARCH = .58
OFF, ON = (-.36, .96), (3.09, 4.41)      # door openings
SILL, HEAD = 1.33, 2.34                  # the rubber's outer edges
IN = .035                                # the hole in the wall is this much smaller than the rubber
WAY_IN = HEAD - IN
FLOOR = .72
NEAR = [(-5.0, -3.6), (-3.5, -2.1), (-2.0, -.5), (1.1, 2.02), (2.1, 3.0), (4.5, 4.93)]
AWAY = [(-5.0, -3.6), (-3.5, -2.1), (-2.0, -.6), (-.5, .9), (1.0, 2.4), (2.5, 3.55), (3.68, 4.9)]
SEAT = 1.14


def lean(h):
    """How far the side has come in at this height."""
    return float(np.interp(h, [.28, .62, SILL, 2.5], [.03, 0, 0, .045]))


def side(s):
    """put(u, v, out) for the long walls: s 1 is the shop's side, -1 the road's."""
    return lambda x, h, o=0.0: (x, h, s * (HALF - lean(h) + o))


# ---------------------------------------------------------------- the shell

def long_wall(F, s, panes, doors):
    put = side(s)
    holes = [(a + IN, b - IN, SILL + IN, HEAD - IN) for a, b in panes] + [(a, b, 0, WAY_IN) for a, b in doors]
    arc = [math.radians(t) for t in range(0, 181, 20)]
    arches = {c: [(c - ARCH * math.cos(t), .40 + ARCH * math.sin(t)) for t in arc] for c in (FRONT, REAR)}
    xs = marks([-5.0, 4.92], *[(a + IN, b - IN) for a, b in panes], *doors, *[[p[0] for p in a] for a in arches.values()])
    rows = [.28, .62, .98, SILL + IN, HEAD - IN, 2.5]
    out = (0, 0, s)
    for a, b in zip(xs, xs[1:]):
        m = (a + b) / 2
        c = next((c for c in arches if abs(m - c) < ARCH), None)
        if c is None:
            F.grid([a, b], rows, put, out, holes)
            continue
        h = [np.interp(x, [p[0] for p in arches[c]], [p[1] for p in arches[c]]) for x in (a, b)]
        F.add([put(a, h[0]), put(b, h[1]), put(b, .98), put(a, .98)], out)
        F.grid([a, b], rows[2:], put, out, holes)


def corner(cx, cz, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), a0 + (a1 - a0) * i / n) for i in range(n + 1)]


def end_put(pts):
    """A wall round an end: u counts along pts (x, z, which way it looks in degrees)."""
    def put(u, h, o=0.0):
        i = min(int(u), len(pts) - 2)
        t = u - i
        x, z, a = (pts[i][k] * (1 - t) + pts[i + 1][k] * t for k in range(3))
        k = o - lean(h)
        return (x + k * math.cos(math.radians(a)), h, z + k * math.sin(math.radians(a)))
    return put


def bow(z):
    """The front is a shallow V: its two halves meet in the middle."""
    return NOSE + .045 * (1 - abs(z) / .97)


SCREEN = (1.08, 2.3)
BACK_PANE = (1.5, 2.26)


def ends(F):
    rows = [.28, .62, SCREEN[0] + IN, SCREEN[1] - IN, 2.5]
    for s in (1, -1):
        c = corner(4.92, s * .97, .28, 90 * s, 0, 3)
        F.grid(range(4), rows, end_put(c), (1, 0, s))
        zs = [0, .03 + IN, .97 - IN, .97]
        put = lambda z, h, o=0.0: (bow(z) - lean(h) + o, h, s * z)
        F.grid(zs, rows, put, (1, 0, 0), [(.03 + IN, .97 - IN, SCREEN[0] + IN, SCREEN[1] - IN)])
        c = corner(-5.0, s * 1.05, .2, 90 * s, 180 * s, 2)
        back = [.28, .62, BACK_PANE[0] + IN, BACK_PANE[1] - IN, 2.5]
        F.grid(range(3), back, end_put(c), (-1, 0, s))
        put = lambda z, h, o=0.0: (TAIL + lean(h) - o, h, s * z)
        F.grid([0, .05 + IN, .98 - IN, 1.05], back, put, (-1, 0, 0), [(.05 + IN, .98 - IN, BACK_PANE[0] + IN, BACK_PANE[1] - IN)])


def ring(o, h):
    """The roof's outline seen from above, o further in, going round from the shop side's rear."""
    p = []
    for cx, cz, r, a0, a1 in ((4.92, .97, .28, 90, 0), (4.92, -.97, .28, 0, -90), (-5.0, -1.05, .2, -90, -180), (-5.0, 1.05, .2, 180, 90)):
        k = max(.1, r - o * .4)
        sx, sz = (1 if cx > 0 else -1), (1 if cz > 0 else -1)
        x, z = cx + sx * (r - o - k), cz + sz * (r - o - k)
        p += [(x + k * math.cos(math.radians(a0 + (a1 - a0) * i / 3)), h, z + k * math.sin(math.radians(a0 + (a1 - a0) * i / 3))) for i in range(4)]
    return p


def roof():
    F = Faces()
    R = [ring(o, h) for o, h in ((.045, 2.5), (.06, 2.6), (.115, 2.7), (.23, 2.79), (.46, 2.87), (.86, 2.93))]
    for a, b in zip(R, R[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            m = np.array(a[i]) + np.array(b[j])
            F.add([a[i], a[j], b[j], b[i]], (np.sign(m[0]) if abs(m[0]) > 9.4 else 0, 1.2, np.sign(m[2])))
    F.add(R[-1], (0, 1, 0))
    return F.done('roof', 35)


def gutter():
    F = Faces()
    prof = [(.05, 2.465), (0.0, 2.48), (0.0, 2.53), (.05, 2.545)]
    R = [ring(o, h) for o, h in prof]
    for k, (a, b) in enumerate(zip(R, R[1:])):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            m = (np.array(a[i]) + np.array(a[j])) / 2
            F.add([a[i], a[j], b[j], b[i]], (m[0] if abs(m[0]) > 4.9 else 0, (-9, 0, 9)[k], m[2] * 3))
    return F.done('gutter')


def dome():
    """Where the route stands, over the driver's head."""
    pts = [(4.2, 2.86), (4.2, 2.6), (5.21, 2.35), (5.25, 2.39), (5.25, 2.73), (5.2, 2.81), (5.02, 2.89), (4.62, 2.955)]
    F = Faces()
    wide = lambda x: 1.06 if x > 4.9 else 1.0
    for s in (1, -1):
        F.add([(x, h, s * wide(x)) for x, h in pts], (0, 0, s))
    n = len(pts)
    mid = np.array([4.8, 2.62])
    for i in range(1, n):
        a, b = pts[i], pts[(i + 1) % n]
        q = (np.array(a) + np.array(b)) / 2 - mid
        F.add([(a[0], a[1], -wide(a[0])), (b[0], b[1], -wide(b[0])), (b[0], b[1], wide(b[0])), (a[0], a[1], wide(a[0]))], (q[0], q[1], 0))
    return F.done('dome')


def arch_rubber(c, s):
    """The lip round a wheel arch, and the dark house behind it."""
    lip, house = Faces(), Faces()
    arc = [math.radians(t) for t in range(0, 181, 20)]
    at = lambda r, t, o: (c - r * math.cos(t), .40 + r * math.sin(t), s * (HALF - lean(.40 + r * math.sin(t)) + o))
    for a, b in zip(arc, arc[1:]):
        m = (a + b) / 2
        up = (-math.cos(m), math.sin(m), 0)
        lip.add([at(ARCH + .035, a, .022), at(ARCH + .035, b, .022), at(ARCH - .02, b, .022), at(ARCH - .02, a, .022)], (0, 0, s))
        lip.add([at(ARCH + .035, a, .022), at(ARCH + .035, b, .022), at(ARCH + .035, b, -.004), at(ARCH + .035, a, -.004)], up)
        lip.add([at(ARCH - .02, a, .022), at(ARCH - .02, b, .022), at(ARCH - .02, b, -.03), at(ARCH - .02, a, -.03)], (-up[0], -up[1], 0))
        house.add([at(ARCH - .005, a, 0), at(ARCH - .005, b, 0), at(ARCH - .005, b, -.46), at(ARCH - .005, a, -.46)], (-up[0], -up[1], 0))
    house.add([at(ARCH - .005, t, -.46) for t in arc], (0, 0, s))
    return lip.done('arch', 30), house.done('house', 30)


def lamp(name, x, h, z, r, glass, way=1, seg=12):
    """A round lamp: chrome ring and lens."""
    a = shift(face_x(H.lathe('chrome', [(r * .98, .024), (r * 1.2, .03), (r * 1.34, -.02)], seg, smooth=60), way), x, h, z)
    # An open ring closes itself with a lid at each end: those are the lens's place and the wall's.
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(a.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES')
    bm.to_mesh(a.data)
    bm.free()
    b = shift(face_x(H.lathe(name, [(r, .022), (r * .5, .04), (0, .044)], seg, smooth=60), way), x, h, z)
    bm = bmesh.new()
    bm.from_mesh(b.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES')
    bm.to_mesh(b.data)
    bm.free()
    return a, wears(b, glass)


def bumper(front):
    F = Faces()
    if front:
        plan = [(4.55, HALF)] + [(x, z) for x, z, _ in corner(4.92, .97, .28, 90, 0, 3)] + [(5.245, 0)] + [(x, z) for x, z, _ in corner(4.92, -.97, .28, 0, -90, 3)] + [(4.55, -HALF)]
    else:
        plan = [(-4.5, -HALF)] + [(x, z) for x, z, _ in corner(-5.0, -1.05, .2, -90, -180, 2)] + [(x, z) for x, z, _ in corner(-5.0, 1.05, .2, 180, 90, 2)] + [(-4.5, HALF)]
    prof = [(0.0, .27), (.05, .29), (.065, .33), (.065, .46), (.05, .5), (0.0, .52)]
    q = [np.array(p) for p in plan]
    n = []
    for i in range(len(q)):
        d = q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]
        e = np.array([-d[1], d[0]]) / np.hypot(*d)
        n.append(e if e @ q[i] > 0 else -e)
    n = [(-e if (e @ (q[i] - np.array([4.0 if front else -4.0, 0]))) < 0 else e) for i, e in enumerate(n)]
    at = lambda i, k: (q[i][0] + n[i][0] * prof[k][0], prof[k][1], q[i][1] + n[i][1] * prof[k][0])
    for i in range(len(q) - 1):
        for k in range(len(prof) - 1):
            e = n[i] + n[i + 1]
            F.add([at(i, k), at(i + 1, k), at(i + 1, k + 1), at(i, k + 1)], (e[0], (-6, 0, 0, 0, 6)[k], e[1]))
    return F.done('bumper', 30)


def mirrors():
    """Black ears from the top corners."""
    o = []
    for s in (1, -1):
        o.append(H.tube('arm', [T.at(5.08, 2.42, s * 1.12), T.at(5.36, 2.4, s * 1.27), T.at(5.42, 2.28, s * 1.38), T.at(5.42, 1.8, s * 1.38)], .017, seg=4, smooth=1))
        o.append(T.slab('ear', (5.385, 5.445), (1.78, 2.16), (s * 1.38 - .1, s * 1.38 + .1), bevel=.012))
    return o


def wipers():
    o = []
    for s in (1, -1):
        z = s * .55
        x = lambda q, h: bow(q) - lean(h) + .03
        o.append(H.tube('wiper', [T.at(x(z, 1.05), 1.05, z), T.at(x(z - .22, 1.3), 1.32, z - .22), T.at(x(z - .33, 1.5) + .01, 1.5, z - .33)], .012, seg=3, smooth=1))
        o.append(H.tube('wiper', [T.at(x(z - .5, 1.24), 1.22, z - .47), T.at(x(z - .1, 1.8), 1.8, z - .17)], .014, seg=3, smooth=1))
        o.append(T.slab('spindle', (bow(z) - .02, bow(z) + .035), (1.03, 1.075), (z - .03, z + .03)))
    return o


def trimmings():
    o = [T.slab('hatch', (x - .36, x + .36), (2.9, 3.0), (-.34, .34), bevel=.02) for x in (-3.1, 1.6)]
    o.append(T.slab('pod', (.42, 3.48), (2.385, 2.765), (.94, 1.292), bevel=.014))
    o.append(T.slab('pod', (.40, 3.50), (2.735, 2.765), (1.2, 1.335), bevel=.006))
    for x0, x1 in ((-2.5, OFF[0]), (OFF[1], FRONT - .6), (-4.95, REAR - .6)):
        o.append(T.slab('rail', (x0 + .02, x1 - .02), (.985, 1.025), (HALF - .02, HALF + .016)))
    for x0, x1 in ((-2.5, FRONT - .6), (-4.95, REAR - .6), (FRONT + .6, 4.9)):
        o.append(T.slab('rail', (x0 + .02, x1 - .02), (.985, 1.025), (-HALF - .016, -HALF + .02)))
    # The engine breathes at the back and on the road's side.
    o.append(T.slab('grille', (TAIL - .03, TAIL + .02), (.58, 1.3), (-.72, .72), bevel=.012))
    o.append(T.slab('grille', (-4.85, -3.95), (.44, .93), (-HALF - .014, -HALF + .02), bevel=.006))
    o.append(T.slab('plate', (TAIL - .045, TAIL), (1.32, 1.44), (-.26, .26)))
    o.append(H.tube('exhaust', [T.at(-4.8, .3, -.8), T.at(-5.27, .27, -.8)], .045, seg=6))
    o.append(H.tube('aerial', [T.at(3.6, 2.9, -.5), T.at(3.3, 3.45, -.5)], .011, seg=3, smooth=1))
    for s, x in ((1, 4.72), (-1, 4.85)):
        o.append(T.slab('repeater', (x - .05, x + .05), (.86, .93), (s * HALF - .02, s * HALF + .03)))
    for s in (1, -1):
        z = s * 1.145
        o.append(wears(T.slab('winker', (5.09, 5.16), (.84, 1.02), (z - .055, z + .055), bevel=.01), 'amber_emit'))
        o.append(T.slab('rear_lamp', (TAIL - .025, TAIL + .03), (.74, 1.2), (s * .97 - .085, s * .97 + .085), bevel=.008))
    return o


def underneath():
    o = [T.slab('pan', (TAIL + .05, NOSE - .05), (.40, .44), (-HALF + .05, HALF - .05))]
    for z in (-.52, .52):
        o.append(T.slab('beam', (-4.9, 4.9), (.27, .40), (z - .045, z + .045)))
    for x in (-4.3, -1.9, -.9, .3, 1.4, 3.6, 4.6):
        o.append(T.slab('cross', (x - .04, x + .04), (.3, .40), (-1.15, 1.15)))
    for x, r in ((FRONT, .05), (REAR, .07)):
        o.append(H.tube('axle', [T.at(x, HUB, -.95), T.at(x, HUB, .95)], r, seg=6))
    o.append(shift(H.lathe('diff', [(0, -.2), (.13, -.13), (.17, 0), (.13, .13), (0, .2)], 8), REAR, HUB, 0))
    o.append(H.tube('shaft', [T.at(REAR - .15, .36, 0), T.at(-4.1, .38, 0)], .04, seg=5))
    o.append(T.slab('engine', (-4.95, -4.05), (.2, .42), (-.42, .42), bevel=.03))
    o.append(T.slab('tank', (-1.75, -.75), (.24, .42), (-1.1, -.62), bevel=.04))
    o.append(H.tube('air', [T.at(.45, .33, -.95), T.at(1.3, .33, -.95)], .1, seg=7))
    o.append(H.tube('air', [T.at(.45, .33, -.72), T.at(1.3, .33, -.72)], .1, seg=7))
    o.append(H.tube('pipe', [T.at(-4.2, .27, -.35), T.at(-3.75, .24, -.75), T.at(-3.5, .24, -.8), T.at(-4.7, .26, -.8)], .03, seg=4))
    return o


# ---------------------------------------------------------------- panes

def pane(w, h, seed=0, hopper=True, wiped=False):
    """Safety glass on a wet night with people breathing behind it. Alpha says how much of it you see."""
    W, Hh = max(8, round(w * 64)), max(8, round(h * 64))
    p = Pix(W, Hh)
    y, x = np.mgrid[0:Hh, 0:W].astype(float)
    a = np.full((Hh, W), 9.0)
    c = np.zeros((Hh, W, 3)) + rgb('#c9a56c')
    s = (x + y * .55 - W * .3) % (W * .9)                                      # two slanting streaks of street light
    a = np.where((s > W * .1) & (s < W * .19) | (s > W * .23) & (s < W * .26), 26, a)
    n = P.noise(np.dstack([x / 64 + seed * 3.7, y / 64, 0 * x]), .16, seed + 3)
    mist = (y / Hh - .70) / .30 + (n - .5) * .7
    a = np.where(mist > .28, 40, a)
    a = np.where(mist > .55, 74, a)
    a = np.where(mist > .86, 112, a)
    c = np.where(mist[..., None] > .28, rgb('#c08e50'), c)
    c = np.where(mist[..., None] > .86, rgb('#a87840'), c)
    if wiped:                                                                  # somebody looked out
        d = np.hypot((x - W * .56) / (W * .2), (y - Hh * .62) / (Hh * .24)) + (n - .5) * .5
        a = np.where(d < 1, 9, a)
    g = random.Random(seed)
    for _ in range(int(W * Hh / 420)):                                         # drops, and the way they went
        u, v, l = g.randrange(W), g.randrange(Hh), g.choice((1, 1, 2, 5, 9))
        a[max(0, v - l):v + 1, u] = 24
        if l > 1:
            c[v, u], a[v, u] = rgb('#f0d9a8'), 170
    p.a[..., :3], p.a[..., 3] = c, a
    if hopper:
        k = round(Hh * .27)
        p.rect(0, k, W, 2, '#6f6a5c').rect(0, k + 2, W, 1, '#1c1a18')
        p.rect(W // 2, 0, 2, k, '#57534a')
    return p


# ---------------------------------------------------------------- doors

LEAF_H = (.33, WAY_IN - .008)


def leaf(name, hinge, way, glass, sticker=None):
    """One leaf: hinge at x, reaching `way` from it. Its own place is the hinge's foot."""
    L = (OFF[1] - OFF[0]) / 2 - .012
    x0, x1 = (0.0, L) if way > 0 else (-L, 0.0)
    h0, h1 = 0.0, LEAF_H[1] - LEAF_H[0]
    z1, z0 = -.012, -.05
    pr = (x0 + .075, x1 - .075, .15, h1 - .1)
    F, n = Faces(), 12
    out = [(x0, h0), (x1, h0), (x1, h1), (x0, h1)]
    inn = rounded(*pr, .085)
    for z, s in ((z1, 1), (z0, -1)):
        for c in range(4):
            q = inn[c * 3:c * 3 + 3]
            F.add([(*out[c], z)] + [(*p, z) for p in q], (0, 0, s))
            nx = inn[(c * 3 + 3) % n]
            F.add([(*out[c], z), (*q[-1], z), (*nx, z), (*out[(c + 1) % 4], z)], (0, 0, s))
    m = np.array([(x0 + x1) / 2, h1 / 2])
    for i in range(n):
        a, b = inn[i], inn[(i + 1) % n]
        d = m - (np.array(a) + np.array(b)) / 2
        F.add([(*a, z1), (*b, z1), (*b, z0), (*a, z0)], (*d, 0))
    for i in range(4):
        a, b = out[i], out[(i + 1) % 4]
        d = (np.array(a) + np.array(b)) / 2 - m
        F.add([(*a, z1), (*b, z1), (*b, z0), (*a, z0)], (*d, 0))
    o = F.done('leaf')
    bar = H.tube('grab', [T.at(x0 + L * .5 - way * .2, .55, z0 - .05), T.at(x0 + L * .5 + way * .2, 1.25, z0 - .05)], .014, seg=4, smooth=1)
    g = plate('pane', [(pr[0], pr[2], -.03), (pr[1], pr[2], -.03), (pr[1], pr[3], -.03), (pr[0], pr[3], -.03)], glass.mat, glass.uv('door'))
    at = T.at(hinge, LEAF_H[0], HALF + .012)
    return name, o, bar, g, at


# ---------------------------------------------------------------- wheels

def wheel(front):
    """Built looking towards +h, laid down later. A front hub stands proud, a rear one is a dish."""
    if front:
        prof = [(.45, -.27), (.48, -.23), (.48, -.04), (.45, 0.0), (.32, .012), (.28, -.05), (.16, -.02), (.12, .04), (0, .05)]
    else:
        prof = [(.45, -.27), (.48, -.23), (.48, -.04), (.45, 0.0), (.32, .012), (.25, -.13), (.15, -.14), (.12, -.06), (0, -.04)]
    return H.lathe('wheel', prof, 14, smooth=35)


def paint_wheels(ws):
    s = Coat(ws, 64, rays=0)
    r = np.hypot(s.x, s.y)
    s.paint(fine('slate', 4), 1.6, form=2.2, dither=0)
    a = np.degrees(np.arctan2(s.y, s.x))
    tread = (r > .47)
    s.line(fine('slate', 4), 0, tread & (np.mod(np.floor(s.px(s.z)), 4) == 0))
    s.line(fine('slate', 4), 0, (r > .455) & (np.mod(a, 15) < 5))
    s.line(fine('slate', 4), 5.5, (r > .335) & (r < .352) & (s.nz > .4))
    rim = (r < .315) & (s.nz > -.5)
    s.paint(fine('bone', 4), 6.5, rim, form=4, dither=0)
    s.line(fine('bone', 4), 2.5, rim & (r > .255) & (r < .29) & (np.mod(a, 45) < 22) & (s.nz > .2))
    s.paint(fine('orange', 4), 7, rim & (r < .135), form=4, dither=0)
    s.line(fine('slate', 4), 3, rim & (np.abs(r - .175) < .022) & (np.mod(a, 36) < 15))
    n = s.blotch(.09, 5)
    s.line(fine('wood', 4), 4.5, rim & (n > .7))                                # brake dust
    s.line(fine('slate', 4), 4.4, (r > .36) & (r < .44) & (s.nz > .3) & (n > .74))
    s.done('wheels')


# ---------------------------------------------------------------- painting the outside

OR = fine('orange', 4)
SKIRT = fine(['#170f12', '#2b1518', '#47201b', '#6b3019', '#94451f', '#bd5c2b'], 4)
CREAM = fine(['#3d3a33', '#625c4e', '#8a806a', '#b0a387', '#cfc3a5', '#e6dcc0'], 4)
SL = fine('slate', 4)


# Too thin for a painting: ramp, value, how much the light does.
THIN = {'rubber': ('slate', 2.4, 3.2), 'gutter': ('slate', 10, 5), 'arch': ('slate', 2.6, 3), 'arm': ('slate', 2.4, 3), 'wiper': ('slate', 2, 3), 'spindle': ('slate', 2, 3), 'aerial': ('slate', 5, 3)}


def paint_outside(o):
    s = Coat(o, 64, T, rays=10, reach=.16)
    x, h, z = s.gx, s.z, s.gz
    up = s.nz > .5
    shell = s.of('shell')
    long = shell & (np.abs(s.ny) > .7)
    n, m = s.blotch(.5, 4), s.blotch(.12, 9)
    s.paint(OR, 10.5 + (n - .5) * 1.6, shell, form=3, contact=4, edge=3, dither=0)
    s.paint(SKIRT, 10 + (n - .5) * 3, shell & (h < .62), form=3, contact=4, edge=2, dither=0)
    # A cream line at the waist, and a thin dark one under it, all the way round.
    s.paint(CREAM, 13.5, shell & (h > 1.10) & (h < 1.196), form=2, contact=2, edge=0, dither=0)
    s.line(SKIRT, 8, shell & (h > 1.196) & (h < 1.21))
    # The front wears a bib: the line widens towards the middle.
    bib = shell & (s.nx > .5) & (h > .60 + np.abs(z) * .42) & (h < 1.10)
    s.paint(CREAM, 13, bib, form=2, contact=2, edge=1, dither=0)
    s.line(SKIRT, 8, shell & (s.nx > .5) & (h < 1.10) & (np.abs(h - (.60 + np.abs(z) * .42)) < .012))
    # Panels: a seam with light on its lower side, rivets along the skirt, flaps with two catches.
    def seam(where, d, light=True):
        s.line(SKIRT, 5, where & (np.floor(s.px(d)) == 0))
        if light:
            s.line(OR, 13, where & (np.floor(s.px(d)) == 1) & (h > .62))
    for q in (-4.45, -2.05, -.44, 1.04, 2.05, 3.05, 4.46, -1.2, .2, 3.62):
        seam(long & (h < SILL) & ((h < 1.09) | (h > 1.215)) & ((np.abs(q + 1.2) > .1) & (np.abs(q - .2) > .1) & (np.abs(q - 3.62) > .1) | (s.ny > 0)), x - q)
    seam(long & (h > HEAD - .01), np.mod(x, 1.45), False)
    s.line(SKIRT, 4, shell & (np.floor(s.px(h - .62)) == 0))
    s.line(SKIRT, 14, shell & (np.floor(s.px(h - .62)) == -1))
    rivet = shell & (np.mod(np.floor(s.px(s.along)), 8) == 0)
    s.line(OR, 14, rivet & long & (np.floor(s.px(h - .66)) == 0))
    s.line(SKIRT, 15, long & (np.floor(s.px(h - .40)) == 0) & (np.mod(np.floor(s.px(x)), 40) < 3))
    # Road dirt: thrown up behind each wheel, brushed along the skirt; rain runs from the gutter and the sills.
    for c in (FRONT, REAR):
        d = np.clip(1 - (c - .5 - x) / 1.5, 0, 1) * (x < c - .5)
        s.line(SKIRT, 8.5, long & (h < .32 + d * .42 + (m - .5) * .3))
        s.line(SKIRT, 6.5, long & (h < .30 + d * .24 + (m - .5) * .3))
    s.line(SKIRT, 6, shell & (h < .345 + (m - .5) * .12))
    run = s.blotch(.045, 7)
    s.line(OR, 8.4, long & (h > 1.21) & (h < SILL) & (run > .68))
    s.line(OR, 8.2, long & (h > .62) & (h < 1.10) & (P.noise(np.dstack([x, 0 * x, z]), .05, 3) > .8))
    s.line(OR, 8, long & (h > HEAD) & (P.noise(np.dstack([x, 0 * x, z]), .06, 6) > .7))
    # Doors have a dark frame. A step wears its edge pale.
    # Roof: old cream, seams across, a walkway of ribs, soot at the back, wet where it is flat.
    top = s.of('roof')
    s.paint(CREAM, 11.5 + (n - .5) * 3.2, top, form=3, contact=4, edge=2, dither=0)
    s.paint(OR, 10, top & (h < 2.62), form=3, contact=3, edge=1, dither=0)
    s.line(SKIRT, 8, top & (np.abs(h - 2.625) < .01) & ~up)
    for q in (-4.0, -2.2, -.4, 1.4, 3.2):
        s.line(CREAM, 6.5, top & (h > 2.63) & (np.floor(s.px(x - q)) == 0))
        s.line(CREAM, 15, top & (h > 2.63) & (np.floor(s.px(x - q)) == 1))
    for q in (-.62, -.42, .42, .62):
        s.line(CREAM, 14.5, top & up & (np.floor(s.px(z - q)) == 0) & (x > -4.6) & (x < 4.0))
        s.line(CREAM, 8, top & up & (np.floor(s.px(z - q)) == 1) & (x > -4.6) & (x < 4.0))
    s.line(CREAM, 8, top & (h > 2.63) & (P.noise(np.dstack([x * 3, z * .5, 0 * x]), .3, 2) > .72))
    s.line(CREAM, 6, top & (x < -3.9 + (m - .5) * 1.2) & (np.abs(z) < .8) & (n > .45))
    s.paint(OR, 11, s.of('dome'), form=3.4, contact=4, edge=3, dither=0)
    s.line(SL, 1.5, s.of('dome') & (s.nx > .7) & (h > 2.385) & (h < 2.73))
    s.paint(CREAM, 13, s.of('hatch'), form=4, contact=4, edge=4, dither=0)
    s.line(CREAM, 8, s.of('hatch') & up & (np.mod(np.floor(s.px(z)), 6) == 0) & (np.abs(z) < .28))
    s.paint(SL, 4.4, s.of('pod'), form=3, contact=3, edge=3, dither=0)
    s.paint(SL, 15, s.of('rail'), form=3, contact=2, edge=0, dither=0)
    s.line(SL, 9, s.of('rail') & (m > .7))
    s.paint(SL, 2.6, s.of('ear'), form=3, contact=1, edge=2, dither=0)
    s.paint(['#0a0f11', '#0f1618', '#161f22'], 1, s.of('house'), form=.7, dither=0)
    s.line('wood', .6, s.of('house') & (m > .6))
    s.paint(SL, 7.5, s.of('bumper'), form=4, contact=4, edge=3, dither=0)
    s.line(SL, 2, s.of('bumper') & (np.abs(h - .4) < .024))
    s.line(SL, 12, s.of('bumper') & (np.abs(np.abs(z) - .6) < .03) & (np.abs(h - .4) < .024))
    s.paint(SL, 15, s.of('chrome'), form=5, contact=1, edge=0, dither=0)
    s.paint(SKIRT, 7, s.of('grille'), form=3, contact=3, edge=4, dither=0)
    fins = s.of('grille') & (np.maximum(np.abs(s.nx), np.abs(s.ny)) > .7)
    s.line(SKIRT, 1, fins & (np.mod(np.floor(s.px(h)), 4) < 2) & (np.mod(np.floor(s.px(s.along)), 30) > 1))
    s.paint(CREAM, 16, s.of('plate'), form=1, dither=0)
    s.paint('wood', 1, s.of('exhaust'), form=1, dither=0)
    s.paint('amber', 2.2, s.of('repeater'), form=1, dither=0)
    s.paint(SL, 5, s.of('rear_lamp'), form=2, edge=3, dither=0)
    # What shines keeps its own light: paint it as bright as it is to look.
    lens = s.of('head_emit')
    s.flat('#ffe2a0', lens)
    for i, zz in enumerate((.8, -.8)):
        r = np.hypot(z - zz, h - .76)
        s.flat('#fff6d8', lens & (r < .055)).flat('#d9ad62', lens & (r > .092) & (r < .2))
        s.flat('#c98f42', lens & (r < .2) & (np.mod(np.floor(s.px(z - zz)), 4) == 0) & (r > .06))
    s.flat('#b98a4a', s.of('fog_emit')).flat('#d98a1f', s.of('amber_emit')).flat('#8f4d0e', s.of('amber_emit') & (np.mod(np.floor(s.px(h)), 3) == 0))
    wording.outside(s)
    s.done('bus')
    return s


def paint_under(o):
    s = Coat(o, 32, T, rays=8, reach=.25, floor=False)
    r = fine(['#0b1214', '#141e20', '#223032', '#36474a', '#50636a', '#75868a'], 4)
    s.paint(r, 6, form=-3.4, contact=6, edge=3, dither=0)
    s.paint(r, 10, s.of('beam', 'cross'), form=-4, contact=5, edge=3, dither=0)
    s.paint(r, 13, s.of('air', 'axle', 'diff', 'shaft'), form=-5, contact=4, edge=2, dither=0)
    s.paint(fine('orange', 4), 5, s.of('tank'), form=-3, contact=4, edge=2, dither=0)
    s.line('wood', 2.6, (s.blotch(.16, 3) > .68) & ~s.of('tank'))
    s.paint('wood', 2.2, s.of('pipe', 'engine'), form=-1, contact=1.2, edge=.6, dither=0)
    s.done('under')


# ---------------------------------------------------------------- all of it

def build():
    F = Faces()
    long_wall(F, 1, NEAR, [OFF, ON])
    long_wall(F, -1, AWAY, [])
    ends(F)
    shell = F.done('shell', 35)
    out = [shell, roof(), gutter(), dome()]
    houses = []
    for c in (FRONT, REAR):
        for s in (1, -1):
            a, b = arch_rubber(c, s)
            out += [a, b]
    out += [bumper(True), bumper(False), *mirrors(), *trimmings()]
    wipes = wipers()                     # the game turns them: each a node of its own
    for s in (1, -1):
        out += lamp('head', bow(.8) + .005, .76, s * .8, .125, 'head_emit')
        out += lamp('fog', 5.262, .4, s * .42, .06, 'fog_emit', seg=8)

    # Panes. Every one its own drawing, all on one sheet.
    art, spots = {}, []
    k = 0
    for s, panes in ((1, NEAR), (-1, AWAY)):
        for a, b in panes:
            put = side(s)
            out.append(rubber('rubber', (a, b, SILL, HEAD), put, (0, 0, s)))
            art[f'w{k}'] = pane(b - a - .08, HEAD - SILL - .08, k, b - a > .6, k in (2, 9))
            spots.append((f'w{k}', [put(u, v, -.02) for u, v in ((a + .04, SILL + .04), (b - .04, SILL + .04), (b - .04, HEAD - .04), (a + .04, HEAD - .04))], s))
            k += 1
    for s in (1, -1):
        put = lambda z, h, o=0.0: (bow(z) - lean(h) + o, h, s * z)
        out.append(rubber('rubber', (.03, .97, *SCREEN), put, (1, 0, 0), r=.12))
        art[f'f{s}'] = pane(.86, SCREEN[1] - SCREEN[0] - .08, 20 + s, False)
        q = [put(u, v, -.02) for u, v in ((.07, SCREEN[0] + .04), (.93, SCREEN[0] + .04), (.93, SCREEN[1] - .04), (.07, SCREEN[1] - .04))]
        spots.append((f'f{s}', q, -s))
        put = lambda z, h, o=0.0: (TAIL + lean(h) - o, h, s * z)
        out.append(rubber('rubber', (.05, .98, *BACK_PANE), put, (-1, 0, 0), r=.12))
        art[f'b{s}'] = pane(.85, BACK_PANE[1] - BACK_PANE[0] - .08, 30 + s, False)
        q = [put(u, v, -.02) for u, v in ((.09, BACK_PANE[0] + .04), (.94, BACK_PANE[0] + .04), (.94, BACK_PANE[1] - .04), (.09, BACK_PANE[1] - .04))]
        spots.append((f'b{s}', q, s))
    art['door'] = pane((OFF[1] - OFF[0]) / 2 - .17, WAY_IN - .33 - .26, 40, False)
    glass = Papers('pane_glass_emit', art)
    door_glass = Papers('pane_glass_two_emit', {'door': art['door']})
    panes = []
    for name, q, turn in spots:
        if turn < 0:
            q = [q[1], q[0], q[3], q[2]]
        panes.append(plate(name, q, glass.mat, glass.uv(name)))

    # Leaves: painted together, each leaving for its own hinge afterwards.
    leaves = [leaf('door_off_0', -.348, 1, door_glass), leaf('door_off_1', .948, -1, door_glass), leaf('door_on_0', 3.102, 1, door_glass), leaf('door_on_1', 4.398, -1, door_glass)]
    s = Coat([p for l in leaves[:2] for p in l[1:3]], 64, T, rays=8, reach=.1)
    s.paint(OR, 10, s.of('leaf'), form=3, contact=3, edge=3, dither=0)
    inn = s.of('leaf') & (np.abs(s.ny) > .7)
    s.paint(SL, 2, s.of('leaf') & (np.abs(s.ny) < .5), form=2, dither=0)
    L = (OFF[1] - OFF[0]) / 2 - .012
    ux = np.where(s.x > 0, s.x, s.x + L)
    e = np.minimum(np.minimum(ux - .075, L - .075 - ux), np.minimum(s.z - .15, LEAF_H[1] - LEAF_H[0] - .1 - s.z))
    s.line(SL, 2, inn & (e > -.034))
    s.line(SL, 5, inn & (np.floor(s.px(e + .034)) == 0) & (s.z < .2))
    s.line(SL, 1.4, inn & (np.minimum(ux, L - ux) < .017))
    s.line(SKIRT, 8, inn & (s.z < .075))
    s.line(OR, 14, inn & (s.z > .075) & (s.z < .092))
    s.paint(fine('amber', 4), 11, s.of('grab'), form=4, dither=0)
    s.done('doors')
    for a, b in ((0, 2), (1, 3)):
        for i in (1, 2):
            old = leaves[b][i]
            old.data = leaves[a][i].data.copy()

    ws = [wheel(True), wheel(False)]
    paint_wheels(ws)
    thin = [o for o in out if o.name.split('.')[0] in THIN]
    for o in thin + wipes:
        swatch(o, *THIN[o.name.split('.')[0]])
    paint_outside([o for o in out if o not in thin])
    low = underneath()
    paint_under(low)

    inside = cabin.build(sys.modules[__name__])

    # ------------------------------------------------ putting it together
    body = weld(out + low, 'body', origin=(0, 0, 0))
    top = [body]
    for n in (weld(panes, 'windows', origin=(0, 0, 0)), weld(inside, 'inside', origin=(0, 0, 0))):
        top.append(hang(n, body))
    for name, o, bar, g, at in leaves:
        o.name = 'part'
        d = weld([o, bar, g], name)
        d.location = at
        top.append(hang(d, body))
    for i, s in enumerate((1, -1)):
        # They swing about x, round the spindle.
        w = weld(wipes[i * 3:i * 3 + 3], f'wiper_{i}', origin=T.at(bow(s * .55), 1.052, s * .55))
        top.append(hang(w, body))
    dark = H.mat('board', color='#0c0a06')
    b = plate('board_side', [(.55, 2.43, 1.2955), (3.35, 2.43, 1.2955), (3.35, 2.71, 1.2955), (.55, 2.71, 1.2955)], dark)
    f = plate('board_front', [(5.2535, 2.415, .99), (5.2535, 2.415, -.99), (5.2535, 2.705, -.99), (5.2535, 2.705, .99)], dark)
    top += [hang(b, body), hang(f, body)]
    p = Pix(8, 24, '#5e1512')
    p.rect(1, 1, 6, 11, '#c4281a').rect(2, 2, 4, 4, '#ff5a3a').rect(1, 13, 6, 5, '#d98a1f').rect(1, 19, 6, 4, '#7a1d18')
    red = H.mat('tail_emit', p)
    for i, zz in enumerate((-.97, .97)):
        t = plate(f'tail_{i}', [(TAIL - .027, .76, zz - .065), (TAIL - .027, .76, zz + .065), (TAIL - .027, 1.18, zz + .065), (TAIL - .027, 1.18, zz - .065)], red)
        top.append(hang(t, body))
    spots = [(0, 1, REAR, -1), (1, 1, REAR, 1), (2, 0, FRONT, -1), (3, 0, FRONT, 1)]
    root = H.empty('bus')
    for i, kind, x, s in spots:
        w = lay(ws[kind], name=f'wheel_{i}')
        face_z(w, s)
        w.data.transform(Matrix.Translation(Vector((0, -s * .135, 0))))
        w.location = T.at(x, HUB, s * 1.085)
        hang(w, root)
        top.append(w)
    for w in ws:
        bpy.data.objects.remove(w)
    hang(body, root)
    return [root]


if __name__ == '__main__':
    H.begin()
    from mathutils import Matrix, Vector
    (ship if 'ship' in ARGS else trial)('bus', build())
