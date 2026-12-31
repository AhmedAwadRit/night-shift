"""Cloth: a dress form to cut on, and a solver that lets what was cut hang. Plain numpy.

    form = C.Form(flesh.body('plain'))
    x = C.hang(points, quads, form, ...)      # gravity, the body underneath, cords and pins
    low = C.settle(x_fine, S)                 # the coarse sheet that comes nearest to the fine one

A garment is a sheet of quads. Everything here works on the bare sheet; thickness, linings
and trimmings are added afterwards (see sew.py)."""
import hashlib
import inspect
import json
import os
import pathlib
import shutil
import subprocess
import tempfile

import numpy as np
from scipy import sparse
from scipy.ndimage import distance_transform_edt, map_coordinates
from scipy.sparse.linalg import splu
from scipy.spatial import ConvexHull, cKDTree

import flesh

HERE = pathlib.Path(__file__).resolve().parent
KEPT = HERE.parents[1] / 'artifacts/people/hung'           # what has been worked out before


def unit(v, axis=-1):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=axis, keepdims=True) + 1e-12)


# ---------------------------------------------------------------- the dress form

class Field:
    """Signed distance to a skin, from a grid: quick enough to ask thousands of times."""

    def __init__(self, co, n, h=.012, pad=.15, near=.055, keep=True):
        self.lo, self.h, self.pad = co.min(0) - pad, h, pad
        s = np.ceil((co.max(0) + pad - self.lo) / h).astype(int) + 1
        kept = KEPT / ('field_' + hashlib.sha1(np.ascontiguousarray(np.hstack([co, n]).round(6)).tobytes() + repr((h, pad, near)).encode()).hexdigest()[:16] + '.npy')
        if keep and kept.exists():
            self.v = np.load(kept)
        else:
            g = np.stack(np.meshgrid(*[np.arange(k) for k in s], indexing='ij'), -1).reshape(-1, 3) * h + self.lo
            # the nearest cell with skin in it for all of them, and the very nearest point only close by
            who = np.full(s, -1)
            k = np.round((co - self.lo) / h).astype(int)
            who[k[:, 0], k[:, 1], k[:, 2]] = np.arange(len(co))
            d, at = distance_transform_edt(who < 0, sampling=h, return_indices=True)
            i, d = who[at[0], at[1], at[2]].ravel(), d.ravel()
            c = np.nonzero(d < near)[0]
            i[c] = cKDTree(co).query(g[c])[1]
            r = g - co[i]
            d = np.sqrt((r * r).sum(1))
            flat = (r * n[i]).sum(1)
            self.v = np.where(d < .02, flat, np.sign(flat) * d).reshape(s).astype('f4')
            if keep:
                KEPT.mkdir(parents=True, exist_ok=True)
                np.save(kept, self.v)
        self.g = np.gradient(self.v, np.float32(h))

    def __call__(self, p, slope=False):
        q = ((np.asarray(p) - self.lo) / self.h).T
        d = map_coordinates(self.v, q, order=1, mode='nearest')
        if not slope:
            return d
        return d, unit(np.stack([map_coordinates(g, q, order=1, mode='nearest') for g in self.g], 1))


def weigh(form, P, F, rounds=6, near=.03, loose=()):
    """How much each bone carries each point of a garment: what the skin under it does, spread
    out so that cloth bends more softly than flesh. Fingers count as the hand."""
    d, i = cKDTree(form.co).query(P, k=24)
    k = np.exp(-((d - d[:, :1]) / near) ** 2)
    k /= k.sum(1, keepdims=True)
    W = np.einsum('ik,ikb->ib', k, form.w[i])
    for s in 'lr':
        f = [j for j, n in enumerate(flesh.BONES) if n.endswith('_' + s) and n[:5] in ('thumb', 'index', 'middl', 'ring_', 'pinky')]
        W[:, flesh.INDEX['hand_' + s]] += W[:, f].sum(1)
        W[:, f] = 0
    e, _ = edges(F)
    n = len(P)
    A = sparse.csr_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n))
    A = sparse.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    for _ in range(rounds):
        W = W * .5 + (A @ W) * .5
    return W / W.sum(1, keepdims=True)


