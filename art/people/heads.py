"""Heads. MakeHuman's low heads have open eyes and an open mouth; ours are painted on, so the
first job is to seal them."""
import numpy as np


def loops_of(quad):
    """Open edges, joined end to end."""
    seen = {}
    for f in quad:
        f = [int(i) for i in f if i >= 0]
        for a, b in zip(f, f[1:] + f[:1]):
            seen.setdefault((min(a, b), max(a, b)), []).append((a, b))
    nxt = {a: b for v in seen.values() if len(v) == 1 for a, b in v}
    out, used = [], set()
    for a in nxt:
        if a in used:
            continue
        L, c = [a], nxt[a]
        used.add(a)
        while c != a and c in nxt and c not in used:
            L.append(c)
            used.add(c)
            c = nxt[c]
        out.append(L)
    return out


def grid_fill(co, loop, a, b):
    """Close a loop of 2(a+b) points with a by b quads. Returns new points and faces (new indices from len(co))."""
    n, best = len(loop), None
    assert n == 2 * (a + b), (n, a, b)
    P = co[loop]
    for o in range(n):
        q = np.roll(P, -o, 0)
        bot, right, top, left = q[:a + 1], q[a:a + b + 1], q[a + b:2 * a + b + 1][::-1], np.vstack([q[2 * a + b:], q[:1]])[::-1]
        u, v = np.linspace(0, 1, a + 1)[None, :, None], np.linspace(0, 1, b + 1)[:, None, None]
        g = (1 - v) * bot[None] + v * top[None] + (1 - u) * left[:, None] + u * right[:, None] - (1 - u) * (1 - v) * bot[0] - u * (1 - v) * bot[-1] - (1 - u) * v * top[0] - u * v * top[-1]
        e = np.concatenate([np.linalg.norm(np.diff(g, axis=0), axis=2).ravel(), np.linalg.norm(np.diff(g, axis=1), axis=2).ravel()])
        s = (e ** 2).sum()
        if best is None or s < best[0]:
            best = (s, o, g)
    _, o, g = best
    ids = np.full((b + 1, a + 1), -1)
    L = list(np.roll(loop, -o))
    for i in range(a + 1):
        ids[0, i] = L[i]
        ids[b, a - i] = L[a + b + i]
    for j in range(b + 1):
        ids[j, a] = L[a + j]
        ids[b - j, 0] = L[(2 * a + b + j) % n]
    new, k = [], len(co)
    for j in range(1, b):
        for i in range(1, a):
            ids[j, i] = k
            new.append(g[j, i])
            k += 1
    # the loop runs with the hole on its left, so faces go the other way round
    faces = [[ids[j, i], ids[j + 1, i], ids[j + 1, i + 1], ids[j, i + 1]] for j in range(b) for i in range(a)]
    return np.array(new).reshape(-1, 3), np.array(faces), ids


def around(quad, n):
    """Neighbours of each point."""
    out = [set() for _ in range(n)]
    for f in quad:
        f = [int(i) for i in f if i >= 0]
        for a, b in zip(f, f[1:] + f[:1]):
            out[a].add(b)
            out[b].add(a)
    return out


def tidy(co, quad, w=None):
    """Drop points no face uses."""
    use = np.zeros(len(co), bool)
    use[quad[quad >= 0]] = True
    new = np.cumsum(use) - 1
    q = np.where(quad >= 0, new[np.maximum(quad, 0)], -1)
    return (co[use], q) if w is None else (co[use], q, w[use])


def main_piece(quad, n):
    """Only the faces joined to the biggest piece (MakeHuman leaves a mouth cavity behind)."""
    par = np.arange(n)

    def root(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for f in quad:
        r = root(f[0])
        for i in f[1:]:
            if i >= 0:
                par[root(i)] = r
    r = np.array([root(f[0]) for f in quad])
    v, c = np.unique(r, return_counts=True)
    return quad[r == v[c.argmax()]]


def sealed(co, quad, w, soften=6):
    """Cut out eyelids and lips and close the holes with a calm surface to paint on."""
    low = len(co) < 1000
    front = co[:, 1].min()
    holes = [L for L in loops_of(quad) if co[L][:, 1].mean() < front + .08 and len(L) < 20]
    for L in sorted(holes, key=len):
        mouth = abs(co[L][:, 0].mean()) < .01
        c, ring, cur = co[L].mean(0), set(L), quad
        for _ in range((3 if mouth else 2) if low else 3):
            cur = cur[~np.array([any(int(i) in ring for i in f if i >= 0) for f in cur])]
            near = [M for M in loops_of(cur) if np.linalg.norm(co[M].mean(0) - c) < .04]
            ring = set(max(near, key=len))
            loop = max(near, key=len)
        quad = cur
        a, b = {6: (2, 1), 8: (2, 2), 12: (4, 2), 16: (6, 2)}[len(loop)]
        new, faces, ids = grid_fill(co, loop, a, b)
        ww = np.zeros((len(new), w.shape[1]))
        ww[:] = w[loop].mean(0)
        co, w, quad = np.vstack([co, new]), np.vstack([w, ww]), np.vstack([quad, faces])
        soft = set(int(i) for i in ids.ravel())
        nb = around(quad, len(co))
        soft |= {j for i in list(soft) for j in nb[i]} if mouth else set()
        soft = np.array(sorted(soft))
        for _ in range(soften):
            m = np.array([co[list(nb[i])].mean(0) for i in soft])
            co[soft] += (m - co[soft]) * .5
    return tidy(co, main_piece(quad, len(co)), w)
