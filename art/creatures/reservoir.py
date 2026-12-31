"""Reservoir. A body of water that got up and went to the shop, for somebody else: it stands with
its hands round its belly because that is where Alan lives.

How it is drawn: nothing here is see-through. Of every skin of water only the FAR side is there, seen
from within like the back of a bowl, so whatever swims in it is simply in front. Four skins, one
inside the other: where the water is thin only the outer ones show, bright; where it is thick the
inner ones cover them, dark. On the near side there is nothing but the light that sits on it."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
import motion as M  # noqa: E402
from flesh import Flesh, Tube, V, along, ball, blend, block, chain, clothe, dome, frames, hose, limb, mix, nets, skin, slab, soft, tuft, turned, unit  # noqa: E402

WATER, GLINT, SOLID, LEAF = 0, 1, 2, 3
MATERIALS = ('emit', 'cut_emit', 'wet_emit', 'cut_two_emit')
SLOTS = (('', False), ('', False), ('wet', False), ('', True))
STAND = {'still': {}}
LOOKS = (1, 2, 3)

# ---------------------------------------------------------------- the water

# x, y, z, half width, half depth. The head is bent over the belly.
TRUNK = np.array([(0, .02, -.02, .235, .225), (0, .02, .10, .232, .222), (0, .02, .26, .205, .198), (0, .025, .44, .190, .186), (0, .02, .62, .202, .204), (0, -.02, .80, .244, .252), (0, -.055, .96, .274, .286),
                  (0, -.045, 1.10, .274, .280), (0, -.018, 1.22, .256, .222), (0, .012, 1.32, .205, .165), (0, .005, 1.40, .112, .118), (0, -.035, 1.47, .105, .112), (0, -.085, 1.555, .142, .156), (0, -.115, 1.65, .164, .178), (0, -.120, 1.73, .150, .164), (0, -.120, 1.80, .11, .12)])
TOP = 1.765
# The left one in the small of its back, the right one over the belly: as anybody stands who carries somebody.
ARM = dict(l=[(.140, .005, 1.275, .080), (.264, .045, 1.222, .076), (.368, .140, 1.060, .066), (.350, .272, .905, .057), (.235, .350, .820, .050), (.130, .360, .800, .047), (.055, .350, .812, .034)],      # clear of the back here; the poses lay it on
           r=[(-.140, .005, 1.275, .080), (-.255, .012, 1.215, .076), (-.355, -.005, 1.095, .066), (-.372, -.135, .985, .060), (-.280, -.310, 1.020, .054), (-.160, -.412, 1.100, .050), (-.075, -.432, 1.145, .034)])
HEM = 8


def _rows(z):
    i = np.interp(z, TRUNK[:, 2], np.arange(len(TRUNK)) / (len(TRUNK) - 1))
    return along(TRUNK, np.ravel(i)).reshape(*np.shape(z), 5)


def _angle(p):
    """Degrees round it: 0 in front, 90 on its left."""
    r = _rows(np.clip(p[..., 2], -.02, 1.8))
    return np.degrees(np.arctan2(p[..., 0] - r[..., 0], -(p[..., 1] - r[..., 1])))


def trunk(p):
    z = np.clip(p[..., 2], -.02, 1.80)
    r = _rows(z)
    x, y = p[..., 0] - r[..., 0], p[..., 1] - r[..., 1]
    a = np.arctan2(x, -y)
    low = np.clip((.86 - z) / .8, 0, 1)
    # Water comes down in ropes, not in a tube.
    fold = 1 + low ** .8 * (.085 * np.cos(5 * a + 1.3 + 2.2 * z) + .055 * np.cos(3 * a - .8 - 1.5 * z)) + .012 * np.cos(4 * a + 9 * z)
    d = (np.sqrt((x / r[..., 3]) ** 2 + (y / r[..., 4]) ** 2) / fold - 1) * np.minimum(r[..., 3], r[..., 4]) * .9
    return np.maximum(d, p[..., 2] - TOP)


def pool(p):
    """What it stands in: no thicker than two fingers, and never round."""
    a = np.arctan2(p[..., 0], -p[..., 1])
    r = np.hypot(p[..., 0] / 1.04, p[..., 1] - .01)
    edge = .435 * (1 + .075 * np.cos(2 * a + .5) + .06 * np.cos(3 * a - 1.0) + .035 * np.cos(7 * a + .4))
    q = np.maximum(r - edge + .03, 0)
    return np.hypot(q, p[..., 2] - .004) - .030


def arms(p):
    return [limb(p, ARM[s]) for s in 'lr']


def water(p):
    d = blend(trunk(p), pool(p), .085)
    for a, t in arms(p):
        d = blend(d, a, np.where(t < .4, .11 * (1 - t / .4) + .004, .004))
    return np.maximum(d, -p[..., 2])


def _round(s, p):
    """Where on an arm: how far along and which way round."""
    q = along(ARM[s], np.linspace(0, 1, 24))
    _, S, U = frames(q[:, :3])
    _, t = limb(p, ARM[s])
    at = lambda a: np.stack([np.interp(t, np.linspace(0, 1, 24), a[:, k]) for k in range(3)], -1)
    o = p - at(q)
    return t, np.arctan2((o * at(U)).sum(-1), (o * at(S)).sum(-1))


def chart(p, who=None):
    """Pieces: 0 the trunk, 1 and 2 the arms, 3 the pool lying flat, 4 the top of the head."""
    if who is None:
        t, (l, _), (r, _) = trunk(p), *arms(p)
        who = np.where((l < t) & (l < r), 1, np.where(r < t, 2, np.where(p[..., 2] > TOP - .02, 4, np.where((pool(p) < t - .01) & (p[..., 2] < .06), 3, 0))))
    u, h, around = np.zeros(len(p)), np.zeros(len(p)), np.zeros(len(p))
    m = who == 0
    u[m], h[m], around[m] = np.radians(_angle(p[m])) * .26, -p[m, 2], math.tau * .26
    for k, s in ((1, 'l'), (2, 'r')):
        m = who == k
        if m.any():
            t, a = _round(s, p[m])
            u[m], h[m], around[m] = a * .062, t * .78, math.tau * .062
    m = who > 2
    u[m], h[m] = p[m, 0], p[m, 1]
    return who, u, h, around


RINGS = chain([f'w_{i}' for i in range(1, 8)], [.14, .42, .70, .98, 1.24, 1.42, 1.58])


def weight(ps):
    (l, tl), (r, tr) = arms(ps)
    return [_weight(p, 'l', a, t) if a < b else _weight(p, 'r', b, u) for p, a, t, b, u in zip(ps.tolist(), l.tolist(), tl.tolist(), r.tolist(), tr.tolist())]


def _weight(p, s, a, t):
    """Rings that swell up the body, a hem that spreads over the floor, arms that are led by the shoulder."""
    x, y, z = p
    arm = float(soft((t - .10) / .22)) if a < .055 else 0.0
    out = {}
    if arm > 0:
        for b, w in chain(['w_5', f'arm_{s}_1', f'arm_{s}_2', f'arm_{s}_3'], [.12, .30, .66, .9])(t).items():
            out[b] = out.get(b, 0) + w * arm
    if arm < 1:
        far = float(soft((math.hypot(x, y - .02) - .22) / .13) * (1 - soft((z - .10) / .16)))
        for b, w in RINGS(z).items():
            out[b] = out.get(b, 0) + w * (1 - far) * (1 - arm)
        if far > 0:
            k = (math.degrees(math.atan2(x, -y)) % 360) / 360 * HEM
            i, f = int(k) % HEM, float(soft(k % 1))
            for b, w in ((f'hem_{i + 1}', 1 - f), (f'hem_{(i + 1) % HEM + 1}', f)):
                out[b] = out.get(b, 0) + w * far * (1 - arm)
    return out


# Light on the near side: (degrees round, height) to (degrees, height), half width there and there.
STREAKS = [(108, 1.28, 118, 1.17, .013, .020), (123, .93, 119, .62, .021, .014), (42, 1.24, 36, 1.12, .013, .017), (40, .60, 40, .26, .013, .016),
           (-32, 1.22, -38, .90, .013, .017), (-102, 1.24, -108, .90, .013, .017), (-168, 1.20, -170, .76, .013, .016), (-104, .60, -100, .22, .013, .016),
           (58, 1.70, 86, 1.59, .020, .030), (-40, 1.69, -50, 1.59, .016, .020), (170, 1.68, 170, 1.57, .014, .018)]


def glint(p):
    """How far inside a patch of light each point is; below 0 is none."""
    best = np.full(p.shape[:-1], -1.)
    a, z = _angle(p), p[..., 2]
    r = np.hypot(p[..., 0], p[..., 1])
    rad = _rows(np.clip(z, 0, 1.8))[..., 3]
    for a0, z0, a1, z1, w0, w1 in STREAKS:
        u = ((a - a0 + 180) % 360 - 180) * np.pi / 180 * rad
        du, dz = np.radians(a1 - a0) * rad, z1 - z0
        t = np.clip((u * du + (z - z0) * dz) / (du * du + dz * dz), 0, 1)
        d = np.hypot(u - t * du, z - z0 - t * dz)
        best = np.maximum(best, w0 + (w1 - w0) * t - d + .002 * np.sin(z * 31 + a0))
    (l, tl), (q, tq) = arms(p)
    onto = np.minimum(l, q)
    best = np.where(onto < trunk(p), -1, best)
    for s, d, t in (('l', l, tl), ('r', q, tq)):
        m = (d < .02) & (d < trunk(p))
        if m.any():
            _, b = _round(s, p[m])
            top = np.abs((b - 1.9 + np.pi) % math.tau - np.pi) * .06
            best[m] = np.where((t[m] > .22) & (t[m] < .84) & (np.abs(t[m] - .56) > .03), .015 - .008 * np.abs(t[m] - .5) - top, -1)
    return np.where((p[..., 2] < .06) & (r > .30), -1, best)


def skins(fl):
    lo, hi = (-.60, -.60, -.029), (.60, .60, 1.86)      # one row of points runs through the middle of the pool
    trunk_only = lambda p: blend(trunk(p), pool(p), .085)
    # 1: the edge, where there is almost no water. 2: a finger of it. 3: an arm of it. 4: deep.
    for n, field, level, cell, d in ((1, water, 0, .046, 24), (2, water, -.017, .046, 24), (3, trunk_only, -.038, .046, 128), (4, trunk, -.098, .050, 128)):
        v, w, f = nets(field, lo, hi, cell, level)
        body_ = lambda m: chart(m)[0] != 3
        clothe(fl, v, w, f, chart, weight, 'water', inside=True, mat=WATER, density=d, depth=n, keep=body_)
        if n == 1:
            clothe(fl, v, w, f, chart, weight, 'pool', inside=True, mat=GLINT, keep=lambda m: ~body_(m))
    v, w, f = nets(water, (-.60, -.60, -.023), hi, .040, .003)
    near = np.array([(0, 0, 0)] + [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * .016
    clothe(fl, v, w, f, chart, weight, 'glint', mat=GLINT, keep=lambda m: np.max([glint(m + o) for o in near], 0) > -.004)


# ---------------------------------------------------------------- what lives in it

def koi(fl):
    """Alan. Nose towards -Y at rest, laid along the line his bones follow on their way round."""
    L, y0 = .47, -.225
    row = lambda s, x, z, up=0: (0, y0 + s * L, 1.0 + up, x, z)
    T = Tube([row(0, .012, .014, -.006), row(.03, .026, .028, -.004), row(.09, .042, .046), row(.17, .053, .062, .002), row(.27, .058, .071, .004), row(.38, .055, .070, .004), row(.50, .044, .057, .002), row(.61, .030, .041), row(.70, .018, .028), row(.75, .012, .026)])
    w = chain([f'alan_{i}' for i in range(1, 7)], [.10, .30, .50, .68, .84, .98])
    skin(fl, T, np.linspace(0, 1, 17), w, 'koi', 10, SOLID)
    for s in (1, -1):
        a = T.at(.20, 66 * s)
        dome(fl, V(.036 * s, y0 + .095 * L, 1.012), (s, -.35, .25), .0165, {'alan_1': 1}, 'koi_eye', 3, 8, .7, cover=95, mat=SOLID)
        # breast fins: they do the talking
        hook = V(.044 * s, y0 + .235 * L, .972)
        tuft(fl, hook, (s, .1, -.5), (s * .75, .62, -.38), .135, .105, {f'fin_{"l" if s > 0 else "r"}': 1}, 'fin', lift=.0, drop=.18, big=True, smooth=0, mat=LEAF, name='breast')
        tuft(fl, V(.028 * s, y0 + .43 * L, .942), (s, 0, -1), (s * .35, .75, -.5), .075, .06, {'alan_3': 1}, 'fin', lift=0, drop=.1, big=False, smooth=0, mat=LEAF, name='belly')
        # whiskers
        hose(fl, [V(.020 * s, y0 + .012, .985), V(.034 * s, y0 - .004, .970), V(.040 * s, y0 + .008, .952)], [.0045, .0035, 0], {'alan_1': 1}, 'whisker', 3, mat=SOLID, tip=False)
    def sail(q, k, name, w):
        q = np.array(q, float)
        n = len(q) // 2
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q[:n], axis=0), axis=1))])
        h = np.linalg.norm(q[n:] - q[:n], axis=1)
        st = [(i / (n - 1) * 2 - 1, 0) for i in range(n)] + [(i / (n - 1) * 2 - 1, 1) for i in range(n)]
        px = [(d[i] * fl.k, 0) for i in range(n)] + [(d[i] * fl.k, h[i] * fl.k) for i in range(n)]
        fl.add(q, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], px, w, 'fin', st, np.tile(V(1, 0, 0), (2 * n, 1)), LEAF, name=name)
    s = lambda q, z: (0, y0 + q * L, 1.0 + z)
    along_ = lambda p: w(np.clip((p[1] - y0) / L / .75, 0, 1))
    sail([s(.27, .070), s(.36, .070), s(.45, .062), s(.54, .052), s(.60, .042), s(.36, .128), s(.44, .124), s(.52, .104), s(.60, .082), s(.66, .062)], 0, 'back', along_)
    # tail: two lobes, on the last two bones
    tail = lambda p: chain(['alan_5', 'alan_6'], [.74, .92])((p[1] - y0) / L)
    sail([s(.735, .006), s(.735, .026), s(.985, .010), s(1.05, .098)][0:4], 0, 'tail', tail)
    sail([s(.735, -.026), s(.735, .006), s(1.03, -.090), s(.985, .010)], 0, 'tail', tail)


def lily(fl):
    """Rooted at the bottom, open at the top: its stalk is the nearest thing to a spine there is in here."""
    spine = chain([f'w_{i}' for i in range(1, 8)], [.06, .22, .39, .56, .72, .84, .95])
    P = along([(.03, .05, .02), (.05, .075, .30), (.02, .09, .62), (-.01, .075, .95), (.015, .065, 1.22), (.0, .02, 1.42), (-.01, -.075, 1.60), (.005, -.110, 1.752)], np.linspace(0, 1, 18))
    hose(fl, P, np.linspace(.013, .010, 18), spine, 'stalk', 5, mat=SOLID)
    P = along([(-.02, .06, .02), (-.055, .09, .34), (-.03, .11, .70), (.04, .09, 1.02), (.05, .05, 1.28), (.045, .005, 1.45), (.085, -.06, 1.62), (.125, -.09, 1.76)], np.linspace(0, 1, 16))
    hose(fl, P, np.linspace(.010, .008, 16), spine, 'stalk', 4, mat=SOLID)
    # The leaf lies on top of the head as it would on any pond. The slit is towards its left ear.
    at, r, k = V(-.030, -.105, TOP + .012), .270, 22
    ring = [0, .22, .5, .78, .94, 1]
    v, n, st = [], [], []
    for i, q in enumerate(ring):
        for j in range(k + 1):
            a = math.radians(70 + 20 * (q > 0) + (360 - 40 * (q > 0)) * j / k) if q else math.radians(90)
            wob = 1 + .025 * math.sin(3 * a) if q == 1 else 1
            z = .010 * q * q + (.022 if q == 1 else .004 if q > .9 else 0) - .018 * math.sin(a * 2 + 1) * q ** 2 - .010 * (1 - q)
            v.append(at + V(math.sin(a) * r * q * wob, -math.cos(a) * r * q * wob, z))
            n.append(unit(V(-math.sin(a) * .2 * q, math.cos(a) * .2 * q, 1)))
            st.append((math.sin(a) * q, -math.cos(a) * q))
    f = [(i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j) for i in range(len(ring) - 1) for j in range(k)]
    f = [q[:1] + q[2:] if i < k else q for i, q in enumerate(f)]
    px = np.array(st) * r * fl.k
    v, n = np.array(v), np.array(n)
    up = np.cross(v[f[k + 1][1]] - v[f[k + 1][0]], v[f[k + 1][2]] - v[f[k + 1][0]])[2] > 0
    fl.add(v, f if up else [q[::-1] for q in f], px, {'pad': 1}, 'pad', st, n, SOLID, face='sky')
    fl.add(v - V(0, 0, .006), [q[::-1] for q in f] if up else f, px, {'pad': 1}, 'pad', st, -n, SOLID, face='water')
    # The flower, on its left, half open: it is night.
    o = V(.196, -.125, TOP + .006)
    for i in range(15):
        ringn = 0 if i < 7 else 1 if i < 12 else 2
        a = math.radians(i * (360 / (7, 5, 3)[ringn]) + 17 * ringn)
        d = V(math.cos(a), math.sin(a), 0)
        flow = unit(d * (1.0, .80, .45)[ringn] + V(.45, -.10, (.10, .55, 1.0)[ringn]))
        tuft(fl, o + d * (.022, .015, .008)[ringn], unit(V(0, 0, 1) - d * .4), flow, (.135, .115, .090)[ringn], (.060, .054, .044)[ringn], {'bloom': 1}, 'petal', lift=0, drop=-.22, big=False, smooth=0, mat=LEAF, ring=ringn)
    dome(fl, o + V(.018, -.004, .020), (.45, -.1, 1), .024, {'bloom': 1}, 'heart', 2, 7, 1.1, cover=100, mat=SOLID)
    # A young leaf that has not found the top yet, rolled up, in its left shoulder.
    P = along([(-.05, .05, .02), (.02, .12, .40), (.09, .10, .80), (.13, .06, 1.08), (.165, .02, 1.20)], np.linspace(0, 1, 13))
    hose(fl, P, np.linspace(.009, .007, 13), chain([f'w_{i}' for i in range(1, 6)], [.06, .32, .56, .78, .97]), 'stalk', 4, mat=SOLID)
    hose(fl, [P[-1], P[-1] + V(.012, -.010, .035), P[-1] + V(.018, -.022, .085)], [.010, .020, 0], {'w_5': 1}, 'bud', 5, mat=SOLID, tip=False)


WEEDS = [((.125, -.075), .56, .046), ((-.120, .030), .72, .042), ((.060, .145), .46, .040)]


def weeds(fl):
    for i, ((x, y), h, w) in enumerate(WEEDS, 1):
        P = along([(x, y, .015), (x * 1.0 + .012, y - .010, h * .3), (x * .85 - .010, y * .9 + .012, h * .65), (x * .9 + .014, y * .8, h)], np.linspace(0, 1, 9))
        turn_ = np.linspace(0, 150, 9) + 70 * i
        S = np.stack([np.cos(np.radians(turn_)), np.sin(np.radians(turn_)), 0 * turn_], 1)
        W = w / 2 * np.array([.55, .85, 1, 1, .95, .85, .7, .45, .1])[:, None]
        v = np.concatenate([P - S * W, P + S * W])
        t = np.linspace(0, 1, 9)
        st = [(-1, q) for q in t] + [(1, q) for q in t]
        px = [(0, -q * h * fl.k) for q in t] + [(w * fl.k, -q * h * fl.k) for q in t]
        N = np.tile(np.cross(S, (0, 0, 1)), (2, 1))
        fl.add(v, [(k, k + 1, 10 + k, 9 + k) for k in range(8)], px, lambda p, i=i, h=h: chain([f'weed_{i}_1', f'weed_{i}_2', f'weed_{i}_3'], [.15, .5, .85])(p[2] / h), 'weed', st, N, LEAF, which=i)


def village(fl):
    """They let the valley fill. The church is still there, and somebody has left a light on."""
    w, first = {'town': 1}, len(fl.v)
    def house(at, size, high, turn, kind='house', **info):
        x, y, z = size
        block(fl, V(*at) + V(0, 0, z / 2), size, w, kind, turn, LEAF, 'top', **info)
        R = turned(np.eye(3), (0, 0, 1), turn).T
        o = V(*at) + V(0, 0, z)
        e = .008
        a, b, c, d = (V(sx * (x / 2 + e), sy * (y / 2 + e), -e) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)))
        r0, r1 = V(0, -y / 2 - e, high), V(0, y / 2 + e, high)
        for q in ((b, c, r1, r0), (d, a, r0, r1)):
            slab(fl, np.array(q) @ R.T + o, w, 'roof', LEAF)
        for t3 in ((a, b, r0), (c, d, r1)):
            q = np.array(t3) @ R.T + o
            fl.add(q, [(0, 1, 2)], [(0, high * fl.k), (x * fl.k, high * fl.k), (x / 2 * fl.k, 0)], w, 'roof', [(-1, -1), (1, -1), (0, 1)], None, LEAF)
    # The church, up to its porch in mud, and the one house that kept close to it.
    block(fl, (.040, .000, .215), (.092, .092, .250), w, 'tower', 12, LEAF, 'top')
    R = turned(np.eye(3), (0, 0, 1), 12).T
    o = V(.040, .000, .340)
    base = [V(x, y, 0) @ R.T + o for x, y in ((-.058, -.058), (.058, -.058), (.058, .058), (-.058, .058))]
    for i in range(4):
        q = np.array([base[i], base[(i + 1) % 4], o + V(0, 0, .270)])
        fl.add(q, [(0, 1, 2)], [(0, .27 * fl.k), (.116 * fl.k, .27 * fl.k), (.058 * fl.k, 0)], w, 'spire', [(-1, -1), (1, -1), (0, 1)], None, LEAF)
    house((-.030, .085, .090), (.088, .120, .105), .085, 62)
    house((-.060, -.095, .090), (.082, .090, .070), .070, -20)
    for i in range(first, len(fl.v)):       # black must stay black, and what faces us shines
        fl.n[i] = V(0, 0, 1)


def bubbles(fl):
    for i in range(1, 7):
        r = (.017, .011, .021, .013, .018, .010)[i - 1]
        for s in (1, -1):
            dome(fl, BUB[i - 1], (0, 0, s), r, {f'bub_{i}': 1}, 'bubble', 2, 6, 1.0, up=(0, 1, 0), cover=90, mat=SOLID)
    for i in range(1, 4):
        at = V(*DRIP[i - 1])
        hose(fl, [at + V(0, 0, .034), at + V(0, 0, .010), at - V(0, 0, .006), at - V(0, 0, .018)], [0, .010, .013, .006], {f'drip_{i}': 1}, 'drip', 5, mat=SOLID)


BUB = [(.06, -.05, .5), (-.05, .02, .7), (.02, -.09, .9), (-.08, -.04, 1.1), (.07, .02, 1.3), (.0, -.06, 1.5)]
DRIP = [(.372, .170, .95), (-.365, -.12, .86), (-.10, -.42, 1.02)]


def build(seed=4):
    fl = Flesh(128, seed)
    skins(fl)
    koi(fl)
    lily(fl)
    weeds(fl)
    village(fl)
    bubbles(fl)
    return fl


# ---------------------------------------------------------------- bones

def bones():
    b = {'hips': (None, (0, .01, .70), (0, .005, .94)), 'chest': ('hips', (0, -.01, .98), (0, 0, 1.24)), 'neck': ('chest', (0, .01, 1.36), (0, -.02, 1.46)), 'head': ('neck', (0, -.03, 1.47), (0, -.11, 1.74)),
         'pad': ('head', (0, -.11, 1.77), (0, -.11, 1.87)), 'bloom': ('head', (.19, -.12, 1.765), (.19, -.12, 1.865)),
         'skirt_1': ('hips', (0, .02, .64), (0, .025, .36)), 'skirt_2': ('skirt_1', (0, .025, .36), (0, .02, .08)),
         'pool': (None, (0, .01, 0), (0, .01, .1)), 'town': ('pool', (0, 0, .02), (0, 0, .12)), 'hold': (None, (0, -.44, .85), (0, -.44, .95)), 'fish': ('head', (0, -.05, 1.0), (0, .05, 1.0)),
         'arm_l_1': ('chest', (.16, .005, 1.27), (.372, .155, 1.045)), 'arm_l_2': ('arm_l_1', (.372, .155, 1.045), (.235, .350, .820)), 'arm_l_3': ('arm_l_2', (.235, .350, .820), (.055, .350, .812)),
         'arm_r_1': ('chest', (-.16, .005, 1.27), (-.355, -.005, 1.095)), 'arm_r_2': ('arm_r_1', (-.355, -.005, 1.095), (-.280, -.310, 1.020)), 'arm_r_3': ('arm_r_2', (-.280, -.310, 1.020), (-.075, -.425, 1.145))}
    for i, (p, z, y) in enumerate((('pool', .14, .02), ('skirt_1', .42, .025), ('hips', .70, .005), ('chest', .98, -.05), ('chest', 1.24, -.01), ('neck', 1.42, -.01), ('head', 1.58, -.10)), 1):
        b[f'w_{i}'] = (p, (0, y, z), (0, y, z + .1))
    for i in range(HEM):
        a = math.tau * i / HEM
        b[f'hem_{i + 1}'] = ('pool', (math.sin(a) * .34, .01 - math.cos(a) * .34, .01), (math.sin(a) * .34, .01 - math.cos(a) * .34, .11))
    for i in range(6):
        y = -.225 + .47 * (.10, .27, .43, .58, .73, .88)[i]
        b[f'alan_{i + 1}'] = ('fish', (0, y, 1.0), (0, y + .08, 1.0))
    b['fin_l'] = ('alan_2', (.044, -.122, .972), (.12, -.05, .94))
    b['fin_r'] = ('alan_2', (-.044, -.122, .972), (-.12, -.05, .94))
    for i, ((x, y), h, _) in enumerate(WEEDS, 1):
        for k in range(3):
            b[f'weed_{i}_{k + 1}'] = ('pool' if not k else f'weed_{i}_{k}', (x, y, .015 + h * k / 3), (x, y, .015 + h * (k + 1) / 3))
    for i, p in enumerate(BUB, 1):
        b[f'bub_{i}'] = ('hips', p, tuple(V(*p) + V(0, 0, .05)))
    for i, p in enumerate(DRIP, 1):
        b[f'drip_{i}'] = (None, p, tuple(V(*p) + V(0, 0, .05)))
    return b


class Two(M.Rig):
    """Left and right are not alike here, so nothing is copied over."""

    def __init__(self, bones):
        import flesh
        keep, M.other = M.other, lambda n: n
        try:
            super().__init__(bones)
        finally:
            M.other = keep


RIG = Two(bones())
SCALE = 128

# ---------------------------------------------------------------- paint

DEEP = ('#070b22', '#091532', '#0b2247', '#0d325b', '#10466f', '#165e85', '#207a98', '#3599a9', '#57b9b9', '#86d6cb', '#bff1e2', '#eafff7')
FISH = ('#8d6a72', '#c79f97', '#ecd2bd', '#fff1de', '#fffaf0')
FIRE = ('#6d1408', '#a82a0a', '#e04a0e', '#ff6f1f', '#ff9a4a', '#ffc48a')
MOSS = ('#0b1c1c', '#12302a', '#1d4a34', '#33703c', '#5a9a45', '#93c35c')
UNDER = ('#1d3a1e', '#2f5a26', '#4c8330', '#78ad3c', '#a9cf55', '#d9ec8c')      # a leaf with the light behind it
VEIN = ('#5a1626', '#8c2a3c', '#c2504e')
PINK = ('#7e2a5a', '#b84a80', '#e67aa8', '#ffa9cb', '#ffd3e4', '#fff3f7')
STONE = ('#02030a', '#050815', '#08101f', '#10202f', '#1a3444')


def paint(fl, rays=0, look=1):
    from coat import Coat, noise, web
    c = Coat(fl, 0)
    P, z = c.p, c.z
    # ---- water
    deep = c.of('water')
    level = c.note('depth')
    blot = noise(P * (1, 1, .55), .19, 3)
    # Light falls in at the top of the head and does not get far.
    fall = 2.4 + 6.4 * np.clip((z - .75) / 1.0, 0, 1) ** 1.2 + 5.0 * soft((.80 - z) / .30)
    val = np.select([level == 1, level == 2, level == 3], [fall * .45 + 6.2, fall * .62 + 3.2, fall * .86 + .8 + (blot - .5) * 1.4], fall * .80 - .9 + (blot - .5) * 1.8)
    line = web(P + (noise(P, .3, 5) - .5)[..., None] * .10, .17, 2)
    lit = np.clip((z - .72) / .5, 0, 1)
    inner = level >= 3
    val = val + np.where(inner & (line < .012 + .006 * lit), .8 + 1.2 * lit, 0) * (lit > 0)
    # shafts of it, slanting through the chest
    ang = np.arctan2(P[..., 0], -P[..., 1])
    ray = np.sin(ang * 5 + z * 2.0) + .6 * np.sin(ang * 9 - z * 1.3 + 1)
    val = val + np.where(inner & (ray > .75), 1.0, 0) * np.clip((z - .35) / .7, 0, 1) * np.clip((1.45 - z) / .25, 0, 1)
    c.lay(DEEP, val, deep, .8)
    c.shine(np.select([level == 1, level == 2, level == 3], [.84, .86, .90], .90), deep)
    c.color[deep, :3] *= np.select([level == 1, level == 2, level == 3], [.95, .80, .55], .48)[deep][:, None]
    # The pool is as clear as the floor under it: an edge, and two rings that never quite close.
    q = c.of('pool')
    e, k = pool(P), np.arctan2(P[..., 0], -P[..., 1])
    into = np.hypot(P[..., 0] / 1.04, P[..., 1] - .01) / (.435 * (1 + .075 * np.cos(2 * k + .5) + .06 * np.cos(3 * k - 1.0) + .035 * np.cos(7 * k + .4)))
    rim = into > .945 + .02 * np.sin(5 * k)
    ringed = (np.abs(into - .80 - .02 * np.sin(4 * k)) < .022) & (np.sin(2 * k + 1.2) > -.35) | (np.abs(into - .66) < .020) & (np.sin(3 * k - .5) > .1)
    c.lay(DEEP, np.where(rim, 8.6 + .8 * np.sin(3 * k + 1), 5.8), q, .3)
    c.clear(np.where(rim | ringed, 1, 0), q)
    c.shine(.6, q)
    g = c.of('glint')
    G = glint(P)
    c.lay(('#8fe3e0', '#dffcf6', '#ffffff'), np.clip(G * 90, 0, 2), g, 0)
    c.clear(np.where(G > 0, 1, 0), g)
    c.shine(.72, g)
    paint_koi(c, look)
    # ---- lily
    k = c.of('stalk', 'bud')
    c.lay(MOSS, 1.4 + 2.6 * np.clip(z / 1.7, 0, 1) + (c.s > .5) * .8, k, .4)
    c.shine(.35, k)
    s, t = c.s, c.t
    d, a = np.hypot(s, t), np.arctan2(s, t)
    sky, below = c.of('pad', face='sky'), c.of('pad', face='water')
    rib = np.abs((a * 9 / math.tau + .5) % 1 - .5) * math.tau / 9 * d * .27
    ribs = (rib < .013 * (1.1 - d * .4)) & (d > .1)
    c.lay(MOSS, 3.4 + (noise(P, .05, 3) - .5) * 1.2 + d * .6 - (d > .93) * 1.6 + ribs * .9, sky, .5)
    c.lay(UNDER, 2.7 + (noise(P, .07, 4) - .5) * 1.6 + d * .5, below, .5)
    c.lay(VEIN, 1.0 + (d > .5) * .8, below & (ribs | (d > .95) | (d < .12)), .3)
    c.shine(.30, sky)
    c.shine(.62, below)
    p = c.of('petal')
    pinks = {1: PINK, 2: ('#8a7a5a', '#c2b48a', '#e9e2bf', '#fbf7e2', '#ffffff', '#ffffff'), 3: ('#6a3a8a', '#8f58b4', '#b985d8', '#dbb3ee', '#f2dcfa', '#ffffff')}[look]
    c.lay(pinks, 1.6 + t * 2.8 + c.note('ring') * .3, p, .5)
    c.clear(np.where(np.abs(s) < np.clip(1.25 * np.sin(np.pi * np.clip(t * .86 + .10, 0, 1)) ** .7, 0, 1), 1, 0), p)
    c.shine(.42, p)
    c.flat('#ffd34d', c.of('heart')).shine(.6, c.of('heart'))
    # ---- weed: dark ribbons with one lit edge
    q = c.of('weed')
    c.lay(MOSS, 1.8 + 1.8 * t + (s > .2) * 1.3, q, .5)
    wave = .74 + .26 * np.sin(t * 34 + c.note('which'))
    c.clear(np.where(np.abs(s) < wave, 1, 0), q)
    c.shine(.34, q)
    # ---- the village
    v = c.of('house', 'tower', 'roof', 'spire')
    c.lay(STONE, .6 + c.of('house', 'tower', face=('left', 'front')) * 1.2, v, .4)
    c.lay(STONE, 3.4, c.of('roof', 'spire') & ((np.abs(s) > .82) | (t > .86)), .3)
    # They stand in mud: whatever is low has its colour.
    low = z + (noise(P, .04, 6) - .5) * .08 < .15
    c.lay(DEEP, 3.6 + (blot - .5) * 1.4, v & (low | c.of('house', 'tower', face='base')), .8)
    c.shine(np.where(low, .42, .20), v)
    win = c.of('tower', face=('left', 'front', 'back')) & (np.abs(s) < .38) & (np.abs(t - .22) < .17)
    c.flat('#ffce66', win).shine(1.0, win)
    c.flat('#fff2c4', win & (np.abs(s) < .16)).shine(1.0, win & (np.abs(s) < .16))
    b = c.of('bubble', 'drip')
    c.flat('#cdf6f0', b)
    c.flat('#ffffff', b & (c.n[..., 2] > .2))
    c.shine(.6, b)
    return c


def paint_koi(c, look):
    """Three fish. 1 is Alan: white, and the orange looks poured over him. 2 is near black with a gold
    belly. 3 is pale gold with one red spot on the head."""
    from coat import noise
    k = c.of('koi')
    P = c.p
    s = (P[..., 1] + .225) / .47                                  # nose to tail
    up = (P[..., 2] - 1.0) / .07                                # -1 belly, 1 back
    side = np.where(P[..., 0] > 0, 1, -1)
    wob = (noise(np.stack([s * 9, up * 1.6 + 5, side * 3.], -1), 1.0, 11) - .5)
    white, fire = FISH, FIRE
    base = 2.6 + up * .9 - (s > .62) * .5
    c.lay(white, base, k, .4)
    if look == 1:
        pour = np.maximum.reduce([.115 - np.abs(s - .075) - .06 * (up < -.1), .115 - np.abs(s - .355 - .02 * side) - .05 * np.clip(-up - .1, 0, 1), .075 - np.abs(s - .635 + .02 * side)]) + wob * .07
        c.lay(fire, 2.6 + up * .9, k & (pour > 0), .4)
    elif look == 2:
        c.lay(('#0c0d18', '#191d2e', '#2c3447', '#4a5663'), 1.2 + up * .9 + wob, k & (up > -.35 + wob * .8), .4)
        c.lay(('#a35a12', '#e08a1e', '#ffb53d', '#ffd987'), 1.8 + up, k & (up <= -.35 + wob * .8), .4)
    else:
        c.lay(('#9a6a2a', '#cf9c3e', '#f0c765', '#fbe49c', '#fff6cf'), 2.2 + up * .9 + wob, k, .4)
        c.lay(('#8a0f1e', '#c21c2c', '#ee3b3b'), 1.5 + up * .5, k & (np.hypot((s - .10) / .075, (up - .5) / .9) < 1), .3)
    # scales: a net only a long look finds
    gx, gy = c.place()
    net = ((gx + (gy // 3 % 2) * 2) % 4 == 0) & (s > .2) & (s < .72)
    c.color[k & net, :3] *= .88
    c.shine(.72, k)
    e = c.of('koi_eye')
    d = np.hypot(c.s, c.t)
    c.flat('#f3dca0', e).flat('#0a0a12', e & (d < .72)).flat('#ffffff', e & (np.hypot(c.s + .22, c.t - .25) < .24))
    c.shine(.5, e)
    f = c.of('fin')
    ray = np.sin(c.s * 17) > .1
    tint = {1: ('#d9896a', '#ffb48c', '#ffe0c8', '#fff6ea'), 2: ('#3a3140', '#6a5560', '#c98a3a', '#ffcf7a'), 3: ('#c99a4a', '#f0cf7c', '#fdeab4', '#fffbe6')}[look]
    c.lay(tint, 1.0 + c.t * 1.5 + ray * .7, f, .4)
    c.shine(.66, f)
    soft_ = c.of('fin', name=('breast', 'belly'))
    c.clear(np.where(np.abs(c.s) < np.clip(1.2 * np.sin(np.pi * np.clip(c.t * .72 + .16, 0, 1)) ** .8, 0, 1) - .12 * (np.sin(c.s * 14) > .6), 1, 0), soft_)
    tail = c.of('fin', name='tail')
    c.clear(np.where(c.t < .97 - .10 * (np.sin(c.s * 11) > .5), 1, 0), tail)
    w = c.of('whisker')
    c.flat('#e8b090', w).shine(.4, w)


import reservoir_acts as acts  # noqa: E402

acts.RIG = RIG
ACTIONS = acts.ACTIONS

if __name__ == '__main__':
    import show
    show.main('reservoir', *sys.argv[1:])