def skirt(W, P, waist=.86, full=.68, front=.97, back=.62, width=.045, knee=0.0, only=None):
    """Below the hips a coat is one piece, but each leg carries the part in front of it. front, back:
    how closely the cloth goes along with the thigh there: in front the leg pushes it, behind it
    mostly hangs. width: how far from the middle one leg gives way to the other. knee: how much of
    the shin's turning a long coat takes on below the knee."""
    m = P[:, 2] < waist
    if only is not None:
        m &= only
    I = flesh.INDEX
    x, y, z = P[m].T
    legs = [I[n + s] for n in ('thigh', 'calf', 'foot', 'ball') for s in ('_l', '_r')]
    k = np.clip((waist - z) / (waist - full), 0, 1)
    k = k * k * (3 - 2 * k)
    f = np.clip(.5 - (y + .005) / .16, 0, 1)                         # 1 in front, 0 behind
    k = np.maximum(k, W[m][:, legs].sum(1) * f) * (back + (front - back) * f)
    g = width * (1 + 1.2 * (1 - f))
    l = np.clip(.5 + x / (2 * g), 0, 1)
    l = l * l * (3 - 2 * l)
    V = np.zeros((m.sum(), W.shape[1]))
    V[:, I['pelvis']] = 1 - k
    c = knee * np.clip((flesh.KNEE[2] + .03 - z) / .10, 0, 1)
    V[:, I['thigh_l']], V[:, I['thigh_r']] = k * l * (1 - c), k * (1 - l) * (1 - c)
    V[:, I['calf_l']], V[:, I['calf_r']] = k * l * c, k * (1 - l) * c
    t = np.clip((waist - z) / .06, 0, 1)[:, None]
    W = W.copy()
    W[m] = W[m] * (1 - t) + V * t
    return W


def tails(W, P, waist=.90, half=.045, ramp=.16, back=.85, knee=.35, only=None):
    """The skirts of a coat: each half goes with the leg on its own side, with a bridge as narrow as `half`
    between them. Softer mixtures hang better and let a knee through (ride.pokes counts). back: how much
    of the thigh's swing the cloth behind it takes. knee: how much of the shin's turning the front of a long coat takes."""
    m = P[:, 2] < waist
    if only is not None:
        m &= only
    J = flesh.INDEX
    x, y, z = P[m].T
    k = np.clip((waist - z) / ramp, 0, 1)
    k = k * k * (3 - 2 * k)
    l = np.clip(.5 + x / (2 * half), 0, 1)
    l = l * l * (3 - 2 * l)
    behind = np.clip((y + .01) / .06, 0, 1)
    k = k * (1 - (1 - back) * behind)
    c = np.clip((flesh.KNEE[2] + .05 - z) / .10, 0, 1) * np.maximum(behind, knee)
    V = np.zeros((m.sum(), W.shape[1]))
    V[:, J['pelvis']] = 1 - k
    V[:, J['thigh_l']], V[:, J['thigh_r']] = k * l * (1 - c), k * (1 - l) * (1 - c)
    V[:, J['calf_l']], V[:, J['calf_r']] = k * l * c, k * (1 - l) * c
    t = np.clip((waist - z) / .06, 0, 1)[:, None]
    W = W.copy()
    W[m] = W[m] * (1 - t) + V * t
    return W


def follow(W, P, over_P, over_W, low, high):
    """What is under a coat moves with the coat, so it can never come through. Below `low` a point
    keeps its own weights, above `high` it has those of the cloth over it."""
    d, i = cKDTree(over_P).query(P, k=4)
    k = 1 / (d + .004)
    V = np.einsum('ik,ikb->ib', k / k.sum(1, keepdims=True), over_W[i])
    t = np.clip((P[:, 2] - low) / (high - low), 0, 1)[:, None]
    t = t * t * (3 - 2 * t)
    return W * (1 - t) + V * t


ARMS = [i for i, n in enumerate(flesh.BONES) if n[:-2] in ('upperarm', 'lowerarm', 'hand') or n[:5] in ('thumb', 'index', 'middl', 'ring_', 'pinky')]
HEAD = [flesh.INDEX['head'], flesh.INDEX['neck_01']]


def lump_points(lumps, n=400):
    """Points on the outside of padding: each lump is (middle, half sizes)."""
    i = np.arange(n) + .5
    t, a = np.arccos(1 - 2 * i / n), np.pi * (1 + 5 ** .5) * i
    u = np.stack([np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.cos(t)], 1)
    return np.vstack([np.asarray(c) + u * r for c, r in lumps]) if lumps else np.zeros((0, 3))


def dense(P, F, gap=.007):
    """Points all over some faces, close together, with the way each faces."""
    F = np.where(F >= 0, F, F[:, :1])
    a, b, c, d = (P[F[:, i]] for i in range(4))
    n = unit(np.cross(c - a, d - b))
    m = np.maximum(np.linalg.norm(b - a, axis=1), np.linalg.norm(c - d, axis=1)), np.maximum(np.linalg.norm(c - b, axis=1), np.linalg.norm(d - a, axis=1))
    out, nor = [], []
    k = np.clip(np.ceil(np.maximum(*m) / gap), 1, 8).astype(int)
    for q in np.unique(k):
        i = np.nonzero(k == q)[0]
        t = (np.arange(q) + .5) / q
        u, v = (g.ravel()[None, :, None] for g in np.meshgrid(t, t))
        p = (1 - u) * (1 - v) * a[i, None] + u * (1 - v) * b[i, None] + u * v * c[i, None] + (1 - u) * v * d[i, None]
        out.append(p.reshape(-1, 3)), nor.append(np.repeat(n[i], q * q, 0))
    return np.vstack(out), np.vstack(nor)


