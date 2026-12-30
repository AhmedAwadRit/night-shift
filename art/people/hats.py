"""Things worn on the head. Each is fitted to the skull, and presses the hair it sits on."""
import numpy as np

import flesh
from cloth import unit
from sew import Part, grid_uv, quads


def press(hair, sk, rise, high, room=.010, soft=9.0):
    """Hold hair down where a band goes round. rise(round) is the band's height in degrees, high is
    half its width in degrees. Hair further off stands as it did."""
    d = hair.P - sk.MID
    r = np.linalg.norm(d, axis=1)
    a, e = np.degrees(np.arctan2(d[:, 0], -d[:, 1])), np.degrees(np.arcsin(d[:, 2] / r))
    q, _ = sk.at(a, e, 0)
    base = np.linalg.norm(q - sk.MID, axis=1)
    off = np.abs(e - rise(a)) - high
    k = np.clip(off / soft, 0, 1)
    k = k * k * (3 - 2 * k)
    want = np.minimum(r, base + room)
    hair.P = sk.MID + d / r[:, None] * (want * (1 - k) + r * k)[:, None]
    return hair


def visor(sk, rise=lambda a: 21 - 10 * (1 - np.cos(np.radians(a))) / 2, high=.034, off=.016, thick=.006, brim=.080, wide=66, tilt=.02, dip=.020, n=28, name='visor'):
    """A band open at the top, and a brim. rise: degrees up at degrees round."""
    a = np.arange(n) * 360 / n
    P, N = sk.at(a, rise(a), off)
    for _ in range(3):
        P = P * .5 + (np.roll(P, 1, 0) + np.roll(P, -1, 0)) * .25
    out = unit((P - P.mean(0)) * [1, 1, 0])
    # it stands as the forehead does: leaning in a little towards the top
    lean = unit(np.array([0, 0, 1.0]) - out * .16)
    R = np.stack([P - lean * high / 2, P - lean * high / 2 + out * thick, P + lean * high / 2 + out * thick, P + lean * high / 2])
    ids = np.arange(4 * n).reshape(4, n)
    F = quads(ids[[2, 1, 0, 3, 2]], True)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]
    v = np.array([0, -high, -high - thick, -2 * high - thick, -2 * high - 2 * thick])
    U, V = np.meshgrid(L, v)
    W = np.zeros((4 * n, len(flesh.BONES)))
    W[:, flesh.INDEX['head']] = 1
    X = R.reshape(-1, 3)
    uv = grid_uv(U, V)
    if np.cross(X[F[0, 1]] - X[F[0, 0]], X[F[0, 2]] - X[F[0, 0]]) @ out[0] < 0:
        F, uv = F[:, ::-1], uv[:, ::-1]
    band = Part(name, X, F, W, uv, '', 40, {'edge': [np.vstack([R[1], R[1][:1]]), np.vstack([R[2], R[2][:1]])]})
    # the brim
    m = 14
    b = np.linspace(-wide, wide, m + 1)
    at = lambda q: np.stack([np.interp(b % 360, np.r_[a, 360], np.r_[q[:, i], q[:1, i]]) for i in range(3)], 1)
    I = at(R[1]) + [0, 0, .004]
    o = at(out)
    t = b / wide
    ext = brim * np.maximum(1 - np.abs(t) ** 2.4, 0) ** .62
    way = unit(o * [1, 1, 0] * .45 + np.array([0, -1.0, 0]))
    rows = []
    for k in (0, .55, 1.0):
        rows.append(I + way * (ext * k)[:, None] + np.outer(ext * k * tilt / brim * 4 - dip * np.abs(t) ** 2 * k - .006 * k * k, [0, 0, 1]))
    T = np.stack(rows[::-1])
    B = T - [0, 0, .006]
    g = np.arange(T.size // 3).reshape(T.shape[:2])
    k = T.size // 3
    ring = np.r_[g[0]]
    F = np.vstack([quads(g), quads(g)[:, ::-1] + k, np.stack([ring[:-1], ring[:-1] + k, ring[1:] + k, ring[1:]], 1)[:, ::-1]])
    X = np.vstack([T.reshape(-1, 3), B.reshape(-1, 3)])
    w = 2.6 * brim + .1
    pl = X[:, :2] * [1, 1]
    uvp = lambda f, s: pl[f] * [s, 1]
    q1, q2 = quads(g), quads(g)[:, ::-1] + k
    e = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T[0], axis=0), axis=1))]
    uv3 = np.stack([np.c_[e[:-1], 0 * e[:-1]], np.c_[e[:-1], 0 * e[:-1] - .006], np.c_[e[1:], 0 * e[1:] - .006], np.c_[e[1:], 0 * e[1:]]], 1)[:, ::-1]
    uv = np.concatenate([uvp(q1, 1), uvp(q2, -1) + [w * 1.2, 0], uv3 + [0, .3]])
    f = q1[m + m // 2]
    up = np.cross(X[f[1]] - X[f[0]], X[f[2]] - X[f[0]])[2]
    if up < 0:
        F, uv = F[:, ::-1], uv[:, ::-1]
    W = np.zeros((2 * k, len(flesh.BONES)))
    W[:, flesh.INDEX['head']] = 1
    return [band, Part('brim', X, F, W, uv, '', 40, {'edge': [T[0]], 'in': [T[-1]]})]
