"""The four walls the player can have, for any size of room. `skin(style, w, d)` builds one.

One long painting each, no repeats: half tile, metro tile, painted tile, wood panel. All of it
is painted in greys on `wall_paint`, `wall_tile` and `wall_trim`, which take the player's three
colours. One texel is one drawn pixel (32 along, 48 up), so a joint is a pixel wide.

Rules: nothing above the rail is louder than one step. Every mark has a cause: the mop, the
trolley, whoever leans there, whatever hung there before."""
import json

from room import *
import signs
from room import DOOR, HALF, HIGH, LOW, PIER, STUB, WALL, WAS_D, WAS_W, H, Matrix, P, Papers, Pix, Run, T, fine, flat, math, np, old_door, plate, random, sweep, weld

G = fine(TINT, 4)                   # 0 to 28; 24 is what a surface wears where nothing happened
STYLES = {s['kind']: s for s in json.loads((H.ROOT / 'native/data/style.json').read_text('utf8'))['WALLS']}
TOP = 1.4375                        # where the rail ends and the plaster starts


def pick(*k, seed=0):
    """The same number from 0 to 1 every time for the same tile."""
    a = np.zeros(np.broadcast(*k).shape, np.int64) + seed * 7919 + 13
    for i in k:
        a = (a * 1103515245 + (np.asarray(i, np.int64) + 57) * 12345 + 97) & 0x7fffffff
        a ^= a >> 11
    return (a & 0xffff) / 65535


class Band:
    """A strip of painting. s along the wall and h up, in units; c and r in texels, r counted
    from the strip's own bottom. v is the value on the grey ramp."""

    def __init__(self, length, h0, rows, v=24.0):
        self.w, self.n = int(math.ceil(length * WALL[0])), rows
        self.c, r = np.meshgrid(np.arange(self.w), np.arange(rows))
        self.r = rows - 1 - r
        self.s, self.h = (self.c + .5) / WALL[0], h0 + (self.r + .5) / WALL[1]
        self.v = np.full(self.c.shape, float(v))

    def cloud(self, scale, seed=0, tall=1.0):
        return P.noise(np.dstack([self.s, self.h / tall, 0 * self.s]), scale, seed)

    def inside(self, s0, s1, h0=-9, h1=9):
        return (self.s >= s0) & (self.s < s1) & (self.h >= h0) & (self.h < h1)


class Stack:
    """Strips one above another on one picture, each with its edge rows said twice, so that
    the smaller copies the engine makes do not mix neighbours."""

    def __init__(self):
        self.b, self.at, self.tall = [], {}, 0

    def add(self, key, band):
        self.at[key] = (self.tall + 1, band)
        self.b.append(band)
        self.tall += band.n + 2
        return band

    def row(self, key, r):
        """Texels from the top of the picture, for r texels up from the strip's bottom."""
        t, b = self.at[key]
        return t + b.n - r

    def spot(self, key, r=.5, s=.4):
        """A place on the picture for something that only wants one value."""
        return s * WALL[0] / self.b[0].w, 1 - self.row(key, r) / self.tall

    def pix(self):
        a = np.concatenate([np.pad(b.v, ((1, 1), (0, 0)), mode='edge') for b in self.b])
        p = Pix(a.shape[1], a.shape[0])
        p.a[...] = np.dstack([np.array(G, np.uint8)[np.clip(np.floor(a + .5), 0, len(G) - 1).astype(int)], np.full(a.shape, 255, np.uint8)])
        return p