class Form:
    """A body as a tailor sees it. lumps: padding and things folded away under the clothes.
    over: (points, faces) of what is already on: shoes, trousers. barefoot=False leaves the feet
    out, for when shoes take their place."""

    def __init__(self, body, lumps=(), over=(), barefoot=True):
        self.body, self.lumps = body, lumps
        f = body.quad
        mid = np.where(f[:, 3:] >= 0, 0, 0)[:, 0] + body.co[f[:, :3]].sum(1).T
        cnt = 3 + (f[:, 3] >= 0)
        mid = ((mid + np.where(f[:, 3] >= 0, body.co[np.maximum(f[:, 3], 0)].T, 0)) / cnt).T
        fn = unit(np.cross(body.co[f[:, 1]] - body.co[f[:, 0]], body.co[f[:, 2]] - body.co[f[:, 0]]))
        fw = body.w[f[:, 0]]
        self.co, self.n, self.w = np.vstack([body.co, mid]), np.vstack([body.n, fn]), np.vstack([body.w, fw])
        feet = [i for i, b in enumerate(flesh.BONES) if b[:-2] in ('foot', 'ball')]
        on = np.ones(len(self.co), bool) if barefoot else self.w[:, feet].sum(1) < .3
        P, N = [self.co[on]], [self.n[on]]
        for p, q in over:
            p, n = dense(p, q)
            P.append(p), N.append(n)
        self.skin = Field(np.vstack(P), np.vstack(N))
        t = (self.w[:, ARMS].sum(1) < .5) & (self.w[:, HEAD[0]] < .5)
        self.trunk_co, self.trunk_n = self.co[t], self.n[t]
        for c, r in lumps:
            g = np.stack(np.meshgrid(*[self.skin.lo[k] + self.skin.h * np.arange(self.skin.v.shape[k]) for k in range(3)], indexing='ij'), -1) - np.asarray(c)
            k0, k1 = np.linalg.norm(g / r, axis=-1), np.linalg.norm(g / np.square(r), axis=-1)
            d = k0 * (k0 - 1) / np.maximum(k1, 1e-9)
            h = np.clip(.5 + .5 * (d - self.skin.v) / .03, 0, 1)
            self.skin.v = d * (1 - h) + self.skin.v * h - .03 * h * (1 - h)
        if lumps:
            self.skin.g = np.gradient(self.skin.v, self.skin.h)
            self.trunk_co = np.vstack([self.trunk_co, lump_points(lumps)])
        self._sections()

    def _sections(self, dz=.01):
        """How far out the trunk reaches at each height, in each direction: legs count as one, hollows are bridged."""
        self.zs = np.arange(.10, 1.16, dz)
        self.th = np.linspace(0, 2 * np.pi, 72, endpoint=False)
        D = np.stack([np.sin(self.th), -np.cos(self.th)], 1)      # 0 is the front, a quarter turn is the figure's left
        self.mid, self.r = np.zeros(len(self.zs)), np.zeros((len(self.zs), 72))
        for i, z in enumerate(self.zs):
            q = self.trunk_co[np.abs(self.trunk_co[:, 2] - z) < .012][:, :2]
            c = np.array([0, (q[:, 1].min() + q[:, 1].max()) / 2])
            self.mid[i] = c[1]
            e = ConvexHull(q - c).equations
            k = D @ e[:, :2].T
            self.r[i] = np.where(k > 1e-6, -e[:, 2] / np.maximum(k, 1e-6), 9).min(1)

    def reach(self, z, th):
        """Distance from the middle line to the outside of the trunk."""
        z, th = np.broadcast_arrays(np.asarray(z, float), np.asarray(th, float) % (2 * np.pi))
        i = np.clip((z - self.zs[0]) / (self.zs[1] - self.zs[0]), 0, len(self.zs) - 1.001)
        r = np.hstack([self.r, self.r[:, :1]])
        return map_coordinates(r, [i.ravel(), (th / (2 * np.pi) * 72).ravel()], order=1, mode='nearest').reshape(z.shape)

    def axis(self, z):
        return np.interp(z, self.zs, self.mid)

    def out(self, start, way, ease, field=None, far=.30):
        """From inside the body, straight out to where the skin is `ease` away."""
        f = field or self.skin
        way = np.asarray(way, float)
        start = np.asarray(start, float)
        d = unit(np.broadcast_to(way, np.broadcast_shapes(way.shape, start.shape)))
        s0 = np.broadcast_to(start, d.shape)
        t = np.linspace(0, far, 90)
        p = s0[:, None] + d[:, None] * t[None, :, None]
        v = f(p.reshape(-1, 3)).reshape(len(d), -1) - np.broadcast_to(ease, len(d))[:, None]
        # the last way out, so that a crease or an armpit is stepped over
        inside = v < 0
        i = np.where(inside.any(1), v.shape[1] - 1 - np.argmax(inside[:, ::-1], 1), 0)
        i = np.minimum(i, v.shape[1] - 2)
        k = np.arange(len(d))
        a, b = v[k, i], v[k, i + 1]
        s = t[i] + (t[i + 1] - t[i]) * np.clip(-a / np.where(np.abs(b - a) < 1e-9, 1, b - a), 0, 1)
        return s0 + d * s[:, None]


