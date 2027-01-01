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


# ---------------------------------------------------------------- the rest of the hat stand

HEAD = flesh.INDEX['head']
N = 24                                                       # columns round a hat
slope = lambda front, back: (lambda a: front - (front - back) * (1 - np.cos(np.radians(a))) / 2)
# where each one's band runs, degrees up at degrees round, and how far below it hair is pressed
BAND = {'beanie': (slope(26, -8), 8), 'bucket': (slope(24, 0), 13), 'flat_cap': (slope(28, 4), 12), 'cap': (slope(27, 2), 12), 'wide': (slope(25, 2), 13), 'bowler': (slope(27, 6), 12), 'headscarf': (lambda a: np.where(np.minimum(np.asarray(a) % 360, 360 - np.asarray(a) % 360) < 52, 36, -60), 4),
        'hood': (lambda a: np.where(np.minimum(np.asarray(a) % 360, 360 - np.asarray(a) % 360) < 58, 44, -60), 4), 'phones': (lambda a: 0 * np.asarray(a, float) + 200, 0)}


def tuck(hair, sk, rise, high, room=.004, soft=9.0):
    """Hair under a hat: flat from the band up, and left out where nobody can see it."""
    d = hair.P - sk.MID
    r = np.linalg.norm(d, axis=1)
    a, e = np.degrees(np.arctan2(d[:, 0], -d[:, 1])), np.degrees(np.arcsin(np.clip(d[:, 2] / r, -1, 1)))
    base = np.linalg.norm(sk.at(a, np.maximum(e, -50), 0)[0] - sk.MID, axis=1)
    k = np.clip((rise(a) - high - e) / soft, 0, 1)
    k = k * k * (3 - 2 * k)
    want = np.minimum(r, base + room)
    hair.P = sk.MID + d / r[:, None] * (want * (1 - k) + r * k)[:, None]
    F = np.where(hair.F >= 0, hair.F, hair.F[:, :1])
    out = (e - rise(a))[F].mean(1) > 3
    if out.any() and not out.all():
        hair.drop(out)
    return hair


def on_head(P):
    W = np.zeros((len(P), len(flesh.BONES)))
    W[:, HEAD] = 1
    return W


def turned(name, R, end=True, flat=(), angle=48, inside=False):
    """Rings of points, one above the other, joined up. end: closed at the last with a point. flat: numbers
    of the bands laid out as seen from above instead of unrolled. inside: the faces look inwards."""
    R = np.asarray(R, float)
    m, n = R.shape[:2]
    ids = np.arange(m * n).reshape(m, n)
    P = R.reshape(-1, 3)
    if end:
        P = np.vstack([P, R[-1].mean(0)])
    I = np.hstack([ids, ids[:, :1]])
    C_ = np.concatenate([R, R[:, :1]], 1)
    L = np.hstack([np.zeros((m, 1)), np.cumsum(np.linalg.norm(np.diff(C_, axis=1), axis=2), 1)])
    L = L / L[:, -1:] * L[:, -1].max()
    V = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1))]
    F, uv, x = [], [], 0.0
    for r in range(m - 1):
        f = np.stack([I[r, :-1], I[r, 1:], I[r + 1, 1:], I[r + 1, :-1]], 1)
        if r in flat:
            c = R[r:r + 2].reshape(-1, 3).mean(0)
            uv.append((P[f] - c)[..., :2] + [3 + .9 * r, 0])
        else:
            u = np.stack([np.stack([L[r, :-1], 0 * L[r, :-1] + V[r]], 1), np.stack([L[r, 1:], 0 * L[r, 1:] + V[r]], 1), np.stack([L[r + 1, 1:], 0 * L[r, 1:] + V[r + 1]], 1), np.stack([L[r + 1, :-1], 0 * L[r, 1:] + V[r + 1]], 1)], 1)
            uv.append(u)
        F.append(f)
    if end:
        f = np.stack([ids[-1], np.roll(ids[-1], -1), np.full(n, m * n), np.full(n, -1)], 1)
        q = np.where(f >= 0, f, f[:, 2:3])
        uv.append((P[q] - P[-1])[..., :2] + [3 + .9 * m, 0] if (m - 2) not in flat else (P[q] - R[m - 2:m].reshape(-1, 3).mean(0))[..., :2] + [3 + .9 * (m - 2), 0])
        F.append(f)
    F, uv = np.vstack(F), np.concatenate(uv)
    c = P.mean(0)
    q = np.where(F[:, 3:] >= 0, F[:, 3:], F[:, :1])[:, 0]
    nn = np.cross(P[F[:, 2]] - P[F[:, 0]], P[q] - P[F[:, 1]])
    if ((nn * (P[F[:, :3]].mean(1) - c)).sum() < 0) != inside:
        from sew import flip
        F, uv = flip(F, uv)
    return Part(name, P, F, on_head(P), uv, '', angle, {'edge': [np.vstack([R[0], R[0][:1]])]})


