"""Sewing: what turns a hanging sheet into a garment. Linings, pockets, flaps, collars, cords.

Everything is put on by place on the cloth, not in the air: `chart.at(row, column)`. It takes its
position, its folds and its skin weights from the cloth beneath it, so nothing slides or pokes
through when the figure moves.

A finished piece is a Part. dress.py turns Parts into a painted, skinned model."""
import numpy as np

import cloth as C
from cloth import unit


class Part:
    """P points (as they hang), F quads (-1: no fourth corner), W weights, uv per corner in metres.
    name: what the painter calls it. lines: named runs of points, for seams and stitches."""

    def __init__(self, name, P, F, W, uv=None, mat='', angle=50, lines=None):
        F = np.asarray(F, int)
        if F.shape[1] == 3:
            F = np.hstack([F, -np.ones((len(F), 1), int)])
        self.name, self.P, self.F, self.W, self.mat, self.angle = name, np.asarray(P, float), F, np.asarray(W, float), mat, angle
        self.uv = uv
        self.lines = lines or {}
        self.fine = None                    # (points, normals, creases) of the full drape, for the painter
        self.nor = None                     # how each point is shaded, if not by its faces (fur)

    def drop(self, gone):
        """Leave out faces nobody can see."""
        gone = np.asarray(gone)
        self.F, self.uv = self.F[~gone], self.uv[~gone]
        use = np.zeros(len(self.P), bool)
        use[self.F[self.F >= 0]] = True
        new = np.cumsum(use) - 1
        self.F = np.where(self.F >= 0, new[np.maximum(self.F, 0)], -1)
        self.P, self.W = self.P[use], self.W[use]
        if self.nor is not None:
            self.nor = self.nor[use]
        return self

    def middle(self):
        q = self.F >= 0
        return (np.where(q[..., None], self.P[np.maximum(self.F, 0)], 0)).sum(1) / q.sum(1, keepdims=True)

    def tris(self):
        return len(self.F) + int((self.F[:, 3] >= 0).sum())


def quads(ids, loop=False):
    """Faces of a grid of point numbers, outside towards you when rows run down and columns right."""
    ids = np.asarray(ids)
    if loop:
        ids = np.hstack([ids, ids[:, :1]])
    f = np.stack([ids[:-1, :-1], ids[1:, :-1], ids[1:, 1:], ids[:-1, 1:]], -1).reshape(-1, 4)
    return f[(f >= 0).all(1)]


def grid_uv(U, V, loop=False):
    """Corner places for quads(): U and V are per grid point (one column more if it loops)."""
    g = np.stack([U, V], -1)
    return np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], 2).reshape(-1, 4, 2)


