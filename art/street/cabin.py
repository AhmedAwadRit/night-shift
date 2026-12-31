"""Inside the bus: floor and step wells, lining, the curved white ceiling with its warm lamps,
seats in pairs, poles and straps, the driver's place, and the people who are not getting off here.

All of it shines by itself (inside_emit), as its lamps would light it, so every colour here goes
through lit(): the house ramp as it looks under a tired yellow bulb. The shop must stay brighter."""
from street import *
from street import Skinned as Coat
from street import Faces, H, P, Pix, T, face_x, drop_faces, fine, lay, marks, math, np, random, weld
from pix import RAMP, rgb

LINE = 1.17                   # inner side of the walls
CEIL = [(1.17, 2.36), (1.09, 2.50), (.8, 2.60), (0, 2.635)]
WELL = (.42, .80)             # the two risers of the steps
STEP = (.33, .525)
DECK = -3.75                  # the floor is higher over the engine
BACK, DIM = (.29, .72), .97
# x, how much higher than the floor, for each side. Those higher sit on the wheel boxes.
ROWS = {-1: [(-3.35, .14), (-2.65, .14), (-1.88, 0), (-1.12, 0), (-.36, 0), (.40, 0), (1.16, 0), (2.5, .14)], 1: [(-3.35, .14), (-2.65, .14), (-1.88, 0), (-1.1, 0), (1.55, 0), (2.5, .14)]}
# Who sits where: x, z, higher by, turned by, coat, hair or hat, kind.
RIDERS = [(-3.35, .93, .14, 8, 'navy', 'hair_grey', 'bun'), (-1.88, .93, 0, 28, 'putty', 'hair_dark', 'cap'), (1.55, .93, 0, -6, 'plum', 'hair_ginger', 'long'),
          (-2.65, -.94, .14, -14, 'slate', 'hair_brown', 'hood'), (-.36, -.52, 0, 12, 'putty', 'hair_grey', 'bald'), (1.16, -.93, 0, -30, 'leaf', 'red', 'scarf'), (-4.55, .5, .22, 0, 'navy', 'hair_dark', 'short')]


def lit(ramp, k=1.0, tint=(1.0, .80, .53), n=4):
    """A house ramp under the bus's own lamps."""
    c = RAMP[ramp] if isinstance(ramp, str) else ramp
    return fine(['#%02x%02x%02x' % tuple(int(min(255, v * t * k)) for v, t in zip(rgb(q), tint)) for q in c], n)


def shell(B):
    F, G, D = Faces(), Faces(), Faces()          # lining; floor; ceiling
    doors = [B.OFF, B.ON]
    for s, panes in ((1, B.NEAR), (-1, B.AWAY)):
        holes = [(a + B.IN, b - B.IN, B.SILL + B.IN, B.HEAD - B.IN) for a, b in panes] + ([(a, b, 0, B.WAY_IN) for a, b in doors] if s > 0 else [])
        xs = marks([-4.98, 5.0], *[(a + B.IN, b - B.IN) for a, b in panes], *(doors if s > 0 else []))
        F.grid(xs, [B.FLOOR, B.SILL + B.IN, B.HEAD - B.IN, CEIL[0][1]], lambda x, h: (x, h, s * LINE), (0, 0, -s), holes)
        for (z0, h0), (z1, h1) in zip(CEIL, CEIL[1:]):
            D.add([(-4.98, h0, s * z0), (5.0, h0, s * z0), (5.0, h1, s * z1), (-4.98, h1, s * z1)], (0, -1, -s * .2))
    for s in (1, -1):
        F.grid([0, .085, .945, LINE], [.95, B.BACK_PANE[0] + B.IN, B.BACK_PANE[1] - B.IN, CEIL[0][1]], lambda z, h: (-4.97, h, s * z), (1, 0, 0), [(.085, .945, B.BACK_PANE[0] + B.IN, B.BACK_PANE[1] - B.IN)])
        F.add([(-4.97, CEIL[0][1], 0)] + [(-4.97, h, s * z) for z, h in CEIL], (1, 0, 0))
        F.add([(5.02, 2.27, 0), (5.02, 2.27, s * LINE)] + [(5.02, h, s * z) for z, h in CEIL], (-1, 0, 0))
    F.add([(5.1, B.FLOOR, -LINE), (5.1, B.FLOOR, LINE), (5.1, 1.12, LINE), (5.1, 1.12, -LINE)], (-1, 0, 0))
    G.grid(marks([DECK, 5.1], B.OFF, B.ON), [-LINE, WELL[0], LINE], lambda x, z: (x, B.FLOOR, z), (0, 1, 0), [(a, b, WELL[0], LINE) for a, b in doors])
    G.add([(-4.98, .95, -LINE), (DECK, .95, -LINE), (DECK, .95, LINE), (-4.98, .95, LINE)], (0, 1, 0))
    G.add([(DECK, B.FLOOR, -LINE), (DECK, B.FLOOR, LINE), (DECK, .95, LINE), (DECK, .95, -LINE)], (1, 0, 0))
    for a, b in doors:
        q = lambda h0, h1, z0, z1, out: G.add([(a, h0, z0), (b, h0, z0), (b, h1, z1), (a, h1, z1)], out)
        q(STEP[0], STEP[0], WELL[1], 1.245, (0, 1, 0))
        q(STEP[0], STEP[1], WELL[1], WELL[1], (0, 0, 1))
        q(STEP[1], STEP[1], WELL[0], WELL[1], (0, 1, 0))
        q(STEP[1], B.FLOOR, WELL[0], WELL[0], (0, 0, 1))
        for x, w in ((a, 1), (b, -1)):
            F.add([(x, STEP[1], WELL[0]), (x, STEP[1], WELL[1]), (x, STEP[0], WELL[1]), (x, STEP[0], LINE), (x, B.FLOOR, LINE), (x, B.FLOOR, WELL[0])], (w, 0, 0))
            F.add([(x, STEP[0], LINE), (x, STEP[0], 1.245), (x, B.WAY_IN, 1.245), (x, B.WAY_IN, LINE)], (w, 0, 0))
        F.add([(a, B.WAY_IN, LINE), (b, B.WAY_IN, LINE), (b, B.WAY_IN, 1.245), (a, B.WAY_IN, 1.245)], (0, -1, 0))
    return [F.done('lining'), G.done('floor'), D.done('ceiling')]


