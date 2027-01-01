"""The tailor. A spider, in a waistcoat of its own making. Eight hands, all of them gloved and none of them
idle: two to talk with, two at its back, two for the work, and two it stands on. Pins in the front, a
cushion on the wrist, the tape round its neck, and the spectacles it needs four pairs of eyes for.

The thread belongs to it in every sense."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, along, chain, dome, grid, hose, mix, slab, turned, unit  # noqa: E402
from motion import Rig, lean, mul, nod, twist  # noqa: E402

MATERIALS, SLOTS, STAND, LOOKS = ('emit', 'cut_two_emit', 'wet_emit'), (('', False), ('', True), ('wet', False)), {'still': {}}, (1, 2)
LEAF, WET = 1, 2
W = lambda *b: {n: 1 / len(b) for n in b}
# its left side; the right is the same. Root, knee, wrist, end of the hand. Knees high: that is what makes it one.
LIMB = {
    'arm_l': [V(.120, -.060, 1.205), V(.400, -.160, 1.110), V(.250, -.360, 1.000), V(.215, -.455, .965)],
    'brm_l': [V(.125, .010, 1.130), V(.555, .020, 1.480), V(.640, -.170, .960), V(.630, -.215, .865)],
    'crm_l': [V(.120, .070, 1.050), V(.500, .300, 1.290), V(.660, .260, .560), V(.655, .225, .470)],
    'leg_l': [V(.095, .020, .860), V(.380, -.090, .930), V(.235, -.020, .100), V(.245, -.125, .030)],
}
THICK = {'arm_l': (.046, .038, .030), 'brm_l': (.042, .034, .026), 'crm_l': (.042, .034, .026), 'leg_l': (.056, .044, .032)}
W_T = chain(['hips', 'chest', 'neck'], [.80, 1.02, 1.27])
HEAD = V(0, -.085, 1.435)


def lathe(fl, rows, weight, kind, seg=14, sx=1.0, **info):
    a = np.linspace(-math.pi, math.pi, seg + 1)
    P = np.array([[c + r * V(math.sin(t) * sx, -math.cos(t), 0) for t in a] for c, r in rows])
    grid(fl, P, weight, kind, np.array([c for c, _ in rows]), **info)


def body(fl):
    # waist to shoulders, all waistcoat
    R = [(V(0, .030, .775), .095), (V(0, .026, .800), .128), (V(0, .016, .880), .126), (V(0, .006, .970), .138), (V(0, .000, 1.070), .160), (V(0, .000, 1.160), .168), (V(0, -.004, 1.230), .146), (V(0, -.014, 1.275), .098), (V(0, -.022, 1.290), .070)]
    lathe(fl, R, lambda p, s, t: W_T(p[2]), 'vest', 16, 1.06)
    lathe(fl, [(R[0][0], .094), (R[0][0] + V(0, 0, -.006), .01)], W('hips'), 'vest', 16, 1.06)
    for k in (1, -1):                                                   # its two points
        slab(fl, [V(.004 * k, -.100, .815), V(.090 * k, -.082, .815), V(.050 * k, -.104, .735), V(.046 * k, -.105, .735)][::k], W('hips'), 'point', LEAF)
        # lapels
        Q = np.array([[V(.022 * k, -.166, 1.060), V(.030 * k, -.172, 1.060)], [V(.030 * k, -.172, 1.120), V(.085 * k, -.160, 1.130)], [V(.048 * k, -.160, 1.195), V(.118 * k, -.132, 1.185)], [V(.066 * k, -.120, 1.262), V(.110 * k, -.095, 1.245)]]) + V(0, -.010, 0)
        grid(fl, Q, lambda p, s, t: W_T(p[2]), 'lapel', (0, .1, 1.15), mat=0)
    for i in range(4):
        dome(fl, V(0, -.128 - .034 * math.sin(i / 3 * 2.2), .845 + .062 * i) + V(0, -.004, 0), (0, -1, .05), .0135, W_T and W('chest' if i > 1 else 'hips'), 'button', 2, 7, .6, cover=90)
    # neck and collar
    hose(fl, [V(0, -.020, 1.275), V(0, -.044, 1.330), HEAD + V(0, .03, -.03)], [.058, .050, .050], chain(['neck', 'head'], [.3, .9]), 'skin', 9)
    lathe(fl, [(V(0, -.022, 1.282), .080), (V(0, -.030, 1.312), .084), (V(0, -.030, 1.318), .074)], W('neck'), 'collar', 12)
    for k in (1, -1):
        slab(fl, [V(.006 * k, -.112, 1.282), V(.050 * k, -.100, 1.262), V(.062 * k, -.092, 1.300), V(.010 * k, -.110, 1.316)][::k], W('neck'), 'collar')
    for k in (1, -1):                                                   # a small bow tie
        slab(fl, [V(.004 * k, -.122, 1.272), V(.052 * k, -.120, 1.250), V(.052 * k, -.120, 1.300), V(.004 * k, -.122, 1.284)][::k], W('neck'), 'tie', back=True, mat=LEAF)
    dome(fl, V(0, -.118, 1.277), (0, -1, 0), .012, W('neck'), 'tie', 2, 7, .8, cover=90)
    # the rest of it, behind: as round as a cushion, with a pattern you would call a brocade
    a = W('abdomen')
    c, d = V(0, .315, .900), unit(V(0, .80, -.42))
    rows = along(np.array([(0, .090, .905, .046), (0, .135, .915, .100), (0, .215, .925, .172), (0, .320, .905, .206), (0, .425, .850, .190), (0, .510, .780, .128), (0, .552, .735, .052)]), np.linspace(0, 1, 11))
    hose(fl, rows[:, :3], rows[:, 3], lambda h: {'hips': max(0, .8 - 9 * h), 'abdomen': min(1, .2 + 9 * h)}, 'belly', 14, up=(0, 0, 1), root=True)
    for k in (1, -1):
        hose(fl, [V(.022 * k, .535, .748), V(.030 * k, .580, .712), V(.022 * k, .605, .680)], [.020, .014, .006], a, 'skin', 5)
    hose(fl, [V(0, .600, .682), V(.03, .62, .50), V(-.01, .58, .32), V(.03, .60, .12), V(.09, .64, .012)], .0052, a, 'thread', 4)


def head(fl):
    w = W('head')
    rows = [(HEAD + V(0, .004, -.110), .028), (HEAD + V(0, 0, -.095), .064), (HEAD + V(0, 0, -.045), .104), (HEAD + V(0, .004, .015), .116), (HEAD + V(0, .012, .070), .098), (HEAD + V(0, .018, .105), .058), (HEAD + V(0, .020, .118), .010)]
    lathe(fl, rows, w, 'face', 14, 1.10)
    # parted in the middle, and down with oil
    a = np.linspace(-math.pi, math.pi, 15)
    P = np.array([[c + r * V(math.sin(t) * 1.12, -math.cos(t), 0) + V(0, 0, -up * (1 + math.cos(t)) * .5 + .018 * math.exp(-(t / .35) ** 2)) for t in a] for c, r, up in ((HEAD + V(0, .008, -.010), .124, -.075), (HEAD + V(0, .012, .060), .114, -.018), (HEAD + V(0, .018, .104), .074, 0), (HEAD + V(0, .020, .128), .020, 0))])
    grid(fl, P, w, 'hair', HEAD)
    # eight eyes: two that you talk to, and the others
    for x, z, r in ((.046, .008, .034), (.100, .022, .021), (.032, .062, .018), (.074, .066, .015)):
        for k in (1, -1):
            o = unit(V(x * k * 1.0, -.100 + .25 * abs(x), z * .35))
            p = HEAD + V(x * k, -.112 * math.sqrt(max(.05, 1 - (x / .136) ** 2)) * (1 - .22 * (z > .05)) + .004, z)
            dome(fl, p, o, r, w, 'eye', 4, 10, .75, cover=100, mat=WET, big=r)
    # half-moons on the first two
    for k in (1, -1):
        c = HEAD + V(.046 * k, -.152, .002)
        hose(fl, [c + .041 * V(math.cos(t), 0, math.sin(t)) for t in np.linspace(math.pi, math.tau, 8)] + [c + V(-.041, 0, 0)], .0050, w, 'gold', 4)
        hose(fl, [c + V(.040 * k, 0, 0), HEAD + V(.126 * k, -.05, .010)], .0045, w, 'gold', 4)
        # what it says good evening with: a moustache, if you like
        q = [HEAD + V(.010 * k, -.108, -.052), HEAD + V(.040 * k, -.128, -.060), HEAD + V(.062 * k, -.122, -.092), HEAD + V(.040 * k, -.120, -.128)]
        hose(fl, q, [.016, .021, .016, .002], W(f'jaw_{"l" if k > 0 else "r"}'), 'fang', 6, mat=WET)
    hose(fl, [HEAD + V(-.008, -.153, .004), HEAD + V(.008, -.153, .004)], .0050, w, 'gold', 4)


def hand(fl, L, name, kind):
    """A glove: a palm, four fingers and a thumb. On the floor it stands on its fingers."""
    w = W(f'{name}_3')
    d = unit(L[3] - L[2])
    side = unit(np.cross(d, V(0, 0, 1)) if abs(d[2]) < .8 else V(0, 1, 0))
    n = np.cross(side, d)
    if kind == 'leg':
        side, n = V(1, 0, 0), V(0, 0, 1)
    c = L[2]
    size = 1.15 if kind == 'leg' else 1.0
    hose(fl, [c - d * .020, c + d * .012, c + d * .050 * size, c + d * .078 * size], [.030, .034, .043 * size, .034 * size], w, 'glove', 7, flat=.62, up=n, root=True)
    hose(fl, [c - d * .024, c - d * .006], [.040, .041], w, 'cuff', 8, root=True)
    curl = -.016 if kind != 'leg' else .006
    for i, (x, ln) in enumerate(((-.034, .070), (-.012, .086), (.012, .084), (.034, .066))):
        ln *= size * 1.15
        o = c + d * .066 * size + side * x * size
        sp = side * x * (1.1 if kind == 'leg' else .5)
        hose(fl, [o, o + d * ln * .5 + sp * .5 + n * .006, o + d * ln + sp - n * curl * -1.2], [.0135 * size, .0135 * size, .0085 * size], w, 'glove', 5)
    o = c + d * .026 + side * .034
    hose(fl, [o, o + side * .028 + d * .026 - n * .008, o + side * .030 + d * .064 - n * .016], [.0140, .0130, .0085], w, 'glove', 5)


def limbs(fl):
    for name, L in LIMB.items():
        kind = name[:3]
        r = THICK[name]
        w = lambda h, name=name: {f'{name}_1': 1.0} if h < .46 else {f'{name}_1': .5, f'{name}_2': .5} if h < .54 else {f'{name}_2': 1.0}
        # shirt-sleeve to the knee, then the leg itself, thin, with hairs on it
        P = [L[0], mix(L[0], L[1], .30), mix(L[0], L[1], .62)]
        d = unit(L[1] - L[0])
        hose(fl, P + [mix(L[0], L[1], .70)], [r[0] * 1.25, r[0] * 1.55, r[0] * 1.30, r[0] * .95], W(f'{name}_1'), 'sleeve', 8, root=True)
        hose(fl, [mix(L[0], L[1], .67), mix(L[0], L[1], .73)], [r[0] * 1.15, r[0] * 1.15], W(f'{name}_1'), 'garter', 8, root=True)
        k = mix(L[1], (L[0] + L[2]) / 2, -.06)
        line = [mix(L[0], L[1], .68), mix(L[0], L[1], .9), k, mix(L[1], L[2], .12), mix(L[1], L[2], .5), L[2]]
        hh = np.array([0, .2, .34, .44, .7, 1.0])
        ww = lambda h, name=name: {f'{name}_1': 1.0} if h < .22 else {f'{name}_1': .5, f'{name}_2': .5} if h < .42 else {f'{name}_2': 1.0}
        hose(fl, line, [r[1], r[1] * 1.05, r[1] * 1.22, r[1] * 1.02, r[2], r[2] * .92], ww, 'skin', 7)
        for i, t in enumerate(np.linspace(.10, .88, 8)):                   # hairs
            p = mix(L[1], L[2], t)
            e = unit(L[2] - L[1])
            o = unit(turned(np.cross(e, V(0, 1, .2)), e, 67 * i + 20))
            s = unit(np.cross(e, o)) * .005
            q = p + o * r[2] * .8
            slab(fl, [q - s, q + s, q + o * .052 + e * .030 + s * .2, q + o * .052 + e * .030 - s * .2], W(f'{name}_2'), 'hair_leg', LEAF, back=True)
        hand(fl, L, name, kind)


def tools(fl):
    """One of each, so these do not come in pairs."""
    # the tape
    t = [V(.112, -.150, .960), V(.108, -.176, 1.080), V(.112, -.150, 1.190), V(.098, -.060, 1.285), V(.060, .060, 1.300), V(-.060, .060, 1.300), V(-.098, -.060, 1.285), V(-.112, -.150, 1.190), V(-.108, -.176, 1.080), V(-.110, -.150, .900), V(-.112, -.140, .830)]
    q = along(np.array(t), np.linspace(0, 1, 22))
    d = unit(np.gradient(q, axis=0))
    o = unit(np.stack([q[:, 0] * .6, np.where(q[:, 1] < .0, -1.0, .8), np.where(q[:, 2] > 1.26, 1.4, .1)], -1))
    s = unit(np.cross(d, o)) * .0155
    P = np.stack([q - s + o * .010, q + s + o * .010], 1)
    grid(fl, P, lambda p, a, b: W_T(p[2]), 'tape', normals=np.stack([o, o], 1), mat=LEAF)
    # pins in the lapel
    for i in range(5):
        p = V(.066 + .010 * i, -.172 + .006 * i, 1.118 + .020 * i)
        hose(fl, [p + V(-.014, -.004, -.006), p + V(.016, -.010, .006)], .0034, W('chest'), 'pin', 4)
        dome(fl, p + V(.017, -.011, .007), (0, -1, 0), .0080, W('chest'), 'bead', 2, 6, 1, cover=150, n=i)
    # the cushion on one wrist, and what is in it
    L = LIMB['brm_l']
    c = mix(L[1], L[2], .88)
    e = unit(L[2] - L[1])
    dome(fl, c + V(.014, -.020, 0), (.5, -1, .1), .047, W('brm_l_2'), 'cushion', 3, 9, .75, cover=100)
    for i in range(6):
        o = unit(V(.5 + .5 * math.cos(i * 1.05), -1, .1 + .6 * math.sin(i * 1.05)))
        p = c + V(.014, -.020, 0) + o * .036
        hose(fl, [p, p + o * .034], .0032, W('brm_l_2'), 'pin', 4)
        dome(fl, p + o * .036, o, .0078, W('brm_l_2'), 'bead', 2, 6, 1, cover=150, n=i)


def shears(fl):
    """The scissors, in the lowest right hand."""
    L = [p * V(-1, 1, 1) for p in LIMB['crm_l']]
    d = unit(L[3] - L[2])
    c = L[2] + d * .085
    w = W('crm_r_3')
    x = V(0, 1, 0)
    for k in (1, -1):
        tip = c + d * .235 + x * .020 * k
        slab(fl, [c - x * .012 * k, c + x * .016 * k, tip + x * .002, tip - x * .002][::k], w, 'steel', LEAF, back=True)
        r = c - d * .052 - x * .030 * k
        hose(fl, [r + .028 * (x * math.cos(t) + d * math.sin(t)) for t in np.linspace(0, math.tau, 10)], .0070, w, 'grip', 5)
    dome(fl, c + V(.006, 0, 0), (1, 0, 0), .011, w, 'bead', 2, 6, .5, cover=90, n=9)
    dome(fl, c - V(.006, 0, 0), (-1, 0, 0), .011, w, 'bead', 2, 6, .5, cover=90, n=9)
    # a needle in the highest, and its thread to the spool end of itself
    L = [p * V(-1, 1, 1) for p in LIMB['brm_l']]
    c = L[3] + V(.01, -.030, -.020)
    hose(fl, [c + V(.10, -.060, .050), c + V(-.060, .030, -.030)], [.0044, .0030], W('brm_r_3'), 'pin', 4)
    hose(fl, [c + V(.10, -.060, .050), c + V(.22, -.020, -.12), c + V(.330, .050, -.130)], .0048, chain(['brm_r_3', 'chest'], [.2, .95]), 'thread', 4)


def build(seed=6):
    fl = Flesh(128, seed)
    body(fl)
    head(fl)
    limbs(fl)
    with fl.other_side():
        limbs(fl)
    tools(fl)
    shears(fl)
    return fl


def bones():
    b = {'hips': (None, (0, .025, .82), (0, .010, 1.00)), 'chest': ('hips', (0, .010, 1.00), (0, -.010, 1.25)), 'neck': ('chest', (0, -.018, 1.26), (0, -.060, 1.36)), 'head': ('neck', (0, -.060, 1.36), (0, -.070, 1.56)),
         'abdomen': ('hips', (0, .095, .905), (0, .50, .80)), 'jaw_l': ('head', HEAD + V(.018, -.105, -.050), HEAD + V(.040, -.120, -.120)), 'hold': (None, (0, -.44, .85), (0, -.44, .95))}
    for n, L in LIMB.items():
        p = 'hips' if n == 'leg_l' else 'chest'
        b |= {f'{n}_1': (p, L[0], L[1]), f'{n}_2': (f'{n}_1', L[1], L[2]), f'{n}_3': (f'{n}_2', L[2], L[3])}
    return b


RIG = Rig(bones())

SKIN = {1: ('#0c0a12', '#1a1622', '#2c2636', '#463e50', '#6a6070', '#9a90a0'), 2: ('#160c08', '#2a1810', '#442a1c', '#64422e', '#8e6448', '#bc9470')}
VEST = {1: ('#2a1a08', '#54360e', '#86601a', '#b88a2c', '#deb450', '#f6dc94'), 2: ('#0c201e', '#163a36', '#245c54', '#3c8476', '#6cb0a0', '#aadccc')}
SHIRT = ('#5a6478', '#8890a4', '#b4bac6', '#dadcdc', '#f6f4ea')
LINES = ('#1c1830', '#322c4c', '#4c4468', '#6e668a', '#9a92b2')
GLOVE = ('#7a7a80', '#a6a6a4', '#cfcdc2', '#eceade', '#fdfcf4')
TAPE = ('#a87c10', '#dcae22', '#f8d848', '#fff09a')
GOLD = ('#5a3a0c', '#a47420', '#e0ae40', '#fce898')


def paint(fl, rays=40, look=1):
    from coat import Coat, dice, noise
    c = Coat(fl, rays)
    P, z, s, t = c.p, c.z, c.s, c.t
    n, big = noise(P, .030, 1), noise(P, .14, 2)
    air = c.open - .55
    q = c.of('vest')
    v = 2.3 + 2.0 * air + (big - .5) * .7
    c.lay(VEST[look], v, q, .4).shine(.34, q)
    a = np.arctan2(c.x, -c.y)
    c.lay(VEST[look], v + 1.1, q & ((np.floor(a * 20 / 2) + np.floor(z * 128 / 3)) % 2 == 0) & (np.abs((a * 10) % 1 - .5) < .25), .3)
    back = q & (np.abs(a) > 1.45)
    c.lay(LINES, 1.8 + 1.8 * air + (n - .5), back, .4).shine(.30, back)
    c.lay(LINES, 3.4, back & (np.abs((z / .045) % 1 - .5) < .1) & (np.abs((a * 7) % 1 - .5) < .2), .3)
    c.lay(VEST[look], v - 1.6, q & (np.abs(c.x) < .006) & (c.y < 0), .2)
    open_ = q & (c.y < 0) & (np.abs(c.x) < .010 + .52 * np.clip(z - 1.085, 0, 1))
    c.lay(SHIRT, 3.0 + 1.6 * air, open_, .4).shine(.44, open_)
    q = c.of('point')
    c.lay(VEST[look], 2.0 + air, q, .4).shine(.34, q)
    q = c.of('lapel')
    c.lay(LINES, 2.0 + 2 * air + (n - .5), q, .4).shine(.34, q)
    q = c.of('button', 'gold')
    c.lay(GOLD, 1.7 + 1.2 * t * (c.of('button')) + 1.0 * np.clip(c.n[..., 2], 0, 1), q, .3).shine(.55, q)
    q = c.of('collar', 'cuff')
    c.lay(SHIRT, 3.3 + 1.6 * air, q, .4).shine(.48, q)
    q = c.of('tie')
    c.lay(('#3c0c1c', '#701830', '#a82c48', '#dc5c70'), 1.6 + 1.5 * air + .8 * t, q, .4).shine(.42, q)
    # skin, finely haired
    q = c.of('skin')
    c.lay(SKIN[look], 2.3 + 2.0 * air + (n - .5) * .7 + .8 * (((t * 9) % 1) < .22), q, .5).shine(.34, q)
    q = c.of('hair_leg')
    c.lay(SKIN[look], 3.4 + t, q, .3).shine(.34, q)
    q = c.of('face')
    c.lay(SKIN[look], 3.1 + 2.0 * air + (big - .5) * .8, q, .5).shine(.38, q)
    q = c.of('hair')
    c.lay(('#06060c', '#12121c', '#262838', '#4c5068', '#8a90ac'), 1.2 + 1.2 * air + 2.4 * (np.abs(((a if False else np.arctan2(c.x, -c.y + .0)) * 2.2) % 1 - .5) < .10) * (c.n[..., 2] > .2) + .8 * np.clip(c.n[..., 2], 0, 1), q, .4).shine(.40, q)
    q = c.of('fang')
    c.lay(('#0a080c', '#201820', '#4a2c30', '#a85c48'), 1.0 + 2.2 * t, q, .4).shine(.42, q)
    # eyes: dark, wet, each with the shop's lamp in it
    q = c.of('eye')
    r = np.hypot(s, t)
    c.lay(('#020204', '#0a0a14', '#241a3c', '#4c3a78'), .6 + 2.2 * np.clip(-t, 0, 1) * (r < .9), q, .4).shine(.55, q)
    L = q & (np.hypot(s + .26, t - .34) < .25)
    c.flat('#fff8dc', L).shine(1, L)
    L = q & (np.hypot(s - .30, t + .34) < .13)
    c.flat('#b49ce0', L).shine(.9, L)
    # the cushion behind: black velvet, and a pattern
    q = c.of('belly')
    u = np.abs(((s * 2) % 1) * 2 - 1)                                           # 0..1 round from the top or bottom
    top = np.clip(c.n[..., 2], -1, 1)
    c.lay(SKIN[look], 1.8 + 1.6 * air + (big - .5) + .6 * top, q, .5).shine(.32, q)
    x = np.abs(c.x)
    w = .050 + .040 * np.cos(t * 30)
    pat = q & (top > .05) & (np.abs(x - w) < .013) & (t > .14) & (t < .92)
    c.lay(VEST[look], 3.4 + (n - .5), pat, .3).shine(.50, pat)
    pat = q & (top > .05) & (x < .020 + .016 * np.cos(t * 30 + 3)) & (t > .16) & (t < .88)
    c.lay(('#701830', '#a82c48', '#dc5c70'), 1 + n, pat, .3).shine(.45, pat)
    dots = q & (top > -.5) & (np.abs(x - .145) < .012) & ((t * 11) % 1 < .42) & (t > .2) & (t < .8)
    c.lay(VEST[look], 4, dots, .3).shine(.45, dots)
    # shirt-sleeves with the stripes of the suit
    q = c.of('sleeve')
    c.lay(SHIRT, 2.5 + 2.0 * air + (n - .5) * .5, q, .4).shine(.42, q)
    c.lay(LINES, 2.2 + 1.4 * air, q & (((s * 9) % 1) < .30), .3)
    q = c.of('garter')
    c.lay(('#3c0c1c', '#701830', '#a82c48', '#dc5c70'), 1.8 + 1.5 * air, q, .4).shine(.40, q)
    q = c.of('glove')
    c.lay(GLOVE, 2.9 + 2.0 * air + (n - .5) * .5, q, .4).shine(.50, q)
    q = c.of('tape')
    c.lay(TAPE, 1.9 + 1.0 * air, q, .3).shine(.55, q)
    m = np.floor(t * 130)
    c.lay(('#20180c', '#5a4410'), .4, q & (m % 2 == 0) & (s > np.where(m % 10 == 0, -.6, .1)), .2)
    q = c.of('pin', 'steel')
    c.lay(('#4c5a68', '#8c9ca8', '#ccd8dc', '#ffffff'), 2.0 + 1.2 * s, q, .4).shine(.6, q)
    q = c.of('grip')
    c.lay(('#101014', '#26262e', '#50505c'), 1.4 + air, q, .3).shine(.35, q)
    q = c.of('bead')
    k = c.note('n').astype(int) % 5
    for i, h in enumerate(('#e04a3c', '#f4f0e0', '#4c9ad0', '#f0c030', '#c8d0d8')):
        c.flat(h, q & (k == i)).shine(.6, q & (k == i))
    q = c.of('cushion')
    c.lay(('#3c0c1c', '#701830', '#a82c48', '#dc5c70'), 2.0 + 1.4 * air - 1.2 * (np.abs((np.arctan2(t, s) * 3 / math.pi) % 1 - .5) > .42), q, .4).shine(.42, q)
    q = c.of('thread')
    c.lay(('#a8a498', '#e4e0d0', '#ffffff'), 1.6, q, .3).shine(.8, q)
    return c


def more(a, what, k):
    """The hands that are not in the conversation get on with something."""
    n = 1 if a.loop else .5
    f = lambda c, p: np.sin(math.tau * (max(1, round(c * a.T)) * n * a.t / a.T + p))
    big = dict(walk=.6, startle=.5, upset=.25, mop=1.2).get(what, 1.0)
    for i, (arm, hz, far) in enumerate((('brm', .55, .060), ('crm', .36, .050))):
        for s, o, p in (('l', 1, 0), ('r', -1, .37)):
            g = a.rig
            R, T = a.carried('chest')
            at = g.head[g.i[f'{arm}_{s}_3']] + np.stack([o * far * .6 * f(hz, p) * big, -far * (1 + f(hz * 2, p + .2)) * big * .8, far * f(hz, p + .3) * big], -1)
            if what == 'startle':
                at = at + np.stack([.16 * o * k, .05 * k, .34 * k], -1)
            elif what == 'happy':
                at = at + np.stack([.05 * o * k, -.12 * k, (.24 + .10 * f(1.2, p)) * k], -1)
            elif what == 'upset':
                at = at + np.stack([-.26 * o * k, -.06 * k, -.10 * k], -1)
            elif what == 'sit' and arm == 'crm':
                at = at + np.array([.02 * o, -.20, .32])
            elif what == 'own':                                      # measures you, by eye and by hand
                at = at + np.stack([-.16 * o * k, -.30 * k, (.24 if arm == 'brm' else .30) * k + .10 * o * np.sin(math.tau * .5 * a.t) * k], -1)
            a.reach(f'{arm}_{s}_1', f'{arm}_{s}_2', np.einsum('fij,fj->fi', R, at) + T)
            a.turn(f'{arm}_{s}_3', mul(nod(10 * f(hz * 2, p) * big), lean(8 * f(hz, p + .4) * big)))
    a.turn('abdomen', mul(nod(3 * f(.5, 0) + (14 * k if what == 'startle' else 0) - (8 if what == 'sit' else 0)), twist(4 * f(.33, .2) + (7 * f(1, 0) if what == 'walk' else 0))))
    chew = 9 * (1 + f(1.0, 0)) * (1.8 if what == 'talk' else .5)
    a.turn('jaw_l', lean(chew))
    a.turn('jaw_r', lean(-chew))


import plain_acts  # noqa: E402

ACTIONS = plain_acts.Way(RIG, step=.56, time=.92, feet=.12, more=more, take=(.08, -.47, .98), seat=.62).all()
CLOSE = {'head': ((0, -.12, 1.42), .55), 'chest': ((0, 0, 1.1), .8), 'feet': ((.2, 0, .15), .6), 'all': ((0, 0, .9), 2.1)}

if __name__ == '__main__':
    import show
    show.main('tailor', *sys.argv[1:])