class Chart:
    """A stretch of cloth with rows (down) and columns (to the right, seen from outside)."""

    def __init__(self, ids, P, N, W, loop=False, c0=0):
        self.ids = np.hstack([ids, ids[:, :1]]) if loop else ids
        self.P, self.N, self.W, self.loop, self.c0 = P, N, W, loop, c0
        self.rows, self.cols = ids.shape[0] - 1, self.ids.shape[1] - 1

    def _mix(self, r, c):
        r, c = np.broadcast_arrays(np.asarray(r, float), np.asarray(c, float))
        s = r.shape
        r, c = np.clip(r.ravel(), 0, self.rows - 1e-6), c.ravel() - self.c0
        c = c % self.cols if self.loop else np.clip(c, 0, self.cols - 1e-6)
        i, j = r.astype(int), c.astype(int)
        a, b = r - i, c - j
        q = np.stack([self.ids[i, j], self.ids[i + 1, j], self.ids[i + 1, j + 1], self.ids[i, j + 1]], 1)
        w = np.stack([(1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b], 1)
        w = np.where(q >= 0, w, 0)
        return s, np.maximum(q, 0), w / np.maximum(w.sum(1, keepdims=True), 1e-9)

    def at(self, r, c, out=0.0):
        """Places on the cloth, `out` above it."""
        s, q, w = self._mix(r, c)
        p = (self.P[q] * w[..., None]).sum(1)
        n = unit((self.N[q] * w[..., None]).sum(1))
        return (p + n * np.broadcast_to(out, s).ravel()[:, None]).reshape(*s, 3)

    def normal(self, r, c):
        s, q, w = self._mix(r, c)
        return unit((self.N[q] * w[..., None]).sum(1)).reshape(*s, 3)

    def weights(self, r, c):
        s, q, w = self._mix(r, c)
        return (self.W[q] * w[..., None]).sum(1)

    def frame(self, r, c):
        """Right, up and out at a place, and how to walk there in metres: (row, column) per metre right, per metre up."""
        h = .5
        dc = (self.at(r, c + h) - self.at(r, c - h)) / (2 * h) if self.loop or 0 < c - self.c0 < self.cols else self.at(r, min(c + h, self.c0 + self.cols)) - self.at(r, max(c - h, self.c0))
        dr = self.at(min(r + h, self.rows), c) - self.at(max(r - h, 0), c)
        dr = dr / max(min(r + h, self.rows) - max(r - h, 0), 1e-6)
        n = self.normal(r, c)
        U = unit(dc - n * (dc @ n))
        V = np.cross(n, U)
        J = np.linalg.pinv(np.stack([dr, dc], 1))
        return U, V, n, J @ U, J @ V

    def walk(self, r, c, a, b, turn=0.0):
        """The place a metres right and b metres up from (r, c), measured on the cloth."""
        _, _, _, u, v = self.frame(r, c)
        t = np.radians(turn)
        a, b = np.asarray(a, float), np.asarray(b, float)
        x, y = a * np.cos(t) - b * np.sin(t), a * np.sin(t) + b * np.cos(t)
        return r + x * u[0] + y * v[0], c + x * u[1] + y * v[1]

    def near(self, p, face=None):
        """The row and column nearest a place in space. face: 'front' or 'back' looks straight
        through from there, so only how far across and how high count."""
        g = np.stack(np.meshgrid(np.arange(0, self.rows + .01, .25), np.arange(0, self.cols + .01, .25), indexing='ij'), -1).reshape(-1, 2)
        ok = np.array([self.ids[int(min(a, self.rows)), int(min(b, self.cols))] >= 0 for a, b in g])
        q = self.at(g[:, 0], g[:, 1] + self.c0) - np.asarray(p, float)
        if face:
            ok &= self.normal(g[:, 0], g[:, 1] + self.c0)[:, 1] * (-1 if face == 'front' else 1) > .1
            q[:, 1] = 0
        d = np.linalg.norm(q, axis=1) + np.where(ok, 0, 9)
        r, c = g[d.argmin()]
        return r, c + self.c0


def patch(name, chart, r, c, w, h, thick=.008, n=(4, 4), lift=0.0, chamfer=0.0, turn=0.0, shape=None, mat='', sink=.003, angle=35, slope=.35):
    """A piece of cloth sewn on flat: a pocket, a flap, a badge. (r, c) is its middle, w and h metres.
    lift: how much further its lower edge stands off. shape(a, b) moves its outline: -1..1 each way."""
    a, b = np.linspace(-1, 1, n[0] + 1), np.linspace(1, -1, n[1] + 1)
    A, B = np.meshgrid(a, b)
    if chamfer:
        e = (np.abs(A) == 1) & (np.abs(B) == 1)
        A, B = np.where(e, A * (1 - chamfer * h / w if w > h else 1 - chamfer), A), np.where(e, B * (1 - chamfer if w > h else 1 - chamfer * w / h), B)
    if shape:
        A, B = shape(A, B)
    A, B = A * w / 2, B * h / 2
    H = thick + lift * (.5 - B / h)
    rr, cc = chart.walk(r, c, A, B, turn)
    top = chart.at(rr, cc, H)
    ring = [(0, j) for j in range(n[0] + 1)] + [(i, n[0]) for i in range(1, n[1] + 1)] + [(n[1], j) for j in range(n[0] - 1, -1, -1)] + [(i, 0) for i in range(n[1] - 1, 0, -1)]
    ri, rj = np.array(ring).T
    away = unit(np.stack([A[ri, rj] / w, B[ri, rj] / h], 1)) * (H[ri, rj] * slope)[:, None]
    ar, ac = chart.walk(r, c, A[ri, rj] + away[:, 0], B[ri, rj] + away[:, 1], turn)
    rim = chart.at(ar, ac, -sink)
    k = A.size
    ids = np.arange(k).reshape(A.shape)
    P = np.vstack([top.reshape(-1, 3), rim])
    W = np.vstack([chart.weights(rr.ravel(), cc.ravel()), chart.weights(ar, ac)])
    F, m = [quads(ids)], len(ring)
    T = np.array([ids[i, j] for i, j in ring])
    R = k + np.arange(m)
    F.append(np.stack([T, np.roll(T, -1), np.roll(R, -1), R], 1)[:, ::-1])
    # the edge is laid out round the top, so the paint runs over it
    uvp = np.vstack([np.stack([A.ravel(), B.ravel()], 1), np.stack([A[ri, rj], B[ri, rj]], 1) + unit(np.stack([A[ri, rj] / w, B[ri, rj] / h], 1)) * (H[ri, rj][:, None] + sink)])
    F = np.vstack(F)
    return Part(name, P, F, W, uvp[F], mat, angle, {'edge': [top[ri, rj][np.r_[np.arange(m), 0]]]})


def band(name, chart, r0, r1, c0=None, c1=None, thick=.008, rows=2, cols=None, mat='', angle=35, lip=.003, lift=0.0, sink=.002):
    """A strip lying on the cloth between two rows: a cuff, a waistband, a hem facing, a button stand.
    Without c0 and c1 it goes all the way round."""
    loop = c0 is None
    n = cols or (chart.cols if loop else max(1, int(round(c1 - c0))))
    c = chart.c0 + np.arange(n) * chart.cols / n if loop else np.linspace(c0, c1, n + 1)
    r = np.linspace(r0, r1, rows + 1)
    R, Cc = np.meshgrid(r, c, indexing='ij')
    H = np.full(R.shape, thick) + lift * np.linspace(0, 1, rows + 1)[:, None]
    P = [chart.at(R[0] - lip / .035, Cc[0], -sink)[None], chart.at(R, Cc, H), chart.at(R[-1] + lip / .035, Cc[0], -sink)[None]]
    Rr = np.vstack([R[:1] - lip / .035, R, R[-1:] + lip / .035])
    Cr = np.vstack([Cc[:1], Cc, Cc[:1]])
    P = np.vstack(P)
    if not loop:
        side = lambda k, s: chart.at(Rr[:, k], Cr[:, k] + s * lip / .035, -sink)[:, None]
        P = np.hstack([side(0, -1), P, side(-1, 1)])
        Rr, Cr = (np.hstack([q[:, :1], q, q[:, -1:]]) for q in (Rr, Cr))
    ids = np.arange(P.shape[0] * P.shape[1]).reshape(P.shape[:2])
    Q = np.concatenate([P, P[:, :1]], 1) if loop else P
    U = np.hstack([np.zeros((len(Q), 1)), np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2), 1).mean(0, keepdims=True).repeat(len(Q), 0)])
    V = -np.vstack([np.zeros((1, Q.shape[1])), np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=2), 0).mean(1, keepdims=True).repeat(Q.shape[1], 1)])
    F = quads(ids, loop)
    top = P[1:-1] if loop else P[1:-1, 1:-1]
    close = (lambda q: np.vstack([q, q[:1]])) if loop else (lambda q: q)
    return Part(name, P.reshape(-1, 3), F, chart.weights(Rr.ravel(), Cr.ravel()), grid_uv(U, V, loop), mat, angle, {'edge': [close(top[0]), close(top[-1])]})


