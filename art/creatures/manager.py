"""The manager. This much of it: a hand, a clean cuff, and as much sleeve as it takes.

A good suit, a badge, nails that are looked after. Each finger has a joint more than it should. Nobody has
seen the other end. The sleeve is a chain of twenty-two: the game lays it along whatever way it has to go
(native/view/kills/limb.gd), so here it is only ever straight."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, along, ball, blend, chain, clothe, grid, hose, limb, mix, nets, soft, unit  # noqa: E402
from frost import Two  # noqa: E402
from motion import Act  # noqa: E402

MATERIALS = ('',)
SLOTS = (('', False),)
STAND = {'still': {}}
LOOKS = (1,)
LINKS, LINK = 22, .30
WRIST = -LINKS * LINK                                                            # it reaches towards -Y
# A right hand, palm down: thumb towards +X. Where each finger starts, which way, how long its four joints are.
ROOTS = {'thumb': (V(.150, -.120, -.020), V(.62, -.72, -.10), (.23, .21, .18)),
         'index': (V(.118, -.400, .012), V(.13, -1, 0), (.270, .220, .180, .145)),
         'middle': (V(.040, -.430, .020), V(.03, -1, 0), (.290, .240, .195, .155)),
         'ring': (V(-.040, -.415, .014), V(-.06, -1, 0), (.270, .225, .185, .145)),
         'pinky': (V(-.112, -.370, .000), V(-.17, -1, 0), (.215, .175, .145, .115))}
THICK = {'thumb': .052, 'index': .043, 'middle': .045, 'ring': .042, 'pinky': .036}


def at(q):
    return V(0, WRIST, 0) + np.asarray(q, float)


def joints(f):
    o, d, L = ROOTS[f]
    d = unit(d)
    p, out = o * 1.0, [o * 1.0]
    for i, l in enumerate(L):
        # It is never quite flat on the table: every joint is a little bent already.
        d = unit(d + V(0, 0, -.10 * i))
        p = p + d * l
        out.append(p * 1.0)
    return out


def palm(p):
    q = p - V(0, WRIST, 0)
    d = limb(q, [(0, .10, .0, .092), (.0, -.06, .004, .100), (.0, -.16, .004, .104)], 8)[0]
    for f in ('index', 'middle', 'ring', 'pinky'):
        o = ROOTS[f][0]
        d = blend(d, limb(q, [(o[0] * .45, -.05, 0, .070), (o[0] * .9, -.24, .012, .062), (*o, THICK[f] * 1.18)], 8)[0], .035)
    o = ROOTS['thumb'][0]
    d = blend(d, limb(q, [(.03, .02, -.02, .070), (.100, -.05, -.028, .066), (*o, THICK['thumb'] * 1.1)], 8)[0], .04)
    w = q * (1, 1, 1.5)
    return np.maximum(d, np.maximum(w[..., 2] - .125, -w[..., 2] - .125))


def build(seed=5):
    fl = Flesh(96, seed)
    # ---- sleeve: cloth that has room in it, folded where it has to bend
    n = LINKS * 3 + 1
    Y = np.linspace(0, WRIST + .26, n)
    a = np.linspace(0, math.tau, 15)
    P = np.zeros((n, 15, 3))
    for i, y in enumerate(Y):
        u = i / (n - 1)
        r = .200 + .050 * (1 - u) + .012 * math.sin(i * 2.1) + .010 * math.sin(i * .83)
        for k, b in enumerate(a):
            w = 1 + .05 * math.sin(b * 3 + i * 1.3) + .03 * math.sin(b * 5 - i * .9)
            P[i, k] = V(math.cos(b) * r * w, y, math.sin(b) * r * .92 * w)

    def w(p, *_):
        t = np.clip(-p[1] / LINK - .5, 0, LINKS - 1)
        i = int(t)
        k = float(soft(t - i))
        o = {f'a_{i}': 1 - k}
        if i + 1 < LINKS:
            o[f'a_{i + 1}'] = k
        else:
            o['hand'] = k
        return o
    px = np.stack([np.broadcast_to(a * .20, (n, 15)), np.broadcast_to(-Y[:, None], (n, 15))], -1)
    for i in range(0, n - 1, 11):                                                # a sheet can only be so long
        j = min(n, i + 12)
        grid(fl, P[i:j], w, 'sleeve', inside=np.array([[0, y, 0] for y in Y[i:j]]), px=px[i:j])
    # ---- cuff, and its button
    e = [(.235, WRIST + .30), (.222, WRIST + .24), (.200, WRIST + .20), (.172, WRIST + .19)]
    grid(fl, np.array([[V(math.cos(b) * r, y, math.sin(b) * r * .92) for b in a] for r, y in e]), {f'a_{LINKS - 1}': 1}, 'hem', inside=np.array([[0, y + .05, 0] for _, y in e]))
    e = [(.168, WRIST + .30), (.170, WRIST + .20), (.166, WRIST + .105), (.156, WRIST + .098), (.130, WRIST + .11)]
    grid(fl, np.array([[V(math.cos(b) * r * 1.04, y, math.sin(b) * r * .80) for b in a] for r, y in e]), {f'a_{LINKS - 1}': .5, 'hand': .5}, 'cuff', inside=np.array([[0, y + .05, 0] for _, y in e]))
    hose(fl, [at((-.150, .150, .050)), at((-.196, .150, .060))], [.030, .024], {'hand': 1}, 'gold', 7, up=(0, 1, 0))
    # ---- the badge. On the sleeve, where you will see it
    c = V(.0, WRIST + .58, .221)
    x, y = V(0, -.195, .004), V(.068, 0, -.012)
    grid(fl, np.array([[c - x + y, c + x + y], [c - x - y, c + x - y]]), {f'a_{LINKS - 2}': 1}, 'badge', inside=c - V(0, 0, 1), px=np.array([[(0, 0), (43, 0)], [(0, 15), (43, 15)]], float) / 96)
    hand(fl)
    return fl


def hand(fl):
    """The hand alone. The Lodger's has the same number of joints (lodger_arm.py)."""
    v, nn, f = nets(palm, (-.26, WRIST - .56, -.16), (.30, WRIST + .16, .16), .0330)

    def chart(p, who=None):
        q = p - V(0, WRIST, 0)
        up = (q[:, 2] > 0).astype(int) if who is None else who
        return up, q[:, 0], q[:, 1], np.zeros(len(p))
    clothe(fl, v, nn, f, chart, lambda ps: [{'hand': 1}] * len(ps), 'palm', keep=lambda q: q[:, 1] < WRIST + .135)
    for name, (o, d, L) in ROOTS.items():
        J, r = joints(name), THICK[name]
        pts, rad, who = [], [], []
        for i in range(len(L)):
            A, B = J[i], J[i + 1]
            for t, k in ((.0, 1.12), (.28, .90), (.72, .86)) if i < len(L) - 1 else ((0, 1.10), (.35, .92), (.72, .86), (.93, .62)):
                pts.append(mix(A, B, t))
                rad.append(r * k * (1 - .11 * i))
        pts.append(J[-1])
        rad.append(r * .30)
        cuts = np.cumsum([0, *L])
        cuts = cuts / cuts[-1]
        bn = [f'{name}_{i + 1}' for i in range(len(L))]

        def wf(t, bn=bn, cuts=cuts):
            i = int(np.clip(np.searchsorted(cuts, t, 'right') - 1, 0, len(bn) - 1))
            near = .035
            if i > 0 and t - cuts[i] < near:
                k = .5 + .5 * (t - cuts[i]) / near
                return {bn[i]: k, bn[i - 1]: 1 - k}
            if i < len(bn) - 1 and cuts[i + 1] - t < near:
                k = .5 + .5 * (cuts[i + 1] - t) / near
                return {bn[i]: k, bn[i + 1]: 1 - k}
            if i == 0 and t < .05:
                return {bn[0]: .5 + t * 10, 'hand': .5 - t * 10}
            return {bn[i]: 1}
        hose(fl, [at(p) for p in pts], rad, wf, 'finger', 8, flat=.94, up=(0, 0, 1), root=True, which=name)
        # the nail
        A, B = at(J[-2]), at(J[-1])
        dd = unit(B - A)
        side = unit(np.cross(dd, V(0, 0, 1)))
        up = np.cross(side, dd)
        rr = r * (1 - .11 * (len(L) - 1))
        rows = [[mix(A, B, t) + up * rr * h + side * rr * k * .62 - up * rr * abs(k) * .22 for k in (-1, 0, 1)] for t, h in ((.45, .93), (.80, .93), (1.16, .62))]
        grid(fl, np.array(rows), {bn[-1]: 1}, 'nail', inside=mix(A, B, .7) - up, mat=0)
        grid(fl, np.array(rows)[:, ::-1], {bn[-1]: 1}, 'nail', inside=mix(A, B, .7) + up * .2, mat=0)


