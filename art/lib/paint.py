"""Painting on models.

A Skin lays the surface of one or more objects out on a pixel grid at the right density,
then knows, for every texture pixel, where it sits in space, which way it faces, how boxed
in it is and whether an edge runs through it. Textures are then painted by rules, the way
a person paints them: big shapes, form, a dark line where things meet, a light one where an
edge catches the light, and marks with a reason.

    s = P.Skin([body, lid], density=128)            # unwrap, pack, measure
    s.paint('mint', 2.6)                            # all of it, value 0..5 on a ramp
    s.paint('orange', 3, s.of('lid'))
    s.paint('slate', 1, s.of('body') & (s.z < 0.05))
    s.decal(label, at=(-.1, -.2, .1), right=(1, 0, 0), up=(0, 0, 1))
    s.wear('mint', 4.5, amount=.3)                  # rubbed edges
    m = s.done('till')                              # texture, material, assigned

Masks are arrays over the texture; combine them with & | ~. s.x s.y s.z are positions in
the object's space, s.n the surface direction, s.open how much sky a pixel sees (0..1)."""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import house as H
from pix import RAMP, Pix, rgb

# From above and a little in front: tubes on a ceiling. Models get turned round, so what is
# painted on must not claim a side.
LIGHT = np.array([-.12, -.3, .946])


def noise(p, scale=1.0, seed=0):
    """Smooth value noise in space, 0..1. scale is the size of a blotch in units."""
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