def lining(name, chart, rows, thick=.012, mat='', edge='end', roll=.35, angle=60, step=1):
    """The inside: from the edge of the cloth, over a rounded lip, and back up `rows` rows within.
    edge: 'end' for a hem or a cuff, 'start' for a neck."""
    R = np.arange(chart.rows, chart.rows - rows - 1, -step) if edge == 'end' else np.arange(0, rows + 1, step)
    c = np.arange(chart.cols if chart.loop else chart.cols + 1) + chart.c0
    lipdir = unit(chart.at(R[0], c) - chart.at(R[1], c))
    P = [chart.at(R[0], c), chart.at(R[0], c, -thick / 2) + lipdir * thick * roll] + [chart.at(r, c, -thick) for r in R]
    P = np.stack(P)
    W = np.vstack([chart.weights(np.full(len(c), r), c) for r in [R[0], R[0], *R]])
    ids = np.arange(P.shape[0] * P.shape[1]).reshape(P.shape[:2])
    Q = np.concatenate([P, P[:, :1]], 1) if chart.loop else P
    U = np.hstack([np.zeros((len(Q), 1)), np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2), 1)])
    V = -np.vstack([np.zeros((1, Q.shape[1])), np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=2), 0)])
    F, uv = quads(ids, chart.loop), grid_uv(U, V, chart.loop)
    if edge != 'end':
        F, uv = F[:, ::-1], uv[:, ::-1]
    return Part(name, P.reshape(-1, 3), F, W, uv, mat, angle, {'edge': [np.vstack([P[1], P[1][:1]]) if chart.loop else P[1]]})