def bones():
    b = {}
    for i in range(LINKS):
        b[f'a_{i}'] = (f'a_{i - 1}' if i else None, (0, -i * LINK, 0), (0, -(i + 1) * LINK, 0))
    b['hand'] = (f'a_{LINKS - 1}', at((0, 0, 0)), at((.01, -.40, .01)))
    b['hold'] = ('hand', at((0, -.42, -.22)), at((0, -.42, -.10)))
    for f in ROOTS:
        J = joints(f)
        for i in range(len(J) - 1):
            b[f'{f}_{i + 1}'] = (f'{f}_{i}' if i else 'hand', at(J[i]), at(J[i + 1]))
    return b


RIG = Two(bones())
CLOTH = ('#0c0f16', '#171c27', '#252c3b', '#3a4356', '#566078')
SKIN = ('#4a3238', '#7e5a58', '#ab8478', '#cfab98', '#e8cdb8', '#f7e6d4')
WHITE = ('#70787c', '#a8b0b0', '#d6dcd6', '#f2f4ec', '#ffffff')
FONT = {'M': '#...# ##.## #.#.# #...# #...#', 'A': '.###. #...# ##### #...# #...#', 'N': '#...# ##..# #.#.# #..## #...#', 'G': '.#### #.... #.### #...# .####', 'E': '##### #.... ###.. #.... #####', 'R': '####. #...# ####. #..#. #...#'}


