"""How the products are made: shapes that bring their own label areas, paint, and a quick look.

Plain Python and numpy, so a product can be drawn, painted and looked at in a few seconds
without starting Blender. Blender only writes the finished .glb and .blend: see ship.py.

    T = Thing('salt')
    T.lathe('tub', [(0, 0, 'under'), (.08, 0, 'wall'), (.08, .28, 'top'), (0, .28)], seg=12)
    c = T.coat()                            # packs the areas and measures every texel
    p = c['wall']                           # a pix.Pix: draw on it. The front is in its middle
    p.rect(0, 0, p.w, p.h, ('water', 2))
    c.finish()                              # shade it, spread the edges, done

An area ("isle") is a rectangle of whole texels, 128 to a unit, y running down as in Pix. Every
area starts on a multiple of four, so a mark that starts on a multiple of four inside its area
is still there when the picture is drawn at half or quarter size, as it is in play.

Front is -Y, right is +X, up is +Z, as everywhere. Walls of round things are unrolled with the
seam at the back, so the middle of the picture is the front."""
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'art' / 'lib'))
from pix import BAYER, RAMP, Pix, rgb  # noqa: E402

D = 128
LIGHT = np.array([-.12, -.3, .946])
LIGHT = LIGHT / np.linalg.norm(LIGHT)

# Between the house ramps, for the few things that have to be told from everything else.
RAMP.setdefault('rose', '#3f1826 #75304a #ad4f6b #d77a90 #eeaab4 #fbdcd9'.split())
RAMP.setdefault('brine', '#26300f #4a5a1a #758227 #a0a83a #c8cb62 #e6e6a0'.split())
RAMP.setdefault('foil', '#2b3a44 #566a76 #8799a4 #b4c4cb #dbe8ea #f8fffb'.split())
RAMP.setdefault('sun', '#6b3d0c #b4730f #e3a417 #ffc629 #ffdf6b #fff3b8'.split())


def turn_by(turn=0.0, tilt=0.0, roll=0.0, at=(0, 0, 0)):
    """Degrees about z, then x, then y, and a place: how a part is put where it belongs."""
    a, b, c = (math.radians(v) for v in (turn, tilt, roll))
    Z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    X = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    Y = np.array([[math.cos(c), 0, math.sin(c)], [0, 1, 0], [-math.sin(c), 0, math.cos(c)]])
    M = np.eye(4)
    M[:3, :3] = Z @ X @ Y
    M[:3, 3] = at
    return M


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def noise(p, scale=1.0, seed=0):
    """Smooth value noise in space, 0..1. The same as in art/lib/paint.py."""
    q = np.asarray(p, float) / scale + seed * 17.13
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = 0
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2 & 1])
        k = i + o
        h = (k[..., 0] * 374761393 + k[..., 1] * 668265263 + k[..., 2] * 2147483647 + seed * 144665) & 0xffffffff
        h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
        out = out + ((h ^ (h >> 16)) & 0xffff) / 65535 * np.prod(np.where(o, f, 1 - f), -1)
    return out


# ---------------------------------------------------------------- shapes