class Plan:
    """Where the walls run, and how far along the painting everything is."""

    def __init__(self, w, d):
        self.w, self.d = w, d
        z = old_door(d)
        self.jamb = (z - .55, z + .55)
        p0, p1, o = PIER
        west = [(0, 0), (0, p0), (o, p0), (o, p1), (0, p1)]
        if d > WAS_D:
            west += [(0, WAS_D), (STUB, WAS_D), (STUB, WAS_D + .2), (0, WAS_D + .2)]
        self.east = Run([(w, 0), (DOOR + HALF + .05, 0)])
        grid = lambda s: math.ceil(s * 4 - 1e-6) / 4 + 1e-6            # noqa: E731  tiles start afresh in every corner
        self.west_low = Run([(DOOR - HALF - .05, 0), (0, 0)], grid(self.east.end))
        self.west = Run([*west, (0, self.jamb[0])], grid(self.west_low.end))
        self.lintel = Run([(0, self.jamb[0]), (0, self.jamb[1])], self.west.end)
        self.south = Run([(0, self.jamb[1]), (0, d)], self.lintel.end)
        self.low, self.high = [self.east, self.west_low], [self.west, self.south]
        self.total = self.south.end
        if w > WAS_W:
            self.party = Run([(WAS_W + .24, -.12), (WAS_W + .24, .05), (WAS_W, .05), (WAS_W, -.12)], self.total)
            self.high.append(self.party)
            self.total = self.party.end

        # The two walls the play view leaves out, for looking in from the road.
        self.total0 = self.total
        self.back = Run([(0, d), (w, d), (w, 0)], grid(self.total))
        self.total = self.back.end

    def z(self, z):
        """How far along the painting a place on the west wall is."""
        for run in (self.west, self.lintel, self.south):
            for i in range(len(run.p) - 1):
                a, b = run.p[i][1], run.p[i + 1][1]
                if b > a and a <= z <= b and run.p[i][0] == run.p[i + 1][0]:
                    return run.s[i] + z - a
        raise ValueError(z)

    def corners(self):
        """Every inside corner's place along the painting, for a little darkness."""
        r = self.west
        return [r.s[0], r.s[1], r.s[4]] + ([r.s[5], r.s[8]] if self.d > WAS_D else [])


# ---------------------------------------------------------------- what years do

def corners(b, plan, k=2.2, reach=.22):
    d = np.min([np.abs(b.s - c) for c in plan.corners()], axis=0)
    b.v -= k * np.clip(1 - d / reach, 0, 1) ** 1.5


def years(b, plan, joint):
    """What happened to the lower wall, whatever it is made of."""
    # Whoever works here leans in the same place: a band wiped clean, dark in the joints.
    s0 = plan.z(2.35)
    k = np.clip(1.25 - ((b.s - s0) / 1.35) ** 2 - ((b.h - .86) / .17) ** 2, 0, 1)
    b.v += np.where(joint, -2.2, .9) * (k > .35)
    # The trolley never once made it through the stockroom's door without touching.
    g = random.Random(plan.d)
    a, c = plan.lintel.s[0], plan.lintel.end
    for i in range(9):
        side = i % 3 != 0
        h, long = g.choice((.29, .33, .335, .47)) + g.uniform(-.012, .012), g.uniform(.08, .34)
        s = (a - .06 - g.uniform(0, .75) - long) if side else (c + g.uniform(.0, .1))
        m = b.inside(s, s + long) & (np.abs(b.h - h - (b.s - s) * g.uniform(-.05, .05)) < .011)
        b.v = np.where(m, 13.5, b.v)
    # Water from the mop stands along the skirting before it dries.
    low = b.h < .19 + .07 * b.cloud(.35, 3) + .03 * b.cloud(.09, 4)
    b.v -= 1.2 * low


