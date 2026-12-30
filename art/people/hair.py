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
        t = np.linspace(.02, .22, 80)
        p = self.MID + d[:, None] * t[None, :, None]
        v = self.f(p.reshape(-1, 3)).reshape(len(d), -1)
        inside = v < 0
        i = np.minimum(v.shape[1] - 1 - np.argmax(inside[:, ::-1], 1), v.shape[1] - 2)
        k = np.arange(len(d))
        s = t[i] + (t[1] - t[0]) * np.clip(-v[k, i] / (v[k, i + 1] - v[k, i] + 1e-9), 0, 1)
        q = self.MID + d * s[:, None]
        _, n = self.f(q, True)
        return q + n * np.reshape(out, (-1, 1)), n


def lock(sk, path, w, thick, lift, steps=4, root=.6, belly=.35):
    """One clump along (round, up) places. Returns points, faces, corner places."""
    t = np.linspace(0, 1, steps + 1)
    T = np.linspace(0, 1, len(path))
    a, e = np.interp(t, T, [p[0] for p in path]), np.interp(t, T, [p[1] for p in path])
    wide = w * np.interp(t, [0, belly, .7, 1], [root, 1, .72, .12])
    high = thick * np.interp(t, [0, .3, .75, 1], [.75, 1, .7, .15])
    off = lift * t ** 1.8
    P0, n = sk.at(a, e, off)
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
        F.append([3 * i + 2, 3 * i, 3 * i + 3, 3 * i + 5][::-1])
        x = side.max() + .008
        uv.append([(x, -ln[i]), (x + wide[i], -ln[i]), (x + wide[i + 1], -ln[i + 1]), (x, -ln[i + 1])][::-1])
    F = np.array(F)
    c = V.mean(0)
    v = np.einsum('ij,ij->', np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), V[F[:, 0]] - c)
    if v < 0:
        F, uv = F[:, ::-1], [q[::-1] for q in uv]
    k = len(V)
    V = np.vstack([V, P0[-1] + d[-1] * wide[-1] * 1.2])
    m = 3 * steps
    tip = [[m, m + 1, k, -1], [m + 1, m + 2, k, -1], [m + 2, m, k, -1]]
    for q in tip:
        a_, b_, c_ = V[q[0]], V[q[1]], V[q[2]]
        if np.cross(b_ - a_, c_ - a_) @ ((a_ + b_ + c_) / 3 - V[m:m + 3].mean(0)) < 0:
            q[0], q[1] = q[1], q[0]
    F = np.vstack([F, tip])
    uv += [[(-side[-1], -ln[-1]), (0, -ln[-1]), (0, -ln[-1] - .012), (0, -ln[-1] - .012)], [(0, -ln[-1]), (side[-1], -ln[-1]), (0, -ln[-1] - .012), (0, -ln[-1] - .012)], [(side.max() + .008, -ln[-1]), (side.max() + .010, -ln[-1]), (side.max() + .009, -ln[-1] - .012), (side.max() + .009, -ln[-1] - .012)]]
    return V, F, np.array(uv)


def comb(name, sk, rows, seed=1, mat='', bone='head', steps=4):
    import flesh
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
            V, F, uv = lock(sk, path, r['w'] * (1 + j(.18)), r['thick'] * (1 + j(.2)), r.get('lift', .005) * (1 + j(.4)), r.get('steps', steps))
            Ps.append(V), Fs.append(np.where(F >= 0, F + k, -1)), Us.append(uv + [i * .5, 0])
            k += len(V)
    P = np.vstack(Ps)
    W = np.zeros((len(P), len(flesh.BONES)))
    W[:, flesh.INDEX[bone]] = 1
    return Part(name, P, np.vstack(Fs), W, np.concatenate(Us), mat, 70)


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
