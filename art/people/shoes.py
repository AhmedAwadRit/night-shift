"""Shoes. An outline on the floor, a sole up from it, and an upper drawn in from the outline to
the ankle. Left foot; pair() makes the other.

    parts = shoes.pair(shoes.shoe(...))"""
import numpy as np

import flesh
import sew
from cloth import unit
from sew import Part, quads

ALONG = [0, .05, .19, .40, .62, .80, .94, 1.0]
OUTER = [0, .031, .044, .045, .053, .053, .032, 0]
INNER = [0, .030, .041, .037, .046, .051, .036, 0]


def weights(P, ankle=.10):
    """Heel and instep go with the foot, toes with the ball, the top of a boot with the shin."""
    W = np.zeros((len(P), len(flesh.BONES)))
    for s, m in (('_l', P[:, 0] >= 0), ('_r', P[:, 0] < 0)):
        t = np.clip((flesh.BALL[1] + .030 - P[:, 1]) / .055, 0, 1)
        t = t * t * (3 - 2 * t)
        c = np.clip((P[:, 2] - ankle) / .07, 0, 1) * .8 + np.clip((P[:, 2] - ankle - .07) / .08, 0, 1) * .2
        W[m, flesh.INDEX['ball' + s]] = t[m] * (1 - c[m])
        W[m, flesh.INDEX['foot' + s]] = (1 - t[m]) * (1 - c[m])
        W[m, flesh.INDEX['calf' + s]] = c[m]
    return W