class Skin:
    def __init__(self, objs, density=128, unwrap=True, angle=50, pad=2, rays=20, reach=0.12, near=(), floor=True, size=None):
        """unwrap=False keeps UVs you made yourself (then give size=(w, h) in pixels).
        near: other objects that cast contact shadow on these. reach: how far that carries."""
        self.objs, self.density = list(objs), density
        for o in self.objs:
            H.only([o])
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        if unwrap:
            self._unwrap(angle)
            self._pack(pad)
        else:
            self.w, self.h = size
        self._measure()
        self._ao(rays, reach, near, floor)
        self.pix = Pix(self.w, self.h)
        self.v = np.zeros((self.h, self.w))

    # ------------------------------------------------ layout

    def _unwrap(self, angle):
        for o in self.objs:
            if not o.data.uv_layers:
                o.data.uv_layers.new(name='UVMap')
            H.only([o])
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0.0)
            bpy.ops.object.mode_set(mode='OBJECT')

    def _pack(self, pad):
        isl = []
        for oi, o in enumerate(self.objs):
            me = o.data
            uv = np.zeros(len(me.loops) * 2)
            me.uv_layers.active.data.foreach_get('uv', uv)
            uv = uv.reshape(-1, 2)
            co = np.array([v.co for v in me.vertices])
            # faces belong together when they share an edge and agree about where it is
            par = list(range(len(me.polygons)))

            def root(a):
                while par[a] != a:
                    par[a] = par[par[a]]
                    a = par[a]
                return a
            sides = {}
            for p in me.polygons:
                ls = list(p.loop_indices)
                for a, b in zip(ls, ls[1:] + ls[:1]):
                    va, vb = me.loops[a].vertex_index, me.loops[b].vertex_index
                    if va > vb:
                        va, vb, a, b = vb, va, b, a
                    for pa, a2, b2 in sides.get((va, vb), ()):
                        if np.abs(uv[a] - uv[a2]).max() < 1e-5 and np.abs(uv[b] - uv[b2]).max() < 1e-5:
                            par[root(p.index)] = root(pa)
                    sides.setdefault((va, vb), []).append((p.index, a, b))
            groups = {}
            for p in me.polygons:
                groups.setdefault(root(p.index), []).append(p)
            for ps in groups.values():
                a3 = a2 = 0.0
                up = np.zeros(2)
                for p in ps:
                    ls = list(p.loop_indices)
                    for i in range(1, len(ls) - 1):
                        q = uv[[ls[0], ls[i], ls[i + 1]]]
                        c = co[[me.loops[k].vertex_index for k in (ls[0], ls[i], ls[i + 1])]]
                        e1, e2 = q[1] - q[0], q[2] - q[0]
                        d = e1[0] * e2[1] - e1[1] * e2[0]
                        n = np.cross(c[1] - c[0], c[2] - c[0])
                        a3 += np.linalg.norm(n)
                        a2 += abs(d)
                        if abs(d) > 1e-12:
                            # how height changes across the island (or depth, for level faces)
                            k = 2 if abs(n[2]) < .8 * np.linalg.norm(n) + 1e-12 else 1
                            g1, g2 = c[1][k] - c[0][k], c[2][k] - c[0][k]
                            up += np.array([(g1 * e2[1] - g2 * e1[1]) / d, (g2 * e1[0] - g1 * e2[0]) / d]) * abs(d)
                ls = np.array([k for p in ps for k in p.loop_indices])
                q = uv[ls] * (math.sqrt(a3 / a2) if a2 > 1e-14 else 1) * self.density
                best = min((self._span(q, math.radians(t))[0], t) for t in np.arange(0, 90, 1.5))[1]
                want = math.pi / 2 - math.atan2(up[1], up[0]) if np.abs(up).sum() > 1e-9 else 0
                turn = min((abs((math.radians(best) + k * math.pi / 2 - want + math.pi) % math.tau - math.pi), math.radians(best) + k * math.pi / 2) for k in range(4))[1]
                _, q = self._span(q, turn)
                size = q.max(0)
                whole = np.maximum(1, np.round(size))
                q = q * np.where(size > 2.5, whole / np.maximum(size, 1e-9), 1)
                isl.append((oi, ls, q, int(math.ceil(q[:, 0].max() - 1e-6)) or 1, int(math.ceil(q[:, 1].max() - 1e-6)) or 1))
        isl.sort(key=lambda t: (-t[4], -t[3]))
        area = sum((i[3] + pad) * (i[4] + pad) for i in isl)
        best = None
        for wb in range(4, 11):
            for hb in range(4, 11):
                W, Hh = 1 << wb, 1 << hb
                if W * Hh < area * .9 or max(W, Hh) > 4 * min(W, Hh) or (best and W * Hh >= best[0]):
                    continue
                at = self._fit(isl, W, Hh, pad)
                if at:
                    best = (W * Hh, W, Hh, at)
        if not best:
            raise SystemExit(f'does not fit a 1024 texture: {area} pixels of surface at {self.density} a unit')
        _, self.w, self.h, at = best
        uvs = [np.zeros((len(o.data.loops), 2)) for o in self.objs]
        for (oi, ls, q, w, h), (x, y) in zip(isl, at):
            uvs[oi][ls, 0] = (q[:, 0] + x) / self.w
            uvs[oi][ls, 1] = 1 - (y + h - q[:, 1]) / self.h
        for o, u in zip(self.objs, uvs):
            o.data.uv_layers.active.data.foreach_set('uv', u.astype(np.float32).ravel())
            o.data.update()
        self.used = area / (self.w * self.h)

    @staticmethod
    def _span(q, t):
        c, s = math.cos(t), math.sin(t)
        r = q @ np.array([[c, s], [-s, c]])
        r = r - r.min(0)
        return float(np.prod(r.max(0) + .5)), r

    @staticmethod
    def _fit(isl, W, Hh, pad):
        """Lowest place along the skyline for each piece, tallest first."""
        sky = np.zeros(W, int)
        out = []
        for _, _, _, w, h in isl:
            ww = w + pad
            if ww > W:
                return None
            tops = np.lib.stride_tricks.sliding_window_view(sky, ww).max(1)
            x = int(tops.argmin())
            y = int(tops[x])
            if y + h + pad > Hh:
                return None
            sky[x:x + ww] = y + h + pad
            out.append((x + pad // 2, y + pad // 2))
        return out

    # ------------------------------------------------ measuring

    def _measure(self):
        W, Hh = self.w, self.h
        self.ob = np.full((Hh, W), -1)
        self.p, self.n = np.zeros((Hh, W, 3)), np.zeros((Hh, W, 3))
        self.mat = np.full((Hh, W), -1)
        self.hi, self.lo = np.full((Hh, W), 99.0), np.full((Hh, W), 99.0)
        self.lit = np.zeros((Hh, W))
        score = np.full((Hh, W), 1e9)
        for oi, o in enumerate(self.objs):
            me = o.data
            me.calc_loop_triangles()
            uv = me.uv_layers.active.data
            nor = me.corner_normals
            bm = bmesh.new()
            bm.from_mesh(me)
            bm.faces.ensure_lookup_table()
            sharp = {}
            for e in bm.edges:
                if len(e.link_faces) == 2:
                    a = e.calc_face_angle_signed(0)
                    if abs(a) > .42:
                        m = (e.link_faces[0].normal + e.link_faces[1].normal).normalized()
                        for f in e.link_faces:
                            sharp.setdefault(f.index, []).append((np.array(e.verts[0].co), np.array(e.verts[1].co), a > 0, float(np.dot(m, LIGHT))))
            for t in me.loop_triangles:
                q = np.array([(uv[k].uv[0] * W, (1 - uv[k].uv[1]) * Hh) for k in t.loops])
                x0, y0 = np.maximum(np.floor(q.min(0) - 1).astype(int), 0)
                x1, y1 = np.minimum(np.ceil(q.max(0) + 1).astype(int), (W, Hh))
                if x1 <= x0 or y1 <= y0:
                    continue
                yy, xx = np.mgrid[y0:y1, x0:x1] + .5
                d = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
                if abs(d) < 1e-9:
                    continue
                a = ((q[1, 1] - q[2, 1]) * (xx - q[2, 0]) + (q[2, 0] - q[1, 0]) * (yy - q[2, 1])) / d
                b = ((q[2, 1] - q[0, 1]) * (xx - q[2, 0]) + (q[0, 0] - q[2, 0]) * (yy - q[2, 1])) / d
                bc = np.stack([a, b, 1 - a - b], -1)
                cl = np.clip(bc, 0, None)
                cl /= cl.sum(-1, keepdims=True)
                # how far outside the triangle this pixel's centre is, in pixels
                off = np.hypot(cl @ q[:, 0] - xx, cl @ q[:, 1] - yy)
                win = (off < .8) & (off < score[y0:y1, x0:x1])
                if not win.any():
                    continue
                box = (slice(y0, y1), slice(x0, x1))
                P3 = cl @ np.array([me.vertices[k].co for k in t.vertices])
                N3 = cl @ np.array([nor[k].vector for k in t.loops])
                N3 /= np.linalg.norm(N3, axis=-1, keepdims=True) + 1e-9
                score[box][win] = off[win]
                self.p[box][win], self.n[box][win] = P3[win], N3[win]
                self.ob[box][win], self.mat[box][win] = oi, t.material_index
                hi, lo, lit = np.full(xx.shape, 99.0), np.full(xx.shape, 99.0), np.zeros(xx.shape)
                for A, B, convex, l in sharp.get(t.polygon_index, ()):
                    ab = B - A
                    u = np.clip(((P3 - A) @ ab) / max(ab @ ab, 1e-12), 0, 1)
                    dist = np.linalg.norm(P3 - A - u[..., None] * ab, axis=-1) * self.density
                    if convex:
                        lit = np.where(dist < hi, l, lit)
                        hi = np.minimum(hi, dist)
                    else:
                        lo = np.minimum(lo, dist)
                self.hi[box][win], self.lo[box][win], self.lit[box][win] = hi[win], lo[win], lit[win]
            bm.free()
        self.on = self.ob >= 0
        self.x, self.y, self.z = self.p[..., 0], self.p[..., 1], self.p[..., 2]
        self.nx, self.ny, self.nz = self.n[..., 0], self.n[..., 1], self.n[..., 2]

    def _ao(self, rays, reach, near, floor):
        self.open = np.ones((self.h, self.w))
        if not rays:
            return
        vs, fs = [], []
        for o in [*self.objs, *near]:
            k = len(vs)
            M = o.matrix_world
            vs += [M @ v.co for v in o.data.vertices]
            fs += [[k + i for i in p.vertices] for p in o.data.polygons]
        if floor:
            z = min(v.z for v in vs) - 1e-4
            k = len(vs)
            vs += [Vector(c) for c in ((-50, -50, z), (50, -50, z), (50, 50, z), (-50, 50, z))]
            fs.append([k, k + 1, k + 2, k + 3])
        tree = BVHTree.FromPolygons(vs, fs)
        g = (1 + 5 ** .5) / 2
        dirs = []
        for i in range(rays):
            r, t = math.sqrt((i + .5) / rays), math.tau * i / g
            dirs.append((r * math.cos(t), r * math.sin(t), math.sqrt(max(0, 1 - r * r))))
        mats = [o.matrix_world for o in self.objs]
        cast = tree.ray_cast
        for y, x in zip(*np.nonzero(self.on)):
            M = mats[self.ob[y, x]]
            n = (M.to_3x3() @ Vector(self.n[y, x])).normalized()
            p = M @ Vector(self.p[y, x]) + n * .0015
            t = n.orthogonal().normalized()
            b = n.cross(t)
            hit = 0.0
            for dx, dy, dz in dirs:
                d = cast(p, t * dx + b * dy + n * dz, reach)[3]
                if d is not None:
                    hit += 1 - d / reach * .7
            self.open[y, x] = 1 - hit / rays

    # ------------------------------------------------ choosing

    def of(self, *names):
        """Pixels on these objects, or on faces with a material whose name starts so."""
        m = np.zeros((self.h, self.w), bool)
        for i, o in enumerate(self.objs):
            if any(o.name == n or o.name.split('.')[0] == n for n in names):
                m |= self.ob == i
            for k, mt in enumerate(o.data.materials):
                if mt and any(mt.name.startswith(n) for n in names):
                    m |= (self.ob == i) & (self.mat == k)
        return m

    def facing(self, d, within=45):
        d = np.asarray(d, float)
        return self.on & (self.n @ (d / np.linalg.norm(d)) > math.cos(math.radians(within)))

    def box(self, x=None, y=None, z=None):
        m = self.on.copy()
        for a, r in ((self.x, x), (self.y, y), (self.z, z)):
            if r:
                m &= (a >= r[0]) & (a <= r[1])
        return m

    def blotch(self, scale, seed=0):
        return noise(self.p, scale, seed)

    # ------------------------------------------------ painting

    def paint(self, ramp, value, where=None, form=.55, contact=1.3, edge=.8, dither=.55, band=None):
        """Lay a ramp down at a value (a number or an array over the texture), shaded:
        form follows the light from the top left, contact darkens corners, edge adds the
        light and dark lines. band=(axis array, low, high, change) adds a slow gradient."""
        m = self.on if where is None else self.on & where
        v = np.zeros((self.h, self.w)) + value
        v = v + form * (self.n @ LIGHT - .35) - contact * (1 - self.open) ** 1.2
        if band:
            a, lo, hi, d = band
            v = v + d * np.clip((a - lo) / (hi - lo), 0, 1)
        line = self.hi < .95
        v = np.where(line, v + edge * np.clip(self.lit * 1.6 + .1, -.7, 1), v)
        v = np.where(self.lo < .95, v - edge, v)
        self.pix.shade(0, 0, ramp, v, dither, m)
        return self

    def flat(self, c, where):
        """One plain colour, no shading. For screens, print, eyes and glowing things."""
        self.pix.a[self.on & where] = (*rgb(c), 255)
        return self

    def line(self, ramp, value, where, dither=0):
        """Colour by rule but without form: seams, stitches, stripes."""
        self.pix.shade(0, 0, ramp, np.zeros((self.h, self.w)) + value, dither, self.on & where)
        return self

    def decal(self, art, at, right, up=(0, 0, 1), density=None, depth=.05, within=50, shade=0.0):
        """Print a Pix onto the surface. at: where its bottom left corner goes. depth: how far
        from that plane still counts. shade: darken in corners by this much."""
        k = density or self.density
        r, u = (np.asarray(v, float) / np.linalg.norm(v) for v in (right, up))
        f = np.cross(r, u)
        d = self.p - np.asarray(at, float)
        i, j = np.floor(d @ r * k + 1e-4).astype(int), art.h - 1 - np.floor(d @ u * k + 1e-4).astype(int)
        m = self.on & (i >= 0) & (i < art.w) & (j >= 0) & (j < art.h) & (np.abs(d @ f) < depth) & (self.n @ f > math.cos(math.radians(within)))
        s = art.a[np.clip(j, 0, art.h - 1), np.clip(i, 0, art.w - 1)]
        m &= s[..., 3] > 127
        c = s[m].astype(float)
        c[:, :3] *= (1 - shade * (1 - self.open[m]))[:, None]
        self.pix.a[m] = c.astype(np.uint8)
        return self

    def wear(self, ramp, value, amount=.3, where=None, scale=.09, seed=1, width=1.6):
        """Rub paint off where hands and feet reach: broken marks along outer edges."""
        m = self.on & (self.hi < width) & (self.blotch(scale, seed) > 1 - amount) & (self.open > .55)
        return self.line(ramp, value, m if where is None else m & where)

    def grime(self, ramp, value, amount=.35, where=None, scale=.16, seed=2):
        """Dirt gathers in corners and near the floor."""
        k = (1 - self.open) * 1.4 + (self.blotch(scale, seed) - .5) * .7
        m = self.on & (k > 1 - amount)
        return self.line(ramp, value, m if where is None else m & where)

    # ------------------------------------------------ finishing

    def done(self, name, snap=False, **kw):
        """Spread colour past the edges of every piece, make the material and wear it.
        Existing material slots whose names end _glass or _emit keep their own material name."""
        if snap:
            self.pix.snap()
        a, on = self.pix.a, self.on.copy()
        for _ in range(3):
            for ax, st in ((0, 1), (0, -1), (1, 1), (1, -1)):
                src, ok = np.roll(a, st, ax), np.roll(on, st, ax)
                take = ok & ~on
                a[take] = src[take]
                on |= take
        a[~on] = (*rgb(('petrol', 1)), 255)
        im = H.image(name, self.pix)
        made = {}
        for o in self.objs:
            slots = [m.name.split('.')[0] if m else '' for m in o.data.materials] or ['']
            idx = [p.material_index for p in o.data.polygons]
            o.data.materials.clear()
            for s in slots:
                tail = ''.join('_' + t for t in s.lower().split('_')[1:] if t in ('glass', 'emit', 'cut', 'two', 'wet'))
                if name + tail not in made:
                    made[name + tail] = H.mat(name + tail, im, **kw)
                o.data.materials.append(made[name + tail])
            o.data.polygons.foreach_set('material_index', idx)
            o.data.update()
        return made
