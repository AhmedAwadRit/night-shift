"""The other seventeen. The same way of working as first.py."""
import math
import random
import sys

import numpy as np

import brands as B
from brands import art, barcode, biro, gun, lines, middle, upright, wide, word
from kit import D, HERE, Pix, Thing, ease, noise, study, turn_by

WHITE = '#f4f8f2'


def pillow(T, name, W, H, deep, seals=(.052, .046), nu=8, nv=9, waist=.05, sag=.8, lean=.0, crease=.007, seed=0, flip=1, foot=.0):
    """A bag sealed flat at both ends and full of air in between: a front and a back that meet at
    the sides. sag: under 1 the fullest part sits low. foot: how far the lower seal is tucked back."""
    g = random.Random(seed)
    bump = [g.uniform(-1, 1) for _ in range((nu + 1) * (nv + 1))]
    zs = [H, H - seals[0]] + [H - seals[0] - (H - sum(seals)) * k / (nv - 2) for k in range(1, nv - 2)] + [seals[1], 0]
    for side, face in ((-1, 'f'), (1, 'b')):
        rows = []
        for j, z in enumerate(zs):
            t = np.clip((H - seals[0] - z) / (H - sum(seals)), 0, 1)
            full = math.sin(math.pi * t ** sag) ** .62 if 0 < t < 1 else 0
            half = W / 2 * (1 - waist * full)
            row = []
            for i in range(nu + 1):
                s = (2 * i / nu - 1) * flip
                d = deep / 2 * full * (1 - abs(s) ** 2.6) ** .62 + .004
                near = max(0, 1 - t * 5) + max(0, 1 - (1 - t) * 6)
                fold = crease * near * (1 if i % 2 else -1) * (0 < i < nu) * (0 < t < 1 or .6)
                q = bump[j * (nu + 1) + i] * .0045 * full * (0 < i < nu)
                x = s * half * flip
                y = side * (d + (fold if 0 < t < 1 else 0) + q) + (fold * .5 if t in (0, 1) else 0)
                if z > H - seals[0] - 1e-6:
                    y += lean * (z - H + seals[0])
                if z < seals[1] - 1e-6:
                    y += foot
                row.append((x, y, z + (.004 * (i % 2) if j == 0 else 0)))
            rows.append(row if side < 0 else row[::-1])
        T.sheet(f'{name}_{face}', rows, tri=True)
    return T


def crimp(p, y, h, light, dark, n=2):
    """The pressed ends of a bag: ribs you could play."""
    for x in range(0, p.w, 2 * n):
        p.rect(x, y, n, h, light).rect(x + n, y, n, h, dark)


# ---------------------------------------------------------------- crisps