def seat_pair():
    o = []
    for z in (-.215, .215):
        o.append(T.slab('cushion', (-.2, .23), (.35, .44), (z - .2, z + .2)))
        v = [(-.17, .42), (-.235, .42), (-.31, .97), (-.25, .97)]
        F = Faces()
        for i in range(4):
            a, b = v[i], v[(i + 1) % 4]
            m = (np.array(a) + np.array(b)) / 2 - np.array([-.24, .69])
            F.add([(*a, z - .2), (*b, z - .2), (*b, z + .2), (*a, z + .2)], (*m, 0))
        for s in (1, -1):
            F.add([(*p, z + s * .2) for p in v], (0, 0, s))
        o.append(F.done('rest'))
    o.append(H.tube('roll', [T.at(-.28, .985, -.43), T.at(-.28, .985, .43)], .042, seg=5))
    o.append(T.slab('leg', (-.1, .12), (0, .36), (-.17, .17)))
    return o


def rider(i, coat, hair, kind):
    """Somebody sitting down, from the seat up, looking to the front. Shapes, not portraits."""
    o = [H.lathe(f'coat{i}', [(.185, .02), (.175, .28), (.205, .42), (.165, .515), (.07, .57)], 7, squash=.66, smooth=50)]
    for s in (1, -1):
        o.append(H.tube(f'coat{i}', [(s * .185, -.01, .47), (s * .225, -.06, .24), (s * .09, -.25, .15)], (.062, .055, .04), seg=4, caps=False))
    o.append(H.box(f'lap{i}', .33, .42, .15, at=(0, -.24, -.01), top=(.86, .9)))
    o.append(H.lathe(f'head{i}', [(.05, .56), (.085, .645), (.1, .75), (.082, .845), (0, .885)], 7, squash=1.12, smooth=60))
    if kind == 'bun':
        o.append(H.lathe(f'hair{i}', [(0, .80), (.055, .83), (.06, .87), (0, .91)], 6, at=(0, .09, -.02)))
    if kind == 'cap':
        o.append(H.lathe(f'hat{i}', [(.115, .79), (.128, .83), (.07, .895), (0, .9)], 7, squash=1.15))
        o.append(H.box(f'hat{i}', .15, .1, .018, at=(0, -.14, .795)))
    if kind == 'long':
        o.append(H.lathe(f'hair{i}', [(.10, .50), (.125, .62), (.12, .8), (.07, .9), (0, .915)], 7, at=(0, .025, 0), squash=.98))
    if kind in ('hood', 'scarf'):
        o.append(H.lathe(f'hat{i}', [(.13, .53), (.118, .64), (.122, .78), (.07, .9), (0, .92)], 7, at=(0, .03, 0), squash=1.05))
    if kind == 'driver':
        o.append(H.lathe(f'hat{i}', [(.10, .79), (.105, .83), (.135, .865), (.11, .895), (0, .905)], 7, squash=1.1))
        o.append(H.box(f'hat{i}', .16, .09, .018, at=(0, -.14, .80)))
    return o


