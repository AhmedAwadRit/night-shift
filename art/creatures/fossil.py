"""Fossil. A small hunter made of bones and nothing else: back level, tail carried out behind, head low,
arms about what you'd expect. Amber, and light comes through it. The museum's wire is still round its
neck with a card on it, which it keeps reading. Three bones of the tail are plaster: those were lost.

Every bone is laid by hand and belongs to one joint, so nothing ever bends that is bone. The gaps are
as important as what is there: between two ribs you must be able to see the shop."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, along, ball, blend, chain, clothe, dome, hose, limb, mix, nets, slab, soft, unit  # noqa: E402
from frost import Two  # noqa: E402

BONE, LEAF = 0, 1
MATERIALS = ('emit', 'two_emit')
SLOTS = (('', False), ('', True))
STAND = {'still': {}}
LOOKS = (1, 2, 3)

# ---------------------------------------------------------------- where the bones are
HIP = V(0, .080, .950)
BACK = [(0, .170, .945), (0, .060, .965), (0, -.080, 1.000), (0, -.220, 1.015), (0, -.350, 1.000), (0, -.440, .985)]
NECK = [(0, -.440, .985), (0, -.545, 1.020), (0, -.625, 1.120), (0, -.640, 1.245), (0, -.605, 1.355), (0, -.610, 1.435)]
TAIL = [(0, .170, .945), (0, .360, .925), (0, .560, .930), (.01, .780, .965), (.02, .985, 1.010), (.02, 1.170, 1.040)]
SKULL = V(0, -.625, 1.462)                                                        # where the head sits on the neck
_p = math.radians(13)
BIG = 1.22                                                                        # a head for its size
DOWN = np.array([[1, 0, 0], [0, math.cos(_p), -math.sin(_p)], [0, math.sin(_p), math.cos(_p)]])      # the head looks down a little
ARM = {s: [V(.105 * k, -.395, .900), V(.150 * k, -.330, .765), V(.120 * k, -.505, .745), V(.085 * k, -.590, .775)] for s, k in (('l', 1), ('r', -1))}
LEG = {s: [V(.095 * k, .075, .905), V(.150 * k, -.165, .640), V(.135 * k, .120, .330), V(.140 * k, -.010, .050)] for s, k in (('l', 1), ('r', -1))}


def skull(p):
    """Of the head as it lies level: nose to -Y, the neck at the origin."""
    return SKULL + np.asarray(p, float) * BIG @ DOWN.T


def of_skull(p):
    return (np.asarray(p, float) - SKULL) @ DOWN / BIG


def head_field(q):
    p = of_skull(q)
    w = p * (1.28, 1, 1)
    d = limb(w, [(0, .045, .020, .070), (0, -.060, .038, .080), (0, -.160, .022, .062), (0, -.290, .000, .044), (0, -.385, -.012, .034)], 20)[0]
    d = blend(d, ball(p, (0, .060, .035), (.082, .045, .062)), .03)
    for k in (-1, 1):
        d = blend(d, limb(p, [(.058 * k, -.150, .062, .012), (.066 * k, -.080, .092, .019), (.060 * k, -.010, .090, .015)], 8)[0], .014)       # a brow
        d = blend(d, limb(p, [(.060 * k, -.200, -.030, .015), (.070 * k, -.080, -.034, .016), (.074 * k, .055, -.040, .020)], 8)[0], .016)       # the cheek
        for at, r in (((.074 * k, -.055, .040), (.040, .033, .032)), ((.066 * k, -.165, .018), (.030, .047, .026)), ((.076 * k, .030, .022), (.034, .024, .036)), ((.036 * k, -.345, .012), (.018, .018, .012))):
            d = -blend(-d, ball(p, at, r), .008)
    return np.maximum(d, -.052 - p[..., 2]) * BIG


def bone(fl, a, b, r, w, **info):
    """A long bone: a knob, a waist, a knob."""
    a, b = V(*a), V(*b)
    t = np.array([0, .10, .28, .55, .80, .93, 1])
    k = np.array([.80, 1.0, .66, .56, .68, .98, .72])
    q = np.array([mix(a, b, x) for x in t])
    hose(fl, q, r * k, w, 'bone', info.pop('seg', 7), up=(.3, .2, 1), root=True, **info)


def vertebra(fl, at, d, L, r, w, spine=0.0, side=0.0, chevron=0.0, **info):
    """A spool, a fin on its back, wings, and under the tail a small fork."""
    d = unit(d)
    x = V(1, 0, 0)
    up = unit(np.cross(x, d))
    up *= np.sign(up[2] + .3 * up[1] + 1e-6)
    hose(fl, [at - d * L * .50, at - d * L * .36, at, at + d * L * .36, at + d * L * .50], np.array([.86, 1.0, .70, 1.0, .86]) * r, w, 'bone', 7, up=up, root=True, part='spool', **info)
    if spine:
        b = at + up * r * .5 + d * L * .05
        hose(fl, [b, b + up * spine * .55 + d * L * .10, b + up * spine + d * L * .22], [L * .24, L * .22, L * .25], w, 'bone', 5, flat=.40, up=x, part='fin', **info)
    if side:
        for k in (-1, 1):
            hose(fl, [at + x * k * r * .5, at + x * k * (r + side) + up * side * .2], [r * .42, r * .26], w, 'bone', 5, up=up, part='wing', **info)
    if chevron:
        hose(fl, [at - up * r * .5, at - up * (r + chevron) + d * chevron * .55], [r * .40, r * .30], w, 'bone', 5, up=x, part='fin', **info)


def spine(fl):
    # Back
    T = np.linspace(.03, .97, 9)
    P = along([(*q, 0) for q in BACK], T)[:, :3]
    D = np.gradient(P, axis=0)
    wb = chain(['hips', 'chest'], [.25, .60])
    for i, (p, d, t) in enumerate(zip(P, D, T)):
        vertebra(fl, p, d, .064, .036, wb(t), spine=.088 - .02 * abs(t - .4), side=.022)
    # Neck, longer than you would think
    T = np.linspace(.07, .95, 8)
    P = along([(*q, 0) for q in NECK], T)[:, :3]
    D = np.gradient(P, axis=0)
    wn = chain(['chest', 'neck', 'neck_2', 'head'], [.0, .28, .68, 1.0])
    for p, d, t in zip(P, D, T):
        vertebra(fl, p, d, .076, .034 - .004 * t, wn(t), spine=.034, side=.016)
    # Tail. Three of these are not its own.
    n = 19
    T = np.linspace(.03, .985, n)
    P = along([(*q, 0) for q in TAIL], T)[:, :3]
    D = np.gradient(P, axis=0)
    wt = chain([f'tail_{i}' for i in range(1, 10)], (np.arange(9) + .5) / 9)
    for i, (p, d, t) in enumerate(zip(P, D, T)):
        r = .036 * (1 - t) + .0135
        vertebra(fl, p, d, .056 - .004 * t, r, wt(t), spine=max(0, .070 * (1 - 1.7 * t)), side=max(0, .034 * (1 - 1.9 * t)), chevron=max(0, .078 * (1 - 1.35 * t)) if i > 0 else 0, plaster=i in (6, 7, 12))


def cage(fl):
    """Seven pairs, each its own hoop, and what holds them together in front."""
    n = 7
    Y = np.linspace(-.060, -.420, n)
    for i, y in enumerate(Y):
        t = i / (n - 1)
        top = along([(*q, 0) for q in BACK], np.array([np.interp(-y, [-.17, -.06, .08, .22, .35, .44], np.linspace(0, 1, 6))]))[0][:3]
        L = (.205, .270, .305, .315, .300, .250, .190)[i]
        W = (.105, .135, .150, .152, .142, .120, .092)[i]
        for k in (-1, 1):
            q = [top + V(.022 * k, 0, -.004), top + V(W * .78 * k, .014, -.018), top + V(W * k, .034, -L * .34), top + V(W * .92 * k, .046, -L * .68), top + V(W * .52 * k, .040, -L * .95), top + V(W * .30 * k, .024, -L)]
            hose(fl, along([(*a, 0) for a in q], np.linspace(0, 1, 9))[:, :3], np.array([.017, .0165, .016, .0155, .015, .0145, .014, .013, .0115]), {'ribs': 1}, 'bone', 5, up=(0, 1, 0), root=True, part='rib', which=i)
    # shoulder blades, wishbone
    for s, k in (('l', 1), ('r', -1)):
        hose(fl, [(.112 * k, -.170, 1.010), (.140 * k, -.260, .975), (.136 * k, -.350, .925), (.108 * k, -.410, .885)], [.020, .027, .025, .034], {'chest': 1}, 'bone', 6, flat=.55, up=(1, 0, 0), root=True, part='blade')
    hose(fl, [(.105, -.415, .890), (.050, -.455, .850), (0, -.465, .835), (-.050, -.455, .850), (-.105, -.415, .890)], .014, {'chest': 1}, 'bone', 5, up=(0, 1, 0), root=True, part='blade')
    # hips: the long blade, and the two that point down: one with a boot on it
    for k in (-1, 1):
        w = {'hips': 1}
        hose(fl, [(.052 * k, .235, .930), (.074 * k, .150, .975), (.082 * k, .060, .985), (.074 * k, -.040, .975), (.056 * k, -.105, .940)], [.030, .056, .064, .056, .026], w, 'bone', 8, flat=.34, up=(1, 0, 0), root=True, part='blade')
        dome(fl, V(.088 * k, .075, .915), (k, 0, 0), .048, w, 'socket', 3, 9, .5, cover=88)
        hose(fl, [(.060 * k, .020, .900), (.040 * k, -.050, .790), (.018 * k, -.105, .690)], [.034, .021, .020], w, 'bone', 6, up=(1, 0, 0), part='blade')
        hose(fl, [(.058 * k, .130, .895), (.034 * k, .215, .790), (.014 * k, .285, .705)], [.030, .018, .015], w, 'bone', 6, up=(1, 0, 0), part='blade')
    hose(fl, [(0, -.165, .672), (0, -.105, .672), (0, -.040, .690)], [.018, .032, .020], {'hips': 1}, 'bone', 6, up=(1, 0, 0), root=True, part='blade')


def head(fl):
    v, n, f = nets(head_field, (-.14, -1.16, 1.26), (.14, -.46, 1.68), .0245)

    def chart(p, who=None):
        q = of_skull(p)
        a = np.arctan2(q[:, 0], q[:, 2] - .010)
        return np.zeros(len(p)), a * .070 * BIG, q[:, 1] * BIG, np.full(len(p), math.tau * .070 * BIG)
    clothe(fl, v, n, f, chart, lambda ps: [{'head': 1}] * len(ps), 'skull', mat=BONE)
    for s, k in (('l', 1), ('r', -1)):
        dome(fl, skull((.040 * k, -.056, .040)), V(k, -.30, -.12) @ DOWN.T, .0320, {f'ember_{s}': 1}, 'ember', 3, 8, .9, cover=95)
        # teeth: a lot of good they did
        for i in range(8):
            t = i / 7
            at = skull((k * (.058 - .036 * t ** 1.6), -.110 - .270 * t, -.040 + .012 * t))
            L = (.034, .046, .050, .044, .056, .040, .048, .032)[i]
            hose(fl, [at + V(0, 0, .010), at + V(0, .006, -L * BIG)], [.0155, 0], {'head': 1}, 'tooth', 4, up=(1, 0, 0))
        jaw = [skull(q) for q in ((.066 * k, .055, -.062), (.066 * k, -.050, -.088), (.050 * k, -.180, -.092), (.030 * k, -.300, -.086), (.004 * k, -.372, -.074))]
        hose(fl, along([(*q, 0) for q in jaw], np.linspace(0, 1, 7))[:, :3], np.array([.022, .029, .025, .021, .020, .021, .018]) * BIG, {'jaw': 1}, 'bone', 6, flat=1.25, up=(1, 0, 0), root=True, part='jaw')
        for i in range(6):
            t = i / 5
            at = skull((k * (.050 - .036 * t ** 1.4), -.150 - .205 * t, -.072 + .006 * t))
            hose(fl, [at, at + V(0, -.004, (.036, .042, .034, .044, .036, .030)[i] * BIG)], [.0140, 0], {'jaw': 1}, 'tooth', 4, up=(1, 0, 0))


def limbs(fl):
    for s, k in (('l', 1), ('r', -1)):
        A, B, C, D = ARM[s]
        bone(fl, A, B, .0235, {f'arm_{s}_1': 1})
        bone(fl, B + V(.008 * k, 0, .008), C, .0170, {f'arm_{s}_2': 1}, seg=6)
        bone(fl, B + V(-.010 * k, .006, -.010), C + V(-.006 * k, 0, -.012), .0130, {f'arm_{s}_2': 1}, seg=5)
        for j, (dx, dz) in enumerate(((.020, .010), (-.018, -.004))):                 # two claws. Two.
            e = D + V(dx * k, 0, dz)
            hose(fl, [C, mix(C, e, .55) + V(0, 0, .010), e, e + V(-.004 * k, -.040, -.022), e + V(-.008 * k, -.050, -.060)], [.0150, .0115, .0140, .0125, 0], {f'arm_{s}_3': 1}, 'claw', 5, up=(1, 0, 0), root=True)
        H, K, F, T = LEG[s]
        w = {n: {f'leg_{s}_{n}': 1} for n in (1, 2, 3)}
        bone(fl, H, K, .050, w[1], seg=8)
        bone(fl, K, F, .040, w[2], seg=8)
        bone(fl, K + V(.034 * k, .020, -.03), mix(K, F, .82) + V(.022 * k, .010, 0), .0150, w[2], seg=5)
        dome(fl, K + V(0, -.030, .004), (0, -1, .3), .030, w[2], 'bone', 2, 7, .7, cover=90, part='cap')
        for x in (-.018, .006, .028):
            bone(fl, F + V(x * k * .5, 0, .006), T + V(x * k * 1.3, .004, .006), .0215, w[3], seg=5)
        hose(fl, [F + V(0, -.005, .02), F + V(0, .030, .012)], [.030, .020], w[3], 'bone', 6, up=(1, 0, 0), part='cap')
        t = {f'toe_{s}': 1}
        for deg, L in ((-30, .185), (0, .225), (30, .180)):
            a = math.radians(deg * k)
            d = V(math.sin(a), -math.cos(a), 0)
            b = V(T[0], T[1], .034) + V(.026 * math.sin(math.radians(deg)) * k, 0, 0)
            hose(fl, [b, b + d * L * .22, b + d * L * .36, b + d * L * .56, b + d * L * .68, b + d * L * .78 + V(0, 0, .004)], [.026, .0185, .0235, .0165, .0205, .0165], t, 'bone', 6, up=(0, 0, 1), root=True, part='toe')
            e = b + d * L * .76 + V(0, 0, .006)
            hose(fl, [e, e + d * .040 + V(0, 0, .006), e + d * .076 + V(0, 0, -.030)], [.0185, .0145, 0], t, 'claw', 5, up=(0, 0, 1))


def museum(fl):
    """What they hung on it."""
    c = V(0, -.640, .905)
    ring = [V(.070 * math.cos(a), -.575 + .040 * math.sin(a), 1.095 - .030 * math.sin(a)) for a in np.radians(np.linspace(-90, 270, 11))]
    hose(fl, ring, .0085, {'neck': 1}, 'wire', 4)
    for k in (-1, 1):
        hose(fl, [V(.030 * k, -.606, 1.118), V(.060 * k, -.640, 1.045), c + V(.088 * k, 0, .066)], .0085, {'card': 1}, 'wire', 4)
    q = [c + V(-.130, 0, -.080), c + V(.130, 0, -.080), c + V(.130, 0, .080), c + V(-.130, 0, .080)]
    slab(fl, q, {'card': 1}, 'card', mat=LEAF)
    slab(fl, [p + V(0, .006, 0) for p in (q[1], q[0], q[3], q[2])], {'card': 1}, 'blank', mat=LEAF)
    # and what held it up: sawn through
    hose(fl, [V(0, -.075, .985), V(0, -.080, .870), V(0, -.080, .770)], [.015, .015, .0165], {'hips': 1}, 'steel', 6, up=(1, 0, 0))
    hose(fl, [V(-.050, -.075, .955), V(.050, -.075, .955)], .020, {'hips': 1}, 'steel', 6, up=(0, 0, 1), root=True)


def build(seed=6):
    fl = Flesh(128, seed)
    spine(fl)
    cage(fl)
    head(fl)
    limbs(fl)
    museum(fl)
    return fl


# ---------------------------------------------------------------- bones

def bones():
    N = along([(*q, 0) for q in NECK], np.array([0, .45, 1]))[:, :3]
    T = along([(*q, 0) for q in TAIL], np.linspace(0, 1, 10))[:, :3]
    b = {'hips': (None, HIP, (0, -.10, 1.000)), 'chest': ('hips', (0, -.10, 1.000), (0, -.440, .985)), 'ribs': ('chest', (0, -.24, .90), (0, -.24, 1.0)), 'neck': ('chest', N[0], N[1]), 'neck_2': ('neck', N[1], N[2]),
         'head': ('neck_2', SKULL, skull((0, -.38, 0))), 'jaw': ('head', skull((0, .040, -.050)), skull((0, -.36, -.08))),
         'card': ('neck', (0, -.610, 1.115), (0, -.640, .83)), 'hold': (None, (0, -.44, .85), (0, -.44, .95))}
    for i in range(9):
        b[f'tail_{i + 1}'] = (f'tail_{i}' if i else 'hips', T[i], T[i + 1])
    for s, k in (('l', 1), ('r', -1)):
        A, L = ARM[s], LEG[s]
        b |= {f'arm_{s}_1': ('chest', A[0], A[1]), f'arm_{s}_2': (f'arm_{s}_1', A[1], A[2]), f'arm_{s}_3': (f'arm_{s}_2', A[2], A[3]),
              f'leg_{s}_1': ('hips', L[0], L[1]), f'leg_{s}_2': (f'leg_{s}_1', L[1], L[2]), f'leg_{s}_3': (f'leg_{s}_2', L[2], L[3]), f'toe_{s}': (f'leg_{s}_3', V(L[3][0], L[3][1], .030), V(L[3][0], L[3][1] - .20, .030)),
              f'ember_{s}': ('head', skull((.036 * k, -.056, .040)), skull((.08 * k, -.07, .040)))}
    return b


RIG = Two(bones())

# ---------------------------------------------------------------- paint
AMBERS = {1: ('#2c1206', '#5e2c0c', '#9a5a1e', '#cc8a34', '#f0b95c', '#ffd483', '#fff1cf'),
          2: ('#241c1c', '#4c403c', '#807064', '#b4a48e', '#dccfb4', '#f2e8d2', '#fffaf0'),
          3: ('#10183c', '#1c3c78', '#2c74a8', '#4cb0c0', '#8cdcd0', '#ccf4e0', '#fff4fa')}
PLASTERS = {1: ('#6a6670', '#9a969a', '#c8c4be', '#e8e4da', '#fbf8f0'),
            2: ('#6a2c0c', '#a85418', '#d88a34', '#f0b95c', '#ffdc9c'),
            3: ('#6a6670', '#9a969a', '#c8c4be', '#e8e4da', '#fbf8f0')}
STEEL = ('#1c2228', '#3a444c', '#66727a', '#98a4a8', '#cad2d2')


def paint(fl, rays=40, look=1):
    from coat import Coat, dice, noise
    AMBER, PLASTER = AMBERS[look], PLASTERS[look]                           # 2 is chalk and was mended with amber, 3 went to opal
    c = Coat(fl, rays)
    P, z, s, t = c.p, c.z, c.s, c.t
    b = c.of('bone', 'skull', 'socket')
    n, big = noise(P, .032, 1), noise(P, .16, 2)
    v = 3.35 + 3.4 * (c.open - .60) + (n - .5) * 1.1 + (big - .5) * 1.1
    spool = c.of('bone', part='spool')
    end = np.minimum(t, 1 - t)
    v = np.where(spool, v - 2.0 * (end < .20) + .6 * (np.abs(t - .5) < .18), v)                 # dark where one meets the next
    knob = b & ~spool & ~c.of('bone', part=('rib', 'fin', 'wing', 'jaw')) & (end < .13)
    v = np.where(knob, v - 1.7, v)
    v = np.where(c.of('bone', part='rib') & (c.note('which').astype(int) % 2 == 1), v - .6, v)
    c.lay(AMBER, v, b, .5)
    crack = b & (np.abs(noise(P * (1.6, .5, 1), .11, 5) - .5) < .022)
    c.lay(AMBER, v - 1.7, crack, .5)
    c.shine(np.clip(.20 + .065 * v, .15, .56), b)
    # a light somewhere inside the amber
    warm = b & (noise(P, .07, 9) > .66) & (c.open > .35)
    c.lay(AMBER, v + 1.0, warm, .7)
    if look == 3:                                                           # opal: pink and gold where you did not expect it
        fire = noise(P, .06, 31)
        c.lay(('#8a3c8c', '#d868a8', '#ff9cc0', '#ffd0d8'), v - 2.2, b & (fire > .60), .6)
        c.lay(('#7a6a1c', '#c8b83c', '#f4ec84', '#fffcd0'), v - 2.2, b & (fire < .34), .6)
    k = b & (np.array([bool(p.get('plaster')) for p in fl.patches] + [False])[c.pid])
    c.lay(PLASTER, 2.4 + 2.2 * (c.open - .5) + (n - .5) - 1.0 * (end < .2) * spool, k, .5).shine(.42, k)
    # ---- the head: pale at the nose, and dark holes
    h = c.of('skull')
    q = of_skull(P)
    sv = 3.7 + 1.9 * (c.open - .5) + (n - .5) * .9 + .9 * np.clip((-q[..., 1] - .16) / .15, 0, 1)
    c.lay(AMBER, sv, h, .5).shine(np.clip(.22 + .075 * sv, .2, .62), h)
    c.lay(AMBER, sv - 1.6, h & crack, .5)
    x = np.abs(q[..., 0])
    hole = np.minimum.reduce([np.linalg.norm((np.stack([x, q[..., 1], q[..., 2]], -1) - at) / r, axis=-1) for at, r in ((V(.074, -.055, .040), V(.050, .032, .031)), (V(.066, -.165, .018), V(.040, .044, .024)), (V(.076, .030, .022), V(.044, .022, .033)), (V(.036, -.345, .012), V(.030, .015, .010)))])
    c.lay(AMBER, .2 + 1.0 * (hole > .86), h & (hole < 1.04), .4)
    c.shine(.12, h & (hole < 1.04))
    q = c.of('socket')
    c.lay(AMBER, 1.6 + 1.6 * (np.hypot(s, t) > .7), q, .4).shine(.30, q)
    e = c.of('ember')
    c.lay(('#8a1e08', '#e0441a', '#ff7a2e', '#ffb45a', '#fff0b0'), 3.9 - 3.4 * np.hypot(s, t), e, .4).shine(1.0, e)
    q = c.of('tooth')
    c.lay(('#d8b878', '#fff1cf', '#fffaf0'), .3 + 2.2 * t, q, .3).shine(.55, q)
    q = c.of('claw')
    c.lay(AMBER, 3.6 + 2.8 * t + (c.open - .6), q, .4).shine(.52, q)
    # ---- the museum's
    q = c.of('wire')
    c.lay(STEEL, 2.6 + 1.6 * c.open, q, .4).shine(.45, q)
    q = c.of('steel')
    c.lay(STEEL, 1.2 + 1.8 * c.open, q, .4).shine(.30, q)
    q = c.of('card')
    c.lay(('#c8c0b0', '#f0ece2', '#ffffff'), 1.7 + (noise(P, .05, 12) - .5) * 1.2, q, .4).shine(.62, q)
    c.flat('#e02d1f', q & (t > .42) & (np.abs(s) < .92)).shine(.7, q & (t > .42) & (np.abs(s) < .92))
    line = q & (np.minimum.reduce([np.abs(t - .10), np.abs(t + .26), np.abs(t + .62)]) < .11) & (np.abs(s) < .80) & (s < np.where(t < -.45, .1, .9)) & (dice(np.floor((s + 1) * 16) + 40 * np.floor(t * 3), 4) > .16)
    c.flat('#33383e', line)
    q = c.of('blank')
    c.lay(('#8a7a60', '#b8a684', '#d8c8a4'), 1.4 + (noise(P, .05, 13) - .5) * 1.4, q, .5).shine(.40, q)
    return c


import fossil_acts as acts  # noqa: E402

acts.RIG = RIG
ACTIONS = acts.ACTIONS

if __name__ == '__main__':
    import show
    show.main('fossil', *sys.argv[1:])