def plaster(plan):
    """The quiet half: one coat of paint, and what it was painted round."""
    b = Band(plan.total, TOP, 61, 25)
    corners(b, plan, 1.6, .16)
    b.v -= .9 * (b.r > 57)
    # Something hung here for years, and the last painter went round it.
    for z, h, w, t in ((4.58, 1.66, .34, .46), (.62, 1.82, .5, .3)):
        s = plan.z(z)
        b.v += .9 * b.inside(s - w / 2, s + w / 2, h, h + t)
        b.v -= 5 * b.inside(s - .02, s + .012, h + t + .03, h + t + .05)
    # Filled and never painted.
    for z, h in ((5.85, 2.3), (6.2, 2.31)):
        s = plan.z(z)
        b.v += 1.6 * (np.hypot((b.s - s) * 1.1, b.h - h) < .035)
    # A crack from the corner of the doorway, as far as it got.
    s, h = plan.lintel.s[0] + .02, 2.1
    g = random.Random(5)
    for i in range(15):
        b.v -= 2.6 * ((b.c == int(s * WALL[0])) & (b.r == int((h - TOP) * WALL[1])))
        s -= g.choice((0, 1, 1)) / WALL[0]
        h += g.choice((0, 1, 1)) / WALL[1]
    if plan.d > WAS_D:
        # The stockroom used to be here: its doorway shows through the paint.
        s0, s1 = plan.z(6.62), plan.z(7.68)
        edge = b.inside(s0, s1, 0, 2.1) & ~b.inside(s0 + .035, s1 - .035, 0, 2.08)
        b.v -= 1.3 * edge
        b.v -= .8 * b.inside(s0, s1, 0, 2.1)
    # Under the cable trunk.
    b.v -= 1.1 * ((b.h < 2.49) & (b.h > 2.44) & (b.s > plan.west.s[0]) & (b.s < plan.total0))
    return b


def trunk(plan, paint, m, wide):
    """White cable trunk the length of the wall, painted over each time the wall was."""
    # Flat, and no lid: wherever a face turns upwards the stage draws an ink line, and along a whole
    # wall that is the first thing one sees.
    f = [(.003, 2.49, paint.row('trunk', 0)), (.003, 2.53, paint.row('trunk', 2))]
    o = [sweep('trunk', Run(plan.west.p, plan.west.s[0]), f, wide, paint.tall, m)]
    o.append(sweep('trunk', Run([plan.lintel.p[0], (0, plan.jamb[0] + .55)], plan.lintel.s[0]), f, wide, paint.tall, m))
    return o


def paint_stack(plan):
    p = Stack()
    p.add('plaster', plaster(plan))
    t = p.add('trunk', Band(plan.total, 0, 2, 23.5))
    t.v -= 2 * (t.c % 38 == 9)
    p.add('lid', Band(plan.total, 0, 1, 27))
    p.add('under', Band(plan.total, 0, 1, 21))
    p.add('figure', Band(plan.total, 0, 2, 22.5))
    return p