class Thing:
    def __init__(self, name, smooth=40):
        self.name, self.smooth = name, smooth
        self.V, self.F, self.isle = [], [], {}
        self.label = None                       # ((x, y, z), turn, tilt): where a barcode is

    def area(self, name, w, h):
        """A rectangle of the picture. Asking again for the same name shares it."""
        if name not in self.isle:
            self.isle[name] = (max(1, int(round(w))), max(1, int(round(h))))
        return self.isle[name]

    def add(self, pts, M=None, warp=None):
        pts = np.asarray(pts, float).reshape(-1, 3)
        if warp is not None:
            pts = warp(pts.copy())
        if M is not None:
            pts = pts @ M[:3, :3].T + M[:3, 3]
        k = len(self.V)
        self.V += list(pts)
        return k

    def face(self, isle, ids, uv, glass=False):
        self.F.append((tuple(ids), tuple((float(a), float(b)) for a, b in uv), isle, glass))

    # ............................................. flat pieces

    def panel(self, name, corner, right, up, w=None, h=None, glass=False, M=None, warp=None, nu=1, nv=1, like=None):
        """A flat sheet from its bottom left corner. nu, nv: cut into that many, to be bent."""
        o, r, u = (np.asarray(v, float) for v in (corner, right, up))
        w, h = self.area(like or name, w or np.linalg.norm(r) * D, h or np.linalg.norm(u) * D)
        pts = [o + r * i / nu + u * j / nv for j in range(nv + 1) for i in range(nu + 1)]
        k = self.add(pts, M, warp)
        n = nu + 1
        for j in range(nv):
            for i in range(nu):
                a = k + j * n + i
                self.face(like or name, (a, a + 1, a + n + 1, a + n), [(w * (i + x) / nu, h * (1 - (j + y) / nv)) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))], glass)
        return self

    def flat(self, name, pts, faces, right, up, glass=False, M=None, warp=None, like=None):
        """Any flat outline, seen straight on. faces index pts, counter-clockwise from outside."""
        P = np.asarray(pts, float)
        r, u = (np.asarray(v, float) / np.linalg.norm(v) for v in (right, up))
        a, b = P @ r, P @ u
        w, h = self.area(like or name, (a.max() - a.min()) * D, (b.max() - b.min()) * D)
        kx, ky = w / max(1e-9, a.max() - a.min()), h / max(1e-9, b.max() - b.min())
        k = self.add(P, M, warp)
        for f in faces:
            self.face(like or name, [k + i for i in f], [((a[i] - a.min()) * kx, (b.max() - b[i]) * ky) for i in f], glass)
        return self

    def prism(self, name, outline, depth, y=0.0, glass=False, M=None, warp=None, back=True, rim=True):
        """An outline in x and z (counter-clockwise from the front) with a thickness, its front at y."""
        n = len(outline)
        F = [(a, y, b) for a, b in outline]
        self.flat(name, F, [tuple(range(n))], (1, 0, 0), (0, 0, 1), glass, M, warp)
        if back:
            self.flat(name + '_back', [(a, y + depth, b) for a, b in outline], [tuple(range(n - 1, -1, -1))], (-1, 0, 0), (0, 0, 1), glass, M, warp)
        if rim:
            run = [0.0]
            for a, b in zip(outline, outline[1:] + outline[:1]):
                run.append(run[-1] + math.dist(a, b))
            w, h = self.area(name + '_rim', min(run[-1] * D, 250) if depth > .012 else 32, depth * D)      # a card's edge is one colour
            k = self.add([(a, y + d, b) for d in (0, depth) for a, b in outline], M, warp)
            for i in range(n):
                j = (i + 1) % n
                self.face(name + '_rim', (k + i, k + n + i, k + n + j, k + j), [(run[i] / run[-1] * w, 0), (run[i] / run[-1] * w, h), (run[i + 1] / run[-1] * w, h), (run[i + 1] / run[-1] * w, 0)], glass)
        return self

    def box(self, name, w, d, h, at=(0, 0, 0), bevel=0.0, skip='', M=None, warp=None, glass=False, top=(1, 1), like=None):
        """Stands on `at`. Its areas are name_f _r _b _l _t _u: front, right, back, left, top, under.
        A bevel belongs to the area of the bigger face next to it, so nothing needs painting twice."""
        x, y, b = w / 2, d / 2, bevel
        ax, ay, az = at

        def pt(i, j, k, ix, iy, iz):
            z = k * h
            s = 1 + (np.array(top) - 1) * k
            z += (iz * b if k == 0 else -iz * b)
            return (ax + (i * x * s[0]) - i * ix * b, ay + (j * y * s[1]) - j * iy * b, az + z)
        frames = {'f': ((-1, -1), (1, -1), 'y'), 'r': ((1, -1), (1, 1), 'x'), 'b': ((1, 1), (-1, 1), 'y'), 'l': ((-1, 1), (-1, -1), 'x')}
        W = {'f': w, 'b': w, 'r': d, 'l': d}
        ids = {}
        base = like or name

        def vid(i, j, k, side):
            """The corner's point that lies on this side: inset along the two other directions."""
            key = (i, j, k, side if b else 'x')
            if key not in ids:
                ix, iy, iz = (0, 1, 1) if side == 'x' else (1, 0, 1) if side == 'y' else (1, 1, 0)
                ids[key] = self.add([pt(i, j, k, ix, iy, iz) if b else pt(i, j, k, 0, 0, 0)], M, warp)
            return ids[key]
        bt = b * D
        for s, (p, q, side) in frames.items():
            if s in skip:
                continue
            iw, ih = self.area(f'{base}_{s}', W[s] * D, h * D)
            a = [vid(*p, 0, side), vid(*q, 0, side), vid(*q, 1, side), vid(*p, 1, side)]
            self.face(f'{base}_{s}', a, [(bt, ih - bt), (iw - bt, ih - bt), (iw - bt, bt), (bt, bt)], glass)
        for s, k in (('t', 1), ('u', 0)):
            if s in skip:
                continue
            iw, ih = self.area(f'{base}_{s}', w * D * (top[0] if k else 1), d * D * (top[1] if k else 1))
            c = [(-1, -1), (1, -1), (1, 1), (-1, 1)] if k else [(-1, 1), (1, 1), (1, -1), (-1, -1)]
            self.face(f'{base}_{s}', [vid(*q, k, 'z') for q in c], [(bt, ih - bt), (iw - bt, ih - bt), (iw - bt, bt), (bt, bt)], glass)
        if b:
            # upright edges go with front and back, level ones with whatever stands above or below them
            for (i, j), s in (((-1, -1), 'f'), ((1, -1), 'f'), ((1, 1), 'b'), ((-1, 1), 'b')):
                if s in skip:
                    continue
                iw, ih = self.isle[f'{base}_{s}']
                left = (i < 0) == (s == 'f')
                A, B = ('x', 'y') if left else ('y', 'x')
                u0, u1 = (0, bt) if left else (iw - bt, iw)
                self.face(f'{base}_{s}', (vid(i, j, 0, A), vid(i, j, 0, B), vid(i, j, 1, B), vid(i, j, 1, A)), [(u0, ih - bt), (u1, ih - bt), (u1, bt), (u0, bt)], glass)
            for s, (p, q, side) in frames.items():
                if s in skip:
                    continue
                iw, ih = self.isle[f'{base}_{s}']
                self.face(f'{base}_{s}', (vid(*p, 1, side), vid(*q, 1, side), vid(*q, 1, 'z'), vid(*p, 1, 'z')), [(bt, bt), (iw - bt, bt), (iw - bt, 0), (bt, 0)], glass)
                self.face(f'{base}_{s}', (vid(*p, 0, 'z'), vid(*q, 0, 'z'), vid(*q, 0, side), vid(*p, 0, side)), [(bt, ih), (iw - bt, ih), (iw - bt, ih - bt), (bt, ih - bt)], glass)
            for (i, j), s in (((-1, -1), 'f'), ((1, -1), 'f'), ((1, 1), 'b'), ((-1, 1), 'b')):
                if s in skip:
                    continue
                iw, ih = self.isle[f'{base}_{s}']
                left = (i < 0) == (s == 'f')
                A, B = ('x', 'y') if left else ('y', 'x')
                for k in (0, 1):
                    y0, y1 = (ih - bt, ih) if k == 0 else (bt, 0)
                    u = (0, bt, bt) if left else (iw - bt, iw, iw - bt)
                    t = [(vid(i, j, k, A), (u[0], y0)), (vid(i, j, k, B), (u[1], y0)), (vid(i, j, k, 'z'), (u[2], y1))]
                    t = t if k else t[::-1]
                    self.face(f'{base}_{s}', [e[0] for e in t], [e[1] for e in t], glass)
        return self

    # ............................................. round pieces

    def lathe(self, name, prof, seg=12, at=(0, 0, 0), sx=1.0, sy=1.0, turn=0.0, glass=False, M=None, warp=None, like=None, inward=False):
        """(radius, height[, name of the area that starts here]) from the bottom up. An area is laid
        out as a wall if it mostly climbs, else as a disc seen from above or below. Radius 0 closes it.
        inward: turned inside out, to be the far inside of something you can see through."""
        ring, ids = [], []
        for r, z, *_ in prof:
            a = [math.radians(turn) - math.pi + math.tau * j / seg for j in range(seg)]
            ids.append([self.add([(at[0], at[1], at[2] + z)], M, warp)] * seg if r <= 1e-6 else (lambda k: [k + j for j in range(seg)])(self.add([(at[0] + r * math.sin(t) * sx, at[1] - r * math.cos(t) * sy, at[2] + z) for t in a], M, warp)))
            ring.append((r, z))
        starts = [0] + [i for i in range(1, len(prof) - 1) if len(prof[i]) > 2]
        for n, s in enumerate(starts):
            e = starts[n + 1] if n + 1 < len(starts) else len(prof) - 1
            tag = prof[s][2] if len(prof[s]) > 2 else name
            tag = f'{like or name}.{tag}' if tag != name else (like or name)
            seg_l = [math.dist(ring[i], ring[i + 1]) for i in range(s, e)]
            climb, spread = sum(abs(ring[i + 1][1] - ring[i][1]) for i in range(s, e)), sum(abs(ring[i + 1][0] - ring[i][0]) for i in range(s, e))
            R = max(r for r, _ in ring[s:e + 1])
            if climb > spread * .75:
                rm = sum((ring[i][0] + ring[i + 1][0]) / 2 * seg_l[i - s] for i in range(s, e)) / max(sum(seg_l), 1e-9)
                W, Hh = self.area(tag, math.tau * max(rm, R * .8) * (sx + sy) / 2 * D, max(1, sum(seg_l) * D))
                acc = np.r_[0, np.cumsum(seg_l)] / max(sum(seg_l), 1e-9) * Hh
                put = lambda i, j: (W * j / seg, Hh - acc[i - s])
            else:
                W, Hh = self.area(tag, 2 * R * sx * D, 2 * R * sy * D)
                up = ring[e][0] < ring[s][0]

                def put(i, j, up=up, W=W, Hh=Hh, R=R):
                    t = math.radians(turn) - math.pi + math.tau * j / seg
                    q = ring[i][0] / R / 2
                    return (W * (.5 + q * math.sin(t)), Hh * (.5 + q * math.cos(t) * (1 if up else -1)))
            for i in range(s, e):
                for j in range(seg):
                    jj = (j + 1) % seg
                    q = [(ids[i][j], put(i, j)), (ids[i][jj], put(i, j + 1)), (ids[i + 1][jj], put(i + 1, j + 1)), (ids[i + 1][j], put(i + 1, j))]
                    if ring[i][0] <= 1e-6:
                        q = [(q[0][0], tuple((np.array(q[0][1]) + q[1][1]) / 2)), q[2], q[3]]
                    elif ring[i + 1][0] <= 1e-6:
                        q = [q[0], q[1], (q[2][0], tuple((np.array(q[2][1]) + q[3][1]) / 2))]
                    if inward:
                        q = q[::-1]
                    self.face(tag, [v for v, _ in q], [t for _, t in q], glass)
        return self

    def ball(self, name, at, r, sx=1.0, sy=1.0, sz=1.0, seg=8, rings=4, M=None, like=None, turn=0.0, glass=False):
        prof = [(r * math.sin(math.pi * i / rings) if 0 < i < rings else 0, r * sz * (1 - math.cos(math.pi * i / rings))) for i in range(rings + 1)]
        return self.lathe(name, prof, seg, (at[0], at[1], at[2] - r * sz), sx, sy, turn, glass, M, like=like)

    def tube(self, name, pts, r, seg=5, M=None, warp=None, like=None, ends=True, glass=False, flat=1.0):
        """A string, a wick, a handle. r: one radius or one for each point."""
        P = np.asarray(pts, float)
        R = r if hasattr(r, '__len__') else [r] * len(P)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        w, h = self.area(like or name, math.tau * max(R) * D, L[-1] * D)
        k, side = None, None
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
            d = d / np.linalg.norm(d)
            if side is None:
                side = np.cross(d, (0, 0, 1)) if abs(d[2]) < .9 else np.array([1.0, 0, 0])
            side = side - d * (side @ d)
            side = side / np.linalg.norm(side)
            up = np.cross(side, d)
            q = self.add([p + (side * math.cos(math.tau * j / seg) + up * math.sin(math.tau * j / seg) * flat) * R[i] for j in range(seg)], M, warp)
            if k is not None:
                for j in range(seg):
                    jj = (j + 1) % seg
                    y0, y1 = h - L[i - 1] / L[-1] * h, h - L[i] / L[-1] * h
                    self.face(like or name, (k + jj, k + j, q + j, q + jj), [((j + 1) / seg * w, y0), (j / seg * w, y0), (j / seg * w, y1), ((j + 1) / seg * w, y1)], glass)
            elif ends:
                self.face(like or name, [q + j for j in range(seg)], [(w * (.5 + .4 * math.cos(math.tau * j / seg)), h - .5 + .3 * math.sin(math.tau * j / seg)) for j in range(seg)], glass)
            k = q
        if ends:
            self.face(like or name, [k + seg - 1 - j for j in range(seg)], [(w * (.5 + .4 * math.cos(math.tau * j / seg)), .5 + .3 * math.sin(math.tau * j / seg)) for j in range(seg)], glass)
        return self

    def sheet(self, name, P, w=None, h=None, glass=False, M=None, warp=None, loop=False, back=False, like=None, tri=False):
        """A curved sheet from rows of points, the TOP row of its picture first, each from left to right.
        Texels are spread by real distance, so stripes stay even round a bend. loop: the right edge
        joins the left. back: turned to face away."""
        P = np.asarray(P, float)
        nv, n = P.shape[0] - 1, P.shape[1]
        nu = n if loop else n - 1
        Q = np.concatenate([P, P[:, :1]], 1) if loop else P
        us = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2).max(0))]
        vs = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=2).mean(1))]
        w, h = self.area(like or name, w or us[-1] * D, h or vs[-1] * D)
        us, vs = us / us[-1] * w, vs / vs[-1] * h
        k = self.add(P, M, warp)
        for j in range(nv):
            for i in range(nu):
                q = [(i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j)]
                ids = [k + b * n + (a % n) for a, b in q]
                t = [(us[a], vs[b]) for a, b in q]
                keep = [0]                                      # rows that shrink to a point leave triangles
                for m in range(1, 4):
                    if np.linalg.norm(self.V[ids[m]] - self.V[ids[keep[-1]]]) > 1e-7:
                        keep.append(m)
                if np.linalg.norm(self.V[ids[keep[-1]]] - self.V[ids[0]]) < 1e-7:
                    keep.pop()
                if len(keep) < 3:
                    continue
                ids, t = [ids[m] for m in keep], [t[m] for m in keep]
                if back:
                    ids, t = ids[::-1], t[::-1]
                if tri and len(ids) == 4:                       # bent quads look better cut along the short way
                    A = np.array([self.V[m] for m in ids])
                    parts = ((0, 1, 2), (0, 2, 3)) if np.linalg.norm(A[0] - A[2]) <= np.linalg.norm(A[1] - A[3]) else ((1, 2, 3), (1, 3, 0))
                    for q in parts:
                        self.face(like or name, [ids[m] for m in q], [t[m] for m in q], glass)
                else:
                    self.face(like or name, ids, t, glass)
        return self

    # ............................................. what the shape comes to

    def solid(self):
        """Points, corner normals, triangles: the same rule for soft and hard edges as Blender's."""
        V = np.array(self.V)
        fn = []
        for ids, *_ in self.F:
            P = V[list(ids)]
            n = np.zeros(3)
            for i in range(1, len(P) - 1):
                n = n + np.cross(P[i] - P[0], P[i + 1] - P[0])
            fn.append(n)
        fn = np.array(fn)
        area = np.linalg.norm(fn, axis=1)
        un = fn / (area[:, None] + 1e-12)
        at = {}
        for f, (ids, *_) in enumerate(self.F):
            for v in ids:
                at.setdefault(v, []).append(f)
        k = math.cos(math.radians(self.smooth))
        T, N, U, I, G = [], [], [], [], []
        for f, (ids, uv, isle, glass) in enumerate(self.F):
            cn = []
            for v in ids:
                near = [g for g in at[v] if un[g] @ un[f] >= k - 1e-6]
                m = fn[near].sum(0)
                cn.append(m / (np.linalg.norm(m) + 1e-12))
            for i in range(1, len(ids) - 1):
                T.append(V[[ids[0], ids[i], ids[i + 1]]])
                N.append(np.array([cn[0], cn[i], cn[i + 1]]))
                U.append((uv[0], uv[i], uv[i + 1]))
                I.append((f, isle))
                G.append(glass)
        self.fn = un
        return np.array(T), np.array(N), np.array(U), I, np.array(G)

    def centre(self, x=True, y=True):
        """Move it so that the middle of its base is the origin, and its lowest point the ground."""
        V = np.array([self.V[i] for f in self.F for i in f[0]])
        m = (V.max(0) + V.min(0)) / 2 * (x, y, 0) + (0, 0, V[:, 2].min())
        self.V = [v - m for v in self.V]
        if self.label:
            self.label = (tuple(np.array(self.label[0]) - m), *self.label[1:])
        return self

    def coat(self, reach=.11, rays=18, floor=True):
        return Coat(self, reach, rays, floor)

    def report(self):
        V = np.array([self.V[i] for f in self.F for i in f[0]])
        s = V.max(0) - V.min(0)
        t = sum(len(f[0]) - 2 for f in self.F)
        return f'{self.name}: {t} triangles, {s[0]:.3f} x {s[2]:.3f} x {s[1]:.3f} (w h d), base {V[:, 2].min():.3f}, middle {V[:, 0].max() + V[:, 0].min():.3f} {V[:, 1].max() + V[:, 1].min():.3f}'


