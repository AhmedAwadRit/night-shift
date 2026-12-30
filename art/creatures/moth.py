"""The Moth. Somebody gentle and easily distracted who came in out of the dark because the light
was on. A silk moth's face and fur, an emperor's wings, and a careful pair of hands.

    python art/creatures/moth.py look.jpg          quick look, no Blender
    python tools/native/bl.py art/creatures/build.py moth   the real thing"""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
import motion as M  # noqa: E402
from flesh import Flesh, Tube, V, Wing, along, chain, comb, dome, hose, hung, membrane, mix, pelt, skin, soft, tuft, turned, unit  # noqa: E402

FUR, WET, WING, THIN = 0, 1, 2, 3  # material slots

# ---------------------------------------------------------------- the body, top to bottom
TRUNK = Tube([
    (0, -.035, 1.48, .08, .08), (0, -.02, 1.42, .105, .10), (0, .0, 1.35, .165, .155), (0, .015, 1.26, .215, .195), (0, .025, 1.16, .225, .205), (0, .035, 1.05, .205, .195), (0, .055, .95, .185, .18),
    (0, .09, .84, .175, .17), (0, .125, .72, .162, .158), (0, .15, .60, .14, .137), (0, .16, .48, .112, .11), (0, .145, .37, .075, .075), (0, .11, .28, .025, .025)])
SPINE = chain(['neck', 'chest', 'hips', 'tail_1', 'tail_2', 'tail_3', 'tail_4', 'tail_5'], [.06, .24, .45, .55, .64, .725, .81, .905])

ANT = [(.036, -.125, 1.655), (.077, -.164, 1.728), (.140, -.168, 1.788), (.220, -.131, 1.829), (.310, -.064, 1.843), (.398, .016, 1.827)]
FORE_AT, HIND_AT = V(.07, .170, 1.245), V(.07, .105, 1.095)
OPEN = dict(sweep=(42, 12), reach=.45, lean=17)


def fore_wing(tear=None):
    tips = [(.90, .035), (.882, -.055), (.825, -.13), (.775, -.205), (.73, -.28), (.675, -.35), (.60, -.415), (.495, -.455), (.34, -.43), (.17, -.32)]
    root = [(0, .05), (0, .04), (0, .03), (0, .018), (0, .005), (0, -.01), (0, -.025), (0, -.04), (0, -.06), (0, -.08)]
    bend = [(.42, .20), (.43, .13), (.42, .065), (.40, .005), (.37, -.05), (.33, -.105), (.28, -.155), (.22, -.19), (.15, -.20), (.07, -.18)]
    return Wing(list(zip(root, bend, tips)), [0, .13, .26, .4, .53, .66, .78, .87, .935, 1], [2] * 8 + [1], .02, tear)


def hind_wing():
    tips = [(.50, -.10), (.60, -.155), (.665, -.245), (.685, -.35), (.655, -.455), (.585, -.55), (.495, -.70), (.405, -.625), (.295, -.655), (.185, -.62), (.085, -.50)]
    root = [(0, .045), (0, .035), (0, .025), (0, .015), (0, .005), (0, -.005), (0, -.015), (0, -.025), (0, -.035), (0, -.045), (0, -.055)]
    bend = [(.26, .06), (.31, .02), (.34, -.035), (.335, -.10), (.31, -.16), (.265, -.215), (.215, -.28), (.16, -.29), (.11, -.29), (.06, -.28), (.01, -.24)]
    return Wing(list(zip(root, bend, tips)), [0, .18, .36, .54, .7, .83, .925, 1], [2] * 9 + [1], [.02, .02, .022, .022, .022, .012, .012, .022, .022, .02])


FORE, HIND = fore_wing(), hind_wing()


def fore_place(q):
    return hung(q, FORE_AT, 12, camber=.035, **OPEN)


def hind_place(q):
    return hung(q, HIND_AT, 0, camber=.03, cup=.0, **OPEN)


def fore_weight(r, a, q):
    return chain(['fore_l_1', 'fore_l_2', 'fore_l_3'], [.12, .42, .74])(float(q[0] + .12 * max(0, -q[1])))


def hind_weight(r, a, q):
    return chain(['hind_l_1', 'hind_l_2', 'hind_l_3'], [.12, .36, .62])(float(np.hypot(*q)))


# ---------------------------------------------------------------- pieces

def body(fl):
    skin(fl, TRUNK, np.linspace(0, 1, 21), SPINE, 'core', 14, FUR, part='trunk')
    ts = lambda z: float(np.interp(-z, -TRUNK.c[:, 2], TRUNK.t))
    # Chest: long loose fur, laid like tiles. It parts a little down the front.
    pelt(fl, TRUNK, [dict(t=ts(z), n=n, L=L, W=W, lift=lift, big=True) for z, n, L, W, lift in (
        (.965, 16, .13, .085, .20), (1.015, 17, .13, .085, .22), (1.065, 18, .13, .085, .23), (1.115, 18, .13, .085, .24), (1.165, 18, .13, .085, .26), (1.215, 18, .13, .085, .28), (1.27, 17, .125, .085, .32), (1.32, 15, .11, .085, .40))], SPINE, part='chest', drop=.22, mess=.06)
    # Tail: one fringe to each ring, so the rings show.
    for i, z in enumerate((.915, .825, .735, .645, .56, .475, .395)):
        t = ts(z)
        r = float(np.interp(t, TRUNK.t, TRUNK.r[:, 0]))
        pelt(fl, TRUNK, [dict(t=t, n=max(8, round(math.tau * r / .068)), L=.128 - i * .006, W=.078 - i * .004, lift=.30, big=i < 5)], SPINE, part='tail', ring=i, drop=.15)
    for a in range(0, 360, 45):
        p, out, d = TRUNK.at(.96, a)
        tuft(fl, p, out, d, .15, .06, SPINE(.97), lift=.2, part='tail', ring=7, big=True)