# ---------------------------------------------------------------- sheets of quads

def edges(F):
    """Every edge once, and the faces either side (-1 for none)."""
    a, b, f = [], [], []
    for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):
        k = np.where(F[:, j] >= 0, F[:, j], F[:, 0])
        ok = (F[:, i] >= 0) & (k != F[:, i])
        a.append(F[ok, i]), b.append(k[ok]), f.append(np.nonzero(ok)[0])
    a, b, f = (np.concatenate(v) for v in (a, b, f))
    e = np.stack([np.minimum(a, b), np.maximum(a, b)], 1)
    u, inv = np.unique(e, axis=0, return_inverse=True)
    inv = inv.ravel()
    side = np.full((len(u), 2), -1)
    o = np.argsort(inv, kind='stable')
    first = np.r_[True, inv[o][1:] != inv[o][:-1]]
    side[inv[o][first], 0] = f[o][first]
    side[inv[o][~first], 1] = f[o][~first]
    return u, side


def split(F, n, corners=None):
    """Cut every quad in four. Returns faces, the matrix that carries point values over, and the
    per-corner values (m x 4 x k) carried over too."""
    e, _ = edges(F)
    m = len(F)
    key = {(int(a), int(b)): n + i for i, (a, b) in enumerate(e)}
    g = lambda a, b: np.array([key[(min(x, y), max(x, y))] for x, y in zip(a.tolist(), b.tolist())])
    A, B, Cc, D = F.T
    ab, bc, cd, da = g(A, B), g(B, Cc), g(Cc, D), g(D, A)
    mid = n + len(e) + np.arange(m)
    out = np.stack([np.stack([A, ab, mid, da], 1), np.stack([ab, B, bc, mid], 1), np.stack([mid, bc, Cc, cd], 1), np.stack([da, mid, cd, D], 1)], 1).reshape(-1, 4)
    r = np.r_[np.arange(n), np.repeat(n + np.arange(len(e)), 2), np.repeat(mid, 4)]
    c = np.r_[np.arange(n), e.ravel(), F.ravel()]
    v = np.r_[np.ones(n), np.full(2 * len(e), .5), np.full(4 * m, .25)]
    S = sparse.csr_matrix((v, (r, c)), shape=(n + len(e) + m, n))
    if corners is None:
        return out, S
    a, b, c_, d = (corners[:, i] for i in range(4))
    h = lambda x, y: (x + y) / 2
    o = (a + b + c_ + d) / 4
    k = np.stack([np.stack([a, h(a, b), o, h(d, a)], 1), np.stack([h(a, b), b, h(b, c_), o], 1), np.stack([o, h(b, c_), c_, h(c_, d)], 1), np.stack([h(d, a), o, h(c_, d), d], 1)], 1)
    return out, S, k.reshape(-1, *corners.shape[1:])


def point_normals(P, F):
    a, b, c, d = (P[F[:, i]] for i in range(4))
    n = np.cross(c - a, d - b)
    out = np.stack([np.bincount(F.ravel(), np.repeat(n[:, k], 4), len(P)) for k in range(3)], 1)
    return unit(out)


def creases(P, F, rounds=2):
    """How sharply the sheet turns at each point, about -1 in a fold's valley to 1 on its ridge."""
    e, _ = edges(F)
    n = len(P)
    A = sparse.csr_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n))
    A = sparse.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    h = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1).mean()
    c = -((A @ P - P) * point_normals(P, F)).sum(1) / h
    for _ in range(rounds):
        c = c * .4 + (A @ c) * .6
    return np.clip(c * 6, -1, 1)


# ---------------------------------------------------------------- hanging

def _colours(c, n):
    """Constraints in batches that share no point, so each batch can be solved at once."""
    used, out = [0] * n, np.zeros(len(c), int)
    for i, q in enumerate(c.tolist()):
        m = 0
        for p in q:
            m |= used[p]
        k = 0
        while m >> k & 1:
            k += 1
        out[i] = k
        for p in q:
            used[p] |= 1 << k
    return [np.nonzero(out == k)[0] for k in range(out.max() + 1)]