def clear_of(sk, p, gap=.007):
    """A hat is never inside the head."""
    d = p.P - sk.MID
    r = np.linalg.norm(d, axis=1)
    a, e = np.degrees(np.arctan2(d[:, 0], -d[:, 1])), np.degrees(np.arcsin(np.clip(d[:, 2] / r, -1, 1)))
    want = np.linalg.norm(sk.at(a, np.maximum(e, -20), gap)[0] - sk.MID, axis=1)
    p.P = sk.MID + d * (np.maximum(r, np.where(e > 5, want, 0)) / r)[:, None]
    return p


def ring(sk, rise, off, n=N, smooth=4):
    a = np.arange(n) * 360 / n
    P, _ = sk.at(a, rise(a), off)
    for _ in range(smooth):
        P = P * .5 + (np.roll(P, 1, 0) + np.roll(P, -1, 0)) * .25
    c = P.mean(0)
    return P, unit((P - c) * [1, 1, 0]), np.radians(a), c


def scaled(P, c, k, up=0.0, shift=(0, 0)):
    q = c + (P - c) * [k, k, 1]
    return q + np.stack([np.full(len(P), shift[0]), np.full(len(P), shift[1]), np.broadcast_to(up, len(P))], 1)


def beanie(sk, rise=BAND['beanie'][0], turn=.050, slouch=.030, off=.020, bobble=0.0, thick=.010):
    """Knitted, with a turn-up. slouch: how far it stands up behind."""
    P, o, a, c = ring(sk, rise, off)
    e0 = rise(np.degrees(a))
    rows = [P - o * .008]
    for t in (0, .30, .55, .78, .93):
        e = e0 + (90 - e0) * t
        q, _ = sk.at(np.degrees(a), e, off + .012 * np.sin(np.pi * min(t, .8)))
        k = np.clip((t - .2) / .7, 0, 1)
        q = q + np.stack([0 * a, slouch * .7 * k * np.ones(len(a)), slouch * k * (1.0 - .55 * np.cos(a))], 1)
        rows.append(q)
    crown = turned('hat', rows)
    up = np.array([0, 0, 1.0])
    d, w = np.degrees(a), np.degrees(turn / .19) / 2
    q = []
    for de, t in ((-w, .002), (-w, thick * 1.2), (0, thick * 1.7), (w * .9, thick * 1.5), (w, thick * .4)):
        k, _ = sk.at(d, e0 + de, off + .012 * np.sin(np.pi * np.clip((e0 + de - e0) / (90 - e0), 0, 1)) + t)
        for _ in range(2):
            k = k * .5 + (np.roll(k, 1, 0) + np.roll(k, -1, 0)) * .25
        q.append(k)
    out = [clear_of(sk, crown), turned('turnup', q, end=False)]
    if bobble:
        t = rows[-1].mean(0) + up * bobble * .7
        V = [t + np.stack([np.cos(a[::3]) * bobble * k, np.sin(a[::3]) * bobble * k, np.full(8, bobble * h)], 1) for h, k in ((-.9, .40), (-.5, .88), (.05, 1), (.55, .84), (.88, .44))]
        out.append(turned('bobble', V))
    return out


def _crown(P, c, rows, name='hat', flat=()):
    return turned(name, [scaled(P, c, k, up, sh) for up, k, sh in rows], flat=flat)