def ruff(fl):
    """The collar of the coat, and it was never a collar. Five layers: the lowest hangs over the
    chest like a bib, the others fall over the shoulders. It is looked at from below, so whatever
    stands up here hides the head: lowest on the left, where the player is."""
    g = fl.rng
    for li, (n, r, z, L, W, tilt) in enumerate(((20, .195, 1.250, .20, .115, -68), (21, .210, 1.285, .20, .115, -53), (21, .205, 1.315, .19, .115, -40), (18, .175, 1.345, .17, .11, -26), (14, .135, 1.372, .14, .10, -12))):
        for i in range(n):
            a = math.tau * (i + .5 * (li % 2)) / n + g.uniform(-.09, .09)
            c, s = math.cos(a), math.sin(a)
            o = V(s, -c * .94, 0)
            front, back = max(0, c), max(0, -c)
            # In front it sinks to leave the face free; behind it climbs.
            e = math.radians(tilt - 12 * front * (li > 2) - 9 * max(0, s) * (li > 1) + (0, 5, 6, 9, 12)[li] * back + g.uniform(-15, 15))
            p = o * r * (1 - .12 * front * (li > 3)) + V(0, .005, z - .05 * front * (li > 1) + .02 * back + g.uniform(-.012, .012))
            aim = o * math.cos(e) + V(0, 0, math.sin(e))
            out = unit(o * math.cos(e + 1.2) + V(0, 0, math.sin(e + 1.2)))
            l = L * g.uniform(.72, 1.25) * (1 - .25 * front * (li > 2))
            w = {'chest': .3 if li < 2 else .1, 'neck': .2, 'ruff_l' if s > 0 else 'ruff_r': .55 * s * s, 'ruff_f' if c > 0 else 'ruff_b': .55 * c * c}
            tuft(fl, p, out, o, l, W * g.uniform(.85, 1.1), w, aim=aim, drop=.10 if li < 2 else .05, part='ruff', layer=li, a=math.degrees(a) % 360, smooth=.45)


HS = 1.14  # the head was drawn a size too small


def up(x, y, z):
    """From the head as first drawn to the head as it is."""
    return V(x * HS, (y + .05) * HS - .065, (z - 1.42) * HS + 1.468)


EYE_AT = up(.072, -.112, 1.507)


def head(fl):
    w, g = {'head': 1}, fl.rng
    sk = Tube([(*up(x, y, z), rx * HS, ry * HS) for x, y, z, rx, ry in ((0, -.05, 1.625, .02, .02), (0, -.06, 1.60, .06, .062), (0, -.075, 1.545, .092, .095), (0, -.09, 1.485, .092, .10), (0, -.10, 1.43, .07, .075), (0, -.105, 1.39, .03, .03))])
    skin(fl, sk, np.linspace(0, 1, 9), w, 'core', 12, FUR, part='head')
    # The back of the head, down to the collar.
    pelt(fl, sk, [dict(t=t, n=n, L=L, W=.075, lift=lift, arc=arc) for t, n, L, lift, arc in ((.74, 7, .10, .45, (95, 265)), (.55, 8, .11, .42, (90, 270)), (.36, 8, .11, .42, (88, 272)), (.18, 7, .105, .45, (85, 275)))], w, part='mane', drop=.2)

    def one():
        dome(fl, EYE_AT, (.90, -.42, -.08), .092 * HS, w, 'eye', 5, 16, deep=.92, cover=104, mat=WING)
        # Brows that stand up from the forehead and droop at the outer end; a cheek of fur below.
        for (x, y, z), out, aim, L, part in (((.030, -.160, 1.598), (.1, -.8, .6), (.50, -.45, .55), .075, 'brow'), ((.062, -.140, 1.612), (.3, -.5, .8), (.72, -.30, .42), .085, 'brow'), ((.092, -.105, 1.606), (.5, -.2, .8), (.88, -.05, .16), .09, 'brow'),
                                             ((.118, -.060, 1.585), (.8, .1, .6), (.85, .35, -.18), .09, 'brow'),
                                             ((.050, -.180, 1.428), (.3, -.8, -.3), (.62, -.20, -.50), .08, 'cheek'), ((.088, -.150, 1.418), (.6, -.5, -.5), (.72, .15, -.55), .085, 'cheek'), ((.122, -.095, 1.432), (.9, 0, -.4), (.60, .60, -.35), .085, 'cheek')):
            tuft(fl, up(x, y, z), out, aim, L * HS * (.86 if part == 'brow' else 1), .086 if part == 'brow' else .07, w, aim=aim, big=False, drop=.06, part=part)
        # Two soft feelers either side of the mouth, turned up.
        P = along([up(*q) for q in ((.022, -.165, 1.432), (.032, -.203, 1.415), (.036, -.224, 1.432), (.032, -.222, 1.462))], np.linspace(0, 1, 6))
        hose(fl, P, np.array([.02, .025, .025, .022, .016, .006]) * HS, w, 'palp', 6, mat=FUR)
    one()
    with fl.other_side():
        one()
    # The wedge of fur between the eyes, and the tuft on top.
    for z, y, n in ((1.44, -.19, 3), (1.485, -.197, 3), (1.53, -.187, 3), (1.575, -.155, 4)):
        for i in range(n):
            x = (i - (n - 1) / 2) * .034
            tuft(fl, up(x, y + abs(x) * .5, z), (x * 5, -1, .1), (x * 3, -.15, -1), .08 * HS, .06, w, lift=.3, big=False, part='face')
    for x in (-.026, 0, .026):
        tuft(fl, up(x, -.135, 1.60), (x * 4, -.8, .5), (x * 6, -.6, -.6), .085 * HS, .06, w, lift=.4, big=False, part='face')
        tuft(fl, up(x, -.105, 1.625), (x * 4, -.4, 1), (x * 12, -.5, .4), .085 * HS, .06, w, lift=.5, drop=0, big=False, part='crown')
    for i in range(13):
        a = math.tau * i / 13
        o = V(math.sin(a), -math.cos(a), 0)
        tuft(fl, up(0, -.06, 1.60) + o * .05, unit(o + V(0, 0, .8)), unit(o * .3 + V(0, .75, .62)), .10 * g.uniform(.8, 1.2), .065, w, lift=.4, drop=0, big=False, part='crown')
    for x, y, z, aim in ((-.05, -.13, 1.41, (-.5, -.5, -.7)), (0, -.155, 1.405, (0, -.7, -.7)), (.05, -.13, 1.41, (.5, -.5, -.7)), (-.09, -.07, 1.42, (-.9, -.1, -.5)), (.09, -.07, 1.42, (.9, -.1, -.5)), (-.03, -.10, 1.395, (-.2, -.3, -1)), (.03, -.10, 1.395, (.2, -.3, -1))):
        tuft(fl, up(x, y, z), (x * 4, -.5, -.8), aim, .10, .075, w, aim=aim, big=False, drop=.1, part='chin')
    # The tongue, wound up like a watch spring.
    n = 15
    th, r = np.linspace(-1.9, 8.6, n), np.linspace(.056, .011, n)
    c = up(0, -.20, 1.372)
    P = np.stack([np.zeros(n), c[1] - np.cos(th) * r, c[2] - np.sin(th) * r], 1)
    P = np.vstack([[up(0, -.16, 1.425)], P])
    hose(fl, P, np.concatenate([[.015], np.linspace(.015, .008, n)]), chain(['tongue_1', 'tongue_2', 'tongue_3'], [.2, .5, .8]), 'tongue', 5, .8, up=(1, 0, 0), mat=WET)


