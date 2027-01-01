"""Cardigan. The N2, withdrawn: forty-one years a night bus, and the height of an old man when it stands up.

It stands on its back wheels. The side with the windows is its side, the roof is its back, and the rubber
between the two halves is its neck, which is why it can stoop. Blind across the forehead, wipers for
eyebrows, one lamp out, the radiator a moustache that hangs at the ends. The doors are its arms. They fold.

`blind_*` are the four texts, `lamp_left` and `lamp_right` the lit glass over each lamp: shown, it burns.
`hidden` on the node `rig` says which are off until somebody thinks otherwise."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, along, chain, dome, grid, hose, mix, ring, sides, slab, soft, unit  # noqa: E402
from frost import Two  # noqa: E402

BODY, LEAF = 0, 1
MATERIALS = ('emit', 'two_emit')
SLOTS = (('', False), ('', True))
STAND = {'still': {}}
LOOKS = (1,)
BLINDS = ('sorry', 'notinservice', 'thanks', 'n2')
NOTES = {'hidden': '["blind_notinservice", "blind_thanks", "blind_n2", "lamp_right"]'}

# ---------------------------------------------------------------- the shape
# The long way of it: (x, y, z, width, depth). Its back is the roof.
TRUNK = np.array([(0, .070, .262, .52, .36), (0, .066, .300, .555, .395), (0, .050, .60, .56, .400), (0, .030, .92, .56, .400), (0, .008, 1.110, .555, .395), (0, .0, 1.150, .52, .36)])
NECK = [(0, .002, 1.140), (0, -.012, 1.225), (0, -.055, 1.300), (0, -.120, 1.345), (0, -.205, 1.360)]
HEAD = V(0, -.20, 1.385)                                                           # the middle of its back wall
WIDE, TALL, LONG = .60, .62, .355
NOSE = HEAD[1] - LONG
W = lambda *b: {n: 1 / len(b) for n in b}
LEG = {s: [V(.185 * k, .055, .520), V(.190 * k, -.085, .345), V(.190 * k, .060, .172), V(.190 * k, -.085, .060)] for s, k in (('l', 1), ('r', -1))}
ARM = {s: [V(.300 * k, -.060, 1.060), V(.352 * k, -.085, .785), V(.330 * k, -.205, .555), V(.322 * k, -.245, .480)] for s, k in (('l', 1), ('r', -1))}


def trunk_at(z):
    return np.array([np.interp(z, TRUNK[:, 2], TRUNK[:, k]) for k in range(5)])


def face_y(x, z):
    """The front bulges a little, as if it had been breathed into."""
    u, w = x / (WIDE / 2), (z - HEAD[2]) / (TALL / 2)
    return NOSE - .030 * (1 - np.clip(np.abs(u), 0, 1) ** 2.4) - .012 * (1 - np.clip(np.abs(w), 0, 1) ** 2)


def coach(fl):
    """The body, panel by panel."""
    m, n = 3, 3
    Z = np.concatenate([TRUNK[:2, 2], np.linspace(.38, 1.03, 5), TRUNK[4:, 2]])
    rows = []
    for z in Z:
        x, y, _, w, d = trunk_at(z)
        q = ring(w, d, (.115, .045), m, n)
        rows.append(np.stack([x + q[:, 0], y + q[:, 1], np.full(len(q), z)], 1))
    P = np.array(rows)
    mid = np.stack([trunk_at(z)[:3] * (1, 1, 0) + V(0, 0, z) for z in Z])
    wt = chain(['hips', 'chest'], [.50, .82])
    for name, cols in sides(m, n).items():
        part = dict(right='side', left='side', top='roof', base='belly')[name]
        grid(fl, P[:, cols], lambda p, s, t: wt(p[2]), part, mid, side_=1 if name == 'right' else -1)
    # Its tail end: what the floor sees first
    q = P[0]
    c = V(*TRUNK[0][:3])
    G = np.array([c + (q - c) * k + V(0, 0, -.010 * (1 - k)) for k in (1, .7, .35, .02)])
    grid(fl, G, W('hips'), 'tail', c + V(0, 0, .2), px=G[..., :2] * (1, 1))
    for k in (-1, 1):
        dome(fl, V(.195 * k, .150, .262), (0, 0, -1), .034, W('hips'), 'tail_lamp', 3, 9, .5, cover=90)
    hose(fl, [V(-.120, -.045, .30), V(-.120, -.040, .225), V(-.126, -.020, .190)], [.026, .026, .030], W('hips'), 'pipe', 7)
    slab(fl, [V(-.085, .075, .2475), V(.085, .075, .2475), V(.085, .150, .2485), V(-.085, .150, .2485)][::-1], W('hips'), 'plate_back')
    hose(fl, [V(-.265, .010, .285), V(-.262, .205, .285), V(-.18, .262, .285), V(.18, .262, .285), V(.262, .205, .285), V(.265, .010, .285)], [.020, .022, .022, .022, .022, .020], W('hips'), 'chrome', 6, root=True, part='back')
    # gutters where the roof begins, and the fuel cap
    for k in (-1, 1):
        hose(fl, [trunk_at(z)[:3] * (1, 1, 0) + V(.283 * k, .082, z) for z in (.30, .60, .90, 1.10)], .0125, lambda t: wt(.30 + .8 * t), 'gutter', 5, root=True)
    dome(fl, V(.281, -.115, .985), (1, 0, 0), .042, wt(.98), 'flap', 3, 10, .45, cover=90)
    # roof: two hatches and a rail
    for z in (.50, .86):
        y = trunk_at(z)[1] + .200
        b = [V(-.085, y + .018, z - .075), V(.085, y + .018, z - .075), V(.085, y + .016, z + .075), V(-.085, y + .016, z + .075)]
        slab(fl, b[::-1], wt(z), 'hatch')
        for i in range(4):
            p, q = b[i], b[(i + 1) % 4]
            d = V(0, -.03, 0)
            slab(fl, [p, q, q + d, p + d][::-1], wt(z), 'hatch', edge=1)


def neck(fl):
    """Rubber, and it has had a hard life."""
    m, n, R = 2, 2, 17
    P = along([(*q, 0) for q in NECK], np.linspace(0, 1, R))[:, :3]
    d = unit(np.gradient(P, axis=0))
    rows = []
    for i in range(R):
        k = i / (R - 1)
        q = ring(.50 + .02 * k, .335 - .02 * k, .07, m, n) * (1 + (.045 if i % 2 else -.045))
        up = unit(np.cross(V(1, 0, 0), d[i]))
        up = up if up @ V(0, 1, .6) > 0 else -up
        rows.append(P[i] + q[:, :1] * V(1, 0, 0) + q[:, 1:] * up)
    w = chain(['chest', 'neck', 'head'], [.05, .5, .95])
    grid(fl, np.array(rows), lambda p, s, t: w(t), 'rubber', P)


def head(fl):
    m, n = 3, 3
    w = W('head')
    st = [(.0, .93), (.030, 1.0), (.17, 1.0), (.315, 1.0), (.343, .975), (LONG, .93)]
    rows = []
    for y, k in st:
        q = ring(WIDE, TALL, (.135, .075), m, n) * k
        rows.append(np.stack([q[:, 0], np.full(len(q), HEAD[1] - y), HEAD[2] + q[:, 1]], 1))
    P = np.array(rows)
    mid = np.stack([HEAD + V(0, -y, 0) for y, _ in st])
    for name, cols in sides(m, n).items():
        grid(fl, P[:, cols], w, dict(right='side', left='side', top='roof', base='under')[name], mid, part='head', side_=1 if name == 'right' else -1)
    G = []
    for k in (1, .78, .52, .26, .02):
        q = P[-1] - HEAD
        x, z = q[:, 0] * k, HEAD[2] + q[:, 2] * k
        G.append(np.stack([x, np.where(k == 1, P[-1][:, 1], face_y(x, z)), z], 1))
    G = np.array(G)
    grid(fl, G, w, 'face', HEAD, px=np.stack([G[..., 0], -G[..., 2]], -1))
    G = np.array([HEAD + (P[0] - HEAD) * (k, 1, k) for k in (1, .5, .02)])
    grid(fl, G, w, 'nape', HEAD + V(0, -.2, 0), px=np.stack([G[..., 0], -G[..., 2]], -1))
    # ---- the forehead
    y = NOSE - .062
    x, z0, z1 = .312, 1.540, 1.718
    q = [V(-x, y, z0), V(x, y, z0), V(x, y, z1), V(-x, y, z1)]
    slab(fl, q, w, 'blind_glass', dark=True)
    d = V(0, .075, 0)
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        slab(fl, [a, a + d, b + d, b], w, 'blind_rim')
    hose(fl, [p + V(0, -.004, 0) for p in (*q, q[0])], .0125, w, 'blind_edge', 5, root=True)
    # ---- what it sees with
    for s, k in (('l', 1), ('r', -1)):
        x, z = .182 * k, 1.292
        at = V(x, face_y(x, z), z)
        hose(fl, [at + V(.088 * math.cos(a), -.020, .088 * math.sin(a)) for a in np.linspace(0, math.tau, 15)], .0165, w, 'chrome', 6, part='ring')
        dome(fl, at + V(0, -.004, 0), (0, -1, 0), .080, w, 'dead' if s == 'r' else 'cold', 4, 14, .50, cover=90)
        # eyebrows
        p0, p1 = V(.262 * k, 0, 1.392), V(.052 * k, 0, 1.492)
        line = [mix(p0, p1, t) + V(0, 0, .018 * math.sin(math.pi * t)) for t in (0, .25, .5, .75, 1)]
        line = [V(p[0], face_y(p[0], p[2]) - .030, p[2]) for p in line]
        hose(fl, [line[0] + V(0, .03, 0), line[0], *line[1:]], [.018, .016, .014, .013, .012, .010], W(f'brow_{s}'), 'wiper', 5)
        hose(fl, [p + V(0, -.004, -.013) for p in line[1:]], [.014, .021, .021, .012], W(f'brow_{s}'), 'blade', 5, flat=.55, up=(0, -1, 0), root=True)
    # ---- the badge, for a nose
    at = V(0, face_y(0, 1.300) - .004, 1.300)
    dome(fl, at, (0, -1, .1), .046, w, 'badge', 3, 12, .60, cover=90)
    # ---- the radiator. It hangs at the ends.
    for i in range(4):
        z = 1.232 - .027 * i
        e = .262 - .020 * abs(i - 1)
        line = [V(e * u, 0, z - .070 * abs(u) ** 1.7 - .006 * i * abs(u)) for u in np.linspace(-1, 1, 11)]
        line = [V(p[0], face_y(p[0], max(p[2], 1.11)) - .022 - .016 * (1 - abs(p[0]) / e), p[2]) for p in line]
        r = np.array([.008, .0135, .016, .0165, .0165, .015, .0165, .0165, .016, .0135, .008])
        hose(fl, line, r, W('lip'), 'grille', 5, root=True, row=i)
    # ---- the bumper: a lower lip
    line = [V(x, NOSE - .020 - .045 * (1 - (x / .33) ** 2) + (.016 if abs(x - .165) < .03 else 0), 1.096 - .008 * (abs(x - .165) < .03)) for x in (-.325, -.27, -.18, -.06, .06, .165, .25, .325)]
    hose(fl, [line[0] + V(.018, .12, 0), *line, line[-1] + V(-.018, .12, 0)], [.022, .028, .031, .032, .032, .032, .030, .031, .028, .022], W('jaw'), 'chrome', 7, root=True, part='bumper')
    y = NOSE - .090
    slab(fl, [V(-.095, y, 1.030), V(.095, y, 1.030), V(.095, y - .006, 1.092), V(-.095, y - .006, 1.092)], W('jaw'), 'plate', LEAF)
    hose(fl, [V(-.19, NOSE - .045, 1.085), V(-.19, NOSE - .070, 1.060), V(-.19, NOSE - .050, 1.036), V(-.19, NOSE - .020, 1.048)], .0115, W('jaw'), 'chrome', 5, part='hook')
    # ---- mirrors, on stalks
    for s, k in (('l', 1), ('r', -1)):
        b = V(.285 * k, NOSE + .060, 1.600)
        line = [b, b + V(.050 * k, -.030, .050), b + V(.110 * k, -.060, .040), b + V(.128 * k, -.066, -.020)]
        mw = W(f'mirror_{s}')
        hose(fl, line, .0115, mw, 'chrome', 5, root=True, part='stalk')
        c = line[-1] + V(0, 0, -.085)
        ux, uz = V(.050, -.012 * k, 0), V(0, 0, .088)
        f = V(0, -.014, 0)
        q = [c - ux - uz, c + ux - uz, c + ux + uz, c - ux + uz]
        slab(fl, [p + f for p in q], mw, 'mirror_back')
        slab(fl, [p - f for p in q][::-1], mw, 'mirror')
        for i in range(4):
            a, d_ = q[i], q[(i + 1) % 4]
            slab(fl, [a + f, a - f, d_ - f, d_ + f], mw, 'mirror_back')


def doors(fl):
    """Arms. Two leaves each, glass in them, rubber where they meet, and a rail to hold on to."""
    for s, k in (('l', 1), ('r', -1)):
        A, B, C, D = ARM[s]
        for j, (a, b, wide) in enumerate(((A, B, .150), (B, C, .135))):
            w = W(f'arm_{s}_{j + 1}')
            d = unit(b - a)
            out = unit(V(k, 0, 0) - d * d[0] * k)
            y = np.cross(out, d) * (1 if np.cross(out, d)[1] < 0 else -1)                         # forwards
            a, b = a + d * .010, b - d * .012
            h, th = y * wide / 2, out * .0125
            q = [b - h, b + h, a + h, a - h]
            for g in (1, -1):
                f = [p + th * g for p in q]
                good = np.cross(f[1] - f[0], f[3] - f[0]) @ (out * g) > 0
                slab(fl, f if good else [f[1], f[0], f[3], f[2]], w, 'leaf', inner=0 if g == 1 else 1, leaf_=j)
            for i in range(4):
                p, r = q[i], q[(i + 1) % 4]
                f = [p + th, p - th, r - th, r + th]
                mid = (a + b) / 2
                good = np.cross(f[1] - f[0], f[3] - f[0]) @ ((p + r) / 2 - mid) > 0
                slab(fl, f if good else f[::-1], w, 'leaf_edge')
            hose(fl, [q[1] + d * .004, q[2] - d * .004], .0145, w, 'seal', 5, root=True)
        hose(fl, [A + V(0, 0, .030), A, A + unit(B - A) * .030], [.022, .026, .020], W(f'arm_{s}_1'), 'chrome', 6, root=True, part='hinge')
        hose(fl, [B + V(0, .050, 0), B - V(0, .070, 0)], .0185, W(f'arm_{s}_2'), 'chrome', 6, root=True, part='hinge')
        e = unit(D - C)
        f = unit(V(0, -1, 0) - e * (e @ V(0, -1, 0)))
        hand = [C - f * .050, C - f * .050 + e * .050, C - f * .030 + e * .085, C + f * .030 + e * .085, C + f * .050 + e * .050, C + f * .050]
        hose(fl, hand, .0165, W(f'arm_{s}_3'), 'rail', 6, root=True)


def wheels(fl):
    for s, k in (('l', 1), ('r', -1)):
        H, K, A, _ = LEG[s]
        w = W(f'wheel_{s}')
        # (how far out, how far from the axle)
        rim = np.array([(-.052, .060), (-.056, .120), (-.050, .158), (-.030, .171), (.0, .172), (.030, .171), (.050, .158), (.056, .122), (.046, .104)])
        a = np.linspace(0, math.tau, 19)
        P = np.array([[A + V(x * k, r * math.sin(t), r * math.cos(t)) for x, r in rim] for t in a])
        N = np.gradient(rim, axis=0)
        nn = np.array([[unit(V(N[i, 1] * -k, N[i, 0] * math.sin(t), N[i, 0] * math.cos(t))) for i in range(len(rim))] for t in a])
        nn *= np.sign(((P - A) * nn).sum(-1).mean())
        grid(fl, P, w, 'tyre', normals=nn, inside=A)
        dome(fl, A + V(.034 * k, 0, 0), (k, 0, 0), .106, w, 'hub', 4, 14, .36, cover=90)
        dome(fl, A - V(.040 * k, 0, 0), (-k, 0, 0), .085, w, 'hub', 2, 10, .20, cover=90, inner=1)
        hose(fl, [K + V(0, .02, .06), K + V(-.018 * k, .02, .0), mix(K, A, .55) + V(-.050 * k, .02, 0), A - V(.050 * k, 0, 0)], [.050, .046, .040, .034], lambda t: {f'leg_{s}_2': 1 - t, f'leg_{s}_3': t} if 0 < t < 1 else {f'leg_{s}_{2 + int(t)}': 1}, 'rubber_leg', 7, root=True)


def blinds(fl):
    """All four wound onto one roller. Whoever is shown lies nearest."""
    for i, n in enumerate(BLINDS):
        fl.part(f'blind_{n}')
        y = NOSE - .0685 + .0014 * i
        x, z0, z1 = .3080, 1.5430, 1.7148
        slab(fl, [V(-x, y, z0), V(x, y, z0), V(x, y, z1), V(-x, y, z1)], W('head'), 'blind', dark=True, text=i)
    for s, k in (('left', 1), ('right', -1)):
        fl.part(f'lamp_{s}')
        x, z = .182 * k, 1.292
        dome(fl, V(x, face_y(x, z) - .007, z), (0, -1, 0), .080, W('head'), 'lamp', 4, 14, .52, cover=88)


def build(seed=2):
    fl = Flesh(128, seed)
    coach(fl)
    neck(fl)
    head(fl)
    doors(fl)
    wheels(fl)
    blinds(fl)
    return fl


# ---------------------------------------------------------------- bones

def bones():
    b = {'hips': (None, (0, .055, .50), (0, .035, .74)), 'chest': ('hips', (0, .035, .74), (0, .0, 1.14)), 'neck': ('chest', NECK[0], NECK[2]), 'head': ('neck', NECK[2], (0, NOSE, 1.40)),
         'jaw': ('head', (0, NOSE + .10, 1.11), (0, NOSE - .05, 1.096)), 'lip': ('head', (0, NOSE, 1.235), (0, NOSE - .03, 1.16)), 'hold': (None, (0, -.44, .85), (0, -.44, .95))}
    for s, k in (('l', 1), ('r', -1)):
        A, L = ARM[s], LEG[s]
        b |= {f'arm_{s}_1': ('chest', A[0], A[1]), f'arm_{s}_2': (f'arm_{s}_1', A[1], A[2]), f'arm_{s}_3': (f'arm_{s}_2', A[2], A[3]),
              f'leg_{s}_1': ('hips', L[0], L[1]), f'leg_{s}_2': (f'leg_{s}_1', L[1], L[2]), f'leg_{s}_3': (f'leg_{s}_2', L[2], L[3]), f'wheel_{s}': (f'leg_{s}_3', L[2], L[2] + V(.08 * k, 0, 0)),
              f'brow_{s}': ('head', V(.262 * k, NOSE - .04, 1.392), V(.052 * k, NOSE - .06, 1.492)), f'mirror_{s}': ('head', V(.285 * k, NOSE + .06, 1.60), V(.41 * k, NOSE, 1.60))}
    return b


RIG = Two(bones())

# ---------------------------------------------------------------- paint
RED = ('#260a10', '#4a1418', '#782420', '#9e3a2c', '#bc563e', '#d67e5c', '#eeb08c')
CREAM = ('#4a4234', '#7c7058', '#b0a282', '#d6c8a2', '#efe4c2', '#fdf8e2')
CHROME = ('#1c2228', '#3c464e', '#6c7880', '#a2adb0', '#d6dcd8', '#fafcf4')
DARK = ('#14161a', '#20242a', '#32383e', '#4a5258', '#6c767a')
BLACK = ('#07090c', '#0e1216', '#1a2026', '#2a3238')
RUST = ('#2c1408', '#5a2a10', '#8a451a', '#b8682c')
WARM = ('#3a1c08', '#6e380c', '#a86014', '#dc9028', '#ffbe50', '#ffe08c', '#fff4c8')
GOLD = ('#6a4408', '#a87818', '#dcae3c', '#ffe08a')
BROWN = ('#1a100c', '#2c1c14', '#42301f', '#5e4730', '#7c6246')
YELLOW = ('#8a5a08', '#c88a10', '#f4b81e', '#ffe060')


def paint(fl, rays=40, look=1):
    from coat import Coat, dice, noise
    c = Coat(fl, rays)
    P, z, s, t = c.p, c.z, c.s, c.t
    n, big = noise(P, .030, 1), noise(P, .20, 2)
    air = c.open - .55
    # ---- the sides. On the body, down is towards the belly; on the head, down is down.
    q = c.of('side')
    hd = c.of('side', part='head')
    mid = np.interp(z, TRUNK[:, 2], TRUNK[:, 1])
    up = np.where(hd, z - HEAD[2], c.y - mid)                    # -.2 .. +.1, from skirt to gutter
    far = np.where(hd, -(c.y - HEAD[1]), z)                                            # along it
    lo = np.where(hd, -.235, -.155)
    v = 2.9 + 2.4 * air + (big - .5) * 1.5 + (n - .5) * .8
    c.lay(RED, v, q, .5).shine(.34, q)
    top = q & (up > np.where(hd, .010, -.030))
    c.lay(CREAM, v + .1, top, .5).shine(.36, top)
    line = np.where(hd, .000, -.040)
    c.lay(GOLD, 2.2 + 1.2 * (n - .5), q & (np.abs(up - line) < .0055), .4)
    c.lay(RED, 1.0, q & (np.abs(up - line + .020) < .004), .3)
    # rust along the skirt, and rain that ran while it lay in the yard
    low = q & (up + (n - .5) * .05 < lo + .020)
    c.lay(RUST, 1.5 + (noise(P, .018, 3) - .5) * 3, low, .6).shine(.20, low)
    run = noise(np.stack([far * 9, up * .8, 0 * far], -1), .30, 4)
    streak = q & (run > .70) & ~top
    c.lay(RED, v - 1.1, streak, .6)
    c.lay(CREAM, v - 1.1, top & (run > .66), .6)
    # ---- windows, and they are lit: they left him his seats
    step, first, n_w = .190, .318, 4
    i = np.floor((far - first) / step)
    u = (far - first) / step - i
    a = np.where(hd, (far - .055) / .225, (u - .06) / .80)
    b = np.where(hd, (z - 1.408) / .150, (c.y - mid + .012) / .112)
    here = q & np.where(hd, True, (i >= 0) & (i < n_w))
    r = .16
    edge = np.hypot(np.maximum(np.abs(a - .5) - .5 + r, 0), np.maximum(np.abs(b - .5) - .5 + r, 0)) - r
    c.lay(BLACK, 1.2, here & (edge < .07), .3).shine(.12, here & (edge < .07))
    g = here & (edge < -.045)
    lit = 3.5 + 1.7 * np.clip(b, 0, 1) - .8 * np.abs(a - .5) + (noise(P, .05, 6) - .5) * .8
    c.lay(WARM, lit, g, .5).shine(.74, g)
    seat = g & (b < .46) & (np.abs(a - .36) < .20 - .10 * np.clip(b - .30, 0, 1))
    c.lay(BROWN, 1.0 + 1.6 * (np.abs(a - .24) < .05), seat, .4).shine(.25, seat)
    c.lay(WARM, 1.4, g & (np.abs(a - .74) < .030), .2)
    c.lay(WARM, 6, g & (b > .78) & (np.abs(a - .5) < .36), .5)
    shine = g & (np.abs(a * 1.3 + b - 1.05) < .07)
    c.lay(WARM, lit + 1.1, shine, .5)
    # ---- the roof: cream that has gone grey, and a lot of leaves lay on it
    q = c.of('roof')
    v = 2.1 + 2.0 * air + (big - .5) * 1.7 + (n - .5) * .8
    c.lay(CREAM, v, q, .5).shine(.28, q)
    along_ = np.where(c.of('roof', part='head'), c.y, z)
    c.lay(CREAM, v - 1.5, q & (np.abs((along_ / .19) % 1 - .5) < .035), .4)
    wet = q & (noise(np.stack([c.x * 9, along_ * 1.1, 0 * z], -1), .30, 9) > .68)
    c.lay(CREAM, v - 1.2, wet, .6)
    leaf = q & (noise(P, .020, 9) > .865)                                              # a few leaves still do
    c.lay(('#4a2410', '#8a4a18', '#c07c28'), 1.2 + (n - .5) * 2, leaf, .4)
    q = c.of('hatch')
    c.lay(CREAM, 2.6 - 1.6 * (np.maximum(np.abs(s), np.abs(t)) > .8) - 1.5 * c.note('edge'), q, .4).shine(.26, q)
    q = c.of('gutter')
    c.lay(CREAM, 3.6 + n - .5, q, .4).shine(.40, q)
    # ---- underneath. Nobody was ever meant to see it from here. Floor plates, and four plugs like buttons.
    q = c.of('belly', 'under')
    v = 1.7 + 2.2 * air + (big - .5) * 1.4 + (n - .5)
    c.lay(BROWN, v, q, .5).shine(.20, q)
    c.lay(BROWN, v - 1.3, q & (np.abs((z / .105) % 1 - .5) < .05), .4)
    c.lay(BROWN, v - 1.4, q & (np.abs(np.abs(c.x) - .030) < .006), .3)
    k = (z - .36) / .18
    d = np.hypot(c.x - .058, (k - np.round(k)) * .18)
    plug = c.of('belly') & (d < .024) & (k > -.3) & (k < 4.2)
    c.lay(GOLD, 1.9 - 1.2 * (d > .016), plug, .4).shine(.5, plug)
    # ---- the tail end: a small window, two red lamps, and a plate
    q = c.of('tail')
    v = 3.0 + 2.0 * air + (big - .5) * 1.4 + (n - .5) * .7
    c.lay(RED, v, q, .5).shine(.30, q)
    y = c.y - TRUNK[0][1]
    w_ = np.maximum(np.abs(c.x) / .165, np.abs(y + .075) / .060)
    c.lay(BLACK, 1.3, q & (w_ < 1.16), .3).shine(.12, q & (w_ < 1.16))
    c.lay(WARM, 3.0 + 1.2 * (y + .1) * 10 - .8 * np.abs(c.x) * 5, q & (w_ < .92), .5).shine(.60, q & (w_ < .92))
    c.lay(RUST, 1.6 + (n - .5) * 2, q & (noise(P, .05, 12) > .72) & (w_ > 1.2), .6)
    q = c.of('tail_lamp')
    c.lay(('#5a0c0c', '#b81c14', '#ff4428', '#ffb090'), 2.6 - 1.8 * np.hypot(s, t), q, .4).shine(.9, q)
    q = c.of('pipe')
    c.lay(RUST, 1.0 + 1.5 * n + air, q, .5).shine(.2, q)
    # ---- rubber
    q = c.of('rubber')
    c.lay(DARK, 2.0 + 3.0 * air + 1.5 * (np.floor(t * 16.5 + .5).astype(int) % 2) + (n - .5), q, .5).shine(.26, q)
    q = c.of('rubber_leg', 'seal')
    c.lay(DARK, 1.6 + 2 * air + 1.2 * ((t * 7) % 1 > .5) * c.of('rubber_leg'), q, .4).shine(.20, q)
    # ---- the face
    q = c.of('face')
    x, ax = c.x, np.abs(c.x)
    v = 2.9 + 2.4 * air + (big - .5) * 1.3 + (n - .5) * .7
    c.lay(RED, v, q, .5).shine(.36, q)
    dip = 1.372 - .045 * np.clip(1 - ax / .12, 0, 1)                                   # the cream comes down to the badge in a point
    c.lay(CREAM, v + .3, q & (z > dip), .5).shine(.38, q & (z > dip))
    c.lay(GOLD, 2.3, q & (np.abs(z - dip) < .006), .3)
    cut = np.hypot(np.maximum(np.abs(ax - .138) - .088, 0), np.maximum(np.abs(z - 1.455) - .036, 0))
    c.lay(BLACK, 1.2, q & (cut < .040), .3).shine(.14, q & (cut < .040))
    g = q & (cut < .029)
    c.lay(WARM, 2.7 + 1.4 * np.clip((z - 1.42) / .07, 0, 1) - .6 * (ax > .2) + (noise(P, .05, 14) - .5), g, .5).shine(.62, g)
    c.lay(BROWN, 1.0, g & (z < 1.438) & (np.abs(x - .125) < .060), .4)                       # the driver's wheel, and nobody at it
    c.lay(BROWN, 1.2, g & (np.abs(np.hypot((x - .125) / 1.6, z - 1.428) - .030) < .006), .3)
    c.lay(WARM, 5.6, g & (np.abs((ax * 1.2 + z) - 1.66) < .008), .4)
    dark = q & (z < 1.235 - .07 * (ax / .25) ** 1.7 + .012) & (z > 1.135 - .09 * (ax / .25) ** 1.7) & (ax < .262)
    c.lay(BLACK, 1.0 + n, dark, .5).shine(.10, dark)
    c.lay(RUST, 1.5 + (n - .5) * 2.4, q & (noise(P, .05, 15) + .6 * np.clip(1.16 - z, 0, 1) > .76) & ~dark & (z < 1.36), .6)
    c.shine(.30, c.of('nape'))
    c.lay(DARK, 1.4 + n, c.of('nape'), .5)
    q = c.of('blind_glass')
    c.lay(BLACK, 1.0, q, .2).shine(.1, q)
    q = c.of('blind_rim', 'blind_edge')
    c.lay(CREAM, 3.2 + 1.6 * air + (n - .5), q, .5).shine(.36, q)
    # ---- the blind: white on black, a bit crooked, wound by hand
    from pix import Pix
    FAT = {'S': ['.###', '#...', '#...', '.##.', '...#', '...#', '###.'], 'O': ['.##.', '#..#', '#..#', '#..#', '#..#', '#..#', '.##.'], 'R': ['###.', '#..#', '#..#', '###.', '##..', '#.#.', '#..#'],
           'Y': ['#..#', '#..#', '#..#', '.###', '...#', '...#', '.##.'], 'N': ['#...#', '##..#', '##..#', '#.#.#', '#..##', '#..##', '#...#'], '2': ['.###.', '#...#', '....#', '..##.', '.#...', '#....', '#####']}

    def words(rows, big):
        """Painted by hand a long time ago. Every stroke is as thick as the roller allows."""
        p = Pix(79, 22, '#08090c')
        for j, text in enumerate(rows):
            if big:
                glyphs, k, h_, y, gap = [FAT[h] for h in text], 3, 3, 1, 4
            else:
                g = Pix(40, 5)
                g.text(0, 0, text, '#ffffff')
                g = g.a[..., 3] > 0
                g = g[:, :np.nonzero(g.any(0))[0].max() + 1]
                glyphs, k, h_, y, gap = [[''.join('#' if x else '.' for x in r) for r in g]], 3, 2, 11 * j, 0
            x = (p.w - sum(len(g[0]) * k + gap for g in glyphs) + gap) // 2
            for g in glyphs:
                for v_, row in enumerate(g):
                    for u_, on in enumerate(row):
                        if on == '#':
                            p.rect(x + u_ * k, y + v_ * h_, k, h_, '#fffbea')
                x += len(g[0]) * k + gap
        return p
    for i_, (rows, large) in enumerate(((('SORRY',), True), (('NOT IN', 'SERVICE'), False), (('THANK', 'YOU'), False), (('N2',), True))):
        q = c.of('blind', text=i_)
        c.lay(BLACK, .6 + .6 * (noise(P, .05, 20) > .6), q, .3).shine(.1, q)
        c.stamp(q, words(rows, large), (0, 0), 1.0)
    # ---- lamps
    q = c.of('lamp')
    r = np.hypot(s, t)
    c.lay(('#e8a030', '#ffd060', '#ffeeb0', '#fffdf0'), 3.6 - 3.2 * r ** 1.5 - .7 * (np.abs((s * 4) % 1 - .5) > .40), q, .4).shine(1.0, q)
    q = c.of('cold', 'dead')
    c.lay(CHROME, 1.2 + 2.6 * np.clip(.55 - r, 0, 1) + 1.4 * (r > .86) - .5 * (np.abs((s * 4) % 1 - .5) > .40) + .6 * t, q, .4).shine(.22, q)
    q = c.of('dead')
    g = np.arctan2(t - .1, s + .1)
    rr = np.hypot(s + .1, t - .1)
    c.lay(BLACK, .4 + n, q & (rr < .30 + .16 * np.cos(3 * g + .6) + .05 * np.cos(7 * g)), .4).shine(.05, q & (rr < .40))
    c.lay(CHROME, 4.4, q & (np.abs(((g + .35 * rr) / math.tau * 5) % 1 - .5) < .030 / np.maximum(rr, .2)) & (rr > .30) & (r < .9), .3)
    # ---- bright work
    q = c.of('chrome')
    c.lay(CHROME, 2.2 + 2.6 * air + 1.6 * np.clip(c.n[..., 2], -.5, 1) + (n - .5), q, .5).shine(.38, q)
    c.lay(RUST, 1.8 + n, q & (noise(P, .03, 21) > .74), .6)
    q = c.of('grille')
    c.lay(CHROME, 3.5 + 1.8 * air + .7 * np.clip(c.n[..., 2], -1, 1) - .5 * c.note('row') * .4 + (n - .5) * .8, q, .4).shine(.50, q)
    q = c.of('wiper', 'blade')
    c.lay(BLACK, 1.4 + n + 1.2 * np.clip(c.n[..., 2], 0, 1), q, .4).shine(.10, q)
    q = c.of('badge')
    c.lay(('#0c1a3a', '#16306a', '#2450a0', '#5c8cd8'), 1.6 + .8 * t, q, .3).shine(.45, q)
    c.lay(GOLD, 2.4, q & (r > .74), .3)
    c.flat('#fff6d8', q & (r < .70) & ((np.abs(s + .30) < .10) | (np.abs(s - .28) < .10) | (np.abs(s * 1.05 + t * .8) < .10)) & (np.abs(t) < .42))
    q = c.of('plate', 'plate_back')
    c.lay(('#a88818', '#e8c430', '#fff08a'), 1.3 + (n - .5), q, .4).shine(.45, q)
    c.flat('#20242a', q & (np.abs(t) < .48) & (np.abs(s) < .80) & (dice(np.floor((s + 1) * 12) + 5, 6) > .34) & (np.floor((s + 1) * 12) % 4 != 3))
    q = c.of('flap')
    c.lay(('#4a0c0c', '#9a1c14', '#e03424', '#ff8064'), 1.9 + .8 * t - 1.2 * (r > .84), q, .3).shine(.5, q)
    c.flat('#fff0d0', q & (np.maximum(np.abs(s) * 2.6, np.abs(t)) < .44) | q & (np.maximum(np.abs(s), np.abs(t) * 2.6) < .44))
    # ---- mirrors: one shows the road behind
    q = c.of('mirror')
    c.lay(('#1a2c3c', '#34566a', '#6c98a8', '#b8dce0', '#f0fcf8'), 1.6 + 1.2 * t + 1.6 * (np.abs(s * .6 + t - .2) < .16), q, .5).shine(.5, q)
    q = c.of('mirror_back')
    c.lay(CREAM, 3.0 + 1.4 * air + .6 * t + (n - .5), q, .5).shine(.36, q)
    # ---- doors
    q = c.of('leaf', 'leaf_edge')
    c.lay(CREAM, 3.0 + 1.6 * air + (n - .5) * .9, q, .5).shine(.36, q)
    e = np.maximum(np.abs(s) / .66, np.abs(t) / .84)
    leaf_ = c.of('leaf')
    c.lay(BLACK, 1.2, leaf_ & (e < 1.0), .3).shine(.12, leaf_ & (e < 1.0))
    g = leaf_ & (np.abs(s) < .50) & (np.abs(t) < .74)
    c.lay(WARM, 3.3 + .8 * t + 1.6 * (np.abs(s + t * .8 - .1) < .14) + (noise(P, .05, 25) - .5), g, .5).shine(.64, g)
    q = c.of('rail')
    c.lay(YELLOW, 1.8 + 1.6 * air + (n - .5), q, .4).shine(.52, q)
    # ---- wheels
    q = c.of('tyre')
    c.lay(DARK, 1.5 + 1.8 * air + .9 * ((t * 36) % 1 > .5) * (np.abs(s) < .30) + (n - .5), q, .5).shine(.16, q)
    q = c.of('hub')
    r, g = np.hypot(s, t), np.arctan2(t, s)
    c.lay(CREAM, 3.5 + 1.0 * t - 1.6 * (np.abs(r - .80) < .05) + (n - .5), q, .5).shine(.40, q)
    c.lay(RED, 3.0 + .8 * t, q & (r < .64) & (r > .30), .4)
    nut = (g / math.tau * 8) % 1 - .5
    c.lay(CHROME, 4.0, q & (np.hypot(r - .50, nut * r * .785) < .085), .3)
    c.lay(CHROME, 3.6 + .8 * t, q & (r < .24), .4)
    c.lay(DARK, 1.2 + n, c.of('hub', inner=1), .4)
    return c


import oldbus_acts as acts  # noqa: E402

acts.RIG = RIG
ACTIONS = acts.ACTIONS

if __name__ == '__main__':
    import show
    show.main('oldbus', *sys.argv[1:])
