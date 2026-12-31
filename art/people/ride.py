"""How the skirts of a coat go along with the legs, and a check that no leg comes through.

    W = ride.fit(P, F, W, under, only=body)      # weights for everything below the waist
    ride.pokes(under, over)                      # where a leg comes through, in every action there is

Guessed weights are always wrong somewhere: a knee goes up and comes out of the coat. So the coat is
hung again on a dozen moments of the animator's own actions (the ones in which the legs stand most
unlike each other), and each of its points is given the mix of hips, thighs and shins that comes
nearest to where the cloth really was. The game then needs nothing but the bones."""
import hashlib

import numpy as np
from scipy import sparse
from scipy.spatial import cKDTree

import cloth as C
import flesh
import moves

BONES = ('pelvis', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r')
I = [flesh.INDEX[b] for b in BONES]
_M = {}


def library():
    if 'moves' not in _M:
        _M['moves'] = moves.Moves()
    return _M['moves']


def every(step=.1):
    """All moments of all actions: [(name, when, bones)]."""
    if step not in _M:
        m = library()
        _M[step] = [(n, t, m.at(n, t)) for n in m.names for t in np.arange(0, m.long(n) + 1e-6, step)]
    return _M[step]


def moments(count=12):
    """The moments in which knees and feet are farthest from where they were in the ones before."""
    s = every()
    p = flesh.INDEX['pelvis']
    see = np.array([[q, q * [-1, 1, 1]] for q in (flesh.HIP, flesh.KNEE, flesh.ANKLE)])
    f = []
    for _, _, M in s:
        back = np.linalg.inv(np.vstack([M[p], [0, 0, 0, 1]]))
        q = []
        for k, b in ((1, 'thigh_'), (2, 'calf_')):
            for i, side in enumerate('lr'):
                w = M[flesh.INDEX[b + side]] @ np.r_[see[k, i], 1]
                q.append((back @ np.r_[w, 1])[:3] * (1.6 if k == 1 else .7))
        f.append(np.concatenate(q))
    f = np.array(f)
    rest = np.concatenate([see[1, 0] * 1.6, see[1, 1] * 1.6, see[2, 0] * .7, see[2, 1] * .7])
    d = np.linalg.norm(f - rest, axis=1)
    out = []
    while len(out) < count:
        k = int(d.argmax())
        if d[k] < .03:
            break
        out.append(s[k])
        d = np.minimum(d, np.linalg.norm(f - f[k], axis=1))
    return out


def _hard(P, waist):
    """Every point goes with the leg on its own side, all of it: whatever the leg does, it stays outside."""
    W = np.zeros((len(P), len(flesh.BONES)))
    x, y, z = P.T
    k = np.clip((waist - z) / .14, 0, 1)
    k = k * k * (3 - 2 * k)
    l = np.clip(.5 + x / .05, 0, 1)
    c = np.clip((flesh.KNEE[2] + .04 - z) / .08, 0, 1) * np.clip((y + .01) / .05, 0, 1)      # behind, the shin comes back at it
    J = flesh.INDEX
    W[:, J['pelvis']] = 1 - k
    W[:, J['thigh_l']], W[:, J['thigh_r']] = k * l * (1 - c), k * (1 - l) * (1 - c)
    W[:, J['calf_l']], W[:, J['calf_r']] = k * l * c, k * (1 - l) * c
    return W


def _simplex(V):
    """The nearest weights that are not below nothing and make one."""
    u = -np.sort(-V, 1)
    c = (np.cumsum(u, 1) - 1) / np.arange(1, V.shape[1] + 1)
    k = (u > c).sum(1) - 1
    return np.maximum(V - c[np.arange(len(V)), k][:, None], 0)


def hung(P, F, W, under, m, lumps=(), waist=.90, free=None, gap=.016, stiff=.6, steps=110, seed=1):
    """Where the cloth is at each of these moments when it is really hung there: moments x points x 3."""
    hard = W.copy()
    hard[free] = _hard(P[free], waist)
    pin = np.where(free, 0.0, 1.0)
    pin[free] = np.clip((P[free, 2] - (waist - .05)) / .05, 0, 1)
    got = []
    for name, when, M in m:
        co, no = [], []
        for up, uf, uw in under:
            a, b = C.dense(flesh.move(up, uw, M), uf, .009)
            co.append(a), no.append(b)
        if lumps:
            q = C.lump_points(lumps)
            mid = np.repeat([c for c, _ in lumps], len(q) // len(lumps), 0)
            co.append(flesh.move(q, np.eye(len(flesh.BONES))[[I[0]] * len(q)], M)), no.append(C.unit(q - mid) @ M[I[0], :, :3].T)
        co, no = np.vstack(co), np.vstack(no)
        x0 = flesh.move(P, hard, M)
        low = co[:, 2] < x0[free, 2].max() + .06
        field = C.Field(co[low], no[low], h=.014, pad=.16, near=.05, keep=False)
        got.append(C.hang(P, F, None, start=x0, gap=gap, steps=steps, iters=10, stiff=stiff, squash=.6, rub=.35, pin=(pin, x0), field=field, seed=seed, floor=.02))
    return np.array(got)


def solve(P, F, W, got, m, free, waist=.90, even=.0008, near=.0004, matter=None, rounds=1500):
    """The mix of bones that comes nearest to all of those. even: how much each point does as its
    neighbours do. near: how much it would rather stay with the leg on its own side. matter: a weight for each moment."""
    n = int(free.sum())
    k = np.ones(len(m)) if matter is None else np.asarray(matter, float)
    A = np.stack([np.stack([P[free] @ M[b, :, :3].T + M[b, :, 3] for b in I], -1) for _, _, M in m])      # moments x points x 3 x bones
    mid = A.mean(-1, keepdims=True)
    A, T = A - mid, got[:, free] - mid[..., 0]                       # weights make one: only what is unlike counts
    H = np.einsum('m,mpab,mpac->pbc', k, A, A)
    g = np.einsum('m,mpab,mpa->pb', k, A, T)
    e, _ = C.edges(F)
    new = np.full(len(P), -1)
    new[free] = np.arange(n)
    both = (new[e] >= 0).all(1)
    e2 = new[e[both]]
    S = sparse.csr_matrix((np.ones(2 * len(e2)), (np.r_[e2[:, 0], e2[:, 1]], np.r_[e2[:, 1], e2[:, 0]])), shape=(n, n))
    d = np.asarray(S.sum(1)).ravel()
    fixed = np.zeros((n, len(I)))
    for a, b in e[(new[e] >= 0).sum(1) == 1]:                        # the ring above the waist keeps what it has
        a, b = (new[a], b) if new[a] >= 0 else (new[b], a)
        w = W[b, I]
        fixed[a] += w + (1 - w.sum()) * np.eye(len(I))[0]            # the spine counts as hips here
        d[a] += 1
    V0 = _hard(P[free], waist)[:, I]
    lip = np.linalg.eigvalsh(H)[:, -1] + 2 * even * d + near
    V, Y, tk = V0.copy(), V0.copy(), 1.0
    for _ in range(rounds):
        grad = np.einsum('pbc,pc->pb', H, Y) - g + even * (d[:, None] * Y - S @ Y - fixed) + near * (Y - V0)
        Z = _simplex(Y - grad / lip[:, None])
        t2 = (1 + np.sqrt(1 + 4 * tk * tk)) / 2
        Y = Z + (tk - 1) / t2 * (Z - V)
        V, tk = Z, t2
    miss = np.linalg.norm(np.einsum('mpab,pb->mpa', A, V) - T, axis=2)
    out = W.copy()
    t = np.clip((waist - P[free, 2]) / .06, 0, 1)[:, None]
    full = np.zeros((n, W.shape[1]))
    full[:, I] = V
    out[free] = W[free] * (1 - t) + full * t
    return out, miss


def fit(P, F, W, under, lumps=(), waist=.90, only=None, count=12, say=False, even=.0008, near=.0004, **kw):
    """P, F, W: a garment at rest and the weights it has. under: [(points, faces, weights)] of the trousers
    and shoes. lumps: what is folded away under it, which goes with the hips. only: which points
    may change (not the sleeves). Returns new weights; what is above the waist keeps its own."""
    free = P[:, 2] < waist
    if only is not None:
        free = free & only
    m = moments(count)
    key = hashlib.sha1()
    for a in (P, F, W, *(b for u in under for b in u), free):
        key.update(np.ascontiguousarray(np.asarray(a, float).round(5)).tobytes())
    key.update(repr((lumps, waist, count, sorted(kw.items()), 6)).encode() + np.round([k[2] for k in m], 4).tobytes())
    kept = C.KEPT / f'ride_{key.hexdigest()[:20]}.npy'
    if kept.exists():
        got = np.load(kept)
    else:
        got = hung(P, F, W, under, m, lumps, waist, free, **kw)
        C.KEPT.mkdir(parents=True, exist_ok=True)
        np.save(kept, got.astype('f4'))
    out, miss = solve(P, F, W, got, m, free, waist, even, near, [.25 if a == 'run' else 1 for a, _, _ in m])
    if say:
        print('   rides', [f'{a}:{b:.1f}' for a, b, _ in m], 'mm away from the hung cloth: mean', (miss.mean(1) * 1000).round().astype(int).tolist(), 'worst', (miss.max(1) * 1000).round().astype(int).tolist())
    return out


def pokes(under, over, step=.1, deep=.0015, below=None, say=True):
    """under, over: (points, faces, weights). Counts the points of the outer sheet that are inside the inner
    one, in every action. below: leave out what is lower than this at rest. Returns {action: (worst mm, when, how many)}."""
    P, F, W = over
    ok = np.ones(len(P), bool) if below is None else P[:, 2] < below
    out = {}
    for name, t, M in every(step):
        a, b = C.dense(flesh.move(under[0], under[2], M), under[1], .012)
        q = flesh.move(P[ok], W[ok], M)
        d, i = cKDTree(a).query(q)
        s = ((q - a[i]) * b[i]).sum(1)
        s = np.where(d < .06, s, 1)
        k = s < -deep
        was = out.get(name, (0, 0, 0))
        if k.any() and -s.min() * 1000 > was[0]:
            was = (round(float(-s.min() * 1000), 1), round(float(t), 2), int(k.sum()))
        out[name] = was
    if say:
        bad = {k: v for k, v in sorted(out.items(), key=lambda q: -q[1][0]) if v[0]}
        print('   comes through (mm, when, points):', bad or 'nowhere')
    return out
