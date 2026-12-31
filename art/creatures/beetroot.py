"""Beetroot. Heavy, round and low, and it would rather not be looked at: knees together, hands together,
the long root dragging behind. Once a spade took a slice off its left hip, and there the rings show, as
bright as a lamp: that is how you know it in the floor. Its leaves have a life of their own and like light.

One body from a formula, with its roots for legs, arms and tail; leaves made one by one; soil in every
crease; a face that is mostly wrinkles."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, along, ball, blend, chain, clothe, dome, hose, limb, mix, nets, soft, tuft, turned, unit  # noqa: E402
from frost import Two  # noqa: E402

SKIN, LEAF, WET = 0, 1, 2
MATERIALS = ('emit', 'cut_two_emit', 'wet_emit')
SLOTS = (('', False), ('', True), ('wet', False))
STAND = {'still': {}}
LOOKS = (1, 2, 3)

# ---------------------------------------------------------------- the shape
BULB = np.array([(0, .06, .34, .10, .10), (0, .05, .44, .24, .23), (0, .03, .56, .36, .34), (0, .01, .70, .425, .40), (0, -.005, .84, .430, .405), (0, -.01, .97, .385, .365), (0, .00, 1.08, .300, .285), (0, .01, 1.16, .205, .20), (0, .015, 1.23, .135, .135)])
CUT_AT, CUT_N = V(.345, .100, .605), unit(V(.88, .10, -.46))
EYES = {1: V(.158, -.340, .975), -1: V(-.158, -.340, .975)}
ARM = dict(l=[(.290, -.05, 1.020, .070), (.490, -.06, .965, .056), (.590, -.07, .790, .050), (.460, -.30, .640, .046), (.250, -.490, .620, .044), (.105, -.545, .645, .044)],
           r=[(-.300, -.03, 1.010, .070), (-.490, -.02, .950, .056), (-.575, -.04, .780, .050), (-.430, -.32, .650, .046), (-.210, -.505, .590, .044), (-.060, -.555, .600, .044)])
_f = {'l': [(-.050, -.045, .045), (-.085, -.030, -.005), (-.055, -.020, -.055)], 'r': [(.060, -.050, .035), (.095, -.030, -.010), (.060, -.010, -.055)]}
FINGERS = {s: [[(*ARM[s][5][:3], .032), (*(V(*ARM[s][5][:3]) + V(*d) * .8), .027), (*(V(*ARM[s][5][:3]) + V(*d) * 1.5 + V(0, .015, -.015)), .008)] for d in _f[s]] for s in 'lr'}
LEG = {s: [(.180 * k, .02, .50, .130), (.150 * k, -.02, .38, .098), (.098 * k, -.075, .27, .078), (.135 * k, .00, .15, .064), (.165 * k, .01, .075, .058)] for s, k in (('l', 1), ('r', -1))}
_t = [(-.085, -.150, -.046), (-.020, -.215, -.050), (.055, -.190, -.050), (.110, -.120, -.050), (.005, .085, -.050)]
TOES = {s: [[(.165 * k, .01, .068, .046), (.165 * k + k * x * .6, .01 + y * .6, .068 + z * .45, .040), (.165 * k + k * x * 1.15, .01 + y * 1.15, .068 + z * .98, .015)] for x, y, z in _t] for s, k in (('l', 1), ('r', -1))}
TAIL = [(0, .13, .46, .150), (.01, .26, .34, .105), (.03, .40, .18, .066), (.07, .56, .070, .042), (.12, .74, .038, .032), (.11, .92, .030, .024), (.04, 1.06, .024, .014)]


def _rows(z):
    i = np.interp(z, BULB[:, 2], np.arange(len(BULB)) / (len(BULB) - 1))
    return along(BULB, np.ravel(i)).reshape(*np.shape(z), 5)


def bulb(p):
    z = np.clip(p[..., 2], .34, 1.23)
    r = _rows(z)
    x, y = p[..., 0] - r[..., 0], p[..., 1] - r[..., 1]
    a = np.arctan2(x, -y)
    lump = 1 + .030 * np.cos(3 * a + 1.1 + z * 2) + .018 * np.cos(5 * a - 2 + z * 5) + .020 * np.cos(z * 62 + .8 * np.sin(2 * a)) * np.clip((z - .98) / .12, 0, 1)
    d = (np.sqrt((x / r[..., 3]) ** 2 + (y / r[..., 4]) ** 2) / lump - 1) * np.minimum(r[..., 3], r[..., 4]) * .9
    return np.maximum(d, np.maximum(.34 - p[..., 2], p[..., 2] - 1.235))


def parts(p):
    arms, legs = [], []
    for s in 'lr':
        d = limb(p, ARM[s])[0]
        for q in FINGERS[s]:
            d = blend(d, limb(p, q, 6)[0], .012)
        arms.append(d)
        d = limb(p, LEG[s])[0]
        for q in TOES[s]:
            d = blend(d, limb(p, q, 6)[0], .022)
        legs.append(d)
    return bulb(p), *arms, *legs, limb(p, TAIL, 24)[0]


# What it frowns with: folds of skin round each eye, and a mouth that has thought better of it.
FOLDS = [[(.060, -.400, 1.052, .022), (.140, -.375, 1.040, .026), (.235, -.300, .985, .018)], [(.075, -.400, .905, .012), (.150, -.395, .882, .020), (.240, -.320, .910, .010)], [(.055, -.415, .985, .014), (.045, -.425, .930, .018), (.070, -.425, .860, .010)]]
FOLDS += [[(-x, y, z + .008, r) for x, y, z, r in f] for f in FOLDS]
MOUTH = [(-.120, -.385, .752, .012), (-.050, -.415, .778, .016), (.020, -.418, .780, .016), (.110, -.392, .748, .012)]
LIP = [(-.080, -.390, .735, .022), (.0, -.405, .752, .028), (.075, -.392, .732, .022)]


def solid(p):
    b, *rest = parts(p)
    d = b
    for f in FOLDS + [LIP]:
        d = blend(d, limb(p, f, 6)[0], .022)
    for e in EYES.values():
        d = np.maximum(d, -ball(p, e + V(0, -.02, 0), .066))
    d = np.maximum(d, -limb(p, MOUTH, 8)[0])
    d = np.maximum(d, (p - CUT_AT) @ CUT_N)
    grown = .004 + .05 * np.clip((p[..., 2] - .90) / .08, 0, 1)        # arms grow out of its shoulders and touch it nowhere else
    for x, k in zip(rest, (grown, grown, .09, .09, .10)):
        d = blend(d, x, k)
    return np.maximum(d, .003 - p[..., 2])


def chart(p, who=None):
    """0 body, 1 2 arms, 3 4 legs, 5 tail, 6 where the spade went."""
    if who is None:
        P = np.stack(parts(p))
        who = np.where(P[0] < .012, 0, P.argmin(0))
        who = np.where((np.abs((p - CUT_AT) @ CUT_N) < .012) & (P[1:].min(0) > .02), 6, who)
    u, h, around = np.zeros(len(p)), np.zeros(len(p)), np.zeros(len(p))
    X = unit(np.cross((0, 0, 1), CUT_N))
    Y = np.cross(CUT_N, X)
    for w in np.unique(who):
        m = who == w
        q = p[m]
        if w == 6:
            u[m], h[m] = (q - CUT_AT) @ X, -(q - CUT_AT) @ Y
        elif w == 0:
            u[m], h[m], around[m] = np.arctan2(q[:, 0], -q[:, 1]) * .36, -q[:, 2], math.tau * .36
        else:
            rows = np.array((ARM['l'], ARM['r'], LEG['l'], LEG['r'], TAIL)[int(w) - 1])
            r = (.05, .05, .085, .085, .06)[int(w) - 1]
            line = along(rows, np.linspace(0, 1, 40))[:, :3]
            d = np.linalg.norm(q[:, None] - line[None], axis=-1)
            i = d.argmin(1)
            T = unit(np.gradient(line, axis=0))[i]
            A = unit(np.cross(T, (0.3, 1, .2) if w in (3, 4) else (0, .1, 1)))
            B = np.cross(T, A)
            o = q - line[i]
            L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
            u[m], h[m], around[m] = np.arctan2((o * A).sum(-1), (o * B).sum(-1)) * r, L[i] + (o * T).sum(-1), math.tau * r
    return who, u, h, around


BODY = chain(['hips', 'chest', 'neck', 'head'], [.44, .58, .66, .76])
TAILS = chain([f'tail_{i}' for i in range(1, 6)], [.10, .30, .50, .70, .90])


def weight(ps):
    P = np.stack(parts(ps))
    t = {s: limb(ps, ARM[s])[1] for s in 'lr'}
    u = {s: limb(ps, LEG[s])[1] for s in 'lr'}
    tt = limb(ps, TAIL, 24)[1]
    out = []
    for i, p in enumerate(ps):
        a = BODY(p[2])
        w = 0 if P[0, i] < .004 else int(P[:, i].argmin())
        if w == 0:
            jaw = float(soft(1 - math.hypot(p[0] / .17, (p[2] - .725) / .055)) if p[1] < -.25 else 0) * .8
            b = {'jaw': 1.0} if jaw > 0 else a
            k = jaw
        elif w < 3:
            s = 'lr'[w - 1]
            b, k = chain([f'arm_{s}_1', f'arm_{s}_2', f'arm_{s}_3'], [.30, .56, .90])(t[s][i]), float(soft((t[s][i] - .02) / .16))
        elif w < 5:
            s = 'lr'[w - 3]
            q = u[s][i]
            b, k = chain([f'leg_{s}_1', f'leg_{s}_2', f'leg_{s}_3'], [.36, .66, .97])(q if p[2] > .09 else 1.0), float(soft((q - .05) / .28))
        else:
            b, k = TAILS(tt[i]), float(soft((tt[i] - .02) / .14))
        o = {n: x * (1 - k) for n, x in a.items()} if k < 1 else {}
        for n, x in b.items():
            o[n] = o.get(n, 0) + x * k
        if 0 < w < 3 or (abs(p[0]) > .30 and p[2] > .86):        # its arms are not on its face: they hang from what does not turn
            m = 1.0 if w else float(soft((abs(p[0]) - .30) / .06))
            for n in ('neck', 'head'):
                if n in o:
                    o['chest'] = o.get('chest', 0) + o[n] * m
                    o[n] *= 1 - m
        # The cut is stiff: it goes with the hips, and the skin round it gives way.
        k = float(soft((.40 - np.linalg.norm(p - CUT_AT)) / .16)) if w == 0 else 0
        if k:
            o = {n: x * (1 - k) for n, x in o.items()}
            o['hips'] = o.get('hips', 0) + k
        out.append(o)
    return out


# ---------------------------------------------------------------- leaves

# azimuth, how far it leans out, stalk, blade, width, droop. The left ones hang where we can see them.
LEAVES = [(20, .34, .24, .54, .29, .9), (66, .62, .27, .62, .33, 1.5), (108, .40, .25, .64, .33, 1.0), (150, .66, .26, .54, .30, 1.4), (196, .30, .24, .60, .30, .7), (238, .60, .24, .52, .29, 1.3), (282, .34, .22, .52, .28, .8), (326, .64, .25, .46, .27, 1.5)]
CROWN = V(0, .015, 1.215)


def leaf_line(i, n=14):
    az, out, stalk, L, _, droop = LEAVES[i]
    a = math.radians(az)
    o = V(math.sin(a), -math.cos(a), 0)
    p, d = CROWN + o * .070, unit(V(0, 0, 1) + o * out)
    P, D = [p], [d]
    step = (stalk + L) / n
    for k in range(n):
        t = (k + 1) / n
        d = unit(d + (o * .55 - V(0, 0, 1)) * droop * .20 * t ** 1.3)
        p = p + d * step
        P.append(p)
        D.append(d)
    return np.array(P), np.array(D), o


def leaves(fl):
    g = fl.rng
    for i, (az, out, stalk, L, W, droop) in enumerate(LEAVES):
        P, D, o = leaf_line(i)
        s0 = stalk / (stalk + L)
        w = chain([f'leaf_{i + 1}_{k}' for k in (1, 2, 3)], [.16, .52, .84])
        t = np.linspace(0, 1, 7) * (s0 + .10)
        ip = lambda A, q: np.stack([np.interp(q, np.linspace(0, 1, len(P)), A[:, k]) for k in range(3)], -1)
        hose(fl, ip(P, t), np.linspace(.030, .016, 7), lambda q, w=w, m=s0 + .10: w(q * m), 'stalk', 6, mat=SKIN, tip=False, which=i)
        ts = np.linspace(0, 1, 10)
        c, d = ip(P, s0 + ts * (1 - s0)), unit(ip(D, s0 + ts * (1 - s0)))
        side = unit(np.cross(d, V(0, 0, 1) * .35 + o))
        up = np.cross(side, d)
        up *= np.sign((up @ V(0, 0, 1)).sum() + 1e-9)
        prof = np.interp(ts, [0, .08, .22, .42, .65, .85, 1], [.16, .62, .95, 1.0, .80, .45, .05]) * W / 2
        col = np.array([-1, -.72, -.36, 0, .36, .72, 1])
        v = np.zeros((10, 7, 3))
        for a in range(10):
            for b, s in enumerate(col):
                wav = .045 * math.sin(ts[a] * 17 + i * 1.7 + (2.1 if s > 0 else 0)) * abs(s) ** 2 + .16 * W * abs(s) * (1 - ts[a] * .6) - .010 * (abs(s) < .1)
                v[a, b] = c[a] + side[a] * s * prof[a] + up[a] * wav * min(1, prof[a] / .06)
        n = unit(np.cross(np.gradient(v, axis=1), np.gradient(v, axis=0)))
        n *= np.sign((n * up[:, None]).sum())
        st = [(s, q) for q in ts for s in col]
        px = [(s * W / 2 * fl.k, q * L * fl.k) for q in ts for s in col]
        F = [(a * 7 + b, a * 7 + b + 1, a * 7 + b + 8, a * 7 + b + 7) for a in range(9) for b in range(6)]
        fl.add(v.reshape(-1, 3), F, px, [w(s0 + (1 - s0) * q) for q in ts for _ in col], 'leaf', st, n.reshape(-1, 3), LEAF, which=i, long=L, wide=W)
    # The young ones in the middle, still rolled, redder than the rest.
    for k, (x, y, h) in enumerate(((.03, -.02, .24), (-.04, .01, .19), (.0, .05, .28))):
        b = CROWN + V(x, y, 0)
        hose(fl, [b, b + V(x * .5, y * .5, h * .5), b + V(x * 1.5, y * 1.5, h * .8), b + V(x * 2.5, y * 2.5, h)], [.018, .024, .018, 0], {'head': 1}, 'stalk', 5, mat=SKIN, tip=False, which=9 + k)


def hairs(fl):
    """Root hairs: along the tail, at its hips, on its shins. Cut out of flat locks, so as fine as a pixel."""
    g = fl.rng
    tail = along(TAIL, np.linspace(.10, .92, 15))
    for i, q in enumerate(tail):
        for s in (-1, 1):
            r = q[3]
            tuft(fl, q[:3] + V(s * r * .8, 0, -r * .2), V(s, .1, .0), unit(V(s * .7, .75, -.35 if q[2] > .12 else -.02)), g.uniform(.10, .17), .050, TAILS(.10 + .82 * i / 14), 'hair', lift=.35, drop=.3 if q[2] > .1 else 0, big=False, smooth=0, mat=LEAF)
    for i in range(9):
        a, z = g.uniform(0, 360), g.uniform(.42, .60)
        o = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)
        c = _rows(np.array(z))
        at = V(c[0], c[1], z) + o * V(c[3], c[4], 0) * .97
        if (at - CUT_AT) @ CUT_N > -.03 or abs(a - 180) < 35:
            continue
        tuft(fl, at, unit(o - V(0, 0, .5)), unit(o * .4 - V(0, 0, 1)), g.uniform(.10, .18), .055, {'hips': 1}, 'hair', lift=.35, drop=.5, big=False, smooth=0, mat=LEAF)
    for s, k in (('l', 1), ('r', -1)):
        for i in range(5):
            q = along(LEG[s], np.array([.30 + .13 * i]))[0]
            d = unit(V(k * g.uniform(.2, 1), g.uniform(-.2, 1), 0))
            tuft(fl, q[:3] + d * q[3] * .9, d, unit(d * .5 - V(0, 0, 1)), .10, .045, {f'leg_{s}_{1 if i < 2 else 2}': 1}, 'hair', lift=.4, drop=.4, big=False, smooth=0, mat=LEAF)


def face(fl):
    for s, e in EYES.items():
        q = 'l' if s > 0 else 'r'
        look = unit(V(.34 * s, -1, -.04))
        dome(fl, e + V(0, .008, 0), look, .062, {f"eye_{q}": 1}, 'eye', 4, 10, 1.0, cover=100, mat=SKIN, which=s)
        # The lid rolls over it from above.
        dome(fl, e + V(0, .008, 0), unit(V(.34 * s, -.22, 1.0)), .0705, {f"lid_{q}": 1}, 'lid', 4, 10, 1.0, cover=72, mat=SKIN, which=s)


def build(seed=9):
    fl = Flesh(128, seed)
    v, n, f = nets(solid, (-.68, -.62, -.028), (.68, 1.14, 1.27), .044)
    on = np.abs((v - CUT_AT) @ CUT_N) < .004
    n[on] = CUT_N
    clothe(fl, v, n, f, chart, weight, 'root', mat=SKIN)
    face(fl)
    leaves(fl)
    hairs(fl)
    return fl


# ---------------------------------------------------------------- bones

def bones():
    b = {'hips': (None, (0, .03, .50), (0, .02, .66)), 'chest': ('hips', (0, .01, .66), (0, 0, .82)), 'neck': ('chest', (0, 0, .82), (0, 0, .92)), 'head': ('neck', (0, 0, .92), (0, .01, 1.22)),
         'jaw': ('head', (0, -.30, .80), (0, -.40, .74)), 'hold': (None, (0, -.44, .85), (0, -.44, .95))}
    for s, k in (('l', 1), ('r', -1)):
        A, L, e = [V(*q[:3]) for q in ARM[s]], [V(*q[:3]) for q in LEG[s]], EYES[k] + V(0, .008, 0)
        b |= {f'arm_{s}_1': ('chest', A[0], A[2]), f'arm_{s}_2': (f'arm_{s}_1', A[2], A[4]), f'arm_{s}_3': (f'arm_{s}_2', A[4], A[5] + V(-.05 * k, -.03, .01)),
              f'leg_{s}_1': ('hips', L[0], L[2]), f'leg_{s}_2': (f'leg_{s}_1', L[2], L[4]), f'leg_{s}_3': (f'leg_{s}_2', L[4], V(L[4][0], -.18, .015)),
              f'eye_{s}': ('head', e, e + V(.017 * k, -.05, 0)), f'lid_{s}': ('head', e, e + V(0, 0, .06))}
    q = along(TAIL, np.linspace(0, 1, 7))[:, :3]
    for i in range(5):
        b[f'tail_{i + 1}'] = (f'tail_{i}' if i else 'hips', q[i], q[i + 1])
    for i in range(8):
        P = leaf_line(i, 12)[0]
        for k, (m, e) in enumerate(((0, 4), (4, 8), (8, 12)), 1):
            b[f'leaf_{i + 1}_{k}'] = (f'leaf_{i + 1}_{k - 1}' if k > 1 else 'head', P[m], P[e])
    return b


RIG = Two(bones())

# ---------------------------------------------------------------- paint
REDS = {1: ('#1e0412', '#3a0720', '#5c0b30', '#80123f', '#a51a55', '#c9296a', '#e24f86', '#f08cae', '#f9c4d4'),
        2: ('#3a0610', '#6a0c1e', '#9a1830', '#c42c44', '#e04c5e', '#f07482', '#f8a0a8', '#fcc8c8', '#ffe6e0'),
        3: ('#120616', '#241030', '#3a1a4c', '#54286a', '#703c88', '#9058a8', '#b27ec6', '#d0a8de', '#e8d0f0')}
SOIL = ('#1c100a', '#34200f', '#523619', '#755227', '#977039')
FLESHYS = {1: ('#5a0a2f', '#8d1449', '#c22464', '#ee4f8c', '#ff8db4', '#ffc4d6', '#ffe6ea'),
           2: ('#a81c3c', '#d8365a', '#f4708c', '#fff0ea', '#fff8f2', '#ffffff', '#ffffff'),
           3: ('#4a0c4c', '#7a1c78', '#a834a0', '#d45cc4', '#f090dc', '#fac0ec', '#fde6f6')}
GREENS = {1: ('#08200f', '#0f3a18', '#1b5a22', '#2f7f2c', '#53a838', '#8acb4c', '#c5ea7c'),
          2: ('#0c2410', '#16401a', '#286424', '#448c30', '#70b440', '#a4d458', '#d8f08c'),
          3: ('#0a2018', '#123a28', '#1e5a3a', '#348050', '#5aa86a', '#90cc8a', '#c8ecb4')}


STALKS = {1: ('#6b0d38', '#a3174e', '#e02a6e', '#ff5f97', '#ffa6c2'), 2: ('#7a1420', '#b82a34', '#f0585a', '#ff8c84', '#ffc4b8'), 3: ('#6a4408', '#b07a10', '#f0b41e', '#ffd650', '#fff0a0')}


def paint(fl, rays=42, look=1):
    from coat import Coat, noise, web
    RED, FLESHY, GREEN, STALK = REDS[look], FLESHYS[look], GREENS[look], STALKS[look]      # 2: white rings when you cut it. 3: yellow stalks
    c = Coat(fl, rays)
    P, z, s, t = c.p, c.z, c.s, c.t
    k = c.of('root')
    body = c.of('root', piece=0)
    a = np.arctan2(c.x, -c.y)
    blot = noise(P * (1, 1, 1.6), .20, 3)
    # Skin: dark where it was deepest in the ground, pale rings under the crown, short scars lying across.
    val = 2.7 + (blot - .5) * 2.0 + 1.2 * np.clip((z - .62) / .35, 0, 1) - 1.4 * np.clip((.55 - z) / .3, 0, 1) + (c.open - .6) * 2.2
    ring = np.sin(z * 62 + .8 * np.sin(2 * a))
    val = val + np.where(body & (z > .98), 1.0 * ring, 0)
    scar = noise(np.stack([a * 1.9, z * 17, 0 * z], -1), .5, 8)
    val = np.where(body & (scar > .80) & (z > .5), val + 2.0, val)
    limb_ = c.of('root', piece=(1, 2))
    val = np.where(limb_, 3.3 + (blot - .5) * 1.6 + (c.open - .6) * 2, val)
    leg = c.of('root', piece=(3, 4))
    val = np.where(leg, 3.3 + (blot - .5) * 1.5 + 2.4 * np.clip((.14 - z) / .12, 0, 1) + (c.open - .6) * 1.6, val)
    tail = c.of('root', piece=5)
    val = np.where(tail, 3.0 + 4.0 * np.clip((c.y - .30) / .6, 0, 1) + .8 * (np.sin(c.y * 70 + 3 * blot) > .5), val)
    c.lay(RED, val, k, .6)
    c.shine(np.clip(.15 + .055 * val, .15, .46), k)
    # Soil: where it would stay. On the shoulders, in the creases, on whatever dragged.
    dirt = noise(P, .085, 12) + .35 * noise(P, .03, 13)
    where = k & ~c.of('root', piece=6) & ((dirt + .9 * np.clip((z - .95) / .2, 0, 1) * (z < 1.12) - .7 * (c.open - .45) - .9 * (c.y < -.24) * (z > .7) > .94) | (leg & (dirt > .84) & (z < .3)) | (limb_ & (dirt > .98)))
    c.lay(SOIL, 1.4 + (noise(P, .025, 14) - .5) * 3.5 + c.open, where, .8)
    c.shine(.18, where)
    # ---- where the spade went: the rings
    q = c.of('root', piece=6)
    X = unit(np.cross((0, 0, 1), CUT_N))
    Y = np.cross(CUT_N, X)
    o = P - CUT_AT
    cx, cy = o @ X + .02, o @ Y - .015
    r = np.hypot(cx * (1 + .10 * np.sin(np.arctan2(cy, cx) * 2 + .6)), cy * 1.06) + (noise(P, .06, 5) - .5) * .012
    w = np.sin(r * math.tau / .058 - .9)
    c.lay(FLESHY, np.where(w > .25, 4.6 + (noise(P, .03, 6) - .5) * 1.2, np.where(w > -.35, 3.2, 2.0)), q, .5)
    c.lay(FLESHY, 5.6, q & (r < .018), .3)
    edge = np.abs(bulb(P)) < .007
    c.lay(FLESHY, 5.4, q & edge, .3)
    c.shine(.72, q)
    # ---- the face
    cheek = body & (c.y < -.22) & (np.hypot((np.abs(c.x) - .245) / .07, (z - .875) / .045) < 1)
    c.lay(RED, val + 1.1, cheek, .9)
    m = k & (limb(P.reshape(-1, 3), MOUTH, 8)[0].reshape(z.shape) < .010) & (c.y < -.3)
    c.flat('#2a0414', m).shine(.2, m)
    e = c.of('eye')
    d = np.hypot(c.s, c.t)
    side = c.note('which')
    pu = np.hypot(c.s + .10 * side, c.t + .02)
    c.lay(('#8d5a62', '#e6cfc2', '#fff4ea'), 1.7 - .9 * (d > .62) - .4 * (c.t > .3), e, .4)
    c.flat('#5c1f3c', e & (pu < .40)).flat('#1d0d1c', e & (pu < .30)).flat('#ffffff', e & (np.hypot(c.s + .10 * side - .10, c.t - .12) < .13))
    c.shine(.55, e)
    l = c.of('lid')
    c.lay(RED, 5.0 + (noise(P, .02, 4) - .5) * 1.2 - 1.6 * (np.hypot(c.s, c.t) > .90), l, .5)
    c.shine(.45, l)
    # ---- leaves: dark, blistered, with the light behind them
    st = c.of('stalk')
    c.lay(STALK, 1.7 + 1.5 * (np.abs((c.s * 6) % 1 - .5) < .22) - .8 * (1 - c.open), st, .4)
    c.shine(.46, st)
    f = c.of('leaf')
    u = np.abs(s)
    L, W = c.note('long', 1), c.note('wide', 1)
    # side veins run forwards from the midrib
    phase = (t * L - u * W * .33) / .072 + c.note('which') * .37 + (s > 0) * .5
    vein = np.abs((phase + .5) % 1 - .5) * .072
    puff = np.sin(np.clip(vein / .036, 0, 1) * math.pi / 2) * np.sin(np.clip(u, 0, 1) * math.pi) ** .5
    c.lay(GREEN, 2.3 + 1.9 * puff + (noise(P, .05, 3) - .5) * 1.4 + .8 * t - .9 * (1 - c.open) - .4 * (c.own(2) - .5), f, .5)
    c.lay(STALK[1:4], 1.2 - u, f & (vein < .0085 * (1.15 - u)) & (u < .82), .3)
    c.lay(STALK[1:4], 1.4, f & (u * W / 2 < .012 * (1.25 - t)), .3)
    c.lay(GREEN, 5.2, f & (u > .93), .5)
    c.clear(np.where((u < 1 - .10 * (np.sin(phase * math.tau) > .55)) & ~((np.hypot((s - .45) * W / 2, (t - .55) * L) < .020) & (c.note('which') == 1)) & ~((np.hypot((s + .5) * W / 2, (t - .35) * L) < .024) & (c.note('which') == 2)), 1, 0), f)
    c.shine(.44, f)
    # ---- hairs
    h = c.of('hair')
    own, mid = c.locks(h, .55)
    c.clear(np.where((mid > .35) & (c.color[..., 3] > .5), 1, 0), h)
    c.lay(RED, 4.2 + own * 1.4 + 1.6 * t, h, .4)
    c.shine(.42, h)
    return c


import beetroot_acts as acts  # noqa: E402

acts.RIG = RIG
ACTIONS = acts.ACTIONS

if __name__ == '__main__':
    import show
    show.main('beetroot', *sys.argv[1:])