def antennae(fl):
    P = along(ANT, np.linspace(0, 1, 11))
    w = chain([f'ant_l_{i}' for i in range(1, 6)], [.08, .28, .48, .68, .88])
    reach = lambda t: .174 * math.sin(math.pi * min(1, t * .86 + .10)) ** .6
    hose(fl, P, np.linspace(.0145, .008, 11), w, 'stalk', 5, mat=FUR)
    face = unit(V(.55, -.62, -.45))
    comb(fl, P, reach, w, face, pairs=16, fold=(28, -28), width=.026, layer=0)
    comb(fl, P, lambda t: reach(t) * .84, w, face, pairs=16, fold=(62, -62), width=.025, shift=.5, layer=1)


def hooks(fl, at, along_, palm, size, bone, grip=1.0):
    """A small careful hand: two hooks and a thumb. grip: how far they close."""
    e, f = unit(along_), unit(palm)
    s = np.cross(e, f)
    for k, (sp, ln, r) in enumerate(((.42, 1.0, .0105), (-.42, 1.0, .0105), (0, .62, .009))):
        b = np.asarray(at, float) + s * sp * size * .28
        o = unit(e + s * sp * .55)
        q = [b, b + o * size * ln * .45 - f * size * .04, b + o * size * ln * .8 + f * size * .10 * grip, b + o * size * ln * (1.14 - .26 * grip) + f * size * .34 * grip] if k < 2 else [b + f * size * .1 * grip, b + (e * .3 + f * .55 * grip) * size * .7, b + (e * .75 + f * .85 * grip) * size * .7]
        P = along(q, np.linspace(0, 1, 5))
        hose(fl, P, [r, r * .92, r * .75, r * .5, 0], {bone: 1}, 'claw', 4, mat=WET)


def limb(fl, pts, radii, names, stops, furs, kind, n=13, seg=7):
    t = np.linspace(0, 1, n)
    tb = Tube([(*p, r) for p, r in zip(pts, radii)], up=(0, 0, 1))
    w = chain(names, stops)
    skin(fl, tb, t, w, 'limb', seg, FUR, part=kind)
    pelt(fl, tb, [dict(t=a, n=k, L=L, W=W, lift=lift) for a, k, L, W, lift in furs], w, part=kind, big=False, drop=.25, mess=.055)
    return tb


def limbs(fl):
    # The pair it stands on: trousers to below the knee, then shin, then foot.
    limb(fl, [(.10, .005, .95), (.15, -.045, .73), (.178, -.08, .54), (.152, -.02, .33), (.132, .035, .125), (.139, .0, .045), (.154, -.09, .026), (.162, -.15, .02)],
         [.105, .095, .058, .032, .025, .023, .02, .015], ['leg_l_1', 'leg_l_2', 'leg_l_3'], [.16, .45, .8],
         [(.655, 5, .045, .035, .30), (.435, 8, .125, .062, .36), (.40, 9, .125, .065, .38), (.36, 10, .125, .068, .38), (.32, 10, .125, .07, .37), (.28, 11, .125, .072, .36), (.235, 11, .125, .075, .35), (.19, 12, .125, .078, .34), (.14, 12, .125, .08, .32), (.09, 12, .12, .08, .30)], 'leg', 17)
    hooks(fl, (.162, -.155, .024), (.12, -1, -.05), (0, 0, -1), .066, 'leg_l_3', .15)
    # The pair it uses.
    limb(fl, [(.165, -.085, 1.185), (.25, -.115, 1.08), (.30, -.15, .985), (.25, -.27, .985), (.175, -.36, 1.02), (.14, -.40, 1.04)],
         [.065, .062, .042, .032, .024, .021], ['arm_l_1', 'arm_l_2', 'arm_l_3'], [.18, .6, .95],
         [(.60, 5, .065, .04, .30), (.50, 7, .08, .048, .33), (.41, 8, .09, .054, .34), (.32, 9, .10, .06, .35), (.23, 9, .105, .065, .36), (.13, 9, .11, .07, .36)], 'arm', 13)
    hooks(fl, (.137, -.405, 1.043), (-.42, -.80, .36), (-.75, .1, -.35), .075, 'arm_l_3')
    # The pair it keeps folded.
    limb(fl, [(.15, -.10, 1.05), (.205, -.15, .95), (.232, -.18, .868), (.16, -.245, .875), (.078, -.285, .905), (.04, -.298, .922)],
         [.05, .045, .032, .025, .019, .017], ['mid_l_1', 'mid_l_2', 'mid_l_3'], [.18, .6, .95],
         [(.5, 5, .06, .04, .32), (.38, 6, .08, .05, .34), (.26, 7, .095, .055, .36), (.14, 7, .095, .06, .36)], 'mid', 11, 6)
    hooks(fl, (.037, -.30, .924), (-.8, -.25, .5), (-.3, .8, -.2), .054, 'mid_l_3')


