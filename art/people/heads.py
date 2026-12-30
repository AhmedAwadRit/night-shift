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


# ---------------------------------------------------------------- likeness

EYES, MOUTH = (0.0, 1.4575), (0.0, 1.3475)              # middles of the two painted patches, across and up
EYES_SIZE, MOUTH_SIZE = (24, 12), (16, 8)                # their size in texture pixels, 128 to the unit
EYE_X = 6 / 128                                          # each eye from the middle of the face

# What can be pushed about, and which way: middle, reach, direction. Left side; the right mirrors it.
SPOTS = {
    'brow': ((.040, -.140, 1.482), (.032, .050, .011), (0, -1, -.15)),
    'glabella': ((0, -.150, 1.474), (.012, .050, .012), (0, -1, 0)),
    'socket': ((.046, -.135, 1.449), (.022, .050, .013), (0, 1, 0)),
    'bridge': ((0, -.155, 1.432), (.011, .050, .022), (0, -1, 0)),
    'tip': ((0, -.172, 1.394), (.017, .030, .013), (0, -1, -.1)),
    'wing': ((.017, -.155, 1.388), (.011, .022, .010), (1, -.2, 0)),
    'cheekbone': ((.078, -.105, 1.412), (.026, .045, .017), (.65, -.75, 0)),
    'cheek': ((.062, -.125, 1.365), (.026, .045, .022), (.4, -.9, 0)),
    'jaw': ((.080, -.045, 1.322), (.030, .050, .026), (1, 0, -.1)),
    'chin': ((0, -.145, 1.291), (.030, .035, .015), (0, -1, -.2)),
    'chinwide': ((.028, -.135, 1.288), (.018, .035, .014), (1, -.2, 0)),
    'lips': ((0, -.155, 1.349), (.028, .040, .011), (0, -1, 0)),
    'philtrum': ((0, -.155, 1.370), (.020, .040, .007), (0, 1, 0)),
    'underlip': ((0, -.150, 1.324), (.024, .040, .008), (0, 1, 0)),
    'temple': ((.100, -.060, 1.490), (.020, .050, .030), (1, 0, 0)),
    'forehead': ((0, -.130, 1.520), (.060, .060, .025), (0, -1, 0)),
    'ear': ((.130, .010, 1.430), (.022, .040, .045), (1, .2, 0)),
}


def sculpt(co, amounts):
    """Move the face about, in millimetres."""
    out = co.copy()
    for k, mm in amounts.items():
        c, r, d = (np.array(v, float) for v in SPOTS[k])
        d = d / np.linalg.norm(d) * mm / 1000
        for s in ((1, -1) if c[0] else (1,)):
            q = (co - c * [s, 1, 1]) / r
            k_ = np.exp(-(q * q).sum(1))
            out += k_[:, None] * d * [s, 1, 1]
    return out


PLAIN = dict(brow=5, socket=5, bridge=5, tip=9, wing=3, cheekbone=4, jaw=5, chin=4, lips=3.5, philtrum=1.5, underlip=2.5)


def head(build='plain', shape=None, face=None, width=1.0):
    """Head and neck, ready to paint: points, quads, weights. shape: millimetres on top of PLAIN."""
    import flesh
    b = flesh.body(build, 'm1591', face=face or flesh.FACE)
    co, q, w = sealed(b.co, b.quad, b.w)
    a = dict(PLAIN)
    for k, v in (shape or {}).items():
        a[k] = a.get(k, 0) + v
    co = sculpt(co, a)
    if width != 1:
        k = np.clip((co[:, 2] - 1.27) / .05, 0, 1)
        co[:, 0] *= 1 + (width - 1) * k
    up = w[:, [flesh.INDEX['head'], flesh.INDEX['neck_01']]].sum(1)
    ok = (up > .30) | ((co[:, 2] > 1.175) & (np.abs(co[:, 0]) < .10))
    f = q[np.array([all(ok[i] for i in r if i >= 0) for r in q])]
    f = main_piece(f, len(co))
    return tidy(co, f, w)


def part_of(build, names, cut=None):
    """Some of the low body: faces whose points belong mostly to these bones."""
    import flesh
    b = flesh.body(build, 'm1591')
    co, q, w = sealed(b.co, b.quad, b.w)
    k = w[:, [flesh.INDEX[n] for n in names]].sum(1)
    ok = k > .5 if cut is None else cut(co, k)
    f = q[np.array([all(ok[i] for i in r if i >= 0) for r in q])]
    return tidy(co, f, w)


# ---------------------------------------------------------------- places to paint on

