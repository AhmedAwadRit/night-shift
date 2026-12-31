"""Signal. (Not called signal.py: Python has one of its own.) A wireless mast that has stood up and gone
for a walk: three legs, a yoke for shoulders, two roof aerials for arms and an old orange portable for a
head. It holds one aerial behind its ear and listens. It speaks through the round speakers on both
sides of the set, never with a mouth, and the lead it drags behind it is plugged into nothing.

Everything is a rod or a box, every part on one bone, and what the set shows is nine little pictures
one behind the other: the one in front is the one you see."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, along, block, chain, dome, hose, mix, slab, soft, unit  # noqa: E402
from frost import Two  # noqa: E402

BODY, THIN = 0, 1
MATERIALS = ('emit', 'two_emit')
SLOTS = (('', False), ('', True))
STAND = {'still': {}}
LOOKS = (1, 2, 3)

# ---------------------------------------------------------------- where everything is
WAIST, YOKE, NECK = .68, 1.27, 1.37
FOOT = dict(m=V(0, -.290, .075), l=V(.285, .165, .075), r=V(-.285, .165, .075))
HIP = dict(m=V(0, -.150, WAIST), l=V(.135, .085, WAIST), r=V(-.135, .085, WAIST))
TOP = dict(m=V(0, -.070, NECK), l=V(.062, .040, NECK), r=V(-.062, .040, NECK))
KNEE = dict(m=V(0, -.310, .400), l=V(.290, .110, .395), r=V(-.290, .110, .395))
SPREAD = dict(m=V(.10, .06, .035), l=V(-.045, .100, 0), r=V(.045, .100, 0))     # from one rail of a leg to the other
ARM = dict(l=[V(.275, .01, YOKE), V(.440, .220, 1.055), V(.345, .345, 1.400)], r=[V(-.275, .01, YOKE), V(-.430, -.070, 1.000), V(-.255, -.390, .925)])
REACH = dict(l=V(.300, .345, 1.86), r=V(-.115, -.655, .905))                    # how far the aerial goes on after the hand
SET = V(0, -.01, 1.610)                                                         # the middle of the television
MASTTOP = V(.03, .335, 2.150)
CORD = [(.02, .10, .74), (.03, .22, .50), (.07, .33, .20), (.13, .45, .022), (.09, .62, .016), (.17, .80, .016), (.12, .97, .016)]
PICTURES = ('card', 'blink', 'glad', 'wide', 'snow', 'hiss', 'rain', 'glove', 'line')


def rod(fl, a, b, r, w, kind='strut', seg=5, **info):
    return hose(fl, [a, b], r, w, kind, seg, up=(.3, .2, 1) if abs(unit(V(*b) - V(*a))[2]) < .9 else (1, .3, 0), root=info.pop('root', False), tip=info.pop('tip', False), **info)


def leg(fl, s):
    """Two rails and a zigzag, a plate at the knee, a rubber foot."""
    h, k, f, o = HIP[s], KNEE[s], FOOT[s], SPREAD[s]
    up, low = f'leg_{s}_1', f'leg_{s}_2'
    h2, k2, f2 = h + o, k + o * .85, f + V(0, 0, .02) + o * .12
    for bone, A, B, C, D, n in ((up, h, k, h2, k2, 2), (low, k, f + V(0, 0, -.01), k2, f2, 2)):
        rod(fl, A, B, .0185, {bone: 1})
        rod(fl, C, D, .0165, {bone: 1})
        for i in range(n):
            rod(fl, mix(A, B, (i + .5) / n), mix(C, D, (i + .5) / n), .0105, {bone: 1}, seg=4)
            rod(fl, mix(A, B, i / n + .04), mix(C, D, (i + .5) / n), .0115, {bone: 1}, seg=4)
            rod(fl, mix(C, D, (i + .5) / n), mix(A, B, (i + 1) / n - .04), .0115, {bone: 1}, seg=4)
    side = unit(np.cross(o, k - h))
    rod(fl, k - o * .12, k2 + o * .12, .028, {low: 1}, 'plate', 6, root=True, tip=True)
    dome(fl, k + side * .016 * (1 if s != 'r' else -1), side * (1 if s != 'r' else -1), .040, {low: 1}, 'bolt', 2, 8, .5, cover=95)
    dome(fl, f + V(0, 0, -.072), (0, 0, 1), .078, {f'leg_{s}_3': 1}, 'pad', 3, 10, .85, cover=90)
    fl.add([f + V(math.cos(q) * .076, math.sin(q) * .076, -.070) for q in np.linspace(0, math.tau, 11)[:-1]], [tuple(range(9, -1, -1))], [(math.cos(q) * 9.7 + 10, math.sin(q) * 9.7 + 10) for q in np.linspace(0, math.tau, 11)[:-1]], {f'leg_{s}_3': 1}, 'sole', [(math.cos(q), math.sin(q)) for q in np.linspace(0, math.tau, 11)[:-1]], np.tile(V(0, 0, -1), (10, 1)))


COLUMN = chain(['hips', 'chest', 'neck'], [.74, 1.02, 1.36])


def mast(fl):
    c = lambda q: COLUMN(q[2])
    z = np.array([WAIST, .87, 1.055, 1.22, NECK])
    P = {s: np.array([mix(HIP[s], TOP[s], (q - WAIST) / (NECK - WAIST)) for q in z]) for s in 'mlr'}
    for s in 'mlr':
        hose(fl, P[s], .0195, lambda t: COLUMN(WAIST + t * (NECK - WAIST)), 'strut', 5, up=(1, .2, 0), tip=False)
    for a, b in ('ml', 'lr', 'rm'):
        for i in range(5):
            rod(fl, P[a][i], P[b][i], .013, c(P[a][i]), seg=4)
            dome(fl, P[a][i], unit(P[a][i] * (1, 1, 0)), .027, c(P[a][i]), 'strut', 3, 7, .8, cover=130)
            if i < 4 and not (i == 0 and (a, b) == ('l', 'r')):
                q, p = (P[a][i], P[b][i + 1]) if i % 2 else (P[b][i], P[a][i + 1])
                hose(fl, [q, mix(q, p, .5), p], .0118, lambda t, q=q, p=p: c(mix(q, p, t)), 'strut', 4, up=(.4, .5, .6), tip=False)
    # Shoulders.
    for y, zz in ((-.035, YOKE + .030), (.040, YOKE - .035)):
        rod(fl, V(-.285, y, zz), V(.285, y, zz), .0165, {'chest': 1}, root=True, tip=True)
    for i in range(6):
        x = -.27 + .09 * i
        rod(fl, V(x, -.035 if i % 2 else .04, YOKE + (.030 if i % 2 else -.035)), V(x + .09, .04 if i % 2 else -.035, YOKE + (-.035 if i % 2 else .030)), .0105, {'chest': 1}, seg=4)
    for k in (1, -1):
        rod(fl, V(.275 * k, -.055, YOKE), V(.275 * k, .06, YOKE), .036, {'chest': 1}, 'plate', 7, root=True, tip=True)
    # The pole that goes on behind the set.
    hose(fl, [(0, .045, 1.30), (0, .20, 1.355), (0, .335, 1.44), (0, .345, 1.62), (.005, .345, 1.88), MASTTOP], .017, {'chest': 1}, 'strut', 5, up=(1, 0, 0))
    # Batteries, four, and there are three of them.
    block(fl, V(0, -.005, .795), V(.225, .250, .215), {'hips': 1}, 'box')
    for i, (y, zz) in enumerate(((-.058, .845), (.050, .845), (-.058, .745), (.050, .745))):
        if i != 2:
            dome(fl, V(.108, y, zz), (1, 0, 0), .039, {'hips': 1}, 'cell', 2, 9, .55, cover=88)
    for i in range(3):
        dome(fl, V(-.05 + .05 * i, -.128, .86), (0, -1, 0), .017, {'hips': 1}, 'lamp', 2, 7, .8, cover=85, which=i)


def arm(fl, s):
    A, B, C = ARM[s]
    D = REACH[s]
    w = {k: {f'arm_{s}_{k}': 1} for k in (1, 2, 3)}
    rod(fl, A, B, .0185, w[1])
    o = V(0, 0, .055)
    rod(fl, A - o * .6, mix(A, B, .93) - o * .55, .012, w[1], seg=4)
    dome(fl, B, unit(V(1 if s == 'l' else -1, 0, 0)), .038, w[2], 'bolt', 3, 8, .9, cover=180)
    rod(fl, B, C, .0165, w[2])
    # the aerial: a boom, and rods that get shorter
    boom = [mix(B, C, .30), C, D]
    hose(fl, [C, D], .0145, w[3], 'boom', 5, up=(.4, 1, .2), tip=True)
    L = np.linalg.norm(C - B) * .7 + np.linalg.norm(D - C)
    across = unit(V(.42, .90, .05)) if s == 'l' else unit(V(.50, .10, .86))
    n = 7
    for i in range(n):
        q = i / (n - 1) * .97 + .015
        d = q * L
        first = np.linalg.norm(C - B) * .7
        p, b = (mix(boom[0], C, d / first), w[2]) if d < first else (mix(C, D, (d - first) / (L - first)), w[3])
        h = (.185 - .085 * q) * (1.18 if i == 0 else 1)
        rod(fl, p - across * h, p + across * h, .0105, b, 'rod', 4, root=True, tip=True, which=i)
        dome(fl, p, unit(np.cross(D - C, across)), .021, b, 'clip', 2, 6, .7, cover=150)


def television(fl):
    """Rings of rounded corners, front to back; the glass; what stands behind the glass."""
    w = {'head': 1}
    c = SET
    ring = []
    stations = [(-.235, .475, .355, .055), (-.250, .515, .395, .07), (-.235, .545, .425, .08), (-.10, .555, .435, .08), (.085, .545, .425, .08), (.110, .505, .385, .07), (.120, .400, .310, .05), (.230, .300, .230, .04), (.240, .255, .190, .03)]
    m = 5
    for y, W, H, r in stations:
        q = []
        for cx, cz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for k in range(m):
                a = math.radians(a0 + 90 * k / (m - 1))
                q.append(V(cx * (W / 2 - r) + r * math.cos(a), y, cz * (H / 2 - r) + r * math.sin(a)))
        ring.append(q + [q[0]])
    R = np.array(ring)
    S, N = R.shape[0], R.shape[1]
    per = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R[3], axis=0), axis=1))])
    run = np.concatenate([[0], np.cumsum([max(np.linalg.norm(R[i + 1] - R[i], axis=1).max(), .012) for i in range(S - 1)])])
    n = unit(np.cross(np.gradient(R, axis=0), np.gradient(R, axis=1)))
    n *= np.sign((n * (R * (1, 0, 1))).sum(-1, keepdims=True).sum())
    F = [(i * N + k, i * N + k + 1, (i + 1) * N + k + 1, (i + 1) * N + k) for i in range(S - 1) for k in range(N - 1)]
    q = R.reshape(-1, 3)
    f0 = F[N * 3]
    if np.cross(q[f0[1]] - q[f0[0]], q[f0[2]] - q[f0[0]]) @ n.reshape(-1, 3)[f0[0]] < 0:
        F = [f[::-1] for f in F]
    fl.add(q + c, F, [(per[k] * fl.k, run[i] * fl.k) for i in range(S) for k in range(N)], w, 'case', [(per[k], R[i, k, 1]) for i in range(S) for k in range(N)], n.reshape(-1, 3), long=per[-1])
    slab(fl, [c + V(-.24, -.236, -.18), c + V(.24, -.236, -.18), c + V(.24, -.236, .18), c + V(-.24, -.236, .18)], w, 'front')
    slab(fl, [c + V(.12, .240, -.09), c + V(-.12, .240, -.09), c + V(-.12, .240, .09), c + V(.12, .240, .09)], w, 'rear')
    # Pictures. The glass is nearer its left than its right, where the knobs are.
    X, Z = np.linspace(-1, 1, 7), np.linspace(-1, 1, 6)
    for i, name in enumerate(PICTURES):
        v = [c + V(.045 + x * .178, -.238 - .042 * (1 - .75 * x * x) * (1 - .75 * z * z) + (0 if i == 0 else .06), z * .148) for z in Z for x in X]
        nn = [unit(V(.50 * x, -1, .45 * z)) for z in Z for x in X]
        fc = [(a * 7 + b, a * 7 + b + 1, a * 7 + b + 8, a * 7 + b + 7) for a in range(5) for b in range(6)]
        fl.add(v, fc, [(x * .178 * fl.k, -z * .148 * fl.k) for z in Z for x in X], {f'pic_{name}': 1}, 'glass', [(x, z) for z in Z for x in X], nn, which=i)
    for z in (.095, .015):
        dome(fl, c + V(-.192, -.238, z), (0, -1, 0), .030, w, 'knob', 3, 9, .9, cover=95)
    # What it hears and speaks with: a round speaker on each side, and the handle that joins them.
    for s, k in (('l', 1), ('r', -1)):
        at = c + V(.262 * k, -.015, .0)
        rod(fl, at, at + V(.050 * k, 0, 0), .150, w, 'cup', 18, tip=False)
        dome(fl, at + V(.050 * k, 0, 0), (k, 0, 0), .150, {f'cup_{s}': 1}, 'speaker', 5, 18, .28, cover=90)
    a = np.radians(np.linspace(8, 172, 11))
    P = np.array([c + V(math.cos(q) * .325, -.015, .10 + math.sin(q) * .205) for q in a])
    hose(fl, P, .024, w, 'band', 6, flat=.8, up=(0, 1, 0), root=True)
    # Ears. One has had foil put on it.
    for s, tip in (('l', V(.300, -.060, .500)), ('r', V(-.310, .050, .520))):
        base = c + V(0, .085, .215)
        hose(fl, [base, mix(base, c + tip, .5), c + tip], [.013, .012, .010], {f'ear_{s}': 1}, 'ear', 5, root=True)
    dome(fl, c + V(0, .085, .205), (0, 0, 1), .050, w, 'bolt', 3, 9, .7, cover=95)
    g = fl.rng
    at = c + V(.290, -.055, .485)
    for i in range(3):
        dome(fl, at + V(*g.uniform(-.016, .016, 3)), unit(g.normal(size=3)), .048 * g.uniform(.8, 1.1), {'ear_l': 1}, 'foil', 3, 6, 1, cover=180, which=i)


def wires(fl):
    P = along([(*p, 0) for p in CORD], np.linspace(0, 1, 22))[:, :3]
    w = chain(['hips', *(f'cord_{i}' for i in range(1, 6))], [.02, .14, .34, .52, .70, .90])
    hose(fl, P, .0165, w, 'cord', 5, up=(1, .2, .1))
    e, d = V(*CORD[-1]), unit(V(*CORD[-1]) - V(*CORD[-2]))
    hose(fl, [e, e + d * .03 + V(0, 0, .012), e + d * .10 + V(0, 0, .014)], [.022, .044, .038], {'cord_5': 1}, 'plug', 7, up=(0, 0, 1), root=True)
    x = unit(np.cross(d, (0, 0, 1)))
    for k in (-1, 1):
        rod(fl, e + d * .10 + V(0, 0, .014) + x * .018 * k, e + d * .165 + V(0, 0, .014) + x * .018 * k, .0095, {'cord_5': 1}, 'pin', 4, tip=True)
    # From the batteries up to the set, with some to spare.
    for path, kind, names in (([(.10, .06, .89), (.215, .05, .93), (.235, .09, 1.10), (.150, .13, 1.27), (.09, .15, 1.45)], 'lead', 0), ([(-.10, -.02, .89), (-.20, -.10, .98), (-.17, -.12, 1.15), (-.10, -.09, 1.33), (-.08, -.05, 1.42)], 'lead', 1)):
        q = along([(*p, 0) for p in path], np.linspace(0, 1, 11))[:, :3]
        hose(fl, q, .0145, chain(['hips', 'chest', 'chest', 'head'], [.0, .45, .75, 1.0]), kind, 5, up=(.6, .5, .2), which=names)


def sky(fl):
    c = V(-.120, .330, 1.865)
    look = unit(V(-.55, -.25, .62))
    dome(fl, c + look * .02, look, .150, {'dish': 1}, 'dish', 4, 13, -.34, cover=88, mat=THIN)
    rod(fl, c, c + look * .13, .0105, {'dish': 1}, 'feed', 4)
    dome(fl, c + look * .13, look, .024, {'dish': 1}, 'tip', 3, 6, 1, cover=180)
    rod(fl, V(0, .345, 1.82), c, .0155, {'dish': 1}, seg=5)
    rod(fl, MASTTOP - V(0, 0, .045), MASTTOP + V(0, 0, .012), .040, {'chest': 1}, 'plate', 8, root=True, tip=True)
    dome(fl, MASTTOP + V(0, 0, .055), (0, 0, 1), .054, {'chest': 1}, 'beacon', 5, 9, 1.1, cover=150)
    dome(fl, MASTTOP + V(0, 0, .055), (0, 0, 1), .0600, {'beacon': 1}, 'lit', 5, 9, 1.1, cover=150)


def build(seed=4):
    fl = Flesh(128, seed)
    for s in 'mlr':
        leg(fl, s)
    mast(fl)
    for s in 'lr':
        arm(fl, s)
    television(fl)
    wires(fl)
    sky(fl)
    return fl


# ---------------------------------------------------------------- bones

def bones():
    c = SET
    b = {'hips': (None, (0, .01, WAIST), (0, .01, .90)), 'chest': ('hips', (0, .01, .90), (0, .01, YOKE)), 'neck': ('chest', (0, .01, YOKE), (0, .01, NECK)), 'head': ('neck', (0, .01, NECK), (0, .01, 1.80)),
         'hold': (None, (0, -.44, .85), (0, -.44, .95)), 'dish': ('chest', (0, .345, 1.84), (-.13, .33, 1.86)), 'beacon': ('chest', MASTTOP + V(0, 0, .055), MASTTOP + V(0, 0, .12)),
         'leg_m_1': ('hips', HIP['m'], KNEE['m']), 'leg_m_2': ('leg_m_1', KNEE['m'], FOOT['m']), 'leg_m_3': ('leg_m_2', FOOT['m'], FOOT['m'] + V(0, -.09, -.05))}
    for s, k in (('l', 1), ('r', -1)):
        b |= {f'leg_{s}_1': ('hips', HIP[s], KNEE[s]), f'leg_{s}_2': (f'leg_{s}_1', KNEE[s], FOOT[s]), f'leg_{s}_3': (f'leg_{s}_2', FOOT[s], FOOT[s] + V(0, -.09, -.05)),
              f'arm_{s}_1': ('chest', ARM[s][0], ARM[s][1]), f'arm_{s}_2': (f'arm_{s}_1', ARM[s][1], ARM[s][2]), f'arm_{s}_3': (f'arm_{s}_2', ARM[s][2], REACH[s]),
              f'cup_{s}': ('head', c + V(.312 * k, -.015, 0), c + V(.36 * k, -.015, 0)), f'ear_{s}': ('head', c + V(0, .085, .215), c + V(.2 * k, .1, .48))}
    for i, name in enumerate(PICTURES):
        b[f'pic_{name}'] = ('head', c + V(.045, -.238, 0), c + V(.045, -.30, 0))
    q = along([(*p, 0) for p in CORD], np.linspace(0, 1, 6))[:, :3]
    for i in range(5):
        b[f'cord_{i + 1}'] = (f'cord_{i}' if i else 'hips', q[i], q[i + 1])
    return b


RIG = Two(bones())

# ---------------------------------------------------------------- paint
REDS = {1: ('#2a0808', '#5c1210', '#9c2018', '#d93420', '#ff5a38', '#ff9a78'),
        2: ('#2c1c04', '#6a4806', '#b07c0a', '#f0b416', '#ffd640', '#ffee98'),
        3: ('#0a1838', '#14306e', '#1e50b0', '#2f78e8', '#64a4ff', '#a8d0ff')}
WHITES = {1: ('#38444c', '#6c7a82', '#a4b0b4', '#d4dad8', '#f6f6ee'),
          2: ('#0c1014', '#181e26', '#2a323c', '#46505a', '#6a747c'),
          3: ('#38444c', '#6c7a82', '#a4b0b4', '#d4dad8', '#f6f6ee')}
RUST = ('#2c1408', '#5a2a10', '#8a451a', '#b8682c')
STEEL = ('#1c2228', '#3a444c', '#66727a', '#98a4a8', '#cad2d2', '#f0f4f0')
ORANGES = {1: ('#3a1606', '#6e2c0a', '#a84812', '#d8681a', '#f28a2c', '#ffb25a', '#ffd896'),
           2: ('#04201c', '#0a3c34', '#126050', '#1c8a70', '#38b490', '#74d8b4', '#b8f2dc'),
           3: ('#2a1a30', '#4c3050', '#744a74', '#a06a9a', '#c890ba', '#e4b8d6', '#f8dcee')}
DARK = ('#0c1014', '#181e26', '#2a323c', '#46505a', '#6a747c')
BLUE = ('#0c2050', '#1a3f90', '#2f6cd0', '#6aa4f0')
CREAM = ('#6a5a34', '#a8925a', '#d8c68c', '#f6ebc0')


def paint(fl, rays=36, look=1):
    from coat import Coat, dice, noise
    RED, WHITE, ORANGE = REDS[look], WHITES[look], ORANGES[look]            # three companies, three liveries
    c = Coat(fl, rays)
    P, z, s, t = c.p, c.z, c.s, c.t
    # ---- the mast: red and white by height, and weather
    m = c.of('strut')
    band = np.floor((z + .035) / .176).astype(int) % 2 == 0
    v = 1.3 + 2.6 * (c.open - .35) + (noise(P, .05, 1) - .5) * 1.2
    c.lay(RED, v + .9, m & band, .5)
    c.lay(WHITE, v + 1.2, m & ~band, .5)
    c.shine(np.where(band, .62, .42), m)
    worn = m & (noise(P, .045, 2) + .5 * np.clip(.35 - z, 0, .35) > .90)
    c.lay(RUST, 1.4 + (noise(P, .02, 3) - .5) * 3, worn, .6).shine(.22, worn)
    q = c.of('plate', 'bolt', 'clip')
    c.lay(STEEL, 1.6 + 2.4 * c.open - 1.2 * (noise(P, .03, 4) > .7), q, .5).shine(.30, q)
    q = c.of('pad')
    c.lay(STEEL, 1.2 + 1.8 * c.open + 1.2 * (np.hypot(s, t) > .8), q, .4).shine(.35, q)
    q = c.of('sole')
    r = np.hypot(s, t)
    c.lay(STEEL, 1.0 + 1.8 * ((r * 4) % 1 > .5), q, .3).shine(.45, q)
    # ---- aerials
    q = c.of('boom')
    c.lay(STEEL, 2.2 + 1.8 * c.open, q, .5).shine(.40, q)
    q = c.of('rod')
    odd = c.note('which').astype(int) % 2 == 1
    c.lay(('#6a4c08', '#b98a10', '#f2c420', '#ffe870'), 1.0 + 1.5 * c.open + (np.abs(t - .5) > .44), q & odd, .4)
    c.lay(STEEL, 3.0 + 1.6 * c.open, q & ~odd, .4)
    c.shine(.46, q)
    # ---- batteries
    q = c.of('box')
    c.lay(STEEL, 1.0 + 1.6 * c.open + (noise(P, .06, 5) - .5), q, .5).shine(.28, q)
    left = c.of('box', face='left')
    well = left & (np.hypot(c.y + .058, z - .745) < .042)
    c.lay(DARK, 0, well, 0)
    rim = left & ~well & (np.minimum.reduce([np.hypot(c.y - a, z - b) for a in (-.058, .050) for b in (.845, .745)]) < .054)
    c.lay(DARK, 1, rim, 0)
    q = c.of('cell')
    r = np.hypot(s, t)
    c.lay(('#4a2c0c', '#94601a', '#d8a030', '#ffe08a'), 1.2 + 1.6 * (r < .38) + .8 * t, q, .3).shine(.60, q)
    for i, (dim, lit) in enumerate((('#1fae48', '#5cff8c'), ('#d89a10', '#ffe060'), ('#c82818', '#ff6a48'))):
        c.flat(lit, c.of('lamp', which=i)).shine(.95, c.of('lamp', which=i))
    # ---- the set
    q = c.of('case')
    y = c.y - SET[1]
    v = 2.6 + 1.6 * (c.open - .5) + (noise(P, .16, 6) - .5) * 1.0 + .7 * np.clip((z - SET[2]) / .2, -1, 1)
    c.lay(ORANGE, v, q, .5).shine(.36, q)
    seam = q & (np.abs(y + .175) < .006)
    c.lay(ORANGE, .6, seam, 0)
    back = q & (y > .105)
    slot = np.abs(c.x) < .12
    c.lay(('#1c0e06', '#38200e', '#5c3818', '#845628'), 1.4 + 1.2 * c.open - 1.6 * ((np.floor(y / .0156) % 2 == 0) & (y > .125) & (y < .225)), back, .4).shine(.30, back)
    chip = q & (noise(P, .03, 7) > .88) & (y < .1)
    c.lay(ORANGE, 5, chip, .4)
    q = c.of('rear')
    c.lay(('#1c0e06', '#38200e', '#5c3818'), .8 + (np.floor(z / .0156) % 2), q, .3).shine(.28, q)
    q = c.of('front')
    c.lay(DARK, 1.4 + .8 * c.open, q, .3).shine(.35, q)
    q &= (c.x < -.155) & (z < SET[2] - .03)
    c.lay(STEEL, 1 + 2 * (np.floor(z / .0156) % 2), q, 0).shine(.35, q)
    q = c.of('knob')
    c.lay(CREAM, 1.4 + 1.4 * c.open - 2 * ((np.abs(s) < .14) & (t > 0)), q, .3).shine(.35, q)
    # speakers: dark, a warm ring round them, cloth with holes, a dome in the middle
    q = c.of('cup')
    c.lay(DARK, 1.2 + 1.4 * c.open, q, .4).shine(.35, q)
    q = c.of('speaker')
    r = np.hypot(s, t)
    X, Y = c.place()
    c.lay(DARK, 2.6 + .8 * t, q, .3).shine(.45, q)
    c.lay(ORANGE, 4.0 + 1.2 * t, q & (r < .90) & (r > .68), .3).shine(.85, q & (r < .90) & (r > .68))
    net = q & (r <= .68)
    c.lay(DARK, .6 + 1.7 * ((X // 2 + Y // 2) % 2 == 0), net, 0).shine(.45, net)
    c.lay(ORANGE, 3.6 + 1.6 * t, q & (r < .24), .3).shine(.80, q & (r < .24))
    q = c.of('band')
    c.lay(DARK, 1.5 + 1.6 * c.open, q, .4).shine(.35, q)
    q = c.of('ear')
    c.lay(STEEL, 3.2 + 1.4 * c.open, q, .4).shine(.46, q)
    q = c.of('foil')
    c.lay(STEEL, 1.5 + 4.2 * dice(np.floor((np.arctan2(t, s) + math.pi) / math.tau * 6) + 7 * np.floor(np.hypot(s, t) * 3) + 31 * c.note('which'), 3), q, .3).shine(.50, q)
    # ---- wires
    q = c.of('cord')
    c.lay(CREAM, 1.2 + 1.6 * c.open, q, .4).shine(.42, q)
    q = c.of('plug')
    c.lay(CREAM, 1.6 + 1.6 * c.open - 1.4 * (noise(P, .03, 9) > .7), q, .4).shine(.46, q)
    c.lay(('#94601a', '#d8a030', '#ffe08a'), 1.6, c.of('pin'), .3).shine(.6, c.of('pin'))
    q = c.of('lead')
    c.lay(BLUE, 1.0 + 1.8 * c.open, q & (c.note('which') == 0), .4)
    c.lay(DARK, 1.5 + 1.6 * c.open, q & (c.note('which') == 1), .4)
    c.shine(.44, q)
    # ---- dish and beacon
    q = c.of('dish')
    r = np.hypot(s, t)
    c.lay(WHITE, 2.6 + 1.2 * c.open + (noise(P, .05, 5) - .5) - 1.4 * (np.abs(r - .55) < .05), q, .5).shine(.42, q)
    c.lay(RUST, 1.5, q & (noise(P, .04, 6) + .25 * r > .95), .5)
    c.lay(STEEL, 3, c.of('feed'), 0).shine(.4, c.of('feed'))
    c.flat('#ff3524', c.of('tip')).shine(.6, c.of('tip'))
    q = c.of('beacon')
    c.lay(RED, 1.2 + 1.2 * t, q, .4).shine(.5, q)
    q = c.of('lit')
    c.lay(('#ff3a22', '#ff7a50', '#ffd0a8'), 2.4 - 3 * np.hypot(s + .15, t - .15), q, .4).shine(1.0, q)
    # ---- the light of the set on whatever is before it
    f = SET + V(.045, -.26, 0)
    d = P - f
    far = np.sqrt((d ** 2).sum(-1))
    fall = np.clip(1 - far / .85, 0, 1) * np.clip(-d[..., 1] / (far + 1e-6) + .35, 0, 1)
    near = c.of('rod', 'boom', 'strut', 'plate', 'clip') & (fall > .12) & (c.open > .45)
    c.lum[near] = np.maximum(c.lum[near], (c.color[near, :3] * .4 + np.array([.55, .80, .90]) * .6) * (.95 * fall[near][:, None] ** .7))
    pictures(c)
    return c


def pictures(c):
    """What is on. s and t run from -1 to 1 over the glass, 46 by 38 pixels; in the game half of that."""
    from coat import dice
    g = c.of('glass')
    X, Y = np.floor((c.s + 1) * 11.5), np.floor((c.t + 1) * 9.5)              # one square is one of the game's own pixels
    s, t = (X + .5) / 11.5 - 1, (Y + .5) / 9.5 - 1
    on = lambda n: g & (c.note('which') == PICTURES.index(n))
    bars = ('#e8e8e8', '#e8e31b', '#19dfe6', '#1fd63a', '#e01fd2', '#e52020', '#1f2be8', '#101018')
    k = np.clip(((-s + 1) / 2 * 8).astype(int), 0, 7)                          # as we read it, from its right
    ink = '#0a0a10'
    for n in ('card', 'blink', 'glad', 'wide'):
        q = on(n)
        for i, b in enumerate(bars):
            c.flat(b, q & (k == i))
        low = q & (t < -.62)
        for i, b in enumerate(('#1f2be8', '#101018', '#e01fd2', '#101018', '#19dfe6', '#101018', '#e8e8e8', '#404048')):
            c.flat(b, low & (k == i))
        r = np.hypot(s * 1.18, t - .04)
        c.flat('#f4f4ea', q & (r < .80)).flat('#9aa4a8', q & (r < .80) & (r > .70))
        for e in (-.30, .30):
            x, y = np.abs(s - e), t - .10
            eye = {'card': (x < .14) & (np.abs(y) < .27), 'wide': (np.hypot(x * 1.1, y) < .30), 'blink': (x < .19) & (np.abs(y + .10) < .06), 'glad': (np.abs(np.hypot(x * 1.15, y + .12) - .24) < .075) & (y > -.12)}[n]
            c.flat(ink, q & eye)
            if n == 'card':                                                     # up since four: the lids are half down
                c.flat('#9aa4a8', q & (x < .19) & (y > .10) & (y < .30))
            if n in ('card', 'wide'):
                c.flat('#ffffff', q & (np.abs(s - e + .05) < .05) & (np.abs(t - (.24 if n == 'wide' else .13)) < .06))
    for n, seed in (('snow', 3), ('hiss', 8)):
        q = on(n)
        v = dice(X + 131 * Y, seed)
        c.lay(('#0c1014', '#4a565c', '#9aa8ac', '#f4faf6'), v * 3.9 - .4 + .8 * (np.abs(t - (.4 if n == 'snow' else -.3)) < .12), q, 0)
    q = on('rain')                                                              # the weather, for tonight: more of it
    c.flat('#123a86', q).flat('#1c56b4', q & (t < -.1))
    c.flat('#ffe45a', q & (np.hypot(s + .42, t - .55) < .22))
    cloud = np.minimum.reduce([np.hypot(s - a, (t - b) * .9) - r for a, b, r in ((-.28, .22, .26), (.05, .36, .32), (.36, .20, .25))])
    c.flat('#e8f0f4', q & (cloud < 0)).flat('#9ab4c8', q & (cloud < 0) & (t < .14))
    c.flat('#8fe0ff', q & (t < -.06) & (t > -.85) & ((X.astype(int) * 1 + (Y / 2).astype(int) * 2) % 5 == 0))
    q = on('glove')                                                             # lost property, at four
    c.flat('#e8dcb0', q).flat('#b8a878', q & (np.maximum(np.abs(s), np.abs(t)) > .86))
    hand = (np.abs(s) < .30) & (t < .16) & (t > -.52)
    for a, h in ((-.24, .46), (-.08, .62), (.10, .58), (.26, .42)):
        hand |= (np.abs(s - a) < .075) & (t >= .10) & (t < h)
    hand |= (np.abs(s - .42 - .2 * (t + .1)) < .10) & (np.abs(t + .06) < .20)
    c.flat('#a02040', q & hand).flat('#f0e0e0', q & (np.abs(s) < .30) & (t <= -.40) & (t > -.60))
    q = on('line')
    c.flat('#04070a', q).flat('#1c3a40', q & (np.abs(t) < .22)).flat('#e8fff8', q & (np.abs(t) < .07) & (np.abs(s) < .92))
    c.shine(.92, g)
    c.shine(.30, on('line') & (np.abs(t) >= .22))


import mast_acts as acts  # noqa: E402

acts.RIG = RIG
ACTIONS = acts.ACTIONS

if __name__ == '__main__':
    import show
    show.main('signal', *sys.argv[1:])