def wings(fl, tear=False):
    f = fore_wing((4, .74)) if tear else FORE
    last = len(f.rows)
    share = None if tear else 'fore'
    membrane(fl, f, fore_place, fore_weight, (.014, .004), .010, 'fore', (WING, WING), (0, last - 1), share=share)
    membrane(fl, f, fore_place, fore_weight, (.014, .004), .010, 'fore', (THIN, THIN), (last - 2, last), share=share and 'fore_edge', edge=True)
    last = len(HIND.rows)
    membrane(fl, HIND, hind_place, hind_weight, (.012, .003), .010, 'hind', (WING, WING), (0, last - 1), share='hind')
    membrane(fl, HIND, hind_place, hind_weight, (.012, .003), .010, 'hind', (THIN, THIN), (last - 2, last), share='hind_edge', edge=True)
    # The front edge is a rod with fur on it; that is where a wing is thick.
    r = np.linspace(0, .97, 12)
    P = fore_place(FORE.vein(0, r)) + V(0, .004, 0)
    hose(fl, P, np.interp(r, [0, .3, 1], [.034, .021, .006]), lambda t: fore_weight(0, 0, FORE.vein(0, [t * .97])[0]), 'edge', 6, .8, mat=FUR)
    g = fl.rng
    for at, L, W, w in ((FORE_AT + V(.02, .02, .0), .17, .09, 'fore_l_1'), (HIND_AT + V(.02, .015, -.01), .16, .08, 'hind_l_1')):
        for i in range(6):
            o = unit(V(.75, .55, -.1 - .12 * i) + g.uniform(-.12, .12, 3))
            tuft(fl, at + V(-.02, .02, .05 - .028 * i), (.2, 1, .1), o, L * g.uniform(.8, 1.15), W, {'chest': .5, w: .5}, lift=.22, drop=.05, part='root', big=True)


def wool(fl):
    """A thread of red wool, wound round one shy hand, passed to the other and forgotten there."""
    L, R_ = V(.045, -.300, .918), V(-.045, -.300, .918)
    d = unit(V(-.8, -.25, .5))
    x, y = unit(np.cross(d, (0, 0, 1))), None
    y = np.cross(d, x)
    coil = [L + V(.05, .02, -.03) + d * (.016 * i / 3) + (x * math.cos(i * 1.15) + y * math.sin(i * 1.15)) * .029 for i in range(0, 17)]
    P = along(coil + [(.02, -.335, .885), (-.01, -.345, .862), (-.04, -.335, .872), R_ + V(-.012, -.028, -.004), R_ + V(-.03, -.012, .018), R_ + V(-.045, .012, -.008), (-.085, -.325, .86), (-.088, -.335, .79), (-.078, -.335, .72), (-.088, -.325, .655), (-.080, -.330, .60)], np.linspace(0, 1, 62))

    def w(t):
        if t < .62:
            return {'mid_l_3': 1}
        if t < .74:
            f = float(soft((t - .62) / .12))
            return {'mid_l_3': 1 - f, 'mid_r_3': f}
        return chain(['mid_r_3', 'wool_1', 'wool_2', 'wool_3'], [.80, .87, .93, .98])(t)
    hose(fl, P, np.r_[np.full(61, .0115), .006], w, 'wool', 4, mat=0)


def build(tear=True, seed=3):
    fl = Flesh(128, seed)
    body(fl)
    ruff(fl)
    head(fl)
    for side in (1, -1):
        def one():
            antennae(fl)
            limbs(fl)
            wings(fl, tear and side < 0)
        if side < 0:
            with fl.other_side():
                one()
        else:
            one()
    fl.part('wool')
    wool(fl)
    return fl


# ---------------------------------------------------------------- bones

def flat_f(x, z):
    return tuple(fore_place(V(x, z)))


def flat_h(x, z):
    return tuple(hind_place(V(x, z)))