def bucket(sk, rise=BAND['bucket'][0], brim=.066, dip=.040, tall=.095, off=.016):
    """A cloth hat with a brim all round, pulled down."""
    P, o, a, c = ring(sk, rise, off)
    level = P[:, 2].mean() - P[:, 2]                               # the crown ends level though the band does not
    crown = _crown(P, c, [(0, 1.0, (0, 0)), (tall * .55 + level * .35, 1.0, (0, 0)), (tall + level * .7, .95, (0, .002)), (tall * 1.17 + level * .85, .78, (0, .004)), (tall * 1.22 + level, .40, (0, .004))], flat=(3,))
    wav = .006 * np.sin(3 * a + 1) + .004 * np.sin(5 * a)
    down = np.array([0, 0, -1.0])
    f = 1 - .12 * np.cos(a)[:, None]                               # a little longer behind
    e1, e2 = P + o * brim * .5 * f + down * dip * .40, P + o * brim * f + down * (dip + wav)[:, None]
    top = turned('brim', [e2, e1, P + o * .001 - down * .004], end=False, flat=(0, 1))
    low = turned('brim_in', [P - o * .002, e1 + down * .005, e2 + down * .006, e2], end=False, flat=(0, 1), inside=True)
    face_up(top), face_up(low, down=True)
    top.lines['edge'] = [np.vstack([e2, e2[:1]])]
    return [crown, top, low]


def face_up(p, down=False):
    """Turn a brim the right way: every face of it up, or down."""
    from sew import flip
    F = p.F
    q = np.where(F[:, 3:] >= 0, F[:, 3:], F[:, :1])[:, 0]
    n = np.cross(p.P[F[:, 2]] - p.P[F[:, 0]], p.P[q] - p.P[F[:, 1]])[:, 2]
    if (n.sum() < 0) != down:
        p.F, p.uv = flip(p.F, p.uv)
    return p


