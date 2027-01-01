"""The Lodger. It does not stand on its floor, as all the others do in the glass: it hangs from it, by the
feet, under its own stain. So its hair hangs, and its arms, away from us. Long, grey, wet, a collarless shirt,
braces, trousers that were somebody else's. Once it has seen you it folds itself up towards the glass.

The game mixes two loops (native/view/guests/lodger_view.gd): far, asleep or nearly; and near, with its face
against the underside of the tiles and its hands at the rim of the stain."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
import gait as G  # noqa: E402
from flesh import Flesh, V, along, ball, blend, clothe, grid, hose, limb, mix, nets, soft, unit  # noqa: E402
import motion as M  # noqa: E402
from motion import Act, lean, mul, nod, twist  # noqa: E402

MATERIALS = ('wet', 'wet_emit')
SLOTS = (('', False), ('', False))
LOOKS = (1,)
HIPS, CHEST, NECK, HEAD = V(0, .02, 1.02), V(0, .03, 1.27), V(0, .01, 1.56), V(0, -.02, 1.67)
FACE = V(0, -.055, 1.790)
SH, EL, WR = V(.165, .02, 1.485), V(.285, -.03, 1.900), V(.250, -.12, 2.300)
LEG = (V(.075, .01, 1.00), V(.115, -.05, .535), V(.070, .035, .085), V(.085, -.215, .018))
FING = [V(.215, -.155, 2.375), V(.238, -.160, 2.392), V(.262, -.155, 2.390), V(.284, -.140, 2.372)]


def bones():
    b = {'root': (None, (0, 0, 0), (0, 0, .2)),
         'hips': ('root', HIPS, CHEST), 'chest': ('hips', CHEST, NECK), 'neck': ('chest', NECK, HEAD), 'head': ('neck', HEAD, HEAD + V(0, 0, .28)), 'jaw': ('head', FACE + V(0, .03, -.075), FACE + V(0, -.05, -.150))}
    for i, (a, c) in enumerate(zip(LEG[:3], LEG[1:])):
        b[f'leg_l_{i + 1}'] = (f'leg_l_{i}' if i else 'hips', a, c)
    b['arm_l_1'], b['arm_l_2'], b['arm_l_3'] = ('chest', SH, EL), ('arm_l_1', EL, WR), ('arm_l_2', WR, FING[1])
    for i, f in enumerate(FING):
        d = unit(f - WR) * V(1.1, 1, 1)
        b[f'fin_l_{i}'] = ('arm_l_3', f, f + d * .11)
        b[f'tip_l_{i}'] = (f'fin_l_{i}', f + d * .11, f + d * .21 - V(0, .012, 0))
    b['thumb_l'] = ('arm_l_3', WR + V(-.030, -.020, .022), WR + V(-.085, -.070, .125))
    for i in range(3):
        b[f'hair_{i}'] = (f'hair_{i - 1}' if i else 'head', FACE + V(0, .05, .12 + .17 * i), FACE + V(0, .05, .29 + .17 * i))
    return b


RIG = M.Rig(bones())


def face(p):
    q = (p - FACE) * V(1, 1, 1)
    d = ball(q, (0, .045, .060), (.086, .112, .100))
    d = blend(d, limb(q, [(0, .000, .01, .070), (0, -.014, -.075, .050), (0, -.020, -.132, .034)], 8)[0], .035)
    for k in (-1, 1):
        d = blend(d, limb(q, [(.030 * k, -.082, .030, .013), (.066 * k, -.062, .016, .013), (.080 * k, -.020, -.010, .012)], 8)[0], .016)     # brow and cheek
        d = blend(d, limb(q, [(.052 * k, -.046, -.030, .012), (.060 * k, -.010, -.050, .010)], 6)[0], .012)
        d = -blend(-d, ball(q, (.034 * k, -.088, .004), (.024, .030, .020)), .008)                   # where the eyes are
        d = -blend(-d, ball(q, (.060 * k, -.040, -.075), (.016, .030, .034)), .014)                  # and no cheeks to speak of
        d = blend(d, ball(q, (.094 * k, .030, -.005), (.012, .026, .036)), .008)
    d = blend(d, limb(q, [(0, -.080, .020, .010), (0, -.100, -.030, .013), (0, -.098, -.044, .016)], 8)[0], .010)      # a long nose
    d = -blend(-d, ball(q, (0, -.072, -.090), (.026, .030, .020)), .007)                             # the mouth stands open
    return d


def build(seed=11):
    fl = Flesh(128, seed)
    # ---- shirt and trousers, in rings that have nobody much in them
    def tube(rows, w, kind, seg=12, **i):
        a = np.linspace(0, math.tau, seg + 1)
        rows = along([(*r, 0) if len(r) == 5 else r for r in rows], np.linspace(0, 1, len(rows) * 3))
        P = np.array([[V(x + math.cos(t) * rx * (1 + .05 * math.sin(3 * t + z * 31)), y + math.sin(t) * ry * (1 + .05 * math.sin(4 * t - z * 23)), z) for t in a] for x, y, z, rx, ry, *_ in rows])
        return grid(fl, P, w, kind, inside=rows[:, :3], **i)

    def torso(p, *_):
        k = float(soft((p[2] - 1.10) / .20))
        n = float(soft((p[2] - 1.53) / .05)) * (abs(p[0]) < .09)
        return {'hips': (1 - k), 'chest': k * (1 - n), 'neck': k * n}
    tube([(0, .02, .955, .128, .088), (0, .022, 1.08, .118, .080), (0, .028, 1.20, .124, .088), (0, .026, 1.34, .146, .098), (0, .022, 1.45, .158, .090), (0, .014, 1.520, .110, .070), (0, .006, 1.565, .060, .056)], torso, 'shirt')
    for k, s in ((1, 'l'), (-1, 'r')):
        m = V(k, 1, 1)
        # braces
        for front in (-1, 1):
            y = -1 if front < 0 else 1
            line = [V(.070 * k, .020 + y * .094, 1.00), V(.066 * k, .025 + y * .096, 1.20), V(.074 * k, .024 + y * .106, 1.36), V(.090 * k, .020 + y * .080, 1.475), V(.096 * k, .018, 1.535)]
            hose(fl, line, .0125, lambda t: {'hips': 1 - float(soft((t - .18) / .35)), 'chest': float(soft((t - .18) / .35))}, 'brace', 4, flat=.5, up=(0, 1, 0), which=0)
        # a sleeve rolled above the elbow: it has slid down, which for it is up
        aim = lambda a, b, t: mix(a, b, t)

        def arm(t, s=s):
            j = float(soft((t - .43) / .12))
            h = float(soft((t - .93) / .05))
            c = float(1 - soft(t / .12)) * .6
            return {'chest': c, f'arm_{s}_1': (1 - j) * (1 - c), f'arm_{s}_2': j * (1 - h), f'arm_{s}_3': j * h}
        S, E, W_ = SH * m, EL * m, WR * m
        hose(fl, [S - V(.045 * k, 0, .03), S + V(.01 * k, 0, .03), aim(S, E, .25), aim(S, E, .55), aim(S, E, .80), aim(S, E, .84)], [.062, .066, .058, .054, .058, .046], lambda t, s=s: {'chest': float(1 - soft(t / .30)) * .7, f'arm_{s}_1': 1 - float(1 - soft(t / .30)) * .7}, 'shirt', 9, up=(0, 1, 0), root=True)
        hose(fl, [aim(S, E, .5), aim(S, E, .80), aim(S, E, .96), E, aim(E, W_, .06), aim(E, W_, .30), aim(E, W_, .70), aim(E, W_, .93), W_ + unit(W_ - E) * .02], [.030, .028, .034, .038, .034, .034, .026, .024, .022], lambda t, s=s: arm(.30 + .70 * t), 'skin', 8, up=(0, 1, 0), root=True)
        # a hand like a rake
        pal = [W_ - unit(W_ - E) * .01] + [mix(W_, mix(FING[1], FING[2], .5) * m, t) for t in (.35, .75, 1.05)]
        hose(fl, pal, [.022, .036, .044, .034], {f'arm_{s}_3': 1}, 'skin', 8, flat=.48, up=(0, 1, 0), root=True)
        for i, f in enumerate(FING):
            d = unit(f - WR) * V(1.1, 1, 1)
            l = (.20, .225, .215, .175)[i]
            pts = [(f - d * .02), f, f + d * .05, f + d * .105, f + d * .15, f + d * l * .93 - V(0, .010, 0), f + d * l - V(0, .014, 0)]
            hose(fl, [q * m for q in pts], [.0115, .0140, .0105, .0135, .0098, .0085, .004], lambda t, i=i, s=s: {f'fin_{s}_{i}': 1 - float(soft((t - .48) / .14)), f'tip_{s}_{i}': float(soft((t - .48) / .14))}, 'finger', 6, up=(0, 1, 0), root=True, which=i)
        a, b = (WR + V(-.022, -.010, .010)) * m, (WR + V(-.085, -.070, .125)) * m
        hose(fl, [a, mix(a, b, .4), mix(a, b, .75), b], [.015, .0135, .0115, .005], {f'thumb_{s}': 1}, 'finger', 6, up=(0, 1, 0), root=True, which=4)
        # ---- legs
        L = [q * m for q in LEG]

        def leg(p, *_, s=s):
            k1, k2 = float(soft((1.02 - p[2]) / .12)), float(soft((.585 - p[2]) / .11))
            return {'hips': 1 - k1, f'leg_{s}_1': k1 * (1 - k2), f'leg_{s}_2': k1 * k2}
        rows = []
        for t, r in ((0, .084), (.25, .078), (.48, .066), (.56, .068), (.75, .060), (.90, .064), (.94, .062)):
            q = mix(L[0] + V(.0, .01, .02), L[1], t / .5) if t < .5 else mix(L[1], L[2], (t - .5) / .5)
            rows.append((q[0], q[1], q[2], r, r * .95))
        tube(rows, leg, 'trouser', 10)
        sh = [mix(L[1], L[2], t) for t in (.62, .88, 1.0)] + [L[2] - V(0, 0, .028)]
        hose(fl, sh, [.030, .027, .032, .030], {f'leg_{s}_2': 1}, 'skin', 7, up=(0, 1, 0), root=True)
        f0 = L[2] + V(0, .035, -.045)
        hose(fl, [f0, L[2] + V(0, -.02, -.030), mix(L[2], L[3], .55) + V(0, 0, .002), L[3] + V(0, .035, .004)], [.026, .037, .034, .030], {f'leg_{s}_3': 1}, 'skin', 8, flat=.72, up=(1, 0, 0), root=True)
        for i in range(5):
            o = L[3] + V((i - 2) * .0145 * k - .004 * k, .032 + .006 * abs(i - 1), .004)
            hose(fl, [o, o + V(0, -.032, .006), o + V(0, -.064 + .007 * i, -.004)], [.0095, .0098, .0055], {f'leg_{s}_3': 1}, 'finger', 5, up=(1, 0, 0), root=True, which=5)
    # ---- neck and head
    hose(fl, [NECK - V(0, 0, .03), NECK + V(0, -.006, .05), HEAD + V(0, .008, .05)], [.040, .035, .042], lambda t: {'neck': 1 - float(soft((t - .6) / .4)), 'head': float(soft((t - .6) / .4))}, 'skin', 8, up=(0, 1, 0), root=True)
    v, n, f = nets(face, (-.13, -.20, 1.60), (.13, .13, 1.98), .0185)

    def chart(p, who=None):
        q = p - FACE
        a = np.arctan2(q[:, 0], -q[:, 1] + .05)
        return np.zeros(len(p)), a * .085, q[:, 2], np.full(len(p), math.tau * .085)
    clothe(fl, v, n, f, chart, lambda ps: [({'head': 1} if p[2] > FACE[2] - .078 else {'head': .35, 'jaw': .65}) for p in ps], 'face')
    for k in (-1, 1):
        from flesh import dome
        dome(fl, FACE + V(.034 * k, -.062, .006), (0, -1, 0), .0150, {'head': 1}, 'eye', 2, 6, 1, cover=100, mat=1)
    for i in range(5):
        x = (i - 2) * .010
        hose(fl, [FACE + V(x, -.078 + 9 * x * x, -.066), FACE + V(x * .9, -.082 + 9 * x * x, -.098 - .006 * (i % 2))], [.0052, .0030], {'head': 1}, 'tooth', 4, up=(1, 0, 0))
    # ---- hair: it has not been wrung out. Hanging, so from here it goes up
    g = np.random.default_rng(3)
    for i in range(26):
        a = math.tau * (i * .618 % 1)
        r = .35 + .65 * math.sqrt((i + .5) / 26)
        o = FACE + V(math.sin(a) * .082 * r, .048 - math.cos(a) * .098 * r, .060 + .098 * math.sqrt(max(0, 1 - r * r * .96)))
        L = g.uniform(.30, .56) * (1.0 if math.cos(a) < .3 else .72)
        out = V(math.sin(a) * .05, -math.cos(a) * .045, 0) * r
        pts = [o - V(0, 0, .012), o + out * .9 + V(0, 0, .05), o + out * 1.1 + V(.01 * math.sin(i), .01 * math.cos(i * 2), L * .5), o + out * .6 + V(.022 * math.sin(i * 1.7), .018 * math.cos(i * 1.3), L)]

        def hang(t, L=L):
            z = t * L / .17
            j = min(2, int(z))
            k = float(soft(z - j)) if j < 2 else 0
            q = {f'hair_{j}': 1 - k}
            if k:
                q[f'hair_{j + 1}'] = k
            if t < .2:
                w = 1 - t / .2
                q = {n: x * (1 - w) for n, x in q.items()}
                q['head'] = w
            return q
        hose(fl, along([(*q, 0) for q in pts], np.linspace(0, 1, 7))[:, :3], np.array([.016, .0165, .015, .014, .012, .0095, .004]), hang, 'hair', 5, up=(0, 1, 0), root=True, which=i)
    return fl


SKIN = ('#1c2a2a', '#3c5250', '#6d8480', '#9db0a6', '#c9d5c4', '#eef2dc')
SHIRT = ('#1e2826', '#414e48', '#6c786c', '#939c8a', '#b6bba4', '#d2d4bc')
CLOTH = ('#0a0f14', '#151e26', '#243039', '#36464e', '#4e6066')
HAIR = ('#0d1516', '#1f2c2b', '#3a4945', '#5c6b62', '#85907f', '#aeb59e')


def paint(fl, rays=42, look=1):
    from coat import Coat, noise
    c = Coat(fl, rays)
    P, z, s, t = c.p, c.z, c.s, c.t
    n, big = noise(P, .026, 1), noise(P * V(1, 1, .5), .11, 2)
    air = c.open - .58
    # The light it has comes from above it, which is below us.
    v = 2.6 + 2.5 * air + (n - .5) * .9 + (big - .5) * .9 - .35 * c.n[..., 2] - .25 * c.n[..., 1]
    c.lay(SKIN, v + .5, c.of('skin', 'finger', 'face'), .5)
    vein = (np.abs(noise(P * V(1, 1, .4), .05, 5) - .5) < .030) & c.of('skin')
    c.lay(SKIN, v - 1.0, vein, .5)
    nail = c.of('finger') & (t > .84)
    c.lay(('#1a2222', '#36403c', '#5a6456'), 1.0 + n, nail, .4)
    joint = c.of('finger') & (np.abs(t - .50) < .05)
    c.lay(SKIN, v - .7, joint, .5)
    q = P - FACE
    f = c.of('face')
    for k in (-1, 1):
        e = np.linalg.norm((q - V(.034 * k, -.088, .004)) / V(.028, .060, .024), axis=-1)
        c.lay(('#05090a', '#101a1c', '#26363a', '#4c6060'), 3.2 * e - .2 + (n - .5) * .6, f & (e < 1.15), .4)
    e = np.linalg.norm((q - V(0, -.072, -.090)) / V(.029, .050, .024), axis=-1)
    c.lay(('#060606', '#140a0c', '#35201f', '#5f4a44'), 3.0 * e - .3, f & (e < 1.1), .4)
    for x in (.020, .046):                                     # lines from the nose down
        c.lay(SKIN, v - .9, f & (np.abs(np.abs(q[..., 0]) - x - (.02 * (x > .03)) * np.abs(q[..., 2] + .05) * 9) < .004) & (q[..., 2] < -.035) & (q[..., 2] > -.125) & (q[..., 1] < -.03), .4)
    q = c.of('shirt')
    fold = np.sin(np.arctan2(P[..., 1], P[..., 0]) * 7 + P[..., 2] * 9) * .7
    stain = noise(P, .16, 8) > .60
    c.lay(SHIRT, v + .4 + fold, q, .5)
    c.lay(SHIRT, v - .8 + fold * .6, q & stain, .5)
    front = q & (np.abs(P[..., 0]) < .006) & (P[..., 1] < 0) & (z > 1.02) & (z < 1.55)
    c.lay(SHIRT, v - 1.3, front, .3)
    for zb in (1.14, 1.25, 1.36, 1.47):
        c.flat('#2c3430', q & (np.hypot(P[..., 0], z - zb) < .012) & (P[..., 1] < 0))
    c.lay(('#1a0f0c', '#3c2018', '#5f3424', '#80503a'), 1.6 + 1.9 * air + n, c.of('brace'), .5)
    q = c.of('trouser')
    c.lay(CLOTH, 2.1 + 2.3 * air + (big - .5) + (n - .5) * .6 + .5 * np.sin(z * 40 + 2 * np.sin(z * 11)), q, .5)
    st = q & ((np.arctan2(P[..., 1], np.abs(P[..., 0]) - .09) * 7 / math.pi) % 1 < .18)
    c.lay(CLOTH, 3.3 + 1.5 * air + (n - .5), st, .5)
    c.lay(HAIR, 2.0 + 2.6 * air + (n - .5) * 1.4 + 1.5 * t + .8 * np.sin(c.note('which') * 2.3), c.of('hair'), .5)
    c.lay(('#3c3a28', '#8d8a64', '#cfca98'), 2.3 * (1 - t) + n * .5, c.of('tooth'), .4)
    q = c.of('eye')
    r = np.hypot(s, t)
    c.lay(('#4f5c46', '#9aa67c', '#dfe6b4'), 2.3 - 1.6 * r, q, .3)
    c.flat('#0a0d0a', q & (r < .16))
    c.shine(.8, q & (r >= .16), '#c6d88a')
    return c


def rest(a, hang=1.0, k=0.0):
    a.loose([[f'hair_{i}' for i in range(3)]], (1.6, 1.0), .25, .5)
    return a.tidy()


def far():
    """It hangs, and turns a little, as a coat does on a hook."""
    a = Act(RIG, 6, loop=True)
    w, l = a.wave(1), a.wave(1, .2)
    a.move('hips', G.full(a, .020 * w, .008 * l, .004 * a.wave(2)))
    a.turn('hips', mul(nod(-2 + 1.2 * l), lean(2.5 * w), twist(5 * w)))
    a.turn('chest', mul(nod(-4 + 1.5 * a.wave(1, .3)), lean(1.5 * l), twist(4 * l)))
    a.turn('neck', nod(-6))
    a.turn('head', mul(nod(-10 + 2 * a.wave(1, .4)), lean(7 + 2 * w), twist(5 * l)))
    a.turn('jaw', nod(6 + 3 * a.wave(1, .1)))
    for s, k in (('l', 1), ('r', -1)):
        a.turn(f'arm_{s}_1', mul(lean(k * (4 - 3 * (k < 0)) + 2 * l), nod(6 * k + 3 * w)))
        a.turn(f'arm_{s}_2', mul(nod(-9 + 2 * a.wave(1, .3 + .2 * k)), lean(5 * k)))
        a.turn(f'arm_{s}_3', nod(-8 + 3 * a.wave(1, .5)))
        for i in range(4):
            a.turn(f'fin_{s}_{i}', nod(12 + 3 * i + 3 * a.wave(1, .1 * i)))
            a.turn(f'tip_{s}_{i}', nod(16 + 2 * i))
    G.stand(a, (.0, .01, 0), (.0, -.02, 0))
    return rest(a)


def near():
    """Folded up against the glass. The hands stay at the rim; the face goes from side to side, looking."""
    a = Act(RIG, 4, loop=True)
    w, l, b = a.wave(1), a.wave(1, .25), a.wave(3)
    a.move('hips', G.full(a, .03 * w, -.20 + .02 * l, -.50 + .012 * b))
    a.turn('hips', mul(nod(58 + 1.5 * b), twist(5 * w)))
    a.turn('chest', mul(nod(40 + 2 * b), twist(7 * l)))
    a.turn('neck', nod(-4))
    a.turn('head', mul(nod(2 + 2 * b), twist(10 * l), lean(13 * w)))
    a.turn('jaw', nod(16 + 9 * a.wave(2)))
    for s, k in (('l', 1), ('r', -1)):
        tap = np.clip(a.keys((0, 0), (1.0 + .9 * (k < 0), 0), (1.2 + .9 * (k < 0), 1), (1.45 + .9 * (k < 0), 0)), 0, 1)
        at = G.full(a, .50 * k + .02 * w, -.30 - .10 * (k > 0) * 1 + .02 * l, .050 + .10 * tap)
        a.reach(f'arm_{s}_1', f'arm_{s}_2', at, pole=V(.8 * k, .1, 1.2))
        a.aim(f'arm_{s}_3', V(.10 * k, -.75, -.28 + 0) + G.full(a, 0, 0, .5 * tap))
        for i in range(4):
            a.turn(f'fin_{s}_{i}', mul(nod(-10 + 16 * tap), lean((i - 1.5) * 9 * k)))
            a.turn(f'tip_{s}_{i}', nod(26 - 10 * tap))
    for s, k in (('l', 1), ('r', -1)):
        G.foot(a, s, (.03, .03 * k, 0), 0, 14 * k, pole=(.95, -.55, .25))
    return rest(a)


STAND = {'far': far().at(0)[0], 'near': near().at(0)[0]}
ACTIONS = dict(far=far, near=near)
NOTES = {}
CLOSE = {'face': (FACE + V(0, 0, .04), .62), 'hand': (WR + V(0, 0, .1), .5), 'all': ((0, 0, 1.2), 2.7)}

if __name__ == '__main__':
    import show
    show.main('lodger', *sys.argv[1:])
