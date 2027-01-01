"""Hair as locks: tapering clumps that follow the skull, thick at the root and thin at the tip.

    sk = hair.Skull(points, quads)                      # a head from heads.head()
    part = hair.comb('hair', sk, ROWS, seed=4)

A row is a dict: n locks spread over `round` (degrees from the front, to the figure's left),
growing from height `up[0]` to `up[1]` (degrees above the middle of the skull), `w` wide and
`thick` high at the root, `lift` off the head at the tip, `sweep` degrees sideways as it goes."""
import numpy as np

import cloth as C
from cloth import unit
from sew import Part


class Skull:
    MID = np.array([0, .005, 1.465])
    far = .22                                                      # how far out it looks for skin; past an ear .165 is surer

    def __init__(self, P, F, W=None):
        for _ in range(2):
            F, S = C.split(np.where(F >= 0, F, F[:, :1]), len(P)) if (F[:, 3] >= 0).all() else self._cut(F, len(P))
            P = S @ P
        n = np.zeros_like(P)
        fn = np.cross(P[F[:, 2]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 1]])
        for k in range(4):
            np.add.at(n, F[:, k], fn)
        self.f = C.Field(P, unit(n), h=.008, pad=.08)

    @staticmethod
    def _cut(F, n):
        """Triangles become quads with a doubled corner, which split() can take."""
        from scipy import sparse
        e = {}
        rows, cols, vals = list(range(n)), list(range(n)), [1.0] * n
        out, k = [], n

        def mid(a, b):
            nonlocal k
            q = (min(a, b), max(a, b))
            if q not in e:
                e[q] = k
                rows.extend([k, k]), cols.extend(q), vals.extend([.5, .5])
                k += 1
            return e[q]
        for f in F.tolist():
            f = [i for i in f if i >= 0]
            c = k
            k += 1
            for i in f:
                rows.append(c), cols.append(i), vals.append(1 / len(f))
            m = [mid(a, b) for a, b in zip(f, f[1:] + f[:1])]
            for i in range(len(f)):
                out.append([f[i], m[i], c, m[i - 1]])
        return np.array(out), sparse.csr_matrix((vals, (rows, cols)), shape=(k, n))

    def at(self, a, e, out=0.0):
        """Place and outward direction at `a` degrees round and `e` degrees up."""
        a, e = np.radians(np.atleast_1d(np.asarray(a, float))), np.radians(np.atleast_1d(np.asarray(e, float)))
        d = np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], 1)
        t = np.linspace(.02, self.far, 80)
        p = self.MID + d[:, None] * t[None, :, None]
        v = self.f(p.reshape(-1, 3)).reshape(len(d), -1)
        inside = v < 0
        i = np.minimum(v.shape[1] - 1 - np.argmax(inside[:, ::-1], 1), v.shape[1] - 2)
        k = np.arange(len(d))
        s = t[i] + (t[1] - t[0]) * np.clip(-v[k, i] / (v[k, i + 1] - v[k, i] + 1e-9), 0, 1)
        q = self.MID + d * s[:, None]
        _, n = self.f(q, True)
        return q + n * np.reshape(out, (-1, 1)), n