def skirting(plan, trim, pitch=8):
    """Two strips of trim: the cove tile along the floor, and its rounded top."""
    b = trim.add('foot', Band(plan.total, 0, 6, 21))
    b.v += 1.3 * (pick(b.c // pitch, seed=5) - .5) * 2
    tide = .05 + .035 * b.cloud(.5, 8) + .02 * b.cloud(.11, 9)
    b.v -= 3.5 * (b.h < tide)
    b.v -= 3.5 * (b.r == 0)
    b.v = np.where(b.c % pitch == 0, 13, b.v)
    t = trim.add('lip', Band(plan.total, 0, 1, 26))
    t.v = np.where(t.c % pitch == 0, 17, t.v)
    corners(b, plan)


def foot(trim, h=.125, o=.016):
    return [(o + .006, 0, trim.row('foot', 0)), (o, .02, trim.row('foot', 1)), (o, h - .02, trim.row('foot', 6)), (o, h - .02, trim.row('lip', 0)), (0, h, trim.row('lip', 1))]


# ---------------------------------------------------------------- the four

def tiles(b, wide, tall, row0=0, bond=0, seed=1, spread=.9, joint=16.5, lip=1.2, dirt=1.6):
    """Real tiles: each its own tone, a joint one texel wide, a rounded top edge. Joints are
    darker where the mop reaches. Returns what is joint, and each texel's tile."""
    row = b.r // tall + row0
    c = b.c + (row % 2) * bond
    col = c // wide
    j = (c % wide == 0) | (b.r % tall == 0)
    r = pick(col, row, seed=seed)
    b.v += np.select([r < .12, r > .86], [-spread, spread], 0.0)
    b.v += lip * (b.r % tall == tall - 1)
    b.v = np.where(j, joint - dirt * np.clip(1.1 - b.h, 0, 1), b.v)
    return j, col, row


def newer(b, plan, joint, wide, tall):
    """The doorway that was closed: tiles from another box, set by somebody in a hurry."""
    if plan.d <= WAS_D:
        return
    m = b.inside(plan.z(6.62), plan.z(7.68))
    c, r = b.c + 3, b.r + tall // 3
    j = (c % wide == 0) | (r % tall == 0)
    b.v = np.where(m, np.where(j, 14.5, 22.6 + .8 * (pick(c // wide, r // tall, seed=8) > .7)), b.v)
    b.v = np.where(m & ((b.c == int(plan.z(6.62) * WALL[0]) + 1) | (b.c == int(plan.z(7.68) * WALL[0]) - 1)), 12.5, b.v)


def dado(plan):
    """Half tile: quarter-metre tiles bought by the pallet, one line of trim, a round cap."""
    paint, tile, trim = paint_stack(plan), Stack(), Stack()
    a, b = tile.add('field', Band(plan.total, .125, 48)), tile.add('over', Band(plan.total, 1.1875, 9))
    for q, r0 in ((a, 0), (b, 4)):
        j, _, _ = tiles(q, 8, 12, r0)
        newer(q, plan, j, 8, 12)
        years(q, plan, j)
        corners(q, plan)
    b.v -= 1.6 * (b.r == 8)
    skirting(plan, trim)
    s = trim.add('line', Band(plan.total, 0, 3, 22))
    s.v += 2.5 * (s.r == 2)
    s.v = np.where(s.c % 8 == 0, 15, s.v)
    c = trim.add('cap', Band(plan.total, 0, 4, 22))
    c.v = np.array([15, 21, 24, 27.5])[c.r]
    c.v = np.where((c.c % 8 == 0) & (c.r > 0), c.v - 6, c.v)

    def parts(top, m, wide):
        R = foot(trim)
        L = [('tile', [(0, .125, tile.row('field', 0)), (0, min(1.125, top), tile.row('field', 48 if top > 1 else (top - .125) * 48))])]
        if top > 1:
            L += [('trim', [(0, 1.125, trim.row('line', 0)), (.004, 1.13, trim.row('line', 0)), (.004, 1.1825, trim.row('line', 3)), (0, 1.1875, trim.row('line', 3))]),
                  ('tile', [(0, 1.1875, tile.row('over', 0)), (0, 1.375, tile.row('over', 9))]),
                  ('trim', [(0, 1.375, trim.row('cap', 0)), (.022, 1.383, trim.row('cap', 1)), (.028, 1.408, trim.row('cap', 2)), (.02, 1.43, trim.row('cap', 3)), (0, TOP, trim.row('cap', 4))])]
        return [('trim', R)] + L

    return paint, tile, trim, parts, None


def metro(plan):
    """Metro tile to the height of the doors, laid like bricks, one course in the trim colour."""
    paint, tile, trim = paint_stack(plan), Stack(), Stack()
    a = tile.add('field', Band(plan.total, .125, 60))
    b = tile.add('over', Band(plan.total, 1.4792, 25))
    for q, r0 in ((a, 0), (b, 13)):
        j, _, _ = tiles(q, 8, 5, r0, bond=4, seed=3, spread=.8, joint=18.5, lip=2.4, dirt=2.2)
        newer(q, plan, j, 8, 5)
        years(q, plan, j)
        corners(q, plan)
    skirting(plan, trim)
    s = trim.add('line', Band(plan.total, 0, 5, 21.5))
    s.v += 3.2 * (s.r == 4)
    s.v = np.where((s.c % 8 == 0) | (s.r == 0), 13, s.v)
    c = trim.add('cap', Band(plan.total, 0, 3, 22))
    c.v = np.array([14, 23, 28])[c.r]
    c.v = np.where((c.c % 64 == 5) & (c.r > 0), c.v - 8, c.v)

    def parts(top, m, wide):
        L = [('trim', foot(trim)), ('tile', [(0, .125, tile.row('field', 0)), (0, min(1.375, top), tile.row('field', 60 if top > 1 else (top - .125) * 48))])]
        if top > 1:
            L += [('trim', [(0, 1.375, trim.row('line', 0)), (0, 1.4792, trim.row('line', 5))]),
                  ('tile', [(0, 1.4792, tile.row('over', 0)), (0, 2.0, tile.row('over', 25))]),
                  ('trim', [(0, 2.0, trim.row('cap', 0)), (.013, 2.0, trim.row('cap', 1)), (.013, 2.03, trim.row('cap', 2)), (0, 2.036, trim.row('cap', 3))])]
        return L

    return paint, tile, trim, parts, None


PETAL = [(-.5, 0), (-.25, -.12), (.25, -.12), (.5, 0), (.25, .12), (-.25, .12)]


def azulejo(plan):
    """Painted tile: rings that cross, so that four tiles make a flower and a flower makes
    four stars. The white and the yellow stand a hair above the blue, as thick glaze does."""
    paint, tile, trim = paint_stack(plan), Stack(), Stack()
    a = tile.add('field', Band(plan.total, .125, 60))
    j, col, row = tiles(a, 8, 12, 0, seed=6, spread=1.7, joint=14, lip=.6, dirt=1.5)
    a.v = np.where(a.r < 6, np.where(j & (a.c % 8 == 0), 11, 17.5), a.v)
    a.v = np.where(a.r >= 54, np.where(a.c % 8 == 0, 13, 20), a.v)
    newer(a, plan, j, 8, 12)
    years(a, plan, j)
    corners(a, plan)
    skirting(plan, tile)
    for k in ('foot', 'lip'):
        tile.at[k][1].v -= 3
    s = trim.add('dot', Band(plan.total, 0, 2, 25))
    c = trim.add('cap', Band(plan.total, 0, 4, 22))
    rope = (c.c + c.r) % 4 < 2
    c.v = np.where(rope, np.array([15, 24, 26, 28])[c.r], np.array([13, 17, 19, 22])[c.r])

    def parts(top, m, wide):
        L = [('tile', foot(tile)), ('tile', [(0, .125, tile.row('field', 0)), (0, min(1.375, top), tile.row('field', 60 if top > 1 else (top - .125) * 48))])]
        if top > 1:
            L.append(('trim', [(0, 1.375, trim.row('cap', 0)), (.022, 1.383, trim.row('cap', 1)), (.028, 1.408, trim.row('cap', 2)), (.02, 1.43, trim.row('cap', 3)), (0, TOP, trim.row('cap', 4))]))
        return L

    def figures(runs, top):
        """White petals, yellow stones and the white teeth along the top."""
        white, yellow = [], []
        q = .25
        for run in runs:
            s0, s1 = run.s[0], run.end
            for i in range(int(s0 / q) - 1, int(s1 / q) + 2):
                for k in range(0, 5):
                    x, y = i * q, .25 + k * q
                    white.append([(x + q / 2 + a * q, y + b * q) for a, b in PETAL])
                    if k < 4:
                        white.append([(x + b * q, y + q / 2 - a * q) for a, b in PETAL])
                        e = .105 * q
                        yellow.append([(x + q / 2 + a * e, y + q / 2 + b * e * 1.15) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))])
            for i in range(int(s0 / .125) - 1, int(s1 / .125) + 2):
                x = i * .125
                white.append([(x + .012, 1.275), (x + .113, 1.275), (x + .0625, 1.352)])
        out = []
        for shapes, key, st, spot in ((white, 'paint', paint, paint.spot('figure', 1)), (yellow, 'trim', trim, trim.spot('dot', 1))):
            V, F = [], []
            for run in runs:
                for i in range(len(run.p) - 1):
                    lo, hi = run.s[i], run.s[i + 1]
                    for poly in shapes:
                        c = clip(poly, lo, hi, .25, min(1.3745, top))
                        if len(c) < 3:
                            continue
                        n = len(V)
                        for s_, h_ in c:
                            t = (s_ - lo) / (hi - lo)
                            p0, p1 = run.out(i, .0015), run.out(i + 1, .0015)
                            x, z = p0 * (1 - t) + p1 * t
                            V.append(T.at(x, h_, z))
                        F.append(tuple(range(len(V) - 1, n - 1, -1)))
            u = [spot] * sum(len(f) for f in F)
            out.append((key, V, F, u))
        return out

    return paint, tile, trim, parts, figures


def clip(poly, s0, s1, h0, h1):
    """What is left of a shape inside a window. Shapes across a corner get cut at it."""
    for ax, lim, sign in ((0, s0, 1), (0, s1, -1), (1, h0, 1), (1, h1, -1)):
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            da, db = (a[ax] - lim) * sign, (b[ax] - lim) * sign
            if da >= 0:
                out.append(a)
            if (da > 0) != (db > 0) and abs(da - db) > 1e-9:
                t = da / (da - db)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        poly = [p for i, p in enumerate(out) if i == 0 or abs(p[0] - out[i - 1][0]) + abs(p[1] - out[i - 1][1]) > 1e-6]
        if len(poly) < 3:
            return []
    return poly


def panel(plan):
    """Wood panel: tongued boards with a groove between, a deep rail to put things on."""
    paint, tile, trim = paint_stack(plan), Stack(), Stack()
    a = tile.add('field', Band(plan.total, .125, 60, 22))
    n = 6
    col = a.c // n
    a.v += (pick(col, seed=4) - .5) * 6.4
    a.v += np.select([pick(col, seed=31) > .86, pick(col, seed=31) < .1], [3.2, -3.4], 0)          # boards from another delivery
    grain = pick(a.c, (a.r + 40 * pick(a.c, seed=2)) // 17, seed=9)
    a.v += np.select([grain < .22, grain > .84], [-1.7, 1.1], 0)
    knot = (pick(col, a.r // 20, seed=12) > .9) & (np.hypot((a.c % n - 3) / 1.3, (a.r % 20 - 9) / 2.6) < 1)
    a.v -= 4 * knot
    j = a.c % n == 0
    a.v += 1.6 * (a.c % n == 1)
    a.v = np.where(j, 8.5, a.v)
    if plan.d > WAS_D:
        m = a.inside(plan.z(6.62), plan.z(7.68))
        a.v += 2.4 * (m & ~j)
        a.v = np.where(a.inside(plan.z(6.62), plan.z(6.62) + .034) | a.inside(plan.z(7.68) - .034, plan.z(7.68)), 7, a.v)
    years(a, plan, j)
    corners(a, plan, 2.6)
    a.v -= 1.5 * (a.r > 57)
    skirting(plan, trim, pitch=70)
    c = trim.add('cap', Band(plan.total, 0, 5, 22))
    c.v = np.array([9, 15, 20, 24, 26.5])[c.r]
    c.v += np.where(pick(c.c // 5, c.r, seed=3) > .8, -1.6, 0)
    c.v = np.where((c.c % 74 == 20), c.v - 7, c.v)

    def parts(top, m, wide):
        L = [('trim', foot(trim, o=.02)), ('tile', [(.004, .125, tile.row('field', 0)), (.004, min(1.375, top), tile.row('field', 60 if top > 1 else (top - .125) * 48))])]
        if top > 1:
            L.append(('trim', [(0, 1.375, trim.row('cap', 0)), (.016, 1.379, trim.row('cap', 1)), (.018, 1.399, trim.row('cap', 2)), (.058, 1.407, trim.row('cap', 2)), (.06, 1.43, trim.row('cap', 3)), (0, TOP, trim.row('cap', 5))]))
        return L

    return paint, tile, trim, parts, None


# ---------------------------------------------------------------- one tile at a time

def odds(style, tile, m):
    """The tile that does not match and the stickers round it; the one that fell and its hole."""
    keep = {'dado': ('odd', 'fruit', 'hole'), 'metro': ('fruit',), 'azulejo': ('hole',)}.get(style)
    if not keep:
        return []
    A = signs.sheet_room()
    C = Papers('wall_odds_cut', {k: A[k] for k in keep})
    spot = dict(odd=(.0025, .75, 4.625, .25, .25), hole=(.0035, .25, 5.885, .25, .25), fruit=(.003, .75, 4.625, .75, .75))
    o = [C.upright(k, k, T.at(*spot[k][:3]), face=90, w=spot[k][3], h=spot[k][4]) for k in keep]
    if 'hole' in keep:
        f = T.slab('fallen', (0, .012), (0, .245), (-.12, .12), mat=m['tile'])
        f.data.transform(Matrix.Translation(T.at(.11, .002, 5.88)) @ Matrix.Rotation(math.radians(-22), 4, 'Y') @ Matrix.Rotation(math.radians(5), 4, 'Z'))
        uv = f.data.uv_layers.active or f.data.uv_layers.new(name='UVMap')
        u = tile.spot('field', 9, .11)
        for q in uv.data:
            q.uv = u
        o.append(f)
    return o


# ---------------------------------------------------------------- all of it

def skin(style, w, d, pal=0, back=False):
    """One wall style for one size of room, as one object called `wall`. back: only the two
    walls that the road sees through the window."""
    plan = Plan(w, d)
    paint, tile, trim, parts, figures = {'dado': dado, 'metro': metro, 'azulejo': azulejo, 'panel': panel}[style](plan)
    cols = STYLES[style]['pals'][pal]
    m = {k: tintable(H.mat('wall_' + k, s.pix()), c) for k, s, c in (('paint', paint, cols[0]), ('tile', tile, cols[1]), ('trim', trim, cols[2]))}
    st = dict(paint=paint, tile=tile, trim=trim)
    wide = paint.b[0].w
    base = {'metro': 2.036}.get(style, TOP)
    o = []
    if back:
        plan.high, plan.low = [plan.back], []
    for run in plan.high:
        for k, prof in parts(HIGH, m, wide):
            o.append(sweep(k, run, prof, wide, st[k].tall, m[k]))
        o.append(sweep('plaster', run, [(0, base, paint.row('plaster', (base - TOP) * 48)), (0, HIGH, paint.row('plaster', 61))], wide, paint.tall, m['paint']))
    if back:
        for k, V, F, u in figures([plan.back], HIGH) if figures else ():
            o.append(H.mesh('figures', V, F, uvs=u, mat=m[k]))
        return weld(o, 'back_wall', origin=(0, 0, 0)), plan
    o.append(sweep('plaster', plan.lintel, [(0, 2.06, paint.row('plaster', (2.06 - TOP) * 48)), (0, HIGH, paint.row('plaster', 61))], wide, paint.tall, m['paint']))
    for run in plan.low:
        for k, prof in parts(LOW, m, wide):
            o.append(sweep(k, run, prof, wide, st[k].tall, m[k]))
    if figures:
        for runs, top in ((plan.high, HIGH), (plan.low, LOW)):
            for k, V, F, u in figures(runs, top):
                o.append(H.mesh('figures', V, F, uvs=u, mat=m[k]))
    o += trunk(plan, paint, m['paint'], wide) + odds(style, tile, m)
    return weld(o, 'wall', origin=(0, 0, 0)), plan