def bones():
    b = {
        'root': (None, (0, 0, 0), (0, 0, .25)),
        'hips': ('root', (0, .035, .98), (0, .025, 1.10)),
        'chest': ('hips', (0, .025, 1.10), (0, .0, 1.32)),
        'neck': ('chest', (0, .0, 1.32), (0, -.04, 1.455)),
        'head': ('neck', (0, -.04, 1.455), (0, -.06, 1.66)),
        'ruff_f': ('neck', (0, -.08, 1.36), (0, -.24, 1.30)), 'ruff_b': ('neck', (0, .08, 1.38), (0, .24, 1.36)), 'ruff_l': ('neck', (.09, 0, 1.37), (.26, 0, 1.32)),
        'tongue_1': ('head', tuple(up(0, -.165, 1.425)), tuple(up(0, -.25, 1.38))), 'tongue_2': ('tongue_1', tuple(up(0, -.225, 1.33)), tuple(up(0, -.17, 1.34))), 'tongue_3': ('tongue_2', tuple(up(0, -.20, 1.372)), tuple(up(0, -.21, 1.36))),
        'hold': ('chest', (0, -.36, 1.0), (0, -.36, 1.12)),
        'wool_1': ('mid_r_3', (-.085, -.325, .86), (-.08, -.335, .77)), 'wool_2': ('wool_1', (-.08, -.335, .77), (-.08, -.335, .69)), 'wool_3': ('wool_2', (-.08, -.335, .69), (-.08, -.33, .60)),
    }
    t = [TRUNK._mid(TRUNK.c, x) for x in (.47, .575, .665, .755, .845, 1)]
    for i in range(5):
        b[f'tail_{i + 1}'] = (f'tail_{i}' if i else 'hips', tuple(t[i]), tuple(t[i + 1]))
    a = along(ANT, np.linspace(0, 1, 6))
    for i in range(5):
        b[f'ant_l_{i + 1}'] = (f'ant_l_{i}' if i else 'head', tuple(a[i]), tuple(a[i + 1]))
    for n, p, q in (('leg', 'hips', [(.10, .005, .93), (.178, -.08, .54), (.132, .035, .125), (.162, -.17, .015)]),
                    ('arm', 'chest', [(.165, -.085, 1.175), (.30, -.15, .985), (.175, -.36, 1.02), (.10, -.46, 1.075)]),
                    ('mid', 'chest', [(.15, -.10, 1.04), (.232, -.18, .868), (.078, -.285, .905), (.0, -.31, .945)])):
        for i in range(3):
            b[f'{n}_l_{i + 1}'] = (f'{n}_l_{i}' if i else p, q[i], q[i + 1])
    for n, q in (('fore', [flat_f(0, 0), flat_f(.33, -.02), flat_f(.62, -.05), flat_f(.88, -.02)]), ('hind', [flat_h(0, 0), flat_h(.24, -.17), flat_h(.43, -.34), flat_h(.55, -.55)])):
        for i in range(3):
            b[f'{n}_l_{i + 1}'] = (f'{n}_l_{i}' if i else 'chest', q[i], q[i + 1])
    return b


RIG = M.Rig(bones())
HINGE = unit(V(0, math.sin(math.radians(17)), math.cos(math.radians(17))))  # what the wings swing on


def spread(left, right=None, raise_l=0, raise_r=None, curl=.25, hind=.9):
    """Wings swung back (+) or forward (-) from half open, in degrees; raised by some degrees."""
    right = left if right is None else right
    raise_r = raise_l if raise_r is None else raise_r
    p = {}
    for s, a, r in (('l', left, raise_l), ('r', right, raise_r)):
        q = M.mul(M.turn(HINGE, a), M.turn((0, 1, 0), -r))
        h = M.mul(M.turn(HINGE, a * (hind if a > 0 else 2 - hind)), M.turn((0, 1, 0), -r * .5))
        b = M.turn(HINGE, a * curl)
        f = (lambda x: x) if s == 'l' else M.flipped
        p[f'fore_{s}_1'], p[f'hind_{s}_1'] = f(q), f(h)
        p[f'fore_{s}_2'] = p[f'fore_{s}_3'] = p[f'hind_{s}_2'] = f(M.part_way(b, .6))
    return p


# ---------------------------------------------------------------- paint

CREAM = ('#4b2b45', '#80565f', '#b98f7e', '#e0c8a4', '#f6ead0', '#fffaee')   # shadows go plum, never khaki
PEACH = ('#5e2313', '#9c4524', '#d2743c', '#f3a263', '#fbcb97', '#fff0da')
ORANGE = ('#5e2313', '#8f3518', '#c04c22', '#e86a32', '#f58f52', '#ffb98a')
PLUM = ('#2a1530', '#4a2352', '#743a7d', '#a45ba5', '#cf8fc8', '#efc6e3')
DUSK = ('#141838', '#232c5e', '#374c8a', '#5575b2', '#8aa6d4', '#c6d6ee')
GOLD = ('#6b3d0c', '#a5630f', '#d98a1f', '#ffb84a', '#ffd587', '#fff0c4')
EYE = ('#0c0308', '#22050f', '#3f0a1e', '#64132f', '#94304c', '#cf6a7e')      # garnet, nearly black
OCHRE = ('#4a2410', '#7c421a', '#b0702c', '#d99c4c', '#f0c27e', '#fbe0b0')
WINE = ('#2b0f1f', '#4f1a33', '#7d2b49', '#a9455f', '#cf7480', '#f0b3a8')
ROSE = ('#4b1d2e', '#80394a', '#b4646a', '#d9938c', '#f0c0ae', '#fde6d4')
RUST = ('#3a140c', '#6b2413', '#a5401d', '#d3652f', '#ef9350', '#ffc48a')
STRAW = ('#4d3312', '#7d5a20', '#b08a38', '#d8b65a', '#f0d98e', '#fff4cf')
BUFF = ('#5b3f22', '#8d6a3c', '#bd9a62', '#dcc08c', '#f2dfb6', '#fff6e0')

