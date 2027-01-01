"""Mr Tallow. A candle, church size, in the coat of somebody who read the lesson. It stands in its own
dish. What runs down it sets on the lapels; the flame is where you would look for a face, and looks back.

`flame` is the fire and nothing else, so it can go out."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, along, chain, dome, grid, hose, mix, unit  # noqa: E402
from frost import Two  # noqa: E402
from motion import lean, mul, nod  # noqa: E402

BODY, LEAF, WET = 0, 1, 2
MATERIALS, SLOTS, STAND, LOOKS = ('emit', 'cut_two_emit', 'wet_emit'), (('', False), ('', True), ('wet', False)), {'still': {}}, (1, 2)
W = lambda *b: {n: 1 / len(b) for n in b}
TOP = V(.006, -.006, 1.400)
ARM = {s: [V(.205 * k, .005, 1.215), V(.285 * k, .035, .990), V(.262 * k, -.070, .790), V(.258 * k, -.105, .690)] for s, k in (('l', 1), ('r', -1))}
W_T = chain(['hips', 'chest', 'neck', 'head'], [.55, .98, 1.24, 1.36])
CORE = np.array([(0, .012, .075, .150), (0, .012, .30, .143), (.002, .008, .70, .138), (.004, .002, 1.05, .134), (.006, -.004, 1.26, .130), (.006, -.006, 1.375, .128)])


def core(z):
    return np.array([np.interp(z, CORE[:, 2], CORE[:, k]) for k in range(4)])


def lathe(fl, rows, weight, kind, seg=16, **info):
    a = np.linspace(-math.pi, math.pi, seg + 1)
    P = np.array([[c + r * V(math.sin(t), -math.cos(t), 0) for t in a] for c, r in rows])
    grid(fl, P, weight, kind, np.array([c for c, _ in rows]), **info)


def candle(fl):
    g = np.random.default_rng(7)
    Z = [.075, .12, .30, .50, .70, .90, 1.08, 1.22, 1.31, 1.375]
    lathe(fl, [(V(*core(z)[:2], z), core(z)[3]) for z in Z], lambda p, s, t: W_T(p[2]), 'wax', 16, mat=WET)
    # the rim: higher at the back, run through at the front, and a pool inside
    a = np.linspace(-math.pi, math.pi, 17)
    rim = lambda t: 1.418 + .030 * math.cos(t - 2.6) + .014 * math.sin(3 * t + 1) - .060 * math.exp(-((t - .35) / .30) ** 2)
    P = np.array([[V(*core(1.375)[:2], h(t)) + r * V(math.sin(t), -math.cos(t), 0) for t in a] for h, r in ((lambda t: 1.370, .128), (rim, .131), (rim, .108), (lambda t: 1.352, .090), (lambda t: 1.350, .004))])
    N = np.array([[unit(V(math.sin(t) * o, -math.cos(t) * o, u)) for t in a] for o, u in ((1, 0), (.8, .8), (-.3, 1), (-.4, 1), (0, 1))])
    grid(fl, P, W('head'), 'rim', normals=N, mat=WET)
    # runs: down the front where the rim gave, and wherever else it liked
    for i in range(15):
        t = .35 + (i - 1) * .17 if i < 3 else g.uniform(-3.1, 3.1)
        z0 = rim(t) - .012
        L = (.52, .86, .40)[i] if i < 3 else g.uniform(.10, .42)
        r = (.022, .030, .020)[i] if i < 3 else g.uniform(.013, .021)
        q = []
        for h in np.linspace(0, 1, 6):
            z = z0 - L * h
            c = core(z)
            tt = t + .10 * math.sin(h * 5 + i) * h
            q.append(V(c[0], c[1], z) + (c[3] + .004) * V(math.sin(tt), -math.cos(tt), 0))
        hose(fl, q, [r * .7, r * .8, r * .8, r * .85, r * 1.15, r * .9], lambda h, z0=z0, L=L: W_T(z0 - L * h), 'run', 6, mat=WET)
    hose(fl, [V(*TOP[:2], 1.345), TOP + V(.002, 0, -.005), TOP + V(.012, -.006, .038)], [.011, .010, .008], W('head'), 'wick', 5)


def flame(fl):
    """A drop of light, and three leaves of it crossed through so that it has an edge from wherever you look."""
    fl.part('flame')
    c = TOP + V(.008, -.004, .010)
    bend = chain(['flame_1', 'flame_2', 'flame_3'], [.05, .45, .85])
    H_ = .40
    prof = [(0, .018), (.05, .052), (.14, .082), (.26, .088), (.40, .074), (.58, .046), (.76, .022), (.92, .005)]
    lathe(fl, [(c + V(0, 0, h * H_), r) for h, r in prof], lambda p, s, t: bend((p[2] - c[2]) / H_), 'burn', 10)
    for i in range(3):
        d = V(math.cos(math.pi * i / 3 + .5), math.sin(math.pi * i / 3 + .5), 0)
        P = np.array([[c + V(0, 0, -.030 + (H_ + .075) * h) + d * x * .135 for x in (-1, 0, 1)] for h in (0, .25, .5, .75, 1)])
        grid(fl, P, lambda p, s, t: bend((p[2] - c[2]) / H_), 'leaf', mat=LEAF)
    fl.part('')


def coat(fl):
    """Open all the way down: there is no buttoning it over this."""
    # height, half wide, half deep, where its front edges are (degrees from the front), middle y
    R = np.array([(.300, .315, .300, 30, .035), (.420, .296, .280, 29, .030), (.600, .262, .245, 28, .024), (.780, .232, .210, 27, .016), (.930, .216, .190, 26, .010), (1.060, .224, .186, 27, .006), (1.170, .232, .178, 30, .006), (1.245, .196, .160, 35, .010), (1.285, .150, .142, 40, .014)])
    w = lambda p, s, t: W_T(p[2]) if p[2] > .62 else mix_w(W_T(.62), 'skirt', float(np.clip((.62 - p[2]) / .32, 0, 1)) * .8)
    n = 18
    P = np.array([[V(x * math.sin(t) * (1 + .030 * math.sin(6 * t + 1) * np.clip((.8 - z) / .5, 0, 1)), y0 - y * math.cos(t) * (1 + .035 * math.sin(5 * t) * np.clip((.8 - z) / .5, 0, 1)), z + .012 * math.sin(3 * t) * (z < .31)) for t in np.radians(np.linspace(-360 + e, -e, n + 1))] for z, x, y, e, y0 in R])
    mid = np.stack([0 * R[:, 0], R[:, 4], R[:, 0]], -1)
    grid(fl, P, w, 'coat', mid)
    N = -unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
    if ((P - mid[:, None]) * N).sum(-1).mean() > 0:
        N = -N
    grid(fl, P + N * .012, w, 'lining', normals=N)
    for k in (1, -1):                                                       # lapels, folded back off the wax
        e = [P[i][0 if k > 0 else -1] for i in range(4, 9)]
        Q = []
        for i, p in enumerate(e):
            wide = (.012, .050, .086, .084, .050)[i]
            o = unit(V(p[0], p[1] - R[4 + i][4], 0))
            s = unit(V(-o[1], o[0], 0)) * k
            Q.append([p + o * .006 - s * .004, p + o * .030 + s * wide * .5, p + o * .020 + s * wide])
        grid(fl, np.array(Q), lambda p, s, t: W_T(p[2]), 'lapel', (0, .1, 1.1), mat=BODY)
    # the collar stands: it has to hold its chin out of the wet
    a = np.radians(np.linspace(-360 + 44, -44, 15))
    C = np.array([[V(x * math.sin(t), .012 - y * math.cos(t), z + up * (1 - .35 * math.cos(t) * -1) * 1.0) for t in a] for z, x, y, up in ((1.262, .168, .150, 0), (1.300, .172, .160, .012), (1.340, .186, .176, .022), (1.318, .206, .196, .010), (1.285, .208, .196, 0))])
    grid(fl, C, W('neck', 'chest'), 'collar', normals=None, inside=(0, .012, 1.31))
    C2 = C[:3] * 1.0
    N = np.stack([-(C2[..., 0]), -(C2[..., 1] - .012), 0 * C2[..., 0]], -1)
    grid(fl, C2 + unit(N) * .008, W('neck', 'chest'), 'lining', normals=unit(N))
    for i, z in enumerate((.60, .78, .95)):
        t = math.radians(30)
        x, y, y0 = (np.interp(z, R[:, 0], R[:, j]) for j in (1, 2, 4))
        o = unit(V(math.sin(t), -math.cos(t) * .9, .05))
        dome(fl, V(x * math.sin(t) * 1.12, y0 - y * math.cos(t) * 1.02, z) + o * .004, o, .017, w(V(0, 0, z), 0, 0), 'button', 2, 7, .5, cover=90)


def mix_w(a, b, k):
    d = {n: v * (1 - k) for n, v in a.items()}
    d[b] = d.get(b, 0) + k
    return d


def arms(fl):
    for s, L in ARM.items():
        k = 1 if s == 'l' else -1
        w = lambda h, s=s: {f'arm_{s}_1': 1.0} if h < .42 else {f'arm_{s}_1': .5, f'arm_{s}_2': .5} if h < .58 else {f'arm_{s}_2': 1.0}
        root = V(.120 * k, .004, 1.235)
        P = along(np.array([root, L[0], mix(L[0], L[1], .6), L[1], mix(L[1], L[2], .5), L[2] + V(0, .004, .010)]), np.linspace(0, 1, 9))
        ww = lambda h, s=s: {'chest': 1.0} if h < .08 else {'chest': .4, f'arm_{s}_1': .6} if h < .2 else w(h, s)
        hose(fl, P, [.080, .092, .088, .082, .078, .078, .080, .084, .088], ww, 'sleeve', 10, tip=False)
        hose(fl, [L[2] + V(0, .004, .018), L[2] + V(0, .002, -.006)], [.091, .092], W(f'arm_{s}_2'), 'cuff', 10, root=True)
        # A hand that has been dripping for an hour: a palm, and fingers that go on a little
        h = W(f'arm_{s}_3')
        d = unit(L[3] - L[2])
        hose(fl, [L[2] + V(0, 0, .030), L[2] + d * .030, L[2] + d * .075, L[2] + d * .105], [.046, .048, .050, .036], h, 'wax', 8, flat=.72, up=(0, 1, 0), mat=WET)
        for i, (x, ln) in enumerate(((-.034, .085), (-.012, .125), (.012, .100), (.034, .140))):
            o = L[2] + d * .095 + V(0, x, 0)
            r = .0155
            hose(fl, [o - d * .02, o + d * ln * .5 + V(.006 * k, x * .2, 0), o + d * ln * .86, o + d * (ln + .012)], [r, r * .92, r * 1.18, r * .5], h, 'run', 6, mat=WET)
        o = L[2] + d * .040 + V(-.010 * k, -.044, 0)
        hose(fl, [o, o + V(-.008 * k, -.022, -.032), o + V(-.010 * k, -.026, -.070)], [.016, .0155, .010], h, 'run', 6, mat=WET)


def dish(fl):
    w = W('dish')
    y = .014
    lathe(fl, [(V(0, y, .006), .175), (V(0, y, .010), .205), (V(0, y, .050), .238), (V(0, y, .058), .236), (V(0, y, .052), .222), (V(0, y, .026), .190), (V(0, y, .024), .145)], w, 'brass', 20)
    lathe(fl, [(V(0, y, .007), .176), (V(0, y, .006), .01)], w, 'brass', 20)
    lathe(fl, [(V(0, y, .024), .172), (V(0, y, .100), .166), (V(0, y, .112), .172), (V(0, y, .116), .158)], w, 'brass', 18)
    # the ring you carry it by, at the back, and what has overflowed
    hose(fl, [V(.055 * math.cos(t), y + .285 + .058 * math.sin(t), .046) for t in np.linspace(0, math.tau, 13)], .0125, w, 'brass', 6)
    hose(fl, [V(0, y + .225, .046), V(0, y + .245, .046)], .020, w, 'brass', 6)
    g = np.random.default_rng(3)
    for i in range(7):
        t = g.uniform(-2.4, 2.4)
        d = V(math.sin(t), -math.cos(t), 0)
        hose(fl, [V(0, y, .098) + d * .160, V(0, y, .060) + d * .185, V(0, y, .036) + d * (.205 if i % 3 else .232)], [.020, .024, .030], w, 'run', 6, mat=WET)
    for t, L in ((-.5, .05), (1.1, .045)):
        d = V(math.sin(t), -math.cos(t), 0)
        hose(fl, [V(0, y, .062) + d * .225, V(0, y, .050) + d * .248, V(0, y, .010) + d * .246], [.018, .020, .016], w, 'run', 6, mat=WET)


def build(seed=4):
    fl = Flesh(128, seed)
    dish(fl)
    candle(fl)
    coat(fl)
    arms(fl)
    flame(fl)
    return fl


def bones():
    b = {'hips': (None, (0, .012, .50), (0, .010, .80)), 'dish': ('hips', (0, .012, .10), (0, .012, .02)), 'skirt': ('hips', (0, .03, .66), (0, .03, .30)), 'chest': ('hips', (0, .008, .80), (.004, 0, 1.20)), 'neck': ('chest', (.004, 0, 1.20), (.006, -.006, 1.33)),
         'head': ('neck', (.006, -.006, 1.33), TOP + V(0, 0, .02)), 'hold': (None, (0, -.44, .85), (0, -.44, .95))}
    o = TOP + V(.008, -.004, .010)
    for i in (1, 2, 3):
        b[f'flame_{i}'] = (f'flame_{i - 1}' if i > 1 else 'head', o + V(0, 0, .13 * (i - 1)), o + V(0, 0, .13 * i))
    for s, L in ARM.items():
        b |= {f'arm_{s}_1': ('chest', L[0], L[1]), f'arm_{s}_2': (f'arm_{s}_1', L[1], L[2]), f'arm_{s}_3': (f'arm_{s}_2', L[2], L[3])}
    return b


RIG = Two(bones())

WAX = {1: ('#a8803e', '#c8a25c', '#e2c688', '#f2e0b0', '#fcf2d4', '#fffdf0'), 2: ('#8a5a54', '#b07a6a', '#d0a088', '#e8c6ac', '#f6e2cc', '#fff6e8')}
CLOTH = {1: ('#0a1412', '#14241f', '#223a32', '#35544a', '#537668', '#7e9e8e'), 2: ('#140c12', '#261620', '#3c2432', '#583a4a', '#7a5668', '#a07e90')}
LINING = ('#2a0c12', '#4c161e', '#742630', '#9c3c44')
BRASS = ('#3a240a', '#6e4a12', '#a87a22', '#dca83e', '#fadc7c', '#fff6c8')
FIRE = ('#3a56c0', '#e8741c', '#ffac34', '#ffdc70', '#fff6c0', '#fffff4')


def paint(fl, rays=40, look=1):
    from coat import Coat, noise
    c = Coat(fl, rays)
    P, z, s, t = c.p, c.z, c.s, c.t
    n, big = noise(P, .030, 1), noise(P, .14, 2)
    air = c.open - .55
    # lit from inside, the more the nearer to the fire
    glow = np.clip((z - .85) / .55, 0, 1) ** 1.6
    q = c.of('wax')
    c.lay(WAX[look], 2.3 + 1.7 * air + 1.8 * glow + (big - .5) * 1.0, q, .5).shine(.30 + .42 * glow, q)
    q = c.of('run')
    c.lay(WAX[look], 3.0 + 1.5 * air + 1.4 * glow + .8 * (t > .7) + (n - .5) * .5, q, .4).shine(.36 + .40 * glow, q)
    q = c.of('rim')
    c.lay(WAX[look], 4.6 + (n - .5), q, .4).shine(.85, q)
    c.lay(('#e8a83c', '#ffd878', '#fff4bc'), 1.2 + 1.4 * (t > .55) + (n - .5), q & (t > .45), .4).shine(.95, q & (t > .45))
    q = c.of('wick')
    c.lay(('#140c08', '#2c1a10', '#e8641c'), 2.2 * (t > .8) + .5, q, .2).shine(.6, q)
    # ---- the coat: near the top the light gets on it
    q = c.of('coat', 'sleeve')
    v = 1.9 + 2.2 * air + (big - .5) * 1.1 + (n - .5) * .5 + 1.1 * glow
    c.lay(CLOTH[look], v, q, .5).shine(.30 + .10 * glow, q)
    c.lay(CLOTH[look], v - 1.2, c.of('coat') & ((np.abs(s) > .955) | (np.abs(s) < .012)), .3)
    c.lay(CLOTH[look], v + 1.0, c.of('coat') & (np.abs(np.abs(s) - .935) < .010), .3)
    q = c.of('collar', 'lapel', 'cuff')
    c.lay(('#0c0a0e', '#1c1a22', '#34323e', '#5a5a68', '#8c8e9a'), 1.5 + 2.0 * air + 1.5 * glow * (c.n[..., 2] > .1) + (n - .5) * .5, q, .4).shine(.32 + .12 * glow, q)
    q = c.of('lining')
    c.lay(LINING, 1.2 + 1.4 * air + 1.4 * glow + (n - .5) * .6, q, .5).shine(.30 + .25 * glow, q)
    q = c.of('button')
    c.lay(('#1a1410', '#4c3a28', '#8c7250'), 1.2 + t, q, .3).shine(.35, q)
    # set wax on the cloth, under where it falls
    for y, k, m in ((.60, 11, 1.0), (.75, 12, .7)):
        drop = c.of('coat', 'sleeve') & (noise(np.stack([c.x, c.y, z * .28], -1), .034, k) > .86 - .10 * np.clip((z - .9) / .3, 0, 1)) & (z > .7)
        c.lay(WAX[look], 3.6 + (n - .5), drop, .3).shine(.45, drop)
    q = c.of('brass')
    c.lay(BRASS, 2.0 + 1.6 * air + 1.5 * np.clip(c.n[..., 2], -.3, 1) + (n - .5) * .7, q, .4).shine(.44, q)
    # ---- fire: blue where it starts, white where it is thickest
    q = c.of('burn')
    c.lay(FIRE, np.interp(t, [0, .07, .16, .32, .62, .86, 1], [0, 1.6, 4.2, 5, 4.4, 3, 2]), q, .4).shine(1, q)
    q = c.of('leaf')
    h = np.clip(t * 1.10 - .06, 0, 1)
    wide = .88 * np.interp(h, [0, .06, .20, .34, .50, .70, .88, 1], [.10, .46, .80, .84, .66, .36, .14, .0])
    inn = np.abs(s) / np.maximum(wide, 1e-3)
    c.lay(FIRE, np.where(h < .09, .2, np.interp(inn, [0, .55, .8, 1], [5, 4, 2.4, 1.1])), q, .5).shine(1, q)
    c.clear((inn < 1).astype(float), q)
    return c


def more(a, what, k):
    """The flame has its own weather, and gets what happens to the rest of it a little late."""
    big = dict(walk=1.5, startle=3.0, happy=1.6, upset=.6, talk=1.5).get(what, 1.0)
    n = 1 if a.loop else .5
    for i in (1, 2, 3):
        f = lambda c, p: np.sin(math.tau * (round(c * a.T) * n * a.t / a.T - .16 * i + p))
        back = 9 if what == 'walk' else 0
        a.turn(f'flame_{i}', mul(nod(-back + big * (2.2 * f(1.3, 0) + 1.6 * f(2.9, .3)) * (.5 + .4 * i)), lean(big * (2.4 * f(1.0, .2) + 1.5 * f(3.3, .6)) * (.5 + .4 * i))))
    f = lambda c, p: np.sin(math.tau * (round(c * a.T) * n * a.t / a.T + p))
    tall = 1 + .05 * f(2.1, 0) + .04 * f(4.7, .4)
    if what == 'happy':
        tall = tall + .22 * k
    if what == 'upset':
        tall = tall - .42 * k
    if what == 'startle':
        tall = tall - .55 * k
    a.size('flame_3', (1, 1, tall))
    a.turn('skirt', nod(1.2 * f(.6, 0)))


import plain_acts  # noqa: E402

ACTIONS = plain_acts.Way(RIG, step=.34, time=.84, legs=False, more=more, sway=.8).all()
CLOSE = {'head': ((0, 0, 1.45), .8), 'chest': ((0, 0, 1.1), .8), 'feet': ((0, 0, .15), .7), 'all': ((0, 0, .95), 2.1)}

if __name__ == '__main__':
    import show
    show.main('wax', *sys.argv[1:])
