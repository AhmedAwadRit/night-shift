"""The toy. Tin, two halves and a lot of small tabs, painted by somebody who did eighty of them a day. The
paint has gone where hands go. In its back is a key, and it is on good terms with whoever turns it.

`key` is the bone to turn."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, block, chain, dome, grid, hose, mix, ring, slab, turned, unit  # noqa: E402
from motion import Rig, turn  # noqa: E402

MATERIALS, SLOTS, STAND, LOOKS = ('emit', 'two_emit'), (('', False), ('', True)), {'still': {}}, (1, 2)
W = lambda *b: {n: 1 / len(b) for n in b}
ARM = [V(.232, 0, 1.150), V(.300, .020, .930), V(.290, -.110, .760), V(.288, -.170, .700)]
LEG = [V(.105, 0, .560), V(.110, -.010, .330), V(.110, .010, .105), V(.110, -.150, .060)]
HEAD = V(0, 0, 1.235)
KEY = V(0, .150, .990)


def shell(fl, rows, weight, kind, r=.07, m=3, n=4, caps=(True, True), **info):
    """Pressed tin: round corners, and a seam down each side. rows: (centre, wide, deep, corner)."""
    P = []
    for c, w, d, q in rows:
        o = ring(w, d, q, m, n)                              # across, up: here across, back
        P.append([V(*c) + V(x, y, 0) for x, y in o])
    P = np.array(P)
    grid(fl, P, weight, kind, np.array([c for c, *_ in rows], float), **info)
    for e, up in ((0, -1), (-1, 1)):
        if caps[0 if e == 0 else 1]:
            c = V(*rows[e][0])
            Q = np.array([P[e], c + (P[e] - c) * .5, c + (P[e] - c) * .01])
            grid(fl, Q, weight, kind, c - V(0, 0, up), cap=1, **info)


def torso(fl):
    shell(fl, [((0, 0, .600), .330, .250, .080), ((0, 0, .640), .350, .262, .090), ((0, 0, .740), .325, .245, .090), ((0, 0, .790), .305, .235, .090), ((0, 0, .830), .318, .242, .090), ((0, 0, .960), .380, .275, .100), ((0, 0, 1.080), .400, .285, .110), ((0, 0, 1.160), .370, .262, .110), ((0, 0, 1.200), .260, .200, .090)],
          lambda p, s, t: chain(['hips', 'chest'], [.74, .86])(p[2]), 'tunic')
    # the two halves are held by tabs
    for z in (.68, .86, .99, 1.10):
        for k in (1, -1):
            w = np.interp(z, [.64, .79, .96, 1.08, 1.16], [.350, .305, .380, .400, .370]) / 2
            block(fl, (k * (w + .006), .012, z), (.014, .034, .026), W('chest' if z > .8 else 'hips'), 'tab')
    # epaulettes, with a fringe that is one piece of tin
    for k in (1, -1):
        shell(fl, [((.205 * k, 0, 1.150), .150, .160, .050), ((.205 * k, 0, 1.185), .150, .160, .050), ((.200 * k, 0, 1.200), .110, .120, .040)], W('chest'), 'gold')
    # where the key goes in
    hose(fl, [KEY + V(0, -.030, 0), KEY + V(0, .006, 0)], [.050, .046], W('chest'), 'brass', 9, root=True)
    dome(fl, KEY + V(0, .006, 0), (0, 1, 0), .030, W('chest'), 'hole', 2, 9, .1, cover=90)


def key(fl):
    w = W('key')
    hose(fl, [KEY + V(0, -.02, 0), KEY + V(0, .135, 0)], .020, w, 'brass', 7)
    hose(fl, [KEY + V(0, .050, 0), KEY + V(0, .068, 0)], .032, w, 'brass', 7, root=True)
    c = KEY + V(0, .185, 0)
    for k in (1, -1):                                                    # two ears to hold it by
        o = c + V(.088 * k, .004, 0)
        hose(fl, [o + V(.080 * math.cos(t), 0, .066 * math.sin(t)) for t in np.linspace(0, math.tau, 17)], .0215, w, 'brass', 7)
    hose(fl, [c + V(-.020, 0, 0), c + V(.020, 0, 0)], .034, w, 'brass', 7, root=True)


def head(fl):
    w = W('head')
    hose(fl, [V(0, 0, 1.185), V(0, 0, 1.250)], .060, W('neck'), 'bare', 9)
    shell(fl, [((0, 0, 1.232), .150, .140, .060), ((0, 0, 1.250), .215, .200, .085), ((0, 0, 1.320), .262, .248, .112), ((0, 0, 1.400), .272, .258, .120), ((0, 0, 1.455), .262, .250, .115)], w, 'face', n=5)
    # the hair is pressed in the same piece, and the hat is another
    shell(fl, [((0, .006, 1.400), .290, .262, .122), ((0, .004, 1.450), .292, .272, .124), ((0, .002, 1.480), .282, .262, .120)], w, 'bob', n=5)
    shell(fl, [((0, 0, 1.470), .276, .256, .118), ((0, 0, 1.500), .300, .282, .130), ((0, 0, 1.640), .322, .302, .140), ((0, 0, 1.662), .316, .296, .135), ((0, 0, 1.668), .290, .270, .125)], w, 'hat', n=5)
    # its peak, a badge, a plume
    a = np.radians(np.linspace(-68, 68, 9))
    P = np.array([[V((.140 + o) * math.sin(t), -(.130 + o * 1.25) * math.cos(t), 1.492 - .30 * o * math.cos(t)) for t in a] for o in (0, .034, .060)])
    grid(fl, P, w, 'peak', mat=1, inside=(0, 0, 1.2))
    dome(fl, V(0, -.152, 1.580), (0, -1, .05), .038, w, 'badge', 3, 9, .35, cover=90)
    hose(fl, [V(.0, -.150, 1.640), V(0, -.158, 1.700), V(0, -.150, 1.770), V(0, -.140, 1.800)], [.016, .034, .030, .008], w, 'plume', 8)
    for k in (1, -1):
        block(fl, (k * .140, .010, 1.340), (.016, .036, .030), w, 'tab')
        dome(fl, V(.137 * k, .0, 1.372), (k, 0, 0), .024, w, 'face', 2, 8, .5, cover=90, ear=1)
    hose(fl, [V(0, -.128, 1.352), V(0, -.146, 1.345), V(0, -.128, 1.335)], [.010, .014, .010], w, 'nose', 6)


def arm(fl):
    A, B, C, D = ARM
    w1, w2, w3 = W('arm_l_1'), W('arm_l_2'), W('arm_l_3')
    dome(fl, A, (1, 0, 0), .060, w1, 'pivot', 3, 10, .7, cover=100)
    hose(fl, [A + V(.030, 0, .010), mix(A, B, .5) + V(.006, 0, 0), B], [.056, .054, .048], w1, 'sleeve', 9, root=True)
    hose(fl, [B, mix(B, C, .5), mix(B, C, .86)], [.049, .050, .054], w2, 'sleeve', 9, root=True)
    hose(fl, [mix(B, C, .70), mix(B, C, .90)], [.062, .066], w2, 'cuff', 9, root=True)
    hose(fl, [B + V(-.056, 0, 0), B + V(.056, 0, 0)], .018, w2, 'brass', 6, root=True)
    # the hand is a C, and holds whatever fits
    d = unit(D - C)
    n = V(1, 0, 0)
    u = np.cross(n, d)
    o = C + d * .055
    hose(fl, [C - d * .01, C + d * .02], [.032, .030], w3, 'bare', 7, root=True)
    for x in (-.016, .016):
        hose(fl, [o + .046 * (d * math.cos(t) + u * math.sin(t)) + n * x for t in np.radians(np.linspace(55, 325, 10))], .0165, w3, 'bare', 6, root=True)


def leg(fl):
    A, B, C, D = LEG
    w1, w2, w3 = W('leg_l_1'), W('leg_l_2'), W('leg_l_3')
    hose(fl, [A + V(0, 0, .050), A, B], [.072, .074, .064], w1, 'trouser', 10, root=True)
    hose(fl, [B, mix(B, C, .55), C + V(0, 0, .0)], [.060, .060, .052], w2, 'sock', 10, root=True)
    hose(fl, [B + V(-.068, 0, 0), B + V(.068, 0, 0)], .019, w2, 'brass', 6, root=True)
    shell(fl, [((.112, -.050, .004), .140, .290, .062), ((.112, -.050, .030), .156, .306, .068), ((.112, -.046, .070), .150, .280, .066), ((.112, -.012, .110), .130, .190, .060), ((.112, .010, .150), .116, .128, .050)], w3, 'boot')
    block(fl, (.112, -.130, .002), (.05, .03, .008), w3, 'brass', skip='top')


def build(seed=6):
    fl = Flesh(128, seed)
    torso(fl)
    key(fl)
    head(fl)
    arm(fl)
    leg(fl)
    with fl.other_side():
        arm(fl)
        leg(fl)
    return fl


def bones():
    return {'hips': (None, (0, 0, .62), (0, 0, .78)), 'chest': ('hips', (0, 0, .79), (0, 0, 1.18)), 'neck': ('chest', (0, 0, 1.18), (0, 0, 1.235)), 'head': ('neck', HEAD, HEAD + V(0, 0, .3)), 'key': ('chest', KEY, KEY + V(0, .2, 0)), 'hold': (None, (0, -.44, .85), (0, -.44, .95)),
            'arm_l_1': ('chest', ARM[0], ARM[1]), 'arm_l_2': ('arm_l_1', ARM[1], ARM[2]), 'arm_l_3': ('arm_l_2', ARM[2], ARM[3]), 'leg_l_1': ('hips', LEG[0], LEG[1]), 'leg_l_2': ('leg_l_1', LEG[1], LEG[2]), 'leg_l_3': ('leg_l_2', LEG[2], LEG[3])}


RIG = Rig(bones())

RED = {1: ('#3c0a14', '#74141e', '#b0242a', '#dc4438', '#f47c60', '#ffb89c'), 2: ('#0a2434', '#124660', '#1e7090', '#3c9cb4', '#78c8d4', '#bcecec')}
NAVY = ('#0a0e20', '#16203c', '#26365e', '#425888', '#7088b4')
WHITE = ('#6c7480', '#a0a8ac', '#d0d2c8', '#f0eee0', '#fffdf4')
GOLD = ('#4c300a', '#8c5e14', '#cc9628', '#f4cc54', '#fff0ac')
FLESH_ = ('#8a4a3c', '#c0806a', '#e6b294', '#f8d8b8', '#fff0dc')
TIN = ('#2c343c', '#525e68', '#86949c', '#b8c4c6', '#e4ecea')
RUST = ('#34180c', '#6a3212', '#a4581e')
HAIR = ('#2a1008', '#542412', '#843e1c', '#b0602c')


def paint(fl, rays=40, look=1):
    from coat import Coat, noise
    c = Coat(fl, rays)
    P, x, y, z, s, t = c.p, c.x, c.y, c.z, c.s, c.t
    n, big = noise(P, .026, 1), noise(P, .12, 2)
    air = c.open - .55
    up = np.clip(c.n[..., 2], -1, 1)
    # tin shines in bands, whatever is printed on it
    band = np.sin((c.n[..., 0] * 2.4 + c.n[..., 2] * 1.6) * 2.2)
    gl = .9 * (band > .72) + .5 * up
    front = y < 0
    R = RED[look]
    q = c.of('tunic')
    v = 2.3 + 1.8 * air + gl + (big - .5) * .5
    c.lay(R, v, q, .4).shine(.38, q)
    c.lay(NAVY, 1.6 + 1.6 * air + gl, q & (z < .625), .4)
    b = q & (np.abs(z - .800) < .026)
    c.lay(WHITE, 2.9 + 1.6 * air + .6 * gl, b, .4).shine(.45, b)
    c.lay(GOLD, 2.6 + gl, b & front & (np.abs(x) < .032), .3)
    c.lay(GOLD, 0.6, b & front & (np.abs(x) < .018) & (np.abs(z - .8) < .012), .3)
    # printed: a white front with cords and two rows of buttons
    w = .052 + .26 * np.clip(z - .84, 0, .32)
    f = q & front & (z > .835) & (z < 1.165) & (np.abs(x) < w)
    c.lay(WHITE, 3.0 + 1.2 * air + .5 * gl, f, .4).shine(.46, f)
    cord = f & (np.abs(((z - .84) / .054) % 1 - .5 - .10 * np.abs(x) / .1) < .10)
    c.lay(GOLD, 2.2 + gl, cord, .3)
    edge = q & front & (z > .835) & (z < 1.175) & (np.abs(np.abs(x) - w) < .006)
    c.lay(GOLD, 2.6, edge, .3)
    for i in range(6):
        k = q & front & (np.hypot(np.abs(x) - (w - .020), z - .867 - .054 * i) < .0125)
        c.lay(GOLD, 2.6 + 1.2 * (z > .867 + .054 * i), k, .2).shine(.6, k)
    # coat tails, drawn on
    c.lay(GOLD, 2.0, q & ~front & (z < .775) & (z > .63) & (np.abs(np.abs(x) - .02 - .25 * (.775 - z)) < .006), .3)
    q = c.of('gold')
    c.lay(GOLD, 1.9 + 1.4 * air + gl - 1.3 * (np.abs(((x * 1.0 + y) / .020) % 1 - .5) > .32) * (up < .5), q, .4).shine(.46, q)
    q = c.of('brass')
    c.lay(GOLD, 1.7 + 1.5 * air + 1.4 * up + (n - .5) * .5, q, .4).shine(.46, q)
    q = c.of('hole')
    c.flat('#050404', q)
    q = c.of('tab')
    c.lay(TIN, 2.0 + 1.6 * air + up, q, .4).shine(.34, q)
    # ---- the face: eighty a day
    q = c.of('face')
    c.lay(FLESH_, 2.8 + 1.4 * air + .6 * gl, q, .4).shine(.46, q)
    f = q & (y < -.02)
    for k in (1, -1):
        e = f & (((x - k * .052) / .029) ** 2 + ((z - 1.378) / .034) ** 2 < 1)
        c.flat('#fffef6', e).shine(.75, e)
        r = np.hypot(x - k * .050, z - 1.374)
        c.flat('#2c6ca8', e & (r < .0215)).flat('#0a0a10', e & (r < .0135))
        c.shine(.25, e & (r < .0215))
        L = e & (np.hypot(x - k * .050 + .008, z - 1.383) < .0065)
        c.flat('#ffffff', L).shine(1, L)
        c.flat('#1a0c08', f & (np.abs(((x - k * .052) / .032) ** 2 + ((z - 1.378) / .037) ** 2 - 1.0) < .22) & (z > 1.378))
        c.flat('#3a1a0c', f & (np.abs(z - 1.432 + 4.5 * (x - k * .052) ** 2) < .0055) & (np.abs(x - k * .052) < .034))
        r = np.hypot(x - k * .092, z - 1.318)
        ch = f & (r < .0265)
        c.flat('#e2483c', ch).shine(.5, ch)
        c.flat('#ff9a84', f & (np.hypot(x - k * .092 + .007, z - 1.326) < .008))
    c.flat('#c0202c', f & (np.abs(z - 1.291 - 5.0 * x ** 2) < .0085 - .06 * np.abs(x)) & (np.abs(x) < .042))
    c.flat('#5a0c14', f & (np.abs(z - 1.291 - 5.0 * x ** 2) < .0022) & (np.abs(x) < .046))
    q = c.of('nose')
    c.lay(FLESH_, 3.2 + up, q, .4).shine(.5, q)
    q = c.of('bob')
    c.lay(HAIR, 1.3 + air + gl + .8 * (np.abs((np.arctan2(x, -y) * 5) % 1 - .5) < .1), q, .4).shine(.36, q)
    q = c.of('hat')
    c.lay(NAVY, 1.7 + 1.5 * air + gl, q, .4).shine(.38, q)
    c.lay(GOLD, 2.2 + gl, q & ((np.abs(z - 1.506) < .011) | (np.abs(z - 1.632) < .009)), .3)
    c.lay(WHITE, 3.2, q & front & (np.abs(np.abs(x) - .9 * (z - 1.50)) < .007) & (z < 1.628) & (z > 1.515), .3)
    q = c.of('peak')
    c.lay(('#08080c', '#1a1a22', '#3a3c4a', '#8088a0'), .9 + 2.2 * (np.abs(t - .55) < .14), q, .4).shine(.34, q)
    q = c.of('badge')
    c.lay(GOLD, 2.4 - 1.6 * (np.hypot(s, t) < .5) + up, q, .3).shine(.6, q)
    q = c.of('plume')
    c.lay(WHITE, 3.0 + 1.4 * air + .8 * up, q & (t > .45), .4).lay(R, 2.8 + air, q & (t <= .45), .4).shine(.5, q)
    # ---- limbs
    q = c.of('sleeve', 'pivot')
    c.lay(R, v, q, .4).shine(.38, q)
    q = c.of('cuff')
    c.lay(WHITE, 2.9 + 1.4 * air + .5 * gl, q, .4).shine(.45, q)
    c.lay(GOLD, 2.4, q & (np.abs(t - .5) < .18), .3)
    q = c.of('bare')
    c.lay(FLESH_, 2.5 + 1.6 * air + .7 * up, q, .4).shine(.44, q)
    q = c.of('trouser')
    c.lay(NAVY, 1.9 + 1.6 * air + gl, q, .4).shine(.38, q)
    c.lay(R, 3.0, q & (c.n[..., 0] * np.sign(x) > .88), .3)
    q = c.of('sock')
    c.lay(WHITE, 2.8 + 1.5 * air + .5 * gl, q, .4).shine(.44, q)
    c.lay(R, 2.6 + air, q & (z > .255) & (z < .280), .3)
    q = c.of('boot')
    c.lay(('#06060a', '#12121a', '#262834', '#565c70', '#a0a8bc'), 1.3 + 1.4 * air + 1.2 * gl, q, .4).shine(.36, q)
    c.lay(WHITE, 2.2, q & (z < .018) & (t < .3), .3)
    # where hands have been: bare tin, then rust in the middle of it
    wear = noise(P, .050, 7) + .35 * np.clip(.45 - c.open, 0, 1) * -1 + .10 * (big - .5)
    on = c.of('tunic', 'sleeve', 'hat', 'boot', 'trouser', 'gold', 'face', 'sock') & ~(c.of('face') & (y < -.05))
    bare = on & (wear > .80)
    c.lay(TIN, 2.6 + gl + (n - .5), bare, .4).shine(.36, bare)
    c.lay(RUST, 1.2 + 1.4 * (n - .3), on & (wear > .875), .6)
    c.lay(RUST, 1.3 + n, c.of('tunic') & (np.abs(x) > .9 * np.interp(z, [.64, .79, .96, 1.08, 1.16], [.175, .152, .19, .20, .185])) & (np.abs(y) < .012), .6)
    return c


def more(a, what, k):
    """The key goes round while anything does."""
    turns = dict(talk=2, happy=4, wait=3, idle=3, sit=2, own=3, upset=-.5).get(what, 1)
    a.turn('key', turn((0, 1, 0), 180 * turns * a.t / a.T))                    # half round looks the same as all the way


import plain_acts  # noqa: E402

WAY = plain_acts.Way(RIG, step=.40, time=.80, high=.045, feet=.16, seat=.62, ticks=7, more=more, sway=1.0, take=(.10, -.44, .98), pole=(.9, .5, .2))
WAY.smooth = ('key',)
ACTIONS = WAY.all()
CLOSE = {'head': ((0, -.12, 1.45), .62), 'chest': ((0, 0, 1.0), .7), 'feet': ((0, 0, .15), .6), 'all': ((0, 0, .9), 2.0)}

if __name__ == '__main__':
    import show
    show.main('windup', *sys.argv[1:])