def shoe(heel=.080, toe=-.222, wide=1.0, sole=.028, lip=.005, spring=.010, box=.066, front=.122, side=.098, back=.116, collar=(.050, .037), tread=0.0,
         laces=4, tongue=True, loop=True, puff=.005, prefix='', laced=(.50, .88), along=ALONG, outer=OUTER, inner=INNER, shaft=None, calf=(.070, .066)):
    """sole: its thickness. spring: how far the toe is off the floor. box: height over the toes.
    front, side, back: heights of the opening. laced: from where to where up the instep. loop: tied
    in a bow. along, outer, inner: the outline, from heel to toe; if the last widths are not 0 the toe is
    square. shaft: how high a boot goes on, and calf how wide it is up there."""
    A, B = np.array([.105, heel]), np.array([.124, toe])
    d = B - A
    L = np.linalg.norm(d)
    d = d / L
    o = np.array([-d[1], d[0]])
    o = o if o[0] > 0 else -o
    last = -1 if inner[-1] else -2
    v = np.array(list(along) + list(along)[last:0:-1])
    w = np.array(list(outer) + [-x for x in list(inner)[last:0:-1]]) * wide
    n = len(v)
    out = A + v[:, None] * L * d + w[:, None] * o                 # heel, outer side, toe, inner side
    ctr = A + v[:, None] * L * d
    lift = spring * np.clip((v - .70) / .30, 0, 1) ** 2
    parts = []
    wm = sole
    z = lambda k: np.full(n, k)
    away = unit(out - (A + np.clip(v, .16, .84)[:, None] * L * d))
    rings = [np.c_[out - away * .007, lift], np.c_[out + away * .001, .007 + lift], np.c_[out + away * lip, .45 * sole + lift * .9], np.c_[out + away * lip * .8, wm + lift * .8], np.c_[out - away * .004, wm + .002 + lift * .8]]
    S = np.stack(rings)[::-1]
    ids = np.arange(S.size // 3).reshape(S.shape[:2])
    P = S.reshape(-1, 3)
    # the outline runs heel, outside, toe: seen from outside, to the right on the left foot
    side_ = sew.outward(Part('x', P, quads(ids, True), np.zeros((len(P), 1)), np.zeros((len(ids) * n - n, 4, 2))))
    turned = not (side_.F == quads(ids, True)).all()
    F = side_.F
    per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(out, -1, 0) - out, axis=1))]
    hi = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=2).mean(1))]
    U, V = np.meshgrid(per, -hi)
    uv = [sew.grid_uv(U, V)]
    if turned:
        uv = [uv[0][:, ::-1]]
    f = []
    low = ids[-1]
    m = len(P)
    P = np.vstack([P, [[*(A + d * L * k), lift[0] + (spring * .3 if k > .8 else 0)] for k in (.18, .45, .75)]])
    mid = [m + (0 if v[i] < .32 else 1 if v[i] < .6 else 2) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        q = [low[j], low[i], mid[i], mid[j]] if mid[i] != mid[j] else [low[j], low[i], mid[i], -1]
        f.append(q)
    f = np.array(f)
    # which way is down?
    a, b, c = P[f[0, 0]], P[f[0, 1]], P[f[0, 2]]
    if np.cross(b - a, c - a)[2] > 0:
        f = np.where(f[:, 3:] >= 0, f[:, [3, 2, 1, 0]], np.hstack([f[:, [2, 1, 0]], f[:, 3:]]))
    g = np.stack([(P[:, :2] - A) @ o + .6, (P[:, :2] - A) @ d], 1)
    uv.append(g[np.where(f >= 0, f, f[:, :1])])
    F = np.vstack([F, f])
    parts.append(Part(prefix + 'sole', P, F, weights(P), np.concatenate(uv), '', 40, {'edge': [np.vstack([S[1], S[1][:1]])], 'ground': [np.vstack([S[-1], S[-1][:1]])]}))
    # upper
    s = np.array([0, .16, .40, .70, 1.0])
    k = np.clip((v - .30) / .42, 0, 1)
    k = k * k * (3 - 2 * k)
    an = np.array([flesh.ANKLE[0], flesh.ANKLE[1] - .004])
    ph = np.arctan2((out - an) @ o, -(out - an) @ d)              # 0 at the heel, half a turn at the toe
    ring = an - np.cos(ph)[:, None] * collar[0] * d + np.sin(ph)[:, None] * collar[1] * o
    f_ = (1 - np.cos(ph)) / 2
    zc = np.where(f_ < .5, back + (side - back) * f_ * 2, side + (front - side) * (f_ * 2 - 1))
    base = out - away * .003
    R = []
    for x in s:
        h = np.interp(x, s, [0, .20, .47, .78, 1]) * (1 - k) + np.interp(x, s, [0, .012, .26, .68, 1]) * k
        q = base * (1 - h)[:, None] + ring * h[:, None]
        rise = np.interp(x, s, [0, .30, .56, .80, 1]) * (1 - k)
        toe_z = np.interp(x, s, [0, (box - wm) * .80, box - wm, box - wm + (front - box) * .50, front - wm])
        zz = wm - .003 + lift * .8 * (1 - x) + rise * (zc - wm) + toe_z * k
        q = q + away * puff * np.sin(np.pi * np.clip(x * 1.2, 0, 1))[..., None]
        R.append(np.c_[q, zz])
    if shaft:
        z0 = zc.mean()
        for x in np.linspace(0, 1, 5)[1:]:
            c = an + (np.array([flesh.KNEE[0] + .002, flesh.KNEE[1] + .012]) - an) * x * (shaft - z0) / (flesh.KNEE[2] - z0)
            a, b = (np.interp(x, [0, .55, .9, 1], [k_, (k_ + e) / 2 + .003, e, e + .003]) for k_, e in zip(collar, calf))
            R.append(np.c_[c - np.cos(ph)[:, None] * a * d + np.sin(ph)[:, None] * b * o, zc + (shaft + .010 * (f_ - .5) - zc) * x])
    R = np.stack(R[::-1])
    ids = np.arange(R.size // 3).reshape(R.shape[:2])
    # rolled edge of the opening, and a little way down inside
    top = R[0]
    c = top.mean(0)
    inw = unit((c - top) * [1, 1, 0])
    R2 = np.stack([top + inw * .012 + [0, 0, -.024], top + inw * .010 + [0, 0, .001], top + inw * .004 + [0, 0, .006]])
    R = np.concatenate([R2, R])
    ids = np.arange(R.size // 3).reshape(R.shape[:2])
    P, F = R.reshape(-1, 3), quads(ids, True)
    pt = Part(prefix + 'upper', P, F, weights(P), None, '', 60, {'edge': [np.vstack([R[3], R[3][:1]])], 'sole': [np.vstack([R[-1], R[-1][:1]])]})
    # opened at the heel
    Q = np.vstack([P, R[:, 0]])
    ids2 = np.hstack([ids, len(P) + np.arange(len(R))[:, None]])
    G = quads(ids2)
    import cloth as C
    pt.uv = C.flatten(Q, G)[quads(ids2)]
    pt.F = np.where(G >= len(P), ids[:, 0][np.maximum(G - len(P), 0)], G)
    parts.append(sew.outward(pt, [*(A + d * L * .45), .05]))
    # the ridge of the instep, for laces and tongue
    t = np.argmax(v)
    line = R[3:, t][::-1]                                          # toe up to the opening
    lens = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    at = lambda x: np.array([np.interp(x * lens[-1], lens, line[:, i]) for i in range(3)])
    acr = np.array([o[0], o[1], 0])
    if tongue:
        a, b = at(.90), at(1.0)
        u = unit(b - a)
        nn = np.cross(acr, u)
        nn = nn if nn[2] > 0 or nn[1] < 0 else -nn
        q = np.array([a + nn * .002, b + nn * .004 + u * .012, b + nn * .002 + u * .034 + [0, .004, 0]])
        W_ = [.018, .022, .016]
        G = np.stack([np.stack([p - acr * w_, p + nn * .004, p + acr * w_]) for p, w_ in zip(q, W_)])[::-1]
        bk = G - nn * .007
        P = np.vstack([G.reshape(-1, 3), bk.reshape(-1, 3)])
        ids = np.arange(9).reshape(3, 3)
        F = quads(ids)
        fn = np.cross(P[F[0, 1]] - P[F[0, 0]], P[F[0, 2]] - P[F[0, 0]]) @ nn
        if fn < 0:
            F = F[:, ::-1]
        ringi = [0, 1, 2, 5, 8, 7, 6, 3]
        F = np.vstack([F, F[:, ::-1] + 9, [[ringi[(i + 1) % 8], ringi[i], ringi[i] + 9, ringi[(i + 1) % 8] + 9] if fn >= 0 else [ringi[i], ringi[(i + 1) % 8], ringi[(i + 1) % 8] + 9, ringi[i] + 9] for i in range(8)]])
        p2 = Part(prefix + 'tongue', P, F, weights(P), None, '', 40)
        parts.append(_flat(p2))
    if laces:
        Ps, Fs, Us, kk = [], [], [], 0
        for i in range(laces):
            x = laced[0] + (laced[1] - laced[0]) * i / max(laces - 1, 1)
            c, u = at(x), unit(at(x + .05) - at(x - .05))
            nn = np.cross(u, acr)
            nn = nn if nn[2] > 0 else -nn
            hw = .021 + .004 * (1 - i / laces)
            tilt = .006 * (1 if i % 2 else -1)
            q = [c - acr * hw - nn * .006 - u * tilt, c - acr * hw * .4 + nn * .005 - u * tilt * .4, c + acr * hw * .4 + nn * .005 + u * tilt * .4, c + acr * hw - nn * .006 + u * tilt]
            pt = sew.tube('x', q, .0042, np.repeat(weights(c[None]), 4, 0), sides=4, flat=.8, up=nn)
            Ps.append(pt.P), Fs.append(np.where(pt.F >= 0, pt.F + kk, -1)), Us.append(pt.uv + [i * .08, 0])
            kk += len(pt.P)
        if loop:
            c = at(.92)
            u = unit(at(1.0) - at(.88))
            nn = np.cross(u, acr)
            nn = nn if nn[2] > 0 else -nn
            for sg in (1, -1):
                q = [c + nn * .006, c + acr * sg * .016 + nn * .013 - u * .004, c + acr * sg * .032 + nn * .006 - u * .016, c + acr * sg * .024 + nn * .004 - u * .026, c + acr * sg * .005 + nn * .006 - u * .006]
                pt = sew.tube('x', q, .0036, np.repeat(weights(c[None]), 5, 0), sides=4, up=nn)
                Ps.append(pt.P), Fs.append(np.where(pt.F >= 0, pt.F + kk, -1)), Us.append(pt.uv + [(laces + 1 + sg) * .08, .2])
                kk += len(pt.P)
        P = np.vstack(Ps)
        parts.append(Part(prefix + 'laces', P, np.vstack(Fs), weights(P), np.concatenate(Us), '', 60))
    return parts


def boot(high=.34, wide=1.10, **kw):
    """A rubber boot: the shoe with a shaft."""
    k = dict(sole=.026, lip=.006, front=.150, side=.128, back=.140, box=.074, collar=(.060, .052), puff=.008, laces=0, tongue=False, loop=False, shaft=high)
    k.update(kw)
    return shoe(wide=wide, **k)


def _flat(p):
    """Small things: every face laid down as it is."""
    F, uv, x = p.F, np.zeros((len(p.F), 4, 2)), 0.0
    for i, f in enumerate(F):
        q = p.P[f[f >= 0]]
        e = unit(q[1] - q[0])
        n = unit(np.cross(q[1] - q[0], q[2] - q[0]))
        g = np.cross(n, e)
        k = np.stack([(q - q[0]) @ e, (q - q[0]) @ g], 1)
        k -= k.min(0)
        uv[i, :len(k)] = k + [x, 0]
        if len(k) == 3:
            uv[i, 3] = uv[i, 2]
        x += k[:, 0].max() + .02
    p.uv = uv
    return p


def mirror(p):
    W = np.zeros_like(p.W)
    for i, n in enumerate(flesh.BONES):
        W[:, flesh.INDEX[n[:-2] + {'_l': '_r', '_r': '_l'}[n[-2:]]] if n[-2:] in ('_l', '_r') else i] = p.W[:, i]
    F, uv = sew.flip(p.F, p.uv)
    uv = uv * [-1, 1]
    r = Part(p.name, p.P * [-1, 1, 1], F, W, uv, p.mat, p.angle, {k: [q * [-1, 1, 1] for q in v] for k, v in p.lines.items()})
    return r


def pair(parts):
    return parts + [mirror(p) for p in parts]