def threads(P, F, grow=None):
    """What holds the cloth together: along the weave, across it, and against folding.
    grow: per face (across, along), how much bigger the cloth is than where it was laid."""
    n = len(P)
    e, side = edges(F)
    L = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1)
    if grow is not None:
        # corners of a quad run: 0-1 down, 1-2 across, 2-3 up, 3-0 across
        k = np.zeros(len(e))
        c = np.zeros(len(e))
        idx = {(int(a), int(b)): i for i, (a, b) in enumerate(e)}
        for i, j, w in ((0, 1, 1), (1, 2, 0), (2, 3, 1), (3, 0, 0)):
            m = np.array([idx[(min(x, y), max(x, y))] for x, y in zip(F[:, i].tolist(), F[:, j].tolist())])
            np.add.at(k, m, grow[:, w])
            np.add.at(c, m, 1)
        L = L * k / np.maximum(c, 1)
    look = {(int(a), int(b)): i for i, (a, b) in enumerate(e)}
    ln = lambda a, b: L[look[(min(a, b), max(a, b))]]
    diag, dl = [], []
    for f in F.tolist():
        a, b, c, d = f
        w1, w2 = (ln(a, b) + ln(c, d)) / 2, (ln(b, c) + ln(d, a)) / 2
        q = (w1 * w1 + w2 * w2) ** .5
        s1, s2 = np.linalg.norm(P[a] - P[c]), np.linalg.norm(P[b] - P[d])
        k = q / max(((s1 * s1 + s2 * s2) / 2) ** .5, 1e-9)
        diag += [(a, c), (b, d)]
        dl += [s1 * k, s2 * k]
    tri = []
    for (a, b), (f, g) in zip(e.tolist(), side.tolist()):
        if g < 0:
            continue
        for p, q in ((a, b), (b, a)):
            ends = []
            for h in (f, g):
                r = F[h].tolist()
                i = r.index(p)
                x, y = r[(i + 1) % 4], r[(i - 1) % 4]
                ends.append(y if x == q else x)
            if ends[0] != ends[1]:
                tri.append((min(ends), max(ends), p, ln(p, min(ends)), ln(p, max(ends))))
    tri = np.array(tri)
    bend, first = np.unique(tri[:, :2].astype(int), axis=0, return_index=True)
    # Cloth lies flat but keeps the curve it was cut with: a neckline stays round, a tube unrolls.
    p, l1, l2 = tri[first, 2].astype(int), tri[first, 3], tri[first, 4]
    nn = point_normals(P, F)[p]
    u, v = P[p] - P[bend[:, 0]], P[bend[:, 1]] - P[p]
    u, v = unit(u - nn * (u * nn).sum(1, keepdims=True)), unit(v - nn * (v * nn).sum(1, keepdims=True))
    bl = np.sqrt(np.maximum(l1 ** 2 + l2 ** 2 + 2 * l1 * l2 * np.clip((u * v).sum(1), -1, 1), 1e-10))
    return (e, L), (np.array(diag), np.array(dl)), (bend, bl)


def hang(P, F, form, start=None, grow=None, gap=.008, steps=140, iters=12, dt=.016, g=9.0, stiff=.35, squash=.5, shear=.35, damp=.97, rub=.5,
         pin=None, cords=(), seed=1, noise=.0015, field=None, wind=None, holds=(), floor=None):
    """Let the sheet fall on the form. P is the pattern: how long every thread is. start: where the
    sheet begins, if not there.
    gap: how far it stays off the skin (number or per point). stiff: against folding. squash: against
    being pushed together. pin: (weight 0..1 per point, where). cords: (points round, farthest each may be from the
    middle, axes) gather a loop evenly, as a cord in a tunnel does. holds: (points, where, how firmly) keep the middle of some points in place but leave
    their shape alone, as a wrist holds a cuff. rub: how much it sticks to what it lies on. wind: a steady push (n x 3)."""
    n = len(P)
    rng = np.random.default_rng(seed)
    x = (P if start is None else start) + unit(rng.normal(size=P.shape)) * noise
    v = np.zeros_like(x)
    sets = []
    (e, L), (d, dl), (b, bl) = threads(P, F, grow)
    for c, l, kind in ((e, L, 0), (d, dl, 1), (b, bl, 2)):
        for q in _colours(c, n):
            sets.append((c[q, 0], c[q, 1], l[q], kind))
    f = field or form.skin
    gap = np.broadcast_to(np.asarray(gap, float), n)
    if NODE:
        return _hang_fast(x, sets, f, gap, pin, wind, cords, holds, dict(steps=steps, iters=iters, dt=dt, g=g, stiff=stiff, squash=squash, shear=shear, damp=damp, rub=rub, floor=floor))
    if pin is not None:
        pw, pp = pin
        pw = np.asarray(pw, float)[:, None]
    for s in range(steps):
        v[:, 2] -= g * dt
        if wind is not None:
            v += wind * dt
        y = x + v * dt
        for it in range(iters):
            for i, j, l, kind in sets:
                r = y[i] - y[j]
                ln = np.sqrt((r * r).sum(1)) + 1e-9
                c = (ln - l) / ln
                if kind == 0:
                    k = np.where(c > 0, .5, .5 * squash)
                elif kind == 1:
                    k = .5 * shear
                else:
                    k = np.where(c < 0, .5 * stiff, .15)
                r *= (k * c)[:, None]
                y[i] -= r
                y[j] += r
            for loop, limit, axes in cords:
                q = y[loop]
                d = (q - q.mean(0)) * axes
                r = np.sqrt((d * d).sum(1)) + 1e-9
                y[loop] = q - d * (np.maximum(1 - limit / r, 0) * .5)[:, None]
            for ids, c, k in holds:
                y[ids] += (c - y[ids].mean(0)) * k
            if pin is not None:
                y += (pp - y) * pw
            if it % 3 == 2 or it == iters - 1:
                dd, nn = f(y, True)
                push = np.maximum(gap - dd, 0)
                hit = push > 0
                y[hit] += nn[hit] * push[hit, None]
                if floor is not None:
                    y[:, 2] = np.maximum(y[:, 2], floor)
        w = (y - x) / dt
        dd, nn = f(y, True)
        on = dd < gap + .002
        t = w[on] - nn[on] * (w[on] * nn[on]).sum(1, keepdims=True)
        w[on] -= t * rub
        v = w * damp
        x = y
    return x


