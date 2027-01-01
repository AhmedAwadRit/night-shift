"""What is left of a clerk. A whole skeleton, standing as somebody stood, in thirteen pieces that each fall by
themselves; an eye; and the things a scene or two needs besides: the plinth, a straw, a label, the key.
The game takes the parts by name (native/view/kills/props.gd). Nothing here moves."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, along, ball, blend, block, clothe, dome, grid, hose, limb, mix, nets, unit  # noqa: E402
from frost import Two  # noqa: E402
from motion import Act  # noqa: E402

MATERIALS = ('wet',)
SLOTS = (('', False),)
STAND = {'still': {}}
LOOKS = (1,)
W = {'root': 1}
HEAD = V(0, -.005, 1.455)


def skull_field(p):
    q = p - HEAD
    d = ball(q, (0, .018, .030), (.088, .108, .092))
    d = blend(d, ball(q, (0, -.052, -.040), (.060, .060, .066)), .03)                    # the face
    for k in (-1, 1):
        d = blend(d, limb(q, [(.046 * k, -.096, .018, .012), (.074 * k, -.064, .004, .012), (.080 * k, -.014, -.022, .010)], 8)[0], .014)
        for at, r in (((.034 * k, -.108, -.006), (.025, .034, .023)), ((.086 * k, -.020, .012), (.020, .040, .030))):
            d = -blend(-d, ball(q, at, r), .006)
    d = -blend(-d, ball(q, (0, -.118, -.048), (.012, .026, .018)), .004)
    return np.maximum(d, -.092 - q[..., 2])


def bone(fl, a, b, r, seg=7, knob=1.0, **info):
    a, b = V(*a), V(*b)
    t = np.array([0, .07, .22, .55, .82, .94, 1])
    k = np.array([.8, 1.05 * knob, .62, .52, .64, 1.0 * knob, .72])
    hose(fl, np.array([mix(a, b, x) for x in t]), r * k, W, 'bone', seg, up=(.3, .2, 1), root=True, **info)


def build(seed=8):
    fl = Flesh(128, seed)
    # ---- the head, and the jaw it keeps dropping
    fl.part('skull')
    v, n, f = nets(skull_field, (-.13, -.15, 1.34), (.13, .16, 1.61), .0195)

    def chart(p, who=None):
        q = p - HEAD
        a = np.arctan2(q[:, 0], -q[:, 1] + .02)
        return np.zeros(len(p)), a * .095, q[:, 2], np.full(len(p), math.tau * .095)
    clothe(fl, v, n, f, chart, lambda ps: [W] * len(ps), 'skull')
    for i in range(8):
        x = (i - 3.5) * .0125
        at = HEAD + V(x, -.104 + 3.4 * x * x, -.088)
        hose(fl, [at + V(0, 0, .006), at - V(0, 0, .020)], [.0072, .0060], W, 'tooth', 4, up=(1, 0, 0))
    fl.part('jaw')
    j = [HEAD + V(*q) for q in ((.066, .006, -.055), (.062, -.020, -.108), (.040, -.074, -.136), (0, -.104, -.142), (-.040, -.074, -.136), (-.062, -.020, -.108), (-.066, .006, -.055))]
    hose(fl, along([(*q, 0) for q in j], np.linspace(0, 1, 13))[:, :3], .0155, W, 'bone', 6, flat=1.3, up=(0, 0, 1), root=True)
    for i in range(8):
        x = (i - 3.5) * .0120
        at = HEAD + V(x, -.098 + 3.6 * x * x, -.134)
        hose(fl, [at, at + V(0, 0, .024)], [.0068, .0055], W, 'tooth', 4, up=(1, 0, 0))
    # ---- the cage, with the part of the back it hangs on, and the shoulders
    fl.part('ribs')
    back = [(0, .030, .905), (0, .050, 1.00), (0, .066, 1.10), (0, .058, 1.20), (0, .030, 1.290), (0, .012, 1.345)]
    for i, t in enumerate(np.linspace(.02, .98, 13)):
        p = along([(*q, 0) for q in back], np.array([t]))[0][:3]
        hose(fl, [p - V(0, 0, .016), p + V(0, 0, .016)], .0205 - .004 * t, W, 'bone', 6, up=(1, 0, 0), root=True, part='spool')
        hose(fl, [p + V(0, .008, 0), p + V(0, .046, -.014)], [.010, .007], W, 'bone', 4, up=(1, 0, 0), part='fin')
    for i in range(9):
        t = i / 8
        z = 1.235 - .245 * t
        b = along([(*q, 0) for q in back], np.array([(z - .905) / .44]))[0][:3]
        wide, deep, drop = (.082, .112, .128, .136, .140, .140, .134, .122, .104)[i], (.082, .104, .116, .122, .124, .118, .102, .072, .038)[i], .050 + .050 * t
        for k in (-1, 1):
            q = [b + V(.012 * k, 0, 0), b + V(wide * .74 * k, .020, -.004), b + V(wide * k, -.045, -drop * .5), b + V(wide * .84 * k, -.045 - deep * .8, -drop)]
            if i < 7:
                q.append(V(.018 * k, -.118 + .006 * abs(3 - i), 1.190 - .030 * i - .004))
            hose(fl, along([(*a, 0) for a in q], np.linspace(0, 1, 9))[:, :3], .0088, W, 'bone', 5, up=(0, 0, 1), flat=1.5, root=True, part='rib', which=i)
    hose(fl, [V(0, -.112, 1.195), V(0, -.124, 1.12), V(0, -.126, 1.02), V(0, -.120, .985)], [.020, .017, .018, .010], W, 'bone', 6, up=(1, 0, 0), flat=.6, root=True, part='blade')
    for k in (-1, 1):
        hose(fl, [V(.014 * k, -.106, 1.205), V(.075 * k, -.100, 1.232), V(.155 * k, -.030, 1.215)], [.014, .0105, .013], W, 'bone', 5, root=True, part='blade')
        hose(fl, [V(.155 * k, .010, 1.205), V(.118 * k, .074, 1.170), V(.088 * k, .082, 1.060)], [.028, .044, .012], W, 'bone', 6, flat=.34, up=(0, 1, .2), root=True, part='blade')
    # ---- the basin
    fl.part('hips')
    for i in range(3):
        p = V(0, .030 - .006 * i, .885 - .036 * i)
        hose(fl, [p - V(0, 0, .016), p + V(0, 0, .016)], .025, W, 'bone', 6, up=(1, 0, 0), root=True, part='spool')
    hose(fl, [V(0, .034, .800), V(0, .052, .735), V(0, .036, .690)], [.046, .030, .012], W, 'bone', 7, up=(1, 0, 0), flat=.6, root=True, part='blade')
    for k in (-1, 1):
        hose(fl, [V(.030 * k, .046, .770), V(.090 * k, .040, .855), V(.128 * k, -.020, .850), V(.112 * k, -.064, .800)], [.030, .038, .036, .012], W, 'bone', 7, flat=.42, up=(.4 * k, 1, 0), root=True, part='blade')
        hose(fl, [V(.110 * k, -.020, .830), V(.096 * k, -.016, .760), V(.064 * k, -.040, .700), V(.012 * k, -.062, .722)], [.034, .036, .019, .016], W, 'bone', 6, up=(0, 1, 0), root=True, part='blade')
    # ---- arms and legs
    for s, k in (('l', 1), ('r', -1)):
        fl.part(f'arm_{s}')
        bone(fl, (.180 * k, .012, 1.178), (.222 * k, .016, .962), .0225)
        fl.part(f'fore_{s}')
        bone(fl, (.226 * k, .014, .952), (.250 * k, -.030, .768), .0160, 6)
        bone(fl, (.214 * k, .022, .960), (.232 * k, -.018, .768), .0130, 5)
        for q in range(4):
            b = V((.232 + .010 * q) * k, -.026 - .008 * q + .010, .755)
            e = b + V(.004 * k, -.012 - .004 * q, -.070)
            hose(fl, [b, e, e + V(0, -.012, -.040), e + V(-.004 * k, -.030, -.070)], [.0085, .0080, .0070, .0050], W, 'bone', 4, up=(1, 0, 0), root=True, part='toe')
        hose(fl, [V(.222 * k, -.034, .752), V(.208 * k, -.062, .712), V(.202 * k, -.082, .682)], [.0090, .0080, .0055], W, 'bone', 4, up=(1, 0, 0), root=True, part='toe')
        fl.part(f'thigh_{s}')
        hose(fl, [V(.094 * k, -.012, .782), V(.124 * k, -.006, .758)], [.029, .020], W, 'bone', 7, up=(0, 1, 0), root=True, part='knob')
        bone(fl, (.120 * k, -.004, .770), (.092 * k, -.006, .440), .0300)
        fl.part(f'shin_{s}')
        bone(fl, (.090 * k, -.004, .425), (.088 * k, .012, .095), .0270)
        bone(fl, (.112 * k, .012, .405), (.106 * k, .020, .090), .0120, 5)
        dome(fl, V(.092 * k, -.030, .432), (0, -1, .1), .020, W, 'bone', 2, 6, .7, cover=95, part='cap')
        hose(fl, [V(.088 * k, .052, .030), V(.088 * k, .012, .066)], [.022, .026], W, 'bone', 6, up=(1, 0, 0), root=True, part='knob')
        for q in range(4):
            x = (.070 + .014 * q) * k
            hose(fl, [V(x, .000, .050), V(x + .004 * k * (q - 1.5), -.080, .022), V(x + .006 * k * (q - 1.5), -.130 + .008 * q, .014)], [.0125, .0090, .0075], W, 'bone', 4, up=(1, 0, 0), root=True, part='toe')
    # ---- one of them goes off with it
    fl.part('eye')
    dome(fl, V(0, 0, 2.0), (0, -1, 0), .034, W, 'white', 6, 10, 1, cover=178)
    hose(fl, [V(0, .030, 2.0), V(.004, .060, 1.996), V(.010, .084, 1.976), V(.012, .098, 1.950)], [.0100, .0085, .0095, .0060], W, 'nerve', 5, up=(1, 0, 0))
    # ---- for two of them to drink with: red stripes, a bend, of course it bends
    fl.part('straw')
    hose(fl, [V(1, 0, 0), V(1, 0, 1.10), V(1, -.02, 1.17), V(1, -.10, 1.235), V(1, -.30, 1.33)], .0165, W, 'straw', 7, up=(1, 0, 0), root=True)
    # ---- a tailor's label, and a museum's
    fl.part('label')
    grid(fl, np.array([[(-1.10, 0, .0), (-.90, 0, .0)], [(-1.10, 0, .30), (-.90, 0, .30)]], float), W, 'label', px=np.array([[(0, 38), (26, 38)], [(0, 0), (26, 0)]], float) / 128, which=0)
    grid(fl, np.array([[(-.90, .003, .0), (-1.10, .003, .0)], [(-.90, .003, .30), (-1.10, .003, .30)]], float), W, 'label', px=np.array([[(0, 38), (26, 38)], [(0, 0), (26, 0)]], float) / 128, which=1)
    hose(fl, [V(-1, 0, .285), V(-.99, .004, .40), V(-1, 0, .56)], .006, W, 'string', 4, up=(1, 0, 0))
    # ---- what the statue left standing
    fl.part('plinth')
    block(fl, V(2, 0, .045), V(.74, .66, .09), W, 'marble')
    block(fl, V(2, 0, .20), V(.60, .52, .22), W, 'marble')
    block(fl, V(2, 0, .345), V(.70, .62, .07), W, 'marble')
    q = np.array([[(1.86, -.263, .15), (2.14, -.263, .15)], [(1.86, -.263, .25), (2.14, -.263, .25)]], float)
    grid(fl, q, W, 'plate', px=np.array([[(0, 13), (36, 13)], [(0, 0), (36, 0)]], float) / 128)
    # ---- somebody finally found it
    fl.part('key')
    hose(fl, [V(3, 0, 1), V(3, .24, 1)], .020, W, 'brass', 7, up=(1, 0, 0), root=True)
    for k in (-1, 1):
        r = [V(3 + k * (.085 + .075 * math.cos(a)), .30, 1 + .062 * math.sin(a)) for a in np.linspace(math.pi, 3 * math.pi, 11)]
        hose(fl, r, .019, W, 'brass', 6, up=(0, 1, 0))
    hose(fl, [V(3, .22, 1), V(3, .33, 1)], .030, W, 'brass', 7, up=(1, 0, 0), root=True)
    # ---- where the apron hangs
    fl.part('hook')
    block(fl, V(4, .010, 1.5), V(.10, .02, .15), W, 'iron')
    hose(fl, [V(4, 0, 1.51), V(4, -.075, 1.50), V(4, -.105, 1.53), V(4, -.100, 1.565)], [.012, .012, .012, .016], W, 'iron', 6, up=(1, 0, 0))
    return fl


RIG = Two({'root': (None, (0, 0, 0), (0, 0, .2))})
IVORY = ('#2a1512', '#5c3a2c', '#98785c', '#c9b190', '#e6d8ba', '#f7f0dc')
GORE = ('#2c0406', '#4c070a', '#7a0e0e', '#a81c18', '#d2483a')


def paint(fl, rays=40, look=1):
    from coat import Coat, noise
    c = Coat(fl, rays)
    P, z, s, t = c.p, c.z, c.s, c.t
    n, big = noise(P, .026, 1), noise(P, .085, 2)
    X, Y = c.place()
    b = c.of('bone', 'skull')
    v = 3.2 + 2.6 * (c.open - .55) + (n - .5) * 1.1
    c.lay(IVORY, v, b, .5)
    spool = c.of('bone', part='spool')
    end = np.minimum(t, 1 - t)
    long = b & ~spool & ~c.of('skull') & ~c.of('bone', part=('rib', 'fin'))
    # Not picked quite clean: most of it at the joints, and in every hollow.
    red = (big + .30 * (end < .13) * long + .16 * spool - .32 * (c.open - .5)) > .66
    c.lay(GORE, 2.1 + 1.6 * (c.open - .5) + (n - .5) * 1.6, b & red, .5)
    q = P - HEAD
    x = np.abs(q[..., 0])
    hole = np.minimum.reduce([np.linalg.norm((np.stack([x, q[..., 1], q[..., 2]], -1) - at) / r, axis=-1) for at, r in ((V(.034, -.108, -.006), V(.027, .046, .025)), (V(0, -.118, -.048), V(.013, .03, .019)))])
    h = c.of('skull')
    c.lay(('#120405', '#2c080a', '#54100f'), .4 + 1.6 * (hole > .8), h & (hole < 1.06), .4)
    c.lay(('#8c7a5c', '#d8cba8', '#fbf6e4'), .5 + 1.9 * np.where(t < .5, t, 1), c.of('tooth'), .3)
    # ---- the eye, still surprised
    q = c.of('white')
    r = np.hypot(s, t)
    c.lay(('#b87a6a', '#e6d2c4', '#fbf4ea'), 2.3 - 1.9 * np.clip(r - .15, 0, 1) + (n - .5), q, .4)
    c.lay(('#8f1613',), 0, q & (r > .22) & (np.abs(noise(P * (1, .4, 1), .016, 5) - .5) < .045), .2)
    c.lay(('#1c4a44', '#3f8c7c', '#7cc8b0'), 1.2 + 2 * (n - .5), q & (r < .24), .4)
    c.flat('#080a0c', q & (r < .12))
    c.flat('#ffffff', q & (np.hypot(s - .07, t - .08) < .05))
    c.lay(GORE, 2.4 + 2 * (n - .5), c.of('nerve'), .5)
    # ---- things
    q = c.of('straw')
    c.lay(('#c9c4b8', '#f4f0e4', '#ffffff'), 1.4 + (c.open - .5), q, .3)
    c.flat('#c0281c', q & (((t * 26 + s) % 1) < .45))
    q = c.of('string')
    c.lay(('#8a7a60', '#d8c8a4'), .8 + n, q, .4)
    q = c.of('label')
    c.lay(('#c8b990', '#eadfbd', '#fbf5dc'), 1.5 + (n - .5), q, .4)
    f = q & (c.note('which') == 0)
    c.flat('#7a1712', f & ((X == 1) | (X == 24) | (Y == 1) | (Y == 36)))
    for y, x0, x1 in ((7, 5, 20), (11, 5, 17), (25, 5, 20), (29, 5, 14)):
        c.flat('#3a3028', f & (Y >= y) & (Y <= y + 1) & (X >= x0) & (X <= x1))
    size = ('#...#..###..#....', '#...#.#...#.#....', '#...#.#...#.#....', '#####.#...#.#....', '....#.#...#.#....', '....#.#...#.#....', '....#..###..#####')      # a forty long
    word = np.array([[q == '#' for q in r] for r in size])
    yy, xx = np.clip(Y.astype(int) - 15, 0, 6), np.clip(X.astype(int) - 5, 0, 16)
    c.flat('#7a1712', f & (Y >= 15) & (Y <= 21) & (X >= 5) & (X <= 21) & word[yy, xx])
    q = c.of('marble')
    vein = np.abs(noise(P * (1, 1.6, .7), .10, 7) - .5)
    c.lay(('#4c524e', '#7e857e', '#adb2a8', '#d4d6ca', '#eceade'), 2.6 + 2.0 * (c.open - .55) + (big - .5) * 1.6 + .5 * c.n[..., 2], q, .5)
    c.lay(('#4c524e', '#7e857e', '#9aa098'), 1.2, q & (vein < .030), .5)
    q = c.of('plate')
    c.lay(('#5c4416', '#96702a', '#cfa04a', '#f0cf82'), 1.9 + (n - .5), q, .4)
    edge = (X == 0) | (Y == 0) | (X == 35) | (Y == 12)
    c.flat('#5c4416', q & edge)
    for y, x0, x1 in ((3, 5, 30), (4, 5, 30), (7, 9, 26), (8, 9, 26)):
        c.flat('#2c200c', q & (Y == y) & (X >= x0) & (X <= x1) & ((X * 7 + y // 2 * 3) % 5 != 0))
    q = c.of('brass')
    c.lay(('#3c2a0c', '#7a5a1e', '#b88e38', '#e8c468', '#fff0b4'), 2.1 + 2.2 * (c.open - .55) + (n - .5) + .7 * c.n[..., 2], q, .5)
    q = c.of('iron')
    c.lay(('#15181a', '#2c3236', '#4c555a', '#7c888c'), 1.5 + 1.8 * (c.open - .5) + (n - .5), q, .5)
    return c


ACTIONS = {'still': lambda: Act(RIG, .2)}

if __name__ == '__main__':
    import show
    show.main('remains', *sys.argv[1:])
