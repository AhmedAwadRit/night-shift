"""Statue. Marble, on the wooden plinth it never got off. Somebody once mended it with gold and with care;
the left arm would not stay mended, and ends at the wrist with an iron pin in it. Bare toes over the edge
of the plinth. From its good hand hangs a watch that is not its own.

It does not move while you look. So nothing here needs to bend well, only to stand well."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, along, ball, blend, block, chain, clothe, dome, hose, limb, mix, nets, slab, soft, unit  # noqa: E402
from frost import Two  # noqa: E402

STONE, LEAF = 0, 1
MATERIALS = ('emit', 'cut_two_emit')
SLOTS = (('', False), ('', True))
STAND = {'still': {}}
LOOKS = (1, 2, 3)

# ---------------------------------------------------------------- the shape
ROBE = np.array([(0, .015, .345, .250, .232), (0, .010, .50, .238, .212), (.006, .0, .70, .226, .190), (.016, -.004, .88, .212, .168), (.012, .0, 1.00, .188, .148), (.0, .006, 1.13, .150, .118), (-.010, -.004, 1.27, .182, .128), (-.010, .0, 1.375, .190, .112), (-.004, .012, 1.44, .115, .088), (0, .012, 1.50, .058, .058)])
ARM = dict(l=[(.160, .015, 1.380, .064), (.270, .100, 1.395, .057), (.370, .185, 1.465, .047), (.378, .160, 1.620, .044), (.366, .100, 1.800, .034)],
           r=[(-.165, .0, 1.380, .062), (-.250, .035, 1.250, .055), (-.275, .010, 1.115, .046), (-.215, -.165, 1.080, .040), (-.115, -.330, 1.120, .031)])
STUMP, BREAK = V(.369, .112, 1.765), unit(V(-.10, -.22, 1))
PALM = V(-.085, -.375, 1.130)
SKULL = V(0, -.006, 1.630)
SASH = [(-.150, -.030, 1.425, .040), (-.085, -.120, 1.330, .052), (.030, -.150, 1.190, .056), (.165, -.105, 1.055, .058), (.215, .010, 1.000, .056), (.150, .125, 1.060, .054), (.0, .150, 1.200, .052), (-.110, .100, 1.370, .046), (-.150, -.010, 1.430, .040)]
FALL = [(.205, -.050, 1.020, .050), (.248, -.040, .860, .050), (.262, -.020, .660, .052), (.258, -.030, .520, .030)]
FOOT = {'l': (V(.105, -.175, .372), -8), 'r': (V(-.095, -.140, .372), 10)}


def _rows(z):
    i = np.interp(z, ROBE[:, 2], np.arange(len(ROBE)) / (len(ROBE) - 1))
    return along(ROBE, np.ravel(i)).reshape(*np.shape(z), 5)


def folds(a, z):
    """Nine deep ones, and they do not run quite straight."""
    k = np.clip((1.10 - z) / .55, 0, 1)
    w = np.cos(9 * a + 1.2 + 1.1 * np.sin(z * 4.2 + a))
    w = np.sign(w) * np.abs(w) ** .7
    up = np.clip((z - 1.06) / .12, 0, 1) * np.clip((1.42 - z) / .1, 0, 1)
    return .042 * k ** .8 * w + .010 * k * np.cos(17 * a - 2 + 3 * z) + .010 * up * np.cos(13 * a + 5 * z)


def robe(p):
    z = np.clip(p[..., 2], .345, 1.50)
    r = _rows(z)
    x, y = p[..., 0] - r[..., 0], p[..., 1] - r[..., 1]
    a = np.arctan2(x, -y)
    d = (np.sqrt((x / r[..., 3]) ** 2 + (y / r[..., 4]) ** 2) - 1) * np.minimum(r[..., 3], r[..., 4]) * .92 - folds(a, z)
    return np.maximum(d, np.maximum(.350 - p[..., 2], p[..., 2] - 1.50))


def cloth(p):
    """Across a roll of cloth it is ropes, not a sausage."""
    d, t = limb(p, SASH, 40)
    e, u = limb(p, FALL, 14)
    q = d + .012 * np.sin((p[..., 2] * .8 + p[..., 0] * .55 - p[..., 1] * .3) * 100) * (np.abs(d) < .1)
    f = e + .013 * np.sin(p[..., 1] * 95 + p[..., 0] * 40) * (np.abs(e) < .1)
    return blend(q, f, .03)


def body(p):
    d = robe(p)
    d = blend(d, ball(p, (.088, -.165, .735), (.070, .062, .135)), .07)               # the knee it does not stand on
    d = blend(d, cloth(p), .018)
    for s in 'lr':
        a = limb(p, ARM[s])[0]
        if s == 'l':
            rough = .012 * np.sin(p[..., 0] * 210) * np.sin(p[..., 1] * 190)
            a = np.maximum(a, (p - STUMP) @ BREAK + rough)
        d = blend(d, a, .022)
    for s, (at, deg) in FOOT.items():
        t = math.radians(deg)
        ahead = V(math.sin(t), -math.cos(t), 0)
        d = blend(d, limb(p, [(*(at - ahead * .06 + V(0, 0, .045)), .042), (*(at + V(0, 0, .018)), .040), (*(at + ahead * .085), .030)], 8)[0], .02)
    return d


def head(p):
    d = ball(p, SKULL, (.092, .106, .122))
    d = blend(d, ball(p, SKULL + V(0, -.042, -.066), (.060, .060, .058)), .04)
    d = blend(d, limb(p, [(-.004, .014, 1.420, .066), (0, .008, 1.50, .054), (0, .004, 1.56, .056)], 8)[0], .02)
    brow = [(-.066, -.074, 1.652, .012), (-.034, -.102, 1.664, .013), (0, -.104, 1.658, .012), (.034, -.102, 1.664, .013), (.066, -.074, 1.652, .012)]
    d = blend(d, limb(p, brow, 12)[0], .012)
    for k in (-1, 1):
        d = -blend(-d, ball(p, SKULL + V(.036 * k, -.112, .010), (.022, .016, .015)), .010)
        d = blend(d, ball(p, SKULL + V(.036 * k, -.090, .008), (.016, .014, .013)), .004)
    d = blend(d, limb(p, [(0, -.106, 1.652, .010), (0, -.128, 1.615, .014), (0, -.122, 1.598, .015)], 6)[0], .010)
    d = blend(d, limb(p, [(-.026, -.096, 1.566, .010), (0, -.108, 1.570, .012), (.026, -.096, 1.566, .010)], 6)[0], .008)
    q = p - (SKULL + V(0, .020, .024))
    cap = ball(q, (0, 0, 0), (.106, .112, .116)) - .011 * np.sin(q[..., 0] * 88 + 2 * np.sin(q[..., 2] * 40)) * np.sin(q[..., 2] * 84 + 1) * np.cos(q[..., 1] * 70) * 1.6
    edge = (p[..., 2] - 1.672) * .8 + (p[..., 1] + .070) * .75                          # where the curls begin
    return blend(d, np.maximum(cap, -edge), .008)


COLUMN = chain(['hips', 'chest', 'neck', 'head'], [1.02, 1.17, 1.49, 1.57])


def weigh(ps, only=None):
    A = {s: limb(ps, ARM[s]) for s in 'lr'}
    b = np.minimum(robe(ps), cloth(ps))
    o = []
    for i, p in enumerate(ps):
        s = 'l' if p[0] > 0 else 'r'
        d, t = A[s][0][i], A[s][1][i]
        c = COLUMN(p[2] if only else min(p[2], 1.48))
        k = float(soft((t - .04) / .16)) if d < .012 and (b[i] > .006 or t > .3) and p[2] > .98 and not only else 0
        if not k:
            o.append(c)
            continue
        arm = chain([f'arm_{s}_1', f'arm_{s}_2'], [.44, .56])(t)
        q = {n: x * (1 - k) for n, x in c.items()}
        for n, x in arm.items():
            q[n] = q.get(n, 0) + x * k
        o.append(q)
    return o


def chart(p, who=None):
    """0 all that hangs, 1 2 the arms, 3 the head, 4 5 feet."""
    if who is None:
        d = np.stack([np.minimum(robe(p), cloth(p)) - .006, *(limb(p, ARM[s])[0] for s in 'lr')])
        who = d.argmin(0)
        who = np.where((p[:, 2] > 1.5) & (np.abs(p[:, 0]) < .2) & (who == 0), 3, who)
        f = [np.linalg.norm((p - (FOOT[s][0] + V(0, -.02, .01))) * (1, .7, 1), axis=1) for s in 'lr']
        toe = (p[:, 2] < .425) & (p[:, 1] < -.05) & (robe(p) > .008)
        who = np.where(toe, np.where(f[0] < f[1], 4, 5), who)
    u, h, around = np.zeros(len(p)), np.zeros(len(p)), np.zeros(len(p))
    for w in np.unique(who):
        m = who == w
        q = p[m]
        if w in (0, 3):
            r = .235 if w == 0 else .100
            c = V(0, 0, 0) if w == 0 else SKULL
            u[m], h[m], around[m] = np.arctan2(q[:, 0] - c[0], -(q[:, 1] - c[1])) * r, -q[:, 2], math.tau * r
        elif w < 3:
            line = along(ARM['lr'[int(w) - 1]], np.linspace(0, 1, 30))[:, :3]
            i = np.linalg.norm(q[:, None] - line[None], axis=-1).argmin(1)
            T = unit(np.gradient(line, axis=0))[i]
            A = unit(np.cross(T, (.2, .3, 1) if w == 2 else (1, .2, .1)))
            B, o = np.cross(T, A), q - line[i]
            L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
            u[m], h[m], around[m] = np.arctan2((o * A).sum(-1), (o * B).sum(-1)) * .048, L[i] + (o * T).sum(-1), math.tau * .048
        else:
            c = FOOT['lr'[int(w) - 4]][0]
            u[m], h[m] = q[:, 0] - c[0], q[:, 1] - c[1] - .6 * (q[:, 2] - c[2])
    return who, u, h, around


def plinth(fl):
    w = {'hips': 1}
    for i, (s, z0, z1) in enumerate(((.72, .004, .125), (.64, .125, .235), (.56, .235, .345))):
        block(fl, V(0, 0, (z0 + z1) / 2), V(s, s, z1 - z0), w, 'wood', skip='base', step=i)
        # a bead along the top of every step, where hands have been
        e, r = s / 2, .014
        c = [V(-e, -e, z1 - r), V(e, -e, z1 - r), V(e, e, z1 - r), V(-e, e, z1 - r), V(-e, -e, z1 - r)]
        for a, b in zip(c, c[1:]):
            hose(fl, [a, b], r * 1.15, w, 'bead', 5, root=True)
    # From below it is an empty box with somebody's label in it: solid, it looks like something to stand on.
    e, q, u = .36, .305, .115
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        o = [V(-1, -1, 0), V(-1, 1, 0), V(1, 1, 0), V(1, -1, 0)]
        A, B = o[a], o[b]
        slab(fl, [A * e + V(0, 0, .004), B * e + V(0, 0, .004), B * q + V(0, 0, .004), A * q + V(0, 0, .004)], w, 'rim')
        slab(fl, [A * q + V(0, 0, .004), B * q + V(0, 0, .004), B * q + V(0, 0, u), A * q + V(0, 0, u)], w, 'hollow')
    slab(fl, [V(-q, q, u), V(q, q, u), V(q, -q, u), V(-q, -q, u)], w, 'hollow', face='base')
    slab(fl, [V(-.13, -.364, .030), V(.13, -.364, .030), V(.13, -.364, .100), V(-.13, -.364, .100)], w, 'plaque')
    slab(fl, [V(.3635, -.20, .026), V(.3635, .02, .026), V(.3635, .02, .106), V(.3635, -.20, .106)], w, 'sticker')
    for x, y in ((-.29, -.29), (.29, -.29), (.29, .29), (-.29, .29)):
        dome(fl, V(x * 1.14, y * 1.14, .006), (0, 0, -1), .026, w, 'felt', 2, 8, .3, cover=88)


def bits(fl):
    g = fl.rng
    # toes, over the edge
    for s, (at, deg) in FOOT.items():
        t = math.radians(deg)
        k = 1 if s == 'l' else -1
        ahead, side = V(math.sin(t), -math.cos(t), 0), V(math.cos(t), math.sin(t), 0) * k
        for i in range(5):
            r = (.0185, .0145, .014, .013, .0125)[i]
            b = at + side * (-.030 + .0165 * i + (.004 if i else 0)) + ahead * (.080 - .010 * i)
            hose(fl, [b, b + ahead * .040 + V(0, 0, .010), b + ahead * .070 + V(0, 0, -.006), b + ahead * .076 + V(0, 0, -.026)], [r, r * 1.05, r, r * .7], {'hips': 1}, 'stone', 6, part='toe')
    # the good hand: open, a chain over the fingers
    w = {'arm_r_3': 1}
    A = V(*ARM['r'][4][:3])
    hose(fl, [mix(A, PALM, -.3), A, mix(A, PALM, .55), PALM + V(.012, -.012, 0)], [.029, .030, .040, .033], w, 'stone', 8, flat=.55, part='hand')
    for i in range(4):
        b = PALM + V(-.034 + .024 * i, -.006 - .006 * (i in (1, 2)), .004)
        L = (.060, .074, .070, .056)[i]
        d = unit(V(.24 + .06 * i, -1, .12))
        hose(fl, [b, b + d * L * .55 + V(0, 0, .006), b + d * L + V(0, 0, -.016 - .010 * i), b + d * L * 1.12 + V(0, 0, -.040)], [.0135, .0130, .0125, .009], w, 'stone', 6, part='hand')
    hose(fl, [PALM + V(.022, .030, .004), PALM + V(.052, .0, .022), PALM + V(.052, -.036, .032)], [.016, .0145, .010], w, 'stone', 6, part='hand')
    # the pin that held the other one
    hose(fl, [STUMP - BREAK * .02, STUMP + BREAK * .045, STUMP + BREAK * .080 + V(.012, .0, 0)], [.0125, .0115, .0100], {'arm_l_2': 1}, 'iron', 6)
    # moss, where the rain stayed
    for x, y, z, r in ((-.200, -.165, .365, .050), (-.235, -.100, .362, .040), (-.145, -.215, .360, .034), (.205, .175, .366, .046), (.150, .215, .362, .034), (.262, -.290, .240, .032), (.300, .285, .130, .040)):
        dome(fl, V(x, y, z), unit(V(x * .6, y * .6, .5)), r, {'hips': 1}, 'moss', 3, 8, .62, cover=95)


def watch(fl):
    fl.part('watch')
    a = PALM + V(.010, -.060, .010)
    end = V(a[0], a[1] - .004, a[2] - .185)
    w = {'watch': 1}
    hose(fl, [a + V(-.030, .024, .010), a, a + V(0, -.006, -.05), end + V(0, 0, .055)], .0085, w, 'chain', 5, up=(1, 0, 0))
    for k, kind in ((1, 'dial'), (-1, 'back')):
        dome(fl, end, V(.62 * k, -.78 * k, 0), .058, w, kind, 3, 13, .30, cover=90)
    dome(fl, end + V(0, 0, .066), (0, 0, 1), .015, w, 'chain', 3, 6, 1, cover=150)


def build(seed=3):
    fl = Flesh(128, seed)
    v, n, f = nets(body, (-.36, -.42, .33), (.46, .30, 1.84), .0335)
    clothe(fl, v, n, f, chart, weigh, 'stone', mat=STONE, part='body')
    v, n, f = nets(head, (-.15, -.17, 1.44), (.15, .17, 1.80), .0235)
    clothe(fl, v, n, f, lambda p, who=None: chart(p, np.full(len(p), 3)), lambda ps: weigh(ps, True), 'stone', mat=STONE, part='head')
    plinth(fl)
    bits(fl)
    watch(fl)
    return fl


# ---------------------------------------------------------------- bones

def bones():
    A, B = [V(*q[:3]) for q in ARM['l']], [V(*q[:3]) for q in ARM['r']]
    hang = PALM + V(.010, -.060, .010)
    return {'hips': (None, (0, 0, .01), (0, 0, .40)), 'chest': ('hips', (.008, .003, 1.09), (0, 0, 1.40)), 'neck': ('chest', (0, .010, 1.45), (0, .006, 1.53)), 'head': ('neck', (0, .006, 1.53), (0, 0, 1.76)),
            'arm_l_1': ('chest', A[0], A[2]), 'arm_l_2': ('arm_l_1', A[2], A[4]), 'arm_l_3': ('arm_l_2', A[4], A[4] + V(0, -.02, .06)),
            'arm_r_1': ('chest', B[0], B[2]), 'arm_r_2': ('arm_r_1', B[2], B[4]), 'arm_r_3': ('arm_r_2', B[4], PALM + V(.03, -.05, 0)),
            'watch': ('arm_r_3', hang, hang - V(0, .004, .185)), 'hold': (None, (0, -.44, .85), (0, -.44, .95))}


RIG = Two(bones())

# ---------------------------------------------------------------- paint
MARBLES = {1: ('#3e3a62', '#67628a', '#938fb2', '#bab5c8', '#d9d3d4', '#f1ece1', '#fffaf0'),
           2: ('#4c2a40', '#84526a', '#b47e88', '#d8a8a4', '#ecc8bc', '#f8e2d4', '#fff6ec'),
           3: ('#142c30', '#2a5450', '#4c8072', '#7aa892', '#a8ccb4', '#d0e6d0', '#f2fbee')}
GOLD = ('#7a4408', '#d07a0c', '#ffa018', '#ffd060')
WOOD = ('#2e1e18', '#573a2a', '#8d6a4e', '#a9815c', '#c39a6c', '#dcb888')
MOSS = ('#1e3a16', '#3a6a22', '#6fae3c', '#a4d860')
IRON = ('#2a1410', '#5c2a18', '#96481e', '#c87838')

# Where it was broken: a middle, the way the break runs, how far it goes.
CRACKS = [(V(.075, -.080, 1.640), V(.55, .25, .80), .125), (V(.030, -.130, 1.290), V(.80, .10, .62), .200), (V(.225, .0, .760), V(.10, .55, .85), .330), (V(.330, .150, 1.440), V(.75, .45, -.35), .110), (V(-.120, -.180, .620), V(.85, .2, -.5), .260)]


def paint(fl, rays=40, look=1):
    from coat import Coat, dice, noise
    MARBLE = MARBLES[look]                                                  # 2 is rose, 3 is green
    c = Coat(fl, rays)
    P, z, s, t = c.p, c.z, c.s, c.t
    m = c.of('stone')
    n = noise(P, .045, 1)
    v = 2.95 + 4.8 * (c.open - .54) + (n - .5) * .9 + .35 * (noise(P, .22, 2) - .5)
    c.lay(MARBLE, v, m, .5)
    vein = np.abs(noise(P * (1, 1, .55) + V(.3, .1, .2), .20, 6) - .5) + .3 * np.abs(noise(P, .06, 7) - .5)
    c.lay(MARBLE, v - 1.4, m & (vein < .045), .5)
    # two hundred years of rain: it runs down from every edge and takes the shine with it
    a = np.arctan2(c.x, -c.y)
    run = noise(np.stack([a * 6.0, z * .9, 0 * z], -1), .45, 9)
    wet = m & (run > .69) & (z < 1.45) & (c.open > .25)
    c.lay(('#4a4e5c', '#74788a', '#9a9ca8', '#bdbcc0', '#d8d6d2'), v - .9, wet, .6)
    c.shine(np.clip(.08 + .050 * v, .08, .33), m)
    hd = c.of('stone', part='head')
    face = hd & (c.y < -.05)
    q = P - SKULL
    e = face & (np.hypot((np.abs(q[..., 0]) - .036) / .018, (q[..., 2] - .009) / .0125) < 1)
    c.lay(MARBLE, 2.2 + 1.6 * (q[..., 2] > .010), e, .2)
    c.lay(MARBLE, 1.2, face & (np.abs(q[..., 2] + .0625) < .0042) & (np.abs(q[..., 0]) < .027), .2)
    curl = hd & ((q[..., 2] - .042) * .8 + (c.y + .070) * .75 > 0)
    c.lay(MARBLE, v - .5 - 1.3 * (noise(P, .022, 4) > .62), curl, .5)
    # the wrist: what marble is like inside
    br = m & (np.abs((P - STUMP) @ BREAK) < .016) & (np.linalg.norm(P - STUMP, axis=-1) < .06)
    c.lay(('#8a7050', '#c9b28f', '#e8dcc0', '#ffffff'), 1.2 + 2.2 * (noise(P, .012, 8) > .6), br, .6)
    # gold
    for i, (at, way, far) in enumerate(CRACKS):
        d = P - at
        off = np.abs(d @ unit(way) + (noise(P, .07, 30 + i) - .5) * .11 + (noise(P, .022, 40 + i) - .5) * .02)
        near = np.linalg.norm(d, axis=-1) < far * (.8 + .4 * noise(P, .1, 50 + i))
        g = m & near & (off < .0098)
        c.lay(GOLD, 2.0 + 1.0 * (off < .003), g, .3).shine(.95, g)
    # ---- the plinth
    w = c.of('wood')
    grain = noise(np.stack([P @ V(1, 1, 0) * .5, z * 9, c.note('step') * 3], -1), .12, 11)
    c.lay(WOOD, 1.7 + 1.5 * (c.open - .4) + (grain - .5) * 2.0 + .3 * c.note('step'), w, .5).shine(.34, w)
    top = c.of('wood', face='top')
    c.lay(WOOD, 2.6 + (noise(P, .05, 12) - .5) * 1.6, top, .5)
    b = c.of('bead')
    c.lay(WOOD, 3.4 + 1.4 * (c.open - .4) + (noise(P, .05, 13) - .5) * 1.4, b, .5).shine(.40, b)
    q = c.of('rim')
    c.lay(WOOD, 2.6 + (noise(P * (1, 1, 1), .07, 21) - .5) * 1.8, q, .5).shine(.38, q)
    q = c.of('hollow')
    c.lay(('#140c0a', '#24160f', '#38241a', '#523626'), .6 + 1.4 * (noise(P, .09, 22) - .4), q, .5).shine(.10, q)
    u = c.of('hollow', face='base')                                            # what only the floor knows
    lab = u & (np.abs(P[..., 0] - .12) < .11) & (np.abs(P[..., 1] - .02) < .15)
    c.lay(('#7a6c50', '#a89c78', '#d8cca4'), 1.3 + (noise(P, .06, 14) - .5), lab, .4).shine(.30, lab)
    row = (P[..., 1] + .5) / .040
    ink = lab & (np.abs(P[..., 0] - .12) < .085) & (row % 1 < .38) & (dice(np.floor(P[..., 0] / .012) + 77 * np.floor(row), 5) > .25)
    c.flat('#5a3a4a', ink & (P[..., 1] < .10)).shine(.3, ink & (P[..., 1] < .10))
    c.flat('#c8283c', lab & (np.abs(np.hypot(P[..., 0] - .165, P[..., 1] - .125) - .026) < .006))
    q = c.of('plaque')
    c.lay(GOLD, 1.8 + (noise(P, .05, 15) - .5) * 1.4, q, .4).shine(.55, q)
    c.flat('#7a5410', q & (np.abs(s) < .74) & (np.minimum.reduce([np.abs(t - .45), np.abs(t), np.abs(t + .45)]) < .10))
    q = c.of('sticker')
    c.lay(('#a89c78', '#d8cca4', '#f2ead0'), 1.7, q, .3).shine(.42, q)
    c.flat('#c8283c', q & (t > .45)).flat('#4a3a44', q & (t < .2) & (t > -.7) & (np.abs(s) < .8) & (dice(np.floor((s + 1) * 14), 9) > .45))
    c.lay(('#3a4a3c', '#5a7058'), .8, c.of('felt'), .4).shine(.3, c.of('felt'))
    q = c.of('moss')
    c.lay(MOSS, .8 + 2.6 * noise(P, .018, 16) + 1.0 * c.open - .5, q, .6).shine(.42, q)
    q = c.of('iron')
    c.lay(IRON, 1.0 + 2.2 * noise(P, .02, 17) + .5 * c.open, q, .5).shine(.40, q)
    # ---- somebody's watch
    q = c.of('chain', 'back')
    c.lay(GOLD, 1.4 + 1.4 * c.open - 1.2 * (((t * 11) % 1 > .5) & c.of('chain')), q, .4).shine(.70, q)
    q = c.of('dial')
    r, g = np.hypot(s, t), np.arctan2(s, t)
    c.lay(GOLD, 2.2 + .8 * t, q, .3).shine(.8, q)
    f = q & (r < .74)
    c.flat('#fff6dc', f).shine(.95, f)
    c.flat('#2a2030', f & (((np.abs(s) < .10) & (t > -.05) & (t < .55)) | ((np.abs(t) < .10) & (s > -.05) & (s < .40))))
    c.flat('#8a6a30', f & (r > .60) & (np.abs(((g / math.tau * 12) + .5) % 1 - .5) < .16))
    return c


import statue_acts as acts  # noqa: E402

acts.RIG = RIG
ACTIONS = acts.ACTIONS

if __name__ == '__main__':
    import show
    show.main('statue', *sys.argv[1:])
