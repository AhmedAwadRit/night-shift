"""Frost. What is left of a much bigger winter: a frozen waterfall that stands up straight and leans back,
with old snow on its head and shoulders, hair and beard and hem of icicles, and in the hollow under the
snow two yellow lights. It has been in a few freezers since, and some of what was there has stayed in it.

How it is drawn: a dark blue body that is hardly seen, and over it four curtains of icicles, every one
straight down, each lit along one edge. Snow lies only where snow would lie."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
import motion as M  # noqa: E402
from flesh import Flesh, V, along, ball, blend, block, chain, clothe, dome, hose, limb, mix, nets, slab, soft, turned, unit  # noqa: E402

ICE, CUT, WET = 0, 1, 2
MATERIALS = ('emit', 'cut_emit', 'wet_emit')
SLOTS = (('', False), ('', False), ('wet', False))
STAND = {'still': {}}
LOOKS = (1, 2, 3)

# ---------------------------------------------------------------- the shape

TRUNK = np.array([(0, -.02, .36, .24, .22), (0, -.03, .50, .345, .305), (0, -.035, .68, .400, .355), (0, -.025, .88, .395, .350), (0, .005, 1.06, .400, .325), (0, .04, 1.22, .430, .310), (0, .07, 1.36, .390, .280), (0, .07, 1.47, .27, .25), (0, .06, 1.55, .20, .20)])
HEAD, SKULL = V(0, .015, 1.60), V(.250, .245, .255)
FACE, HOLLOW = V(0, -.215, 1.560), V(.212, .180, .160)
WINDOW = V(.300, -.270, .765), .165                              # a clear place in it, and what is in there
ARM = dict(l=[(.330, .05, 1.300, .150), (.480, .10, 1.170, .138), (.590, .13, .980, .108), (.575, -.02, .850, .112), (.530, -.20, .790, .098), (.505, -.33, .770, .100), (.495, -.40, .760, .075)],
           r=[(-.330, .05, 1.300, .150), (-.480, .08, 1.170, .138), (-.600, .10, .960, .108), (-.640, .06, .770, .112), (-.640, -.01, .610, .098), (-.630, -.05, .490, .100), (-.622, -.07, .420, .075)])
# Four thick fingers to a hand, four to a foot: whatever it is, it has bare feet.
_f = {'l': [(.062, -.10, .006), (.022, -.14, .000), (-.022, -.14, -.004), (-.075, -.055, -.030)], 'r': [(-.010, -.075, -.110), (-.004, -.030, -.140), (.006, .018, -.135), (.066, -.040, -.075)]}
FINGERS = {s: [[(*(V(*ARM[s][5][:3]) + V(*d) * .35), .050), (*(V(*ARM[s][5][:3]) + V(*d) * .85), .046), (*(V(*ARM[s][5][:3]) + V(*d) * 1.15 + V(0, 0, -.030)), .034)] for d in _f[s]] for s in 'lr'}
LEG = {s: [(.175 * k, -.02, .60, .165), (.190 * k, -.055, .34, .128), (.200 * k, .01, .14, .118), (.200 * k, .0, .075, .110)] for s, k in (('l', 1), ('r', -1))}
FOOT = {s: V(.205 * k, -.075, .070) for s, k in (('l', 1), ('r', -1))}


def _rows(z):
    i = np.interp(z, TRUNK[:, 2], np.arange(len(TRUNK)) / (len(TRUNK) - 1))
    return along(TRUNK, np.ravel(i)).reshape(*np.shape(z), 5)


def trunk(p):
    r = _rows(np.clip(p[..., 2], .36, 1.55))
    x, y = p[..., 0] - r[..., 0], p[..., 1] - r[..., 1]
    a = np.arctan2(x, -y)
    rope = 1 + .030 * np.cos(9 * a + 5 * p[..., 2]) + .022 * np.cos(5 * a - 3)
    d = (np.sqrt((x / r[..., 3]) ** 2 + (y / r[..., 4]) ** 2) / rope - 1) * np.minimum(r[..., 3], r[..., 4]) * .9
    return np.maximum(d, np.maximum(.38 - p[..., 2], p[..., 2] - 1.55))


def parts(p):
    """How far from each piece of it: trunk, head, two arms, two legs."""
    head = ball(p, HEAD, SKULL)
    legs = []
    for s, k in (('l', 1), ('r', -1)):
        d = blend(limb(p, LEG[s])[0], ball(p, FOOT[s], (.125, .170, .080)), .05)
        for i, (x, y, r) in enumerate(((-.085, -.165, .056), (-.028, -.185, .047), (.030, -.175, .043), (.082, -.145, .040))):
            d = blend(d, ball(p, FOOT[s] + V(k * x, y, r - .068), r), .012)
        legs.append(np.minimum(d, .5))
    arms = []
    for s in 'lr':
        d = limb(p, ARM[s])[0]
        for q in FINGERS[s]:
            d = blend(d, limb(p, q, 6)[0], .012)
        arms.append(d)
    return trunk(p), head, *arms, *legs


def solid(p):
    t, h, *rest = parts(p)
    d = blend(t, h, .06)
    for x in rest:
        d = blend(d, x, .05)
    return d


def ice(p):
    d = np.maximum(solid(p), -ball(p, FACE, HOLLOW))
    return np.maximum(np.maximum(d, -ball(p, WINDOW[0], WINDOW[1])), .004 - p[..., 2])


def chart(p, who=None):
    if who is None:
        who = np.argmin(np.stack(parts(p)), 0)
        who = np.where(ball(p, FACE, HOLLOW * 1.02) < 0, 6, np.where(ball(p, WINDOW[0], WINDOW[1] * 1.02) < 0, 7, np.where((who > 3) & (p[..., 2] < .145), who + 4, who)))
    u, h, around = np.zeros(len(p)), np.zeros(len(p)), np.zeros(len(p))
    for w in np.unique(who):
        m = who == w
        q = p[m]
        if w > 5:
            a, b = ((0, 2) if w == 6 else (1, 2) if w == 7 else (0, 1))
            u[m], h[m] = q[:, a], -q[:, b]
            continue
        c, r = {0: ((0, 0), .36), 1: ((0, .015), .24)}.get(int(w), (None, .115 if w < 4 else .13))
        if c is None:                                       # a limb: round its own line
            rows = np.array((ARM['l'], ARM['r'], LEG['l'], LEG['r'])[int(w) - 2])
            line = along(rows, np.linspace(0, 1, 24))
            i = np.clip(np.interp(-q[:, 2], -line[:, 2], np.arange(24)), 0, 23)
            c = np.stack([np.interp(i, np.arange(24), line[:, k]) for k in (0, 1)], -1)
        o = q[:, :2] - c
        u[m], h[m], around[m] = np.arctan2(o[:, 0], -o[:, 1]) * r, -q[:, 2], math.tau * r
    return who, u, h, around


BODY = chain(['hips', 'chest', 'neck', 'head'], [.72, 1.10, 1.42, 1.56])
ARMS = {s: chain(['chest', f'arm_{s}_1', f'arm_{s}_2', f'arm_{s}_3'], [.02, .22, .56, .84]) for s in 'lr'}


def weight(ps):
    P = np.stack(parts(ps))
    who, out = P.argmin(0), []
    ta = {s: limb(ps, ARM[s])[1] for s in 'lr'}
    for i, p in enumerate(ps):
        w = who[i]
        if w < 2:
            out.append({'head': 1.0} if w == 1 and p[2] > 1.5 else BODY(p[2]))
        elif w < 4:
            s = 'lr'[w - 2]
            out.append(ARMS[s](ta[s][i]))
        else:
            s = 'lr'[w - 4]
            out.append(chain([f'leg_{s}_3', f'leg_{s}_2', f'leg_{s}_1', 'hips'], [.12, .22, .44, .60])(p[2]))
    return out


# ---------------------------------------------------------------- what hangs from it

def spike(fl, at, L, r, w, kind='icicle', lean_=(0, 0), seg=5, **info):
    """One icicle: it swells a little where the water stopped to think."""
    g = fl.rng
    P = [V(*at) + V(0, 0, .02)]
    for t in (.20, .55, 1.0):
        P.append(V(*at) + V(lean_[0] * t * L + g.uniform(-.004, .004), lean_[1] * t * L + g.uniform(-.004, .004), -t * L))
    hose(fl, P, [r * .75, r, r * g.uniform(.50, .72), 0], w, kind, seg, mat=ICE, tip=False, long=L, **info)


def curtain(fl, z, step, long, r, w, grow=.9, drop=(0, 0), skip=None, kind='icicle', field=solid, out=.012, **info):
    """A row of icicles round the trunk at a height. long(a): how long at an angle; 0 leaves one out."""
    g = fl.rng
    a = -180.0 + g.uniform(0, 12)
    while a < 180:
        L = long(a) * g.uniform(1 - .42 * grow, 1 + .25 * grow)
        zz = z + g.uniform(-.03, .03)
        d = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)
        if L > .03 and not (skip and skip(a)):
            ts = np.linspace(.1, .62, 60)
            c = _rows(np.clip(zz, .36, 1.55))
            f = field(np.stack([V(c[0], c[1], zz) + d * t for t in ts]))
            t = ts[np.argmax(f > -.012)] if (f > -.012).any() else .3
            rr = r * g.uniform(.72, 1.2) * (.75 + .5 * min(1, L / .3))
            spike(fl, V(c[0], c[1], zz) + d * (t + out), L, rr, w(a) if callable(w) else w, kind, (d[0] * .05, d[1] * .05), a=a, **info)
        a += step * g.uniform(.72, 1.28)


def quarter(name, a):
    """Four pieces of curtain swing by themselves: front, left, back, right."""
    return {f'{name}_{"fl"[0] if abs(a) < 45 else "b" if abs(a) > 135 else "l" if a > 0 else "r"}': 1}


def hang(fl):
    near = lambda a, b, w: math.exp(-((a - b + 180) % 360 - 180) ** 2 / (2 * w * w))
    # The hem, two rows, then the waist, then the shoulders: the lowest first, so each covers the next.
    curtain(fl, .600, 11, lambda a: .20 + .05 * math.sin(math.radians(3 * a + 40)), .034, lambda a: quarter('hem', a), 1.0, row=0)
    curtain(fl, .800, 11, lambda a: .27 + .08 * math.sin(math.radians(2 * a - 30)) - .20 * near(a, 42, 22), .034, lambda a: quarter('hem', a), 1.0, row=1)
    curtain(fl, 1.080, 12, lambda a: .26 + .10 * near(a, 180, 60) - .10 * near(a, 48, 16), .035, lambda a: quarter('cape', a), 1.0, row=2, skip=lambda a: 62 < abs(a) < 112)
    curtain(fl, 1.300, 11, lambda a: .20 + .10 * near(a, 180, 70), .035, lambda a: quarter('cape', a), 1.0, row=3, skip=lambda a: 66 < abs(a) < 112 or abs(a) < 30)
    # Under the arms, as on a gutter.
    g = fl.rng
    for s, k in (('l', 1), ('r', -1)):
        L = along(ARM[s], np.linspace(.12, .86, 13))
        for i, q in enumerate(L):
            t = .12 + .74 * i / 12
            for side in (-.6, .6) if t < .75 else (0,):
                spike(fl, q[:3] + V(side * q[3], g.uniform(-.03, .03), -q[3] * .55), g.uniform(.10, .19) + .12 * math.exp(-((t - .42) / .16) ** 2), .027 * g.uniform(.8, 1.2), {f'sleeve_{s}_{1 if t < .46 else 2}': 1}, row=4)
        for i in range(11):                                 # and a shaggy outside to them
            t = .10 + .66 * i / 10
            q = along(ARM[s], np.array([t]))[0]
            spike(fl, q[:3] + V(k * q[3] * .93, g.uniform(-.05, .05), q[3] * .25), g.uniform(.13, .21), .027 * g.uniform(.8, 1.2), {f'sleeve_{s}_{1 if t < .46 else 2}': 1}, row=4)
    # Hair: from under the snow, all round, long behind. It parts over the face.
    for i in range(34):
        a = -172 + 344 * i / 33 + g.uniform(-4, 4)
        if abs(a) < 62:
            continue
        d = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)
        spike(fl, HEAD + d * SKULL * V(1.0, 1.0, 0) + V(0, 0, .075), .26 + .20 * abs(a) / 180 + g.uniform(-.06, .06), .034, {'hair_b' if abs(a) > 105 else 'hair_l' if a > 0 else 'hair_r': 1}, 'icicle', (d[0] * .16, d[1] * .16), row=5, a=a)
    for i in range(9):                                      # the fringe over its eyes
        a = -56 + 112 * i / 8
        d = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)
        spike(fl, HEAD + d * (SKULL + .012) * V(1, 1, 0) + V(0, 0, .125), .075 + .035 * (i % 3) + .02 * abs(a) / 56, .026, {'head': 1}, 'icicle', (0, 0), row=6, a=a)
    # The beard: longest in the middle.
    for r in range(3):
        for i in range(9 - r):
            u = (i - (8 - r) / 2) / 4
            at = V(u * .205, -.225 - .035 * r + .10 * u * u, 1.420 - .035 * r)
            spike(fl, at, (.46 - .11 * r) * (1 - .55 * u * u) * g.uniform(.82, 1.12), .034, {'beard_1': 1} if r else chain(['beard_1', 'beard_2'], [.2, .8]), 'icicle', (u * .10, -.24), row=7 + r)


def _crown(fl):
    """Five splinters of a much bigger one, fanned out behind its left shoulder."""
    for i, (at, d, L, r) in enumerate((((.20, .20, 1.36), (.62, .40, .80), .58, .072), ((.05, .24, 1.42), (.22, .52, .92), .64, .080), ((-.12, .22, 1.40), (-.22, .55, .82), .52, .066), ((.30, .14, 1.24), (.92, .38, .42), .46, .060), ((-.26, .16, 1.30), (-.72, .42, .62), .42, .056)), 1):
        d = unit(d)
        P = [V(*at) - d * .05, V(*at) + d * L * .70, V(*at) + d * L]
        hose(fl, P, [r * .82, r, 0], {f'cry_{i}': 1}, 'crystal', 6, mat=ICE, tip=False, which=i, long=L)


def snowy(p):
    """Where snow would lie, and how thick: on its head, its shoulders, the backs of its hands and feet."""
    d = solid(p)
    return d


def snow(fl):
    lo, hi = (-.86, -.62, -.02), (.86, .50, 2.0)
    lumps = lambda p: np.minimum(solid(p), .5) - .012 * np.cos(p[..., 0] * 21 + 1) * np.cos(p[..., 1] * 19) - .010 * np.cos(p[..., 0] * 9 - p[..., 1] * 11)
    v, n, f = nets(lumps, lo, hi, .055, .042)
    mid = v[f].mean(1)
    up = n[f].mean(1)[:, 2]
    z = mid[:, 2]
    on = np.where(z > 1.60, up > .05, np.where(z > 1.18, up > .42, np.where(z > .3, up > .72, up > .80)))
    on &= ~((ball(mid, FACE, HOLLOW + .03) < 0))
    pick = dict(zip([tuple(np.round(m, 6)) for m in mid], on))
    clothe(fl, v, n, f, chart, weight, 'snow', mat=CUT, keep=lambda m: np.array([pick[tuple(np.round(q, 6))] for q in m]))


def things(fl):
    # A fish finger, left, half out of its side.
    R = turned(turned(np.eye(3), (0, 1, 0), 30), (0, 0, 1), 74).T
    block(fl, (.415, -.030, .640), (.070, .230, .070), {'hips': 1}, 'finger', M=R, mat=ICE)
    # Four peas, on the knee that needs them.
    for i, (x, z) in enumerate(((-.235, .375), (-.165, .400), (-.205, .325), (-.140, .335))):
        dome(fl, (x, -.170 - .012 * (i % 2), z), (-.2, -1, .1), .034, {'leg_r_1': .5, 'leg_r_2': .5}, 'pea', 3, 7, 1.0, cover=105, mat=ICE)
    # The lights in the hollow. Not set quite level: it is old.
    for s, x in ((1, .092), (-1, -.092)):
        dome(fl, (x, -.150, 1.560 + .006 * s), (x * 7, -1, -.1), .038, {'head': 1}, 'eye', 3, 9, .8, cover=95, mat=ICE)
    # Clear ice over the window: only the light on it.
    o, r = WINDOW
    d = unit(V(.62, -.78, -.02))
    x = unit(np.cross((0, 0, 1), d))
    y = np.cross(d, x)
    at = V(*o) + d * .066
    q = np.array([at + x * sx * r * .92 + y * sy * r * .92 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    slab(fl, q, {'hips': .6, 'chest': .4}, 'pane', CUT)
    # The mittens. They were never going to fit.
    fl.part('mittens')
    for s, off, tip in ((1, V(-.022, 0, -.018), 20), (-1, V(.046, 0, .028), -28)):
        m = V(*o) + d * .015 + x * off[0] + y * off[2]
        X = turned(x, d, tip)
        Y = np.cross(d, X)
        w = {'hips': .6, 'chest': .4}
        ring = [(-.032, .060), (.032, .060), (.037, .015), (.036, -.030), (.018, -.058), (-.018, -.058), (-.036, -.030), (-.037, .015)]
        for lay, dz in ((0, .010),):
            v = [m + X * a + Y * b + d * dz * (1 if s > 0 else 2.2) for a, b in ring] + [m + d * (.034 if s > 0 else .046)]
            fl.add(v, [(i, (i + 1) % 8, 8)[::-1] for i in range(8)], [(a * fl.k * 1.3, -b * fl.k * 1.3) for a, b in ring] + [(0, 0)], w, 'mitten', [(a / .037, b / .06) for a, b in ring] + [(0, 0)], np.tile(d, (9, 1)), ICE, which=s)
        t = [m + X * s * a + Y * b + d * .014 for a, b in ((.030, .012), (.066, .030), (.060, .000), (.034, -.020))]
        fl.add(t, [(0, 1, 2, 3)] if s < 0 else [(3, 2, 1, 0)], [(0, 0), (6, 0), (6, 5), (0, 5)], w, 'mitten', [(0, 0), (1, 0), (1, 1), (0, 1)], np.tile(d, (4, 1)), ICE, which=s, thumb=1)
    fl.part('')


def build(seed=6):
    fl = Flesh(128, seed)
    v, n, f = nets(ice, (-.80, -.60, -.030), (.80, .46, 1.90), .046)
    # The hollow and the window stay dark: their normals look away from the shopfront.
    deep = np.minimum(np.abs(ball(v, FACE, HOLLOW)), np.where(True, np.abs(ball(v, WINDOW[0], WINDOW[1])), 9)) < .012
    n[deep] = V(0, .5, .85)
    clothe(fl, v, n, f, chart, weight, 'ice', mat=ICE, density=100)
    hang(fl)
    _crown(fl)
    snow(fl)
    things(fl)
    return fl


# ---------------------------------------------------------------- bones

def bones():
    b = {'hips': (None, (0, -.02, .66), (0, -.02, .90)), 'chest': ('hips', (0, 0, .98), (0, .05, 1.26)), 'neck': ('chest', (0, .06, 1.40), (0, .05, 1.48)), 'head': ('neck', (0, .04, 1.50), (0, .02, 1.80)),
         'hold': (None, (0, -.44, .85), (0, -.44, .95)), 'beard_1': ('head', (0, -.20, 1.43), (0, -.26, 1.20)), 'beard_2': ('beard_1', (0, -.26, 1.20), (0, -.29, .98))}
    for s, k in (('l', 1), ('r', -1)):
        A, L = [V(*q[:3]) for q in ARM[s]], [V(*q[:3]) for q in LEG[s]]
        b |= {f'arm_{s}_1': ('chest', A[0] * V(.95, 1, 1), A[2]), f'arm_{s}_2': (f'arm_{s}_1', A[2], A[4]), f'arm_{s}_3': (f'arm_{s}_2', A[4], A[6]),
              f'sleeve_{s}_1': (f'arm_{s}_1', A[1], A[1] - V(0, 0, .2)), f'sleeve_{s}_2': (f'arm_{s}_2', A[3], A[3] - V(0, 0, .2)),
              f'leg_{s}_1': ('hips', L[0], L[1]), f'leg_{s}_2': (f'leg_{s}_1', L[1], L[2] - V(0, 0, .04)), f'leg_{s}_3': (f'leg_{s}_2', L[2] - V(0, 0, .04), V(L[2][0], -.24, .03)),
              f'hem_{s}': ('hips', (k * .40, -.03, .78), (k * .42, -.03, .55)), f'cape_{s}': ('chest', (k * .40, .03, 1.28), (k * .44, .03, 1.02)), f'hair_{s}': ('head', (k * .25, .01, 1.67), (k * .28, .01, 1.42))}
    b |= {'hem_f': ('hips', (0, -.37, .80), (0, -.40, .55)), 'hem_b': ('hips', (0, .30, .80), (0, .32, .55)), 'cape_f': ('chest', (0, -.32, 1.20), (0, -.36, .95)), 'cape_b': ('chest', (0, .34, 1.28), (0, .38, 1.0)), 'hair_b': ('head', (0, .26, 1.67), (0, .30, 1.35))}
    for i, (at, d) in enumerate((((.20, .20, 1.36), (.62, .40, .80)), ((.05, .24, 1.42), (.22, .52, .92)), ((-.12, .22, 1.40), (-.22, .55, .82)), ((.30, .14, 1.24), (.92, .38, .42)), ((-.26, .16, 1.30), (-.72, .42, .62))), 1):
        b[f'cry_{i}'] = ('chest', at, tuple(V(*at) + unit(d) * .4))
    return b


class Two(M.Rig):
    """Left and right are not alike here, so nothing is copied over."""

    def __init__(self, bones):
        keep, M.other = M.other, lambda n: n
        try:
            super().__init__(bones)
        finally:
            M.other = keep


RIG = Two(bones())

# ---------------------------------------------------------------- paint

DEEPS = {1: ('#06102e', '#0a1c4a', '#0f2f70', '#16489a', '#2168be', '#3a8fd6', '#5fb4ea', '#93d6f7', '#c9effe', '#f2fcff'),
         2: ('#05242c', '#083c48', '#0d5a68', '#167e8a', '#2aa2a8', '#52c4c4', '#86dfd8', '#b8f0ea', '#dcfaf4', '#f6fffd'),
         3: ('#16142e', '#262650', '#3a3c74', '#545a9a', '#7078b8', '#8f9ad0', '#b0bbe2', '#cfd8f0', '#e6ecf9', '#fbfcff')}
SNOW = ('#5f86bd', '#8cb0da', '#b4d1ec', '#d3e6f6', '#ecf6fd', '#ffffff')


def paint(fl, rays=42, look=1):
    from coat import Coat, noise, web
    DEEP = DEEPS[look]                      # 2 came off a glacier, 3 is the ice of a canal
    c = Coat(fl, rays)
    P, z = c.p, c.z
    k = c.of('ice')
    blot = noise(P * (1, 1, .4), .16, 3)
    # Water ran down it before it stood still, and it is whiter the higher up the cold came from.
    run = noise(np.stack([np.arctan2(c.x, -c.y) * 3.2, c.x * 5, z * 1.3], -1), .30, 4)
    val = 2.2 + (blot - .5) * 1.2 + (run - .5) * (3.4 + 2.0 * (np.abs(c.x) > .42)) + 2.2 * c.open + 1.3 * np.clip((z - .4) / 1.0, 0, 1) + 1.4 * np.clip(c.n[..., 2], 0, 1) + 1.0 * (np.abs(c.x) > .42) + 1.2 * np.clip((.16 - z) / .08, 0, 1)
    c.lay(DEEP, val, k, .6)
    c.shine(.40, k)
    hol = c.of('ice', piece=6)
    c.lay(DEEP, .1 + (np.hypot(c.x / .16, (z - 1.565) / .165) > .86) * 1.4, hol, .5)
    c.shine(.45, hol)
    c.lay(DEEP, 8.6, hol & (np.hypot(c.x / .212, (z - 1.560) / .160) > .97), .3)
    win = c.of('ice', piece=7)
    c.lay(DEEP, 1.5 + (blot - .5) * 1.0 + 3.2 * soft((np.linalg.norm(P - WINDOW[0], axis=-1) / WINDOW[1] - .9) / .1) * (web(P, .10, 2) < .02), win, .7)
    c.shine(.70, win)
    # The bad knee: a star of white cracks.
    q = c.of('ice') & (c.x < 0) & (np.abs(z - .33) < .13) & (c.y < -.05)
    ang = np.arctan2(z - .335, c.x + .19)
    r = np.hypot(z - .335, c.x + .19)
    c.lay(SNOW, 4, q & (r < .11) & (np.abs(np.sin(ang * 3.5 + r * 9)) < .30 - r), .4)
    # ---- icicles: dark where they come out, light at the tip, one bright edge
    i = c.of('icicle')
    t, s = c.t, c.s
    own = c.own(3)
    row = c.note('row')
    edge = np.abs((s - own * .6) % 1 - .5)
    v = 2.5 + own * 1.7 + 3.4 * np.clip(t, 0, 1) ** 1.4 + 2.4 * np.clip((z - .45) / 1.1, 0, 1) + (c.open - .5) * 1.6 - (row < 2) * .3 + (row > 4) * .5
    v = v + np.where(edge < .075, 2.6, np.where(edge > .40, -1.1, 0))
    v = v + .7 * (np.sin(t * c.note('long') * 95 + own * 9) > .55)
    c.lay(DEEP, v, i, .5)
    c.shine(.30 + .30 * t, i)
    # ---- crystals: six flat sides, each its own depth
    x = c.of('crystal')
    side = np.floor(s * 6)
    tone = np.array([3.0, 5.0, 6.4, 4.2, 2.4, 3.8, 3.0])[np.clip(side, 0, 6).astype(int)]
    rim = np.abs(s * 6 - np.round(s * 6)) < .10
    v = tone + 2.4 * t ** 2 - 1.6 * np.clip(.25 - t, 0, 1) * 4 + np.where(np.abs(np.sin(t * 7 + side * 2.1 + c.note('which'))) < .07, 1.6, 0)
    c.lay(DEEP, np.where(rim | (np.abs(t - .70) < .012), 8.4, v), x, .5)
    c.shine(.52, x)
    # ---- snow
    w = c.of('snow')
    v = 3.2 + (noise(P, .10, 8) - .5) * 1.8 + 1.4 * c.n[..., 2] - 1.6 * (1 - c.open)
    c.lay(SNOW, v, w, .6)
    c.shine(.16, w)
    c.clear(1, w)
    # ---- what was in the freezer with it
    f = c.of('finger')
    crumb = noise(P, .014, 5)
    c.lay(('#8a3d10', '#b85c18', '#e07f22', '#f6a63c', '#ffd07a'), 2.2 + (crumb - .5) * 3.4, f, .6)
    c.shine(.30, f)
    c.lay(('#f1e2c4', '#fff6e2'), .5, c.of('finger', face='front'), .5)
    e = c.of('pea')
    c.lay(('#1d6a22', '#2f9a30', '#4fc545', '#a5ee7c'), 1.4 + c.t * 1.6, e, .5)
    c.shine(.34, e)
    m = c.of('mitten')
    c.lay(('#0f4a35', '#18724a', '#269a5c', '#4cc47c', '#b8f0c4'), 2.2 + (np.sin(c.t * 16) > .2) * .8 - (c.note('which') < 0) * .4, m, .4)
    c.lay(('#f4e3c0', '#fff6e2'), .5, m & (c.t > .70) & (c.note('thumb') == 0), .4)
    c.shine(.55, m)
    y = c.of('eye')
    d = np.hypot(c.s, c.t)
    c.flat('#d98a1e', y).flat('#fff27a', y & (d < .80)).flat('#fffde0', y & (np.hypot(c.s + .1, c.t - .2) < .34))
    c.shine(1.0, y)
    p = c.of('pane')
    g = np.minimum(np.abs(c.s + c.t * .8 - .55), np.abs(c.s + c.t * .8 - .85) + .06)
    rr = np.hypot(c.s, c.t)
    on = ((g < .10) & (rr < .86)) | (np.abs(rr - .90) < .045) & (np.sin(np.arctan2(c.t, c.s) * 3 + 1) > -.2)
    c.lay(DEEP, 8.8, p, .3)
    c.clear(np.where(on, 1, 0), p)
    c.shine(.6, p)
    return c


import frost_acts as acts  # noqa: E402

acts.RIG = RIG
ACTIONS = acts.ACTIONS

if __name__ == '__main__':
    import show
    show.main('frost', *sys.argv[1:])