NODE = None if os.environ.get('NO_NODE') else shutil.which('node')


def _hang_fast(x, sets, f, gap, pin, wind, cords, holds, o):
    """The same, walked by hang.mjs: seconds, not minutes. NO_NODE=1 does without."""
    kind = np.concatenate([np.full(len(q[0]), q[3]) for q in sets]).astype('<i4')
    i, j, l = (np.concatenate([q[k] for q in sets]) for k in range(3))
    f8 = lambda a: np.ascontiguousarray(a, '<f8').tobytes()
    i4 = lambda a: np.ascontiguousarray(a, '<i4').tobytes()
    n = len(x)
    out = [f8(x), f8(gap), i4(i), i4(j), f8(l), i4(kind)]
    if pin is not None:
        out += [f8(pin[0]), f8(np.broadcast_to(pin[1], (n, 3)))]
    if wind is not None:
        out.append(f8(np.broadcast_to(wind, (n, 3))))
    head = dict(o, n=n, m=len(i), pin=pin is not None, wind=wind is not None, cords=[], holds=[], shape=list(f.v.shape), lo=list(map(float, f.lo)), h=float(f.h))
    for ids, r, ax in cords:
        ids = np.asarray(ids)
        head['cords'].append([len(ids), *(float(a) for a in np.broadcast_to(ax, 3))])
        out += [i4(ids), f8(np.broadcast_to(r, len(ids)))]
    for ids, c, k in holds:
        ids = np.asarray(ids)
        head['holds'].append([len(ids), *(float(a) for a in c), float(k)])
        out.append(i4(ids))
    out.append(np.ascontiguousarray(f.v, '<f4').tobytes())
    with tempfile.TemporaryDirectory(prefix='hang') as d:
        a, b = os.path.join(d, 'in'), os.path.join(d, 'out')
        with open(a, 'wb') as h:
            h.write(json.dumps(head).encode() + b'\n' + b''.join(out))
        subprocess.run([NODE, str(HERE / 'hang.mjs'), a, b], check=True)
        return np.frombuffer(pathlib.Path(b).read_bytes(), '<f8').reshape(-1, 3).copy()


def settle(fine, S, keep=.02, calm=0.0, F=None):
    """The coarse sheet whose smooth reading lies nearest the fine one. calm: how much it would
    rather have a few broad folds than many small ones (needs the coarse faces F)."""
    n = S.shape[1]
    A = S.T @ S + sparse.identity(n) * keep
    if calm:
        e, side = edges(F)
        B = sparse.csr_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n))
        inner = np.ones(n)
        inner[e[side[:, 1] < 0].ravel()] = 0
        L = sparse.diags(inner) @ (sparse.identity(n) - sparse.diags(1 / np.maximum(np.asarray(B.sum(1)).ravel(), 1)) @ B)
        A = A + L.T @ L * calm
    start = fine[:n]
    return splu(A.tocsc()).solve(np.asarray(S.T @ fine + start * keep))