# Often two are in the shop at once, and no two are alike. Same shape, other scales. fore, hind: where
# the eye is and how big. line: how far in from the edge of each wing the wavy line runs.
LOOKS = {
    1: dict(top=ORANGE, under=PEACH, band=DUSK, late=PLUM, window=GOLD, ring=GOLD, iris=DUSK, fore=((.445, -.115), .097), hind=((.395, -.365), .120), line=(.205, .185), fur=(1, 1, 1)),
    2: dict(top=WINE, under=ROSE, band=RUST, late=WINE, window=CREAM, ring=RUST, iris=GOLD, fore=((.520, -.130), .074), hind=((.400, -.355), .142), line=(.170, .205), fur=(1.0, .965, .90)),
    3: dict(top=STRAW, under=BUFF, band=PLUM, late=DUSK, window=ROSE, ring=WINE, iris=ROSE, fore=((.400, -.105), .108), hind=((.385, -.375), .096), line=(.240, .155), fur=(.97, .99, 1.0))}


def on_wing(c, wing, kind, face):
    """For the pixels of one face of one wing: where they lie on the flat wing, in units, how far in
    from the worn edge, how far from the nearest vein, and which cell they are in."""
    q = c.of(kind, face=face)
    i, j = c.place()
    off = np.array([p['off'] if 'off' in p else (0, 0) for p in c.fl.patches] + [(0, 0)], float)[c.pid]
    x, z = (i + off[..., 0] + .5) / c.fl.k, -(j + off[..., 1] + .5) / c.fl.k
    a, r = c.s, np.clip(c.t, 0, 1)
    n = len(wing.veins)
    rr = np.linspace(0, 1, 33)
    V_ = np.array([wing.vein(k, rr) for k in range(n)])                       # vein, step, xz
    step = np.linalg.norm(np.diff(V_, axis=1), axis=2)
    left = np.concatenate([np.cumsum(step[:, ::-1], 1)[:, ::-1], np.zeros((n, 1))], 1)   # still to go to the edge
    gap = np.linalg.norm(np.diff(V_, axis=0), axis=2)                         # to the next vein, at each step

    def table(T, u, w):
        u0 = np.clip(np.floor(u).astype(int), 0, T.shape[0] - 2) if T.shape[0] > 1 else 0
        w = np.clip(w * 32, 0, 32)
        w0 = np.clip(np.floor(w).astype(int), 0, 31)
        f, g = np.clip(u - u0, 0, 1), w - w0
        return (T[u0, w0] * (1 - f) + T[u0 + 1, w0] * f) * (1 - g) + (T[u0, w0 + 1] * (1 - f) + T[u0 + 1, w0 + 1] * f) * g

    cell = np.clip(np.floor(a).astype(int), 0, n - 2)
    f = np.clip(a - cell, 0, 1)
    w32 = np.clip((r * 32).astype(int), 0, 32)
    wide = gap[cell, w32]
    m = table(left, a, r)
    v = np.minimum(f, 1 - f) * wide
    front = np.concatenate([np.zeros((1, 33)), np.cumsum(gap, 0)])[cell, w32] + f * wide   # in from the leading edge
    return dict(q=q, x=x, z=z, r=r, m=m, v=v, f=f, cell=cell, front=front, root=np.hypot(x, z), peak=np.abs(2 * f - 1) ** 1.6, i=i, j=j)


def spot(w, at, R, squash=1.0, tilt=0.0):
    """How far out of an eye spot each pixel lies: 0 in the middle, 1 at its rim. And up/down in it."""
    t = math.radians(tilt)
    x, z = w['x'] - at[0], w['z'] - at[1]
    u, v = x * math.cos(t) + z * math.sin(t), (-x * math.sin(t) + z * math.cos(t)) / squash
    return np.hypot(u, v) / R, u / R, v / R


