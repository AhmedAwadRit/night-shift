"""What the regulars hand back, as the clerk's reflection wears it: one .glb each.

    python art/people/keepsakes.py              # all of them
    python art/people/keepsakes.py moth fossil  # the scarf and the coat

They are cut on the clerk in all their clothes (artifacts/people/clerk.npz, from clerk.py), so each
fits over the empty apron and over the whole clerk, alone or with any of the others. From the inside
out: body, boots, coat, apron, watch; the scarf over all, mittens over the sleeves, hat over the visor.
The floor sees everybody from below, so everything has an inside. native/view/guests/keepsakes.gd
puts them on: what has weights bends with the clerk, `hung_<bone>` hangs straight down from its middle.
The eighth, the badge, brings back the clerk themselves and needs no model."""
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'art/lib')]
import clerk                                                            # noqa: E402
import cloth as C                                                       # noqa: E402
import colour                                                           # noqa: E402
import dress as D                                                       # noqa: E402
import flesh                                                            # noqa: E402
import hair                                                             # noqa: E402
import hats                                                             # noqa: E402
import heads                                                            # noqa: E402
import sew                                                              # noqa: E402
import shoes                                                            # noqa: E402
import tailor as T                                                      # noqa: E402
from cloth import unit                                                  # noqa: E402

I = flesh.INDEX