def crisps(b=False):
    """A yellow pillow with red ends. Mostly air, and says so."""
    T = Thing('crisps_b' if b else 'crisps', smooth=62)
    pillow(T, 'bag', .288, .362, .206, waist=.12, lean=-.35 if not b else .3, seed=3 if not b else 8, flip=1 if not b else -1)
    T.label = ((0, .072, .097), 180, 36)
    T.centre()
    c = T.coat()
    YEL, RED, DEEP = '#ffc81f', '#e23a1c', '#ab2512'
    for k in 'fb':
        p = c['bag_' + k]
        w, h = p.w, p.h
        p.rect(0, 0, w, h, YEL)
        crimp(p, 0, 7, RED, DEEP)
        crimp(p, h - 6, 6, RED, DEEP)
        p.rect(0, 7, w, 1, WHITE).rect(0, h - 7, w, 1, WHITE)
        cx, cy = w // 2, 29
        if k == 'f':
            word(p, cx - 17, 9, 'BATATA', RED, 'chunk', 0, step=lambda i: (0, 1, 0, 1, 0, 1)[i])
            p.disc(cx, cy, 13, RED, 11.5).disc(cx, cy, 11.8, WHITE, 10.3)
            for x, y, r in ((cx - 5, cy - 3, 6), (cx + 5, cy - 2, 6), (cx, cy + 3, 6.5)) if not b else ((cx + 4, cy - 4, 6), (cx - 5, cy, 6.4), (cx + 4, cy + 3, 6)):
                p.disc(x, y, r, '#a9651a', r * .74).disc(x, y, r - 1, '#f2b134', r * .74 - 1).disc(x - 1, y - 1, r * .5, '#ffdc7a', r * .22)
            y = h - 15
            p.rect(3, y, w - 6, 7, RED).rect(3, y + 6, w - 6, 1, DEEP).rect(1, y + 1, 2, 6, DEEP).rect(w - 3, y + 1, 2, 6, DEEP)
            word(p, cx - 15, y + 1, 'LESS AIR', WHITE)
        else:
            p.rect(7, 12, w - 14, 22, WHITE)
            lines(p, 9, 14, [(9, 6, 5), (4, 12, 3), (14, 6), (6, 5, 8), (11, 9), (3, 7, 8), (10, 4)], '#b98a3a', 2)
            barcode(p, w // 2 - 8, 36, 16, 8, 51)
    return c.finish(form=.5, contact=.9)


# ---------------------------------------------------------------- candles

def candles():
    """Seven household candles, not two the same height, in blue paper. Candeias is a surname, and the
    feast in February when candles are blessed. One has been lit already: somebody brought it back."""
    T = Thing('candles', smooth=70)
    r, s = .0315, .066
    at = [(-s / 2, .866 * s), (s / 2, .866 * s), (-s, 0), (0, 0), (s, 0), (-s / 2, -.866 * s), (s / 2, -.866 * s)]
    tall = [.352, .336, .318, .345, .330, .300, .322]
    for i, ((x, y), h) in enumerate(zip(at, tall)):
        used = i == 5
        n = 'used' if used else 'wax'
        T.lathe(n, [(r, 0, 'side'), (r, h - .016), (r * .62, h - .003 if not used else h - .013, 'tip'), (0, h if not used else h - .018)], 6, (x, y, 0), turn=30, like=n)
        a = i * 1.9
        q = [(x, y, h - .006), (x + .002 * math.cos(a), y, h + .013), (x + .009 * math.cos(a), y + .009 * math.sin(a), h + .026)]
        if used:
            q = [(x, y, h - .02), (x + .003, y, h - .002), (x + .013, y - .002, h + .004)]
        T.tube('wick' if not used else 'burnt', q, .0046, 3, ends=False)
    for dx, dz, l in ((-.019, .0, .062), (.008, .0, .038)):                      # wax that ran down and stopped
        x, y, h = at[5][0], at[5][1], tall[5] - .012
        out = np.array([dx, -math.sqrt(max(0, .0305 ** 2 - dx * dx)), 0])
        T.tube('drip', [(x + out[0] * .8, y + out[1] * .8, h), (x + out[0] * 1.04, y + out[1] * 1.04, h - .008), (x + out[0] * 1.06, y + out[1] * 1.06, h - l)], (.005, .0055, .0075), 4)
    # paper, pulled tight round the outside
    N = 18
    ring = []
    for i in range(N):
        a = -math.pi + math.tau * i / N
        n = np.array([math.sin(a), -math.cos(a)])
        c0 = max(at, key=lambda q: q[0] * n[0] + q[1] * n[1])
        ring.append(np.array(c0) + n * (r + .003))
    T.sheet('band', [[(*q, z) for q in ring] for z in (.236, .062)], loop=True)
    hexa = [(*(np.array([math.sin(math.radians(a)), -math.cos(math.radians(a))]) * (s + r)), 0) for a in range(30, 390, 60)]
    T.flat('under', hexa, [(5, 4, 3, 2, 1, 0)], (-1, 0, 0), (0, 1, 0))
    T.label = ((.075, .062, .17), 129, 0)
    c = T.coat()
    WAX = '#f8edcb'
    for n in ('used', 'wax'):
        p = c[n + '.side']
        p.rect(0, 0, p.w, p.h, WAX)
        for x in range(2, p.w, 8):
            p.rect(x, 0, 2, p.h, '#fffbe8')
        c[n + '.tip'].rect(0, 0, 32, 32, '#fffbe8' if n == 'wax' else '#e8d6a2')
    c['wick'].rect(0, 0, 16, 16, '#fff6d8')
    c['burnt'].rect(0, 0, 16, 16, '#1b1512')
    c['drip'].rect(0, 0, 16, 32, '#fffdf0')
    c['under'].rect(0, 0, 64, 64, '#b9ab84')
    p = c['band']
    w, h = p.w, p.h
    BLUE, GOLD = '#2f3a8c', '#ffc53a'
    p.rect(0, 0, w, h, BLUE).rect(0, 1, w, 1, GOLD).rect(0, h - 2, w, 1, GOLD)
    for cx in (w // 2, 0, w):
        # a flame, eight wide, that is still a flame at a quarter of the size
        for y, (l, q) in enumerate(((0, 1), (0, 2), (-1, 2), (-1, 3), (-2, 3), (-3, 4), (-3, 4), (-3, 4), (-2, 3), (-1, 2))):
            p.rect(cx + l - 1, 4 + y, q - l + 1, 1, GOLD)
        p.rect(cx - 2, 9, 3, 4, '#fff6cf').rect(cx - 1, 7, 1, 2, '#fff6cf')
    cx = w // 2
    word(p, cx - 12, 15, 'CANDEIAS', '#fbf6e6')
    word(p, cx + 8, 5, '7', '#fbf6e6')
    for i in range(3):
        p.rect(cx + 14 + i * 4, 6, 2, 6, '#fbf6e6').rect(cx + 14 + i * 4, 4, 2, 1, GOLD)
    barcode(p, w - 18, 6, 14, 9, 52)
    lines(p, 6, 6, [12, (4, 7), 12, (9, 2)], '#8f98d8', 3)
    return c.finish(form=.5, contact=1.2)


# ---------------------------------------------------------------- salt

def salt():
    """A card drum of cooking salt, its tin spout standing up like an ear."""
    T = Thing('salt', smooth=50)
    N = 14
    T.lathe('tub', [(0, .003, 'foot'), (.072, .003), (.077, 0), (.081, .006, 'side'), (.081, .250), (.079, .257, 'rim'), (.072, .257), (.071, .249, 'lid'), (0, .249)], N)
    M = turn_by(turn=38, at=(.012, .016, .249))
    T.prism('spout', [(0, 0), (.040, 0), (.070, .040), (.056, .054)], .042, -.021, M=M)
    T.label = ((-.048, .066, .175), -144, 0)
    c = T.coat()
    BLUE, DEEP = '#1f63c4', '#123f86'
    p = c['tub.side']
    w, h = p.w, p.h
    p.rect(0, 0, w, h, BLUE).rect(0, h - 15, w, 13, WHITE).rect(0, h - 16, w, 1, DEEP).rect(0, h - 1, w, 1, DEEP)
    for cx in (w // 2, 0, w):
        for y in range(9):                                      # a heap of it, drying
            p.rect(cx - 1 - y, 6 + y, 2 + 2 * y, 1, WHITE)
            p.rect(cx + 1 + y // 2, 6 + y, y - y // 2, 1, '#bcd2ec')
        p.rect(cx - 13, 15, 26, 1, '#7fb0ee')
    middle(p, h - 13, 'SALT', DEEP, 'fat', gap=1)
    for x in (2, w - 16):
        lines(p, x, h - 12, [13, (5, 7), 13, (8, 4)], '#7f97b8', 2)
    barcode(p, 1, 5, 11, 9, 53)
    c['tub.foot'].rect(0, 0, 32, 32, '#9a8358').rect(5, 10, 11, 1, '#6d5a38')
    c['tub.rim'].rect(0, 0, 32, 32, WHITE)
    p = c['tub.lid']
    p.rect(0, 0, 32, 32, '#e6ece4')
    biro(p, 3, 9, '20', ('navy', 3), 2)
    for k in ('spout', 'spout_back', 'spout_rim'):
        p = c[k]
        p.rect(0, 0, 64, 64, ('foil', 4))
        for y in range(0, p.h, 3):
            p.rect(0, y, p.w, 1, ('foil', 3))
    return c.finish(form=.45, contact=1.2)


# ---------------------------------------------------------------- plant food

def plantfood():
    """A green jug with its neck to one side, so that you can hold it and still aim."""
    T = Thing('plantfood', smooth=58)
    N, off = 14, .036

    def neck(P):
        P[:, 0] -= off * ease((P[:, 2] - .196) / .072)
        return P
    T.lathe('jug', [(0, .005, 'foot'), (.076, .005), (.083, 0), (.093, .014, 'body'), (.093, .200), (.085, .226), (.062, .252), (.038, .272), (.031, .284)], N, sx=1, sy=.74, warp=neck)
    T.tube('grip', [(-.018, 0, .268), (.012, 0, .288), (.046, 0, .286), (.074, 0, .258), (.083, 0, .206)], .0125, 5, ends=False)
    T.lathe('cap', [(.036, .277, 'ring'), (.041, .280), (.0385, .287, 'side'), (.0365, .331), (.032, .338, 'lid'), (0, .338)], 12, (-off, 0, 0))
    T.label = ((.046, .060, .065), 150, 0)
    c = T.coat()
    GREEN, DEEP, CREAM = '#2b9444', '#1b5e2c', '#fff3cc'
    p = c['jug.body']
    w, h = p.w, p.h
    p.rect(0, 0, w, h, GREEN)
    top = h - 24
    p.rect(0, top, w, 22, CREAM).rect(0, top, w, 1, DEEP).rect(0, h - 3, w, 1, DEEP)
    for cx in (w // 2, 0, w):                                   # two leaves on a stalk
        q = Pix(20, 13)
        for y in range(6):
            k = (3, 5, 7, 7, 6, 3)[y]
            q.rect(9 - k - (0 if y > 3 else 1), y, k, 1, GREEN).rect(11 + (0 if y > 3 else 1), y, k, 1, GREEN)
        q.rect(3, 2, 6, 1, '#8fd06a').rect(12, 2, 5, 1, '#8fd06a').rect(9, 4, 2, 9, DEEP)
        p.blit(q, cx - 10, top + 2)
    middle(p, h - 9, 'HORTA', DEEP, 'tiny')
    lines(p, w // 2 + 12, top + 4, [6, 4, 6, 5, 3], '#b9a878', 3)
    barcode(p, w - 11, h - 12, 11, 8, 54)
    c['jug.foot'].rect(0, 0, 32, 32, DEEP)
    c['grip'].rect(0, 0, 32, 32, '#38ab54')
    p = c['cap.side']
    p.rect(0, 0, p.w, p.h, WHITE)
    for x in range(0, p.w, 4):
        p.rect(x, 1, 2, p.h, '#c6d2c8')
    c['cap.lid'].rect(0, 0, 16, 16, WHITE).disc(4.5, 4.5, 2.4, '#dfe8dd')
    c['cap.ring'].rect(0, 0, 32, 32, '#d3ddd2')
    return c.finish(form=.5, contact=1.1)


# ---------------------------------------------------------------- bird seed

def birdseed():
    """A paper sack sewn shut across the top, the string left long for pulling."""
    T = Thing('birdseed', smooth=48)
    N = 14
    g = random.Random(5)
    rows = []
    for z, a, b_, p_ in ((.330, .137, .010, .9), (.296, .136, .036, .8), (.238, .137, .072, .62), (.150, .142, .096, .55), (.060, .141, .100, .5), (.010, .135, .094, .48), (0, .128, .088, .48)):
        row = []
        for i in range(N):
            t = -math.pi + math.tau * i / N
            s, k = math.sin(t), math.cos(t)
            q = g.uniform(-.0035, .0035) if 0 < z < .3 else 0
            row.append((math.copysign(abs(s) ** p_, s) * a, -math.copysign(abs(k) ** p_, k) * (b_ + q), z))
        rows.append(row)
    T.sheet('sack', rows, loop=True)
    T.flat('under', rows[-1], [tuple(range(N))], (-1, 0, 0), (0, -1, 0))
    T.box('tape', .284, .024, .046, at=(0, 0, .326), M=turn_by(roll=-1.2))
    T.tube('string', [(.138, 0, .352), (.156, -.004, .350), (.158, -.012, .322), (.150, -.016, .296)], .0046, 3)
    T.label = ((.098, .066, .24), 133, 0)
    c = T.coat()
    KRAFT, DIM, GREEN, BLUE = '#d9b67c', '#b98f55', '#2a8a49', '#2c78d2'
    p = c['sack']
    w, h = p.w, p.h
    p.rect(0, 0, w, h, KRAFT)
    for x in range(0, w, 4):
        p.rect(x, 0, 1, h, '#d2ad72')
    p.rect(0, 0, w, 6, GREEN).rect(0, h - 3, w, 3, DIM)
    cx = w // 2
    # a bird, thirteen across, looking left at what is in the bag
    BIRD = ['.....bbbbbb.........', '...bbbbbbbbb........', '..bbwwbbbbbbb.......', 'yybbwkbbbbbbbb......', 'yyybbbbbbbbbbbbb....', '..bbbbbdddddbbbbb...', '..lbbbdddddddbbbbbbb', '..llbbbddddddddbbbbb', '...lllbbddddddddbb..', '....lllbbbbdddbb....', '.....lllllbbbb......', '........o..o........']
    for x0 in (cx, 0, w):
        art(p, x0 - 10, 7, BIRD, b=BLUE, w='#ffffff', y='#ffb42e', l='#bfe0ff', d='#174c94', k='#101820', o='#7a4a1c')
        # the window: seed, behind a hole in the paper
        q = Pix(24, 12)
        q.disc(12, 6, 12, '#8a5f2c', 6).disc(12, 6, 11, '#c08a3e', 5)
        for _ in range(64):
            q0 = (g.randrange(24), g.randrange(12))
            if ((q0[0] - 12) / 10.5) ** 2 + ((q0[1] - 6) / 4.8) ** 2 < 1:
                q.rect(*q0, 2, 1, g.choice(('#ffd766', '#ffe9a8', '#2b2019', '#6f3f1a', '#f0b13c', '#f0b13c')))
        p.blit(q, x0 - 12, 27)
    middle(p, 20, 'PARDAL', '#6b4418')
    lines(p, cx + 14, 12, [5, 3, 5, 4], DIM, 3)
    barcode(p, w - 22, 10, 14, 8, 55, paper=KRAFT)
    c['under'].rect(0, 0, 64, 64, '#a47c46').rect(0, c['under'].h // 2, 64, 1, '#7d5a30')
    for k in 'frbltu':
        p = c['tape_' + k]
        p.rect(0, 0, p.w, p.h, GREEN).rect(0, 0, p.w, 1, '#4fb56c')
        if k in 'fb':
            for x in range(1, p.w, 4):
                p.rect(x, 2, 2, 1, WHITE)
    c['string'].rect(0, 0, 16, 32, WHITE)
    return c.finish(form=.45, contact=1.2)


# ---------------------------------------------------------------- biscuits

def biscuits():
    """A roll of butter biscuits: pink paper, and a clear end so that you know what you get."""
    T = Thing('biscuits', smooth=50)
    N = 14
    T.lathe('roll', [(0, .003, 'foot'), (.072, .003), (.080, 0), (.0855, .007, 'side'), (.0855, .214), (.081, .220, 'fold'), (.074, .216)], N)
    prof = [(.070, .205, 'edge')]
    for k in range(3):
        z = .214 + .024 * k
        prof += [(.0785, z + .003), (.0785, z + .017), (.070, z + .022)]
    prof[-1] = (.072, .2835, 'top')
    prof += [(.030, .2835), (.022, .2805), (0, .2805)]
    T.lathe('bix', prof, N)
    T.lathe('film', [(.0835, .214, 'wall'), (.0835, .284), (.077, .296, 'end'), (.030, .300), (0, .304)], N, glass=True)
    T.lathe('seal', [(.026, .2995, 'gold'), (.024, .306), (0, .307)], 8)
    T.label = ((-.041, .075, .11), -151, 0)
    c = T.coat()
    PINK, DEEP, CREAM = '#ee6f96', '#a8325c', '#fff0d2'
    p = c['roll.side']
    w, h = p.w, p.h
    p.rect(0, 0, w, h, PINK)
    for x in range(0, w, 8):                                    # candy stripes top and bottom
        p.rect(x, 0, 4, 3, CREAM).rect(x + 4, h - 4, 4, 3, CREAM)
    p.rect(0, 3, w, 1, DEEP).rect(0, h - 5, w, 1, DEEP).rect(0, h - 1, w, 1, DEEP)
    for cx in (w // 2, 0, w):
        p.disc(cx, 13, 11.5, CREAM, 8)
        p.disc(cx, 11, 5.4, '#a8661f', 5.0).disc(cx, 11, 4.4, '#eab25a', 4.0).disc(cx - .5, 10.4, 2.4, '#f7d08a', 2)
        for a in range(0, 360, 60):
            p.px(int(cx + 3 * math.cos(math.radians(a))), int(11 + 2.7 * math.sin(math.radians(a))), '#a8661f')
        p.rect(cx - 15, 16, 31, 7, CREAM)
        middle(p, 17, 'BISCAIA', DEEP, cx=cx) if cx == w // 2 else lines(p, cx - 12, 18, [24, (9, 14)], DEEP, 2)
    barcode(p, 1, 9, 9, 8, 56)
    c['roll.foot'].rect(0, 0, 32, 32, '#c9647f')
    c['roll.fold'].rect(0, 0, 32, 32, '#f4a5ba')
    p = c['bix.edge']
    p.rect(0, 0, p.w, p.h, '#e2a24a')
    z = c.of('bix.edge', c.z)
    r = np.hypot(c.of('bix.edge', c.x), c.of('bix.edge', c.y))
    p.a[r < .0750, :3] = B.rgb('#b0702c')
    for x in range(0, p.w, 4):
        m = np.zeros(r.shape, bool)
        m[:, x:x + 1] = True
        p.a[m & (r > .0765), :3] = B.rgb('#d0913c')
    p = c['bix.top']
    k = p.w / 2
    p.rect(0, 0, p.w, p.h, '#c98634').disc(k, k, k - 1.2, '#efb85e').disc(k, k, k * .62, '#dc9d42').disc(k, k, k * .52, '#f3c473')
    for a in range(0, 360, 45):
        p.rect(int(k + k * .75 * math.cos(math.radians(a)) - .5), int(k + k * .75 * math.sin(math.radians(a)) - .5), 1, 1, '#a8661f')
    for k2 in ('film.wall', 'film.end'):
        p = c[k2]
        p.rect(0, 0, p.w, p.h, ('mint', 5), 14)
        if k2 == 'film.wall':
            for i in range(5):
                x = int((i + .35) * p.w / 5)
                p.rect(x, 0, 2, p.h, ('mint', 5), 170).rect(x + 3, 1, 1, p.h, ('mint', 5), 90)
        else:
            yy, xx = np.mgrid[0:p.h, 0:p.w] + .5
            a = np.degrees(np.arctan2(yy - p.h / 2, xx - p.w / 2)) % 45         # pleats
            m = a < 9
            p.a[m] = (*B.rgb(('mint', 5)), 120)
    c['seal.gold'].rect(0, 0, 16, 16, '#f1cd66').disc(3.4, 3.4, 2, '#dba637')
    c.keep('film')
    return c.finish(form=.4, contact=1.1)


# ---------------------------------------------------------------- chocolate

def chocolate():
    """A thin bar with its foil folded down as far as the third row, as in the picture on the wrapper."""
    T = Thing('chocolate', smooth=30)
    W, Y = .216, .0175
    T.box('sleeve', W, 2 * Y, .176, bevel=.003, skip='t')
    # the bar: a plate with squares standing out of it, front and back
    T.box('bar', .198, .018, .146, at=(0, 0, .160), skip='u')
    s, b, h = .066, .010, .0085
    for side in (-1, 1):
        for i in range(3):
            for j in range(2):
                cx, cz = (i - 1) * s, .176 + s * (j + .5) - .004
                o = [(-s / 2 + .003, -s / 2 + .003), (s / 2 - .003, -s / 2 + .003), (s / 2 - .003, s / 2 - .003), (-s / 2 + .003, s / 2 - .003)]
                q = [(x * .68, z * .68) for x, z in o]
                P = [((x if side < 0 else -x) + cx, side * .009, z + cz) for x, z in o] + [((x if side < 0 else -x) + cx, side * (.009 + h), z + cz) for x, z in q]
                T.flat('square', P, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], (-side, 0, 0), (0, 0, 1))
    # foil, folded back over the edge of the paper: a torn collar
    N = 20
    g = random.Random(2)
    low, high = [], []
    for i in range(N):
        t = -math.pi + math.tau * i / N
        u, k = math.sin(t), math.cos(t)
        x, y = math.copysign(abs(u) ** .4, u) * (W / 2 - .001), -math.copysign(abs(k) ** .4, k) * (Y - .001)
        low.append((x, y, .172))
        o = .003 if i % 2 else .008
        high.append((x + math.copysign(o * .8, x) * (abs(u) > .5), y + math.copysign(o, y), (.196 if i % 2 else .226) + g.uniform(-.006, .006)))
    T.sheet('foil', [high, low], loop=True)
    T.sheet('foil_in', [[(x * .985, y * .9, z) for x, y, z in high][::-1], [(x * .97, y * .8, z) for x, y, z in low][::-1]], loop=True)
    T.label = ((0, Y, .05), 180, 0)
    c = T.coat()
    PLUM, DEEP, GOLD = '#8b47c9', '#4f2180', '#ffcf4a'
    for k in 'fb':
        p = c['sleeve_' + k]
        w, h_ = p.w, p.h
        p.rect(0, 0, w, h_, PLUM).rect(0, h_ - 2, w, 1, GOLD).rect(0, h_ - 1, w, 1, DEEP)
        if k == 'f':
            middle(p, 3, 'FINO', GOLD, 'fat', gap=1)
            p.rect(2, 15, w - 4, 1, GOLD)
            lines(p, 4, 17, [(7, 4, 8)], '#b58ad6', 2)
        else:
            lines(p, 3, 3, [(9, 4, 6), (5, 12), (8, 8, 3), (12, 6)], '#b58ad6', 2)
            barcode(p, 6, 12, 16, 8, 60)
    for k in 'rl':
        p = c['sleeve_' + k]
        p.rect(0, 0, p.w, p.h, PLUM).rect(0, p.h - 2, p.w, 1, GOLD)
    c['sleeve_u'].rect(0, 0, 64, 16, DEEP)
    BROWN = ['#5a321a', '#6b3d1f', '#875029', '#9c6335', '#b67d4b']
    for k in 'frblt':
        c['bar_' + k].rect(0, 0, 64, 64, BROWN[1])
    p = c['square']
    w = p.w
    p.rect(0, 0, w, w, BROWN[2])                                # the bevels, then the face with an F pressed into it
    p.rect(0, 0, w, 1, BROWN[4]).rect(0, 0, 1, w, BROWN[3]).rect(0, w - 1, w, 1, BROWN[0]).rect(w - 1, 0, 1, w, BROWN[1])
    p.rect(3, 3, 2, 1, BROWN[3]).rect(3, 4, 1, 1, BROWN[3])
    for k in ('foil', 'foil_in'):
        p = c[k]
        for x in range(0, p.w):
            p.rect(x, 0, 1, p.h, ('#ffd95e', '#ffd95e', '#fff2b4', '#e0a02e', '#b9781c')[(x * 7 // 5) % 5])
    return c.finish(form=.35, contact=1.0)


# ---------------------------------------------------------------- glue

def glue():
    """Strong glue, tied to a card cut like a warning sign, the red nozzle uppermost."""
    T = Thing('glue', smooth=50)
    w, h, e = .110, .346, .226
    T.prism('card', [(-w, 0), (w, 0), (w, e), (.030, h), (-.030, h), (-w, e)], .010, .030)
    N = 12
    T.lathe('bottle', [(0, .006, 'foot'), (.043, .006), (.049, .012, 'side'), (.049, .128), (.042, .148), (.021, .160), (.020, .166)], N, (0, -.006, 0), sx=1.18, sy=.80)
    T.lathe('nozzle', [(.029, .162, 'ring'), (.029, .172), (.021, .178, 'side'), (.009, .228), (.004, .232), (0, .232)], 8, (0, -.006, 0))
    T.label = ((0, .04, .07), 180, 0)
    c = T.coat()
    YEL, INK, RED = '#ffd21c', '#16191d', '#e4301f'
    for k in ('card', 'card_back'):
        p = c[k]
        yy, xx = np.mgrid[0:p.h, 0:p.w]
        p.rect(0, 0, p.w, p.h, YEL)
        p.a[(((xx + yy) % 12) < 4) & (yy > 16)] = (*B.rgb(INK), 255)            # more yellow than black, or the far end of the shop turns it olive
        p.rect(p.w // 2 - 3, 2, 6, 3, '#4a3a08')                                 # the hole for the hook
        x0 = p.w // 2 - 11
        word(p, x0, 9, 'PEGADO', INK)
        for x, n in ((0, 2), (6, 1), (10, 1), (17, 2), (22, 1)):                 # it runs
            p.rect(x0 + x, 14, 1, n, INK)
    p = c['card_back']
    p.rect(3, 19, p.w - 6, 22, WHITE)
    lines(p, 5, 21, [(9, 5), (4, 11), (7, 7), (12, 3)], '#7f7f78', 2)
    barcode(p, 6, 31, 16, 8, 61)
    c['card_rim'].rect(0, 0, 256, 8, '#c9a51c')
    p = c['bottle.side']
    bw, bh = p.w, p.h
    p.rect(0, 0, bw, bh, WHITE).rect(0, 5, bw, 1, '#cdd6cf')
    p.rect(0, bh - 14, bw, 11, RED).rect(0, bh - 14, bw, 1, '#a51c12').rect(0, bh - 4, bw, 1, '#a51c12')
    for cx in (bw // 2, 0, bw):
        for y, (l, q) in enumerate(((0, 1), (0, 1), (-1, 2), (-2, 3), (-3, 4), (-3, 4), (-3, 4), (-2, 3))):     # a drop, about to be a mistake
            p.rect(cx + l - 1, bh - 13 + y, q - l + 1, 1, WHITE)
        p.rect(cx - 2, bh - 8, 1, 2, '#f0b0a6')
    c['bottle.foot'].rect(0, 0, 32, 32, '#d7ddd5')
    c['nozzle.side'].rect(0, 0, 32, 32, RED)
    c['nozzle.ring'].rect(0, 0, 32, 32, '#f0523f')
    return c.finish(form=.45, contact=1.0)


# ---------------------------------------------------------------- batteries

def batteries():
    """Four cells in a paper band, hung on a tab with a spark on it. Nothing else has nubs."""
    T = Thing('batteries', smooth=50)
    r, s = .0305, .0625
    for i in range(4):
        T.lathe('cell', [(.026, 0), (r, .005, 'side'), (r, .252), (.026, .260, 'end'), (.0135, .261), (.0120, .280), (0, .281)], 10, ((i - 1.5) * s, 0, 0))
    T.prism('card', [(-.118, .010), (.118, .010), (.118, .236), (.066, .250), (.066, .334), (.050, .350), (-.050, .350), (-.066, .334), (-.066, .250), (-.118, .236)], .006, .0255)
    N, e, q = 16, s * 1.5, r + .0025
    ring = []
    for i in range(N):
        a = -math.pi + math.tau * (i + .5) / N
        n = np.array([math.sin(a), -math.cos(a)])
        ring.append(np.array([math.copysign(e, n[0]), 0]) + n * q)
    T.sheet('band', [[(*k, z) for k in ring] for z in (.154, .066)], loop=True)
    e, q = e + r * .8, r * .8
    T.flat('under', [(-e, -q, .001), (e, -q, .001), (e, q, .001), (-e, q, .001)], [(3, 2, 1, 0)], (-1, 0, 0), (0, 1, 0))
    T.label = ((-.018, .034, .11), 180, 0)
    c = T.coat()
    NAVY, CYAN, COPPER, INK, BOLT = '#1d3a7c', '#2fd0da', '#e0812c', '#1a1e24', '#ffe04a'
    p = c['cell.side']
    p.rect(0, 0, p.w, p.h, COPPER).rect(0, p.h - 14, p.w, 14, INK).rect(0, 0, p.w, 1, '#ffd9a0')
    for x in (p.w // 2 - 5, 2):
        p.rect(x, 1, 2, p.h - 15, '#ffb765')
    m = p.w // 2
    p.rect(m - 1, 3, 2, 6, '#a4561a').rect(m - 3, 5, 6, 2, '#a4561a')                       # plus. The other end is a matter of trust
    p = c['cell.end']
    k = p.w / 2
    p.rect(0, 0, p.w, p.h, ('foil', 4)).disc(k, k, k * .56, ('foil', 2)).disc(k, k, k * .42, ('foil', 5))
    c['cell'].rect(0, 0, 64, 16, INK)
    p = c['band']
    w, h = p.w, p.h
    p.rect(0, 0, w, h, CYAN).rect(0, 0, w, 1, '#c9fbf6').rect(0, h - 1, w, 1, '#12818f')
    middle(p, 2, 'FAISCA', NAVY, 'lean')
    lines(p, 3, 3, [(9, 5), (4, 9), (12, 3)], '#14808c', 2)
    barcode(p, w - 18, 2, 15, 7, 62)
    for k in ('card', 'card_back'):
        p = c[k]
        p.rect(0, 0, p.w, p.h, NAVY).rect(0, 0, p.w, 15, CYAN)
        cx = p.w // 2
        p.rect(cx - 3, 1, 6, 1, '#17393a')
        for y, (x, n) in enumerate(((3, 4), (2, 4), (1, 4), (0, 8), (0, 8), (3, 4), (2, 4), (1, 3), (0, 3), (0, 1))):   # the spark
            p.rect(cx - 4 + x, 3 + y, n, 1, BOLT).px(cx - 4 + x + n, 3 + y, NAVY)
    c['card_rim'].rect(0, 0, 256, 8, '#8896ad')
    c['under'].rect(0, 0, 64, 32, INK)
    for i in range(4):
        c['under'].disc(c['under'].w / 2 + (i - 1.5) * s * D, c['under'].h / 2, 2.6, ('foil', 3))
    return c.finish(form=.5, contact=1.0)


# ---------------------------------------------------------------- foil

def foil():
    """A long red carton with its lid up, the roll inside it and a tongue of foil over the edge."""
    T = Thing('foil', smooth=36)
    W, Y, H = .346, .062, .098
    T.box('box', W, 2 * Y, H, skip='t')
    i, z = .006, .066
    T.panel('floor', (-W / 2 + i, -Y + i, z), (W - 2 * i, 0, 0), (0, 2 * Y - 2 * i, 0))
    T.flat('edge', [(-W / 2, -Y, H), (W / 2, -Y, H), (W / 2, Y, H), (-W / 2, Y, H), (-W / 2 + i, -Y + i, H), (W / 2 - i, -Y + i, H), (W / 2 - i, Y - i, H), (-W / 2 + i, Y - i, H)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], (1, 0, 0), (0, 1, 0))
    for k, (o, r) in enumerate((((W / 2 - i, Y - i, z), (0, -2 * Y + 2 * i, 0)), ((-W / 2 + i, -Y + i, z), (0, 2 * Y - 2 * i, 0)), ((-W / 2 + i, Y - i, z), (W - 2 * i, 0, 0)))):
        T.panel(f'in{k}', o, r, (0, 0, H - z), like='in')
    # the lid, hinged at the back
    a, b = np.array([-W / 2, Y, H]), np.array([0, .026, .072])
    T.panel('lid_in', a, (W, 0, 0), b)
    T.panel('lid', a + (W, .003, 0), (-W, 0, 0), b)
    T.panel('lid_top', a + b, (W, 0, 0), (0, .003, .0005), h=1)
    # the roll, lying along it
    M = turn_by(roll=90, at=(-W / 2 + .010, .004, .076))
    T.lathe('roll', [(0, 0, 'core'), (.018, 0), (.047, .001, 'turns'), (.047, W - .021), (.018, W - .020, 'core2'), (0, W - .020)], 12, M=M)
    # the tongue: off the roll, over the front edge, down to the shelf
    g = random.Random(7)
    x0, x1, n = -W / 2 + .022, .058, 6
    rows = []
    for y, zz in ((-.010, .1245), (-.040, .115), (-Y - .003, H + .004), (-Y - .010, .066), (-Y - .012, .026)):
        rows.append([(x0 + (x1 - x0) * k / n + (g.uniform(-.004, .004) if k in (0, n) else 0), y - (.006 if k % 2 else 0) * (zz < H) + g.uniform(-.002, .002), zz + (g.uniform(-.008, .010) if zz < .03 else 0) + (.004 if k % 2 else 0) * (zz > H)) for k in range(n + 1)])
    T.sheet('sheet', rows, tri=True)
    T.label = ((-.096, Y, .055), 180, 0)
    T.centre()
    c = T.coat()
    RED, DEEP = '#dd3524', '#9c1f14'
    for k in 'frblu':
        p = c['box_' + k]
        p.rect(0, 0, p.w, p.h, RED).rect(0, p.h - 1, p.w, 1, DEEP)
        if k in 'fb':
            p.rect(0, p.h - 3, p.w, 1, WHITE)
    p = c['box_f']
    for x in range(0, p.w, 2):                                  # the teeth you cut it and yourself on
        p.px(x, 0, ('foil', 5)).px(x + 1, 0, ('foil', 2))
    word(p, p.w - 14, 4, '10M', WHITE)
    for k in ('box_r', 'box_l'):
        p = c[k]
        p.disc(p.w / 2, 6, 5, ('foil', 4)).disc(p.w / 2, 6, 3.4, ('foil', 3)).disc(p.w / 2, 6, 1.7, ('wood', 2))
    barcode(c['box_b'], 27, 2, 15, 7, 63)
    lines(c['box_b'], 3, 3, [(9, 6, 5), (4, 12)], '#f2a49a', 2)
    p = c['lid']
    p.rect(0, 0, p.w, p.h, RED).rect(0, 0, p.w, 1, WHITE)
    middle(p, 2, 'PRATA', WHITE, 'lean')
    p = c['lid_in']
    p.rect(0, 0, p.w, p.h, '#d9c9a4').rect(0, p.h - 1, p.w, 1, '#a8966e')
    middle(p, 3, 'PRATA', RED, 'lean')
    c['lid_top'].rect(0, 0, 64, 4, '#f0e6cc')
    c['edge'].rect(0, 0, 64, 32, '#e8d9b4')
    c['in'].rect(0, 0, 64, 16, '#b7a57e')
    c['floor'].rect(0, 0, 64, 32, '#5c4c33')
    p = c['roll.turns']                                         # u runs round the roll: bright on top, dark at the sides
    for x in range(p.w):
        p.rect(x, 0, 1, p.h, ('foil', (2, 3, 5, 4, 5, 3, 2, 1, 1, 1, 1, 2)[int(x / p.w * 12)]))
    for y in range(5, p.h, 9):
        p.rect(0, y, p.w, 1, ('foil', 3))
    for k in ('roll.core', 'roll.core2'):
        c[k].rect(0, 0, 32, 32, ('foil', 3)).disc(6, 6, 2.6, ('wood', 3)).disc(6, 6, 1.5, ('wood', 0))
    m = c.mask('sheet')                                         # metal is a few large pieces of light and dark
    q = np.stack([c.x / .034, c.y / .05, c.z / .055], -1)
    t = noise(q, 1, 3) + .35 * noise(q * 2.1, 1, 8) - .17 + .10 * (c.nz - .5)
    for lo, col in ((-9, '#4d6672'), (.38, '#7f96a2'), (.47, '#b2c4cc'), (.57, '#dfecee'), (.64, '#ffffff')):
        c.pix.a[m & (t > lo), :3] = B.rgb(col)
    c.keep('roll', 'sheet')
    return c.finish(form=.4, contact=1.0)


# ---------------------------------------------------------------- coffee

def coffee():
    """A paper cup from the machine: lid on, sleeve on, and the hole you burn yourself through."""
    T = Thing('coffee', smooth=50)
    N = 14
    r = lambda z: .064 + (z - .004) / .222 * .0245
    T.lathe('cup', [(0, .008, 'foot'), (.058, .008), (.061, 0), (.064, .004, 'side'), (.0885, .232)], N)
    a, b = .070, .168
    T.lathe('sleeve', [(r(a), a, 'low'), (r(a) + .0045, a), (r(b) + .0045, b, 'top'), (r(b), b)], N, like='sleeve')
    T.lathe('lid', [(.0885, .228, 'under'), (.0975, .229), (.0975, .239), (.092, .243, 'side'), (.088, .270), (.082, .277, 'top'), (.071, .277), (.067, .264), (0, .264)], N)
    T.label = ((0, -.084, .12), 0, 0)
    c = T.coat()
    CREAM, BROWN, LID = '#fbf1da', '#a4662f', '#705645'
    p = c['cup.side']
    p.rect(0, 0, p.w, p.h, CREAM)
    for cx in (p.w // 2, 0, p.w):
        middle(p, 2, 'PIRES', '#cf9c62', cx=cx)
    for x in range(0, p.w, 8):                                  # a row of saucers, seen from the side
        p.rect(x, p.h - 5, 6, 1, '#cf9c62').rect(x + 1, p.h - 4, 4, 1, '#cf9c62')
    p = c['sleeve.low'] if 'sleeve.low' in c.at else c['sleeve']
    w, h = p.w, p.h
    p.rect(0, 0, w, h, BROWN)
    for x in range(0, w, 2):                                    # corrugated
        p.rect(x, 0, 1, h, '#97592a')
    INKED = '#6f3f18'
    for cx in (w // 2, 0, w):                                   # a cup on its saucer, printed in the same brown
        p.rect(cx - 5, 3, 9, 4, INKED).rect(cx + 4, 3, 2, 1, INKED).rect(cx + 5, 4, 1, 1, INKED).rect(cx + 4, 5, 2, 1, INKED).rect(cx - 4, 7, 7, 1, INKED).rect(cx - 7, 9, 13, 1, INKED)
    for k in ('sleeve.top',):
        if k in c.at:
            c[k].rect(0, 0, 64, 64, '#c98f52')
    c['cup.foot'].rect(0, 0, 32, 32, '#d8ccb0')
    c['lid.under'].rect(0, 0, 32, 32, '#2e241f')
    p = c['lid.side']
    p.rect(0, 0, p.w, p.h, LID).rect(0, 0, p.w, 1, '#a58b78')
    p = c['lid.top']
    k = p.w / 2
    p.rect(0, 0, p.w, p.h, '#846855').disc(k, k, k * .80, '#4b382c').disc(k, k, k * .76, LID)
    p.rect(int(k) - 2, p.h - 3, 4, 2, '#0c0908').rect(int(k) - 2, p.h - 4, 4, 1, '#a58b78')      # the hole
    p.rect(int(k) - 4, int(k) - 1, 8, 1, '#8b6f5c')
    return c.finish(form=.4, contact=.8)


# ---------------------------------------------------------------- hot dog

def hotdog():
    """It has been going round since ten. Bun, sausage, mustard, and a paper boat to keep it off your sleeve."""
    T = Thing('hotdog', smooth=60)
    along = lambda x, y, z: turn_by(roll=90, at=(x, y, z))
    for s in (-1, 1):
        T.ball('bun', (0, 0, 0), 1, sx=.047, sy=.034, sz=.158, seg=8, rings=6, M=along(0, s * .034, .070))
    prof = [(0, -.186), (.020, -.180), (.030, -.160), (.031, -.06), (.031, .06), (.030, .160), (.020, .180), (0, .186)]
    T.lathe('sausage', prof, 8, M=along(0, 0, .103))
    pts = [(-.142 + .0355 * i, (-.015 if i % 2 else .015), .1345 - .004 * (abs(i - 4) > 3)) for i in range(9)]
    T.tube('mustard', pts, .0095, 5, flat=.8)
    # the boat
    def ring(w, d, z, n=12):
        out = []
        for i in range(n):
            t = -math.pi + math.tau * i / n
            u, k = math.sin(t), math.cos(t)
            out.append((math.copysign(abs(u) ** .42, u) * w, -math.copysign(abs(k) ** .42, k) * d, z))
        return out
    top = [(x, y, z + (.010 if abs(x) > .12 else 0)) for x, y, z in ring(.170, .074, .056)]
    T.sheet('boat', [top, ring(.150, .056, 0)], loop=True)
    T.sheet('boat_in', [[(x * .99, y * .97, z) for x, y, z in top][::-1], ring(.146, .052, .004)[::-1]], loop=True)
    T.flat('under', ring(.150, .056, 0), [tuple(range(11, -1, -1))], (-1, 0, 0), (0, 1, 0))
    T.label = ((0, -.066, .032), 0, 0)
    T.V = [np.array(v) * (1, 1, 1.06) for v in T.V]
    T.centre()
    c = T.coat()
    p = c['bun']
    w, h = p.w, p.h
    p.rect(0, 0, w, h, '#e3a04c')                               # u runs round it: a quarter of the way is the top
    for x in range(w):
        t = abs(x / w - .25)
        p.rect(x, 0, 1, h, '#f3c57c' if t < .07 else '#eab162' if t < .14 else '#dc9641' if t < .3 else '#c67d31')
    g = random.Random(6)
    for _ in range(14):
        p.rect(g.randrange(w // 2), g.randrange(h), 1, 2, '#fbe0ac')
    p.rect(0, 0, w, 2, '#b06a26').rect(0, h - 2, w, 2, '#b06a26')
    p = c['sausage']
    w, h = p.w, p.h
    p.rect(0, 0, w, h, '#b83c1e')
    for x in range(w):
        t = abs(x / w - .25)
        p.rect(x, 0, 1, h, '#e2683a' if t < .06 else '#cc4a26' if t < .16 else '#a8341a' if t < .3 else '#7c2413')
    for y in range(6, h - 4, 7):                                # where the rollers have been
        p.rect(0, y, w // 2 + 2, 1, '#6d1f12')
    p.rect(0, 0, w, 2, '#8a2a16').rect(0, h - 2, w, 2, '#8a2a16')
    c['mustard'].rect(0, 0, 32, 80, '#ffd921').rect(0, 0, 2, 80, '#ffee7a')
    p = c['boat']
    p.rect(0, 0, p.w, p.h, WHITE)
    for x in range(0, p.w, 8):                                  # red check
        p.rect(x, 0, 4, p.h, '#ef9a90')
    p.rect(0, 2, p.w, 2, '#e8776b')
    for x in range(0, p.w, 8):
        p.rect(x, 2, 4, 2, '#d13a2c')
    cx = p.w // 2
    p.rect(cx - 10, 1, 21, 7, WHITE)
    middle(p, 2, 'LOBO', '#a5281c')
    p = c['boat_in']
    p.rect(0, 0, p.w, p.h, '#e9e4d3')
    p = c['under']
    p.rect(0, 0, 64, 64, '#d8d2be').disc(p.w / 2, p.h / 2, 9, '#c2b795', 4)                     # grease has come through
    return c.finish(form=.4, contact=1.15)


# ---------------------------------------------------------------- fizz

CHERRY = ['....gg......', '...g..gg....', '..g.....g...', '..g......g..', '.rrr....rrr.', 'rrwrr..rrwrr', 'rrrrr..rrrrr', 'drrrr..drrrr', '.ddd....ddd.']
GASPAR = {'G': '.###/#.../#.../#.##/#..#/#..#/.###', 'A': '.##./#..#/#..#/####/#..#/#..#/#..#', 'S': '.###/#.../#.../.##./...#/...#/###.', 'P': '###./#..#/#..#/###./#.../#.../#...', 'R': '###./#..#/#..#/###./#.#./#..#/#..#'}


def fizz():
    """Gaspar, who has the lemonade, also has sour cherry. A can that has been in the ice and not dried."""
    T = Thing('fizz', smooth=48)
    N = 14
    T.lathe('can', [(0, .010, 'foot'), (.046, .007), (.052, 0), (.060, .003, 'low'), (.0735, .024, 'side'), (.0735, .198), (.061, .222, 'neck'), (.0635, .226), (.0635, .234), (.059, .236, 'lid'), (.056, .226), (0, .227)], N)
    T.box('tab', .022, .044, .005, M=turn_by(turn=20, tilt=7, at=(.002, -.004, .228)), skip='u')
    T.label = ((-.0405, .060, .190), -146, 0)
    c = T.coat()
    CRIM, DEEP = '#d0173f', '#850c2b'
    B.FACE['gaspar'] = GASPAR
    p = c['can.side']
    w, h = p.w, p.h
    p.rect(0, 0, w, h, CRIM)
    for x in range(w):                                          # a white wave right round it
        t = round(1.1 * math.sin(math.tau * x / w * 2 + .6))
        p.rect(x, 9 + t, 1, 8, WHITE).rect(x, 8 + t, 1, 1, '#ff8fa3').rect(x, 17 + t, 1, 1, DEEP)
    for cx in (w // 2, 0, w):
        art(p, cx - 6, 9, CHERRY, r=CRIM, d=DEEP, w='#ffd0d8', g='#3b8a3c')
    word(p, w // 2 - 14, 1, 'GASPAR', WHITE, 'gaspar', shade=DEEP)
    middle(p, h - 5, 'GINJA', '#ffd0d8')
    barcode(p, 1, 1, 9, 7, 64)
    g = random.Random(9)
    for _ in range(16):                                         # drops on the outside
        x, y = g.randrange(w), g.randrange(h - 2)
        p.px(x, y, '#ffe3e8').px(x, y + 1, '#f2a8b6')
    c['can.low'].rect(0, 0, 64, 16, ('foil', 4))
    c['can.foot'].rect(0, 0, 32, 32, ('foil', 3))
    p = c['can.neck']
    p.rect(0, 0, p.w, p.h, CRIM)
    r = np.hypot(c.of('can.neck', c.x), c.of('can.neck', c.y))
    z = c.of('can.neck', c.z)
    p.a[z > .2215, :3] = B.rgb(('foil', 5))
    p = c['can.lid']
    k = p.w / 2
    p.rect(0, 0, p.w, p.h, ('foil', 4)).disc(k, k, k * .86, ('foil', 2)).disc(k, k, k * .78, ('foil', 3)).disc(k, k + 2.6, 2.6, ('foil', 1), 1.8)
    for q in 'frblt':
        c['tab_' + q].rect(0, 0, 16, 16, ('foil', 5))
    c['tab_t'].rect(1, 3, 1, 2, ('foil', 1))
    return c.finish(form=.45, contact=1.1)


# ---------------------------------------------------------------- milk

def milk():
    """A carton with a gable, a blue cap, and somebody's cow all the way round."""
    T = Thing('milk', smooth=30)
    s, e, r = .078, .238, .308
    T.box('side', 2 * s, 2 * s, e, skip='t')
    t = .005
    for k, m in (('roof_f', 1), ('roof_b', -1)):
        P = [(-s * m, -s * m, e), (s * m, -s * m, e), (s * m, -t * m, r), (-s * m, -t * m, r)]
        T.flat(k, P, [(0, 1, 2, 3)], (m, 0, 0), (0, s - t, r - e))
    for k, m in (('gable_r', 1), ('gable_l', -1)):
        A, B_, C, E, F = (s * m, -s * m, e), (s * m, s * m, e), (s * m * .56, 0, e + .022), (s * m, -t * m, r), (s * m, t * m, r)
        T.flat(k, [A, B_, C, E, F], [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)], (0, m, 0), (0, 0, 1))
    T.box('fin', 2 * s, 2 * t, .030, at=(0, 0, r - .001), skip='u')
    tilt = math.degrees(math.atan2(r - e, s - t))
    T.lathe('cap', [(.021, 0, 'side'), (.021, .017), (.018, .020, 'lid'), (0, .020)], 10, M=turn_by(tilt=tilt, at=(0, -s + .040, e + .037)))
    T.label = ((.026, s, .100), 180, 0)
    c = T.coat()
    BLUE, DEEP, INK = '#2f86e0', '#1a56a4', '#1f262b'
    for k in 'frbl':
        p = c['side_' + k]
        w, h = p.w, p.h
        p.rect(0, 0, w, h, WHITE)
        for x in range(w):                                      # milk, standing in blue
            t_ = round(1.1 * math.sin(math.tau * x / w))
            p.rect(x, h - 7 + t_, 1, 9, BLUE).rect(x, h - 7 + t_, 1, 1, '#9fd0ff')
        p.rect(0, h - 1, w, 1, DEEP)
        for q in {'f': ((9, 0, 11, 6), (12, 6, 8, 2), (0, 17, 7, 6), (0, 19, 9, 3)), 'r': ((0, 0, 9, 6), (0, 6, 6, 3), (9, 9, 9, 9), (8, 11, 12, 5)), 'b': ((2, 0, 10, 5), (4, 5, 6, 2), (13, 14, 7, 7)), 'l': ((8, 1, 10, 9), (11, 10, 6, 3), (0, 13, 7, 8), (0, 15, 9, 4))}[k]:
            p.rect(*q, INK)
    p = c['side_f']
    word(p, 2, 9, 'LEITE', BLUE, 'lean')
    p = c['side_b']
    word(p, 1, 8, 'BONES', BLUE)
    barcode(p, 1, 14, 11, 7, 65)
    for k in ('roof_f', 'roof_b', 'gable_r', 'gable_l'):
        c[k].rect(0, 0, 64, 64, WHITE)
    q = c['roof_f']
    q.rect(11, q.h - 6, 9, 6, INK).rect(14, q.h - 9, 6, 4, INK).rect(0, 2, 5, 5, INK).rect(0, 3, 7, 2, INK)
    q = c['roof_b']
    q.rect(3, q.h - 7, 9, 7, INK).rect(5, q.h - 9, 5, 3, INK)
    for k in 'frblt':
        c['fin_' + k].rect(0, 0, 64, 64, '#e7eee8')
        c['fin_' + k].rect(0, 2, 64, 1, '#c5d2cc')
    c['side_u'].rect(0, 0, 64, 64, '#c9d4cf').rect(2, 9, 16, 1, '#a5b3ae')
    c['cap.side'].rect(0, 0, 64, 16, BLUE)
    for x in range(0, c['cap.side'].w, 2):
        c['cap.side'].rect(x, 0, 1, 16, DEEP)
    c['cap.lid'].rect(0, 0, 16, 16, '#4fa0f0')
    return c.finish(form=.4, contact=1.1)


# ---------------------------------------------------------------- ice

def cube(T, M, s, name='cube'):
    """All six sides share one little picture."""
    w, h = T.area(name, 9, 9)
    v = [(x, y, z) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
    k = T.add(np.array(v) * s / 2, M)
    for f in ((0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6), (4, 5, 7, 6), (2, 3, 1, 0)):
        T.face(name, [k + i for i in f], [(0, h), (w, h), (w, 0), (0, 0)])


def ice(b=False):
    """A clear bag of cubes, twisted shut with a blue tie, the end of the bag standing up like a tuft."""
    T = Thing('ice_b' if b else 'ice', smooth=34)
    g = random.Random(12 if not b else 31)
    N = 12

    def ring(a, d, z, p=.72, rough=0.0, tooth=0.0):
        out = []
        for i in range(N):
            t = -math.pi + math.tau * i / N
            u, k = math.sin(t), math.cos(t)
            q = 1 + g.uniform(-rough, rough)
            out.append((math.copysign(abs(u) ** p, u) * a * q, -math.copysign(abs(k) ** p, k) * d * q, z + (tooth if i % 2 else -tooth) + g.uniform(-rough, rough) * .05))
        return out
    T.sheet('bag', [ring(.030, .028, .286), ring(.098, .080, .262, rough=.05), ring(.140, .108, .205, rough=.05), ring(.148, .115, .115, rough=.05), ring(.142, .112, .030, rough=.03), ring(.120, .094, 0)], loop=True, glass=True)
    T.sheet('tuft', [ring(.088, .070, .358, 1, .10, .010), ring(.052, .044, .330, 1, .05), ring(.030, .028, .304, 1)], loop=True, glass=True)
    T.sheet('tuft_in', [ring(.080, .062, .352, 1, .08, .010)[::-1], ring(.028, .026, .304, 1)[::-1]], loop=True)
    T.lathe('tie', [(.030, .284, 'band'), (.036, .288), (.036, .302), (.030, .306)], 10)
    T.tube('tail', [(.030, -.018, .296), (.056, -.034, .300), (.072, -.044, .284)], .006, 4)
    T.sheet('far', [ring(.060, .050, .268)[::-1], ring(.128, .098, .205)[::-1], ring(.134, .102, .110)[::-1], ring(.112, .088, .004)[::-1]], loop=True)
    T.flat('under', ring(.120, .094, .001), [tuple(range(N - 1, -1, -1))], (-1, 0, 0), (0, 1, 0))
    T.flat('bed', ring(.112, .088, .006), [tuple(range(N))], (1, 0, 0), (0, 1, 0))
    side = -1 if b else 1
    for x, y, z in ((-.085, -.055, .052), (-.018, -.070, .050), (.058, -.062, .055), (.098, -.010, .050), (-.095, .000, .115), (.090, -.040, .125), (-.055, -.045, .195), (.010, -.052, .188), (.070, -.012, .195), (-.010, .012, .228), (.098, .045, .130)):
        cube(T, turn_by(g.uniform(0, 90), g.uniform(-40, 40), g.uniform(-40, 40), (x * side, y, z)), .060)
    T.label = ((.148, 0, .10), 90, 0) if not b else ((.1355, .067, .10), 118, 0)
    c = T.coat()
    BLUE, DEEP, PALE = '#2a78dc', '#174a9c', '#d6f3fb'
    c['far'].rect(0, 0, 256, 64, '#9ad8ec')
    p = c['far']
    for x in range(0, p.w, 12):
        p.rect(x, 0, 5, p.h, '#aee4f3').rect(x + 5, 4, 2, p.h, '#7cc2de')
    c['bed'].rect(0, 0, 64, 64, '#7cc2de')
    c['under'].rect(0, 0, 64, 64, '#a9dcea')
    p = c['cube']
    p.rect(0, 0, 9, 9, '#bfeaf6').rect(1, 1, 7, 7, '#d9f6fc').rect(2, 2, 4, 3, '#f7ffff').rect(0, 0, 9, 1, '#ffffff').rect(0, 0, 1, 9, '#ffffff').rect(0, 8, 9, 1, '#6db9d8').rect(8, 0, 1, 9, '#86c8e0')
    p = c['bag']
    w, h = p.w, p.h
    p.rect(0, 0, w, h, PALE, 26)
    for i in range(6):
        x = int((i + .15) * w / 6)
        for y in range(3, h - 3):
            p.px(x + (y // 5) % 2, y, '#ffffff', 190).px(x + 1 + (y // 5) % 2, y, '#ffffff', 120)
    off = round(w * 28 / 360) if b else 0                       # the second bag is the first one turned a little
    for cx in (w // 2 + off, off, w + off):                     # printed on the film: a hill with snow on it, and what it is
        y0 = h - 27
        for y in range(7):
            p.rect(cx - 2 - 2 * y, y0 + y, 4 + 4 * y, 1, WHITE if y < 3 else BLUE)
        p.rect(cx - 3, y0 + 3, 2, 1, WHITE).rect(cx + 1, y0 + 3, 3, 1, WHITE)
        p.rect(cx - 14, y0 + 7, 28, 14, BLUE).rect(cx - 14, y0 + 20, 28, 1, DEEP)
        q = Pix(16, 10)
        word(q, 0, 0, 'I', WHITE, 'fat'), word(q, 3, 0, 'C', WHITE, 'fat'), word(q, 10, 0, 'E', WHITE, 'fat')
        if cx - 8 < w:
            p.blit(q, cx - 8, y0 + 9)
    p.rect(w // 4 - 7 + off, h - 16, 14, 7, WHITE)
    middle(p, h - 15, 'NEVE', BLUE, cx=w / 4 + off)
    barcode(p, w * 3 // 4 - 8 + off, h - 17, 16, 9, 68, ink=DEEP, paper=WHITE)
    p = c['tuft']
    p.rect(0, 0, p.w, p.h, PALE, 90)
    for x in range(0, p.w, 6):
        p.rect(x, 0, 2, p.h, '#ffffff', 190)
    p.rect(0, 0, p.w, 1, '#ffffff', 220)
    c['tuft_in'].rect(0, 0, 64, 16, '#b9e6f3')
    c['tie.band'].rect(0, 0, 64, 16, BLUE).rect(0, 0, 64, 1, '#7fb6f5')
    c['tail'].rect(0, 0, 16, 32, BLUE)
    c.keep('bag', 'tuft', 'far', 'bed', 'cube')
    return c.finish(form=.4, contact=.8)


# ---------------------------------------------------------------- peas

def peas(b=False):
    """A soft bag that has slid down on itself. Green all over: a freezer shows only the top of it."""
    T = Thing('peas_b' if b else 'peas', smooth=66)
    pillow(T, 'bag', .322, .318, .202, seals=(.036, .022), nu=8, nv=8, waist=.03, sag=.62, lean=.55 if not b else -.5, crease=.005, seed=21 if not b else 27, flip=1 if not b else -1)
    T.label = ((0, .049, .262), 180, -55)
    T.centre()
    c = T.coat()
    GREEN, DEEP, SNOW = '#2c9a3e', '#176428', '#eefaf6'
    for k in 'fb':
        p = c['bag_' + k]
        w, h = p.w, p.h
        g = random.Random(5 if k == 'f' else 6)
        p.rect(0, 0, w, h, GREEN).rect(0, 0, w, 4, SNOW)
        crimp(p, 0, 4, SNOW, '#bfe0dc')
        cx = w // 2
        p.rect(0, 4, w, 12, '#1f8636')
        for x in range(w):                                      # the cold has an uneven edge
            n = (0, 1, 1, 2, 1, 0, 0, 1)[(x // 2) % 8]
            p.rect(x, 3, 1, n, SNOW).rect(x, 3 + n, 1, 1, '#a9dcc0')
            p.rect(x, h - 5 - n, 1, 2 + n, '#d9f2e4').rect(x, h - 6 - n, 1, 1, '#7fc794')
        crimp(p, h - 3, 3, GREEN, DEEP)
        if k == 'f':
            middle(p, 6, 'VERDE', SNOW, 'fat', gap=1)
        else:
            barcode(p, cx - 8, 6, 16, 9, 66, paper=SNOW)
        yy, xx = np.mgrid[0:h, 0:w] + .5
        u = (xx - cx) / 19                                      # a pod, open along the top, with five in it
        q = np.sqrt(np.maximum(0, 1 - u * u))
        mid = 24.5 - 3.5 * u * u
        p.a[(np.abs(u) < 1) & (np.abs(yy - mid) < 6.5 * q)] = (*B.rgb(DEEP), 255)
        p.a[(np.abs(u) < .95) & (yy > mid + 1) & (yy < mid + 5.4 * q)] = (*B.rgb('#93e04a'), 255)
        for i, r in enumerate((3.2, 4.2, 4.6, 4.2, 3.2)):
            x = cx + (i - 2) * 7.2
            y = 24 - 3.5 * ((x - cx) / 19) ** 2
            p.disc(x, y, r, '#6fbf35').disc(x - .2, y - .4, r - .8, '#bdf268').disc(x - 1, y - 1.3, r * .4, '#f6ffd6')
        for _ in range(8):                                      # crystals
            p.px(g.randrange(w), g.randrange(17, h - 6), '#d6f3de')
    return c.finish(form=.4, contact=.5)


# ---------------------------------------------------------------- lolly

def lolly():
    """Red, amber, green, on a stick, in a clear sleeve. It melts in that order."""
    T = Thing('lolly', smooth=45)
    N = 10
    T.lathe('ice', [(0, .100, 'foot'), (.050, .100), (.056, .108, 'green'), (.0585, .176, 'amber'), (.055, .246, 'red'), (.042, .304), (.022, .338), (0, .346)], N, sx=1, sy=.56)
    T.box('stick', .024, .011, .108, at=(0, 0, 0))
    # its sleeve
    rows = []
    for z, w, d in ((.374, .065, .003), (.356, .063, .006), (.304, .063, .031), (.180, .064, .038), (.108, .063, .031), (.084, .050, .012), (.064, .058, .004)):
        rows.append([(x * w, -d * (1 - abs(x) ** 2.4) - .001, z + (.004 if z > .36 and i % 2 else 0)) for i, x in enumerate((-1, -.5, 0, .5, 1))])
    T.sheet('film_f', rows, glass=True)
    T.sheet('film_b', [[(x, -y, z) for x, y, z in r[::-1]] for r in rows], glass=True)
    T.label = ((0, .039, .23), 180, 0)
    c = T.coat()
    for k, (a, l, d) in dict(red=('#f02a3c', '#ff8a86', '#b3142c'), amber=('#ffb11c', '#ffe08a', '#d97f0c'), green=('#35b549', '#a0e58a', '#1c7f36')).items():
        p = c['ice.' + k]
        p.rect(0, 0, p.w, p.h, a)
        for x in range(0, p.w, 6):                              # flutes
            p.rect(x, 0, 2, p.h, l).rect(x + 4, 0, 1, p.h, d)
    for k, up in (('ice.amber', '#f7702a'), ('ice.green', '#a9b52e')):
        p = c[k]
        for x in range(0, p.w, 2):
            p.rect(x, 0, 1, 2, up)
    c['ice.foot'].rect(0, 0, 32, 32, '#1c7f36')
    for k in 'frbltu':
        c['stick_' + k].rect(0, 0, 32, 32, '#e6c088').rect(1, 0, 1, 32, '#d3a765')
    for k in 'fb':
        p = c['film_' + k]
        w, h = p.w, p.h
        p.rect(0, 0, w, h, ('mint', 5), 14)
        crimp(p, 0, 4, WHITE, '#bcd8de', 1)
        crimp(p, h - 3, 3, WHITE, '#bcd8de', 1)
        for y in range(6, h - 5):
            p.px(3, y, '#ffffff', 170)
            if y % 9 > 2:
                p.px(w - 4, y, '#ffffff', 120)
        if k == 'f':
            q = upright('FRIAS', '#ffffff', 'tiny')
            p.blit(q, w - 7, 12)
        else:
            p.rect(3, 12, 10, 14, WHITE)
            barcode(p, 4, 13, 9, 12, 67)
    c.keep('film_f', 'film_b')
    return c.finish(form=.4, contact=.8)


MAKE = dict(crisps=crisps, crisps_b=lambda: crisps(True), candles=candles, salt=salt, plantfood=plantfood, birdseed=birdseed, biscuits=biscuits, chocolate=chocolate, glue=glue, batteries=batteries, foil=foil, coffee=coffee, hotdog=hotdog,
            fizz=fizz, milk=milk, ice=ice, ice_b=lambda: ice(True), peas=peas, peas_b=lambda: peas(True), lolly=lolly)

if __name__ == '__main__':
    for k in sys.argv[1:] or MAKE:
        c = MAKE[k]()
        print(c.T.report())
        study(c, HERE / 'review' / f'{k}.png')