def lock(sk, path, w, thick, lift, steps=4, root=.6, belly=.35, thin=False, fall=0.0, base=0.0):
    """One clump along (round, up) places. Returns points, faces, corner places. thin: without its
    underside. fall: how far it hangs straight down past its last place. base: how far off the skull it lies."""
    t = np.linspace(0, 1, steps + 1)
    T = np.linspace(0, 1, len(path))
    a, e = np.interp(t, T, [p[0] for p in path]), np.interp(t, T, [p[1] for p in path])
    wide = w * np.interp(t, [0, belly, .7, 1], [root, 1, .72, .12])
    high = thick * np.interp(t, [0, .3, .75, 1], [.75, 1, .7, .15])
    off = base + lift * t ** 1.8
    P0, n = sk.at(a, e, off)
    if fall:
        k = max(2, int(round(fall / .05)))
        x = np.arange(1, k + 1)[:, None] / k
        o = unit(n[-1] * [1, 1, 0])
        P0 = np.vstack([P0, P0[-1] + [0, 0, -1] * (x * fall) + o * (.008 * np.sin(np.pi * x))])
        n = np.vstack([n, np.repeat(o[None], k, 0)])
        steps += k
        t = np.linspace(0, 1, steps + 1)
        wide = w * np.interp(t, [0, belly, .7, 1], [root, 1, .80, .16])
        high = thick * np.interp(t, [0, .3, .75, 1], [.75, 1, .8, .2])
    d = unit(np.gradient(P0, axis=0))
    n = unit(n - d * (n * d).sum(1, keepdims=True))
    s = np.cross(d, n)
    L, R, top = P0 + s * wide[:, None] / 2, P0 - s * wide[:, None] / 2, P0 + n * high[:, None] + s * (wide * .08)[:, None]
    low = -.002
    L, R = L + n * low, R + n * low
    V = np.stack([L, top, R], 1).reshape(-1, 3)
    F, uv = [], []
    ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P0, axis=0), axis=1))]
    side = np.hypot(wide / 2, high)
    U = np.stack([-side, 0 * side, side], 1)
    for i in range(steps):
        for j in range(2):
            F.append([3 * i + j, 3 * i + j + 1, 3 * i + 4 + j, 3 * i + 3 + j][::-1])
            uv.append([(U[i, j], -ln[i]), (U[i, j + 1], -ln[i]), (U[i + 1, j + 1], -ln[i + 1]), (U[i + 1, j], -ln[i + 1])][::-1])
        if thin:
            continue
        F.append([3 * i + 2, 3 * i, 3 * i + 3, 3 * i + 5][::-1])
        x = side.max() + .008
        uv.append([(x, -ln[i]), (x + wide[i], -ln[i]), (x + wide[i + 1], -ln[i + 1]), (x, -ln[i + 1])][::-1])
    F = np.array(F)
    c = V.mean(0)
    v = np.einsum('ij,ij->', np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), V[F[:, 0]] - c)
    if thin:
        v = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]) @ n[0]
    if v < 0:
        F, uv = F[:, ::-1], [q[::-1] for q in uv]
    k = len(V)
    V = np.vstack([V, P0[-1] + d[-1] * wide[-1] * 1.2])
    m = 3 * steps
    tip = [[m, m + 1, k, -1], [m + 1, m + 2, k, -1], [m + 2, m, k, -1]]
    if thin:
        tip = tip[:2]
    for q in tip:
        a_, b_, c_ = V[q[0]], V[q[1]], V[q[2]]
        if np.cross(b_ - a_, c_ - a_) @ ((a_ + b_ + c_) / 3 - V[m:m + 3].mean(0)) < 0:
            q[0], q[1] = q[1], q[0]
    F = np.vstack([F, tip])
    uv += [[(-side[-1], -ln[-1]), (0, -ln[-1]), (0, -ln[-1] - .012), (0, -ln[-1] - .012)], [(0, -ln[-1]), (side[-1], -ln[-1]), (0, -ln[-1] - .012), (0, -ln[-1] - .012)], [(side.max() + .008, -ln[-1]), (side.max() + .010, -ln[-1]), (side.max() + .009, -ln[-1] - .012), (side.max() + .009, -ln[-1] - .012)]][:len(tip)]
    return V, F, np.array(uv)