def ease(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def only(bone, n):
    W = np.zeros((n, len(flesh.BONES)))
    W[:, I[bone]] = 1
    return W


def dots(parts):
    """The points of some cloth and the middles of its faces."""
    return np.vstack([q for p in parts for q in (p.P, p.middle())])


def cover(P, F, inner, gap=.006, rounds=12, reach=.05, hold=None, most=.05):
    """Cloth that lies outside everything in `inner`: wherever one of those points comes through, it is lifted,
    softly and never further than `most`."""
    P, first = P.copy(), P
    a, b = D.sides_of(F)[:2]
    a, b = np.r_[a, b], np.r_[b, a]
    many = np.maximum(np.bincount(a, minlength=len(P)), 1)
    for _ in range(rounds):
        N = C.point_normals(P, F)
        d, i = C.cKDTree(P).query(inner, k=4)
        k = 1 / (d + .004) ** 2
        k /= k.sum(1, keepdims=True)
        n = unit((N[i] * k[..., None]).sum(1))
        s = ((inner - (P[i] * k[..., None]).sum(1)) * n).sum(1) + gap
        go = (s > 0) & (s < reach) & (d[:, 0] < reach)
        lift = np.zeros(len(P))
        for j in range(4):
            np.maximum.at(lift, i[go, j], s[go] * np.minimum(k[go, j] * 2.5, 1))
        lift = np.maximum(lift, np.bincount(a, lift[b], len(P)) / many)
        if hold is not None:
            lift[hold] = 0
        P += N * lift[:, None] * .8
        go_ = P - first
        far = np.linalg.norm(go_, axis=1, keepdims=True)
        P = first + go_ * np.minimum(1, most / np.maximum(far, 1e-9))
        if not go.any():
            break
    return P


class Clerk(T.Somebody):
    """The clerk as they stand, ready to be given something."""

    def __init__(self, names=()):
        super().__init__('plain')
        d = np.load(clerk.MADE)
        self.on = {}
        for i, n in enumerate(d['names']):
            q = sew.Part(str(n), d[f'{i}_P'], d[f'{i}_F'], d[f'{i}_W'])
            q.lines = {'edge': [d[k] for k in d.files if k.startswith(f'{i}_l_edge')]}
            self.on.setdefault(str(n), []).append(q)
        self.over(*names)

    def over(self, *names):
        for n in names:
            for p in self.on[n]:
                self.wears(p.P, p.F, p.W)

    def spots(self, *names):
        return np.vstack([p.P for n in names for p in self.on[n]])


# ---------------------------------------------------------------- the things

def boots():
    """Yellow wellingtons, over trainers and trousers."""
    p = Clerk(('upper', 'sole', 'trousers'))
    f = p.field()
    ps = shoes.pair(shoes.boot(high=.350, wide=1.30, calf=(.092, .088), collar=(.074, .064), toe=-.236, puff=.014))
    t = p.on['trousers'][0]
    for q in ps:
        up = q.name == 'upper'
        for _ in range(3):
            d, g = f(q.P, True)
            if up:                                                      # the rolled rim goes inside: leave it a gap to be in
                g = unit(g * [1, 1, .15] + 1e-9)
            else:
                g = unit(g * [1, 1, 0] + 1e-9)
            q.P = q.P + g * np.clip(.009 - d, 0, .030)[:, None]
        if up:
            high = np.isin(np.arange(len(q.P)), np.arange(len(q.P))[q.P[:, 2] > .345])
            legs = dots([t])
            q.P = cover(q.P, q.F, legs[(legs[:, 2] < .340) & (np.sign(legs[:, 0]) == np.sign(q.P[:, 0].mean()))], gap=.008, hold=high)
        q.P[:, 2] = np.where(q.P[:, 2] < .012, q.P[:, 2] - .004, q.P[:, 2])
        k = ease(q.P[:, 2], .085, .165)[:, None]
        same = np.sign(t.P[:, 0]) == np.sign(q.P[:, 0].mean())
        q.W = q.W * (1 - k) + C.borrow(q.P, t.P[same], t.W[same]) * k
    p.add(ps)
    return p


def coat(wellingtons=True):
    """The biggest thing in the box. The apron goes over it, so it is pressed flat wherever the apron is tight."""
    p = Clerk(('upper', 'sole', 'trousers', 'shirt', 'roll'))
    if wellingtons:
        for q in boots().parts:
            p.under.append((q.P, q.F))
    bare = p.field()                                                    # without the coat: which way is out, for the apron's straps
    p.top('coat', ease=.036, shoulder=.022, wide=.034, neck=(.092, .096), hem=.205, flare=.085, taper=.12, tail=(.01, 0, 0, .01, .02), sleeve=(.100, .092, .074), past=.045, oval=(1.10, .84), rows=14,
          gap=.014, stiff=.84, squash=.6, grow=(1.04, 1.05), arm=(1.05, 1.07), near=.010, calm=3, cords=[(6, .76, (1, 1, 0))])
    F, uv = sew.flip(p.h.F, p.of('coat')[0].uv)                         # all of the inside, sleeves too: there may be nobody in it
    a_, b_ = D.sides_of(p.h.F)[:2]
    L = p.h.P.copy()
    for _ in range(4):                                                  # smoother than the outside, so that it stays inside its folds
        m, k = np.zeros_like(L), np.zeros(len(L))
        for i, j in ((a_, b_), (b_, a_)):
            np.add.at(m, i, L[j]), np.add.at(k, i, 1)
        L = L * .5 + m / k[:, None] * .5
    p.add(sew.Part('lining', L - C.point_normals(L, p.h.F) * .013, F, p.W, uv))
    p.inside(rows=1, step=1, cuffs=1, neck=1)
    p.cuffs(long=1.5, thick=.010)
    for q in p.sleeves:
        p.add(sew.band('tab', q, q.rows - 3.3, q.rows - 2.5, thick=.010, rows=1))
    p.storm(r0=5.4, c0=-1.6, c1=1.8, thick=.010)
    p.buttons((11.4, 13.0), across=(-1.0, 1.2), r=.014)
    for s in (-1, 1):                                                   # a strap on each shoulder
        q = np.array([p.tr.at(.5 + .5 * i, s * 8.0, .006) for i in range(5)]).reshape(-1, 3)
        n = np.array([p.tr.normal(.5 + .5 * i, s * 8.0) for i in range(5)]).reshape(-1, 3)
        p.add(sew.ribbon('tab', q, n, .044, .008, p.carried(q)))
    p.add(sew.band('yoke', p.tr, .4, 4.3, 9.6, 22.4, thick=.013, rows=4))  # the cape across the back
    p.lapels(5.2, start=3.3, wide=.092, roll=.45, inner=False)
    p.fold_collar(gap=2.6, stand=.034, fall=.078, point=.085, spread=.038, thick=.010)
    # ---- under the apron
    a = p.on['apron'][0]
    n = C.point_normals(a.P, a.F)
    mid = np.array([0, .005, 0])
    out = ((a.P - mid) * n * [1, 1, 0]).sum(1) > 0
    inner = a.P[~out]
    back = -n[~out]
    low = inner[:, 2] < inner[:, 2].min() + .030                        # as if it went on down to the coat's hem
    inner_ = np.vstack([inner, *[inner[low] + [0, -.003 * i, -.035 * i] for i in range(1, 6)]])
    back_ = np.vstack([back, *[back[low]] * 5])
    lines = [q.P.reshape(-1, 4, 3) for k in ('strap', 'tie') for q in p.on[k]]
    lines = [np.stack([sew.finer_line(q[:, j], 40) for j in (0, 3)]).mean(0) + 0 * q[0, 0] for q in lines]
    ties = [(np.vstack([q + [0, 0, u] for u in (-.014, 0, .014)]), np.tile(unit(bare(q, True)[1] + unit((q - mid) * [1, 1, 0]) * .5), (3, 1))) for q in lines]
    t = p.t
    arms = np.zeros(len(p.h.P), bool)
    arms[np.unique(t.F[t.arm])] = True
    arms[t.sleeves[:, 0].ravel()] = False
    depth = dict(coat=.0055, lining=.0175, storm=.0015, button=.0010, lapel=.0020, yoke=.0015)
    for q in p.parts:
        if q.name not in depth:
            continue
        if len(q.P) == len(arms):                                       # the gathers at the waist: no single point stands out of them
            a_, b_ = D.sides_of(q.F)[:2]
            a_, b_ = np.r_[a_, b_], np.r_[b_, a_]
            n_ = np.maximum(np.bincount(a_, minlength=len(q.P)), 1)[:, None]
            at = (np.abs(q.P[:, 2] - .945) < .085) & ~arms & (q.P[:, 1] > -.12)
            for _ in range(6):
                m = np.stack([np.bincount(a_, q.P[b_, k], len(q.P)) for k in range(3)], 1) / n_
                off_ = m - q.P
                far = np.linalg.norm(off_, axis=1)
                go = at & (far > .009)
                q.P[go] += off_[go] * (1 - .009 / far[go])[:, None]
        gap = depth[q.name]
        for P_, N_ in [(inner_, back_), *ties]:
            k = ~arms if q.name == 'coat' else np.ones(len(q.P), bool)
            q.P[k] = C.press(q.P[k], P_, N_, gap=gap, near=.016, slope=.7)
        d, _ = C.cKDTree(inner).query(q.P)
        k = ((1 - ease(d, .014, .055)) * (1 - ease(q.P[:, 2], .88, .95)))[:, None]
        if len(q.P) == len(arms):
            k[arms] = 0
        q.W = q.W * (1 - k) + C.borrow(q.P, inner, a.W[~out]) * k
        u = p.on['shirt'][0]                                            # and above it, wherever a shirt is under it, it bends as the shirt does
        d, _ = C.cKDTree(u.P).query(q.P)
        k = ((1 - ease(d, .030, .070)) * ease(q.P[:, 2], .89, .96))[:, None]
        q.W = q.W * (1 - k) + C.borrow(q.P, u.P, u.W) * k
        # what the apron hides is left out, all but a margin: then it cannot come through when somebody bends
        rim = a.lines['edge'] if a.lines else None
        if q.name != 'lining':
            m = q.middle()
            e = np.vstack(rim)
            was = q.P
            q.drop((C.cKDTree(inner).query(m)[0] < .026) & (C.cKDTree(e).query(m)[0] > .034) & (m[:, 1] < -.03) & (m[:, 2] < 1.06))
        if q.name == 'coat':
            p.kept = C.cKDTree(was).query(q.P)[1]
            f_ = np.where(q.F >= 0, q.F, q.F[:, :1])
            beside = (np.abs(q.P[:, 0]) > .07) & (np.abs(q.P[:, 0]) < .24) & (q.P[:, 1] < .03) & (np.abs(q.P[:, 2] - 1.02) < .11)
            beside |= (np.abs(q.P[:, 0]) < .10) & (q.P[:, 1] > .03) & (np.abs(q.P[:, 2] - .975) < .035)
            near_ = ~beside | (C.cKDTree(inner).query(q.P)[0] < .012)      # the shirt fills out beside the bib
            q.P = cover(q.P, f_, dots(p.on['shirt'] + p.on['trousers']), gap=.004, rounds=4, reach=.020, hold=near_, most=.010)
    p.parts = [q for q in p.parts if len(q.F)]
    return p


def scarf():
    """Red wool, wound twice, one long striped end in front."""
    p = coat(False)
    p.parts = []
    p.over('collar', 'strap', 'apron')
    p.scarf(end=.375, r=(.040, .034), ring=(.118, .112), z=1.200, side=1, ends=1, wide=.100, fringe=True)
    for q in p.parts:                                                   # neck and chest, so that it stays where it is with nobody in it
        k = (1 - ease(q.P[:, 2], .98, 1.10))[:, None] * .0
        q.W = q.W * (1 - k)
    return p


def hat():
    """Navy felt, a yellow band, a round crown: over the visor."""
    p = Clerk()
    h = p.on['head'][0]
    sk = hair.Skull(h.P, h.F)
    rise = lambda a: 30 - 14 * (1 - np.cos(np.radians(a))) / 2
    from scipy.spatial import ConvexHull
    under = p.spots('hair', 'visor')
    for off in np.arange(.020, .060, .003):
        P, o, a, c = hats.ring(sk, rise, off, n=26)
        lev = (P[:, 2].mean() - P[:, 2]) * .5
        rows = [(-.004, 1.0), (.036, 1.0), (.078 + lev, .965), (.112 + lev, .86), (.134 + lev, .66), (.144 + lev, .36)]
        R = [hats.scaled(P, c, k, u) for u, k in rows]
        q = ConvexHull(np.vstack(R)).equations
        high = under[under[:, 2] > np.interp(np.arctan2(under[:, 0], -under[:, 1]) % (2 * np.pi), a, P[:, 2]) + .012]
        if (high @ q[:, :3].T + q[:, 3]).max() < -.004:
            break
    print('hat stands off', round(float(off), 3))
    up = np.array([0, 0, 1.0])
    crown = hats.turned('hat', R, flat=(4,))
    inside = hats.turned('hat_in', [hats.scaled(P, c, .955 * k, u - .006) for u, k in rows], flat=(4,), inside=True)
    band = hats.turned('hatband', [P + o * .003 + up * .004, P + o * .008 + up * .005, R[1] + o * .008 + up * .004, R[1] + o * .002 + up * .006], end=False)
    w = .280 - np.linalg.norm((P - c)[:, :2], axis=1)
    s = np.abs(np.sin(a)) ** 2
    dip = lambda t: (.034 * s * t ** 2 - .004 * (1 - s) * t - .005 * np.sin(2 * a + .8) * t)
    e = [P + o * (w * t)[:, None] + np.outer(dip(t), up) for t in (1, .55, 0)]
    b1 = hats.turned('brim', e, end=False, flat=(0, 1))
    b2 = hats.turned('brim_in', [e[2] - up * .004 - o * .006, e[1] - up * .007, e[0] - up * .007, e[0]], end=False, flat=(0, 1), inside=True)
    hats.face_up(b1), hats.face_up(b2, down=True)
    b1.lines['edge'] = [np.vstack([e[0], e[0][:1]])]
    p.add([crown, inside, band, b1, b2])
    return p


def mittens():
    """Green wool, cream cuffs, and the string that goes through the sleeves."""
    p = Clerk()
    for s, m in (('l', 1), ('r', -1)):
        P, F, W = heads.hand('plain', s, arm=.55)
        S = np.array([m, 1, 1])
        a, X = flesh.WRIST * S, flesh.HAND_AXES * S[:, None]
        q = (P - a) @ X                                                 # across the palm, through it, along
        thumb = W[:, [I[f'thumb_0{i}_{s}'] for i in (1, 2, 3)]].sum(1)
        hand = q[thumb < .35]
        tip = hand[:, 2].max()
        t = np.r_[-.105, -.060, -.020, .012, np.linspace(.040, tip - .012, 6), tip + .008]
        n = 12
        th = np.arange(n) * 2 * np.pi / n
        rings, last = [], None
        for k, z in enumerate(t):
            near = hand[np.abs(hand[:, 2] - z) < .022]
            if len(near) < 6 and last is None:
                near = hand[np.argsort(np.abs(hand[:, 2] - z))[:10]]
            if len(near) > 5:
                lo, hi = near[:, :2].min(0), near[:, :2].max(0)
                last = (lo + hi) / 2, (hi - lo) / 2
            c, r = last
            r = r + .013
            if k < 3:                                                   # a cuff that goes over a coat's sleeve
                r = np.maximum(r, [.078, .074][:2] if k < 2 else [.066, .058])
                c = c * .5 if k < 2 else c
            if k == len(t) - 2:
                r = r * [.86, .92]
            if k == len(t) - 1:
                r = r * [.50, .55]
            x = np.sign(np.cos(th)) * np.abs(np.cos(th)) ** .85 * r[0] + c[0]
            y = np.sign(np.sin(th)) * np.abs(np.sin(th)) ** .85 * r[1] + c[1]
            rings.append(a + np.stack([x, y, np.full(n, z)], 1) @ X.T)
        R = np.stack(rings)
        joints = [(-.08, f'lowerarm_{s}'), (.0, f'hand_{s}')] + [(((flesh.JOINTS[f'middle_0{i}_{s}'][0] - a) @ X)[2] + .012, f'middle_0{i}_{s}') for i in (1, 2, 3)]
        G = np.zeros((len(t), len(flesh.BONES)))
        for k, z in enumerate(t):
            v = np.interp(z, [j[0] for j in joints], np.arange(len(joints)))
            i = int(min(np.floor(v), len(joints) - 2))
            G[k, I[joints[i][1]]] += 1 - (v - i)
            G[k, I[joints[i + 1][1]]] += v - i
        ring_w = np.repeat(G, n, 0)

        def put(name, part, w):
            part.W = w
            part.P = flesh.move(part.P, w, p.M)
            part.lines = {}
            part.name = name
            p.add(sew.outward(part, part.P.mean(0)))
        mitt = hats.turned('mitten', R[2:], flat=(len(t) - 4,))
        put('mitten', mitt, np.vstack([ring_w[2 * n:], G[-1:]]))
        k_ = R[:3].mean(1, keepdims=True)
        grown = k_ + (R[:3] - k_) * 1.07
        cuff = hats.turned('mitten_cuff', [k_[0] + (R[0] - k_[0]) * .93, grown[0], grown[1], grown[2], k_[2] + (R[2] - k_[2]) * .98], end=False)
        put('mitten_cuff', cuff, np.vstack([ring_w[:n], ring_w[:n], ring_w[n:2 * n], ring_w[2 * n:3 * n], ring_w[2 * n:3 * n]]))
        q0, q1 = k_[0] + (R[0] - k_[0]) * .93, k_[2] + (R[2] - k_[2]) * .80
        dark = hats.turned('mitten_in', [q0, q1], flat=(0,), inside=True)
        w = np.vstack([ring_w[:n], ring_w[2 * n:3 * n], G[2:3]])
        dark.W, dark.P = w, flesh.move(dark.P, w, p.M)
        p.add(dark)
        # the thumb
        A = [flesh.JOINTS[f'thumb_0{i}_{s}'][0] for i in (1, 2, 3)] + [flesh.JOINTS[f'thumb_03_{s}'][1]]
        A = np.array(A)
        A[-1] += unit(A[-1] - A[-2]) * .004
        line = sew.finer_line(A, 7)
        u = np.linspace(0, 3, 8)
        w = np.zeros((8, len(flesh.BONES)))
        for i, v in enumerate(u):
            j = int(min(v, 2))
            f = ease(v - j, .55, 1.0) if j < 2 else 0
            w[i, I[f'thumb_0{j + 1}_{s}']] += 1 - f
            if j < 2:
                w[i, I[f'thumb_0{j + 2}_{s}']] += f
        r = np.interp(u, [0, 1, 2, 2.6, 3], [.030, .031, .028, .024, .012])
        thumb_ = sew.tube('mitten', line, r, w, sides=8)
        thumb_.P = flesh.move(thumb_.P, thumb_.W, p.M)
        p.add(thumb_)
    # the string: out of one cuff, up the arm, across the shoulders and down the other
    way, w = [], []
    for s in 'lr':
        j = [flesh.JOINTS[f'hand_{s}'][0], flesh.JOINTS[f'lowerarm_{s}'][0], flesh.JOINTS[f'upperarm_{s}'][0]]
        q = [j[0] + (j[1] - j[0]) * .30, j[0] + (j[1] - j[0]) * .65, j[1] + (j[2] - j[1]) * .02, j[1] + (j[2] - j[1]) * .5, j[2] + (j[1] - j[2]) * .05]
        b = [f'lowerarm_{s}', f'lowerarm_{s}', None, f'upperarm_{s}', f'clavicle_{s}']
        k = np.zeros((5, len(flesh.BONES)))
        for i, n_ in enumerate(b):
            if n_:
                k[i, I[n_]] = 1
            else:
                k[i, I[f'lowerarm_{s}']] = k[i, I[f'upperarm_{s}']] = .5
        way.append(np.array(q)), w.append(k)
    back = np.array([[.085, .060, 1.165], [0, .070, 1.135], [-.085, .060, 1.165]])
    P = np.vstack([way[0], back, way[1][::-1]])
    W = np.vstack([w[0], only('spine_03', 3), w[1][::-1]])
    P = flesh.move(P, W, p.M)
    n = 40
    x = np.linspace(0, len(P) - 1, n + 1)
    W = np.stack([np.interp(x, np.arange(len(P)), W[:, i]) for i in range(W.shape[1])], 1)
    p.add(sew.tube('string', np.stack([np.interp(x, np.arange(len(P)), P[:, i]) for i in range(3)], 1), .0055, W, sides=4))
    return p


def watch():
    """Gold, a white face, on the front of the apron with its chain up to the waist."""
    p = Clerk()
    a = p.on['apron'][0]
    n = C.point_normals(a.P, a.F)
    m = (n[:, 1] < -.2) & (a.P[:, 2] < .96)
    Q, N, W = a.P[m], n[m], a.W[m]
    from scipy.spatial import cKDTree
    tree = cKDTree(Q[:, [0, 2]])

    def on(x, z, out):
        d, i = tree.query((x, z), k=4)
        k = 1 / (d + .006)
        k /= k.sum()
        q, v = k @ Q[i], unit(k @ N[i])
        return np.array([x, q[1], z]) + v * out, v, k @ W[i]
    c, v, w = on(.105, .620, .006)
    v = unit(v * [1, 1, .6])
    X = unit(np.cross([0, 0, 1.0], -v)) * -1
    X = X if X[0] > 0 else -X
    Y = unit(np.cross(v, X))
    Y = Y if Y[2] > 0 else -Y
    t = np.arange(14) * 2 * np.pi / 14
    circle = lambda r, h, at=(0, 0): c + np.outer(np.cos(t) * r + at[0], X) + np.outer(np.sin(t) * r + at[1], Y) + v * h

    def fix(q):
        q.W = np.tile(w, (len(q.P), 1))
        return p.add(sew.outward(q, c + v * .004) if q.name != 'watch_face' else q)
    r = .049
    fix(hats.turned('watch', [circle(r * .80, 0), circle(r, .005), circle(r, .013), circle(r * .90, .019), circle(r * .80, .017)], end=False))
    f = hats.turned('watch_face', [circle(r * .82, .0165), circle(r * .30, .0165)], flat=(0, 1))
    g = f.F[0]
    if np.cross(f.P[g[1]] - f.P[g[0]], f.P[g[2]] - f.P[g[0]]) @ v < 0:
        f.F, f.uv = sew.flip(f.F, f.uv)
    f.uv = np.stack([(f.P[np.maximum(f.F, 0)] - c) @ X, (f.P[np.maximum(f.F, 0)] - c) @ Y], -1)
    f.uv = np.where((f.F >= 0)[..., None], f.uv, f.uv[:, 2:3])
    fix(f)
    P, F = sew.block(.020, .018, .014, .8)
    fix(sew.Part('watch', c + P[:, :1] * X + (P[:, 1:2] + r + .007) * Y + (P[:, 2:] + .003) * v, F, np.zeros((len(P), 1)), sew.flat_uv(P, F), angle=40))
    b = np.linspace(0, 2 * np.pi, 9)
    loop = [c + X * np.cos(k) * .014 + Y * (r + .026 + np.sin(k) * .014) + v * .009 for k in b]
    fix(sew.tube('watch', loop, .0042, np.zeros((9, 1)), sides=4, caps=False))
    # the chain, link by link
    k = np.linspace(0, 1, 17)
    top = c + Y * (r + .040)
    for i, u in enumerate(k):
        x, z = top[0] - (top[0] + .040) * u, top[2] + (.893 - top[2]) * u - .055 * np.sin(np.pi * u) * (1 - .35 * u)
        q, m_, wt = on(x, z, .003)
        u2 = min(u + .02, 1.02)
        q2, _, _ = on(top[0] - (top[0] + .040) * u2, top[2] + (.893 - top[2]) * u2 - .055 * np.sin(np.pi * u2) * (1 - .35 * u2), .003)
        d = unit(q2 - q)
        s = unit(np.cross(d, m_))
        P, F = sew.block(.015 if i % 2 else .008, .020, .006 if i % 2 else .011, .8)
        p.add(sew.Part('chain', q + P[:, :1] * s + P[:, 1:2] * d + P[:, 2:] * m_, F, np.tile(wt, (8, 1)), sew.flat_uv(P, F), angle=40))
        sew.outward(p.parts[-1], q + m_ * .004)
    return p


HOOK = .30                                                              # how far down the forearm the umbrella hangs


def umbrella():
    """Blue, rolled up and buttoned, hooked over the left forearm. Somebody has drawn a face on it."""
    p = Clerk()
    a, b = (flesh.JOINTS[k][0] for k in ('lowerarm_l', 'hand_l'))
    p.at = at = a + (b - a) * HOOK
    n = 16
    th = np.arange(n) * 2 * np.pi / n
    prof = [(-.105, .020, 0), (-.112, .040, .35), (-.150, .053, .42), (-.235, .050, .34), (-.330, .043, .28), (-.430, .034, .22), (-.520, .023, .15), (-.575, .012, 0)]
    R = []
    for k, (z, r, deep) in enumerate(prof):
        q = th + .55 * (z + .10) / .5 * 2                               # the folds wind round as it was rolled
        rr = r * (1 - deep * (np.arange(n) % 2) * .75)
        R.append(np.stack([np.cos(q) * rr, np.sin(q) * rr, np.full(n, z) - .012 * (np.arange(n) % 2) * (k == 1)], 1))
    R = np.stack(R)
    drop = np.array([0, 0, -.004])
    body = hats.turned('canopy', at + drop + R, end=False, angle=28)
    stick = sew.tube('steel', at + drop + np.array([[0, 0, z] for z in (-.03, -.10, -.57, -.605, -.655)]), [.007, .007, .007, .009, .004], only('head', 5), sides=6)
    g = np.linspace(-.10, 1.10, 11) * np.pi
    hook = np.array([[0, .046 - .046 * np.cos(k), .046 * np.sin(k)] for k in g])
    hook = np.vstack([[[0, 0, -.085], [0, 0, -.045]], hook]) + [0, 0, .008]
    handle = sew.tube('handle', at + drop + hook, [.013, .012] + [.0115] * 10 + [.0125], only('head', 13), sides=6)
    z = -.300
    rad = float(np.interp(-z, [-q[0] for q in prof], [q[1] for q in prof])) + .002
    c = lambda r, z: at + drop + np.stack([np.cos(th) * r, np.sin(th) * r, np.full(n, z)], 1)
    strap = hats.turned('strap', [c(rad - .004, z - .012), c(rad + .003, z - .011), c(rad + .004, z + .011), c(rad - .003, z + .012)], end=False)
    P, F = sew.disc(.010, .005, 6)
    v = unit(np.array([.55, -.83, 0]))
    X = np.array([-v[1], v[0], 0])
    knob = sew.Part('button', at + drop + v * (rad + .003) + [0, 0, z] + P[:, :1] * X + P[:, 1:2] * [0, 0, 1] + P[:, 2:] * v, F, only('head', len(P)), sew.flat_uv(P, F))
    for q in (body, stick, handle, strap, knob):
        q.W = only('lowerarm_l', len(q.P))
        p.add(sew.outward(q, at + [0, 0, -.3]) if q.name in ('canopy', 'strap', 'button') else q)
    p.M = None
    return p


# ---------------------------------------------------------------- their paint

RED, CREAM, BLUE, YELLOW, NAVY, GREEN, GOLD = '#d23f34', '#f5e9cf', '#2f7fd0', '#e8b21f', '#3f5078', '#3fae6a', '#f2c230'


def paint(who, p, stiff=None):
    if stiff:
        for q in p.parts:
            q.rest = q.P
    w = D.Wardrobe(p.parts, p.M) if p.M is not None else _as_it_is(p.parts)
    s = D.Cloth(w)
    of, on = s.of, set(w.names)
    if who == 'moth':
        R = D.ramp(RED)
        colour.scarf(s, w, R, dict(bars=CREAM))
        end = np.zeros((s.h, s.w), bool)
        for k, q in enumerate(s.objs):                                  # the end is striped all the way
            if q.name == 'scarf' and 'along' not in q.lines:
                end |= s.ob == k
        z = s.z[end]
        if len(z):
            s.paint(D.ramp(CREAM), 3.2 + colour.weave(s, 'knit') * .6, end & (np.floor((z.max() - s.z) / .040) % 2 == 1), form=.9, dither=0)
    if who == 'beetroot':
        colour.shoes(s, w, D.ramp(YELLOW), dict(shoes=YELLOW, sole='#b98512'), 'wellingtons')
        m = of('upper')
        hi = s.z[m].max()
        s.cloth(D.ramp('#b98512'), 3.2, m & (s.z > hi - .030), form=.9, folds=0, mottle=.1, dither=0)
    if who == 'pigeons':
        R = D.ramp(NAVY)
        t = colour.weave(s, 'wool') * .7
        s.cloth(R, 2.9 + .6 * ease(s.z, 1.52, 1.66) + t, of('hat'), form=1.0, folds=0, mottle=.3, dither=0)
        s.cloth(R, 2.5 + t, of('brim'), form=.9, folds=0, mottle=.3, contact=1.0, dither=0)
        s.cloth(R, 3.0 + t, of('brim_in'), form=.5, folds=0, mottle=.2, contact=.4, dither=0)   # the floor sees it from below
        s.cloth(D.ramp('#e9c04a'), 2.6, of('hat_in'), form=.8, folds=0, contact=.8, dither=0)    # lined like its band
        d, _ = s.run(w.line('brim', 'edge'), within=of('brim'))
        s.nudge(R, .9, of('brim') & (d < .010), 0)
        s.cloth(D.ramp('#e9c04a'), 3.0, of('hatband'), form=.9, folds=0, mottle=.1, dither=0)
    if who == 'frost':
        t = colour.weave(s, 'knit')
        s.cloth(D.ramp(GREEN), 2.95 + t, of('mitten'), form=1.05, folds=0, mottle=.2, dither=0)
        Y, X = np.mgrid[:s.h, :s.w]
        s.cloth(D.ramp(CREAM), 3.1 + np.where(X % 3 == 0, -.8, .15), of('mitten_cuff'), form=.9, folds=0, mottle=.1, dither=0)
        s.cloth(D.ramp(GREEN), .9, of('mitten_in'), form=.4, folds=0, dither=0)
        s.paint(D.ramp(CREAM), 3.0 - .9 * ((X + Y) % 3 == 0), of('string'), form=.6, dither=0)
    if who == 'statue':
        G = D.ramp(GOLD)
        s.paint(G, 2.9, of('watch'), form=1.4, edge=1.0, dither=0)
        s.paint(G, 2.9, of('chain'), form=1.3, edge=.6, dither=0)
        m = of('watch_face')
        cx, cz = s.x[m].mean(), s.z[m].mean()
        x, z = (s.x - cx) * 128, (s.z - cz) * 128
        s.flat('#fffbe8', m).flat('#d9d0b4', m & (np.hypot(x, z) > 4.6))
        s.flat('#23262a', m & (np.abs(x) < .6) & (z > -.6) & (z < 3.6)).flat('#23262a', m & (np.abs(z) < .6) & (x > -.6) & (x < 2.7))
    if who == 'fossil':
        look = dict(coat='#b58f57', weave='twill', lining='#6d5334', trim='#5b4a30', damp=0, worn=.9)
        R = D.ramp(look['coat'])
        colour.coat(s, w, R, 'twill', look)
        s.paint(D.ramp(look['trim']), 3.3, of('button'), form=.8, dither=0)
        lo = s.z[of('coat')].min()
        s.nudge(R, -1.0, of('coat', 'storm') & (s.z < lo + .050), 0)
        s.nudge(R, -1.0, of('coat') & (s.blotch(.085, 81) > .76) & (s.z < .55), 0)     # rings where it has been wet before
        s.nudge(R, -1.2, of('coat') & (np.abs(s.x) < .005) & (s.y > .08) & (s.z < .55), 0)  # the slit behind
    if who == 'reservoir':
        R = D.ramp(BLUE)
        r = np.hypot(s.x - p.at[0], s.y - p.at[1])
        s.cloth(R, 2.9, of('canopy'), form=1.4, folds=0, mottle=.15, edge=.9, dither=0)
        s.paint(D.ramp('#1b4f96'), 2.9, of('strap'), form=1.0, dither=0)
        s.paint(D.ramp('#1b4f96'), 3.2, of('handle'), form=1.5, dither=0)
        s.paint(D.ramp('#aeb7bb'), 3.0, of('steel'), form=1.2, dither=0)
        s.paint(D.ramp('#e9e6da'), 3.0, of('button'), form=.8, dither=0)
        x, z = (s.x - p.at[0]) * 128, (s.z - p.at[2] + .205) * 128
        f = of('canopy') & (s.ny < .1) & (s.y < p.at[1])
        eyes = (np.abs(np.abs(x) - 2.0) < .95) & (np.abs(z - 2.0) < 1.05)
        smile = (np.abs(z + 2.2 - .22 * x * x) < .62) & (np.abs(x) < 3.2)
        s.flat('#f5f3e6', f & (eyes | smile))
    name = 'keepsake_' + who
    s.done(name)
    if stiff:
        w.write(f'native/assets/models/people/{name}.glb', {stiff: list(on)}, stiff={stiff: p.at})
    else:
        w.write(f'native/assets/models/people/{name}.glb')
    return w, s


def _as_it_is(parts):
    """For what does not bend: where it stands is where it rests."""
    M = flesh.stance({})
    return D.Wardrobe(parts, M)


THINGS = dict(moth=scarf, reservoir=umbrella, beetroot=boots, pigeons=hat, frost=mittens, statue=watch, fossil=coat)


def make(who):
    p = THINGS[who]()
    paint(who, p, 'hung_lowerarm_l' if who == 'reservoir' else None)
    return p


if __name__ == '__main__':
    for who in sys.argv[1:] or THINGS:
        make(who)
