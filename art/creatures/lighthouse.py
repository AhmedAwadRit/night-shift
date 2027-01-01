"""Taps. A lighthouse, a long way in. Eleven years of salt on its left side and no sea for forty miles.

It stands on two rocks it brought along, with the weed still on them. White, two red bands that have
faded, a gallery with a rail for a collar, a lamp room for a head, and in that one big round lens: an eye,
if you like. From the gallery hangs the iron arm that used to lift up the coal. It is the only hand it has,
and it knocks with it.

`beam` is the light and the two blades of it: shown or not shown, so it can blink as fast as it likes."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, along, block, chain, dome, grid, hose, mix, slab, soft, unit  # noqa: E402
from frost import Two  # noqa: E402

BODY, LEAF = 0, 1
MATERIALS = ('emit', 'cut_two_emit')
SLOTS = (('', False), ('', True))
STAND = {'still': {}}
LOOKS = (1,)
W = lambda *b: {n: 1 / len(b) for n in b}

# ---------------------------------------------------------------- the shape
# (x, y, z, r): it leans into a wind that is not blowing
TOWER = np.array([(0, .030, .215, .258), (0, .026, .30, .242), (.004, .016, .55, .206), (.014, .004, .85, .180), (.020, -.002, 1.10, .160), (.016, -.004, 1.32, .146), (.010, -.004, 1.415, .142)])
TOP = V(.010, -.004, 1.42)
DECK = TOP + V(0, 0, .050)
LAMP = TOP + V(0, 0, .300)
HEAD_R = .132
LOW, HIGH, EYE = .150, .372, .262                                                  # of the glass, above the deck: clear of the rail, seen from the floor
LEG = {s: [V(.105 * k, .030, .50), V(.110 * k, -.060, .29), V(.112 * k, .015, .110), V(.112 * k, -.130, .040)] for s, k in (('l', 1), ('r', -1))}
ARM = [V(.195, -.020, 1.440), V(.440, -.095, 1.300), V(.375, -.270, 1.060), V(.372, -.282, 1.000)]
W_T = chain(['hips', 'chest', 'neck'], [.45, .95, 1.38])


def tower_at(z):
    return np.array([np.interp(z, TOWER[:, 2], TOWER[:, k]) for k in range(4)])


def turned_(fl, rows, weight, kind, seg=18, start=-math.pi, **info):
    """Something off a lathe. rows: (centre, r), bottom first."""
    a = np.linspace(start, start + math.tau, seg + 1)
    P = np.array([[c + r * V(math.sin(t), -math.cos(t), 0) for t in a] for c, r in rows])
    grid(fl, P, weight, kind, np.array([c for c, _ in rows]) + V(0, 0, 0), **info)


def tower(fl):
    Z = [.215, .235, .30, .42, .55, .70, .85, 1.00, 1.10, 1.22, 1.32, 1.39, 1.415]
    rows = [(V(*(tower_at(z)[:2]), z), tower_at(z)[3]) for z in Z]
    turned_(fl, rows, lambda p, s, t: W_T(p[2]), 'tower', 20)
    # Underneath it is hollow, with the stairs going up in it
    c, r = rows[0]
    turned_(fl, [(c, r), (c + V(0, 0, -.004), r - .034)], W('hips'), 'sill', 20)
    a = np.linspace(-math.pi, math.pi, 21)
    P = np.array([[c + V(0, 0, h) + q * V(math.sin(t), -math.cos(t), 0) for t in a] for h, q in ((-.004, r - .034), (.16, r - .05), (.30, r - .075), (.301, .01))])
    N = unit(np.stack([-(P - c)[..., 0], -(P - c)[..., 1], np.full(P.shape[:2], -.05)], -1))
    grid(fl, P, W('hips'), 'inside', normals=N)
    for i in range(9):
        t = -1.9 + i * .62
        d = V(math.sin(t), -math.cos(t), 0)
        x = V(d[1], -d[0], 0)
        at = c + d * (r - .100) + V(0, 0, .030 + .026 * i)
        q = [at - d * .055 - x * .030, at + d * .045 - x * .052, at + d * .045 + x * .052, at - d * .055 + x * .030]
        n = np.cross(q[1] - q[0], q[3] - q[0])
        slab(fl, q if n[2] < 0 else q[::-1], W('hips'), 'stair')
    # the door, a little too small, and the step under it
    for what, z0, z1, w, out in (('door', .262, .455, .062, .012),):
        q = []
        for x, z in ((-w, z0), (w, z0), (w, z1), (-w, z1)):
            o = tower_at(z)
            q.append(V(o[0] + x, o[1] - math.sqrt(o[3] ** 2 - x * x) - out, z))
        slab(fl, q, W('hips'), what)
        o = (tower_at(.45)[:3]) * (1, 1, 0) + V(0, 0, z1)
        hose(fl, [q[0] + V(-.006, 0, 0), q[3] + V(-.006, 0, 0), V(o[0] - .030, q[3][1] - .002, z1 + .036), V(o[0] + .030, q[3][1] - .002, z1 + .036), q[2] + V(.006, 0, 0), q[1] + V(.006, 0, 0)], .0155, W('hips'), 'frame', 5, root=True)
        slab(fl, [q[3], q[2], V(o[0] + .030, q[3][1], z1 + .034), V(o[0] - .030, q[3][1], z1 + .034)], W('hips'), 'door', over=1)
    # three windows, going up with the stairs. One of them is lit.
    for i, (deg, z) in enumerate(((38, .66), (8, .935), (62, 1.180))):
        t = math.radians(deg)
        o = tower_at(z)
        d, x = V(math.sin(t), -math.cos(t), 0), V(math.cos(t), math.sin(t), 0)
        at = V(*o[:3]) + d * (o[3] + .004)
        wt = W_T(z)
        q = [at - x * .034 - V(0, 0, .050), at + x * .034 - V(0, 0, .050), at + x * .034 + V(0, 0, .050), at - x * .034 + V(0, 0, .050)]
        slab(fl, q, wt, 'window', lit=int(i != 1))
        hose(fl, [q[3] + V(0, 0, .004), q[2] + V(0, 0, .004)], .0165, wt, 'frame', 5, root=True)
        hose(fl, [q[0] - x * .012, q[1] + x * .012], .0185, wt, 'frame', 5, root=True)
    # rungs up the back
    for z in np.arange(.42, 1.36, .082):
        o = tower_at(z)
        b = V(o[0], o[1] + o[3], z)
        hose(fl, [b + V(-.046, -.008, 0), b + V(-.046, .030, 0), b + V(.046, .030, 0), b + V(.046, -.008, 0)], .0100, W_T(z), 'iron', 4)


def gallery(fl):
    w = W('neck')
    # the brackets, the deck, and a rail with a life-belt on it
    turned_(fl, [(TOP + V(0, 0, -.045), .140), (TOP + V(0, 0, -.020), .160), (TOP + V(0, 0, .020), .198), (TOP + V(0, 0, .034), .204), (DECK, .202)], w, 'deck', 20)
    for i in range(10):
        t = math.tau * (i + .5) / 10
        d = V(math.sin(t), -math.cos(t), 0)
        hose(fl, [TOP + d * .140 + V(0, 0, -.088), TOP + d * .170 + V(0, 0, -.040), TOP + d * .194 + V(0, 0, .010)], [.0135, .0150, .0165], w, 'iron', 5, root=True, part='bracket')
    a = np.linspace(-math.pi, math.pi, 21)
    P = np.array([[DECK + V(0, 0, .001) + q * V(math.sin(t), -math.cos(t), 0) for t in a] for q in (.202, .10)])
    grid(fl, P, w, 'floor', DECK + V(0, 0, -1))
    for i in range(12):
        t = math.tau * i / 12
        d = V(math.sin(t), -math.cos(t), 0)
        hose(fl, [DECK + d * .194, DECK + d * .202 + V(0, 0, .088)], .0095, w, 'rail', 4)
    for h, r in ((.088, .0115), (.046, .0080)):
        hose(fl, [DECK + V(0, 0, h) + .201 * V(math.sin(t), -math.cos(t), 0) for t in np.linspace(0, math.tau, 25)], r, w, 'rail', 4, tip=False)
    t = math.radians(118)
    d = V(math.sin(t), -math.cos(t), 0)
    x = V(d[1], -d[0], 0)
    at = DECK + d * .228 + V(0, 0, .040)
    hose(fl, [at + (x * math.cos(q) + V(0, 0, 1) * math.sin(q)) * .060 for q in np.linspace(0, math.tau, 13)], .020, w, 'belt', 6)


def lantern(fl):
    w = W('head')
    c = lambda h: V(LAMP[0], LAMP[1], DECK[2] + h)
    turned_(fl, [(c(0), HEAD_R + .004), (c(LOW - .012), HEAD_R + .004), (c(LOW - .010), HEAD_R + .014), (c(LOW), HEAD_R + .014), (c(LOW + .002), HEAD_R - .01)], w, 'base', 16)
    # glazing: bars that cross. What is between them is left out, so you see what burns.
    n = 6
    lo, hi = LOW, HIGH
    for i in range(n):
        t, u = math.tau * i / n, math.tau * (i + 1) / n
        p = lambda q, h: c(h) + HEAD_R * V(math.sin(q), -math.cos(q), 0)
        hose(fl, [p(t, lo), p(t, hi)], .0095, w, 'bar', 4)
        for a, b, h, k in ((t, u, lo, hi),):
            hose(fl, [p(a, h), mix(p(a, h), p(b, k), .5) * 1.0, p(b, k)], .0062, w, 'bar', 4)
            hose(fl, [p(b, h), mix(p(b, h), p(a, k), .5) * 1.0, p(a, k)], .0062, w, 'bar', 4)
    turned_(fl, [(c(hi - .006), HEAD_R + .004), (c(hi + .004), HEAD_R + .026), (c(hi + .018), HEAD_R + .024), (c(hi + .052), .118), (c(hi + .082), .076), (c(hi + .100), .030), (c(hi + .104), .016)], w, 'roof', 16)
    turned_(fl, [(c(hi + .002), HEAD_R + .022), (c(hi + .001), .02)], w, 'ceiling', 16)
    dome(fl, c(hi + .118), (0, 0, 1), .028, w, 'ball', 4, 9, 1.0, cover=150)
    hose(fl, [c(hi + .130), c(hi + .215)], [.0095, .0075], w, 'iron', 4)
    # which way the wind was
    v = W('vane')
    b = c(hi + .190)
    d = unit(V(.55, -1, 0))
    hose(fl, [b - d * .075, b + d * .085], .0080, v, 'iron', 4, root=True)
    hose(fl, [b + d * .062, b + d * .110], [.0200, 0], v, 'gold', 4, root=True)
    slab(fl, [b - d * .100 - V(0, 0, .030), b - d * .045 - V(0, 0, .016), b - d * .045 + V(0, 0, .018), b - d * .100 + V(0, 0, .040)], v, 'vane', LEAF, back=True)
    # ---- the lens: a barrel of glass with a round eye in front and one behind
    L = W('lens')
    turned_(fl, [(c(EYE + h), q) for h, q in ((-.102, .050), (-.088, .076), (-.048, .088), (0, .092), (.048, .088), (.088, .076), (.100, .050))], L, 'glass', 12)
    for k in (1, -1):
        dome(fl, c(EYE) + V(0, -.052 * k, 0), (0, -k, 0), .084, L, 'eye', 4, 14, .70, cover=90)


def beam(fl):
    """The light itself. One blade of it each way, thinner as it goes."""
    fl.part('beam')
    c = V(LAMP[0], LAMP[1], DECK[2] + EYE)
    L = W('lens')
    for k in (1, -1):
        dome(fl, c + V(0, -.058 * k, 0), (0, -k, 0), .088, L, 'burn', 4, 14, .74, cover=92)
    turned_(fl, [(c + V(0, 0, h), r) for h, r in ((-.096, .054), (-.060, .088), (0, .0965), (.060, .088), (.096, .054))], L, 'burn_barrel', 12)
    for k, far in ((1, .80), (-1, .42)):
        for up in (V(0, 0, 1), V(1, 0, 0)):
            p = [c + V(0, -(.128 + (far - .128) * t) * k, 0) for t in (0, .5, 1)]
            h = [.070, .110, .150]
            P = np.array([[q - up * y, q, q + up * y] for q, y in zip(p, h)])
            grid(fl, P, L, 'blade', mat=LEAF, k=k, far=far)


def crane(fl):
    """The iron arm. A hook on a short chain, and it has learnt to knock with it."""
    A, B, C, D = ARM
    hose(fl, [A + V(-.030, 0, -.050), A + V(-.010, 0, .0), A + V(-.020, 0, .060)], [.022, .030, .024], W('neck'), 'iron', 7, root=True)
    w1, w2, w3 = (W(f'arm_l_{i}') for i in (1, 2, 3))
    for o in (V(0, 0, .018), V(0, 0, -.018)):
        hose(fl, [A + o, B + o * .7], .0175, w1, 'iron', 5, root=True)
        hose(fl, [B + o * .7, C + o * .5], .0155, w2, 'iron', 5, root=True)
    for k in range(4):
        p, q = mix(A, B, .12 + .22 * k), mix(A, B, .23 + .22 * k)
        hose(fl, [p + V(0, 0, .018), q - V(0, 0, .016)], .0105, w1, 'iron', 4)
        p, q = mix(B, C, .12 + .22 * k), mix(B, C, .23 + .22 * k)
        hose(fl, [p + V(0, 0, .014), q - V(0, 0, .012)], .0100, w2, 'iron', 4)
    for p, w in ((B, w2), (C, w3)):
        hose(fl, [p + V(-.026, .010, 0), p + V(.026, -.010, 0)], .024, w, 'iron', 7, root=True, part='joint')
    h = C + V(0, -.006, -.052)
    hose(fl, [C, h], .0115, w3, 'chain', 5, root=True)
    hook = [h, h + V(0, -.032, -.018), h + V(0, -.044, -.056), h + V(0, -.018, -.092), h + V(0, .024, -.088), h + V(0, .038, -.058)]
    hose(fl, hook, [.0190, .0205, .0220, .0225, .0200, .0130], w3, 'hook', 6, root=True)


def rocks(fl):
    """What it stands on. They were not asked whether they wanted to come."""
    g = np.random.default_rng(11)
    for s, k in (('l', 1), ('r', -1)):
        w = W(f'leg_{s}_3')
        c = V(.114 * k, -.012, .0)
        a = np.linspace(-math.pi, math.pi, 13)
        # (height, half across, half along)
        rows = ((.004, .078, .118), (.030, .106, .150), (.085, .110, .146), (.140, .096, .118), (.190, .070, .082), (.215, .030, .040))
        rough = g.uniform(.88, 1.10, (len(rows), 12))
        P = np.array([[c + V(math.sin(t) * x * rough[i, j % 12], -math.cos(t) * y * rough[i, j % 12] - .018 * (1 - h / .2), h + .020 * (rough[i, j % 12] - 1) * 4 * (0 < i < 5)) for j, t in enumerate(a)] for i, (h, x, y) in enumerate(rows)])
        grid(fl, P, lambda p, s_, t, s=s: {f'leg_{s}_3': 1 - .6 * float(soft((p[2] - .13) / .08)), f'leg_{s}_2': .6 * float(soft((p[2] - .13) / .08))}, 'rock', c + V(0, 0, .1))
        G = np.array([c + (P[0] - c) * q for q in (1, .5, .02)])
        grid(fl, G, w, 'rock', c + V(0, 0, 1), px=G[..., :2], under=1)
        hose(fl, [V(.108 * k, .0, .16), V(.108 * k, .010, .26)], [.062, .070], W(f'leg_{s}_2'), 'rock', 8)
        # limpets, and weed
        for i in range(6):
            t = g.uniform(-2.2, 2.2) if i else .9 * k
            h = g.uniform(.04, .15)
            r = np.interp(h, [q[0] for q in rows], [q[1] for q in rows]), np.interp(h, [q[0] for q in rows], [q[2] for q in rows])
            d = V(math.sin(t) * r[0], -math.cos(t) * r[1], 0)
            dome(fl, c + d * .97 + V(0, -.015, h), unit(d * (1, .6, 1) + V(0, 0, .04)), g.uniform(.014, .024), w, 'limpet', 2, 7, .8, cover=90)
        for i in range(8):
            t = -2.6 + i * .74 + g.uniform(-.2, .2)
            h = g.uniform(.10, .17)
            d = V(math.sin(t), -math.cos(t), 0)
            r = float(np.interp(h, [q[0] for q in rows], [q[2] for q in rows])) * .95
            p = c + V(d[0] * r * .82, d[1] * r - .012, h)
            L = g.uniform(.09, .15)
            hose(fl, [p, p + d * .030 + V(0, 0, -.25 * L), p + d * .042 + V(0, 0, -.6 * L), V(*(p + d * .060)[:2], max(.010, p[2] - L))], [.012, .0165, .0150, .005], w, 'weed', 5, flat=.45, up=d, root=True)


def build(seed=4):
    fl = Flesh(128, seed)
    tower(fl)
    gallery(fl)
    lantern(fl)
    crane(fl)
    rocks(fl)
    beam(fl)
    return fl


def bones():
    b = {'hips': (None, (0, .030, .50), (.006, .014, .74)), 'chest': ('hips', (.010, .010, .74), (.016, -.004, 1.40)), 'neck': ('chest', (.016, -.004, 1.40), TOP), 'head': ('neck', DECK, DECK + V(0, 0, .40)),
         'lens': ('head', DECK + V(0, 0, .16), DECK + V(0, 0, .36)), 'vane': ('head', DECK + V(0, 0, .55), DECK + V(0, 0, .61)), 'hold': (None, (0, -.44, .85), (0, -.44, .95)),
         'arm_l_1': ('neck', ARM[0], ARM[1]), 'arm_l_2': ('arm_l_1', ARM[1], ARM[2]), 'arm_l_3': ('arm_l_2', ARM[2], ARM[2] + V(0, -.01, -.14))}
    for s, L in LEG.items():
        b |= {f'leg_{s}_1': ('hips', L[0], L[1]), f'leg_{s}_2': (f'leg_{s}_1', L[1], L[2]), f'leg_{s}_3': (f'leg_{s}_2', L[2], L[3])}
    return b


RIG = Two(bones())

# ---------------------------------------------------------------- paint
WHITE = ('#3c4a5a', '#64788a', '#93a6b0', '#c0ccce', '#e2e6de', '#fbf9ee')
RED = ('#3a1018', '#6e2024', '#a83a34', '#cc5c4c', '#e08a74', '#f0b8a4')
IRON = ('#10161c', '#222c34', '#3c4a52', '#5e7078', '#8ca0a4')
RUST = ('#34180c', '#6a3212', '#a4581e', '#d08838')
STONE = ('#141a22', '#26303a', '#3e4c54', '#5e6e72', '#86969a', '#b4c0bc')
WEED = ('#12240c', '#2c4a14', '#567a1e', '#8eae34', '#c8d870')
SALT = ('#a8b8c0', '#d4dedd', '#f4f8f2', '#ffffff')
LIGHT = ('#f0a828', '#ffcc50', '#ffe690', '#fff6cc', '#fffef4')
BRASS = ('#4a300c', '#8c6418', '#cc9c30', '#f4d070')


def paint(fl, rays=40, look=1):
    from coat import Coat, dice, noise
    c = Coat(fl, rays)
    P, z, s, t = c.p, c.z, c.s, c.t
    n, big = noise(P, .030, 1), noise(P, .22, 2)
    air = c.open - .55
    q = c.of('tower')
    a = np.arctan2(c.x, -c.y)                                                          # its left is +90 degrees
    v = 3.25 + 2.3 * air + (big - .5) * .8 + (n - .5) * .7
    c.lay(WHITE, v, q, .5).shine(.30, q)
    course = np.abs((z / .070) % 1 - .5) > .46
    c.lay(WHITE, v - .9, q & course, .4)
    # two bands. The sun had them, and then the salt.
    red = q & (((z > .560) & (z < .790)) | ((z > 1.010) & (z < 1.225)))
    c.lay(RED, 2.6 + 2.0 * air + (big - .5) * 1.6 + (n - .5) * .9 + .5 * (z > 1), red, .6).shine(.32, red)
    # rain off the gallery, and rust off the iron
    run = noise(np.stack([a * 3.4, z * .55, 0 * z], -1), .22, 4)
    c.lay(WHITE, v - 1.3, q & ~red & (run > .66) & (z > .9), .6)
    rust = q & (noise(np.stack([a * 6, z * .9, 0 * z], -1), .25, 6) + .35 * np.clip((z - 1.0) / .5, 0, 1) > .93)
    c.lay(RUST, 2.0 + n, rust, .7)
    # salt: the whole of its left side, thick in the middle, and it comes round in fingers
    wind = np.cos(a - math.radians(138))
    crust = wind + .75 * (noise(P * (1, 1, .55), .085, 7) - .5) + .30 * (noise(P, .030, 8) - .5) + .10 * np.sin(z * 9)
    salt = q & (crust > .80)
    c.lay(SALT, 1.3 + 3.0 * (noise(P, .028, 9) - .40) + 1.4 * air + .8 * np.clip(crust - .9, 0, 1), salt, .5).shine(.44, salt)
    c.lay(('#6a7c8c', '#8898a4'), .5, q & (np.abs(crust - .79) < .018), .5)
    green = q & (z < .30 + .06 * (noise(P, .06, 10) - .2))
    c.lay(WEED, 1.0 + 1.6 * n + air, green, .7).shine(.22, green)
    q = c.of('sill')
    c.lay(STONE, 3.4 + (n - .5), q, .4).shine(.32, q)
    q = c.of('inside')
    c.lay(('#1a120c', '#3a2410', '#6e4416', '#b07424', '#e8a840'), .8 + 2.6 * np.clip((z - .2) / .3, 0, 1) + (n - .5), q, .5).shine(.40, q)
    q = c.of('stair')
    c.lay(STONE, 2.6 + 1.2 * s + n, q, .4).shine(.34, q)
    # ---- ways in
    q = c.of('door')
    c.lay(('#0e2436', '#1c4460', '#2c6c8c', '#58a0b4'), 1.6 + .8 * air - 1.2 * (np.abs((s * 2.5) % 1 - .5) > .42) + .8 * c.note('over') + (n - .5), q, .4).shine(.36, q)
    c.lay(BRASS, 3, q & (np.hypot(s - .62, t + .05) < .14) & (c.note('over') == 0), .2)
    q = c.of('frame')
    c.lay(WHITE, 3.4 + 1.4 * air + (n - .5), q, .4).shine(.34, q)
    q = c.of('window')
    bar = (np.abs(s) < .16) | (np.abs(t) < .10)
    lit = c.note('lit') > 0
    c.lay(LIGHT, .5 + 1.2 * t + n * .6, q & lit, .5).shine(.85, q & lit)
    c.lay(('#0c1620', '#1c3040', '#3c5c6c'), .8 + .8 * t, q & ~lit, .4).shine(.25, q & ~lit)
    c.lay(WHITE, 2.2, q & bar, .3).shine(.25, q & bar)
    # ---- iron
    q = c.of('iron', 'hook', 'chain')
    c.lay(IRON, 1.9 + 2.0 * air + 1.2 * np.clip(c.n[..., 2], 0, 1) + (n - .5), q, .5).shine(.28, q)
    c.lay(RUST, 1.6 + n, q & (noise(P, .035, 12) > .64), .6)
    q = c.of('hook')
    c.lay(BRASS, 1.9 + 1.4 * air + (n - .5) + .8 * t, q, .4).shine(.46, q)                        # the end is worn bright: it knocks with it
    q = c.of('deck', 'floor')
    c.lay(WHITE, 2.8 + 1.8 * air + (n - .5) - 1.2 * (np.abs(z - TOP[2] - .006) < .006), q, .5).shine(.30, q)
    c.lay(RUST, 1.8 + n, q & (noise(np.stack([a * 5, z * 2, 0 * z], -1), .3, 13) > .74), .7)
    q = c.of('rail')
    c.lay(WHITE, 3.8 + 1.2 * air + (n - .5), q, .4).shine(.44, q)
    c.lay(RUST, 1.8 + n, q & (noise(P, .03, 14) > .76), .5)
    q = c.of('belt')
    c.lay(RED, 3.4 + air + (n - .5), q, .4).shine(.45, q)
    c.lay(WHITE, 4.4, q & (((t * 4) % 1) < .32), .3)
    # ---- the head
    q = c.of('base')
    c.lay(RED, 2.5 + 1.6 * air + (n - .5), q, .5).shine(.36, q)
    q = c.of('bar')
    c.lay(IRON, 2.2 + 1.2 * air + (n - .5), q, .4).shine(.28, q)
    q = c.of('roof')
    c.lay(RED, 2.6 + 1.6 * air + (big - .5) + (n - .5) - 1.0 * (np.abs((a / math.tau * 8) % 1 - .5) > .45) * (z > DECK[2] + .39), q, .5).shine(.36, q)
    c.lay(SALT, 1.2 + n, q & (wind + .8 * (noise(P, .05, 15) - .5) > .82), .6)
    q = c.of('ceiling')
    c.lay(BRASS, 1.4 + n, q, .4).shine(.35, q)
    q = c.of('ball', 'gold')
    c.lay(BRASS, 2.0 + 1.4 * air + (n - .5), q, .4).shine(.55, q)
    q = c.of('vane')
    c.lay(BRASS, 1.9 + (n - .5), q, .4).shine(.5, q)
    # glass that is not burning: green, as thick glass is, ring in ring in ring
    GLASS = ('#0c2426', '#184848', '#2c7470', '#58a89c', '#a0dcc8', '#e4fff4')
    q = c.of('glass')
    c.lay(GLASS, 1.6 + 1.6 * (np.abs((z / .0235) % 1 - .5) < .22) + .6 * np.cos(a * 2), q, .4).shine(.34, q)
    q = c.of('eye')
    r = np.hypot(s, t)
    c.lay(GLASS, 1.5 + 1.9 * (np.abs((r * 3.4) % 1 - .5) < .20) + 1.6 * (r < .24) + .9 * t, q, .4).shine(.38, q)
    c.lay(GLASS, 5.5, q & (np.hypot(s + .28, t - .34) < .13), .2)
    c.lay(BRASS, 2, q & (r > .92), .3)
    # ---- burning
    q = c.of('burn')
    c.lay(LIGHT, 4.4 - 2.0 * r ** 2 - .9 * (np.abs((r * 3.4) % 1 - .5) < .14) * (r > .3), q, .3).shine(1.0, q)
    q = c.of('burn_barrel')
    c.lay(LIGHT, 2.2 + 1.2 * (np.abs((z / .0235) % 1 - .5) < .22), q, .3).shine(1.0, q)
    q = c.of('blade')
    # Drawn the way a child draws light: three strokes, the middle one longest.
    c.lay(LIGHT, 3.9 - 3.2 * t, q, .4).shine(1.0, q)
    k = np.round(s * 1.5) / 1.5
    c.clear(((np.abs(s - k) < .20) & (t < .96 - .34 * (np.abs(k) > .3))).astype(float), q)
    # ---- rocks
    q = c.of('rock')
    v = 2.9 + 2.4 * air + 1.0 * np.clip(c.n[..., 2], -.5, 1) + (noise(P, .05, 16) - .5) * 2.2
    c.lay(STONE, v, q, .5).shine(.24, q)
    c.lay(STONE, v - 1.3, q & (np.abs(noise(P * (1, 1, .6), .07, 17) - .5) < .030), .4)
    c.lay(WEED, 1.0 + 2 * n, q & (noise(P, .06, 18) > .60) & (z > .06), .7)
    q = c.of('limpet')
    c.lay(SALT, 1.9 - 1.3 * np.hypot(s, t) - .8 * (np.abs((np.arctan2(t, s) * 1.6) % 1 - .5) > .38), q, .4).shine(.38, q)
    q = c.of('weed')
    c.lay(WEED, 1.6 + 1.6 * t + 1.2 * air + (n - .5), q, .5).shine(.34, q)
    return c


import lighthouse_acts as acts  # noqa: E402

acts.RIG = RIG
ACTIONS = acts.ACTIONS

if __name__ == '__main__':
    import show
    show.main('lighthouse', *sys.argv[1:])