def slab(name, chart, thick=.006, mat='', angle=45):
    """An open sheet with a front, a back and four edges: an apron, a scarf end, a tea towel."""
    r, c = np.meshgrid(np.arange(chart.rows + 1.0), chart.c0 + np.arange(chart.cols + 1.0), indexing='ij')
    A, B = chart.at(r, c, thick / 2), chart.at(r, c, -thick / 2)
    n, m = A.shape[:2]
    ids = np.arange(n * m).reshape(n, m)
    k = n * m
    ring = np.r_[ids[0], ids[1:, -1], ids[-1, -2::-1], ids[-2:0:-1, 0]]
    nxt = np.roll(ring, -1)
    F = np.vstack([quads(ids), quads(ids)[:, ::-1] + k, np.stack([ring, nxt, nxt + k, ring + k], 1)[:, ::-1]])
    U = np.hstack([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(A, axis=1), axis=2), 1)])
    U -= U[:, m // 2:m // 2 + 1]
    V = -np.vstack([np.zeros((1, m)), np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2), 0)])
    g = np.stack([U, V], -1).reshape(-1, 2)
    f = quads(ids)
    side = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([A.reshape(-1, 3)[ring], A.reshape(-1, 3)[ring[:1]]]), axis=0), axis=1))]
    w = U.max() - U.min() + .05
    e = np.stack([np.stack([side[:-1], 0 * side[:-1]], 1), np.stack([side[1:], 0 * side[1:]], 1), np.stack([side[1:], 0 * side[1:] - thick], 1), np.stack([side[:-1], 0 * side[:-1] - thick], 1)], 1)[:, ::-1]
    uv = np.concatenate([g[f], (g[f] * [-1, 1] + [2 * w, 0])[:, ::-1], e + [0, .3]])
    W = chart.weights(r.ravel(), c.ravel())
    edge = A.reshape(-1, 3)[np.r_[ring, ring[:1]]]
    p = Part(name, np.vstack([A.reshape(-1, 3), B.reshape(-1, 3)]), F, np.vstack([W, W]), uv, mat, angle, {'edge': [edge], 'top': [A[0]]})
    p.front = len(quads(ids))
    return p


