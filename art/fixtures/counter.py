"""The counter.   python tools/native/bl.py art/fixtures/counter.py [7] [flap] [quick] [ship]

A joiner built it, badly paid, some time in the seventies: a boarded front, a laminate top
with a hardwood edge, and a glass case for sweets because children wait at that height.
Everything since then was put on it, stuck to it or slid under its sheet of glass.

It stands as it does in the game: customers on +x, the clerk on -x, one end towards the
camera. Coordinates here are the game's own; the origin is the middle of the footprint."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prints
from kit import *
from peek import Shot, peek
from things import make

LONG = 7 if '7' in ARGS else 5
FLAP = 'flap' in ARGS
QUICK = 'quick' in ARGS
NAME = 'counter' + ('_7' if LONG == 7 else '') + ('_flap' if FLAP else '')
Z0, Z1 = 1 + FLAP, 1 + LONG
T = Tiles(1.5, 1 + LONG / 2)

# Heights and planes, in game axes.
TOP, UNDER = 1.005, .95
STAFF, EDGE = 1.045, 1.91      # the edges of the top
FACE = 1.84                    # the front of the joinery
NOSE = .036                    # how wide the hardwood edge is
SPOTS = [1.8 + i * (LONG - 2) / (3 if LONG == 7 else 2) for i in range(4 if LONG == 7 else 3)]
# Cream once. Under these tubes a pale top is the brightest thing in the shop, so it is not.
LAMINATE = ['#4a4438', '#8a8371', '#b1aa94', '#d2ccb4', '#ebe6d2']
BAYS = {(5, 0): 'b1 s2 b2', (5, 1): 'b1 s2 b1', (7, 0): 'b1 s2 b1 s2 b1', (7, 1): 'b1 s2 b1 s1 b1'}[LONG, int(FLAP)]


def bays():
    z = Z0
    for b in BAYS.split():
        yield b[0], z, z + int(b[1])
        z += int(b[1])


# ---------------------------------------------------------------- the top

def inset(P2, d):
    """A closed outline (counter-clockwise from above), moved inwards by d."""
    out = []
    for i, p in enumerate(P2):
        a, b = Vector(P2[i - 1]), Vector(P2[(i + 1) % len(P2)])
        p = Vector(p)
        u, w = (p - a).normalized(), (b - p).normalized()
        n1, n2 = Vector((-u.y, u.x)), Vector((-w.y, w.x))
        out.append(p + (n1 + n2) / (1 + n1.dot(n2)) * d)
    return out


def slab_top(corners, tag=''):
    """Laminate let into a hardwood edge, the edge a hair proud of it."""
    ol = [Vector(T.at(x, 0, z)[:2]) for x, z in corners]
    n = len(ol)
    lam = H.mesh('laminate' + tag, [(*p, TOP) for p in inset(ol, NOSE)], [tuple(range(n))])
    rings = [(ol, UNDER - .004), (ol, TOP - .01), (inset(ol, .011), TOP + .004), (inset(ol, NOSE - .006), TOP + .004), (inset(ol, NOSE), TOP)]
    v, f = [], []
    for k, (r, h) in enumerate(rings):
        v += [(*p, h) for p in r]
        if k:
            a, b = (k - 1) * n, k * n
            f += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    return [lam, H.mesh('nosing' + tag, v, f), H.mesh('underside' + tag, [(*p, UNDER) for p in ol], [tuple(range(n))[::-1]])]


def top():
    c, e = .085, .05
    return slab_top([(STAFF, Z1), (EDGE - c, Z1), (EDGE, Z1 - c), (EDGE, Z0 + e), (EDGE - e, Z0), (STAFF, Z0)])


# ---------------------------------------------------------------- the joinery

def joinery():
    """Frame and panel, all of it the player's colour."""
    out = []
    s = lambda name, x, h, z, bevel=0.0: out.append(T.slab(name, x, h, z, bevel=bevel))
    back = FACE - .035
    a, b = Z0 + .06, Z1 - .06
    for kind, z, y in bays():
        z, y = max(z, a + .05), min(y, b - .05)
        lo, hi = (.23, .88) if kind == 'b' else (.255, .86)
        s('rail', (back, FACE), (.02, lo), (z, y), .006)
        s('rail', (back, FACE), (hi, UNDER), (z, y), .006)
        if kind == 'b':
            s('board', (back, FACE - .016), (lo, hi), (z, y))
    for q in sorted({q for _, z, y in bays() for q in (z, y) if a + .1 < q < b - .1} | {q for k, z, y in bays() for q in range(z + 1, y) if k == 'b'}):
        s('stile', (back, FACE), (.02, UNDER), (q - .03, q + .03), .006)
    for q in (a + .026, b - .026):
        s('stile', (FACE - .05, FACE + .004), (.02, UNDER), (q - .03, q + .03), .009)
    for z, d in ((b, 1), (a, -1)):
        q, r = sorted((z, z - d * .035)), sorted((z - d * .016, z - d * .035))
        s('rail', (1.155, FACE - .05), (.02, .2), q, .006)
        s('rail', (1.155, FACE - .05), (.88, UNDER), q, .006)
        s('board', (1.12, FACE - .02), (.2, .88), r)
        s('stile', (1.1, 1.158), (.02, UNDER), q, .006)
    return out