# ---------------------------------------------------------------- paint

class Coat:
    """The picture of a Thing. c['front'] is a Pix on one area. c.x c.y c.z, c.nx c.ny c.nz, c.open
    (how much sky a texel sees) and c.hi (texels from an outer edge) are over the whole picture;
    c.of('front', c.z) cuts one area out of them."""

    def __init__(self, T, reach, rays, floor):
        self.T = T
        self._pack()
        self.pix = Pix(self.w, self.h)
        self._measure()
        self._shade(reach, rays, floor)
        self.lift = np.zeros((self.h, self.w))          # paint into this to push a texel lighter or darker
        self.plain = np.zeros((self.h, self.w), bool)   # texels finish() leaves alone

    def _pack(self):
        need = {k: ((w + 5) // 4 * 4, (h + 5) // 4 * 4) for k, (w, h) in self.T.isle.items()}
        order = sorted(need, key=lambda k: (-need[k][1], -need[k][0]))
        best = None
        area = sum(a * b for a, b in need.values())
        for wb in range(5, 10):
            for hb in range(5, 10):
                W, Hh = 1 << wb, 1 << hb
                if W * Hh < area or max(W, Hh) > 4 * min(W, Hh) or (best and (W * Hh, max(W, Hh)) >= best[0]):
                    continue
                sky, at = np.zeros(W // 4, int), {}
                for k in order:
                    w, h = need[k][0] // 4, need[k][1]
                    if w > W // 4:
                        break
                    tops = np.lib.stride_tricks.sliding_window_view(sky, w).max(1)
                    x = int(tops.argmin())
                    if tops[x] + h > Hh:
                        break
                    at[k] = (x * 4, int(tops[x]))
                    sky[x:x + w] = tops[x] + h
                if len(at) == len(order):
                    best = ((W * Hh, max(W, Hh)), W, Hh, at)
        if not best:
            raise SystemExit(f'{self.T.name}: does not fit')
        _, self.w, self.h, self.at = best
        self.used = area / self.w / self.h

    def __getitem__(self, k):
        (x, y), (w, h) = self.at[k], self.T.isle[k]
        p = Pix.__new__(Pix)
        p.a = self.pix.a[y:y + h, x:x + w]
        return p

    def cut(self, k):
        (x, y), (w, h) = self.at[k], self.T.isle[k]
        return slice(y, y + h), slice(x, x + w)

    def of(self, k, a):
        return a[self.cut(k)]

    def mask(self, *names):
        m = np.zeros((self.h, self.w), bool)
        for k in self.at:
            if any(k == n or k.startswith(n + '.') or k.startswith(n + '_') for n in names):
                m[self.cut(k)] = True
        return m & self.on

    def _measure(self):
        T = self.T
        P, N, U, I, G = T.solid()
        self.tri = (P, G)
        W, Hh = self.w, self.h
        at = np.array([self.at[k] for _, k in I])
        self.UV = U + at[:, None, :]
        self.N3, self.P3, self.I = N, P, I
        self.p, self.n = np.zeros((Hh, W, 3)), np.zeros((Hh, W, 3))
        self.hi, self.lit = np.full((Hh, W), 99.0), np.zeros((Hh, W))
        score = np.full((Hh, W), 1e9)
        # outer edges: two faces of one part that turn away from each other
        V = np.array(T.V)
        edge = {}
        for f, (ids, *_) in enumerate(T.F):
            for a, b in zip(ids, ids[1:] + ids[:1]):
                edge.setdefault((min(a, b), max(a, b)), []).append(f)
        sharp = {}
        for (a, b), fs in edge.items():
            if len(fs) == 2:
                n0, n1 = T.fn[fs[0]], T.fn[fs[1]]
                if n0 @ n1 < math.cos(math.radians(28)):
                    c0, c1 = V[list(T.F[fs[0]][0])].mean(0), V[list(T.F[fs[1]][0])].mean(0)
                    if (c1 - c0) @ (n1 - n0) > 0:
                        m = n0 + n1
                        for f in fs:
                            sharp.setdefault(f, []).append((V[a], V[b], float(m @ LIGHT / (np.linalg.norm(m) + 1e-9))))
        for t in range(len(P)):
            q = self.UV[t]
            x0, y0 = np.maximum(np.floor(q.min(0) - 1).astype(int), 0)
            x1, y1 = np.minimum(np.ceil(q.max(0) + 1).astype(int), (W, Hh))
            d = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
            if x1 <= x0 or y1 <= y0 or abs(d) < 1e-9:
                continue
            yy, xx = np.mgrid[y0:y1, x0:x1] + .5
            a = ((q[1, 1] - q[2, 1]) * (xx - q[2, 0]) + (q[2, 0] - q[1, 0]) * (yy - q[2, 1])) / d
            b = ((q[2, 1] - q[0, 1]) * (xx - q[2, 0]) + (q[0, 0] - q[2, 0]) * (yy - q[2, 1])) / d
            bc = np.clip(np.stack([a, b, 1 - a - b], -1), 0, None)
            bc /= bc.sum(-1, keepdims=True)
            off = np.hypot(bc @ q[:, 0] - xx, bc @ q[:, 1] - yy)
            win = (off < .8) & (off < score[y0:y1, x0:x1])
            if not win.any():
                continue
            box = (slice(y0, y1), slice(x0, x1))
            p3, n3 = bc @ P[t], bc @ N[t]
            n3 /= np.linalg.norm(n3, axis=-1, keepdims=True) + 1e-9
            score[box][win] = off[win]
            self.p[box][win], self.n[box][win] = p3[win], n3[win]
            hi, lit = np.full(xx.shape, 99.0), np.zeros(xx.shape)
            for A, B, l in sharp.get(I[t][0], ()):
                ab = B - A
                s = np.clip(((p3 - A) @ ab) / max(ab @ ab, 1e-12), 0, 1)
                dist = np.linalg.norm(p3 - A - s[..., None] * ab, axis=-1) * D
                lit = np.where(dist < hi, l, lit)
                hi = np.minimum(hi, dist)
            self.hi[box][win], self.lit[box][win] = hi[win], lit[win]
        self.on = score < 1e8
        self.x, self.y, self.z = (self.p[..., i] for i in range(3))
        self.nx, self.ny, self.nz = (self.n[..., i] for i in range(3))
        self.glass = np.zeros((Hh, W), bool)
        for (_, k), g in zip(I, G):
            if g:
                self.glass[self.cut(k)] = True

    def _shade(self, reach, rays, floor):
        """How boxed in every texel is: rays against triangles, a small tile of the picture at a time."""
        self.open = np.ones((self.h, self.w))
        if not rays:
            return
        P, G = self.tri
        P = P[~G].astype(np.float32)
        g = (1 + 5 ** .5) / 2
        i = np.arange(rays)
        r, t = np.sqrt((i + .5) / rays), math.tau * i / g
        local = np.stack([r * np.cos(t), r * np.sin(t), np.sqrt(np.maximum(0, 1 - r * r))], -1)
        lo, hi = P.min(1), P.max(1)
        for k in self.at:
            sl = self.cut(k)
            on = self.on[sl]
            if not on.any():
                continue
            pick = np.zeros(on.shape, bool)
            pick[::2, ::2] = True
            pick &= on
            if pick.sum() < 6:
                pick = on
            pos, nor = self.p[sl][pick], self.n[sl][pick]
            yy, xx = np.nonzero(pick)
            tile = yy // 16 * 1000 + xx // 16
            clear = np.ones(len(pos))
            for q in np.unique(tile):
                m = tile == q
                clear[m] = self._rays(pos[m], nor[m], local, P, lo, hi, reach, floor)
            full = np.full(on.shape, np.nan)
            full[pick] = clear
            for _ in range(6):                             # fill in the texels between
                hole = np.isnan(full) & on
                if not hole.any():
                    break
                q = np.pad(full, 1, constant_values=np.nan)
                st = np.stack([q[1:-1, :-2], q[1:-1, 2:], q[:-2, 1:-1], q[2:, 1:-1], q[:-2, :-2], q[2:, 2:], q[:-2, 2:], q[2:, :-2]])
                c = (~np.isnan(st)).sum(0)
                full = np.where(hole & (c > 0), np.nansum(st, 0) / np.maximum(c, 1), full)
            self.open[sl] = np.where(np.isnan(full), 1, full)

    @staticmethod
    def _rays(pos, nor, local, P, lo, hi, reach, floor):
        o = pos + nor * .002
        a = np.where(np.abs(nor[:, 2:3]) < .9, np.array([[0, 0, 1.0]]), np.array([[1.0, 0, 0]]))
        tx = np.cross(a, nor)
        tx /= np.linalg.norm(tx, axis=1, keepdims=True) + 1e-9
        ty = np.cross(nor, tx)
        d = (local[None, :, 0:1] * tx[:, None] + local[None, :, 1:2] * ty[:, None] + local[None, :, 2:3] * nor[:, None]).reshape(-1, 3).astype(np.float32)
        O = np.repeat(o, len(local), 0).astype(np.float32)
        near = np.full(len(O), 9.0, np.float32)
        T = P[((hi > o.min(0) - reach) & (lo < o.max(0) + reach)).all(1)]
        if len(T):
            x0, y0, z0 = (T[None, :, 0, i] for i in range(3))
            ax, ay, az = (T[None, :, 1, i] - T[None, :, 0, i] for i in range(3))
            bx, by, bz = (T[None, :, 2, i] - T[None, :, 0, i] for i in range(3))
            dx, dy, dz = (d[:, i:i + 1] for i in range(3))
            hx, hy, hz = dy * bz - dz * by, dz * bx - dx * bz, dx * by - dy * bx
            det = ax * hx + ay * hy + az * hz
            inv = np.where(np.abs(det) > 1e-10, 1 / np.where(np.abs(det) > 1e-10, det, 1), 0)
            sx, sy, sz = O[:, 0:1] - x0, O[:, 1:2] - y0, O[:, 2:3] - z0
            u = (sx * hx + sy * hy + sz * hz) * inv
            qx, qy, qz = sy * az - sz * ay, sz * ax - sx * az, sx * ay - sy * ax
            v = (dx * qx + dy * qy + dz * qz) * inv
            w = (bx * qx + by * qy + bz * qz) * inv
            near = np.where((u >= 0) & (v >= 0) & (u + v <= 1) & (w > 1e-5) & (inv != 0), w, 9).min(1)
        if floor:
            down = d[:, 2] < -1e-3
            near = np.where(down, np.minimum(near, np.where(down, -O[:, 2] / np.where(down, d[:, 2], -1), 9)), near)
        return 1 - np.where(near < reach, 1 - near / reach * .7, 0).reshape(-1, len(local)).mean(1)

    # ............................................. finishing

    def step(self, where, v):
        """Push these texels lighter (+) or darker (-) when the picture is finished."""
        self.lift[where & self.on] += v
        return self

    def keep(self, *names):
        self.plain |= self.mask(*names)
        return self

    def finish(self, form=.45, contact=1.5, edge=.35, steps=2, dither=0.0, dark='#0f2b2b', light='#f3fff4'):
        """Form, corners and edges, in whole steps: lights go towards mint, shadows towards petrol.
        Yellow and orange would turn to olive that way, so warm colours go down towards burnt umber."""
        v = form * (self.n @ LIGHT - .35) - contact * np.maximum(0, 1 - self.open - .06) ** 1.1 + self.lift
        v = np.where(self.hi < .95, v + edge * np.clip(self.lit * 1.4 + .1, -.6, 1), v)
        t = np.tile(BAYER, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w]
        q = np.floor(v * steps + .5 + (t - .5) * dither) / steps
        c = self.pix.a[..., :3].astype(float)
        a = (1 - np.exp(-np.abs(q) * np.where(q < 0, .52, .34)))[..., None]
        warm = np.clip((c[..., :1] - c[..., 2:]) / 130, 0, 1) * np.clip((c[..., :1] - 90) / 90, 0, 1)
        low = np.array(rgb(dark)) * (1 - warm) + np.array(rgb('#5a2108')) * warm
        c = np.where(q[..., None] < 0, c * (1 - a) + low * a, c * (1 - a) + np.array(rgb(light)) * a)
        m = self.on & ~self.plain
        self.pix.a[m, :3] = np.clip(c[m] + .5, 0, 255).astype(np.uint8)
        # Spread the colour past the edges of every area, or its neighbour shines through far away.
        a, on = self.pix.a, self.on.copy()
        for _ in range(4):
            for ax, st in ((0, 1), (0, -1), (1, 1), (1, -1)):
                src, ok = np.roll(a, st, ax), np.roll(on, st, ax)
                take = ok & ~on
                a[take] = src[take]
                on |= take
        a[~on] = (*rgb(('petrol', 1)), 255)
        solid = ~self.glass & (a[..., 3] < 255) & self.on
        a[solid, 3] = 255
        self.ready = True
        return self


# ---------------------------------------------------------------- looking

def _lin(a):
    a = np.asarray(a, float) / 255.0
    return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)


def _srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


# What reaches a shelf in the shop: from the tubes, from the front, from the sides, from all round.
# Set by comparing with what native/dev/viewer.tscn draws.
SUN = [((-.25, -.35, .9), '#eef6e6', .62), ((.5, -.75, .45), '#e6f0e0', .3), ((-.8, -.2, .4), '#dcebd8', .2), ((.2, .9, .4), '#d0e4d2', .2)]
AMB = ('#b4d2bc', .40)


def draw(items, yaw=28.0, pitch=35.0, px=64.0, size=None, at=None, back='#24403b', floor=None, light=1.0, flat=False):
    """items: (coat, matrix or None). Seen from far away with the game's own angle; the picture of
    each triangle is taken from the smaller copy the engine would choose. flat: outlines only."""
    y, p = math.radians(yaw), math.radians(pitch)
    d = np.array([math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)])
    r = np.array([math.cos(y), math.sin(y), 0])
    u = np.cross(d, r)
    tris = []
    for c, M in items:
        if not hasattr(c, 'mips'):
            c.mips = [c.pix.a.astype(float)]
            while min(c.mips[-1].shape[:2]) > 1:
                a = c.mips[-1]
                c.mips.append((a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4)
        P, N = c.P3, c.N3
        if M is not None:
            P, N = P @ M[:3, :3].T + M[:3, 3], N @ M[:3, :3].T
        tris.append((c, P, N))
    allp = np.concatenate([P.reshape(-1, 3) for _, P, _ in tris])
    A, B = allp @ r, allp @ u
    if at is not None:
        ca, cb = np.asarray(at) @ r, np.asarray(at) @ u
    else:
        ca, cb = (A.min() + A.max()) / 2, (B.min() + B.max()) / 2
    if size is None:
        size = (int(math.ceil((A.max() - A.min()) * px)) + 6, int(math.ceil((B.max() - B.min()) * px)) + 6)
    W, Hh = size
    img = np.tile(_lin(np.array(rgb(back))), (Hh, W, 1))
    Z = np.full((Hh, W), -1e9)
    if floor is not None:                                    # a level sheet at this height, lit like the rest
        img[:] = _lin(np.array(rgb(floor)))
    glass = []
    for c, P, N in tris:
        sx, sy, sz = (P @ r - ca) * px + W / 2, Hh / 2 - (P @ u - cb) * px, P @ d
        area = (sx[:, 1] - sx[:, 0]) * (sy[:, 2] - sy[:, 0]) - (sx[:, 2] - sx[:, 0]) * (sy[:, 1] - sy[:, 0])
        G = c.tri[1]
        for t in np.nonzero(area < -1e-6)[0]:
            x0, x1 = max(0, int(np.floor(sx[t].min()))), min(W, int(np.ceil(sx[t].max())))
            y0, y1 = max(0, int(np.floor(sy[t].min()))), min(Hh, int(np.ceil(sy[t].max())))
            if x1 <= x0 or y1 <= y0:
                continue
            yy, xx = np.mgrid[y0:y1, x0:x1] + .5
            a = ((sx[t, 1] - xx) * (sy[t, 2] - yy) - (sx[t, 2] - xx) * (sy[t, 1] - yy)) / area[t]
            b = ((sx[t, 2] - xx) * (sy[t, 0] - yy) - (sx[t, 0] - xx) * (sy[t, 2] - yy)) / area[t]
            g = 1 - a - b
            ok = (a >= 0) & (b >= 0) & (g >= 0)
            if not ok.any():
                continue
            bc = np.stack([a, b, g], -1)
            z = bc @ sz[t]
            uv = c.UV[t]
            J = np.linalg.solve(np.array([[sx[t, 1] - sx[t, 0], sy[t, 1] - sy[t, 0]], [sx[t, 2] - sx[t, 0], sy[t, 2] - sy[t, 0]]]), np.array([uv[1] - uv[0], uv[2] - uv[0]]))
            lod = int(np.clip(round(math.log2(max(1.0, np.linalg.norm(J, axis=1).max()))), 0, len(c.mips) - 1))
            tex = c.mips[lod]
            q = bc @ uv / (1 << lod)
            s = tex[np.clip(q[..., 1].astype(int), 0, tex.shape[0] - 1), np.clip(q[..., 0].astype(int), 0, tex.shape[1] - 1)]
            n = bc @ N[t]
            n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
            if G[t]:
                glass.append((z.mean(), (slice(y0, y1), slice(x0, x1)), ok, z, s, n))
                continue
            win = ok & (z > Z[y0:y1, x0:x1])
            Z[y0:y1, x0:x1][win] = z[win]
            img[y0:y1, x0:x1][win] = (_lin(s[..., :3]) * _light(n, light))[win] if not flat else 0
    for _, box, ok, z, s, n in sorted(glass, key=lambda g: g[0]):
        win = ok & (z > Z[box])
        al = np.clip(s[..., 3] / 255 + (1 - np.clip(n @ d, 0, 1)) ** 3 * .35, 0, 1)[..., None]
        col = _lin(s[..., :3]) * _light(n, light)
        img[box][win] = (img[box] * (1 - al) + col * al)[win] if not flat else 0
    m = img.max(-1, keepdims=True)
    t = np.where(m < .5, m, .5 + (1 - np.exp(-(m - .5) * 1.35)) * .5)
    img = img * t / np.maximum(m, 1e-4)
    return (_srgb(img) * 255 + .5).astype(np.uint8)


def _light(n, k):
    e = _lin(np.array(rgb(AMB[0]))) * AMB[1] * (.75 + .25 * n[..., 2:3])
    for v, c, w in SUN:
        v = np.array(v) / np.linalg.norm(v)
        e = e + _lin(np.array(rgb(c))) * w * np.clip((n @ v)[..., None] * .86 + .14, 0, 1)
    return e * k


def grey(a):
    """Without colour, as the eye weighs it."""
    g = _srgb((_lin(a) * (.2126, .7152, .0722)).sum(-1, keepdims=True)) * 255
    return np.repeat(g, 3, -1).astype(np.uint8)


def big(a, k):
    return a.repeat(k, 0).repeat(k, 1)


def board(rows, path, gap=8, back='#0b1615', text='#ffb84a', wide=1600):
    """Lay pictures out in rows: each cell is (words, array)."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.load_default(13)
    H = sum(max(a.shape[0] for _, a in r) + 18 + gap for r in rows)
    W = max(sum(a.shape[1] + gap for _, a in r) for r in rows)
    im = Image.new('RGB', (W, H), back)
    d = ImageDraw.Draw(im)
    y = 0
    for r in rows:
        x = 0
        for words, a in r:
            im.paste(Image.fromarray(a[..., :3]), (x, y + 17))
            d.text((x + 2, y + 1), words, fill=text, font=f)
            x += a.shape[1] + gap
        y += max(a.shape[0] for _, a in r) + 18 + gap
    if im.width > wide:
        im = im.resize((wide, round(im.height * wide / im.width)), Image.LANCZOS)
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    im.save(path, quality=92) if str(path).endswith('.jpg') else im.save(path)
    print('LOOK', path, im.size)


def study(c, path):
    """Everything there is to say against one product, on one sheet."""
    a = c.pix.a[..., :3].copy()
    glass = c.pix.a[..., 3:] < 255
    a = np.where(glass, (a * .8 + np.array([60, 20, 60]) * .2).astype(np.uint8), a)
    k = max(2, min(5, 560 // max(c.w, c.h)))
    play = draw([(c, None)])
    rows = [[('play x7', big(play, 7)), ('grey', big(grey(play), 7)), ('dark', big(draw([(c, None)], flat=True, back='#9db5a8'), 7)),
             ('+90', big(draw([(c, turn_by(90))]), 4)), ('+180', big(draw([(c, turn_by(180))]), 4)), ('-90', big(draw([(c, turn_by(-90))]), 4)), ('under', big(draw([(c, None)], pitch=-35), 4))],
            [('title x3', big(draw([(c, None)], px=192, pitch=14), 3)), ('hand x2', big(draw([(c, None)], px=256, yaw=-24, pitch=24), 2)), (f'picture {c.w}x{c.h}, {c.used:.0%} used', big(a, k))]]
    board(rows, path, wide=2200)