def peak(P, o, a, long=.075, wide=58, dip=.030, tilt=.004, thick=.006, m=10, name='brim'):
    """A stiff peak in front of a band."""
    b = np.radians(np.linspace(-wide, wide, m + 1))
    at = lambda q: np.stack([np.interp(b % (2 * np.pi), np.r_[a, 2 * np.pi], np.r_[q[:, i], q[:1, i]]) for i in range(3)], 1)
    I, w = at(P + o * .003), at(o)
    t = b / np.radians(wide)
    ext = long * np.maximum(1 - np.abs(t) ** 2.4, 0) ** .60
    way = unit(w * [1, 1, 0] * .40 + np.array([0, -1.0, 0]))
    rows = [I + way * (ext * k)[:, None] + np.outer(tilt * k - dip * np.abs(t) ** 2 * k - .008 * k * k, [0, 0, 1]) for k in (1.0, .5, 0)]
    T = np.stack(rows)
    g = np.arange(T.size // 3).reshape(T.shape[:2])
    k = T.size // 3
    r = g[0]
    F1, F2 = quads(g), quads(g)[:, ::-1] + k
    F3 = np.stack([r[:-1], r[:-1] + k, r[1:] + k, r[1:]], 1)[:, ::-1]
    X = np.vstack([T.reshape(-1, 3), T.reshape(-1, 3) - [0, 0, thick]])
    e = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T[0], axis=0), axis=1))]
    u3 = np.stack([np.c_[e[:-1], 0 * e[:-1]], np.c_[e[:-1], 0 * e[:-1] - thick], np.c_[e[1:], 0 * e[1:] - thick], np.c_[e[1:], 0 * e[1:]]], 1)[:, ::-1]
    uv = np.concatenate([X[F1][..., :2], X[F2][..., :2] * [-1, 1] + [.6, 0], u3 + [0, .4]])
    F = np.vstack([F1, F2, F3])
    f = F1[m + m // 2]
    if np.cross(X[f[1]] - X[f[0]], X[f[2]] - X[f[0]])[2] < 0:
        F, uv = F[:, ::-1], uv[:, ::-1]
    return Part(name, X, F, on_head(X), uv, '', 40, {'edge': [T[0]]})


def flat_cap(sk, rise=BAND['flat_cap'][0], off=.014, long=.046):
    P, o, a, c = ring(sk, rise, off)
    fr = (1 + np.cos(a)) / 2                                       # 1 in front
    low = (P[:, 2].mean() - P[:, 2])
    crown = _crown(P, c, [(0, 1.0, (0, 0)), (.026 - .006 * fr, 1.10, (0, -.006)), (.056 + low * .3 - .024 * fr, 1.14, (0, -.014)), (.090 + low * .5 - .036 * fr, 1.00, (0, -.018)), (.110 + low * .7 - .034 * fr, .66, (0, -.012)), (.116 + low * .8 - .026 * fr, .28, (0, -.006))], flat=(3, 4))
    return [clear_of(sk, crown, .012), peak(P, o, a, long, 52, dip=.022, tilt=-.006)]


def cap(sk, rise=BAND['cap'][0], off=.013, long=.082, tall=.028):
    P, o, a, c = ring(sk, rise, off)
    e0 = rise(np.degrees(a))
    rows = [P - o * .008, P]
    for t in (.32, .58, .80, .94):
        q, _ = sk.at(np.degrees(a), e0 + (90 - e0) * t, off + tall * np.sin(np.pi * .5 * min(1, t * 1.3)) * (.75 + .25 * np.cos(a)))
        rows.append(q)
    crown = turned('hat', rows)
    b = rows[-1].mean(0) + [0, 0, .004]
    s = np.arange(6) * np.pi / 3
    knob = turned('hat', [b + np.stack([np.cos(s) * .011, np.sin(s) * .011, 0 * s], 1), b + np.stack([np.cos(s) * .008, np.sin(s) * .008, 0 * s + .007], 1)])
    return [crown, knob, peak(P, o, a, long, 54, dip=.034, tilt=-.004)]


def wide(sk, rise=BAND['wide'][0], brim=.165, tall=.136, off=.014, dip=.020, curl=.030):
    """A broad old felt hat: pinched crown, black band, brim as wide as the shoulders."""
    P, o, a, c = ring(sk, rise, off)
    lev = (P[:, 2].mean() - P[:, 2])
    pinch = np.exp(-((np.degrees(a) - 0 + 180) % 360 - 180) ** 2 / 2 / 26 ** 2)
    rows = [(0, 1.0, (0, 0)), (.034 + lev * .4, .985, (0, 0)), (tall * .72 + lev * .7, .93, (0, 0)), (tall + lev, .84, (0, .002)), (tall * 1.05 + lev, .66, (0, .004))]
    R = [scaled(P, c, k, u, sh) for u, k, sh in rows]
    for i, k in ((2, .012), (3, .026), (4, .018)):
        R[i] = R[i] - o * (pinch * k)[:, None] - np.outer(pinch * k * .3, [0, 0, 1])
    top = R[4].mean(0) - [0, 0, .020]                              # a dent along the top
    R.append(top + (R[4] - R[4].mean(0)) * [.40, .60, .2])
    crown = clear_of(sk, turned('hat', R, flat=(3, 4)))
    up = np.array([0, 0, 1.0])
    band = turned('hatband', [P + o * .004 + up * .002, P + o * .007 + up * .004, R[1] + o * .007 + up * .002, R[1] + o * .002 + up * .005], end=False)
    s = np.abs(np.sin(a)) ** 2
    w = brim * (1 + .04 * np.cos(a))
    h = lambda t: (curl * s * t ** 2 - dip * (1 - s) * t - .006 * np.sin(2 * a + .8) * t)
    e = [P + o * (w * t)[:, None] + np.outer(h(t), up) for t in (1, .55, 0)]
    b1 = turned('brim', e, end=False, flat=(0, 1))
    b2 = turned('brim_in', [e[2] - up * .004, e[1] - up * .006, e[0] - up * .006, e[0]], end=False, flat=(0, 1), inside=True)
    face_up(b1), face_up(b2, down=True)
    b1.lines['edge'] = [np.vstack([e[0], e[0][:1]])]
    return [crown, band, b1, b2]


def bowler(sk, rise=BAND['bowler'][0], brim=.060, tall=.120, off=.014, curl=.016):
    """A hard round hat: a dome, a band, and a narrow brim turned up a little at the sides."""
    P, o, a, c = ring(sk, rise, off)
    lev = P[:, 2].mean() - P[:, 2]
    R = [scaled(P, c, k, tall * u + lev * min(1, u * 1.3), (0, .002)) for u, k in ((0, 1.0), (.30, 1.0), (.58, .95), (.80, .80), (.94, .54), (1.0, .24))]
    crown = clear_of(sk, turned('hat', R, flat=(4,)))
    up = np.array([0, 0, 1.0])
    band = turned('hatband', [P + o * .004 + up * .002, P + o * .007 + up * .004, R[1] + o * .007 - up * .004, R[1] + o * .002], end=False)
    s = np.sin(a) ** 2
    e = [P + o * (brim * t) + np.outer(curl * (s - .35) * t ** 2, up) for t in (1, .55, 0)]
    b1 = turned('brim', e, end=False, flat=(0, 1))
    b2 = turned('brim_in', [e[2] - up * .004, e[1] - up * .006, e[0] - up * .006, e[0]], end=False, flat=(0, 1), inside=True)
    face_up(b1), face_up(b2, down=True)
    b1.lines['edge'] = [np.vstack([e[0], e[0][:1]])]
    return [crown, band, b1, b2]


def headscarf(sk, off=.020):
    """Over the hair and tied under the chin, with a point behind."""
    from hair import shell
    E = [(0, 45), (42, 43), (54, 22), (63, -24), (72, -48), (84, ('m', 1.285)), (140, ('m', 1.262)), (180, ('m', 1.255))]
    V, F, uv = shell(sk, out=off, flare=.012, rows=6, top=.010, edge=E, puff=.004)
    n = 22
    p = Part('hat', V, F, on_head(V), uv, '', 60, {'edge': [np.vstack([V[n:2 * n], V[n:n + 1]])]})
    p.W = _low(V)
    k = np.array([0, sk.at(0, -58, .016)[0][0][1], sk.at(0, -58, .016)[0][0][2]])
    from sew import block, flat_uv, ribbon, finer_line
    P, G = block(.036, .030, .022, .7)
    P = k + P[:, :1] * [1, 0, 0] + P[:, 1:2] * [0, -.3, .95] + P[:, 2:] * [0, -.95, -.3]
    out = [p, Part('hat', P, G, _low(P), flat_uv(P, G), '', 60)]
    for s in (1, -1):
        e = np.array([[s * .010, k[1] + .002, k[2] + .002], [s * .046, k[1] + .024, k[2] + .012], [s * .082, k[1] + .066, k[2] + .034], [s * .112, k[1] + .118, k[2] + .052]])
        n = np.array([[s * .25, -1, -.35], [s * .5, -.8, -.45], [s * .8, -.5, -.3], [s, -.2, -.1]], float)
        out.append(ribbon('hat', e, n / np.linalg.norm(n, axis=1, keepdims=True), np.array([.020, .044, .066, .080]), .006, _low(e)))
    for s, ln in ((1, .075), (-1, .055)):
        q = finer_line([k + [0, -.012, 0], k + [s * .024, -.026, -.016], k + [s * .034, -.022, -ln]], 3)
        out.append(ribbon('hat', q, np.tile([s * .2, -1.0, .2], (len(q), 1)), np.array([.018, .034, .036, .010]), .006, _low(q)))
    return out


def _low(P):
    """The head's, but going over to the neck below the jaw."""
    W = np.zeros((len(P), len(flesh.BONES)))
    k = np.clip((1.33 - P[:, 2]) / .09, 0, 1) * .8
    W[:, HEAD], W[:, flesh.INDEX['neck_01']] = 1 - k, k
    return W


def hood(sk, tr=None, room=.030, depth=6, n=15, point=.030, front=-.112, back=.175, low=122, droop=0.0):
    """A hood that is up. A tunnel from the edge round the face to a seam behind, its lower edge let into
    the collar of the coat (tr, the coat's trunk). droop: how far its front edge hangs over the brow."""
    f = np.radians(np.linspace(-low, low, n))
    ys = np.array([front, front + .055, -.005, .060, .115, back - .012, back])
    wd = np.r_[np.array([.150, .164, .172, .165, .138, .080]) + room * .35, 0]
    hi = np.array([.182, .192, .198, .196, .176, .128, .080]) + room * .55
    mid = np.array([1.448, 1.450, 1.452, 1.450, 1.446, 1.440, 1.436])
    G = np.zeros((len(ys), n, 3))
    for i, y in enumerate(ys):
        x, z = np.sin(f), np.cos(f)
        k = np.where(z < 0, .92, 1)
        G[i] = np.stack([x * wd[i] * (1 - .12 * np.clip(-z, 0, 1)), np.full(n, y) + (.018 * (1 - z) if i == 0 else 0) - (droop * np.clip(z, 0, 1) ** 2 if i == 0 else 0), mid[i] + z * hi[i] * k - (droop * .4 * np.clip(z, 0, 1) ** 2 if i == 0 else 0)], 1)
    G[4:, :, 2] += point * np.clip(np.cos(f), 0, 1) ** 2 * np.array([.6, 1, 1])[:, None]
    ids = np.arange(G.shape[0] * n).reshape(-1, n)
    P = G.reshape(-1, 3)
    F = quads(ids)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).max(1))]
    U = np.hstack([np.zeros((len(G), 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)])
    U -= U[:, n // 2:n // 2 + 1]
    uv = grid_uv(U, np.tile(L[:, None], (1, n)))
    W = _low(P)
    q = P[F[n // 2]]
    from sew import flip, tube
    if np.cross(q[1] - q[0], q[2] - q[0])[2] < 0:
        F, uv = flip(F, uv)
    out = [Part('hood_up', P, F, W, uv, '', 65, {'edge': [G[0]]})]
    # its inside, which is what frames the face
    c = np.array([0, .02, 1.45])
    In = G[:5] - unit(G[:5] - c) * .010
    i2 = np.arange(In.shape[0] * n).reshape(-1, n)
    F2, uv2 = quads(i2), grid_uv(U[:5], np.tile(L[:5, None], (1, n)))
    q = In.reshape(-1, 3)[F2[n // 2]]
    if np.cross(q[1] - q[0], q[2] - q[0])[2] > 0:
        F2, uv2 = flip(F2, uv2)
    out.append(Part('hood_in', In.reshape(-1, 3), F2, W[:In.size // 3], uv2, '', 65))
    out.append(tube('hood_edge', G[0] + [0, -.004, 0], .011, W[:n], sides=5, up=[0, 1.0, 0], caps=True))
    # down into the collar
    if tr is not None:
        lo = np.vstack([G[:, 0], G[::-1, -1][1:]])                 # one side front to back, the other back to front
        m = len(lo)
        c = np.linspace(tr.cols - 2.2, 2.2, m)
        ring_ = tr.at(np.full(m, .9), c, .012)
        a = np.arctan2(lo[:, 0], -(lo[:, 1] - .02))
        sgn = 1 if lo[1, 0] > 0 else -1
        c = np.linspace(2.2, tr.cols - 2.2, m) if sgn > 0 else c
        ring_ = tr.at(np.full(m, .9), c, .012)
        mid_ = (lo + ring_) / 2 + unit((lo + ring_) / 2 * [1, 1, 0] - [0, .02, 0]) * .016
        S = np.stack([lo, mid_, ring_])
        j = np.arange(3 * m).reshape(3, m)
        F3 = quads(j)
        X = S.reshape(-1, 3)
        q = X[F3[m // 4]]
        U3 = np.hstack([np.zeros((3, 1)), np.cumsum(np.linalg.norm(np.diff(S, axis=1), axis=2), 1)])
        uv3 = grid_uv(U3, -np.vstack([np.zeros(m), np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=2), 0)]))
        if np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - [0, .02, q.mean(0)[2]]) < 0:
            F3, uv3 = flip(F3, uv3)
        Wt = tr.weights(np.full(m, .9), c)
        W3 = np.vstack([_low(lo), _low(mid_) * .5 + Wt * .5, Wt])
        out.append(Part('hood_neck', X, F3, W3, uv3, '', 65))
    return out


def phones(sk, r=.064, deep=.050, band=.016, lift=.012):
    """Headphones: two cups and a band over the top."""
    from sew import ribbon
    a = np.radians(np.linspace(-84, 84, 15))
    q, _ = sk.at(np.where(a < 0, -90, 90), 90 - np.abs(np.degrees(a)), .030)
    s = np.abs(np.sin(a))
    x = .162 * np.sin(a)
    z = 1.432 + (q[7, 2] + lift - 1.432) * np.cos(a) ** .9
    P = np.stack([x, np.full(15, .004), z], 1)
    n = unit(np.stack([np.sin(a), 0 * a, np.cos(a)], 1))
    out = [ribbon('band', P, n, .034, band * .6, on_head(P)), ribbon('band_pad', P - n * .006, n, .026, .006, on_head(P))]
    t = np.arange(12) * np.pi / 6
    c = np.stack([0 * t, np.cos(t), np.sin(t) * 1.08], 1)
    for s in (1, -1):
        m = np.array([s * .132, .004, 1.428])
        ax = np.array([s * 1.0, 0, 0])
        pad = turned('pad', [m + c * r * k + ax * h for h, k in ((-.004, .84), (.004, 1.0), (.020, .98))], end=False)
        cup = turned('cup', [m + c * r * k + ax * h for h, k in ((.018, .86), (.022, .90), (deep * .82, .84), (deep, .60))])
        for p in (pad, cup):
            o = m + ax * .02
            q = np.where(p.F[:, 3:] >= 0, p.F[:, 3:], p.F[:, :1])[:, 0]
            nn = np.cross(p.P[p.F[:, 2]] - p.P[p.F[:, 0]], p.P[q] - p.P[p.F[:, 1]])
            if (nn * (p.P[p.F[:, :3]].mean(1) - o)).sum() < 0:
                from sew import flip
                p.F, p.uv = flip(p.F, p.uv)
        # the face of the cup is laid out as seen from the side
        k = p.F[:, 3] < 0
        cup.uv[k] = (cup.P[np.where(cup.F[k] >= 0, cup.F[k], cup.F[k][:, 2:3])] - m)[..., 1:] + [2, 0]
        out += [pad, cup]
    return out


def glasses(head, kind='round', r=.034, x=.047, z=1.462, out=.010, thick=.0085):
    """Frames only, nothing in them. head: the head's Part. Set a little ahead of the face, with arms to the ears."""
    from sew import ribbon
    P = head.P
    front = P[(np.abs(P[:, 0]) < .10) & (np.abs(P[:, 2] - z) < .03)]
    y0 = front[:, 1].min() - out
    m = 12 if kind == 'round' else 8
    t = np.arange(m) * 2 * np.pi / m + (0 if kind == 'round' else np.pi / 8)
    sq = {'round': (1.0, 1.0, 1.0), 'square': (1.12, .82, .55), 'half': (1.08, .70, .55)}[kind]
    sh = lambda v: np.sign(v) * np.abs(v) ** sq[2]
    out_ = []
    for s in (1, -1):
        ring_ = lambda k, d: np.stack([s * x + sh(np.cos(t)) * r * sq[0] * k, np.full(m, y0 + d) + .10 * (np.abs(s * x + sh(np.cos(t)) * r * k)) ** 1.5, z + sh(np.sin(t)) * r * sq[1] * k], 1)
        kin = 1 - thick / r
        R = np.stack([ring_(1, .006), ring_(1, 0), ring_(kin, 0), ring_(kin, .006)])
        X = R.reshape(-1, 3)
        ids = np.arange(4 * m).reshape(4, m)
        I = np.hstack([ids, ids[:, :1]])
        F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
        q = X[F[m]]
        if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0:
            F = F[:, ::-1]
        uv = X[F][..., [0, 2]] + np.repeat(np.arange(3), m)[:, None, None] * [0, .2]
        out_.append(Part('glasses', X, F, on_head(X), uv, '', 40))
        a = np.array([[s * (x + r * sq[0] * .96), y0 + .10 * (x + r) ** 1.5, z + .008], [s * .112, y0 + .055, z + .010], [s * .140, -.020, z + .004], [s * .142, .012, z - .002]])
        out_.append(ribbon('glasses', a, np.array([[s * .3, -1, 0], [s * .8, -.6, 0], [s, 0, 0], [s, 0, 0]], float), .010, .004, on_head(a)))
    b = np.array([[-(x - r * .92), y0 + .001, z + .006], [0, y0 - .004, z + .012], [x - r * .92, y0 + .001, z + .006]])
    out_.append(ribbon('glasses', b, np.tile([0, -1.0, .1], (3, 1)), .009, .005, on_head(b)))
    return out_