def flatten(P, F, rounds=30):
    """Lay a panel flat with as little stretching as can be, in metres. Returns a place per point."""
    t = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]], F[:, [1, 2, 3]], F[:, [1, 3, 0]]])
    use = np.unique(t)
    new = np.full(len(P), -1)
    new[use] = np.arange(len(use))
    t, n = new[t], len(use)
    Q = P[use]
    a, b, c = (Q[t[:, i]] for i in range(3))
    ex = unit(b - a)
    nn = unit(np.cross(b - a, c - a))
    ey = np.cross(nn, ex)
    X = np.stack([np.zeros((len(t), 2)), np.stack([((b - a) * ex).sum(1), np.zeros(len(t))], 1), np.stack([((c - a) * ex).sum(1), ((c - a) * ey).sum(1)], 1)], 1)
    cot = np.zeros((len(t), 3))
    for i in range(3):
        u, w = X[:, (i + 1) % 3] - X[:, i], X[:, (i + 2) % 3] - X[:, i]
        cot[:, i] = np.clip((u * w).sum(1) / np.maximum(np.abs(u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]), 1e-12), .02, 20)
    I, J, V = [], [], []
    for i in range(3):
        j, k = t[:, (i + 1) % 3], t[:, (i + 2) % 3]
        I += [j, k]
        J += [k, j]
        V += [cot[:, i], cot[:, i]]
    I, J, V = np.concatenate(I), np.concatenate(J), np.concatenate(V)
    W = sparse.csr_matrix((V, (I, J)), shape=(n, n))
    Lp = sparse.diags(np.asarray(W.sum(1)).ravel()) - W + sparse.identity(n) * 1e-7
    lu = splu(Lp.tocsc())
    # start from the best flat view of it
    q = Q - Q.mean(0)
    m = unit(nn.sum(0) if np.linalg.norm(nn.sum(0)) > .2 * len(nn) else np.linalg.svd(q, full_matrices=False)[2][2])
    up = unit(np.array([0, 0, 1.0]) - m * m[2]) if abs(m[2]) < .9 else unit(np.array([0, 1.0, 0]) - m * m[1])
    right = np.cross(up, m)
    U = np.stack([q @ right, q @ up], 1)
    for _ in range(rounds):
        J2 = np.zeros((len(t), 2, 2))
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            du, dx = U[t[:, k]] - U[t[:, j]], X[:, k] - X[:, j]
            J2 += cot[:, i, None, None] * du[:, :, None] * dx[:, None, :]
        u, _, vt = np.linalg.svd(J2)
        det = np.linalg.det(u @ vt)
        u[:, :, 1] *= np.sign(det)[:, None]
        R = u @ vt
        rhs = np.zeros((n, 2))
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            q2 = cot[:, i, None] * np.einsum('tij,tj->ti', R, X[:, k] - X[:, j])
            np.add.at(rhs, t[:, k], q2)
            np.add.at(rhs, t[:, j], -q2)
        U = lu.solve(rhs)
    out = np.zeros((len(P), 2))
    out[use] = U
    return out


def clear(P, F, field, gap=.005, rounds=12, hold=None):
    """Push a coarse sheet off what is under it, looking at the middles of its faces and edges too."""
    P = P.copy()
    t = np.array([0, .25, .5, .75, 1])
    u, v = (g.ravel() for g in np.meshgrid(t, t))
    w = np.stack([(1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v])           # corners x samples
    for _ in range(rounds):
        q = np.einsum('ks,mkj->msj', w, P[F])
        d, n = field(q.reshape(-1, 3), True)
        short = np.maximum(gap - d, 0).reshape(q.shape[:2])
        if short.max() < 1e-4:
            break
        n = n.reshape(q.shape)
        push, tot = np.zeros_like(P), np.zeros(len(P))
        for k in range(4):
            z = short * w[k]
            np.add.at(push, F[:, k], np.einsum('ms,msj->mj', z, n))
            np.add.at(tot, F[:, k], (w[k] * (short > 0)).sum(1))
        m = push / np.maximum(tot, 1)[:, None] * 1.5
        if hold is not None:
            m[hold] = 0
        P += m
    return P


def unspike(P, F, limit=.36, rounds=5, hold=None):
    """A point that stands out of its own surroundings like a thorn is laid back down."""
    e, side = edges(F)
    n = len(P)
    B = sparse.csr_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n))
    deg = np.maximum(np.asarray(B.sum(1)).ravel(), 1)
    inner = np.ones(n, bool)
    inner[e[side[:, 1] < 0].ravel()] = False
    if hold is not None:
        inner[hold] = False
    P = P.copy()
    for _ in range(rounds):
        L = np.zeros(n)
        ln = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1)
        np.add.at(L, e[:, 0], ln)
        np.add.at(L, e[:, 1], ln)
        m = B @ P / deg[:, None]
        bad = inner & (np.linalg.norm(P - m, axis=1) > limit * L / deg)
        P[bad] = m[bad] * .75 + P[bad] * .25
    return P


class Hung:
    """A garment after it has fallen: P the coarse sheet, N the way it faces, fine for the painter."""