def place(parts, x, h, z, turn):
    from mathutils import Matrix
    m = Matrix.Translation(T.at(x, h, z)) @ Matrix.Rotation(math.radians(90 + turn), 4, 'Z')
    for p in parts:
        p.data.transform(m)
    return parts


def build(B):
    solid = shell(B)
    for x in (B.FRONT, B.REAR):
        for s in (1, -1):
            # Without its floor and its outer side: those would shine out through the wheel arch.
            solid.append(drop_faces(T.slab('box', (x - .61, x + .61), (B.FLOOR, 1.02), tuple(sorted((s * .74, s * LINE)))), lambda f: f.normal.z < -.5 or f.normal.y * s < -.5))
    solid += [T.slab('cushion', (-4.86, -4.4), (1.27, 1.38), (-LINE + .01, LINE - .01)), T.slab('rest', (-4.96, -4.86), (1.36, 1.9), (-LINE + .01, LINE - .01)), T.slab('box', (-4.86, -4.44), (.95, 1.27), (-LINE + .01, LINE - .01))]
    # Screens beside the doors, and the wall behind the driver.
    for x, z0, z1, h in ((B.OFF[0] - .05, .46, LINE, 1.5), (B.OFF[1] + .05, .46, LINE, 1.5), (B.ON[0] - .06, .46, LINE, 1.5), (3.66, -LINE, -.2, 1.78)):
        solid.append(T.slab('screen', (x - .018, x + .018), (B.FLOOR, h), (z0, z1)))
    solid.append(T.slab('dash', (4.72, 5.1), (B.FLOOR, 1.13), (-LINE, .34), bevel=.03))
    solid.append(T.slab('till', (4.05, 4.4), (B.FLOOR, 1.42), (-.2, -.12)))
    solid.append(T.slab('till', (4.1, 4.3), (1.42, 1.62), (-.24, -.06), bevel=.012))
    solid.append(T.slab('chair', (3.95, 4.42), (B.FLOOR, SEAT_D), (-.9, -.42), bevel=.03))
    solid.append(T.slab('chair', (3.86, 3.95), (SEAT_D, 1.86), (-.88, -.44), bevel=.03))
    c, r, t = np.array([4.62, 1.5, -.66]), .235, math.radians(24)
    solid.append(H.tube('wheel_', [T.at(c[0] + r * math.cos(a) * math.cos(t), c[1] + r * math.cos(a) * math.sin(t), c[2] + r * math.sin(a)) for a in np.linspace(0, math.tau, 11)], .02, seg=3, caps=False, smooth=1))
    solid.append(H.tube('wheel_', [T.at(*c), T.at(4.8, 1.12, -.66)], .026, seg=4))
    solid.append(T.slab('wheel_', (4.6, 4.64), (1.485, 1.51), (-.89, -.43)))
    # Poles: beside the doors from the floor, elsewhere out of the seats. Rails, straps.
    for x, z in ((B.OFF[0] - .05, .46), (B.OFF[1] + .05, .46), (B.ON[0] - .06, .46), (3.66, -.2)):
        solid.append(H.tube('pole', [T.at(x, B.FLOOR, z), T.at(x, 2.61, z)], .017, seg=4, caps=False, smooth=1))
    for x, z in ((-2.93, .27), (-1.38, .27), (-2.17, -.27), (-.64, -.27), (.88, -.27), (2.22, -.27), (2.22, .27)):
        solid.append(H.tube('pole', [T.at(x, 1.6, z), T.at(x, 2.62, z)], .017, seg=4, caps=False, smooth=1))
    for z in (-.44, .44):
        solid.append(H.tube('pole', [T.at(-4.3, 2.44, z), T.at(3.7, 2.44, z)], .016, seg=4, smooth=1))
    for x, z in ((-3.6, .44), (-1.55, .44), (.05, .44), (.5, .44), (1.9, .44), (-2.5, -.44), (-.9, -.44), (.7, -.44), (1.5, -.44)):
        solid.append(T.slab('strap', (x - .035, x + .035), (2.23, 2.43), (z - .01, z + .01)))
    for x in (-4.0, -2.4, -.8, .8, 2.4, 4.0):
        for z in (-.6, .6):
            solid.append(T.slab('lamp', (x - .27, x + .27), (2.575, 2.62), (z - .085, z + .085)))
    pair = seat_pair()
    folk = []
    for i, (x, z, up, turn, coat, hair, kind) in enumerate(RIDERS):
        folk += place(rider(i, coat, hair, kind), x - .03, B.FLOOR + .43 + up, z, turn)
    folk += place(rider(7, 'navy', 'hair_dark', 'driver'), 4.17, SEAT_D - .01, -.66, 0)
    for o in solid + pair + folk:                    # nobody looks up at a seat from below
        if o.name.split('.')[0].rstrip('0123456789') in ('cushion', 'rest', 'leg', 'lap', 'chair', 'dash', 'till', 'screen'):
            drop_faces(o, lambda f: f.normal.z < -.9)
    s = Coat(solid + pair + folk, 64, T, rays=12, reach=.4, floor=False)
    paint(s, B)
    out = solid + folk
    for w, rows in ROWS.items():
        for x, up in rows:
            out += [lay(p, T.at(x, B.FLOOR + up, w * .72)) for p in pair]
    for p in pair:
        bpy.data.objects.remove(p)
    return out


