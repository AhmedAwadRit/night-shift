"""The first eight: sandwich, water, newspaper, painkillers, socks, bulb, pickles, fish flakes.

    python art/products/first.py [id ...]        draw them and look, no Blender, into review/
    python tools/native/bl.py art/products/ship.py [id ...]       write the .glb and the .blend"""
import math
import random
import sys

import numpy as np

import brands as B
from brands import art, barcode, biro, gun, lines, middle, upright, wide, word
from kit import D, HERE, Pix, Thing, ease, noise, study, turn_by

INK, WHITE = ('petrol', 0), '#f4f8f2'


# ---------------------------------------------------------------- sandwich

CRUMB = ['#b98a4e', '#d3ab69', '#e8c98f', '#f5dfb0', '#fff1cf']
CRUST = ['#5e351b', '#83491f', '#a9652c', '#c98743']


def bread(p, seed, skin='', deep=True):
    """A cut slice: big pale areas, holes with a lit lower lip."""
    g = random.Random(seed)
    p.rect(0, 0, p.w, p.h, CRUMB[2])
    for _ in range(p.w * p.h // 60):
        x, y, w = g.randrange(p.w), g.randrange(p.h), g.choice((3, 4, 6))
        p.rect(x, y, w, g.choice((2, 3)), CRUMB[3])
    for _ in range(p.w * p.h // 46):
        x, y, w = g.randrange(p.w), g.randrange(p.h), g.choice((1, 1, 2, 2, 3))
        p.rect(x, y, w, 1 if w < 3 or not deep else 2, CRUMB[1]).rect(x, y + (1 if w < 3 or not deep else 2), w, 1, CRUMB[4])
    return p


def sandwich(b=False):
    """Half a cheese sandwich in a folded card with a film window. It stands on one short side, the
    way the shop puts them out, with the cut edge along the slope where you can see what you get."""
    T = Thing('sandwich_b' if b else 'sandwich', smooth=30)
    W, H, Y = .376, .354, .124
    x0, x1 = -W / 2, W / 2
    on = lambda z: x0 + W * (1 - z / H)                 # the slope of the pack at a height
    L = math.hypot(W, H)
    out = np.array([H, W]) / L
    base, side = .079, .027

    # the card: a front and a back with a window cut out, a floor, an upright back wall
    card = [(x0, 0), (x1, 0), (on(base), base), (x0 + side + .05, base), (x0 + side + .014, base + .016), (x0 + side, base + .05), (x0 + side, H * (1 - side / W)), (x0, H)]
    T.flat('front', [(x, -Y, z) for x, z in card], [tuple(range(8))], (1, 0, 0), (0, 0, 1))
    T.flat('rear', [(x, Y, z) for x, z in card], [tuple(range(7, -1, -1))[-1:] + tuple(range(7, 0, -1))], (-1, 0, 0), (0, 0, 1))
    T.panel('wall', (x0, Y, 0), (0, -2 * Y, 0), (0, 0, H))
    T.panel('under', (x0, Y, 0), (W, 0, 0), (0, -2 * Y, 0))
    T.panel('lip', (x1, -Y, 0), (0, 2 * Y, 0), ((on(.03) - x1), 0, .03))

    def slice_(name, y, d, wob, inset=.012, nip=.016):
        """A layer cut to the pack, its long edge as uneven as wob says (from the foot up)."""
        n = len(wob)
        P = [(x0 + .006, .007), (x1 - nip * 1.7, .007)]
        for i, o in enumerate(wob):
            t = .045 + .91 * i / (n - 1)
            q = np.array([x1 - W * t, H * t]) + out * (o - inset)
            P.append((float(q[0]), float(q[1])))
        P.append((x0 + .006, H - nip * 1.7))
        return T.prism(name, P, d, y)
    slice_('bread', -Y + .005, .080, (.001, .004, -.002, .003, -.001) if not b else (-.002, .003, .004, -.002, .002))
    slice_('cheese', -Y + .085, .068, (.013, .007, .012, .006, .009), nip=.009)
    slice_('leaf', -Y + .153, .011, (.004, .013, .003, .014, .006, .013, .002))
    slice_('bread2', -Y + .164, .080, (-.004, .002, .004, -.003, .001))

    # the leaf that has given up: it hangs out over the cheese and lies against the film
    t0, t1 = (.33, .50) if not b else (.56, .72)
    rows = []
    for j, (y, o) in enumerate(((.0, .013), (-.030, .0135), (-.058, .0135), (-.078, .0115))):
        r = []
        for i in range(4):
            u = i / 3
            t = t0 + (t1 - t0) * (u * (1 - .16 * j) + .08 * j)
            k = o - .012 + (.0035 if i % 2 else 0) * (1 if j < 3 else .3)
            q = np.array([x1 - W * t, H * t]) + out * k
            r.append((q[0], -Y + .160 + y - (.012 if i in (1, 3) and j == 3 else 0), q[1]))
        rows.append(r)
    P = np.array(rows).transpose(1, 0, 2)[::-1, ::-1]
    T.sheet('droop', P, tri=True)

    # film: the slope, and the window at the front and the back
    T.panel('film', (x1 + .001, -Y, .001), (0, 2 * Y, 0), (-W, 0, H), glass=True)
    win = [card[i] for i in (3, 2, 6, 5, 4)]
    T.flat('pane', [(x, -Y - .0006, z) for x, z in win], [(0, 1, 2, 3, 4)], (1, 0, 0), (0, 0, 1), glass=True)
    T.flat('pane2', [(x, Y + .0006, z) for x, z in win], [(4, 3, 2, 1, 0)], (-1, 0, 0), (0, 0, 1), glass=True)
    if b:                                               # reduced, and somebody has had a go at the sticker
        c, w, h = np.array([-.008, -Y - .0016, .098]), .172, .062
        T.panel('red', c, (w * .74, 0, 0), (0, 0, h), like='red', w=22, h=8)
        T.panel('curl', c + (w * .74, 0, 0), (.036, -.015, .004), (0, 0, h), w=6, h=8)
        T.panel('curl_in', c + (w * .74 + .036, -.015, .004), (-.036, .015, -.004), (0, 0, h), w=6, h=8)

    c = T.coat()
    cream, KRAFT = ('cream', 3), ['#5a3718', '#8a5a2b', '#b07b42', '#cb9a5e']
    for k in ('front', 'rear'):
        p = c[k]
        y = p.h - 10
        p.rect(0, 0, p.w, p.h, KRAFT[1]).rect(0, y, p.w, 1, KRAFT[2]).rect(0, p.h - 1, p.w, 1, KRAFT[0])
        word(p, 5, y + 2, 'SEQUEIRA', cream, 'lean')
    p = c['wall']
    p.rect(0, 0, p.w, p.h, KRAFT[1]).rect(2, 5, p.w - 4, 21, cream).rect(2, 26, p.w - 4, 1, KRAFT[0])
    middle(p, 8, 'CHEESE', KRAFT[0], 'tiny')
    lines(p, 6, 16, [(8, 5, 4), (4, 9, 5), (11, 3)], ('cream', 1), 3)
    barcode(p, 9, 31, 15, 8, 3)
    c['under'].rect(0, 0, 64, 64, KRAFT[1]).rect(3, 3, c['under'].w - 6, c['under'].h - 6, KRAFT[2])
    c['lip'].rect(0, 0, 64, 8, KRAFT[1]).rect(0, 0, 64, 1, KRAFT[2])
    for k, s in (('bread', 5), ('bread2', 8)):
        bread(c[k], s)
        bread(c[k + '_back'], s + 1)
        for q in (c[k], c[k + '_back']):                # the card hides three texels at the side, ten below
            near = 0 if q is not c[k + '_back'] else 1
            q.rect(0, q.h - 11, q.w, 11, CRUST[2]).rect(0, q.h - 12, q.w, 1, CRUST[3])
            for x, col in ((0, CRUST[2]), (1, CRUST[2]), (2, CRUST[2]), (3, CRUST[2]), (4, CRUST[2]), (5, CRUST[3])):
                q.rect(x if k and not near else q.w - 1 - x, 0, 1, q.h, col)
        r = c[k + '_rim']
        bread(r, s + 2, deep=False)
        crust = c.mask(k + '_rim') & (c.nx * out[0] + c.nz * out[1] < .5)
        c.pix.a[crust, :3] = B.rgb(CRUST[2])
        y = c.of(k + '_rim', c.y)
        out_, in_ = (c.y < y[y != 0].min() + .013, c.y > y.max() - .007) if k == 'bread' else (c.y > y.max() - .013, c.y < y[y != 0].min() + .007)
        cutface = c.mask(k + '_rim') & ~crust
        c.pix.a[cutface & in_, :3] = B.rgb(CRUMB[1])
        c.pix.a[cutface & out_, :3] = B.rgb(CRUST[3])        # the baked side: what says sandwich from across the shop
    for k in ('cheese', 'cheese_back', 'cheese_rim'):
        p = c[k]
        p.rect(0, 0, p.w, p.h, '#ffc91f')
        s = random.Random(k)
        for _ in range(p.w * p.h // 90):
            p.rect(s.randrange(p.w), s.randrange(p.h), s.choice((2, 2, 3)), 2, ('sun', 2))
    p = c['cheese_rim']
    p.rect(0, 0, p.w, 2, '#ffe04f').rect(0, p.h - 1, p.w, 1, ('sun', 2))
    for k in ('leaf', 'leaf_back', 'leaf_rim'):
        c[k].rect(0, 0, 300, 64, ('leaf', 3))
    p = c['leaf_rim']
    for x in range(0, p.w, 6):
        p.rect(x, 0, 3, p.h, ('leaf', 4))
    p = c['droop']
    p.rect(0, 0, p.w, p.h, ('leaf', 3))
    for y in range(1, p.h, 5):                          # veins, and the edge going brown
        p.rect(0, y, p.w, 1, ('leaf', 4)).rect(0, y + 1, p.w, 1, ('leaf', 2))
    p.rect(0, 0, 2, p.h, ('leaf', 4))
    for y in range(0, p.h, 4):
        p.rect(0, y, 2, 2, ('brine', 3))
    p = c['film']
    p.rect(0, 0, p.w, p.h, ('mint', 5), 12)
    for x in range(-60, p.w + 60):                      # two streaks of ceiling light, steep enough to stay streaks
        for y in range(p.h):
            k = x + y * .55
            if 0 <= x < p.w and (18 <= k < 23 or 25 <= k < 27):
                p.px(x, y, ('mint', 5), 105)
    p.rect(0, 0, 1, p.h, ('mint', 5), 120).rect(p.w - 1, 0, 1, p.h, ('mint', 5), 90).rect(0, 0, p.w, 2, ('mint', 5), 150)
    y = p.h - 22 if not b else p.h - 20                 # the belt round it, which says what it is
    p.rect(0, y, p.w, 9, cream).rect(0, y + 8, p.w, 1, ('cream', 2)).rect(0, y, p.w, 1, KRAFT[1])
    middle(p, y + 2, 'CHEESE', KRAFT[0], 'tiny')
    for k in ('pane', 'pane2'):
        p = c[k]
        p.rect(0, 0, p.w, p.h, ('mint', 5), 14)
        for y in range(p.h):
            for x in range(p.w):
                if 9 <= x - y * .45 + 6 < 12 or 14 <= x - y * .45 + 6 < 15:
                    p.px(x, y, ('mint', 5), 90)
    if b:
        p = c['red']
        p.rect(0, 0, 22, 8, ('orange', 3)).rect(0, 7, 22, 1, ('orange', 2))
        word(p, 1, 1, 'REDUC', ('orange', 0), 'tiny')
        c['curl'].rect(0, 0, 6, 8, ('orange', 4))
        word(c['curl'], 0, 1, 'E', ('orange', 0))
        c['curl_in'].rect(0, 0, 6, 8, WHITE)
    T.label = ((x0, 0, .075), -90, 0)
    return c.finish(form=.35, contact=1.1)


# ---------------------------------------------------------------- water

def water():
    """Still water from the Fontes springs, in the thin kind of bottle that dents when you hold it."""
    T = Thing('water', smooth=55)
    N = 12
    prof = [(0, .014, 'foot'), (.044, .004), (.062, 0), (.074, .012, 'low'), (.08, .03), (.08, .046), (.0755, .054), (.0795, .062), (.0795, .078), (.074, .098), (.0785, .118), (.0785, .222, 'high'), (.079, .236), (.074, .262), (.058, .286), (.036, .303), (.028, .312), (.028, .326), (0, .326)]
    T.lathe('glass', prof[:-1], N, glass=True)
    inner = [(r - .004, z, *t) for r, z, *t in ((.004, .013, 'bed'), (.070, .012, 'in'), (.079, .03), (.074, .098), (.078, .12), (.078, .236), (.056, .286), (.028, .306))]
    T.lathe('far', inner, N, inward=True)
    T.lathe('wrap', [(.0808, .119), (.0808, .221)], N)
    T.lathe('cap', [(.036, .312, 'ring'), (.036, .319), (.0325, .3195, 'skirt'), (.0325, .352), (.029, .36, 'lid'), (0, .36)], N)
    c = T.coat()
    # what stands behind the front: the far side of the bottle, full of water nearly to the neck
    p = c['far.in']
    p.rect(0, 0, p.w, p.h, ('water', 4))
    for y in range(p.h):
        z = .306 - y / p.h * (.306 - .012)
        if z > .284:
            p.rect(0, y, p.w, 1, '#d5eee8')
        elif z > .276:
            p.rect(0, y, p.w, 1, '#f2fffb')
        elif z < .05:
            p.rect(0, y, p.w, 1, ('water', 3))
    for x in range(0, p.w, 16):
        p.rect(x + 3, 6, 3, p.h, '#b9e9f8')
    c['far.bed'].rect(0, 0, 64, 64, ('water', 3))
    c.keep('far')
    for k in ('glass.low', 'glass.high', 'glass.foot'):
        p = c[k]
        p.rect(0, 0, p.w, p.h, ('water', 3), 78)
        for x in (4, 20, 36, 52):                       # tubes on a ceiling, wherever you stand
            p.rect(int(x * p.w / 64), 0, 3, p.h, ('water', 5), 200).rect(int((x + 8) * p.w / 64), 0, 1, p.h, ('water', 2), 110)
    p = c['glass.low']
    for z, col, a in ((.054, ('water', 2), 150), (.063, ('water', 5), 170), (.098, ('water', 2), 130)):
        p.rect(0, int((.118 - z) * D), p.w, 1, col, a)
    c['glass.foot'].rect(0, 0, 32, 32, ('water', 3), 170)
    # the label
    p = c['wrap']
    p.rect(0, 0, p.w, p.h, ('water', 1)).rect(0, 0, p.w, 1, WHITE).rect(0, p.h - 1, p.w, 1, WHITE)
    for i, cx in enumerate((p.w // 2, 0, p.w)):
        art(p, cx - 5, 1, B.JETS[:5], a=WHITE)
        p.rect(cx - 14, 4, 7, 1, ('water', 3)).rect(cx + 8, 4, 7, 1, ('water', 3)).rect(cx - 12, 2, 5, 1, ('water', 3)).rect(cx + 8, 2, 5, 1, ('water', 3))
    middle(p, 7, 'FONTES', WHITE)
    barcode(p, 1, 2, 11, 8, 5)
    lines(p, p.w - 14, 2, [(5, 4), (3, 7), (6, 2), (4, 5)], ('water', 4), 2)
    # the cap
    p = c['cap.skirt']
    p.rect(0, 0, p.w, p.h, WHITE)
    for x in range(0, p.w, 2):
        p.rect(x, 1, 1, p.h, '#c3d3d2')
    c['cap.lid'].rect(0, 0, 16, 16, WHITE)
    c['cap.ring'].rect(0, 0, 64, 4, '#d7e4e1')
    T.label = ((-.0475, .0654, .172), -144, 0)
    return c.finish(form=.4, contact=.9)


# ---------------------------------------------------------------- newspaper

def newspaper(b=False):
    """Folded once across the middle, with the front page over the fold, the pages showing at three
    sides and the pink money pages sliding out. b lies with its back page up."""
    T = Thing('newspaper_b' if b else 'newspaper', smooth=50)
    w, d = .328, .268
    r = .040
    pts = [(d / 2, .084), (.05, .0885), (-.04, .0885), (-d / 2 + .034, .084)]
    for a in (62, 28, -8, -44, -76):
        t = math.radians(a)
        pts.append((-d / 2 + .040 - math.cos(t) * .040, .0425 + math.sin(t) * .0425))
    pts += [(-d / 2 + .05, .0), (d / 2 - .004, .0)]
    rows = []
    for j, (y, z) in enumerate(pts):
        top = z > .06
        row = []
        for i in range(5):
            u = i / 4
            x = -w / 2 + w * u
            lift = .0045 * math.sin(math.pi * u) - .003 if top else 0
            if j == 0 and i == (4 if not b else 0):
                lift += .012                                    # one corner stands up; it has been read on a bus
            row.append((x, y, z + lift))
        rows.append(row)
    T.sheet('page', rows, tri=True)
    # the inside of the fold, seen from both ends, and the pages at the back
    side = [(y * .985, min(z, .0825)) for y, z in pts]
    side = [(d / 2 - .012, .0825)] + side[3:-1] + [(d / 2 - .010, .002)]
    for k, x in (('end_r', w / 2 - .005), ('end_l', -w / 2 + .005)):
        F = [(x, y, z) for y, z in side]
        ids = tuple(range(len(F)))
        T.flat('end', F, [ids if k == 'end_r' else ids[::-1]], (0, 1, 0) if k == 'end_r' else (0, 1, 0), (0, 0, 1), like='end')
    T.panel('back', (w / 2 - .005, d / 2 - .011, .002), (-w + .01, 0, 0), (0, 0, .0805))
    T.box('pink', w - .004, d - .02, .012, at=(.012 if not b else -.012, .004, .032), like='pink')
    c = T.coat()
    PAPER, DIM, TXT, BLACK = '#efede2', '#d2d0c3', '#a9aba4', '#14191b'
    p = c['page']
    p.rect(0, 0, p.w, p.h, PAPER)
    if not b:
        # masthead: white out of black, or it is grey soup in play
        p.rect(0, 0, 42, 11, BLACK)
        middle(p, 2, 'VESPERA', '#cfcdc0', 'didot', cx=21)
        middle(p, 13, 'MORE RAIN', BLACK, 'lean', cx=21)
        # the picture: the last bus, in it
        p.rect(1, 22, 21, 15, '#46555a').rect(1, 22, 21, 6, '#2a3337').rect(1, 33, 21, 4, '#66757a')
        p.rect(4, 25, 15, 9, '#c9cec4').rect(5, 26, 13, 4, '#fbf6d8').rect(9, 26, 1, 4, '#5b666a').rect(13, 26, 1, 4, '#5b666a').rect(4, 31, 15, 1, '#7d8784')
        p.rect(6, 34, 3, 1, BLACK).rect(14, 34, 3, 1, BLACK).rect(5, 35, 4, 1, '#aab1ab').rect(14, 35, 4, 1, '#aab1ab').rect(20, 23, 1, 11, '#a9b2ac')
        lines(p, 24, 22, [17, (7, 9), 17, (12, 4), 17, (4, 12), 17, (9, 7)], TXT, 2)
        for x in (1, 15, 29):                                   # columns that go on over the fold
            lines(p, x, 40, [12, (5, 6), 12, 12, (8, 3), 12, 12, (3, 8), 12], TXT, 2)
        p.rect(29, 40, 12, 14, BLACK).rect(30, 41, 10, 6, PAPER)
        lines(p, 31, 48, [8, 8, 5], PAPER, 2)
        word(p, 32, 42, 'SO', BLACK)
        y = 60
    else:
        # the back page: the crossword, the tides of nowhere, what is on
        p.rect(1, 1, 22, 22, BLACK)
        q = random.Random(4)
        for j in range(5):
            for i in range(5):
                if (i, j) not in ((1, 0), (3, 1), (0, 3), (4, 3), (2, 2), (1, 4)):
                    p.rect(2 + i * 4, 2 + j * 4, 4, 4, PAPER).rect(2 + i * 4, 2 + j * 4, 4, 1, '#c5c4b6').rect(2 + i * 4, 2 + j * 4, 1, 4, '#c5c4b6')
        for x, y, ch in ((3, 7, 'N'), (15, 3, 'O')):
            p.rect(x + 1, y + 1, 2, 2, '#5f6f9a')
        p.rect(25, 1, 16, 6, BLACK)
        word(p, 26, 2, 'WET', PAPER)
        lines(p, 25, 9, [16, (6, 9), 16, (11, 4), 16, (4, 11), 16], TXT, 2)
        p.rect(1, 25, 40, 1, BLACK)
        p.rect(1, 27, 26, 8, '#59666a').rect(3, 29, 9, 4, PAPER).rect(14, 29, 11, 1, PAPER).rect(14, 31, 8, 1, PAPER)
        lines(p, 29, 27, [12, (7, 4), 12, 12], TXT, 2)
        for x in (1, 15, 29):
            lines(p, x, 37, [12, (6, 5), 12, 12, (3, 8), 12, 12, 12, (9, 2), 12], TXT, 2)
        y = 60
    lines(p, 1, y, [40, (12, 27), 40, (22, 17)], TXT, 3)
    barcode(p, 26, p.h - 12, 14, 9, 7, paper=PAPER)
    p.rect(0, 0, 1, p.h, DIM).rect(p.w - 1, 0, 1, p.h, DIM)
    # page edges follow the fold
    p = c['end']
    yy, zz = c.of('end', c.y), c.of('end', c.z)
    k = np.where(yy > -d / 2 + .042, np.abs(zz - .0425), np.hypot(yy + d / 2 - .042, zz - .0425))
    n = np.floor((.0425 - k) * D).astype(int)
    for i, col in enumerate((PAPER, '#a9a89b', DIM, '#8f8f84', DIM, PAPER)):
        p.a[n == i] = (*B.rgb(col), 255)
    p = c['back']
    p.rect(0, 0, p.w, p.h, DIM)
    for y in range(0, p.h, 3):
        p.rect(0, y, p.w, 1, '#94948a')
    p.rect(0, 0, p.w, 1, PAPER)
    for k in ('pink_f', 'pink_r', 'pink_b', 'pink_l', 'pink_t', 'pink_u'):
        c[k].rect(0, 0, 64, 64, '#f0a48e')
    T.label = ((.095, .07, 0), 0, 90)
    return c.finish(form=.28, contact=.85)


# ---------------------------------------------------------------- painkillers

def painkillers():
    """A carton with its end open and a strip of tablets on the way out."""
    T = Thing('painkillers', smooth=30)
    x0, x1, Y, H = -.120, .068, .070, .208
    w = x1 - x0
    T.box('box', w, 2 * Y, H, at=((x0 + x1) / 2, 0, 0), bevel=.004, skip='r')
    # the open end: four card edges, and dark inside
    e, q, y, z0, z1 = x1, .034, Y - .006, .008, H - .008
    T.flat('rim', [(e, -Y, 0), (e, Y, 0), (e, Y, H), (e, -Y, H), (e, -y, z0), (e, y, z0), (e, y, z1), (e, -y, z1)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], (0, 1, 0), (0, 0, 1))
    up, deep = (0, 0, z1 - z0), (0, 2 * y, 0)
    T.panel('in', (e - q, -y, z0), deep, up)
    T.panel('in1', (e, -y, z0), (-q, 0, 0), up, like='in')
    T.panel('in2', (e - q, y, z0), (q, 0, 0), up, like='in')
    T.panel('in3', (e - q, -y, z0), (q, 0, 0), deep, like='in')
    T.panel('in4', (e - q, y, z1), (q, 0, 0), (0, -2 * y, 0), like='in')
    # its end flap, lying open under it
    for k, z, r in (('flap', .0045, 1), ('flap_in', .0005, -1)):
        o = [(e, -Y + .006, z), (e + .036, -Y + .006, z), (e + .050, -Y + .022, z), (e + .050, Y - .022, z), (e + .036, Y - .006, z), (e, Y - .006, z)]
        T.flat(k, o, [tuple(range(6))[::r]], (r, 0, 0), (0, 1, 0))
    # the strip, tipping a little under its own weight
    M = turn_by(roll=6, at=(.047, -.006, .036))
    T.box('strip', .148, .011, .128, M=M)
    for i in range(2):
        for j in range(2):
            m = M @ turn_by(tilt=90, at=(.004 + .042 * i, -.0055, .034 + .060 * j))
            T.lathe('pill', [(.0225, 0, 'edge'), (.020, .010, 'dome'), (.011, .0145), (0, .015)], 8, M=m)
    c = T.coat()
    RED, DARK = '#d9382f', '#a3231f'

    def target(p, x, y, r=5):
        q = Pix(2 * r, 2 * r)
        q.disc(r, r, r, RED).disc(r, r, r * .66, WHITE).disc(r, r, r * .36, RED)
        p.blit(q, x, y)
    for k in ('box_f', 'box_b', 'box_l'):
        p = c[k]
        p.rect(0, 0, p.w, p.h, RED).rect(0, 0, p.w, 12, WHITE).rect(0, 12, p.w, 1, DARK).rect(0, p.h - 1, p.w, 1, DARK)
        if k == 'box_l':
            target(p, p.w // 2 - 5, 1)
            word(p, p.w // 2 - 8, 16, 'STOP', WHITE)
        else:
            word(p, 1, 15, 'DORES', WHITE, 'lean')
            lines(p, 2, 23, [(5, 9, 4)], '#f0a79b', 2)
        if k == 'box_f':
            target(p, 2, 1)
            word(p, 15, 2, '24', RED)
            lines(p, 14, 8, [(3, 4), (5, 2)], ('slate', 4), 2)
        elif k == 'box_b':
            lines(p, 2, 2, [(9, 6), (5, 5, 5), (12, 3), (4, 8), (9, 9)], ('slate', 4), 2)
    for k in ('box_t', 'box_u'):
        p = c[k]
        p.rect(0, 0, p.w, p.h, RED).rect(2, p.h - 4, p.w - 4, 1, '#f0a79b')          # all red: from above it is the red one
    gun(c['box_t'], 9, 4, '35', ('sun', 4))
    barcode(c['box_u'], 12, 4, 11, 9, 9)
    c['rim'].rect(0, 0, 64, 64, '#e3e6dc')
    c['in'].rect(0, 0, 64, 64, '#8d9591')
    c['flap'].rect(0, 0, 64, 64, '#e9ece2')
    c['flap_in'].rect(0, 0, 64, 64, '#cfd4ca')
    for k in ('f', 'r', 'b', 'l', 't', 'u'):
        p = c['strip_' + k]
        p.rect(0, 0, p.w, p.h, ('foil', 4))
        if k in 'fb':
            for x in range(1, p.w, 4):
                p.rect(x, 0, 1, p.h, ('foil', 3))
            p.rect(0, p.h // 2, p.w, 1, ('foil', 2)).rect(p.w - 1, 0, 1, p.h, ('foil', 5))
    c['pill.edge'].rect(0, 0, 32, 4, '#b52a24')
    c['pill.dome'].rect(0, 0, 8, 8, '#e4473c').rect(0, 3, 8, 1, '#f3e9e0').rect(1, 1, 2, 1, '#ffc9ba')
    T.label = ((.021, .002, 0), 0, 90)
    return c.finish(form=.35, contact=1.0)


# ---------------------------------------------------------------- socks

RED, DEEP, WOOL, SHADE = '#c93a35', '#8f2528', '#f3e6c6', '#cdb68c'


def sock(T, M, lean=0.0, fold=0.0, flop=0.0):
    """One hand-knitted sock standing on its foot, from the inside of the cuff down to the toe."""
    N = 10
    # centre (y, z), which way it is going, half width, half depth
    st = [((.040, .300), 270, .046, .043), ((.040, .337 - fold), 270, .054, .051), ((.040, .345 - fold), 270, .060, .057), ((.040, .334 - fold), 270, .066, .063), ((.041, .276 - fold), 270, .065, .062), ((.041, .270 - fold), 270, .055, .052),
          ((.042, .205), 270, .052, .049), ((.043, .140), 268, .053, .050), ((.040, .092), 256, .054, .058), ((.022, .060), 226, .057, .067), ((-.028, .053), 188, .058, .052), ((-.092, .047), 182, .061, .046), ((-.142, .041), 178, .053, .038), ((-.166, .037), 176, .030, .024), ((-.171, .036), 176, .0, .0)]
    rows = []
    for (y, z), way, rx, rn in st:
        t = math.radians(way)
        ty, tz = math.cos(t), math.sin(t)
        ny, nz = tz, -ty
        row = []
        for i in range(N):
            a = -math.pi + math.tau * i / N
            q = np.array([rx * math.sin(a), y + rn * math.cos(a) * ny, z + rn * math.cos(a) * nz])
            q[0] += lean * max(0, q[2] - .08)
            q[1] += flop * max(0, q[2] - .22) ** 2
            q[2] = max(q[2], .0)
            row.append(q)
        rows.append(row)
    T.sheet('knit', rows, M=M, loop=True, like='knit')


def socks(b=False):
    """A pair from the wool cooperative, stiffened with card so that they stand, one paper band round
    both. b has the other foot forward."""
    T = Thing('socks_b' if b else 'socks', smooth=70)
    s = -1 if b else 1
    sock(T, turn_by(turn=5 * s, at=(-.0735, .004 * s, 0)), lean=.05, fold=0 if not b else .012)
    sock(T, turn_by(turn=-10 * s, at=(.0735, -.004 * s, 0)), lean=-.03, fold=.014 if not b else 0, flop=.5)
    # the band: one strip of paper, pulled round both ankles
    N = 14
    band = []
    for z in (.206, .120):
        row = []
        for i in range(N):
            a = -math.pi + math.tau * i / N
            sx, cy = math.sin(a), math.cos(a)
            row.append((math.copysign(abs(sx) ** .55, sx) * .136, .042 - math.copysign(abs(cy) ** .7, cy) * .060, z))
        band.append(row)
    T.sheet('band', band, loop=True)
    T.label = ((.07, .100, .163), 165, 0)
    T.centre()
    c = T.coat()
    p = c['knit']
    w, h = p.w, p.h
    p.rect(0, 0, w, h, RED)
    z, y = c.of('knit', c.z), c.of('knit', c.y)
    arc = np.arange(h)
    # from the top: lining, turned cuff in ribs, then the pattern, the ankle, the foot
    row = lambda q: int(round(q))
    lining = row((.045) * D)
    cuff0, cuff1 = lining, row((.045 + .012 + .012 + .060) * D)
    p.rect(0, 0, w, lining, '#7b2324')
    p.rect(0, cuff0, w, cuff1 - cuff0, WOOL)
    for x in range(0, w, 4):
        p.rect(x + 2, cuff0 + 1, 2, cuff1 - cuff0 - 1, SHADE)
    y0 = cuff1 + 2
    p.rect(0, cuff1, w, 2, DEEP)
    # the pattern of the hills: a cream zigzag between two lines
    p.rect(0, y0 + 2, w, 2, WOOL)
    for x in range(0, w, 8):
        for i, dy in enumerate((0, 0, 1, 1, 2, 2, 1, 1)):
            p.rect(x + i, y0 + 6 + dy, 1, 2, WOOL)
    p.rect(0, y0 + 12, w, 2, WOOL)
    foot = y0 + 28
    p.rect(0, foot, w, 3, WOOL).rect(0, foot + 7, w, 3, WOOL)
    toe = h - 13
    p.rect(0, toe, w, h - toe, WOOL).rect(0, toe - 1, w, 1, DEEP)
    # heel: a cream patch at the back of the bend, with its seam
    yy, xx = np.mgrid[0:h, 0:w]
    back = np.minimum(xx, w - 1 - xx)
    heel = (back < 9 - np.abs(yy - (y0 + 26)) * .55) & (np.abs(yy - (y0 + 26)) < 10)
    rim = (back < 10.6 - np.abs(yy - (y0 + 26)) * .55) & (np.abs(yy - (y0 + 26)) < 11) & ~heel
    p.a[heel] = (*B.rgb(WOOL), 255)
    p.a[rim] = (*B.rgb(DEEP), 255)
    # stitches: only for whoever picks one up
    m = np.zeros_like(p.a[..., 0], bool)
    m[((xx + 2 * (yy % 2 == 0)) % 4 == 0) & (yy > cuff1) & (yy % 2 == 0)] = True
    a = p.a[m][:, :3].astype(float)
    p.a[m, :3] = (a * .86 + np.array(B.rgb('#3a1712')) * .14).astype(np.uint8)
    # one darned hole
    p = c['band']
    p.rect(0, 0, p.w, p.h, WHITE).rect(0, 0, p.w, 1, ('sun', 3)).rect(0, p.h - 1, p.w, 1, '#c9d2c8')
    cx = p.w // 2
    art(p, cx - 16, 2, B.LAMB, w=('petrol', 1), k=('petrol', 0))
    word(p, cx - 2, 3, 'WOOL', ('red', 2), 'lean')
    p.rect(cx - 16, 10, 33, 0, ('red', 2))
    word(p, 2, 3, 'CORDEIRO', ('petrol', 1))
    barcode(p, p.w - 17, 2, 14, 7, 12)
    return c.finish(form=.5, contact=1.35)


# ---------------------------------------------------------------- bulb

def bulb():
    """A pearl bulb in a sleeve of blue corrugated card, screw end down."""
    T = Thing('bulb', smooth=60)
    N, s, h = 12, .092, .128
    T.box('card', 2 * s, 2 * s, h, bevel=.0, skip='t')
    i = s - .012
    ro, ri = [(-s, -s, h), (s, -s, h), (s, s, h), (-s, s, h)], [(-i, -i, h), (i, -i, h), (i, i, h), (-i, i, h)]
    T.flat('flute', ro + ri, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], (1, 0, 0), (0, 1, 0))
    z = .070
    for k, (cn, r) in enumerate((((i, -i, z), (-2 * i, 0, 0)), ((-i, -i, z), (0, 2 * i, 0)), ((-i, i, z), (2 * i, 0, 0)), ((i, i, z), (0, -2 * i, 0)))):
        T.panel(f'in{k}', cn, r, (0, 0, h - z), like='in')
    T.panel('floor', (-i, -i, z), (2 * i, 0, 0), (0, 2 * i, 0), like='floor')
    T.lathe('cap', [(.041, z), (.041, .156), (.037, .166)], N)
    glass = [(.037, .164), (.041, .176), (.056, .196), (.080, .222), (.097, .252), (.1005, .280), (.095, .315), (.078, .345), (.050, .368), (.024, .3775), (0, .3795)]
    T.lathe('glass', [(r, q, *(['g'] if n == 0 else [])) for n, (r, q) in enumerate(glass)], N, glass=True)
    far = [(.034, .166), (.052, .197), (.092, .252), (.0955, .285), (.074, .342), (.024, .372), (0, .373)]
    T.lathe('far', [(r, q, *(['f'] if n == 0 else [])) for n, (r, q) in enumerate(far)], 10, inward=True)
    # inside: the glass stem, two wires, and the filament hung between them
    T.lathe('stem', [(.020, .166), (.011, .196), (.013, .222), (0, .230)], 6)
    for sx in (-1, 1):
        T.tube('wire', [(sx * .009, 0, .222), (sx * .040, 0, .284)], .0045, 3, like='wire', ends=False)
    zig = [(-.040, 0, .284), (-.026, -.006, .266), (-.012, .006, .288), (.002, -.006, .266), (.015, .006, .288), (.028, -.006, .268), (.040, 0, .284)]
    T.tube('fil', zig, .0078, 4, ends=False)
    c = T.coat()
    BLUE, YEL = ('water', 1), ('sun', 3)
    for k in 'frbl':
        p = c['card_' + k]
        p.rect(0, 0, p.w, p.h, '#2359b5')
        for x in range(0, p.w, 4):                              # the flutes of the card show through the print
            p.rect(x, 0, 1, p.h, '#1b4892')
        p.rect(0, 2, p.w, 12, YEL).rect(0, 13, p.w, 1, ('sun', 2))
        if k in 'fb':
            middle(p, 3, 'LUZ', '#123063', 'fat', gap=1)
        else:                                                   # rays, and how many
            for x, dx in ((3, -1), (7, 0), (11, 0), (15, 0), (19, 1)):
                p.rect(x, 4, 2, 5 if x == 11 else 4, '#123063')
            p.rect(4, 10, 16, 2, '#123063')
        p.rect(0, p.h - 1, p.w, 1, '#163b78')
    p = c['card_b']
    p.rect(3, 4, 0, 0, YEL)
    barcode(c['card_u'], 5, 8, 14, 8, 21)
    p = c['card_u']
    p.rect(0, 0, p.w, p.h, '#2359b5').rect(p.w // 2, 0, 1, p.h, '#163b78')
    barcode(p, 5, 7, 14, 9, 21)
    p = c['flute']
    p.rect(0, 0, p.w, p.h, '#a98a5c')
    for x in range(0, p.w, 2):
        p.rect(x, 0, 1, p.h, '#6e5433')
    for y in range(0, p.h, 2):
        p.rect(0, y, 1, 1, '#a98a5c').rect(p.w - 1, y, 1, 1, '#a98a5c')
    c['in'].rect(0, 0, 64, 64, '#7d6440')
    c['floor'].rect(0, 0, 64, 64, '#3a2f20')
    p = c['cap']
    p.rect(0, 0, p.w, p.h, '#93692b')
    for y in range(1, p.h, 3):
        p.rect(0, y, p.w, 1, '#4d3413').rect(0, y + 1, p.w, 1, '#cf9f4c')
    p = c['far.f']
    p.rect(0, 0, p.w, p.h, '#ffe07a')
    p.rect(0, 0, p.w, p.h // 3, '#fff0b4').rect(0, p.h * 3 // 4, p.w, p.h, '#f0b648')
    p = c['glass.g']
    p.rect(0, 0, p.w, p.h, '#ffd25a', 52)
    for i in range(4):
        x = int((i + .30) * p.w / 4)
        p.rect(x + 1, 9, 2, 6, '#ffffff', 215).rect(x + 4, 8, 1, 6, '#ffffff', 170).rect(x + 1, 18, 1, 4, '#ffffff', 120)     # a window, on each quarter
    p.rect(0, p.h - 5, p.w, 5, '#c98a2a', 130)
    c['stem'].rect(0, 0, 32, 32, '#f7f2dc')
    c['wire'].rect(0, 0, 16, 32, '#8a7a58')
    c['fil'].rect(0, 0, 16, 64, '#d9540a')
    c.keep('fil', 'wire', 'far', 'glass')
    T.label = ((0, 0, 0), 0, 90)
    return c.finish(form=.35, contact=1.1)


# ---------------------------------------------------------------- pickled onions

ICO = None


def ico():
    """Twenty triangles: round enough behind glass."""
    global ICO
    if ICO is None:
        t = (1 + 5 ** .5) / 2
        v = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float)
        v /= np.linalg.norm(v[0])
        f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
        ICO = v, f
    return ICO


def onion(T, at, r, turn, name):
    """A ball that shows its painted face outwards, whichever side of the jar it lies on."""
    v, f = ico()
    M = turn_by(turn=turn, at=at)
    w, h = T.area(name, 10, 10)
    k = T.add(v * (r, r, r * .95), M)
    for t in f:
        T.face(name, [k + i for i in t], [(5 + v[i][0] * 4.9, 5 - v[i][2] * 4.9) for i in t])


def pickles():
    """Onions in cloudy vinegar. The label sits to one side, so that you can count them."""
    T = Thing('pickles', smooth=60)
    N = 12
    T.lathe('glass', [(0, .005, 'foot'), (.082, 0), (.1, .018, 'side'), (.1, .170), (.086, .197), (.074, .208)], N, glass=True)
    T.lathe('far', [(0, .010, 'bed'), (.092, .014, 'brine'), (.096, .168), (.074, .199)], N, inward=True)
    T.lathe('lid', [(.074, .203, 'curl'), (.0865, .207), (.083, .2145, 'skirt'), (.083, .246), (.078, .254, 'top'), (.064, .254), (.060, .2495), (0, .2515)], N)
    n = random.Random(11)
    # onions press against the glass, in three rough layers, and none are wasted behind the label
    for z, k, r, off in ((.044, 6, .0365, 12), (.103, 6, .0365, 42), (.156, 7, .031, 8)):
        for i in range(k):
            a = (off + 360 * i / k + n.uniform(-5, 5) + 180) % 360 - 180
            if -66 < a < 30 and .05 < z < .14 or -50 < a < 10 and z < .05:
                continue
            q = math.radians(a)
            R = .095 - r * .98
            onion(T, (math.sin(q) * R, -math.cos(q) * R, z + n.uniform(-.006, .006)), r * n.uniform(.94, 1.03), a, n.choice(('onion', 'onion', 'onion2')))
    lab = 4
    T_ = -75
    rows = [[(.1015 * math.sin(math.radians(T_ + 30 * i)), -.1015 * math.cos(math.radians(T_ + 30 * i)), z) for i in range(lab + 1)] for z in (.138, .040)]
    T.sheet('label', rows)
    T.sheet('tab', [[(.1015 * math.sin(math.radians(150 + 30 * i)), -.1015 * math.cos(math.radians(150 + 30 * i)), z) for i in range(3)] for z in (.118, .05)])
    c = T.coat()
    p = c['far.brine']                                          # lit from behind: the vinegar glows
    p.rect(0, 0, p.w, p.h, ('brine', 3)).rect(0, 0, p.w, 7, ('brine', 4)).rect(0, p.h - 7, p.w, 7, ('brine', 2))
    g = random.Random(3)
    for _ in range(26):                                         # peppercorns and seeds
        p.rect(g.randrange(p.w), g.randrange(4, p.h), 2, 2, g.choice((('brine', 1), ('brine', 4), ('wood', 2))))
    c['far.bed'].rect(0, 0, 64, 64, ('brine', 2))
    for k in ('glass.side', 'glass.foot'):
        p = c[k]
        p.rect(0, 0, p.w, p.h, ('brine', 4), 40)
    p = c['glass.side']
    p.rect(0, 0, p.w, 3, ('mint', 5), 90).rect(0, p.h - 3, p.w, 3, ('brine', 2), 120)
    for i in range(4):                                          # light down the shoulder, wherever you stand
        x = int((i + .62) * p.w / 4)
        p.rect(x, 3, 3, p.h - 8, '#f6ffe2', 150).rect(x + 4, 5, 1, p.h - 14, '#f6ffe2', 100)
    c['glass.foot'].rect(0, 0, 32, 32, ('brine', 2), 190)
    for k in ('onion', 'onion2'):
        p = c[k]
        p.rect(0, 0, 10, 10, '#7f8648').disc(5, 5, 4.7, '#c3c78c').disc(4.7, 4.5, 4.1, '#e6e5bd').disc(4.2, 3.8, 3.0, '#f6f4d8').disc(3.4, 3.0, 1.5, '#ffffff')
        p.rect(7, 3, 1, 5, '#cfd09c').rect(5, 7, 1, 2, '#cfd09c')
        if k == 'onion':
            p.rect(4, 0, 2, 1, '#9b8a4a')
        else:
            p.rect(4, 9, 3, 1, '#a98a4c').rect(5, 8, 1, 1, '#c4ab70')
    c.keep('far', 'glass', 'onion', 'onion2')
    # the lid: pressed, gold, and a paper seal somebody has already picked at
    GOLD = ['#5e3a0e', '#8f5e19', '#b98529', '#d8a944', '#f3d98a']      # old brass: the lemon lid belongs to the fish
    p = c['lid.skirt']
    p.rect(0, 0, p.w, p.h, GOLD[2])
    for x in range(0, p.w, 4):
        p.rect(x, 0, 2, p.h, GOLD[1])
    p.rect(0, 0, p.w, 1, GOLD[3])
    c['lid.curl'].rect(0, 0, 128, 32, GOLD[1])
    p = c['lid.top']
    cx = p.w / 2
    p.rect(0, 0, p.w, p.h, GOLD[2]).disc(cx, cx, cx * .84, GOLD[1]).disc(cx, cx + .6, cx * .78, GOLD[2]).disc(cx, cx, cx * .34, GOLD[3]).disc(cx, cx + .4, cx * .24, GOLD[2])
    # the label
    p = c['label']
    w = p.w
    p.rect(0, 0, w, p.h, '#f2ead0').rect(0, 0, w, 1, ('leaf', 2)).rect(0, p.h - 1, w, 1, ('leaf', 2))
    p.rect(1, 6, w - 2, 7, ('leaf', 1))
    middle(p, 7, 'CEBOLA', '#f2ead0', cx=w / 2)
    lines(p, 3, 2, [(5, 8, 6)], ('leaf', 2), 2)
    lines(p, 5, 3, [], ('leaf', 2), 2)
    p.rect(w // 2 - 4, 1, 9, 4, '#f2ead0').disc(w / 2, 3.2, 3.4, '#c98a3a', 2.2).disc(w / 2 - .8, 2.8, 1.6, '#eac27c', 1.2)
    p = c['tab']
    p.rect(0, 0, p.w, p.h, '#f2ead0')
    barcode(p, 0, 1, p.w, p.h - 2, 30, paper='#f2ead0')
    T.label = ((0, .1015, .084), 180, 0)
    return c.finish(form=.4, contact=1.0)


# ---------------------------------------------------------------- fish flakes

def fishflakes():
    """A card drum with a big yellow snap lid: wide on top, narrow at the foot, one thumb tab."""
    T = Thing('fishflakes', smooth=45)
    N = 14
    T.lathe('tub', [(0, .004, 'foot'), (.072, .004), (.076, 0), (.080, .006, 'side'), (.0875, .188)], N)
    T.lathe('lid', [(.0875, .186, 'under'), (.1, .187), (.1015, .192, 'skirt'), (.1015, .236), (.096, .246, 'top'), (.078, .2465), (.074, .240), (0, .240)], N)
    T.box('tab', .046, .024, .010, at=(0, 0, 0), bevel=.003, M=turn_by(turn=24, at=(.0395, -.0985, .194)))
    c = T.coat()
    p = c['tub.side']
    w, h = p.w, p.h
    ORANGE, RUST = '#f27a22', '#8a3208'
    p.rect(0, 0, w, h, ORANGE).rect(0, h - 1, w, 1, '#a9470f')
    p.rect(0, 8, w, 11, '#17457f').rect(0, 8, w, 1, '#3f86cc').rect(0, 18, w, 1, '#0d2c55')
    for cx in (w // 2, 0, w):                                   # front and back alike; the seam runs through the back
        art(p, cx - 8, 9, B.FISH, y='#ffd23b', e='#0b1220')
        for x, y, col in ((2, 5, '#e8462c'), (6, 3, '#7fc04a'), (4, 6, '#b5691f'), (9, 5, '#e8462c'), (7, 6, '#7fc04a'), (10, 4, '#fff1a8'), (5, 4, '#fff1a8')):
            p.px(cx - 8 + x, 9 + y, col)
        p.rect(cx + 10, 11, 2, 2, '#8fd0f0').rect(cx + 13, 14, 1, 1, '#8fd0f0').rect(cx - 12, 12, 2, 2, '#8fd0f0')
    middle(p, 1, 'ROBALO', RUST, step=lambda i: (0, 1, 0, 0, 1, 0)[i])        # letters that swim
    lines(p, w // 2 - 9, h - 3, [(7, 4, 6)], RUST, 2)
    barcode(p, 0, 9, 6, 9, 41)
    barcode(p, w - 7, 9, 7, 9, 42)
    c['tub.foot'].rect(0, 0, 32, 32, '#b98f5a').rect(4, 10, 14, 1, '#7d5a33')
    p = c['lid.skirt']
    p.rect(0, 0, p.w, p.h, '#ffcf33')
    for x in range(0, p.w, 4):
        p.rect(x, 1, 2, p.h - 1, '#e0a41c')
    p.rect(0, 0, p.w, 1, '#fff0a6')
    c['lid.under'].rect(0, 0, 32, 32, '#b57a12')
    p = c['lid.top']
    r = p.w / 2
    p.rect(0, 0, p.w, p.h, '#ffd84a').disc(r, r, r * .78, '#c98f16').disc(r, r + .7, r * .73, '#ffcf33')
    q = Pix(16, 8)
    art(q, 0, 0, B.FISH, y='#d98a12', e='#8a5208')
    p.blit(q, int(r - 8), int(r - 4))
    for k in 'frbltu':
        c['tab_' + k].rect(0, 0, 16, 16, '#ffd84a')
    T.label = ((0, .085, .10), 180, 0)
    return c.finish(form=.45, contact=1.3)


MAKE = dict(sandwich=sandwich, sandwich_b=lambda: sandwich(True), water=water, newspaper=newspaper, newspaper_b=lambda: newspaper(True), painkillers=painkillers,
            socks=socks, socks_b=lambda: socks(True), bulb=bulb, pickles=pickles, fishflakes=fishflakes)

if __name__ == '__main__':
    for k in sys.argv[1:] or MAKE:
        c = MAKE[k]()
        print(c.T.report())
        study(c, HERE / 'review' / f'{k}.png')