def carcass():
    """What the clerk sees: chipboard with a white skin, shelves, the backs of things. And the
    kick plate, which everyone else sees."""
    out = []
    s = lambda name, x, h, z, bevel=0.0: out.append(T.slab(name, x, h, z, bevel=bevel))
    a, b = Z0 + .1, Z1 - .1
    s('plinth', (1.14, FACE - .06), (0, .1), (Z0 + .11, Z1 - .11))
    s('shelf', (1.1, FACE - .035), (.1, .12), (a, b))
    s('kick', (FACE - .004, FACE + .009), (.03, .175), (Z0 + .12, Z1 - .12), .004)
    for kind, z, y in bays():
        z, y = max(z, a), min(y, b)
        s('back', (1.56, 1.58) if kind == 's' else (1.785, 1.805), (.12, UNDER), (z, y))
        s('shelf', (1.12, 1.56 if kind == 's' else 1.785), (.52, .54), (z, y))
        for q in range(math.ceil(z + .01), math.ceil(y)):
            s('upright', (1.105, 1.56 if kind == 's' else 1.785), (.12, UNDER), (q - .01, q + .01))
        if kind == 's':
            s('case', (1.58, FACE - .02), (.235, .255), (z, y))
            s('case', (1.58, FACE - .05), (.545, .557), (z + .03, y - .03))
            for q in (z + .02, y - .02):
                s('case', (1.58, FACE - .03), (.255, .86), (q - .008, q + .008))
    return out


def glazing():
    """The sweets case: aluminium angle and one pane to each tile."""
    metal, panes = [], []
    s = lambda name, x, h, z: metal.append(T.slab(name, x, h, z))
    for kind, z, y in bays():
        if kind != 's':
            continue
        n = y - z
        s('alu', (FACE - .02, FACE + .004), (.255, .281), (z + .03, y - .03))
        s('alu', (FACE - .02, FACE + .004), (.834, .86), (z + .03, y - .03))
        for i in range(n + 1):
            q = min(max(z + i, z + .042), y - .042)
            s('alu', (FACE - .02, FACE + .007), (.281, .834), (q - .013, q + .013))
        for i in range(n):
            c = [T.at(FACE - .006, h, q) for h, q in ((.281, z + i + 1), (.281, z + i), (.834, z + i), (.834, z + i + 1))]
            panes.append(H.mesh('pane', c, [(0, 1, 2, 3)], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)]))
    return metal, panes