def ribbon(name, P, N, w, thick, weights, mat='', angle=45, taper=None):
    """A flat strap along points, lying the way the N point outward."""
    P, N = np.asarray(P, float), unit(N)
    d = unit(np.gradient(P, axis=0))
    s = unit(np.cross(d, N))
    n = np.cross(s, d)
    w = np.broadcast_to(w, len(P))[:, None] / 2
    V = np.stack([P - s * w, P - s * w + n * thick, P + s * w + n * thick, P + s * w], 1)
    ids = np.arange(len(P) * 4).reshape(-1, 4)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    ww = 2 * w.max()
    U = np.array([0, thick, thick + ww, 2 * thick + ww, 2 * thick + 2 * ww])
    F, uv = quads(ids, True), grid_uv(np.tile(U, (len(P), 1)), np.tile(-L[:, None], (1, 5)))
    e = np.array([[0, 1, 2, 3], [3, 2, 1, 0] + ids[-1, 0]])
    box = np.array([[0, 0], [0, thick], [ww, thick], [ww, 0]])
    uv = np.concatenate([uv, [box + [0, .012], box[::-1] + [0, -L[-1] - .02]]])
    p = Part(name, V.reshape(-1, 3), np.vstack([F, e]), np.repeat(np.asarray(weights, float), 4, 0), uv, mat, angle)
    f = p.F[1]
    if np.cross(p.P[f[1]] - p.P[f[0]], p.P[f[2]] - p.P[f[0]]) @ n[0] < 0:
        p.F, p.uv = flip(p.F, p.uv)
    p.lines = {'edge': [V[:, 1], V[:, 2]]}
    return p