SEAT_D = 1.2


def paint(s, B):
    x, h, z = s.gx, s.z, s.gz
    n, m = s.blotch(.4, 3), s.blotch(.1, 6)
    wood = lit(['#241710', '#4b321f', '#7d5c3a', '#ad8a5c', '#d4b88a', '#ecdcb8'], .92)
    white = lit(['#5d5444', '#8d8168', '#b9ab8a', '#dccfae', '#f1e8cc', '#fffbe8'], 1.0, (1.0, .84, .58))
    vinyl = lit(['#140c0c', '#2a1815', '#45291f', '#66402c', '#8c5f40', '#b58657'], 1.0, (1.0, .92, .76))
    black = lit('slate', .62)
    steel = lit('bone', 1.05)
    tread = lit(['#15110e', '#2a211a', '#463829', '#67533b', '#8a7252', '#b09872'], .95)
    s.paint(wood, 16.5 + (n - .5) * 1.2, s.of('lining'), form=1.2, contact=6, edge=1, dither=0, band=(h, .75, 1.4, 2.5))
    s.line(wood, 4.5, s.of('lining') & (h < .80) & (np.abs(z) > 1.1))
    s.line(wood, 6, s.of('lining') & (h < 1.34) & (np.abs(z) > 1.1) & (np.floor(s.px(h - 1.29)) == 0))
    # Notices over the windows: colours, no words that anybody could want to read.
    for i in range(9):
        a = -4.2 + i * .97 + (i * 37 % 5) * .05
        w = s.of('ceiling') & (h < 2.475) & (h > 2.385) & (x > a) & (x < a + .5)
        c = ('red', 'water', 'amber', 'leaf', 'cream')[i * 3 % 5]
        s.line(lit(c, .8), 11, w)
        s.line(lit('cream', .9), 12, w & (x > a + .32) & (np.mod(np.floor(s.px(h)), 3) == 0))
    keep = np.zeros_like(s.on)
    for i in range(9):
        a = -4.2 + i * .97 + (i * 37 % 5) * .05
        keep |= s.of('ceiling') & (h < 2.475) & (h > 2.385) & (x > a) & (x < a + .5)
    glow = np.zeros_like(x)
    for q in (-4.0, -2.4, -.8, .8, 2.4, 4.0):
        for w in (-.6, .6):
            glow = np.maximum(glow, np.exp(-((x - q) / .55) ** 2 - ((z - w) / .4) ** 2))
    s.paint(white, 11 + glow * 7 + (n - .5) * 1.4, s.of('ceiling') & ~keep, form=0, contact=5, edge=0, dither=.5)
    s.line(white, 8, s.of('ceiling') & ~keep & (np.floor(s.px(np.mod(x, 1.6))) == 0))
    s.flat('#fff0c8', s.of('lamp')).flat('#ffe2a0', s.of('lamp') & (np.mod(np.floor(s.px(x)), 6) == 0))
    s.flat('#c69a58', s.of('lamp') & (np.abs(x + .8) < .3) & (z < 0))                           # one is dying
    s.paint(tread, 12.5 + (n - .5) * 2, s.of('floor'), form=2.4, contact=6, edge=2, dither=0)
    s.line(tread, 15.5, s.of('floor') & (s.nz > .5) & (np.mod(np.floor(s.px(z)), 4) == 0) & (m > .3))
    s.line(tread, 7, s.of('floor') & (s.nz > .5) & (np.abs(z) < .16) & (n > .55))
    for a, b in (B.OFF, B.ON):                                                                  # yellow edges to the steps
        for e in (WELL[0] - .02, WELL[1] - .02, 1.215):
            s.line(lit('amber', 1.0), 13, s.of('floor') & (s.nz > .5) & (x > a - .01) & (x < b + .01) & (np.abs(z - e) < .024))
    s.paint(wood, 7.5, s.of('box', 'till'), form=3, contact=6, edge=3, dither=0)
    s.paint(wood, 9, s.of('screen'), form=2, contact=5, edge=3, dither=0)
    s.paint(vinyl, 7 + (n - .5) * 2, s.of('cushion', 'rest'), form=6, contact=6, edge=5, dither=0)
    s.line(vinyl, 5.5, s.of('cushion') & (s.nz > .5) & (np.mod(np.floor(s.px(np.abs(x))), 6) == 0))
    s.line(vinyl, 5.5, s.of('rest') & (np.abs(s.nx) > .5) & (np.mod(np.floor(s.px(h)), 7) == 0))
    s.paint(black, 5, s.of('roll'), form=8, contact=2, edge=1, dither=0)
    s.paint(black, 6, s.of('leg'), form=3, contact=5, edge=1, dither=0)
    s.paint(steel, 12.5, s.of('pole'), form=4, contact=0, edge=0, dither=0)
    s.paint(black, 4, s.of('strap'), form=2, contact=0, edge=1, dither=0)
    s.line(steel, 11, s.of('strap') & (h < 2.27))
    s.paint(black, 5, s.of('dash', 'chair'), form=5, contact=5, edge=4, dither=0)
    g = s.of('dash') & (s.nx < -.5) & (h > .98) & (h < 1.08)
    for i, c in enumerate(('#ff9a2a', '#6fe08a', '#ff9a2a', '#c4281a', '#ffe08a')):
        s.flat(c, g & (np.abs(z + .9 - i * .12) < .02) & (h > 1.02))
    s.flat('#7fe0a0', s.of('till') & (h > 1.52) & (h < 1.58) & (z > -.1))
    s.paint(black, 3, s.of('wheel_'), form=6, contact=0, edge=2, dither=0)
    coats = {i: (r[4], r[5], r[6]) for i, r in enumerate(RIDERS)}
    coats[7] = ('navy', 'hair_dark', 'driver')
    front = {i: r[3] for i, r in enumerate(RIDERS)}
    front[7] = 0
    for i, (coat, hair, kind) in coats.items():
        a = math.radians(front[i])
        f = s.nx * math.cos(a) + s.ny * math.sin(a)
        s.paint(lit(coat, .8), {'putty': 3.5, 'plum': 3, 'leaf': 1}.get(coat, 6), s.of(f'coat{i}', f'lap{i}'), form=9, contact=5, edge=3, dither=0)
        s.line(lit(coat, .8), 3, s.of(f'coat{i}') & (f > .93))                                 # how it is buttoned
        head = s.of(f'head{i}')
        o = min(s.z[head].min(), 9)
        s.paint(lit(('skin_a', 'skin_b', 'skin_a', 'skin_c')[i % 4], .9), 8, head, form=6, contact=3, edge=0, dither=0)
        s.paint(lit(hair, .9), 5.5, (head & ((s.z > o + .235) | (f < .15) & (s.z > o + .09))) | s.of(f'hair{i}'), form=6, contact=2, edge=0, dither=0)
        if kind == 'bald':
            s.paint(lit('skin_a', .9), 11, head & (s.z > o + .235), form=5, dither=0)
        s.line(lit('hair_dark', .7), 1, head & (f > .55) & (np.abs(s.z - o - .175) < .01))        # eyes, as one dark line
        s.paint(lit({'hood': 'slate', 'scarf': 'red', 'cap': 'putty', 'driver': 'navy'}.get(kind, 'slate'), .8), 4.5, s.of(f'hat{i}'), form=9, contact=2, edge=3, dither=0)
    s.done('inside_emit')
