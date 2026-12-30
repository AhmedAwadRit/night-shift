"""A picture in a second or two, for looking after every change.

    peek('rack', objs)                                   the play camera at true size, enlarged
    peek('rack', objs, shots=[Shot('end', at, yaw=60, pitch=20, view=1.2, k=4)])

It draws the triangles itself: nearest texel, one sample a pixel, four ceiling tubes with
shadows and a little sky, glass over the top. That is close to what Godot shows and far
quicker than Cycles on a busy machine. It is a sketch: judge finished work in the viewer.

at, yaw, pitch and view mean what they mean in native/view/stage/stage.gd, in Blender axes."""
import dataclasses
import math
import pathlib

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import house as H

FOV = math.radians(24)


@dataclasses.dataclass
class Shot:
    name: str
    at: tuple = None          # the middle of the picture; None finds the middle of the thing
    yaw: float = 28.0
    pitch: float = 35.0
    view: float = None        # units from top to bottom; None fits the thing
    k: int = 4                # enlarged this many times
    density: float = 64.0     # drawn pixels a unit
    wide: float = 0.0         # units across; 0 fits, or as high


def _lin(a):
    a = a / 255.0
    return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)


def _srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


class Scene:
    def __init__(self, objs, tubes):
        self.tubes = tubes
        P, N, U, M, mats = [], [], [], [], []
        dg = bpy.context.evaluated_depsgraph_get()
        bpy.context.view_layer.update()
        for o in H.tree(objs):
            if o.type != 'MESH':
                continue
            me = o.evaluated_get(dg).to_mesh()
            me.calc_loop_triangles()
            n = len(me.loop_triangles)
            if not n:
                continue
            mw = np.array(o.matrix_world)
            nw = np.linalg.inv(mw[:3, :3]).T
            co = np.zeros(len(me.vertices) * 3)
            me.vertices.foreach_get('co', co)
            co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
            vi, li, mi = np.zeros(n * 3, int), np.zeros(n * 3, int), np.zeros(n, int)
            me.loop_triangles.foreach_get('vertices', vi)
            me.loop_triangles.foreach_get('loops', li)
            me.loop_triangles.foreach_get('material_index', mi)
            no = np.zeros(len(me.loops) * 3)
            me.corner_normals.foreach_get('vector', no)
            no = no.reshape(-1, 3) @ nw.T
            no /= np.linalg.norm(no, axis=1, keepdims=True) + 1e-9
            uv = np.zeros((len(me.loops), 2))
            if me.uv_layers:
                q = np.zeros(len(me.loops) * 2)
                me.uv_layers.active.data.foreach_get('uv', q)
                uv = q.reshape(-1, 2)
            P.append(co[vi].reshape(n, 3, 3))
            N.append(no[li].reshape(n, 3, 3))
            U.append(uv[li].reshape(n, 3, 2))
            base = len(mats)
            mats += list(me.materials) or [None]
            M.append(base + np.minimum(mi, max(0, len(me.materials) - 1)))
            o.evaluated_get(dg).to_mesh_clear()
        self.P, self.N, self.U, self.M = np.concatenate(P), np.concatenate(N), np.concatenate(U), np.concatenate(M)
        self.mats = [self._mat(m) for m in mats]
        solid = np.array([not self.mats[m]['glass'] for m in self.M])
        self.solid = solid
        t = self.P[solid]
        self.bvh = BVHTree.FromPolygons(t.reshape(-1, 3).tolist(), np.arange(len(t) * 3).reshape(-1, 3).tolist())
        self.lo, self.hi = self.P.reshape(-1, 3).min(0), self.P.reshape(-1, 3).max(0)

    _cache = {}

    def _mat(self, m):
        if m is None:
            return dict(tex=np.full((1, 1, 4), 200, np.uint8), mul=np.ones(3), glass=False, emit=False, two=False)
        if m.name in self._cache and self._cache[m.name][0] is m:
            return self._cache[m.name][1]
        tags = m.name.split('.')[0].lower().split('_')
        b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
        t = next((x for x in m.node_tree.nodes if x.type == 'TEX_IMAGE'), None)
        mul = np.ones(3)
        if t:
            im = t.image
            a = np.zeros(im.size[0] * im.size[1] * 4, np.float32)
            im.pixels.foreach_get(a)
            tex = (a.reshape(im.size[1], im.size[0], 4)[::-1] * 255 + .5).astype(np.uint8)
            x = next((x for x in m.node_tree.nodes if x.type == 'MIX'), None)
            if x:
                mul = np.array(next(s for s in x.inputs if s.identifier == 'B_Color').default_value[:3])
        else:
            c = b.inputs['Base Color'].default_value
            tex = np.array([[[*(_srgb(np.array(c[:3])) * 255), b.inputs['Alpha'].default_value * 255]]]).astype(np.uint8)
        d = dict(tex=tex, mul=mul, glass='glass' in tags, emit='emit' in tags, two='two' in tags, cut='cut' in tags)
        Scene._cache[m.name] = (m, d)
        return d

    def draw(self, s, sky='#2c625c', back='#0b1a1b'):
        yaw, pitch = math.radians(s.yaw), math.radians(s.pitch)
        bk = np.array([math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)])
        rt = np.array([math.cos(yaw), math.sin(yaw), 0])
        up = np.cross(bk, rt)
        pts = np.array([[self.lo[0] if i & 1 else self.hi[0], self.lo[1] if i & 2 else self.hi[1], self.lo[2] if i & 4 else self.hi[2]] for i in range(8)])
        at = np.array(s.at if s.at is not None else (pts.min(0) + pts.max(0)) / 2, float)
        a, b = (pts - at) @ rt, (pts - at) @ up
        if s.at is None:
            at = at + rt * (a.min() + a.max()) / 2 + up * (b.min() + b.max()) / 2
        view = s.view or (b.max() - b.min()) * 1.06 + .1
        wide = s.wide or (max(view, (a.max() - a.min()) * 1.06 + .1) if s.view is None else view)
        h, w = int(math.ceil(view * s.density)), int(math.ceil(wide * s.density))
        far = max(view, 8.4) / 2 / math.tan(FOV / 2)                       # the lens never comes nearer than in play
        eye = at + bk * far
        d = self.P - eye
        depth = -(d @ bk)
        sx = (d @ rt) / depth * far * s.density + w / 2
        sy = h / 2 - (d @ up) / depth * far * s.density
        area = (sx[:, 1] - sx[:, 0]) * (sy[:, 2] - sy[:, 0]) - (sx[:, 2] - sx[:, 0]) * (sy[:, 1] - sy[:, 0])
        two = np.array([m['two'] for m in self.mats])[self.M]
        # y runs down, so faces turned our way have negative area
        keep = ((area < 0) | two) & (np.abs(area) > 1e-9) & (depth.min(1) > .1)
        rgb = np.tile(_lin(np.array(H.rgb(back), float)), (h * w, 1))
        out = []
        for solid in (True, False):
            idx = np.nonzero(keep & (self.solid == solid))[0]
            if len(idx):
                out.append(self._frags(idx, sx, sy, depth, area, w, h))
        if not out:
            return np.zeros((h, w, 3), np.uint8)
        # nearest solid
        tri, pix, bc, z = out[0]
        col, em = self._shade(tri, bc)
        a_ok = col[:, 3] > .5
        tri, pix, bc, z, col = tri[a_ok], pix[a_ok], bc[a_ok], z[a_ok], col[a_ok]
        o = np.lexsort((-z, pix))
        last = np.r_[pix[o][1:] != pix[o][:-1], True]
        o = o[last]
        zb = np.full(h * w, 1e9)
        zb[pix[o]] = z[o]
        rgb[pix[o]] = self._light(tri[o], bc[o], col[o], eye, sky)
        if len(out) > 1:
            tri, pix, bc, z = out[1]
            m = z < zb[pix]
            tri, pix, bc, z = tri[m], pix[m], bc[m], z[m]
            o = np.argsort(-z, kind='stable')
            tri, pix, bc = tri[o], pix[o], bc[o]
            col, _ = self._shade(tri, bc)
            lit = self._light(tri, bc, col, eye, sky)
            for i in range(len(pix)):
                q = col[i, 3]
                rgb[pix[i]] = rgb[pix[i]] * (1 - q) + lit[i] * q
        c = rgb.reshape(h, w, 3)
        c = c / (1 + np.maximum(c.max(-1, keepdims=True) - .8, 0) * .55)
        return (_srgb(c) * 255 + .5).astype(np.uint8)

    def _frags(self, idx, sx, sy, depth, area, w, h):
        x, y = sx[idx], sy[idx]
        x0, y0 = np.floor(x.min(1)).astype(int), np.floor(y.min(1)).astype(int)
        size = np.maximum(np.ceil(x.max(1)) - x0, np.ceil(y.max(1)) - y0).astype(int) + 1
        T, Pn, B, Z = [], [], [], []
        k = 1
        while True:
            k *= 2
            g = np.nonzero((size <= k) & (size > k // 2))[0] if k > 2 else np.nonzero(size <= 2)[0]
            for part in np.array_split(g, max(1, len(g) * k * k // 2000000 + 1)):
                if not len(part):
                    continue
                ox, oy = np.meshgrid(np.arange(k), np.arange(k))
                px, py = x0[part][:, None] + ox.ravel(), y0[part][:, None] + oy.ravel()
                X, Y, A = x[part], y[part], area[idx[part]][:, None]
                cx, cy = px + .5, py + .5
                b0 = ((X[:, 1:2] - cx) * (Y[:, 2:3] - cy) - (X[:, 2:3] - cx) * (Y[:, 1:2] - cy)) / A
                b1 = ((X[:, 2:3] - cx) * (Y[:, 0:1] - cy) - (X[:, 0:1] - cx) * (Y[:, 2:3] - cy)) / A
                b2 = 1 - b0 - b1
                ok = (b0 >= 0) & (b1 >= 0) & (b2 >= 0) & (px >= 0) & (py >= 0) & (px < w) & (py < h)
                i, j = np.nonzero(ok)
                t = idx[part][i]
                iz = np.stack([b0[i, j], b1[i, j], b2[i, j]], -1) / depth[t]
                s = iz.sum(1)
                T.append(t)
                Pn.append(py[i, j] * w + px[i, j])
                B.append(iz / s[:, None])
                Z.append(1 / s)
            if k >= size.max():
                break
        return np.concatenate(T), np.concatenate(Pn), np.concatenate(B), np.concatenate(Z)

    def _shade(self, tri, bc):
        uv = (self.U[tri] * bc[..., None]).sum(1)
        col, em = np.zeros((len(tri), 4)), np.zeros(len(tri), bool)
        mi = self.M[tri]
        for i in np.unique(mi):
            m, q = self.mats[i], mi == i
            t = m['tex']
            x = np.floor(uv[q, 0] * t.shape[1]).astype(int) % t.shape[1]
            y = np.floor((1 - uv[q, 1]) * t.shape[0]).astype(int) % t.shape[0]
            c = t[y, x].astype(float)
            col[q, :3], col[q, 3] = _lin(c[:, :3]) * m['mul'], c[:, 3] / 255 if (m['glass'] or m.get('cut')) else 1
            em[q] = m['emit']
        return col, em

    def _light(self, tri, bc, col, eye, sky):
        p = (self.P[tri] * bc[..., None]).sum(1)
        n = (self.N[tri] * bc[..., None]).sum(1)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        n = np.where(((eye - p) * n).sum(1, keepdims=True) < 0, -n, n)
        mint, amb = _lin(np.array(H.rgb('#d6f3de'), float)), _lin(np.array(H.rgb(sky), float))
        e = amb * 1.25 * (.8 + .2 * n[:, 2:3])
        cast = self.bvh.ray_cast
        for tx, ty, tz, power in self.tubes:
            d = np.array([tx, ty, tz]) - p
            r = np.linalg.norm(d, axis=1)
            d /= r[:, None]
            k = np.maximum(0, (d * n).sum(1)) * np.maximum(0, d[:, 2]) * power / (1 + r * r) * np.clip(1 - (r / 8) ** 4, 0, 1)
            for i in np.nonzero(k > .004)[0]:
                if cast(Vector(p[i] + n[i] * .004), Vector(d[i]), r[i] - .05)[0] is not None:
                    k[i] = 0
            e = e + mint * k[:, None]
        out = col[:, :3] * e
        g = np.array([m['emit'] for m in self.mats])[self.M[tri]]
        return np.where(g[:, None], out + col[:, :3], out)


# Four tubes over a nine by eight room, seen from the middle of the thing: the counter's own
# place in the shop by default.
def tubes(cx=4.5, cz=4.0, power=11.0):
    return [(x - cx, cz - z, 2.68, power) for x in (3.0, 7.1) for z in (2.0, 6.0)]


def peek(name, objs, shots=None, lights=None, floor=True, out=None):
    """Draw it and save it. Returns the path."""
    extra = []
    if floor:
        fm = bpy.data.materials.get('_ground') or H.mat('_ground', color='#4a5043')
        extra = [H.mesh('_ground', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], uvs=[(0, 0)] * 4, mat=fm)]
    sc = Scene([*objs, *extra], lights or tubes())
    if extra:
        q = np.array([m is sc.mats[-1] for m in sc.mats])[sc.M]
        sc.lo, sc.hi = sc.P[~q].reshape(-1, 3).min(0), sc.P[~q].reshape(-1, 3).max(0)
    rows = [[]]
    for s in shots or [Shot('play'), Shot('turned', yaw=28 + 126)]:
        a = sc.draw(s)
        t = (f'{s.name} {a.shape[1]}x{a.shape[0]} x{s.k}', a.repeat(s.k, 0).repeat(s.k, 1))
        if rows[-1] and sum(i.shape[1] + 6 for _, i in rows[-1]) + t[1].shape[1] > 1680:
            rows.append([])
        rows[-1].append(t)
    for o in extra:
        bpy.data.objects.remove(o)
    sheet = H.Pix(max(sum(i.shape[1] + 6 for _, i in r) for r in rows), sum(max(i.shape[0] for _, i in r) + 18 for r in rows), '#05090a')
    y = 0
    for r in rows:
        x = 0
        for t, i in r:
            sheet.text(x + 3, y + 2, t, '#ffb84a', font='mono')
            sheet.a[y + 17:y + 17 + i.shape[0], x:x + i.shape[1], :3] = i
            x += i.shape[1] + 6
        y += max(i.shape[0] for _, i in r) + 18
    p = pathlib.Path(out) if out else H.ROOT / f'art/fixtures/review/peek_{name}.png'
    p.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(p)
    print('PEEK', p, (sheet.w, sheet.h))
    return p