def collar(name, chart, gap=1.2, stand=.028, fall=.042, point=.062, spread=.020, cols=26, lean=.35, thick=.006, mat='', open_=.012, roll=.008):
    """A shirt collar on row 0 of a trunk: up the neck, folded over, and down again to two points.
    gap: columns left open at the front, each side of the middle. point: how long the front corners are."""
    c = np.linspace(gap, chart.cols - gap, cols + 1)
    t = np.abs(np.linspace(-1, 1, cols + 1))                       # 1 at the front corners, 0 behind
    f = np.clip((t - .55) / .45, 0, 1) ** 1.6
    base = chart.at(np.zeros(cols + 1), c)
    mid = np.array([0, base[:, 1].mean(), 0])
    out = unit((base - mid) * [1, 1, 0])
    up = np.array([0, 0, 1.0])
    d = unit(np.gradient(base, axis=0))
    side = np.sign(np.linspace(-1, 1, cols + 1))[:, None]
    st = stand * (1 - .35 * f)[:, None]
    fold = base + up * st - out * lean * .012
    drop = (fall * (1 - f) + point * f)[:, None]
    away = unit(out * .62 - up * .78 + np.array([1.0, 0, 0]) * np.where(side < 0, 1, -1) * f[:, None] * -.0)
    corner = np.c_[np.where(side[:, 0] < 0, 1, -1) * spread * f, -.010 * f, 0 * f]
    e1 = fold + out * roll + up * .004
    e2 = e1 + away * drop * .5 + corner * .4 + out * .004
    e3 = e1 + away * drop + corner
    rows = np.stack([base - out * .002, fold - out * .002, e1, e2, e3, e3 - away * .002 - out * thick * .7 - up * thick * .4, e2 - out * thick])
    n, m = rows.shape[:2]
    ids = np.arange(n * m).reshape(n, m)
    L = np.hstack([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(rows, axis=1), axis=2), 1)])
    L -= L[:, m // 2:m // 2 + 1]
    H = -np.vstack([np.zeros((1, m)), np.cumsum(np.linalg.norm(np.diff(rows, axis=0), axis=2), 0)])
    W = np.tile(chart.weights(np.zeros(m), c), (n, 1))
    F, uv = quads(ids), grid_uv(L, H)
    # close the two front ends
    for k, sg in ((0, 1), (m - 1, -1)):
        q = [[ids[1, k], ids[2, k], ids[3, k], ids[6, k]], [ids[3, k], ids[4, k], ids[5, k], ids[6, k]]]
        for z in q:
            z = z if sg > 0 else z[::-1]
            F = np.vstack([F, z])
            p = rows.reshape(-1, 3)[z]
            uv = np.concatenate([uv, [np.stack([(p - p[0]) @ away[k] + .7 + .1 * (k > 0), (p - p[0]) @ out[k]], 1)]])
    p = Part(name, rows.reshape(-1, 3), F, W, uv, mat, 40, {'edge': [np.vstack([e2[:1], e3, e2[-1:]])], 'fold': [e1]})
    q = p.F[(m - 1) * 3 + m // 2]
    nn = np.cross(p.P[q[1]] - p.P[q[0]], p.P[q[2]] - p.P[q[0]])
    if nn @ out[m // 2] < 0:
        p.F, p.uv = flip(p.F, p.uv)
    return p


def tube(name, pts, r, weights, sides=6, mat='', flat=1.0, caps=True, angle=60, up=None):
    """A cord, a strap or a rolled edge along points. r: one radius or one each. weights: per point."""
    P = np.asarray(pts, float)
    n = len(P)
    r = np.broadcast_to(r, n)
    d = unit(np.gradient(P, axis=0))
    s = unit(np.cross(d[0], up if up is not None else ([0, 0, 1.0] if abs(d[0][2]) < .9 else [1.0, 0, 0])))
    V, U = [], []
    for i in range(n):
        s = unit(s - d[i] * (s @ d[i]))
        t = np.cross(d[i], s)
        a = np.arange(sides) * 2 * np.pi / sides
        V.append(P[i] + r[i] * (np.cos(a)[:, None] * s + np.sin(a)[:, None] * t * flat))
    V = np.stack(V)
    ids = np.arange(n * sides).reshape(n, sides)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    per = 2 * np.pi * r.mean()
    Ug, Vg = np.meshgrid(np.arange(sides + 1) / sides * per, -L)
    F, uv = quads(ids, True)[:, ::-1], grid_uv(Ug, Vg)[:, ::-1]
    V, W = V.reshape(-1, 3), np.repeat(np.asarray(weights, float), sides, 0)
    if caps:
        for k, i in ((0, 0), (1, n - 1)):
            q = ids[i][::-1] if k == 0 else ids[i]
            m = len(V)
            V = np.vstack([V, P[i] + d[i] * (r[i] * .5) * (1 if k else -1)])
            W = np.vstack([W, W[ids[i][0]]])
            t = np.stack([q, np.roll(q, -1), np.full(sides, m), np.full(sides, -1)], 1)
            a = np.arange(sides) * 2 * np.pi / sides
            o = np.array([per * .5, -L[i] + (r[i] * 1.3 if k == 0 else -r[i] * 1.3)])
            pt = np.stack([np.cos(a), np.sin(a)], 1) * r[i] + o
            uv = np.concatenate([uv, np.stack([pt, np.roll(pt, -1, 0), np.tile(o, (sides, 1)), np.tile(o, (sides, 1))], 1)])
            F = np.vstack([F, t])
    return Part(name, V, F, W, uv, mat, angle)


def pouch(name, base, W, out, down, bulge=.05, up=.02, rows=6, mat='', angle=60, inner=.030):
    """Something soft hanging from a line of points and coming back in under itself: a hood let
    down, a shoulder bag's flap. base: the line. out: which way each point faces."""
    out = unit(np.asarray(out, float) * [1, 1, 0])
    n = len(base)
    e = np.sin(np.linspace(0, np.pi, n)) ** .6                       # flat at the two ends
    down, bulge = np.asarray(down) * e, bulge * (.35 + .65 * e)
    z = [(-.25, .5, 0), (.35, 1, 0), (1.0, .45, .10), (1.25, -.10, .42), (1.05, -.15, .78), (.45, 0, 1.0), (.0, 0, .92)]
    P = np.stack([base + out * (bulge * a)[:, None] + np.outer(up * b * np.ones(n) - down * c, [0, 0, 1]) for a, b, c in z])
    ids = np.arange(P.size // 3).reshape(P.shape[:2])
    p = Part(name, P.reshape(-1, 3), quads(ids), np.tile(W, (len(z), 1)), None, mat, angle, {'edge': [P[1]], 'low': [P[5]]})
    f = p.F[(n - 1) * 2 + n // 2]
    if np.cross(p.P[f[1]] - p.P[f[0]], p.P[f[2]] - p.P[f[0]]) @ out[n // 2] < 0:
        p.F = p.F[:, ::-1]
    p.uv = C.flatten(p.P, p.F)[p.F]
    return p


def solid(name, chart, r, c, P, F, out=0.0, turn=0.0, mat='', angle=35, size=1.0, uv=None):
    """A small hard thing (a button, a pen, a badge) made at the origin, x right, y up, z out, put on the cloth."""
    U, V, n, _, _ = chart.frame(r, c)
    t = np.radians(turn)
    X, Y = U * np.cos(t) + V * np.sin(t), V * np.cos(t) - U * np.sin(t)
    P = np.asarray(P, float) * size
    Q = chart.at(r, c, out) + P[:, :1] * X + P[:, 1:2] * Y + P[:, 2:] * n
    return Part(name, Q, F, np.repeat(chart.weights(r, c), len(P), 0), uv, mat, angle)


def disc(r=.009, h=.004, n=6, dome=.6):
    """A button."""
    a = np.arange(n) * 2 * np.pi / n
    P = np.vstack([np.stack([np.cos(a) * r, np.sin(a) * r, np.zeros(n)], 1), np.stack([np.cos(a) * r * dome, np.sin(a) * r * dome, np.full(n, h)], 1), [[0, 0, h]]])
    i, j = np.arange(n), (np.arange(n) + 1) % n
    F = np.vstack([np.stack([i, j, n + j, n + i], 1), np.stack([n + i, n + j, np.full(n, 2 * n), np.full(n, -1)], 1)])
    return P, F


def block(w, h, d, taper=1.0):
    """A little slab, its back at 0."""
    P = np.array([[sx * w / 2 * k, sy * h / 2 * k, z] for z, k in ((0, 1), (d, taper)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    F = np.array([[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    return P, F


def flat_uv(P, F):
    """Pattern places for a small hard thing: every face as it is, side by side."""
    P, F = np.asarray(P, float), np.asarray(F, int)
    uv, x = np.zeros((len(F), 4, 2)), 0.0
    for i, f in enumerate(F):
        q = P[f[f >= 0]]
        e = unit(q[1] - q[0])
        n = unit(np.cross(q[1] - q[0], q[2] - q[0]))
        k = np.stack([(q - q[0]) @ e, (q - q[0]) @ np.cross(n, e)], 1)
        k -= k.min(0)
        uv[i, :len(k)] = k + [x, 0]
        if len(k) == 3:
            uv[i, 3] = uv[i, 2]
        x += k[:, 0].max() + .02
    return uv


def outward(part, centre=None):
    """Turn a part right side out: its faces should look away from its middle."""
    F = part.F
    q = F[:, 3] >= 0
    a, b, c = (part.P[F[:, i]] for i in range(3))
    n = np.cross(b - a, c - a)
    m = (a + b + c) / 3
    o = m.mean(0) if centre is None else np.asarray(centre)
    if (n * (m - o)).sum() < 0:
        part.F, part.uv = flip(F, part.uv)
    return part


def flip(F, uv=None):
    q = F[:, 3] >= 0
    G = F.copy()
    G[q], G[~q, :3] = F[q][:, ::-1], F[~q][:, 2::-1]
    if uv is None:
        return G
    u = uv.copy()
    u[q], u[~q, :3] = uv[q][:, ::-1], uv[~q][:, 2::-1]
    u[~q, 3] = u[~q, 2]
    return G, u


def unfold(part, seams=None, rounds=25):
    """Pattern places for a part that has none: each panel laid flat. seams: a panel name per face."""
    F = part.F
    q = np.where(F[:, 3:] >= 0, F[:, 3:], F[:, :1])
    G = np.hstack([F[:, :3], q])
    uv = np.zeros((len(F), 4, 2))
    seams = np.zeros(len(F), int) if seams is None else np.asarray(seams)
    for s in np.unique(seams):
        m = seams == s
        uv[m] = C.flatten(part.P, G[m], rounds)[G[m]]
    part.uv = uv
    return part


def save(path, parts, M, **extra):
    """For dress.py. M is the stance they hang in: the rest pose is worked out from it."""
    import flesh
    out = {f'x_{k}': v for k, v in extra.items()}
    out['names'] = np.array([p.name for p in parts])
    out['mats'] = np.array([p.mat for p in parts])
    out['angles'] = np.array([p.angle for p in parts], float)
    out['bones'] = np.array(flesh.BONES)
    for i, p in enumerate(parts):
        out[f'{i}_P'], out[f'{i}_F'], out[f'{i}_W'], out[f'{i}_uv'] = p.P, p.F, p.W, p.uv
        out[f'{i}_R'] = flesh.move(p.P, p.W, M, back=True)
        if p.nor is not None:
            out[f'{i}_nor'] = p.nor
        if p.fine is not None:
            out[f'{i}_fp'], out[f'{i}_fn'], out[f'{i}_fc'] = p.fine
        for k, v in p.lines.items():
            for j, q in enumerate(v):
                out[f'{i}_l_{k}_{j}'] = q
    np.savez_compressed(path, **out)


def snug(P, field, gap=.004, rounds=14, hold=(0, -1), smooth=.35):
    """Let a line of points settle on whatever is beneath it, as a strap does under a little pull."""
    P = np.array(P, float)
    n = len(P)
    hold = {i % n for i in hold}
    for _ in range(rounds):
        Q = P.copy()
        for i in range(1, n - 1):
            if i not in hold:
                Q[i] += ((P[i - 1] + P[i + 1]) / 2 - P[i]) * smooth
        d, g = field(Q, True)
        far = np.clip(d - gap, -.05, .012)
        for i in range(n):
            if i not in hold:
                Q[i] -= g[i] * far[i]
        P = Q
    return P, field(P, True)[1]


def finer_line(P, n):
    """The same line in n even pieces, rounded."""
    from scipy.interpolate import PchipInterpolator
    P = np.asarray(P, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return PchipInterpolator(s, P)(np.linspace(0, s[-1], n + 1))


def bow(name, at, out, up, W, w=.020, thick=.004, loops=(.058, .052), ends=(.135, .110), mat='', drop=.35, field=None, gap=.014):
    """A bow: a knot, two loops that sag and two ends of different lengths. Gives a list of Parts.
    field: what the ends lie on, if they are long enough to meet something."""
    at, out, up = np.asarray(at, float), unit(out), unit(up)
    side = np.cross(up, out)
    W = np.asarray(W, float)
    parts = []
    g = lambda a, b, c: at + side * a + up * b + out * c
    for s, ln in ((1, loops[0]), (-1, loops[1])):
        q = [g(0, 0, .006), g(s * ln * .45, ln * .24, .013), g(s * ln * .92, ln * (.10 - drop * .3), .015), g(s * ln, -ln * (.10 + drop * .5), .012), g(s * ln * .60, -ln * (.12 + drop * .4), .008), g(0, -.003, .004)]
        q = finer_line(q, 7)
        nn = np.tile(out, (len(q), 1)) + up * np.linspace(.5, -.5, len(q))[:, None]
        parts.append(ribbon(name, q, nn, w, thick, np.tile(W, (len(q), 1)), mat))
    for s, ln in ((1, ends[0]), (-1, ends[1])):
        q = finer_line([g(0, 0, .004), g(s * .016, -ln * .3, .010), g(s * .034, -ln * .7, .009), g(s * .040, -ln, .010)], 4 if field is None else 6)
        nn = np.tile(out, (len(q), 1)) + side * s * .15
        if field is not None:
            q, nn = snug(q, field, gap, hold=(0,), smooth=.15)
        parts.append(ribbon(name, q, nn, w, thick, np.tile(W, (len(q), 1)), mat))
    P, F = block(.026, .024, .018, .72)
    P = at + P[:, :1] * side + P[:, 1:2] * up + P[:, 2:] * out
    parts.append(Part(name, P, F, np.tile(W, (len(P), 1)), flat_uv(P, F), mat, 60))
    return parts


def merge(name, parts):
    """Several parts under one name, their patterns laid side by side."""
    k, x, P, F, W, U = 0, 0.0, [], [], [], []
    for p in parts:
        P.append(p.P), W.append(p.W), F.append(np.where(p.F >= 0, p.F + k, -1))
        u = p.uv - p.uv.reshape(-1, 2).min(0)
        U.append(u + [x, 0])
        x += u[..., 0].max() + .03
        k += len(p.P)
    return Part(name, np.vstack(P), np.vstack(F), np.vstack(W), np.concatenate(U), parts[0].mat, parts[0].angle)