def drape(sheet, form, M, W, pin, cords=(), gap=.010, stiff=.7, squash=.5, rub=.5, floor=None, grow=None, steps=(150, 70), near=.004, start=None, seed=1, keep=None, calm=1.5):
    """The whole of it: into the stance, fall, fall again twice as fine, and back to a coarse sheet
    that fits over what is beneath. pin: weight per point (0..1). cords: (points round, how much of
    their own radius they may keep, axes). The same cloth on the same form is not hung twice."""
    P1 = flesh.move(sheet.P, W, M) if start is None else start
    grow = np.ones((len(sheet.F), 2)) if grow is None else grow
    g = np.broadcast_to(np.asarray(gap, float), len(sheet.P))
    key = hashlib.sha1()
    for v in (sheet.P, sheet.F, P1, grow, g, pin, form.skin.v, *[np.r_[np.asarray(i, float), k, np.asarray(ax, float)] for i, k, ax in cords], np.array([stiff, squash, rub, floor or 0, *steps, seed], float)):
        key.update(np.ascontiguousarray(np.asarray(v, float).round(6)).tobytes())
    key.update((inspect.getsource(hang) + inspect.getsource(threads)).encode())
    kept = KEPT / (key.hexdigest()[:16] + '.npy')
    F1, S = split(sheet.F, len(sheet.P))
    if kept.exists():
        y = np.load(kept)
    else:
        rad = lambda P, i, ax: np.linalg.norm((P[i] - P[i].mean(0)) * ax, axis=1)
        kw = dict(stiff=stiff, squash=squash, rub=rub, floor=floor)
        x = hang(sheet.P, sheet.F, form, start=P1, grow=grow, gap=g, steps=steps[0], iters=12, pin=(pin, P1), seed=seed,
                 cords=[(i, rad(P1, i, ax) * k, np.asarray(ax)) for i, k, ax in cords], **kw)
        Q1 = S @ P1

        def finer(i):
            on = np.zeros(len(sheet.P))
            on[i] = 1
            return np.nonzero(S @ on > .99)[0]
        fp = S @ pin
        y = hang(S @ sheet.P, F1, form, start=S @ x, grow=np.repeat(grow, 4, 0), gap=S @ g, steps=steps[1], iters=10, noise=.0006, pin=(np.where(fp > .3, fp, 0), Q1), seed=seed,
                 cords=[(j, rad(Q1, j, ax) * k, np.asarray(ax)) for j, k, ax in ((finer(i), k, ax) for i, k, ax in cords)], **kw)
        kept.parent.mkdir(parents=True, exist_ok=True)
        np.save(kept, y)
    h = Hung()
    h.P = clear(unspike(settle(y, S, calm=calm, F=sheet.F), sheet.F, hold=keep), sheet.F, form.skin, near, hold=keep)
    h.N = point_normals(h.P, sheet.F)
    h.fine = (y, point_normals(y, F1), creases(y, F1, 3))
    h.W, h.F = W, sheet.F
    return h


def press(P, Q, N, gap=.006, slope=.55, near=.012, reach=.05):
    """What is under a bib, a strap or a tie gives way to it: P ends up behind the points Q (outward N),
    less and less so beyond their edge, where it swells out again. near: how far apart the Q lie."""
    d, i = cKDTree(Q).query(P, k=4)
    k = 1 / (d + 1e-4) ** 2
    k /= k.sum(1, keepdims=True)
    q, n = np.einsum('ik,ikj->ij', k, Q[i]), unit(np.einsum('ik,ikj->ij', k, N[i]))
    s = ((P - q) * n).sum(1)
    r = P - Q[i[:, 0]]
    side = np.linalg.norm(r - (r * n).sum(1, keepdims=True) * n, axis=1)
    by = np.minimum(-gap + slope * np.maximum(side - near, 0) - s, 0)
    return P + n * np.where((side < reach) & (np.abs(s) < .09), by, 0)[:, None]


def tuck_in(parts, P, W, hems, over=.028):
    """The top of a shoe is inside a trouser leg and moves with it, or it comes through the cloth when the
    foot bends. P, W: the trousers. hems: the points of their lower edges."""
    tree = cKDTree(hems[:, :2])
    for p in parts:
        _, i = tree.query(p.P[:, :2], k=3)
        k = np.clip((p.P[:, 2] - hems[i, 2].mean(1)) / over, 0, 1)
        k = (k * k * (3 - 2 * k))[:, None]
        if k.any():
            p.W = p.W * (1 - k) + borrow(p.P, P, W) * k


def borrow(P, over_P, over_W, near=4):
    """The weights of the cloth something lies on."""
    d, i = cKDTree(over_P).query(P, k=near)
    k = 1 / (d + .004)
    return np.einsum('ik,ikb->ib', k / k.sum(1, keepdims=True), over_W[i])