def paint(fl, rays=36, look=1):
    from coat import Coat, noise
    c = Coat(fl, rays)
    P, z, s, t = c.p, c.z, c.s, c.t
    n, big = noise(P, .034, 1), noise(P, .22, 2)
    X, Y = c.place()
    air = c.open - .6
    q = c.of('sleeve', 'hem')
    fold = np.sin(P[..., 1] * 13 + 1.6 * np.sin(np.arctan2(P[..., 2], P[..., 0]) * 2)) * .8
    c.lay(CLOTH, 2.0 + 1.9 * air + fold + (big - .5) * 1.2 + (n - .5) * .7 + .7 * c.n[..., 2], q, .5)
    stripe = c.of('sleeve') & (X.astype(int) % 11 == 4)
    c.lay(CLOTH, 3.3 + 1.2 * air + fold * .6 + (n - .5), stripe, .5)
    q = c.of('cuff')
    c.lay(WHITE, 2.9 + 2.0 * air + (n - .5) * .6 + .5 * c.n[..., 2], q, .4)
    c.lay(WHITE, 1.1 + n, q & (np.abs(P[..., 1] - (WRIST + .125)) < .006), .4)
    c.lay(('#7a5418', '#c8922e', '#f2cc62', '#fff4c0'), 1.9 + 2 * air + n, c.of('gold'), .5)
    q = c.of('badge')
    c.flat('#b8431f', q)
    c.flat('#ffe9b8', q & ((Y < 1) | (Y > 13) | (X < 1) | (X > 41)))
    word = np.zeros((15, 43), bool)
    x = 2
    for ch in 'MANAGER':
        g = np.array([[u == '#' for u in r] for r in FONT[ch].split()])
        for r in range(5):
            word[3 + r * 2:5 + r * 2, x:x + 5] |= g[r]
        x += 6
    yy, xx = np.clip(Y.astype(int), 0, 14), np.clip(X.astype(int), 0, 42)
    c.flat('#ffe9b8', q & word[yy, xx])
    # ---- skin. It does not go out much
    q = c.of('palm', 'finger')
    v = 3.0 + 2.5 * air + (n - .5) * .8 + (big - .5) * .8 + .45 * c.n[..., 2]
    c.lay(SKIN, v, q, .5)
    f = c.of('finger')
    knuckle = np.zeros_like(f)
    for name, (o, d, L) in ROOTS.items():
        J = joints(name)
        for i in range(1, len(J) - 1):
            e = np.linalg.norm(P - at(J[i]), axis=-1)
            k = c.of('finger', which=name) & (e < THICK[name] * 1.15)
            c.lay(SKIN, v - .9 * (1 - e / (THICK[name] * 1.2)) - 1.3 * (np.abs(((P - at(J[i])) @ unit(V(*d))) / .012) % 2 < .7) * (c.n[..., 2] > .2), k, .5)
    vein = (np.abs(noise(P * (1.5, .35, 1), .10, 5) - .5) < .028) & c.of('palm') & (c.n[..., 2] > .3)
    c.lay(('#6c6a80', '#9a94a0', '#b8a8a8'), 1.0 + n, vein, .5)
    spot = (noise(P, .030, 9) > .80) & q & (c.n[..., 2] > 0)
    c.lay(('#8a5c48', '#a87860'), .6 + n, spot, .5)
    q = c.of('nail')
    c.lay(('#b88c80', '#e2c0ac', '#f6e2cc', '#fffaf0'), 1.2 + 1.9 * t + (n - .5) * .4, q, .4)
    c.flat('#fffdf4', q & (t > .74))
    return c


ACTIONS = {'still': lambda: Act(RIG, .2)}
REVIEW = None
CLOSE = {'hand': (at((0, -.42, 0)), 1.9), 'sleeve': (at((0, .5, 0)), 2.0)}

if __name__ == '__main__':
    import show
    show.main('manager', *sys.argv[1:])
