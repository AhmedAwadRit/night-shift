"""Shapes the true forms are made of: fur, wings, combs, limbs. Arrays only, no Blender.

One creature is one mesh. Every piece brings its own patch of texture, measured in pixels at
the house density, and its own bone weights. Nothing is unwrapped by a machine, so fur can be
painted hair by hair. look.py draws it in a second or two; build.py takes it into Blender.

The creature faces -Y, its left is +X, up is +Z, one unit is one floor tile."""
import contextlib
import math

import numpy as np

# ---------------------------------------------------------------- arithmetic


def V(*a):
    return np.array(a, float)


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def mix(a, b, t):
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def soft(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def turned(v, axis, deg):
    """v turned about an axis."""
    v, k, a = np.asarray(v, float), unit(axis), math.radians(deg)
    return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * np.asarray(v @ k)[..., None] * (1 - math.cos(a))


def along(ps, t):
    """Places on a smooth line through the given rows. t: 0..1, one or many. Any number of columns."""
    p = np.asarray(ps, float)
    n = len(p) - 1
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    one = np.ndim(t) == 0
    t = np.clip(np.atleast_1d(np.asarray(t, float)), 0, 1) * n
    i = np.clip(t.astype(int), 0, n - 1)
    f = (t - i)[:, None]
    a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
    r = .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
    return r[0] if one else r


def frames(P, up=(0, 0, 1)):
    """For each point of a line: which way it runs, and two directions across it that do not spin."""
    P = np.asarray(P, float)
    d = unit(np.gradient(P, axis=0))
    side = np.cross(d[0], np.asarray(up, float))
    side = unit(side if np.linalg.norm(side) > 1e-3 else np.cross(d[0], (0, 1, .01)))
    S = [side]
    for i in range(1, len(P)):
        S.append(unit(S[-1] - d[i] * (S[-1] @ d[i])))
    S = np.array(S)
    return d, S, np.cross(S, d)


def other(bone):
    """The same bone on the other side: arm_l, fore_l_2 and so on."""
    return bone[:-2] + '_r' if bone.endswith('_l') else bone.replace('_l_', '_r_')


def chain(names, stops):
    """Bone weights along a line: t -> {bone: w}, sliding from one bone to the next between stops.
    stops[i] is where names[i] is fully in charge."""
    s = np.asarray(stops, float)

    def w(t):
        if t <= s[0]:
            return {names[0]: 1.0}
        if t >= s[-1]:
            return {names[-1]: 1.0}
        i = int(np.searchsorted(s, t, 'right')) - 1
        f = float(soft((t - s[i]) / (s[i + 1] - s[i])))
        return {names[i]: 1 - f, names[i + 1]: f}
    return w


# ---------------------------------------------------------------- the collection

class Flesh:
    def __init__(self, density=128, seed=1):
        self.k = density
        self.rng = np.random.default_rng(seed)
        self.v, self.n, self.st, self.w = [], [], [], []
        self.f, self.fuv, self.fp, self.fm = [], [], [], []
        self.patches, self.shared, self.flip = [], {}, False
        self.name, self.piece = '', []  # which object each face belongs to: '' is the creature itself

    def part(self, name):
        """What follows is an object of its own, so the game can show or hide it."""
        self.name = name

    @contextlib.contextmanager
    def other_side(self):
        """Whatever is made inside comes out mirrored, on the _r bones."""
        self.flip = True
        yield
        self.flip = False

    def add(self, verts, faces, px, weight, kind, st=None, normals=None, mat=0, share=None, **info):
        """px: where each point sits on its patch, in pixels. st: two free numbers per point for the
        painter (usually across and along). weight: {bone: w}, one per point, or a function.
        share: pieces with the same name use one patch (left and right wing)."""
        verts, px = np.array(verts, float), np.array(px, float)
        keep = sorted({i for f in faces for i in f})
        if len(keep) < len(verts):  # points no face uses
            new = {i: k for k, i in enumerate(keep)}
            faces = [tuple(new[i] for i in f) for f in faces]
            weight = weight if isinstance(weight, dict) or callable(weight) else [weight[i] for i in keep]
            verts, px, st, normals = verts[keep], px[keep], None if st is None else np.asarray(st, float)[keep], None if normals is None else np.asarray(normals, float)[keep]
        lo = np.floor(px.min(0) + 1e-6)
        px = px - lo
        if normals is None:
            normals = np.zeros_like(verts)
            for f in faces:
                q = verts[list(f)]
                normals[list(f)] += sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(f) - 1))
        n = unit(normals)
        w = [weight] * len(verts) if isinstance(weight, dict) else [weight(p) for p in verts] if callable(weight) else list(weight)
        if self.flip:
            verts, n = verts * (-1, 1, 1), n * (-1, 1, 1)
            faces = [tuple(f)[::-1] for f in faces]
            w = [{other(b): x for b, x in q.items()} for q in w]
        a = len(self.v)
        if share and share in self.shared:
            pi = self.shared[share]
        else:
            pi = len(self.patches)
            self.patches.append(dict(w=max(1, int(math.ceil(px[:, 0].max() - 1e-6))), h=max(1, int(math.ceil(px[:, 1].max() - 1e-6))), kind=kind, off=lo, seed=pi, side=-1 if self.flip else 1, **info))
            if share:
                self.shared[share] = pi
        self.v += list(verts)
        self.n += list(n)
        self.st += list(np.asarray(st, float) if st is not None else np.zeros((len(verts), 2)))
        self.w += w
        for f in faces:
            self.f.append([a + i for i in f])
            self.fuv.append(px[list(f)])
            self.fp.append(pi)
            self.fm.append(mat)
            self.piece.append(self.name)
        return pi

    @property
    def tris(self):
        return sum(len(f) - 2 for f in self.f)

    def pack(self, pad=2, only=None):
        """Give every patch a place on the sheet: tallest first, lowest place along the skyline."""
        P = self.patches
        order = sorted(range(len(P)), key=lambda i: (-P[i]['h'], -P[i]['w']))
        area = sum((p['w'] + pad) * (p['h'] + pad) for p in P)
        for W, Hh in only or sorted(((1 << a, 1 << b) for a in range(5, 12) for b in range(5, 12) if abs(a - b) < 2), key=lambda t: (t[0] * t[1], -t[0])):
            if W * Hh < area * 1.01:
                continue
            sky, at = np.zeros(W, int), {}
            for i in order:
                ww = P[i]['w'] + pad
                if ww > W:
                    break
                tops = np.lib.stride_tricks.sliding_window_view(sky, ww).max(1)
                x = int(tops.argmin())
                y = int(tops[x])
                if y + P[i]['h'] + pad > Hh:
                    break
                sky[x:x + ww] = y + P[i]['h'] + pad
                at[i] = (x + pad // 2, y + pad // 2)
            if len(at) == len(P):
                for i, xy in at.items():
                    P[i]['at'] = xy
                self.size, self.used = (W, Hh), area / (W * Hh)
                return self.size
        raise SystemExit(f'the patches do not fit: {area} pixels')

    def arrays(self):
        """Triangles for drawing: points, shading directions, corners, their pixels, patch, material."""
        t, uv, pa, ma = [], [], [], []
        for f, q, p, m in zip(self.f, self.fuv, self.fp, self.fm):
            o = V(*self.patches[p].get('at', (0, 0)))
            for i in range(1, len(f) - 1):
                t.append((f[0], f[i], f[i + 1]))
                uv.append((q[0] + o, q[i] + o, q[i + 1] + o))
                pa.append(p)
                ma.append(m)
        return dict(v=np.array(self.v), n=np.array(self.n), st=np.array(self.st), t=np.array(t), uv=np.array(uv), patch=np.array(pa), mat=np.array(ma))


# ---------------------------------------------------------------- round things

class Tube:
    """A limb or a body: rows of (x, y, z, half width, half depth) joined smoothly.
    at(t, angle): the point, the way out, the way along. Angle 0 looks forwards (-Y), 90 to its left."""

    def __init__(self, rows, up=None, fine=60):
        self.rows = np.array([r if len(r) == 5 else (*r, r[3]) for r in rows], float)
        self.t = np.linspace(0, 1, fine)
        q = along(self.rows, self.t)
        self.c, self.r = q[:, :3], np.maximum(q[:, 3:], 1e-4)
        self.d = unit(np.gradient(self.c, axis=0))
        if up is None:  # a body: its width stays level
            self.x = unit(V(1, 0, 0) - self.d * self.d[:, :1])
            self.y = np.cross(self.d, self.x)
            self.y *= np.sign(self.y[:, 1:2] + 1e-9) * 1.0
        else:
            _, self.x, self.y = frames(self.c, up)
        self.L = float(np.linalg.norm(np.diff(self.c, axis=0), axis=1).sum())

    def _mid(self, a, t):
        return V(*[np.interp(t, self.t, a[:, k]) for k in range(a.shape[1])])

    def at(self, t, deg):
        a = math.radians(deg)
        c, r, x, y, d = (self._mid(q, t) for q in (self.c, self.r, self.x, self.y, self.d))
        s, k = math.sin(a), -math.cos(a)
        e = .5 / len(self.t)
        slope = (self._mid(self.r, min(1, t + e)) - self._mid(self.r, max(0, t - e))) / (2 * e * self.L)
        n = unit(x * s / r[0] + y * k / r[1])
        grow = abs(s) * slope[0] + abs(k) * slope[1]
        return c + x * s * r[0] + y * k * r[1], unit(n - d * grow), d


def skin(fl, tube, ts, weight, kind='core', seg=12, mat=0, ends=(True, True), **info):
    """The bare surface of a tube. ts: where its rings go. weight(t) or {bone: w}."""
    v, n, px, st, w, f = [], [], [], [], [], []
    ts = np.asarray(ts, float)
    for i, t in enumerate(ts):
        r = tube._mid(tube.r, t)
        g = math.tau * r.mean() * fl.k
        for k in range(seg + 1):
            p, m, _ = tube.at(t, 180 + 360 * k / seg)
            v.append(p)
            n.append(m)
            px.append(((k / seg - .5) * g, t * tube.L * fl.k))
            st.append((k / seg, t))
            w.append(weight(t) if callable(weight) else weight)
        if i:
            p, q = (i - 1) * (seg + 1), i * (seg + 1)
            f += [(p + k, p + k + 1, q + k + 1, q + k) for k in range(seg)]
    for e, (t, want) in enumerate(((ts[0], ends[0]), (ts[-1], ends[1]))):
        if want:
            a, c = (0 if e == 0 else (len(ts) - 1) * (seg + 1)), len(v)
            r = tube._mid(tube.r, t).mean()
            o = tube._mid(tube.d, t) * (-1 if e == 0 else 1)
            v.append(tube._mid(tube.c, t) + o * r * .4)
            n.append(o)
            px.append((0, t * tube.L * fl.k + (-1 if e == 0 else 1) * r * fl.k * .6))
            st.append((.5, t))
            w.append(weight(t) if callable(weight) else weight)
            f += [(a + k + 1, a + k, c) if e == 0 else (a + k, a + k + 1, c) for k in range(seg)]
    q = np.array(v)[list(f[seg // 4])]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ n[f[seg // 4][0]] < 0:
        f = [t[::-1] for t in f]
    return fl.add(v, f, px, w, kind, st, n, mat, L=tube.L, **info)


def hose(fl, P, r, weight, kind='hose', seg=5, flat=1.0, up=(0, 0, 1), mat=0, root=False, tip=True, **info):
    """A thin round thing: a stalk, a claw, a tongue. r: a radius for each point; 0 makes a point.
    weight: {bone: w} or a function of how far along, 0..1."""
    P = np.asarray(P, float)
    r = np.full(len(P), r, float) if np.ndim(r) == 0 else np.asarray(r, float)
    d, S, U = frames(P, up)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    v, n, px, st, w, f = [], [], [], [], [], []
    a = np.linspace(0, math.tau, seg + 1)
    for i in range(len(P)):
        for k in range(seg + 1):
            c, s = math.cos(a[k]), math.sin(a[k])
            v.append(P[i] + (S[i] * c + U[i] * s * flat) * max(r[i], 1e-4))
            n.append(S[i] * c * flat + U[i] * s)
            px.append(((k / seg - .5) * max(math.tau * r[i] * (1 + flat) / 2 * fl.k, 1.5), L[i] * fl.k))
            st.append((k / seg, L[i] / L[-1]))
            w.append(weight(L[i] / L[-1]) if callable(weight) else weight)
        if i:
            p, q = (i - 1) * (seg + 1), i * (seg + 1)
            f += [(p + k, p + k + 1, q + k) if r[i] < 1e-3 else (p + k, q + k + 1, q + k) if r[i - 1] < 1e-3 else (p + k, p + k + 1, q + k + 1, q + k) for k in range(seg)]
    for e, want in ((0, root), (len(P) - 1, tip)):
        if want and r[e] >= 1e-3:
            a0, c, s = e * (seg + 1), len(v), -1 if e == 0 else 1
            v.append(P[e] + d[e] * s * r[e] * .6)
            n.append(d[e] * s)
            px.append((0, L[e] * fl.k + s * max(1, r[e] * fl.k * .6)))
            st.append((.5, L[e] / L[-1]))
            w.append(weight(L[e] / L[-1]) if callable(weight) else weight)
            f += [(a0 + k + 1, a0 + k, c) if e == 0 else (a0 + k, a0 + k + 1, c) for k in range(seg)]
    q = np.array(v)[list(f[seg // 2])]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ n[f[seg // 2][0]] < 0:
        f = [t[::-1] for t in f]
    return fl.add(v, f, px, w, kind, st, n, mat, L=L[-1], **info)


def dome(fl, at, look, r, weight, kind='eye', rings=5, seg=12, deep=1.0, up=(0, 0, 1), cover=100, mat=0, **info):
    """A bulge: an eye. look: the way it faces. cover: how far round it goes, in degrees from the
    middle. Painted flat on, so st is (across, up) from -1 to 1."""
    look = unit(look)
    x = unit(np.cross(np.asarray(up, float) if abs(look @ unit(up)) < .98 else V(0, 1, 0), look))
    y = np.cross(look, x)
    v, n, st = [np.asarray(at, float) + look * r * deep], [look], [(0, 0)]
    for i in range(1, rings + 1):
        a = math.radians(cover) * i / rings
        for k in range(seg):
            b = math.tau * k / seg
            o = x * math.cos(b) * math.sin(a) + y * math.sin(b) * math.sin(a)
            v.append(np.asarray(at, float) + o * r + look * math.cos(a) * r * deep)
            n.append(unit(o + look * math.cos(a) / deep))
            st.append((math.cos(b) * i / rings, math.sin(b) * i / rings))
    f = [(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)]
    for i in range(rings - 1):
        p, q = 1 + i * seg, 1 + (i + 1) * seg
        f += [(p + k, q + k, q + (k + 1) % seg, p + (k + 1) % seg) for k in range(seg)]
    px = np.array(st) * (1, -1) * r * fl.k * math.radians(cover) * .92
    return fl.add(v, f, px, weight, kind, st, n, mat, **info)


# ---------------------------------------------------------------- fur

def tuft(fl, root, out, flow, L, W, weight, kind='tuft', lift=.35, drop=.25, big=True, smooth=.6, down=(0, 0, -1), aim=None, mat=0, **info):
    """One lock of hair: a strip, ridged down the middle and bent by its weight. Its ragged end is
    cut out by the painter (Coat.locks), so it can be as fine as the pixels allow. out: away from
    the skin. flow: the way the fur lies. lift: 0 lies flat, 1 stands straight out. drop: how much
    the end gives in to its weight. smooth: how far it takes its shading from the skin below.
    aim: grow exactly this way, whatever flow and lift say."""
    out, flow = unit(out), unit(flow)
    flow = unit(flow - out * (flow @ out)) if abs(flow @ out) < .98 else flow
    side = unit(np.cross(flow, out)) if abs(flow @ out) < .98 else unit(np.cross(flow, (0, 0, 1)))
    d0 = unit(flow * (1 - lift) + out * lift) if aim is None else unit(aim)
    if aim is not None and abs(d0 @ out) < .98:
        side = unit(np.cross(d0, out))
    d1 = unit(d0 * (1 - drop) + np.asarray(down, float) * drop + flow * .25)
    rows = (0, .4, .74, 1) if big else (0, .55, 1)
    wide = (.86, 1., 1., .9) if big else (.9, 1., .92)
    v, n, st, px = [], [], [], []
    p, last, wpx = np.asarray(root, float) - out * W * .12, 0, max(4, round(W * fl.k))
    for t, k in zip(rows, wide):
        d = unit(mix(d0, d1, t))
        p = p + d * (t - last) * L
        last = t
        up = unit(np.cross(side, d))
        up = up if up @ out > -.2 else -up
        for s in (-1, 0, 1):
            v.append(p + side * s * W * k / 2 + up * (W * .22 * (1 - t * .8) if s == 0 else 0))
            n.append(unit(mix(unit(up + side * s * .8), out, smooth)))
            st.append((s, t))
            px.append(((s * k + 1) * wpx / 2, t * L * fl.k))
    f = []
    for i in range(len(rows) - 1):
        a, b = i * 3, i * 3 + 3
        f += [(a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1)]
    q = np.array(v)[list(f[0])]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ n[1] < 0:
        f = [t[::-1] for t in f]
    return fl.add(v, f, px, weight, kind, st, n, mat, L=L, W=W, n=max(2, round(wpx / 3.3)), **info)


def pelt(fl, tube, rows, weight, kind='tuft', arc=(0, 360), flow=None, rough=.18, mess=0.0, stagger=True, **info):
    """Rows of locks laid like roof tiles down a tube. rows: dicts with t, n, L, W and anything tuft()
    takes. flow(t, angle, out, along) may turn the fur. mess: how far, in units, each lock may stray
    from its row; about the distance between rows makes a coat, 0 makes rings."""
    g = fl.rng
    for ri, r in enumerate(rows):
        r = dict(r)
        t, n, L, W = r.pop('t'), r.pop('n'), r.pop('L'), r.pop('W')
        lo, hi = r.pop('arc', arc)
        whole = hi - lo >= 359
        for i in range(n):
            a = lo + (hi - lo) * ((i + (.5 if stagger and ri % 2 else 0)) / n if whole else (i + .5) / n) + g.uniform(-.5, .5) * (hi - lo) / n * rough * 2
            tt = float(np.clip(t + g.uniform(-.5, .5) * (rough * W * 2 + mess) / tube.L, 0, 1))
            p, out, d = tube.at(tt, a)
            fw = flow(tt, a, out, d) if flow else d
            fw = turned(fw, out, g.uniform(-1, 1) * rough * 60 + 11 * math.sin(math.radians(a) * 3 + t * 17))
            opt = dict(info, **r)
            grow = opt.pop('grow', None)
            l = L * g.uniform(1 - rough * 1.3, 1 + rough * 1.3) * (grow(a) if grow else 1)
            tuft(fl, p, out, fw, l, W * g.uniform(1 - rough, 1 + rough * .6), weight(tt) if callable(weight) else weight, kind, t=tt, a=a % 360, row=ri, **opt)


# ---------------------------------------------------------------- combs

def comb(fl, P, reach, weight, face, kind='tooth', pairs=14, start=.08, fold=(34, -34), forward=.35, width=.019, curl=.3, shift=0.0, mat=0, **info):
    """One layer of teeth on both sides of a feathered antenna. P: the stalk. reach(t): how long the
    teeth are there. fold: how far each side is folded out of the flat, so the comb never vanishes
    edge-on. face: the way its flat looks. shift: half a step makes a second layer fill the gaps."""
    P = np.asarray(P, float)
    ts = np.linspace(start, .97, pairs) + shift * (.97 - start) / (pairs - 1)
    L = np.linspace(0, 1, len(P))
    d, _, _ = frames(P)
    face = np.asarray(face, float)
    for t in ts:
        if t > 1:
            continue
        c = V(*[np.interp(t, L, P[:, k]) for k in range(3)])
        e = unit(V(*[np.interp(t, L, d[:, k]) for k in range(3)]))
        f = unit(face - e * (face @ e))
        across = np.cross(e, f)
        for s, o in ((1, fold[0]), (-1, fold[1])):
            l = reach(t)
            if l < .014:
                continue
            out = unit(turned(across * s, e, o))
            b = c + unit(out + e * forward) * l * .55
            z = b + unit(out * (1 - curl) + e * (forward + curl)) * l * .45
            w = width * (.6 + .4 * min(1, l / .09))
            v = [c - e * w / 2, c + e * w / 2, b + e * w * .45, b - e * w * .45, z]
            nn = np.cross(out, e)
            nn = nn if nn @ f > 0 else -nn
            fs = [(0, 1, 2, 3), (3, 2, 4)]
            if np.cross(v[1] - v[0], v[2] - v[0]) @ nn < 0:
                fs = [q[::-1] for q in fs]
            fl.add(v, fs, [(0, 0), (2, 0), (2, l * .55 * fl.k), (0, l * .55 * fl.k), (1, l * fl.k)], weight(t) if callable(weight) else weight, kind, [(0, 0), (1, 0), (1, .55), (0, .55), (.5, 1)], np.tile(unit(nn * .7 + f * .5), (5, 1)), mat, t=t, **info)


# ---------------------------------------------------------------- wings

class Wing:
    """A membrane stretched on veins, drawn flat first. veins: (root, bend, tip) leading edge first,
    x outwards from the hinge, z up. rows: how far out each line of points lies, 0..1.
    scallop: how far the edge draws in between two veins, in units. sub: columns in each cell.
    tear: (cell, how far in it reaches 0..1) cuts one notch."""

    def __init__(self, veins, rows, sub=2, scallop=.02, tear=None):
        self.veins = [tuple(V(*p) for p in v) for v in veins]
        n = len(veins)
        self.rows = np.asarray(rows, float)
        sub = [sub] * (n - 1) if np.ndim(sub) == 0 else list(sub)
        dip = [scallop] * (n - 1) if np.ndim(scallop) == 0 else list(scallop)
        self.a = [0.0]
        for i in range(n - 1):
            self.a += [i + (j + 1) / sub[i] for j in range(sub[i])]
        self.a = np.array(self.a)
        self.xz = np.zeros((len(self.rows), len(self.a), 2))
        self.cell = np.zeros(len(self.a))
        for j, a in enumerate(self.a):
            i = min(int(a), n - 2)
            f = a - i
            self.cell[j] = 4 * f * (1 - f)
            long = np.linalg.norm(mix(self.veins[i][2] - self.veins[i][0], self.veins[i + 1][2] - self.veins[i + 1][0], f))
            r = self.rows * (1 - dip[i] * self.cell[j] / long)
            if tear and i == tear[0] and abs(f - .5) < .01:
                r = np.minimum(r, tear[1] * (.55 + .45 * self.rows))
            self.xz[:, j] = mix(self.vein(i, r), self.vein(i + 1, r), f)

    def vein(self, i, r):
        p, c, q = self.veins[i]
        r = np.asarray(r, float)[:, None]
        return p * (1 - r) ** 2 + 2 * c * r * (1 - r) + q * r ** 2


def hung(xz, root, lift=0, sweep=(40, 12), reach=.45, lean=18, camber=0.0, cup=0.0):
    """Hang the flat of a wing on the body (left side). lift: tip raised, in degrees. sweep: how far
    back it points at the hinge and at the tip. lean: top tipped backwards. camber: bulge along the
    wing. cup: the lower edge curls forward."""
    q = np.asarray(xz, float)
    a = math.radians(lift)
    x, z = q[..., 0] * math.cos(a) - q[..., 1] * math.sin(a), q[..., 0] * math.sin(a) + q[..., 1] * math.cos(a)
    X = np.linspace(-.3, 1.4, 341)
    s = np.radians(sweep[1] + (sweep[0] - sweep[1]) * (1 - soft(X / reach)))
    gx, gy = np.cumsum(np.cos(s)) * .005, np.cumsum(np.sin(s)) * .005
    gx, gy = gx - np.interp(0, X, gx), gy - np.interp(0, X, gy)
    px, py = np.interp(x, X, gx), np.interp(x, X, gy)
    py = py + camber * np.sin(np.clip(x / .9, 0, 1) * math.pi) - cup * np.clip(-z - .2, 0, 1) ** 2
    b = math.radians(lean)
    return np.stack([px, py * math.cos(b) + z * math.sin(b), z * math.cos(b) - py * math.sin(b) * .35], -1) + np.asarray(root, float)


def membrane(fl, wing, place, weight, thick=(.012, .003), sag=.01, kind='wing', mats=(0, 0), rows=None, share=None, **info):
    """Both faces of a wing. place: flat (x, z) to the world, for the left side. rows: (first, last)
    line of points to use, for an edge made of something else. weight(r, a, xz) -> {bone: w}."""
    lo, hi = rows or (0, len(wing.rows))
    xz = wing.xz[lo:hi]
    p = place(xz)
    n = unit(np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0)))
    if n[len(n) // 2, len(wing.a) // 2, 1] < 0:
        n = -n
    r = wing.rows[lo:hi, None]
    C, R = len(wing.a), hi - lo
    edge = np.minimum(1, np.minimum(np.arange(C), np.arange(C)[::-1]))[None]
    t = (thick[0] * (1 - r) ** 1.6 + thick[1] * (1 - r ** 6)) * edge
    mid = p - n * (sag * wing.cell[None] * np.sin(np.pi * np.clip(r, 0, 1) ** .8))[..., None]
    w = [weight(wing.rows[lo + i], wing.a[j], xz[i, j]) for i in range(R) for j in range(C)]
    st = [(wing.a[j], wing.rows[lo + i]) for i in range(R) for j in range(C)]
    px = np.stack([xz[..., 0], -xz[..., 1]], -1).reshape(-1, 2) * fl.k
    quads = [(i * C + j, i * C + j + 1, (i + 1) * C + j + 1, (i + 1) * C + j) for i in range(R - 1) for j in range(C - 1)]
    out = []
    for face, m in ((1, mats[0]), (-1, mats[1])):
        v = (mid + n * (t * face)[..., None]).reshape(-1, 3)
        nn = (n * face).reshape(-1, 3)
        q = quads[len(quads) // 2]
        good = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]) @ nn[q[0]] > 0
        out.append(fl.add(v, quads if good else [f[::-1] for f in quads], px, w, kind, st, nn, m, share=f'{share}{face}' if share else None, face=face, **info))
    return out


# ---------------------------------------------------------------- flat things

def slab(fl, q, weight, kind='slab', mat=0, back=False, dark=False, **info):
    """Four corners, turned the way the thumb of the right hand says. st: -1..1 across and up.
    dark: it shades as if it looked up, so the faint sheen of the floor does not turn black to grey."""
    q = np.asarray(q, float)
    w, h = np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[3] - q[0])
    n = unit(np.cross(q[1] - q[0], q[3] - q[0]))
    n = unit(n * .30 + V(0, .3, 1) * .7) if dark else n
    px = np.array([(0, h), (w, h), (w, 0), (0, 0)]) * fl.k
    st = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    fl.add(q, [(0, 1, 2, 3)], px, weight, kind, st, np.tile(n, (4, 1)), mat, wide=w, high=h, **info)
    if back:
        fl.add(q, [(3, 2, 1, 0)], px, weight, kind, st, np.tile(-n, (4, 1)), mat, wide=w, high=h, **info)


def ring(w, h, r=(.05, .05), m=3, n=3):
    """Once round a box with round corners, as (across, up) about its middle. r: top corners, bottom ones.
    Starts low on the right and goes up, over, down, and back: see sides()."""
    (a, b), x, y = (r if np.ndim(r) else (r, r)), w / 2, h / 2
    lines = (((x, b - y), (x, y - a)), ((x - a, y), (a - x, y)), ((-x, y - a), (-x, b - y)), ((b - x, -y), (x - b, -y)))
    turns_ = (((x - a, y - a), a, 0), ((a - x, y - a), a, 90), ((b - x, b - y), b, 180), ((x - b, b - y), b, 270))
    o = []
    for (p, q), (c, k, deg) in zip(lines, turns_):
        o += [mix(p, q, i / m) for i in range(m + 1)]
        o += [np.array(c) + k * np.array([math.cos(math.radians(deg + 90 * i / n)), math.sin(math.radians(deg + 90 * i / n))]) for i in range(1, n)]
    return np.array(o + o[:1])


def sides(m=3, n=3):
    """Which columns of a ring() are its right, its top with both corners, its left, its bottom with both."""
    k = m + n
    return dict(right=slice(0, m + 1), top=slice(m, 2 * k + 1), left=slice(2 * k, 2 * k + m + 1), base=slice(2 * k + m, 4 * k + 1))


def grid(fl, P, weight, kind, inside=None, px=None, mat=0, normals=None, **info):
    """A surface given as rows of points. inside: a point (or one for every row) it looks away from.
    weight: {bone: w}, rows of those, or a function of (point, across -1..1, along 0..1). st: the same two
    numbers."""
    P = np.asarray(P, float)
    R, C = P.shape[:2]
    n = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))) if normals is None else np.asarray(normals, float)
    if inside is not None:
        o = np.broadcast_to(np.asarray(inside, float).reshape(-1, 1, 3), (R, 1, 3))
        if ((P - o) * n).sum(-1).mean() < 0:
            n = -n
    gap = lambda q, ax: np.linalg.norm(np.diff(q, axis=ax), axis=-1)
    u = np.concatenate([np.zeros((R, 1)), np.cumsum(gap(P, 1), 1)], 1)
    v = np.concatenate([np.zeros((1, C)), np.cumsum(gap(P, 0), 0)], 0)
    s, t = (u / np.maximum(u[:, -1:], 1e-9)) * 2 - 1, v / np.maximum(v[-1:], 1e-9)
    if px is None:
        px = np.stack([u - u[:, -1:] / 2, -np.broadcast_to(v.mean(1, keepdims=True), v.shape)], -1)
    quads = [(i * C + j, i * C + j + 1, (i + 1) * C + j + 1, (i + 1) * C + j) for i in range(R - 1) for j in range(C - 1)]
    V_, N_ = P.reshape(-1, 3), n.reshape(-1, 3)
    good = sum(np.cross(V_[q[1]] - V_[q[0]], V_[q[3]] - V_[q[0]]) @ N_[q[0]] for q in quads) > 0
    st = np.stack([s, t], -1).reshape(-1, 2)
    w = weight if isinstance(weight, dict) else [weight(p, *q) for p, q in zip(V_, st)] if callable(weight) else [q for row in weight for q in row]
    return fl.add(V_, quads if good else [q[::-1] for q in quads], np.asarray(px).reshape(-1, 2) * fl.k, w, kind, st, N_, mat, **info)


def both(fl, P, weight, u, v, thin=.0035, **info):
    """A sheet of paper or cloth with its two faces, `front` and `back`. P: rows from below, columns from its
    right to its left. u, v: where each point was when it lay flat. weight(u, v): who carries it."""
    n = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
    w = [[weight(a, b) for a, b in zip(*r)] for r in zip(u, v)]
    grid(fl, P + n * thin, w, 'front', normals=n, px=np.stack([u, -v], -1), **info)
    grid(fl, (P - n * thin)[:, ::-1], [r[::-1] for r in w], 'back', normals=-n[:, ::-1], px=np.stack([-u, -v], -1)[:, ::-1], **info)


def block(fl, mid, size, weight, kind='block', turn=0, mat=0, skip='', M=None, **info):
    """A box. turn: about Z. M: or any 3x3 turn. skip: sides to leave out, of 'front back left right
    top base'. Every side is a slab of its own with its name as `face`."""
    M = turned(np.eye(3), (0, 0, 1), turn).T if M is None else np.asarray(M)
    x, y, z = V(*size) / 2
    for side, q in dict(front=((-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z)), back=((x, y, -z), (-x, y, -z), (-x, y, z), (x, y, z)),
                        left=((x, -y, -z), (x, y, -z), (x, y, z), (x, -y, z)), right=((-x, y, -z), (-x, -y, -z), (-x, -y, z), (-x, y, z)),
                        top=((-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)), base=((-x, y, -z), (x, y, -z), (x, -y, -z), (-x, -y, -z))).items():
        if side not in skip.split():
            slab(fl, np.array(q) @ M.T + V(*mid), weight, kind, mat, face=side, **info)


# ---------------------------------------------------------------- flowing shapes: water, stone, ice

def blend(a, b, k):
    """Two distances run together: k is how wide the join is, as in two drops that touch."""
    h = np.clip(.5 + .5 * (b - a) / np.maximum(k, 1e-6), 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def ball(p, at, r):
    """How far each point is from an egg."""
    q = (p - V(*at)) / np.broadcast_to(np.asarray(r, float), 3)
    a = np.linalg.norm(q, axis=-1)
    return (a - 1) * a / (np.linalg.norm(q / np.broadcast_to(np.asarray(r, float), 3), axis=-1) + 1e-9)


def limb(p, rows, fine=16):
    """How far each point is from a bent round limb. rows: (x, y, z, r). Also where along it, 0..1.
    More than a hand away it only says `far`."""
    q = along(rows, np.linspace(0, 1, fine))
    lo, hi = (q[:, :3] - q[:, 3:]).min(0) - .12, (q[:, :3] + q[:, 3:]).max(0) + .12
    near = ((p > lo) & (p < hi)).all(-1)
    p = p[near]
    best, where = np.full(len(p), 9.), np.zeros(len(p))
    for i in range(fine - 1):
        a, b = q[i, :3], q[i + 1, :3]
        o, e = p - a, b - a
        h = np.clip(o @ e / (e @ e + 1e-12), 0, 1)
        o = o - h[:, None] * e
        d = np.sqrt((o * o).sum(-1)) - (q[i, 3] + h * (q[i + 1, 3] - q[i, 3]))
        m = d < best
        where[m] = ((i + h) / (fine - 1))[m]
        best[m] = d[m]
    d, t = np.full(near.shape, .5), np.zeros(near.shape)
    d[near], t[near] = best, where
    return d, t


def nets(field, lo, hi, cell, level=0.0, turns=2):
    """The surface where field(points) == level, in even squares: points, ways out, faces (outside
    is where the face looks). Good for whatever flows; hair and wings are better laid by hand."""
    lo, hi = V(*lo), V(*hi)
    n = np.ceil((hi - lo) / cell).astype(int) + 1
    g = np.stack(np.meshgrid(*[lo[a] + np.arange(n[a]) * cell for a in range(3)], indexing='ij'), -1)
    F = field(g) - level
    got, at = np.zeros(n - 1, int), np.zeros((*(n - 1), 3))
    near = [(0, 0), (1, 0), (0, 1), (1, 1)]
    edges = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        A = np.take(F, range(n[a] - 1), a)
        B = np.take(F, range(1, n[a]), a)
        cross = (A < 0) != (B < 0)
        t = np.where(cross, A / np.where(cross, A - B, 1), 0)
        P = np.take(g, range(n[a] - 1), a).copy()
        P[..., a] += t * cell
        edges.append((cross, A < 0))
        for u, w in near:  # this edge touches four boxes
            s = [slice(None)] * 3
            s[b], s[c] = slice(u, n[b] - 1 + u), slice(w, n[c] - 1 + w)
            m = cross[tuple(s)]
            got += m
            at += np.where(m[..., None], P[tuple(s)], 0)
    on = got > 0
    num = np.full(n - 1, -1)
    num[on] = np.arange(on.sum())
    v = at[on] / got[on][:, None]
    f = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        cross, inside = edges[a]
        i = np.argwhere(cross)
        i = i[(i[:, b] > 0) & (i[:, c] > 0) & (i[:, b] < n[b] - 1) & (i[:, c] < n[c] - 1)]
        o = np.eye(3, dtype=int)
        q = np.stack([num[tuple((i - x).T)] for x in (o[b] + o[c], o[c], 0 * o[b], o[b])], 1)
        back = ~inside[tuple(i.T)]
        q[back] = q[back][:, ::-1]
        f.append(q)
    e = cell * .2
    def slope(p):
        return np.stack([(field(p + e * k) - field(p - e * k)) / (2 * e) for k in np.eye(3)], -1)
    for _ in range(turns):
        d = slope(v)
        v = v - np.clip((field(v) - level) / np.maximum((d * d).sum(-1), .05), -cell, cell)[:, None] * d
    return v, unit(slope(v)), np.concatenate(f)


def clothe(fl, v, n, f, chart, weight, kind, inside=False, mat=0, keep=None, density=None, **info):
    """Give a surface from nets() its places on the sheet. chart(points) -> which piece (a number),
    and where on it: (turn 0..1 or a length, length), in units. A turn closes on itself, so it is cut
    where a face would cross. inside: seen from within, as the far wall of a bottle is; its normals go on
    looking outwards, or the house's sheen turns dark water grey. weight(points) -> a list of {bone: w}."""
    k = density or fl.k
    f = np.asarray(f)
    if keep is not None:
        f = f[keep(v[f].mean(1))]
    if inside:
        f = f[:, ::-1]
    who, u, h, around_ = chart(v[f].mean(1))
    for c in np.unique(who):
        q = f[who == c]
        r = around_[who == c][:, None]
        p = v[q]
        _, uu, hh, _ = chart(p.reshape(-1, 3), np.repeat(who[who == c], q.shape[1]))
        uu, hh = uu.reshape(q.shape), hh.reshape(q.shape)
        mid = u[who == c][:, None]
        uu = np.where(r > 0, mid + (uu - mid + r / 2) % np.maximum(r, 1e-9) - r / 2, uu)
        px = np.stack([uu, hh], -1) * k
        key = np.concatenate([q[..., None], np.round(px * 8).astype(int)], -1).reshape(-1, 3)
        one, back = np.unique(key, axis=0, return_inverse=True)
        back = back.reshape(q.shape)
        first = np.zeros(len(one), int)
        first[back.reshape(-1)] = np.arange(back.size)
        i = one[:, 0]
        fl.add(v[i], [tuple(x) for x in back], px.reshape(-1, 2)[first], weight(v[i]), kind, None, n[i], mat, piece=int(c), **info)