def pane_art():
    """Glass at the height of a child's hands."""
    p = Pix(48, 28, ('mint', 3))
    p.a[..., 3] = 22
    g = random.Random(12)
    for i in range(48):                                        # what the ceiling leaves on it
        for j in range(28):
            if 0 <= i + j * .9 - 30 < 6 or 0 <= i + j * .9 - 39 < 2:
                p.a[j, i] = (*rgb(('mint', 5)), 44)
    smear = (*rgb(('mint', 4)), 70)
    for cx, cy, a in ((12, 21, 78), (18, 22, 70)):              # two small hands, and where one of them slid
        p.a[cy - 1:cy + 2, cx - 1:cx + 3] = (*smear[:3], a)
        for k, up in enumerate((2, 3, 3, 2)):
            p.a[cy - 1 - up, cx - 2 + k + (k > 1)] = (*smear[:3], a)
    for i in range(7):
        p.a[21 + i // 3, 36 + i:38 + i] = (*smear[:3], 60 - i * 4)
    p.a[26:, :, 3] = 54
    return p


def sweets(paper):
    """Two shelves pressed against the glass, one gap that nobody has filled."""
    g = random.Random(21 + LONG)
    out = []
    names = list(prints.SWEETS)
    for kind, z, y in bays():
        if kind != 's':
            continue
        for level, h in ((0, .255), (1, .557)):
            q, last = z + .07, None
            while q < y - .2:
                w = g.choice((.2, .235, .27))
                w = min(w, y - .06 - q)
                k = g.choice([n for n in names if n != last])
                last = k
                mid = q + w / 2
                r = g.random()
                if r < .1 and level == 0:
                    pass                                       # sold out
                elif r < .3:
                    for n, c in enumerate((mid - .055, mid + .058)):
                        out += jar(paper, 'jar_' + 'ab'[(n + level) % 2], T.at(1.75, h, c), n)
                else:
                    d, x = .13, FACE - .032 - .065
                    o = paper.carton('box', w - .02, d, .07, k + '_front', k + '_top', k + '_side')
                    card = paper.sheet('card', k + '_card', w=w - .02, h=.115 + .02 * (g.random() < .4), at=(0, 0, 0))
                    card.data.transform(Matrix.Translation((0, d / 2, .1)) @ Matrix.Rotation(math.radians(80), 4, 'X'))
                    m = Matrix.Translation(T.at(x, h, mid)) @ Matrix.Rotation(math.radians(90 + g.uniform(-5, 5)), 4, 'Z')
                    for p in (o, card):
                        p.data.transform(m)
                    out += [o, card]
                t = paper.upright('tick', 'tick', T.at(FACE - .028, h + .02, mid), face=90, w=.07, h=.032)
                out.append(t)
                q += w + g.choice((.012, .02, .035))
    return out


def jar(paper, k, at, seed):
    o = H.lathe('jar', [(.05, 0), (.052, .15), (.04, .165)], 8, at=at)
    H.only([o])
    uv = o.data.uv_layers.new(name='UVMap').data
    (a, c), _, (b, d), _ = paper.uv(k)
    for l in o.data.loops:
        v = o.data.vertices[l.vertex_index].co - Vector(at)
        t = (math.atan2(v.x, -v.y) / math.tau) % 1
        uv[l.index].uv = (a + (b - a) * t, c + (d - c) * min(1, v.z / .165))
    for p in o.data.polygons:                                  # no face may run backwards round the seam
        us = [uv[i].uv.x for i in p.loop_indices]
        if max(us) - min(us) > (b - a) / 2:
            for i in p.loop_indices:
                if uv[i].uv.x < (a + b) / 2:
                    uv[i].uv.x += b - a - 1e-4
                uv[i].uv.x = min(uv[i].uv.x, b)
    o.data.materials.append(paper.mat)
    lid = paper.carton('lid', .085, .085, .028, 'lid', at=Vector(at) + Vector((0, 0, .16)))
    return [o, lid]


# ---------------------------------------------------------------- paint

def paint_tint(objs, near):
    s = Coat(objs, BIG, T, near=near, rays=10 if QUICK else 20, reach=.16)
    s.paint(TINT, 4.7, form=.7, contact=2.4, edge=1.5, dither=0)
    b = s.of('board')
    # Boards are wide, so that each is more than five pixels in play, and joints are two
    # texels, dark then light, so that they survive being drawn at half width.
    i, r, d = s.boards(.19, seed=3, start=.05)
    s.paint(TINT, 4.2 + r * .22, b, form=.5, contact=2.6, edge=.3, dither=0)
    s.line(TINT, 2.3, b & (d < 1.5))
    s.line(TINT, 5.2, b & (d >= 1.5) & (d < 3) & (s.z > .3))
    up = s.on & (s.z > .3) & (s.z < .9)
    s.wear(TINT, 6.6, .3, up, scale=.07, seed=5)
    for z in SPOTS:                                            # knees and buckles, where people are kept waiting
        k = np.exp(-((s.gz - z) / .2) ** 2) * np.exp(-((s.z - .56) / .16) ** 2)
        s.line(TINT, 5.0, s.on & (s.nx > .8) & (k + s.blotch(.03, 6) * .7 > 1.22))
    s.line(TINT, 1.2, s.on & (s.z < .04))
    m = s.done('tint_panel')
    for v in m.values():
        tintable(v)
    return s


def paint_body(objs, near):
    s = Coat(objs, BIG, T, near=near, rays=10 if QUICK else 24, reach=.16)
    s.paint('bone', 2, dither=0)
    laminate(s)
    n = s.of('nosing', 'nosing_f')
    s.paint('wood', 2.7, n, form=1.0, contact=.8, edge=.9, dither=0)
    i, r, d = s.boards(.62, seed=8, axis=s.gz)
    s.line('wood', 1.2, n & (d < 1) & (np.abs(s.nx) > .3))                       # scarfed out of short lengths
    for z in SPOTS:                                            # bags come over the edge here
        k = np.exp(-((s.gz - z + .03) / .27) ** 2)
        m = n & (s.gx > 1.86) & (s.z > .97)
        s.paint('wood', 4.1, m & (k + s.blotch(.05, 2) * .55 > .8), form=.8, contact=.4, edge=.5, dither=0)
        s.paint('wood', 5, m & (k + s.blotch(.03, 3) * .5 > 1.18), form=.4, edge=.2, dither=0)
    s.paint('wood', 1.2, s.of('underside', 'underside_f'), form=.3, dither=0)
    s.paint('slate', .7, s.of('plinth'), contact=.8, edge=.3, dither=0)
    kick(s)
    s.paint('slate', 3.5, s.of('alu'), edge=1.0, form=.7, dither=0)
    s.paint('amber', 1.9, s.of('hinge', 'keep'), form=1, edge=1.5, dither=0)
    c = s.of('case')
    s.paint('petrol', 2.2, c, contact=1.3, edge=.7, dither=0)
    w = s.of('shelf', 'upright', 'back')
    s.paint('putty', 3.1, w, form=.6, contact=2.0, edge=.5, dither=0)
    s.line('wood', 2.6, s.of('shelf', 'upright') & (s.nx < -.8))                 # the raw edge where the skin came off
    s.done('counter')
    return s


def laminate(s):
    """Linoleum green once. Now the colour of whatever has been slid across it."""
    m = s.of('laminate', 'laminate_f')
    f = fine(LAMINATE, 4)
    x, z = s.gx, s.gz
    lane = sum(np.exp(-((z - q) / .3) ** 2 - ((x - 1.62) / .36) ** 2) for q in SPOTS)
    till = np.exp(-((z - Z0 - .75) / .5) ** 2 - ((x - 1.1) / .12) ** 2)
    v = 4.3 + 1.5 * lane + .9 * till + (s.blotch(.55, 3) - .5) * 1.3
    s.paint(f, v, m, form=0, contact=5.5, edge=0, dither=1)
    b = s.blotch(.09, 9)
    s.line(f, 3.3, m & (b > .8) & (lane < .3))                                   # stains nobody can date
    o = Z0 - 1
    # a bigger till stood here for twenty years: its place is cleaner, and it has an outline
    r = m & (x > 1.13) & (x < 1.74) & (z > 1.05 + o) & (z < 1.8 + o)
    s.paint(f, 6.2, r, form=0, contact=5.5, edge=0, dither=0)
    e = np.minimum.reduce([s.px(x - 1.13), s.px(1.74 - x), s.px(z - 1.05 - o), s.px(1.8 + o - z)])
    s.line(f, 2.6, r & (e < 1.2) & (s.blotch(.12, 4) > .3))
    seam = Z0 + 2.44                                           # laminate comes in eight-foot sheets
    s.line(f, 1.2, m & (np.abs(s.px(z - seam)) < 1))
    s.line(f, 7.2, m & (s.px(z - seam) >= 1) & (s.px(z - seam) < 2) & (s.blotch(.1, 5) > .35))
    chip = m & (np.hypot((z - seam) * 1.4, x - 1.79) < .035)
    s.line('wood', 2, chip)
    for q in SPOTS:
        s.scratches(9, m & (np.abs(z - q) < .3) & (x > 1.35), x, z, f, 6.6, (.06, .34), .3, seed=int(q * 10))
        s.scratches(4, m & (np.abs(z - q) < .3) & (x > 1.35), x, z, f, 2.8, (.05, .2), .5, seed=int(q * 10) + 1)
    # eleven years, counted at the edge where she stood
    q = (SPOTS[1] + SPOTS[2]) / 2 + (.62 if LONG == 5 else .52)
    k = np.floor(s.px(z - q) + .5).astype(int)
    j = m & (x > 1.095) & (x < 1.165)
    n = np.array([0, 2, 4, 6, 11, 13, 15, 17, 22])
    s.line(f, 8, j & np.isin(k, n))
    for a in (-1, 10):
        t = (x - 1.095) / .07
        s.line(f, 8, j & (np.abs(s.px(z - q) - (a + 9 * t)) < .9))
    for a, c in ((1.80, .19), (1.765, .12), (1.83, .33)):                        # cigarettes, from when you could
        s.line('wood', .8, m & (np.hypot((x - a) * .7, z - (Z1 - .28 - c)) < .017))
    for a, c in ((1.3, .9), (1.42, .62)):                      # glue where a notice used to be
        s.line(f, 2.2, m & (np.abs(x - a) < .035) & (np.abs(z - Z1 + c) < .018))


def kick(s):
    k = s.of('kick')
    f = fine('slate', 3)
    s.paint(f, 7.8, k, form=1.2, contact=2, edge=2.6, dither=0)
    s.line(f, 6.4, k & (np.mod(s.gz + 10, 1.22) < .018))
    g = random.Random(4)
    for z in SPOTS:
        for _ in range(9):
            a, h, w = z + g.gauss(0, .17), g.uniform(.05, .14), g.uniform(.02, .07)
            s.line(f, g.choice((2.4, 2.4, 3.6)), k & (s.nx > .5) & (np.abs(s.gz - a) < w) & (np.abs(s.z - h - (s.gz - a) * g.choice((.4, -.3, .1))) < .009))
        s.line(f, 9.6, k & (np.hypot((s.gz - z - .2) * .6, s.z - .1) < .022))                 # a dent


# ---------------------------------------------------------------- putting things in their places

def stand(o, x, z, face=0.0, h=TOP):
    """face: 0 looks towards the camera side, 90 at the customers, -90 at the clerk."""
    o.location, o.rotation_euler = T.at(x, h, z), (0, 0, math.radians(face))
    return o


def furnish():
    """Everything that stands on it. Keep .3 of a tile either side of each customer clear on
    their half, and keep anything taller than a hand away from the clerk's edge there."""
    big = make('till', ['till', 'pole'], 8 if QUICK else 16)
    bits = make('things', ['scanner', 'reader', 'printer', 'mat', 'pens', 'mug', 'bell', 'dogs', 'gum', 'spike', 'cloth', 'rolls', 'bags', 'cushion', 'lost'], 8 if QUICK else 16)
    a = {**big, **bits}
    p = {k: v[0] for k, v in a.items()}
    g1 = (SPOTS[1] + SPOTS[2]) / 2                             # the long gap between two customers
    e = Z1 - .38                                               # beyond the last one
    if FLAP:                                                   # the same company, pushed up closer to the till
        pl = dict(till=(1.41, 2.4, -48), pole=(1.73, 2.6, 28), printer=(1.2, 3.02, -62), scanner=(1.47, 2.88, 22), reader=(1.8, 2.82, 76), mat=(1.73, 3.07, 86), spike=(1.15, g1 + .55, 20))
    else:
        pl = dict(till=(1.41, 1.43, -48), pole=(1.8, 1.15, 28), printer=(1.2, 2.42, -58), scanner=(1.37, 2.12, 24), reader=(1.78, 2.2, 74), mat=(1.72, 2.52, 86), spike=(1.17, 2.76, 20))
    pl.update(mug=(1.17, g1 + .2, 70), pens=(1.2, g1 + .38, 10), gum=(1.73, g1 + .38, 58), bell=(1.7, e + .06, 40), dogs=(1.76, e - .16 if LONG == 5 else e - .1, 48), cloth=(1.26, e + .02, 24))
    for k, (x, z, f) in pl.items():
        stand(p[k], x, z, f)
    b = 4
    stand(p['bags'], 1.3, Z0 + .52, -90, .54)
    stand(p['rolls'], 1.32, Z0 + .5, -84, .12)
    stand(p['cushion'], 1.31, b + .42, -96, .54)
    stand(p['lost'], 1.36, b + 1.45, -90, .12)
    bpy.context.view_layer.update()
    # leads
    t = p['till'].matrix_world
    back = lambda x, y, h: t @ Vector((x, y, h))
    r = p['reader'].matrix_world @ Vector((0, .09, .03))
    end = back(.2, .2, .05)
    pts = [r, r + Vector((-.05, .03, -.012))]
    for i in range(1, 6):
        k = i / 6
        q = pts[1].lerp(end, k)
        pts.append(Vector((q.x + .028 * math.sin(k * 9), q.y + .02 * math.cos(k * 7), TOP + .01)))
    pts.append(end)
    lead = [cord('lead', pts, .0095)]
    s = p['scanner'].matrix_world @ Vector((0, .055, .012))
    q = p['printer'].matrix_world @ Vector((.03, .11, .03))
    lead.append(cord('lead', [s, T.at(1.24, TOP + .009, T.back(s)[2] - .02), T.at(1.06, TOP + .009, T.back(s)[2] - .1), T.at(1.036, TOP - .03, T.back(s)[2] - .11), T.at(1.034, .6, T.back(s)[2] - .11)], .0085, 4, curly=False))
    lead.append(cord('lead', [q, q + Vector((-.02, .05, -.02)), T.at(1.036, TOP + .009, T.back(q)[2] - .1), T.at(1.034, .62, T.back(q)[2] - .1)], .0085, 4, curly=False))
    return a, weld(lead, 'leads')


def papers(paper):
    out = [paper.upright('notice', 'notice', T.at(1.47, .545, Z1 - .057), face=0, w=30 / SOUTH[0], h=28 / SOUTH[1])]
    g1 = (SPOTS[1] + SPOTS[2]) / 2
    flat = lambda k, x, z, face, h=.003, **kw: out.append(paper.sheet('under', k, at=T.at(x, TOP + h, z), turn=face, **kw))
    a = g1 - .2
    # what lies under her sheet of glass
    flat('prices', 1.66, a, 88)
    flat('timetable', 1.36, a - .2, 12)
    flat('postcard', 1.35, a + .06, -14)
    flat('note_a', 1.53, a - .25, 40)
    flat('note_b', 1.46, a + .13, -62, .0036)
    flat('drawing', 1.3, a + .2, 6, .0036)
    flat('lottery', 1.5, a - .06, 104, .0036)
    # and what is only hers to read
    flat('use_hip', 1.115, 1.84 if not FLAP else 2.84, -78, curl=.05, n=2)
    if FLAP:
        flat('ring_ana', 1.165, a - .22, -96, .0095, curl=.04, n=2)              # on the corner of the glass
        out.append(paper.upright('under', 'crew', T.at(1.551, .56, 1.0352), face=0, w=19 / GATE[0], h=15 / GATE[1]))
    else:
        flat('ring_ana', 1.13, 2.03, -99, curl=.04, n=2)
    # stuck there one at a time by people with an orange in one hand and a bus to wait for
    g = random.Random(17)
    for i, c in enumerate(('fruit_a', 'fruit_b', 'fruit_a', 'fruit_c', 'fruit_a', 'fruit_b', 'fruit_a')):
        z = SPOTS[-1] + .16 + .062 * i + g.uniform(-.012, .012)
        out.append(paper.upright('under', c, T.at(FACE + .003 - (.014 if abs((z % 1) - .5) < .46 else 0), .72 + g.uniform(-.035, .035), z), face=90, w=.044, h=.034))
    return out, a


def glass_sheet(a):
    """Six millimetres of it, with a corner gone."""
    x0, x1, z0, z1 = 1.18, 1.83, a - .37, a + .3
    c = [T.at(x, TOP + .008, z) for x, z in ((x0, z1), (x1 - .06, z1), (x1, z1 - .035), (x1, z0), (x0, z0))]
    p = Pix(48, 48, ('mint', 3))
    p.a[..., 3] = 8
    for i in range(48):
        for j in range(48):
            if 0 <= i + j - 40 < 9 or 0 <= i + j - 54 < 3:
                p.a[j, i] = (*rgb(('mint', 5)), 24)
    uv = [((v.x - c[0].x) / (x1 - x0), (v.y - c[0].y) / (z1 - z0)) for v in c]
    o = H.mesh('sheet', c, [(0, 1, 2, 3, 4)], uvs=uv, mat=H.mat('sheet_glass', p))
    rim = []
    for i in range(5):
        u, w = c[i], c[(i + 1) % 5]
        n = (w - u).normalized().cross(Vector((0, 0, 1))) * -.011
        rim.append(H.mesh('rim', [u - Vector((0, 0, .008)), w - Vector((0, 0, .008)), w, u, w + n, u + n], [(0, 1, 2, 3), (3, 2, 4, 5)]))
    return o, rim


def flap():
    """A piece of the same top on brass hinges, and what is left of the counter's old end,
    which it rests on. With the flap up that end faces the camera, so it is joinery too."""
    c = [(STAFF + .02, 1.992), (EDGE - .01, 1.992), (EDGE - .01, 1.05), (EDGE - .06, 1.0), (STAFF + .02, 1.0)]
    parts = slab_top(c, '_f')
    hinge = [T.slab('hinge', (x - .045, x + .045), (TOP + .001, TOP + .009), (1.955, 1.991)) for x in (1.2, 1.74)]
    s = lambda name, x, h, z, bevel=.006: T.slab(name, x, h, z, bevel=bevel)
    z, y = (1.0, 1.05), (1.007, 1.043)
    post = [s('stile', (1.1, 1.158), (.02, UNDER), z), s('stile', (FACE - .054, FACE + .004), (.02, UNDER), z), s('rail', (1.155, FACE - .05), (.02, .2), y),
            s('rail', (1.155, FACE - .05), (.88, UNDER), y), s('board', (1.14, FACE - .04), (.2, .88), (1.017, 1.033), 0)]
    keep = [s('keep', (1.42, 1.52), (.892, .938), (1.043, 1.05), 0), s('keep', (1.44, 1.5), (.905, .925), (1.05, 1.064), 0)]
    return parts, hinge, post, keep


def build():
    H.begin()
    kit_, leads = furnish()
    heads = [v[0] for v in kit_.values()]
    paper = Papers('papers', {**prints.counter_sheet(), **({'crew': prints.crew()} if FLAP else {})})
    shop = Papers('sweets_emit', prints.sweets_sheet())
    sheets, a = papers(paper)
    sheet, rim = glass_sheet(a)
    t, j, c = top(), joinery(), carcass()
    metal, panes = glazing()
    f, hinge, post, keep = flap() if FLAP else ([], [], [], [])
    goods = sweets(shop)
    heavy = [o for k, v in kit_.items() for o in v if k in ('till', 'pole', 'scanner', 'reader', 'printer', 'mat', 'pens', 'mug', 'bell', 'dogs', 'gum', 'spike', 'cloth', 'rolls', 'bags', 'cushion', 'lost')]
    sa = paint_tint(j + post, t + c + metal)
    for o in rim:
        o.name = 'rim'
    body = t + c + metal + keep + f + hinge + rim
    s = paint_body(body, j + heavy)
    print('PANELS', sa.w, sa.h, round(sa.used, 2), 'BODY', s.w, s.h, round(s.used, 2))
    pane = H.mat('case_glass', pane_art())
    for o in panes:
        o.data.materials.append(pane)
    strip = H.mat('strip_emit', color='#b0762a')
    tubes_ = [T.slab('strip', (FACE - .045, FACE - .022), (.842, .856), (z + .08, y - .08), mat=strip) for k, z, y in bays() if k == 's']
    out = [weld(t + c + metal + keep + rim, 'counter'), weld(j + post, 'panels'), weld(goods, 'sweets'), weld(tubes_, 'strip'), weld(panes, 'case'), weld([sheet], 'glass_sheet'), weld(sheets[:1], 'notice'), weld(sheets[1:], 'papers_flat'), leads]
    if FLAP:
        out.append(weld(f + hinge, 'flap', origin=T.at(1.5, TOP, 1.995)))
    e = lambda n, x, h, z: out.append(H.empty(n, T.at(x, h, z)))
    for i, z in enumerate(SPOTS):
        # the first customer stands at the flap: their things go on what stays put when it is up
        e(f'serve_{i}', *((1.74, TOP, 2.15) if FLAP and i == 0 else (1.69, TOP, z)))
    m = T.back(kit_['mat'][0].location)
    e('money', m[0], TOP + .016, m[2])
    sc = T.back(kit_['scanner'][0].location)
    e('scan', sc[0] + .1, TOP + .05, sc[2] + .2)
    e('bag', 1.3, TOP, (SPOTS[0] + SPOTS[1]) / 2 + .33 if not FLAP else SPOTS[1] - .02)
    for i, (k, z, y) in enumerate(b for b in bays() if b[0] == 's'):
        e(f'light_{i}', FACE - .06, .8, (z + y) / 2)
    bpy.context.view_layer.update()
    return out + heads


if __name__ == '__main__':
    all_ = build()
    mid = (SPOTS[1] + SPOTS[2]) / 2
    peek(NAME, all_, [
        Shot('play', None, k=3), Shot('till end', T.at(1.5, 1.05, Z0 + .95), 28, 35, 1.9, 6), Shot('near end', T.at(1.5, .75, Z1 - .5), 28, 35, 2.0, 6),
        Shot('sweets', T.at(1.84, .55, 3), 70, 18, 1.1, 4, 128, 2.3), Shot('desk', T.at(1.5, 1, mid), 28, 48, 1.1, 5, 128, 1.4), Shot('staff', T.at(1.1, .6, Z0 + 2.4), -72, 20, 1.5, 3, 96, 5.0), Shot('title', T.at(1.5, .8, Z0), 192, 5, 1.6, 5, 90)])
    if FLAP:
        q = next(o for o in all_ if o.name == 'flap')
        q.rotation_euler.x = math.radians(92)
        peek(NAME + '_up', all_, [Shot('play', None, k=3), Shot('gate', T.at(1.5, .8, 1.7), 28, 35, 2.4, 6)])
        q.rotation_euler.x = 0
        bpy.context.view_layer.update()
    print(H.stats(all_))
    if 'ship' in ARGS:
        ship(NAME, all_)
    else:
        trial(NAME, all_)