def comb(name, sk, rows, seed=1, mat='', bone='head', steps=4, thin=False):
    import flesh
    shells, rows = [r for r in rows if 'shell' in r], [r for r in rows if 'shell' not in r]
    rng = np.random.default_rng(seed)
    Ps, Fs, Us, k = [], [], [], 0
    for r in rows:
        n = r['n']
        for i in range(n):
            j = lambda x: rng.uniform(-1, 1) * x
            a0, a1 = r['round']
            a = a0 + (a1 - a0) * ((i + .5) / n if n > 1 else .5) + j(r.get('loose', .25)) * (a1 - a0) / n
            e0, e1 = r['up'][0] + j(3), r['up'][-1] + j(r.get('ragged', 5))
            sw = r.get('sweep', 0) + j(r.get('wild', 6))
            if r.get('part') is not None:                    # combed away from a line
                sw += np.sign(a - r['part']) * r.get('away', 20)
            mid = r['up'][1] if len(r['up']) > 2 else (e0 + e1) / 2
            root = r.get('from')
            path = [(a if root is None else root + (a - root) * .35, e0), (a + sw * .35, mid), (a + sw, e1)]
            V, F, uv = lock(sk, path, r['w'] * (1 + j(.18)), r['thick'] * (1 + j(.2)), r.get('lift', .005) * (1 + j(.4)), r.get('steps', steps), thin=thin, fall=r.get('fall', 0) * (1 + j(.15)), base=r.get('base', 0))
            Ps.append(V), Fs.append(np.where(F >= 0, F + k, -1)), Us.append(uv + [i * .5, 0])
            k += len(V)
    for r in shells:
        V, F, uv = shell(sk, **{q: v for q, v in r.items() if q not in ('thick', 'shell')}, kind=r['shell'], seed=seed)
        Ps.append(V), Fs.append(np.where(F >= 0, F + k, -1)), Us.append(uv + [40, 0])
        k += len(V)
    P = np.vstack(Ps)
    return Part(name, P, np.vstack(Fs), hang_weights(P, bone), np.concatenate(Us), mat, 70)


def lie_on(p, field, gap=.010, low=1.30, rounds=10):
    """Hair that comes down to the shoulders lies on the coat instead of going through it."""
    k = np.nonzero(p.P[:, 2] < low)[0]
    for _ in range(rounds):
        d, g = field(p.P[k], True)
        g = unit(g * [1, 1, .55] + 1e-9)
        p.P[k] += g * np.clip(gap - d, 0, .012)[:, None]
    return p


def hang_weights(P, bone='head'):
    """Hair goes with the head, but what lies on the shoulders goes half with them."""
    import flesh
    W = np.zeros((len(P), len(flesh.BONES)))
    k = np.clip((1.235 - P[:, 2]) / .10, 0, 1) * .55
    W[:, flesh.INDEX[bone]], W[:, flesh.INDEX['spine_03']] = 1 - k, k
    return W


# Where hair ends, going round from the front (0) to the back (180): degrees up, or 'm' and metres above
# the floor. In front of the ear, which is at 100, hair comes down as a sideburn.
M = lambda v: ('m', v)
EDGE = {
    'short': [(0, 40), (42, 38), (54, 33), (63, 24), (72, -6), (84, -12), (96, 0), (109, -15), (140, -27), (180, -30)],
    'crop': [(0, 43), (42, 41), (54, 36), (63, 27), (72, 2), (84, -4), (96, 2), (109, -13), (140, -24), (180, -27)],
    'back': [(0, 47), (42, 45), (54, 39), (63, 29), (72, 4), (84, -5), (96, 3), (109, -13), (140, -26), (180, -29)],
    'receding': [(0, 63), (22, 61), (42, 47), (54, 44), (63, 34), (72, 4), (84, -6), (96, 0), (109, -14), (140, -26), (180, -29)],
    'bob': [(0, 28), (42, 26), (54, M(1.40)), (63, M(1.345)), (84, M(1.315)), (140, M(1.30)), (180, M(1.295))],
    'long': [(0, 40), (42, 35), (54, M(1.44)), (63, M(1.30)), (84, M(1.17)), (128, M(1.11)), (180, M(1.10))],
}
ROUND = (0, 22, 42, 54, 63, 72, 84, 96, 109, 128, 152, 180)