def paint_wing(c, wing, kind, face, P, base):
    """One face of one wing. P: one of LOOKS. base: how far out from the hinge its dark foot reaches."""
    from coat import noise
    eye, line = P[kind], P['line'][kind == 'hind']
    w = on_wing(c, wing, kind, face)
    q, m, v, f, peak = w['q'], w['m'], w['v'], w['f'], w['peak']
    top, hind = face == 1, kind == 'hind'
    px = 1 / c.fl.k
    soft_ = noise(np.stack([w['x'], w['z']], -1), .07, 3 + hind) - .5
    # Scales: rows of tiny tiles that only show up close.
    scale = np.where((w['i'] + (w['j'] // 2) * 1) % 3 == 0, -.45, .12) + np.where(w['j'] % 2 == 0, .12, -.12)
    shade = (c.open - .62) * 1.5
    ground = P['top'] if top else P['under']
    level = (3.3 if hind else 2.9) if top else 3.1
    # The field: deep at the foot and along the front, light around the eye.
    d, ex, ez = spot(w, eye[0], eye[1])
    glow = np.clip(1.9 - d, 0, 1) * (1.0 if top else 1.5)
    val = level + soft_ * 1.1 + scale + shade + glow + np.clip(w['root'] - .15, 0, .5) * 1.4 - np.clip(.07 - w['front'], 0, 1) * 14 * (not hind)
    c.lay(ground, val, q, .7)
    halo = 1.34 if top else 1.7
    pale = q & (d < halo + soft_ * .5) & (d > .9)
    c.lay(CREAM, 4.5 - (d - 1) * 2.2 + scale, pale & ((d < halo - .16) | (((w['i'] + w['j']) % 2 == 0))), .6)
    # Dark foot of the wing with a pale line round it.
    zig = .028 * np.sin(np.arctan2(w['z'], w['x']) * 11)
    b = w['root'] - base - zig
    c.lay(PLUM if top else P['top'], 2.6 + (b / base) * 1.6 + scale * 1.2 + soft_ + shade, q & (b < 0), .7)
    c.lay(CREAM, 4.3 + scale, q & (np.abs(b - 1.6 * px) < 1.6 * px), .4)
    c.lay(PLUM, 1.2, q & (np.abs(b + 1.2 * px) < 1.3 * px), .3)
    # The wavy line, dark inside and pale outside, a point on every vein.
    L = m - (line - .030 * peak)
    c.lay(PLUM, 1.1 if top else 2.2, q & (np.abs(L) < 2.0 * px), .3)
    c.lay(CREAM, 4.4, q & (L < -2.0 * px) & (L > -4.2 * px), .4)
    # Dusk, between the line and the edge. It gets later towards the outside.
    late_ = P['late']
    band = q & (L <= -4.2 * px)
    t = np.clip(m / (line - .03), 0, 1)
    c.lay(P['band'], (1.1 + t * 2.0 if top else 2.4 + t * 1.6) + soft_ * .9 + scale * .8, band, .9)
    late = t + soft_ * .25
    c.lay(late_, 2.5 + scale * .6 - (late - .8) * 2, band & ((late > .80) | ((late > .70) & ((w['i'] + w['j']) % 2 == 0))), .3)
    # A lit window in every cell.
    k = np.hypot((f - .5) * np.maximum(v / np.maximum(np.minimum(f, 1 - f), 1e-3), 1e-3) / 1.35, (m - .074) * 1.15)
    size = .0215 if not hind else .023
    c.lay(P['window'], 2.2, band & (k < size + 1.5 * px), .4)
    c.lay(P['window'], 5.0 - k / size * 1.3, band & (k < size), .4)
    # The worn edge: pale, a dark stitch where each vein ends.
    rim = .040 + soft_ * .012
    c.lay(CREAM, 4.4 + scale * .6 - np.clip(m / rim, 0, 1) * .9, q & (m < rim), .5)
    c.lay(CREAM, 1.6, q & (m < rim) & (v < 1.1 * px), .3)
    # Veins: a shade darker than whatever they cross.
    vein = q & (v < .75 * px) & (m > rim) & (w['root'] > .05)
    c.color[vein, :3] *= .74
    # The front edge.
    if not hind:
        c.lay(PLUM, 1.7 + w['front'] / .034 + scale, q & (w['front'] < .034), .5)
        c.lay(CREAM, 4, q & (w['front'] > .034) & (w['front'] < .034 + 1.7 * px) & (w['root'] > .1), .3)
        # A dark comma near the tip.
        cm = spot(w, (.80, -.045), .046, .55, -28)[0]
        c.lay(PLUM, .7, q & (cm < 1), .3)
        c.lay(CREAM, 4.6, q & (cm >= 1) & (cm < 1.45) & (w['z'] > -.05 + (w['x'] - .8) * -.4), .3)
    # The eye.
    out = q & (d < 1)
    c.lay(PLUM, .55, out, .2)
    c.lay(P['ring'], 3.2 + ez * .9 if top else 3.6, out & (d < .80), .5)
    c.lay(PLUM, .8, out & (d < .62), .2)
    c.lay(P['iris'], 3.2 + ez * 1.8, out & (d < .57), .6)
    c.lay(DUSK, 0, out & (d < .32), 0)
    c.lay(P['iris'], 5, out & (d < .57) & (d > .40) & (ez > .16) & (np.abs(ex) < .34), .3)
    c.flat('#fffaee', out & (np.hypot(ex + .10, ez - .13) < (.10 if not hind else .095)))
    return w


def paint(fl, rays=42, look=1):
    from coat import Coat, dice
    c = Coat(fl, rays=rays)
    P = LOOKS[look]
    s, t, o = c.s, c.t, c.open
    i, j = c.place()
    each = c.own(2) - .5
    deep = np.clip(o - .50, -.5, .3)
    lock, mid = c.locks(c.of('tuft'))
    hair = dice(c.pid * 977 + i, 5) - .5

    def fur(ramp, where, base, tip=.8, root=.6, streak=.9, air=1.9):
        """Every lock its own shade, thin lines between, darker where little air gets in. It is mostly
        seen from below, against the lie of the fur, so the roots must not go dark."""
        c.lay(ramp, base + np.clip(t - .5, 0, 1) * tip * 1.6 - np.clip(.4 - t, 0, 1) * root * 2 + (lock - .5) * streak + hair * .5 * streak - (mid < .34) * (t > .25) * .6 + each * .45 + deep * air, where, .45)

    # ---- skin under the fur: a warm dark, so a gap is a shadow and never a hole
    trunk = c.of('core')
    c.lay(CREAM, 3.2 + deep * 2 + hair * 1.4, trunk, .5)
    c.lay(ORANGE, 2.7 + deep * 2 + hair * 1.4, trunk & (c.z < .95) & c.of('core', part='trunk'), .5)
    # ---- chest, collar, head
    fur(CREAM, c.of('tuft', part='chest'), 4.0)
    fur(CREAM, c.of('tuft', part=('ruff', 'root')), 4.2)
    # The head wears another colour than the collar, or from below the one swallows the other. Only
    # round the eyes it is pale: a dark eye in a pale ring is what says where the head is.
    head_, round_eye = c.of('tuft', part=('mane', 'crown', 'chin')), np.linalg.norm(np.stack([np.abs(c.x), c.y, c.z], -1) - EYE_AT, axis=-1)
    fur(PEACH, head_, 2.75, 1.0, .5, 1.0, 2.2)
    fur(CREAM, head_ & (round_eye < .150 + lock * .012), 4.3)
    fur(CREAM, c.of('tuft', part=('face', 'brow', 'cheek')), 4.4, .7, .5, .8)
    # Every lock ends in ochre. That holds the outline when something pale is behind it.
    tip = lambda where, long=.09, v=3.0: c.lay(OCHRE, v + (lock - .5) * 1.2 + deep * 2, where & (t > c.end - long - lock * .05), .4)
    tip(c.of('tuft', part='ruff'))
    tip(c.of('tuft', part='chest'), .06)
    c.lay(PEACH, 3.4 + t * 1.4 + hair + deep * 2, c.of('palp'), .5)
    # ---- tail: each ring starts in a plum line, burns orange and ends pale
    ring = c.note('ring')
    tail = c.of('tuft', part='tail')
    fur(ORANGE, tail, 3.6 + (3 - ring) * .08, 1.4, .3, 1.0)
    fur(CREAM, tail & (t > .70 + lock * .14), 3.7, .8, 0, .8)
    c.lay(PLUM, 2.1 + hair + deep * 1.5, tail & (t < .20 + lock * .10), .4)
    # ---- limbs
    for part, warm in (('leg', .45), ('arm', .5), ('mid', .5)):
        far = c.note('t')
        w = c.of('tuft', part=part)
        fur(CREAM, w, 4.0)
        cuff = w & (far > .24) & (t > .58 - (far - .24) * 2.2 + lock * .16)
        fur(PEACH, cuff, 3.4, 1.0, 0, 1.0)
        tip(w & ~cuff, .06)
    limb = c.of('limb')
    knee = np.where(c.of('limb', part='leg'), .47, .5)
    c.lay(PLUM, 2.1 + deep * .7 + np.cos((s - .5) * math.tau) * .5 + np.where((j % 9) < 1, -.9, 0), limb, .5)
    c.lay(CREAM, 3.2 + deep * 2 + hair * 1.4, limb & (t < knee), .5)
    c.lay(CREAM, 3.4 + deep, limb & (np.abs((t * 23) % 5 - 2.5) < .35) & (t > .6), .4)
    c.lay(PLUM, 1.0 - t * .8 + np.where(s < .3, .8, 0), c.of('claw'), .3)
    # ---- antennae
    c.lay(GOLD, 2.0 + (o - .5) * 1.5 + np.where(np.abs(s - .5) < .2, .8, 0), c.of('stalk'), .4)
    c.lay(GOLD, 2.4 + t * 2.0 + (o - .6) * 2.2 + c.note('t') * .6, c.of('tooth'), .5)
    # ---- the wool: two plies, going round
    c.lay(('#6e1420', '#a5242a', '#d23f34', '#ee6a52'), 1.7 + np.where((j + np.round(s * 5)) % 4 < 2, .8, -.5) + deep, c.of('wool'), .3)
    # ---- tongue
    c.lay(PLUM, 2.4 + (o - .5) * 2 + np.where((j // 2) % 3 == 0, -.8, 0), c.of('tongue'), .4)
    # ---- the front rod of the wing
    c.lay(PLUM, 2.0 + deep * .5 + hair * .9 + np.where(np.abs(s - .5) < .2, .5, 0), c.of('edge'), .5)
    # ---- eyes: dark, deep, and each of them holds the light. The lights are painted, because the
    # engine's own shine spreads into a grey patch at this size: one above, and a smaller one below
    # its middle, which is the one the floor sees.
    e = c.of('eye')
    d = np.hypot(s, t)
    net = np.where((i + (j % 2) * 2) % 4 == 0, .4, 0)
    c.lay(EYE, .3 + np.clip(d - .45, 0, 1) * 3.2 + np.clip(-t, 0, 1) * .8 + net, e, .5)
    c.lay(EYE, 3.4 + net, e & (np.abs(d - .74) < .10) & (t < -.10) & (np.abs(s - .02) < .52), .5)      # light that has gone through it
    c.flat(CREAM[2], e & (d > .93))
    tube = e & (np.hypot((s + .10) / 1.1, t - .24) < .13)
    low = e & (np.hypot((s + .16) / 1.1, t + .20) < .105)
    c.flat('#fffaee', tube | low)
    # ---- wings
    for kind, wing, base in (('fore', FORE, .20), ('hind', HIND, .16)):
        for face in (1, -1):
            with c.within(c.of(kind, face=face)):
                w = paint_wing(c, wing, kind, face, P, base)
                q = w['q']
                thin = np.clip(1 - w['m'] / .40, 0, 1)
                c.shine((.26 if face == 1 else .34) + thin * .16, q)
                glass = c.of(kind, face=face, edge=True)
                c.clear(np.clip(.56 + w['m'] / .06 * .4, .5, .95), glass)
                c.shine(.58, glass)
    c.color[c.of('tuft'), :3] *= P['fur']
    # ---- a little light of its own everywhere, more where the air gets in
    rest = c.on & ~c.of('fore', 'hind')
    c.shine(.17 + .15 * np.clip(o * 1.3, 0, 1), rest)
    # Down there the shop is green and dim, and cream in green shade is khaki. So the fur answers:
    # warm at its tips, plum wherever little air gets in.
    fuzz = c.of('tuft') | trunk
    c.shine(.14 + .36 * np.clip(o * 1.3 - .2, 0, 1) * np.clip(.55 + t * .6, 0, 1), fuzz)
    c.lum[fuzz] *= (1.12, .94, .70)
    pale = fuzz & ~tail & ~(trunk & (c.z < .95) & c.of('core', part='trunk'))
    k = np.clip((.70 - o) / .5, 0, 1)[pale][:, None]
    c.lum[pale] = c.lum[pale] * (1 - k) + np.array((.29, .13, .28)) * k
    c.shine(.75, e)
    c.shine(1.0, tube | low)
    return c


import moth_acts as acts  # noqa: E402

acts.RIG, acts.HINGE = RIG, HINGE
ACTIONS = acts.ACTIONS
STAND = {'half open': {}, 'waiting': spread(24, 48)}
MATERIALS = ('fur_cut_two_emit', 'shell_wet_emit', 'wing_emit', 'edge_glass_emit')
SLOTS = (('', True), ('wet', False), ('', False), ('glass', False))
REVIEW = {'face': ((0, -.12, 1.5), .7), 'chest': ((0, 0, 1.15), .9)}