def decal(P, F, W, middle, size, out=.0012, density=128):
    """The faces inside a rectangle seen from the front, cut exactly to it and lifted a hair's breadth.
    Returns points, triangles, weights and corner places 0..1 across the rectangle."""
    w, h = size[0] / density, size[1] / density
    lo = np.array([middle[0] - w / 2, middle[1] - h / 2])
    q = np.where(F[:, 3:] >= 0, F[:, 3:], F[:, :1])
    T = np.vstack([F[:, :3], np.hstack([F[:, :1], F[:, 2:3], q])[F[:, 3] >= 0]])
    n = np.zeros_like(P)
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    for k in range(3):
        np.add.at(n, T[:, k], fn)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    pts, tri, wts, uv, seen = [], [], [], [], {}
    for t, nn in zip(T, fn):
        if nn[1] > -.12 * np.linalg.norm(nn):
            continue
        poly = [np.concatenate([P[i] + n[i] * out, W[i]]) for i in t]
        for ax, k in ((0, 0), (2, 1)):
            for sgn, edge in ((1, lo[k]), (-1, lo[k] + (w, h)[k])):
                new = []
                for a, b in zip(poly, poly[1:] + poly[:1]):
                    da, db = sgn * (a[ax] - edge), sgn * (b[ax] - edge)
                    if da >= 0:
                        new.append(a)
                    if da * db < 0:
                        new.append(a + (b - a) * da / (da - db))
                poly = new
                if not poly:
                    break
            if not poly:
                break
        if len(poly) < 3:
            continue
        ids = []
        for p in poly:
            key = tuple(np.round(p[:3], 5))
            if key not in seen:
                seen[key] = len(pts)
                pts.append(p[:3])
                wts.append(p[3:])
            ids.append(seen[key])
        for i in range(1, len(ids) - 1):
            tr = (ids[0], ids[i], ids[i + 1])
            if len(set(tr)) == 3:
                tri.append(tr)
    Q, tri = np.array(pts), np.array(tri)
    a = np.linalg.norm(np.cross(Q[tri[:, 1]] - Q[tri[:, 0]], Q[tri[:, 2]] - Q[tri[:, 0]]), axis=1)
    tri = tri[a > 1e-9]
    use = np.unique(tri)
    new = np.zeros(len(Q), int)
    new[use] = np.arange(len(use))
    uv = np.stack([(Q[:, 0] - lo[0]) / w, (Q[:, 2] - lo[1]) / h], 1)
    return Q[use], new[tri], np.array(wts)[use], uv[tri]


def lay_flat(P, F):
    """Pattern places for a head: the face as one piece, the two sides, and the back, each laid flat
    and none of them with a join across the face."""
    import cloth as C
    q = np.where(F[:, 3:] >= 0, F[:, 3:], F[:, :1])
    G = np.hstack([F[:, :3], q])
    c = P[G].mean(1)
    a = np.degrees(np.arctan2(c[:, 0], -(c[:, 1] - .02)))
    ear = np.abs(c[:, 0]) > np.interp(c[:, 2], [1.30, 1.36, 1.40, 1.48, 1.52], [9, .115, .118, .124, 9])
    zone = np.where(np.abs(a) < 62, 0, np.where(np.abs(a) > 128, 3, np.where(a > 0, 1, 2)))
    zone = np.where(ear, np.where(c[:, 0] > 0, 4, 5), zone)
    zone = np.where((c[:, 2] < 1.285) & (c[:, 1] < .03) & (zone == 0), 6, zone)      # under the chin
    uv = np.zeros((len(F), 4, 2))
    for z in np.unique(zone):
        for m in _pieces(G, zone == z):
            uv[m] = C.flatten(P, G[m])[G[m]]
    return uv


def _pieces(G, mask):
    """A choice of faces as separate connected pieces."""
    ids = np.nonzero(mask)[0]
    par = {int(i): int(i) for i in np.unique(G[ids])}

    def root(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for f in G[ids]:
        for i in f[1:]:
            par[root(int(i))] = root(int(f[0]))
    r = np.array([root(int(f[0])) for f in G[ids]])
    return [ids[r == k] for k in np.unique(r)]


FINGERS = ('thumb', 'index', 'middle', 'ring', 'pinky')


def hand(build='plain', side='l', arm=.0):
    """A hand, and `arm` of the forearm above the wrist (0..1)."""
    import flesh
    names = [f'hand_{side}'] + [f'{f}_0{i}_{side}' for f in FINGERS for i in (1, 2, 3)]
    a, b = flesh.JOINTS[f'lowerarm_{side}']
    u = (b - a) / np.linalg.norm(b - a)

    def ok(co, k):
        t = (co - b) @ u
        mine = np.abs(co - b).max(1) < .30
        return mine & ((k > .5) | (t > -.022 - arm * .19)) & (np.sign(co[:, 0]) == (1 if side == 'l' else -1)) & (np.abs(co[:, 0]) > .30)
    return part_of(build, names, ok)


def hand_flat(P, F, side='l'):
    """Back of the hand and palm, as two pieces."""
    import cloth as C
    import flesh
    q = np.where(F[:, 3:] >= 0, F[:, 3:], F[:, :1])
    G = np.hstack([F[:, :3], q])
    n = np.cross(P[G[:, 2]] - P[G[:, 0]], P[G[:, 3]] - P[G[:, 1]])
    palm = flesh.HAND_AXES[:, 1] * ([1, 1, 1] if side == 'l' else [-1, 1, 1])
    z = n @ palm > 0
    uv = np.zeros((len(F), 4, 2))
    for k in (True, False):
        for m in _pieces(G, z == k):
            uv[m] = C.flatten(P, G[m])[G[m]]
    return uv


def chest(build='plain'):
    """What shows in an open collar: the bottom of the neck and the top of the chest."""
    return part_of(build, ['neck_01', 'spine_03', 'clavicle_l', 'clavicle_r'], lambda co, k: (co[:, 2] > 1.085) & (co[:, 2] < 1.27) & (np.abs(co[:, 0]) < .085) & (co[:, 1] < .035))


def one_piece(P, F):
    import cloth as C
    q = np.where(F[:, 3:] >= 0, F[:, 3:], F[:, :1])
    G = np.hstack([F[:, :3], q])
    uv = np.zeros((len(F), 4, 2))
    for m in _pieces(G, np.ones(len(F), bool)):
        uv[m] = C.flatten(P, G[m])[G[m]]
    return uv