def shell(sk, kind='short', out=.020, puff=0.0, flare=.010, rows=5, lumpy=0.0, top=.006, seed=1, edge=None, round=ROUND):
    """The bulk of the hair as one shape. out: how thick. puff: how much thicker on top. flare: how
    far it stands off at the bottom of a bob. top: how thick its edge is. round: where its columns are, on one side."""
    E = edge or EDGE[kind]
    a = np.array([*round, *[360 - q for q in round[-2:0:-1]]], float)
    n = len(a)
    f = np.minimum(a, 360 - a)
    low = [isinstance(v, tuple) for _, v in E]
    ang = [np.degrees(np.arctan2(v[1] - sk.MID[2], .13)) if l else v for (_, v), l in zip(E, low)]
    e = np.interp(f, [q[0] for q in E], ang)
    z = np.full(n, 9.0)                                            # metres, where the edge hangs free of the head
    for i in range(n):
        k = np.searchsorted([q[0] for q in E], f[i], 'left')
        j = k if E[k][0] == f[i] else k - 1
        if low[k] and low[j]:
            z[i] = np.interp(f[i], [E[j][0], E[k][0] + 1e-9], [E[j][1][1], E[k][1][1]])
    rng = np.random.default_rng(seed)
    G = np.zeros((rows + 2, n, 3))
    for r in range(rows + 1):
        t = r / (rows + .55)
        up = np.where(z > 3, e + (90 - e) * t ** .9, 8 + 82 * np.clip((t - .42) / .58, 0, 1))
        th = np.where(r == 0, top, out * (.75 + .25 * t) + puff * np.clip((up - 20) / 60, 0, 1)) * (1 + lumpy * rng.uniform(-1, 1, n))
        P, _ = sk.at(a, up, th)
        Q = sk.at((360 - a) % 360, up, th)[0] * [-1, 1, 1]           # an ear is in the way on one side: take the other
        ear = np.hypot(P[:, 0], P[:, 1] - sk.MID[1]) > np.hypot(Q[:, 0], Q[:, 1] - sk.MID[1]) + .006
        P[ear] = Q[ear]
        low = (z < 3) & (t < .42)
        if low.any():
            w, _ = sk.at(a, np.full(n, 8.0), out)
            o = unit((w - sk.MID) * [1, 1, 0])
            k = 1 - t / .42
            q = w + o * (flare * k ** 1.5)[..., None] if np.ndim(k) else w + o * flare * k ** 1.5
            q[:, 2] = w[:, 2] + (np.where(z < 3, z, w[:, 2]) - w[:, 2]) * k
            if r == 0:
                q -= o * out * .8
            P[low] = q[low]
        G[r + 1] = P
    G[0] = G[1] - unit((G[1] - sk.MID) * [1, 1, .6]) * (top + .008)
    ids = np.arange(G.shape[0] * n).reshape(-1, n)
    V = np.vstack([G.reshape(-1, 3), sk.at(0, 90, out + puff)[0]])
    I = np.hstack([ids, ids[:, :1]])
    F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    t = np.stack([ids[-1], np.roll(ids[-1], -1), np.full(n, len(V) - 1), np.full(n, -1)], 1)
    F = np.vstack([F, t])
    q = V[F[n * 2]]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - sk.MID) < 0:
        F = np.where(F[:, 3:] >= 0, F[:, ::-1], np.hstack([F[:, 2::-1], F[:, 3:]]))
    # laid out as gores: across by the turn, down by the length
    L = np.vstack([np.zeros((1, n)), np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2), 0)])
    L = np.vstack([L, L[-1:] + .03])
    wide = np.append(a, 360) * .0029
    uv = np.zeros((len(F), 4, 2))
    for i, f_ in enumerate(F.tolist()):
        c = i % n
        for j, v in enumerate(f_):
            if v < 0:
                uv[i, j] = uv[i, 2]
                continue
            r, m = divmod(v, n) if v < len(V) - 1 else (G.shape[0], c)
            x = wide[c + (1 if (m - c) % n == 1 else 0)]
            uv[i, j] = ((wide[c] + wide[c + 1]) / 2 if v == len(V) - 1 else x, L[r, m if v < len(V) - 1 else c])
    return V, F, uv


def curls(name, sk, kind='short', r=.040, n=70, seed=3, out=.018, sides=6):
    """Curly hair: soft lumps all over a shell."""
    import flesh
    rng = np.random.default_rng(seed)
    E = EDGE[kind]
    P0, F0, U0 = shell(sk, kind, out=out, rows=4)
    Ps, Fs, Us, k = [P0], [F0], [U0 + [40, 0]], len(P0)
    g = np.pi * (3 - 5 ** .5)
    got = 0
    for i in range(400):
        if got >= n:
            break
        z = 1 - 1.55 * (i + .5) / 130
        if z < -.72:
            break
        a, e = np.degrees(i * g) % 360, np.degrees(np.arcsin(z))
        f = min(a, 360 - a)
        lim = np.interp(f, [q[0] for q in E], [-40 if isinstance(q[1], tuple) else q[1] for q in E])
        if e < lim + 4:
            continue
        got += 1
        s = r * rng.uniform(.78, 1.22)
        c, m = sk.at(a, e, out * .8)
        c, m = c[0], unit(m[0] + rng.uniform(-.25, .25, 3))
        t = unit(np.cross(m, [.3, .2, .9]))
        b = np.cross(m, t)
        th = np.arange(sides) * 2 * np.pi / sides + rng.uniform(0, 1)
        A = c + (np.cos(th)[:, None] * t + np.sin(th)[:, None] * b) * s
        B = c + (np.cos(th + .3)[:, None] * t + np.sin(th + .3)[:, None] * b) * s * .72 + m * s * .62
        V = np.vstack([A - m * s * .2, B, c + m * s * .86])
        j = np.arange(sides)
        j2 = (j + 1) % sides
        F = np.vstack([np.stack([j, j2, sides + j2, sides + j], 1), np.stack([sides + j, sides + j2, np.full(sides, 2 * sides), np.full(sides, -1)], 1)])
        q = V[F[0]]
        if np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - c) < 0:
            F = np.where(F[:, 3:] >= 0, F[:, ::-1], np.hstack([F[:, 2::-1], F[:, 3:]]))
        d = V - c
        pl = np.stack([d @ t, d @ b], 1) * np.r_[np.full(sides, 1.35), np.full(sides + 1, 1.0)][:, None]
        Ps.append(V), Fs.append(np.where(F >= 0, F + k, -1)), Us.append(pl[np.maximum(F, 0)] + [(got % 12) * r * 3.4, -2 - (got // 12) * r * 3.4])
        k += len(V)
    P = np.vstack(Ps)
    p = Part(name, P, np.vstack(Fs), hang_weights(P), np.concatenate(Us), '', 80)
    return p


def ball(sk, at=(180, 34), r=.062, out=.045, name='hair'):
    """A bun."""
    c, n = sk.at(*at, out)
    c, n = c[0], n[0]
    t = unit(np.cross(n, [0, 0, 1.0]))
    b = np.cross(n, t)
    V, m = [], 8
    for h, k in ((-.55, .80), (.05, 1.0), (.60, .78)):
        th = np.arange(m) * 2 * np.pi / m + h * .5
        V.append(c + (np.cos(th)[:, None] * t + np.sin(th)[:, None] * b) * r * k + n * r * h)
    V = np.vstack([*V, c + n * r * .95])
    I = np.arange(3 * m).reshape(3, m)
    I = np.hstack([I, I[:, :1]])
    F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    F = np.vstack([F, np.stack([I[2, :-1], I[2, 1:], np.full(m, 3 * m), np.full(m, -1)], 1)])
    q = V[F[0]]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - c) < 0:
        F = np.where(F[:, 3:] >= 0, F[:, ::-1], np.hstack([F[:, 2::-1], F[:, 3:]]))
    d = V - c
    pl = np.stack([d @ t, d @ b], 1) * np.r_[np.full(m, 1.9), np.full(m, 1.35), np.full(m + 1, 1.0)][:, None]
    return Part(name, V, F, hang_weights(V), pl[np.maximum(F, 0)], '', 80)


# Haircuts: a shell for the bulk, and locks where an outline breaks: fringe, temples, nape, crown.
FRINGE = dict(n=7, round=(-58, 58), up=(66, 48, 30), w=.054, thick=.018, lift=.012, base=.012, steps=3)
CUTS = {
    'short': [dict(shell='short', out=.020, puff=.006), dict(FRINGE, sweep=10, wild=8, ragged=5), dict(n=3, round=(60, 104), up=(26, 8, -8), w=.046, thick=.013, lift=.006, base=.010, steps=3, sweep=8), dict(n=3, round=(256, 300), up=(26, 8, -8), w=.046, thick=.013, lift=.006, base=.010, steps=3, sweep=-8),
              dict(n=7, round=(112, 248), up=(4, -16, -34), w=.052, thick=.014, lift=.010, base=.012, steps=3, wild=6), dict(n=5, round=(-70, 70), up=(86, 68, 44), w=.060, thick=.022, lift=.016, base=.016, steps=3, sweep=16, wild=12)],
    'parted': [dict(shell='short', out=.019, puff=.010), dict(n=6, round=(-54, 58), up=(70, 52, 36), w=.058, thick=.018, lift=.010, base=.014, steps=3, part=-30, away=26, wild=4), dict(n=4, round=(-58, 40), up=(84, 66, 50), w=.064, thick=.018, lift=.008, base=.018, steps=3, part=-30, away=22, wild=4),
               dict(n=6, round=(116, 244), up=(4, -16, -33), w=.052, thick=.012, lift=.006, base=.012, steps=3, wild=4)],
    'crop': [dict(shell='crop', out=.012, puff=.004), dict(n=6, round=(-50, 50), up=(62, 52, 42), w=.050, thick=.012, lift=.008, base=.008, steps=2, wild=10), dict(n=5, round=(122, 238), up=(-6, -18, -29), w=.050, thick=.010, lift=.004, base=.006, steps=2)],
    'receding': [dict(shell='receding', out=.013, puff=.004), dict(n=5, round=(120, 240), up=(2, -14, -32), w=.054, thick=.013, lift=.010, base=.008, steps=3), dict(n=2, round=(66, 100), up=(20, 6, -8), w=.046, thick=.013, lift=.010, base=.006, steps=3), dict(n=2, round=(260, 294), up=(20, 6, -8), w=.046, thick=.013, lift=.010, base=.006, steps=3)],
    'bob': [dict(shell='bob', out=.028, puff=.006, flare=.020), dict(n=7, round=(-46, 46), up=(74, 50, 29), w=.056, thick=.016, lift=.006, base=.022, steps=3, wild=3, ragged=2), dict(n=9, round=(80, 280), up=(30, 6, -10), w=.062, thick=.016, lift=.004, base=.020, steps=3, fall=.080, wild=2)],
    'long': [dict(shell='long', out=.024, puff=.006, flare=.012), dict(n=6, round=(-50, 50), up=(76, 56, 37), w=.056, thick=.017, lift=.010, base=.016, steps=3, part=8, away=22), dict(n=8, round=(76, 284), up=(28, 8, -6), w=.070, thick=.016, lift=.004, base=.018, steps=3, fall=.17, wild=2)],
    'back': [dict(shell='back', out=.015, puff=.004), dict(n=5, round=(-62, 62), up=(48, 60, 74), w=.056, thick=.010, lift=.002, base=.012, steps=3, wild=2), dict(n=5, round=(120, 240), up=(-24, -12, 8), w=.052, thick=.010, lift=.004, base=.010, steps=3, wild=3)],
    'slick': [dict(shell='back', out=.010, puff=.002, rows=6), dict(n=7, round=(-46, 46), up=(49, 60, 74), w=.050, thick=.009, lift=.000, base=.010, steps=3, wild=0, loose=.1), dict(n=6, round=(-44, 44), up=(66, 80, 88), w=.054, thick=.009, lift=.000, base=.010, steps=2, wild=0, loose=.1), dict(n=6, round=(118, 242), up=(6, -12, -33), w=.056, thick=.010, lift=.006, base=.008, steps=3, wild=1), dict(n=7, round=(100, 260), up=(44, 22, 2), w=.060, thick=.010, lift=.004, base=.009, steps=3, wild=1)],
    'wet': [dict(n=6, round=(-62, 62), up=(56, 34, 6), w=.034, thick=.010, lift=.004, base=.006, steps=4, wild=9, ragged=10), dict(n=4, round=(50, 96), up=(34, 0, -30), w=.046, thick=.012, lift=.004, base=.008, steps=3, fall=.075, wild=5), dict(n=4, round=(264, 310), up=(34, 0, -30), w=.046, thick=.012, lift=.004, base=.008, steps=3, fall=.085, wild=5)],
}


def fur(name, path, r, weights, up=None, rows=((125, .8), (85, 1.0), (45, 1.1), (5, 1.1), (-35, 1.0)), around=22, long=.058, wide=.052, thick=.020, lie=.75, core=.80, seed=2, mat='', sides=7):
    """A fat roll of fur along a closed path: clumps combed from its inner top over the outside and
    down, each lying on the next, over a plain core so that no gap shows.

    path: middle of the roll. r: its radius, one or one each. rows: (degrees round the roll: 0
    outwards, 90 up; how long). lie: how flat they lie. Shaded as the roll is, not as clumps are."""
    rng = np.random.default_rng(seed)
    P = np.asarray(path, float)
    n = len(P)
    r = np.broadcast_to(np.asarray(r, float), n)
    W = np.asarray(weights, float)
    d = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0))
    s = (P - P.mean(0)) * [1, 1, 0]
    s = unit(s - d * (s * d).sum(1, keepdims=True))
    t = np.cross(d, s)
    if t[:, 2].mean() < 0:
        t = -t

    def on(u, f):
        """Middle, outward and upward at place u along the path (0..n), and the radius and weights there."""
        i = np.floor(u).astype(int) % n
        k, w = (i + 1) % n, (u - np.floor(u))[:, None]
        mix = lambda a: a[i] * (1 - w) + a[k] * w
        return mix(P), unit(mix(s)), unit(mix(t)), unit(mix(d)), mix(r[:, None])[:, 0], mix(W)
    # the core
    a = np.arange(sides) * 2 * np.pi / sides
    dirs = np.cos(a)[None, :, None] * s[:, None] + np.sin(a)[None, :, None] * t[:, None]
    V = (P[:, None] + dirs * (r * core)[:, None, None]).reshape(-1, 3)
    ids = np.arange(n * sides).reshape(n, sides)
    j, k = np.roll(np.arange(n), -1), np.roll(np.arange(sides), -1)
    F = np.stack([ids, ids[j], ids[j][:, k], ids[:, k]], -1).reshape(-1, 4)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]
    per = 2 * np.pi * r.mean() * core / sides
    I, K = np.divmod(np.arange(n * sides), sides)
    uv = np.stack([np.stack([L[I], -K * per], 1), np.stack([L[I + 1], -K * per], 1), np.stack([L[I + 1], -(K + 1) * per], 1), np.stack([L[I], -(K + 1) * per], 1)], 1)
    if np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]) @ dirs[0, 0] < 0:
        F, uv = F[:, ::-1], uv[:, ::-1]
    Vs, Fs, Us, Ws, Ns, T, m, x = [V], [F], [uv], [np.repeat(W, sides, 0)], [dirs.reshape(-1, 3)], [np.zeros(len(V))], len(V), 0
    for q, (deg, ln) in enumerate(rows):
        u = ((np.arange(around) + (q % 2) * .5 + rng.uniform(-.22, .22, around)) / around * n) % n
        c, o, z, g, rad, w = on(u, None)
        f = np.radians(deg + rng.uniform(-9, 9, around))
        for i in range(around):
            size = ln * rng.uniform(.82, 1.22)
            turn = rng.uniform(-.30, .30)
            wd, hi = wide * rng.uniform(.85, 1.2), thick * rng.uniform(.8, 1.25)
            # follow the roll round, letting go of it towards the tip
            pts, nor = [], []
            for e in (0, .5, 1.0):
                b = f[i] - e * size * long * lie / rad[i]
                ra = np.cos(b) * o[i] + np.sin(b) * z[i]
                fl = np.sin(b) * o[i] - np.cos(b) * z[i]
                h = rad[i] * (.86 + .10 * e) + size * long * (1 - lie) * e ** 1.5 * 1.4
                pts.append(c[i] + ra * h + g[i] * turn * size * long * e + fl * 0)
                nor.append(ra)
            pts, nor = np.array(pts), np.array(nor)
            dr = unit(np.gradient(pts, axis=0))
            sd = unit(np.cross(dr, nor))
            ww = np.array([.62, .95])[:, None] * wd / 2
            A, B, C_ = pts[:2] - sd[:2] * ww, pts[:2] + nor[:2] * hi * np.array([[.7], [.9]]), pts[:2] + sd[:2] * ww
            v = np.vstack([np.stack([A, B, C_], 1).reshape(-1, 3), pts[2:] + nor[2:] * hi * .2])
            nn = np.vstack([np.stack([unit(nor[:2] - sd[:2] * .45), nor[:2], unit(nor[:2] + sd[:2] * .45)], 1).reshape(-1, 3), unit(nor[2:] + dr[2:] * .5)])
            fc = np.array([[0, 1, 4, 3], [1, 2, 5, 4], [3, 4, 6, -1], [4, 5, 6, -1]])
            l1, l2 = np.linalg.norm(pts[1] - pts[0]), np.linalg.norm(pts[2] - pts[1])
            sp = np.hypot(ww[:, 0], hi)
            U = np.array([[-sp[0], 0], [0, 0], [sp[0], 0], [-sp[1], -l1], [0, -l1], [sp[1], -l1], [0, -l1 - l2]]) + [x % 12 * (wide * 1.7), -.5 - x // 12 * .09]
            if np.cross(v[1] - v[0], v[4] - v[0]) @ nor[0] < 0:
                fc = np.array([[3, 4, 1, 0], [4, 5, 2, 1], [6, 4, 3, -1], [6, 5, 4, -1]])
            Vs.append(v), Ns.append(nn), Fs.append(np.where(fc >= 0, fc + m, -1)), Us.append(U[np.where(fc >= 0, fc, fc[:, :1])]), Ws.append(np.repeat(w[i:i + 1], 7, 0))
            T.append(np.array([0, .1, 0, .5, .6, .5, 1.0]))
            m += 7
            x += 1
    p = Part(name, np.vstack(Vs), np.vstack(Fs), np.vstack(Ws), np.concatenate(Us), mat, 180)
    p.nor = unit(np.vstack(Ns))
    p.fine = (p.P, p.nor, np.concatenate(T) * 2 - 1)            # the painter reads -1 at the root, 1 at the tip
    return p
