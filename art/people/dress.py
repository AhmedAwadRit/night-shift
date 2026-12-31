"""The painter and the finisher, without Blender: takes sewn Parts, paints every pixel by rule and
writes one skinned .glb on the shared skeleton. The same way of painting as art/lib/paint.py,
with a tailor's eye for folds, seams and stitches.

    w = D.Wardrobe('artifacts/people/moth.npz')       # or D.Wardrobe(parts, M)
    s = D.Cloth(w)                                    # lays the parts out on one picture and measures them
    s.cloth(OLIVE, 2.4, s.of('coat'))
    ...
    s.done('moth')
    D.face(w, SKIN, BROW)                             # the eyes and the mouth: pictures of their own
    w.write('native/assets/models/people/moth.glb')

Painted as they hang, because that is how they are seen; put back in the rest pose after.
The skeleton in the file is copied from base.glb, so it is the same to the last digit for everybody."""
import io
import json
import math
import pathlib
import struct
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [p for p in (str(HERE), str(ROOT / 'art/lib')) if p not in sys.path]
import flesh
import sew
from cloth import unit
from pix import BAYER, RAMP, Pix, rgb

BASE = ROOT / 'native/assets/models/people/base.glb'
LIGHT = np.array([-.12, -.3, .946])
ABOVE = np.array([0, -.40, .92])               # people turn round, so their painted light comes from above


def lin(h):
    """'#rrggbb' as light, 0..1, the way a .glb wants it."""
    c = np.array([int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def noise(p, scale=1.0, seed=0):
    """Smooth value noise in space, 0..1. As in art/lib/paint.py, so that marks fall in the same places."""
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


# ---------------------------------------------------------------- surfaces

def sides_of(F):
    """Every side of every face: from, to, face, which corner it starts at, which it ends at."""
    q = F[:, 3] >= 0
    f = np.arange(len(F))
    A = [(F[:, 0], F[:, 1], f, 0 * f, 0 * f + 1), (F[:, 1], F[:, 2], f, 0 * f + 1, 0 * f + 2), (F[q, 2], F[q, 3], f[q], 0 * f[q] + 2, 0 * f[q] + 3), (F[q, 3], F[q, 0], f[q], 0 * f[q] + 3, 0 * f[q]), (F[~q, 2], F[~q, 0], f[~q], 0 * f[~q] + 2, 0 * f[~q])]
    return [np.concatenate(k) for k in zip(*A)]


def shared(F, n):
    """Pairs of sides that are the same edge: two arrays of numbers into sides_of(F)."""
    a, b = sides_of(F)[:2]
    key = np.minimum(a, b) * n + np.maximum(a, b)
    o = np.argsort(key, kind='stable')
    same = key[o][1:] == key[o][:-1]
    return o[:-1][same], o[1:][same]


def face_normals(P, F):
    q = np.where(F[:, 3:] >= 0, F[:, 3:], F[:, :1])[:, 0]
    return np.cross(P[F[:, 2]] - P[F[:, 0]], P[q] - P[F[:, 1]])


class Surface:
    """A part's shading: which corners are smooth with which."""

    def __init__(self, p):
        F, n = p.F, len(p.P)
        self.p = p
        fn = unit(face_normals(p.P, F))
        a, b, f, i, j = sides_of(F)
        s, t = shared(F, n)
        self.pairs = s, t
        ok = (fn[f[s]] * fn[f[t]]).sum(1) > np.cos(np.radians(p.angle))
        s, t = s[ok], t[ok]
        sa, sb = f[s] * 4 + i[s], f[s] * 4 + j[s]
        ta, tb = f[t] * 4 + i[t], f[t] * 4 + j[t]
        turned = a[s] != a[t]
        x, y = np.r_[sa, sb], np.r_[np.where(turned, tb, ta), np.where(turned, ta, tb)]
        m = 4 * len(F)
        self.group = connected_components(sparse.csr_matrix((np.ones(len(x)), (x, y)), shape=(m, m)), directed=False)[1].reshape(-1, 4)

    def normals(self, P):
        """One for each corner, with the points standing at P."""
        F = self.p.F
        fn = face_normals(P, F)
        n = np.zeros((self.group.max() + 1, 3))
        for k in range(4):
            m = F[:, k] >= 0
            np.add.at(n, self.group[m, k], fn[m])
        return unit(n + 1e-15)[self.group]


class Wardrobe:
    def __init__(self, parts, M=None):
        """parts: what the cutter made, or the file it kept them in."""
        if isinstance(parts, (str, pathlib.Path)):
            d = np.load(ROOT / parts)
            out = []
            for i, n in enumerate(d['names']):
                p = sew.Part(str(n), d[f'{i}_P'], d[f'{i}_F'], d[f'{i}_W'], d[f'{i}_uv'], str(d['mats'][i]), float(d['angles'][i]))
                p.nor = d[f'{i}_nor'] if f'{i}_nor' in d else None
                p.fine = tuple(d[f'{i}_{q}'] for q in ('fp', 'fn', 'fc')) if f'{i}_fp' in d else None
                p.lines = {}
                for k in d.files:
                    if k.startswith(f'{i}_l_'):
                        p.lines.setdefault(k[len(f'{i}_l_'):].rsplit('_', 1)[0], []).append(d[k])
                p.rest = d[f'{i}_R']
                out.append(p)
            parts = out
        else:
            for p in parts:
                p.rest = flesh.move(p.P, p.W, M, back=True)
        self.objs, self.M = parts, M
        self.pictures, self.colour = {}, {}
        for p in parts:
            p.F = np.asarray(p.F, int)
            p.uv = np.array(p.uv, float)
            p.surface = Surface(p)
            p.cn = p.surface.normals(p.P) if p.nor is None else p.nor[np.maximum(p.F, 0)]
            p.stuff = p.mat or None

    @property
    def names(self):
        return [p.name for p in self.objs]

    def of(self, *names):
        return [p for p in self.objs if p.name in names]

    def line(self, part, kind):
        """The named runs of points of every part called this."""
        return [q for p in self.of(part) for q in p.lines.get(kind, [])]

    def tris(self):
        return sum(p.tris() for p in self.objs)

    def write(self, path, groups=None, tall=1.0, tint=None, stiff=None):
        """groups: {'apron': [part names]} makes one mesh of each group; else all of it is one, named as
        the file. tall: how big this one is against the plain body. tint: {material: '#rrggbb'}, a
        colour that multiplies the paint, which the game may change (`albedo`). stiff: {group: middle}, groups
        that do not bend and hang from a place of their own instead of the skeleton."""
        stiff = stiff or {}
        loose = []
        path = ROOT / path
        groups = groups or {path.stem: list(dict.fromkeys(self.names))}
        b = BASE.read_bytes()
        n = struct.unpack('<I', b[12:16])[0]
        J, old = json.loads(b[20:20 + n]), b[28 + n:]
        nodes, skin = J['nodes'], J['skins'][0]
        order = [nodes[k]['name'] for k in skin['joints']]
        slot = np.array([order.index(b_) for b_ in flesh.BONES])
        rig = next(i for i, k in enumerate(nodes) if k['name'] == 'rig')
        gone = [i for i, k in enumerate(nodes) if 'mesh' in k]
        keep = [i for i in range(len(nodes)) if i not in gone]
        to = {i: k for k, i in enumerate(keep)}
        out_nodes = []
        for i in keep:
            k = dict(nodes[i])
            if 'children' in k:
                k['children'] = [to[c] for c in k['children'] if c in to]
            out_nodes.append(k)
        skin = dict(skin, joints=[to[i] for i in skin['joints']])
        if 'skeleton' in skin:
            skin['skeleton'] = to[skin['skeleton']]
        data, views, acc = bytearray(), [], []

        def put(a, kind=None, target=None, comp=None, box=False):
            raw = a.tobytes()
            while len(data) % 4:
                data.append(0)
            v = {'buffer': 0, 'byteOffset': len(data), 'byteLength': len(raw)}
            if target:
                v['target'] = target
            data.extend(raw)
            views.append(v)
            if kind is None:
                return len(views) - 1
            k = {'bufferView': len(views) - 1, 'componentType': comp, 'count': len(a), 'type': kind}
            if box:
                k['min'], k['max'] = [float(x) for x in a.min(0)], [float(x) for x in a.max(0)]
            acc.append(k)
            return len(acc) - 1
        a = J['accessors'][skin['inverseBindMatrices']]
        v = J['bufferViews'][a['bufferView']]
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        skin['inverseBindMatrices'] = put(np.frombuffer(old, '<f4', a['count'] * 16, o).reshape(-1, 16), 'MAT4', None, 5126)
        mats, images, meshes = [], [], []
        number = {}
        for name, members in groups.items():
            parts = self.of(*members)
            prims = []
            for stuff in dict.fromkeys(p.stuff for p in parts):
                X, N, U, W, C = [], [], [], [], []
                for p in parts:
                    if p.stuff != stuff:
                        continue
                    q = p.F[:, 3] >= 0
                    tri = np.vstack([np.stack([np.arange(len(p.F))] * 3, 1), np.stack([np.nonzero(q)[0]] * 3, 1)])
                    cor = np.vstack([np.tile([0, 1, 2], (len(p.F), 1)), np.tile([0, 2, 3], (int(q.sum()), 1))])
                    if p.nor is None:
                        cn = p.surface.normals(p.rest)
                    else:
                        e = 1e-3
                        cn = unit(flesh.move(p.P + p.nor * e, p.W, self.M, back=True) - p.rest)[np.maximum(p.F, 0)] if self.M is not None else p.cn
                    v_ = p.F[tri, cor]
                    X.append(p.rest[v_].reshape(-1, 3)), N.append(cn[tri, cor].reshape(-1, 3)), U.append(p.uv[tri, cor].reshape(-1, 2)), W.append(p.W[v_].reshape(-1, p.W.shape[1]))
                    if getattr(p, 'colour', None) is not None:
                        C.append(np.broadcast_to(p.colour, (len(X[-1]), 3)))
                X, N, U, W = (np.concatenate(k) for k in (X, N, U, W))
                key = np.round(np.hstack([X * 1e5, N * 200, U * 8192]), 0).astype(np.int64)
                if C:
                    C = np.concatenate(C)
                    key = np.hstack([key, np.round(C * 255).astype(np.int64)])
                _, first, idx = np.unique(key, axis=0, return_index=True, return_inverse=True)
                back = np.argsort(np.argsort(first))
                first, idx = np.sort(first), back[idx.ravel()]
                X, N, U, W = X[first] - np.asarray(stiff.get(name, (0, 0, 0)), float), N[first], U[first], W[first]
                top = np.argsort(-W, 1)[:, :4]
                w4 = np.take_along_axis(W, top, 1)
                w4 /= w4.sum(1, keepdims=True)
                yup = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1).astype('<f4')
                at = {'POSITION': put(yup(X), 'VEC3', 34962, 5126, True), 'NORMAL': put(yup(unit(N)), 'VEC3', 34962, 5126), 'TEXCOORD_0': put(np.stack([U[:, 0], 1 - U[:, 1]], 1).astype('<f4'), 'VEC2', 34962, 5126),
                      'JOINTS_0': put(slot[top].astype('u1'), 'VEC4', 34962, 5121), 'WEIGHTS_0': put(w4.astype('<f4'), 'VEC4', 34962, 5126)}
                if name in stiff:
                    del at['JOINTS_0'], at['WEIGHTS_0']
                if len(C):
                    at['COLOR_0'] = put(np.c_[C[first], np.ones(len(first))].astype('<f4'), 'VEC4', 34962, 5126)
                small = len(X) < 65536
                ind = put(idx.astype('<u2' if small else '<u4'), 'SCALAR', 34963, 5123 if small else 5125)
                if stuff not in number:
                    number[stuff] = len(mats)
                    m = {'name': stuff, 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': .9}}
                    if stuff in self.pictures:
                        from PIL import Image
                        f, a = io.BytesIO(), self.pictures[stuff].a
                        clear = (a[..., 3] < 255).any()
                        Image.fromarray(a if clear else a[..., :3]).save(f, 'PNG', optimize=True)
                        m['pbrMetallicRoughness']['baseColorTexture'] = {'index': len(images)}
                        images.append({'bufferView': put(np.frombuffer(f.getvalue(), 'u1')), 'mimeType': 'image/png', 'name': stuff})
                        if clear:
                            m['alphaMode'], m['alphaCutoff'] = 'MASK', .5
                    if (tint or {}).get(stuff):
                        m['pbrMetallicRoughness']['baseColorFactor'] = [*(float(x) for x in lin(tint[stuff])), 1]
                    mats.append(m)
                prims.append({'attributes': at, 'indices': ind, 'material': number[stuff]})
            meshes.append({'name': name, 'primitives': prims})
            if name in stiff:
                loose.append(len(out_nodes))
                out_nodes.append({'name': name, 'mesh': len(meshes) - 1, 'translation': [float(x) for x in yup(np.asarray(stiff[name], float)[None])[0]]})
                continue
            out_nodes[to[rig]].setdefault('children', []).append(len(out_nodes))
            out_nodes.append({'name': name, 'mesh': len(meshes) - 1, 'skin': 0})
        if tall != 1:
            out_nodes[to[rig]]['scale'] = [tall] * 3
        while len(data) % 4:
            data.append(0)
        j = {'asset': {'version': '2.0', 'generator': 'Night Shift art/people/dress.py'}, 'scene': 0, 'scenes': [{'name': 'Scene', 'nodes': [to[rig], *loose]}], 'nodes': out_nodes, 'materials': mats, 'meshes': meshes, 'skins': [skin],
             'textures': [{'sampler': 0, 'source': i} for i in range(len(images))], 'samplers': [{'magFilter': 9728, 'minFilter': 9984}], 'images': images, 'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(data)}]}
        t = json.dumps(j, separators=(',', ':')).encode()
        t += b' ' * (-len(t) % 4)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(t) + len(data), len(t), 0x4E4F534A) + t + struct.pack('<II', len(data), 0x004E4942) + bytes(data))
        print('wrote', path.relative_to(ROOT).as_posix(), f'{path.stat().st_size >> 10} KB,', sum(p.tris() for k in groups.values() for p in self.of(*k)), 'triangles,', len(mats), 'materials', {k: (v.w, v.h) for k, v in self.pictures.items()})


# ---------------------------------------------------------------- painting

class Cloth:
    """One picture for some parts. Masks are arrays over it: s.of('coat') & (s.z > 1)."""

    def __init__(self, wardrobe, objs=None, density=128, pad=2, rays=22, reach=.13, near=(), calm=5):
        self.wd, self.objs, self.density = wardrobe, list(objs or [p for p in wardrobe.objs if not p.name.endswith('_cut')]), density
        self._pack(pad)
        self._measure()
        self._ao(rays, reach, near)
        self.pix = Pix(self.w, self.h)
        self.open = self.soft(self.open, calm)
        self.which, self.ramps, self.clear = np.zeros((self.h, self.w), np.uint8), [], None
        self._folds()

    # ------------------------------------------------ layout

    def _pack(self, pad):
        isl = []
        for oi, p in enumerate(self.objs):
            F, uv = p.F, p.uv
            a, b, f, i, j = sides_of(F)
            s, t = p.surface.pairs
            turned = a[s] != a[t]
            ua, ub = uv[f[s], i[s]], uv[f[s], j[s]]
            va, vb = uv[f[t], np.where(turned, j[t], i[t])], uv[f[t], np.where(turned, i[t], j[t])]
            ok = (np.abs(ua - va).max(1) < 1e-5) & (np.abs(ub - vb).max(1) < 1e-5)
            lab = connected_components(sparse.csr_matrix((np.ones(int(ok.sum())), (f[s][ok], f[t][ok])), shape=(len(F), len(F))), directed=False)[1]
            q4 = F[:, 3] >= 0
            fi = np.r_[np.arange(len(F)), np.nonzero(q4)[0]]
            co = np.vstack([np.tile([0, 1, 2], (len(F), 1)), np.tile([0, 2, 3], (int(q4.sum()), 1))])
            c, q = p.P[F[fi[:, None], co]], uv[fi[:, None], co]
            e1, e2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
            d = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
            n = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0])
            ln = np.linalg.norm(n, axis=1)
            k = np.where(np.abs(n[:, 2]) < .8 * ln + 1e-12, 2, 1)
            r = np.arange(len(c))
            g1, g2 = c[r, 1, k] - c[r, 0, k], c[r, 2, k] - c[r, 0, k]
            sg = np.sign(d)
            up = np.stack([(g1 * e2[:, 1] - g2 * e1[:, 1]) * sg, (g2 * e1[:, 0] - g1 * e2[:, 0]) * sg], 1)
            m = lab.max() + 1
            L = lab[fi]
            a3, a2 = np.bincount(L, ln, m), np.bincount(L, np.abs(d), m)
            U = np.stack([np.bincount(L, up[:, x], m) for x in (0, 1)], 1)
            order = np.argsort(lab, kind='stable')
            cuts = np.split(order, np.cumsum(np.bincount(lab, minlength=m))[:-1])
            for w, fs in enumerate(cuts):
                cr = np.stack(np.meshgrid(fs, np.arange(4), indexing='ij'), -1).reshape(-1, 2)
                cr = cr[F[cr[:, 0], cr[:, 1]] >= 0]
                q = uv[cr[:, 0], cr[:, 1]] * (math.sqrt(a3[w] / a2[w]) if a2[w] > 1e-14 else 1) * self.density
                T = np.radians(np.arange(0, 90, 1.5))
                cs, sn = np.cos(T), np.sin(T)
                x, y = q[:, :1] * cs - q[:, 1:] * sn, q[:, :1] * sn + q[:, 1:] * cs
                best = T[((np.ptp(x, 0) + .5) * (np.ptp(y, 0) + .5)).argmin()]
                want = math.pi / 2 - math.atan2(U[w, 1], U[w, 0]) if np.abs(U[w]).sum() > 1e-12 else 0
                turn = min((abs((best + z * math.pi / 2 - want + math.pi) % math.tau - math.pi), best + z * math.pi / 2) for z in range(4))[1]
                q = q @ np.array([[math.cos(turn), math.sin(turn)], [-math.sin(turn), math.cos(turn)]])
                q -= q.min(0)
                size = q.max(0)
                q = q * np.where(size > 2.5, np.maximum(1, np.round(size)) / np.maximum(size, 1e-9), 1)
                isl.append((oi, cr, q, int(math.ceil(q[:, 0].max() - 1e-6)) or 1, int(math.ceil(q[:, 1].max() - 1e-6)) or 1))
        isl.sort(key=lambda t: (-t[4], -t[3]))
        area = sum((i[3] + pad) * (i[4] + pad) for i in isl)
        best = None
        for W in (16, 32, 64, 128, 192, 256, 384, 512, 768):
            at = self._fit(isl, W, 1 << 14, pad)
            if at:
                Hh = -(-max(y + i[4] + pad for (x, y), i in zip(at, isl)) // 16) * 16
                if max(W, Hh) <= 4 * min(W, Hh) and (best is None or W * Hh < best[0]):
                    best = (W * Hh, W, Hh, at)
        if not best or best[2] > 1024:
            raise SystemExit(f'does not fit a 1024 texture: {area} pixels of surface at {self.density} a unit')
        _, self.w, self.h, at = best
        for (oi, cr, q, w, h), (x, y) in zip(isl, at):
            u = self.objs[oi].uv
            u[cr[:, 0], cr[:, 1]] = np.stack([(q[:, 0] + x) / self.w, 1 - (y + h - q[:, 1]) / self.h], 1)
        self.used = area / (self.w * self.h)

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
        W, H = self.w, self.h
        Q, X, N, O, G, E = [], [], [], [], [], []
        g0 = 0
        for oi, p in enumerate(self.objs):
            F = p.F
            q4 = F[:, 3] >= 0
            fi = np.r_[np.arange(len(F)), np.nonzero(q4)[0]]
            co = np.vstack([np.tile([0, 1, 2], (len(F), 1)), np.tile([0, 2, 3], (int(q4.sum()), 1))])
            u = p.uv[fi[:, None], co]
            Q.append(np.stack([u[..., 0] * W, (1 - u[..., 1]) * H], -1))
            X.append(p.P[F[fi[:, None], co]]), N.append(p.cn[fi[:, None], co])
            O.append(np.full(len(fi), oi)), G.append(fi + g0)
            # sharp edges of each face: up to four, as two ends, which way it bends, and how it is lit
            fn = unit(face_normals(p.P, F))
            a, b, f, i, j = sides_of(F)
            s, t = p.surface.pairs
            c = np.where(F[..., None] >= 0, p.P[np.maximum(F, 0)], 0).sum(1) / (3 + q4)[:, None]
            ang = np.arccos(np.clip((fn[f[s]] * fn[f[t]]).sum(1), -1, 1))
            out_ = ((c[f[t]] - p.P[a[s]]) * fn[f[s]]).sum(1) < 0
            k = ang > .42
            e = np.full((len(F), 4, 8), np.nan)
            for ff, cc, s_ in ((f[s][k], i[s][k], s[k]), (f[t][k], i[t][k], s[k])):
                m = unit(fn[f[s][k]] + fn[f[t][k]] + 1e-12)
                e[ff, cc] = np.hstack([p.P[a[s_]], p.P[b[s_]], out_[k][:, None], (m @ LIGHT)[:, None]])
            E.append(e)
            g0 += len(F)
        Q, X, N, O, G, E = (np.concatenate(k) for k in (Q, X, N, O, G, E))
        lo = np.maximum(np.floor(Q.min(1) - 1).astype(int), 0)
        hi = np.minimum(np.ceil(Q.max(1) + 1).astype(int), (W, H))
        big = (hi - lo).max(1)
        d = (Q[:, 1, 1] - Q[:, 2, 1]) * (Q[:, 0, 0] - Q[:, 2, 0]) + (Q[:, 2, 0] - Q[:, 1, 0]) * (Q[:, 0, 1] - Q[:, 2, 1])
        good = (np.abs(d) > 1e-9) & ((hi - lo).min(1) > 0)
        got, n0 = [], 0
        for n1 in (4, 6, 9, 14, 22, 34, 54, 90, 150, 260, 520, 1100):
            ids = np.nonzero(good & (big > n0) & (big <= n1))[0]
            n0 = n1
            for t in np.array_split(ids, max(1, len(ids) * n1 * n1 // 1_500_000)):
                if not len(t):
                    continue
                gy, gx = np.mgrid[0:n1, 0:n1]
                xx, yy = lo[t, 0][:, None] + gx.ravel(), lo[t, 1][:, None] + gy.ravel()
                ok = (xx < hi[t, 0][:, None]) & (yy < hi[t, 1][:, None])
                r, c = np.nonzero(ok)
                xx, yy, T = xx[r, c], yy[r, c], t[r]
                q = Q[T]
                a = ((q[:, 1, 1] - q[:, 2, 1]) * (xx + .5 - q[:, 2, 0]) + (q[:, 2, 0] - q[:, 1, 0]) * (yy + .5 - q[:, 2, 1])) / d[T]
                b = ((q[:, 2, 1] - q[:, 0, 1]) * (xx + .5 - q[:, 2, 0]) + (q[:, 0, 0] - q[:, 2, 0]) * (yy + .5 - q[:, 2, 1])) / d[T]
                cl = np.clip(np.stack([a, b, 1 - a - b], -1), 0, None)
                cl /= cl.sum(-1, keepdims=True)
                off = np.hypot((cl * q[..., 0]).sum(1) - xx - .5, (cl * q[..., 1]).sum(1) - yy - .5)
                k = off < .8
                got.append((yy[k] * W + xx[k], off[k], T[k], cl[k]))
        at, off, T, cl = (np.concatenate(k) for k in zip(*got))
        o = np.lexsort((off, at))
        first = np.r_[True, at[o][1:] != at[o][:-1]]
        o = o[first]
        at, T, cl = at[o], T[o], cl[o]
        p3, n3 = np.einsum('ij,ijk->ik', cl, X[T]), unit(np.einsum('ij,ijk->ik', cl, N[T]) + 1e-12)
        near, far, lit = np.full(len(at), 99.0), np.full(len(at), 99.0), np.zeros(len(at))
        for k in range(4):
            e = E[G[T], k]
            m = np.nonzero(~np.isnan(e[:, 0]))[0]
            e = e[m]
            ab = e[:, 3:6] - e[:, :3]
            u = np.clip(((p3[m] - e[:, :3]) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-12), 0, 1)
            dist = np.linalg.norm(p3[m] - e[:, :3] - u[:, None] * ab, axis=1) * self.density
            out_ = e[:, 6] > .5
            lit[m] = np.where(out_ & (dist < near[m]), e[:, 7], lit[m])
            near[m] = np.where(out_, np.minimum(near[m], dist), near[m])
            far[m] = np.where(out_, far[m], np.minimum(far[m], dist))
        full = lambda v, a, s=(): np.full((H * W, *s), v, float)

        def spread(v, a):
            r = np.full((H * W, *np.shape(a)[1:]), v, float)
            r[at] = a
            return r.reshape(H, W, *np.shape(a)[1:])
        self.p, self.n = spread(0, p3), spread(0, n3)
        self.hi, self.lo, self.lit = spread(99, near), spread(99, far), spread(0, lit)
        self.ob = spread(-1, O[T]).astype(int)
        self.on = self.ob >= 0
        self.x, self.y, self.z = self.p[..., 0], self.p[..., 1], self.p[..., 2]
        self.nx, self.ny, self.nz = self.n[..., 0], self.n[..., 1], self.n[..., 2]

    def _ao(self, rays, reach, near, cell=.0065):
        """How much sky each pixel sees: rays walked through a grid of filled cells."""
        self.open = np.ones((self.h, self.w))
        if not rays:
            return
        S = []
        for p in [*self.objs, *near]:
            F = p.F
            q4 = F[:, 3] >= 0
            T = p.P[np.vstack([F[:, :3], F[q4][:, [0, 2, 3]]])]
            ln = np.maximum(np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 0], axis=1))
            k = np.ceil(ln / cell * 1.2).astype(int) + 1
            for m in np.unique(k):
                i, j = np.meshgrid(np.arange(m + 1), np.arange(m + 1), indexing='ij')
                g = i + j <= m
                b = np.stack([i[g], j[g], m - i[g] - j[g]], 1) / m
                S.append(np.einsum('kc,tcx->tkx', b, T[k == m]).reshape(-1, 3))
        S = np.vstack(S)
        lo = S.min(0) - reach - .02
        n = np.ceil((S.max(0) + reach + .02 - lo) / cell).astype(int)
        full = np.zeros(n, bool)
        i = ((S - lo) / cell).astype(int)
        full[i[:, 0], i[:, 1], i[:, 2]] = True
        full[:, :, :max(1, int((S[:, 2].min() - lo[2]) / cell))] = True              # the floor
        full = full.ravel()
        step = np.array([n[1] * n[2], n[2], 1])
        N, P = self.n[self.on], (self.p[self.on] + self.n[self.on] * cell * 1.35 - lo) / cell
        a = np.where(np.abs(N[:, 2:]) < .9, [[0, 0, 1.0]], [[1.0, 0, 0]])
        t = unit(np.cross(N, a))
        b = np.cross(N, t)
        g = (1 + 5 ** .5) / 2
        hit = np.zeros(len(N))
        steps = np.linspace(.9, reach / cell, 13)
        for k in range(rays):
            r, th = math.sqrt((k + .5) / rays), math.tau * k / g
            d = t * (r * math.cos(th)) + b * (r * math.sin(th)) + N * math.sqrt(max(0, 1 - r * r))
            left = np.ones(len(N), bool)
            for s in steps:
                q = ((P + d * s).astype(int) @ step)
                h = left & full[q]
                hit[h] += 1 - s * cell / reach * .7
                left &= ~h
        self.open[self.on] = np.where((N[:, 2] < -.6) & (P[:, 2] * cell + lo[2] < S[:, 2].min() + .02), 1, 1 - hit / rays)      # soles are painted as if lifted

    def soft(self, a, rounds=3):
        """Spread values over neighbouring pixels of the same piece: a few rays make a few hard spots."""
        far = 2.6 / self.density
        a = a.copy()
        links = []
        for ax, st in ((0, 1), (0, -1), (1, 1), (1, -1)):
            ok = self.on & (np.roll(self.ob, st, ax) == self.ob) & (np.linalg.norm(np.roll(self.p, st, ax) - self.p, axis=-1) < far)
            links.append((ax, st, ok))
        for _ in range(rounds):
            t, n = a.copy(), np.ones_like(a)
            for ax, st, ok in links:
                t += np.where(ok, np.roll(a, st, ax), 0)
                n += ok
            a = t / n
        return a

    def _folds(self):
        """The fine drape, read into every pixel: which way the cloth faces and how it folds."""
        self.fold = np.zeros((self.h, self.w))
        for k, p in enumerate(self.objs):
            if p.fine is None:
                continue
            fp, fn, fc = p.fine
            m = self.ob == k
            d, j = cKDTree(fp).query(self.p[m], k=3)
            w = 1 / (d + 1e-4)
            n = np.einsum('ij,ijk->ik', w, fn[j])
            f = np.where((n * self.n[m]).sum(1) > 0, 1.0, -1.0)                  # the inside of a sheet folds the other way
            self.n[m] = unit(n + 1e-12) * f[:, None]
            self.fold[m] = f * (w * fc[j]).sum(1) / w.sum(1)
        self.nx, self.ny, self.nz = self.n[..., 0], self.n[..., 1], self.n[..., 2]

    # ------------------------------------------------ choosing

    def of(self, *names):
        """Pixels of the parts called so."""
        return np.isin(self.ob, [i for i, p in enumerate(self.objs) if p.name in names])

    def facing(self, d, within=45):
        d = np.asarray(d, float)
        return self.on & (self.n @ (d / np.linalg.norm(d)) > math.cos(math.radians(within)))

    def blotch(self, scale, seed=0):
        return noise(self.p, scale, seed)

    def run(self, lines, step=.003, within=None):
        """Distance to the nearest of some runs of points, and how far along it that is. Metres."""
        d, s = np.full((self.h, self.w), 9.0), np.zeros((self.h, self.w))
        m = self.on if within is None else self.on & within
        pts, at, off = [], [], 0.0
        for q in lines:
            for a, b in zip(q[:-1], q[1:]):
                ln = float(np.linalg.norm(b - a))
                for t in np.arange(0, ln, step):
                    pts.append(a + (b - a) * t / max(ln, 1e-9))
                    at.append(off + t)
                off += ln
        if len(pts) and m.any():
            r, i = cKDTree(np.array(pts)).query(self.p[m])
            d[m], s[m] = r, np.array(at)[i]
        return d, s

    # ------------------------------------------------ painting

    def _note(self, ramp, where):
        """Remember which run of colours these pixels were picked from."""
        r = ' '.join(RAMP[ramp] if isinstance(ramp, str) else ramp)
        if r not in self.ramps:
            self.ramps.append(r)
        self.which[where] = self.ramps.index(r) + 1

    def paint(self, ramp, value, where=None, form=.55, contact=1.3, edge=.8, dither=.3, band=None):
        """Lay a run of colours down at a value (a number or an array), shaded: form follows a light
        from above, contact darkens corners, edge adds the light and the dark lines."""
        m = self.on if where is None else self.on & where
        v = np.zeros((self.h, self.w)) + value
        v = v + form * (self.n @ ABOVE - .30) - contact * (1 - self.open) ** 1.2
        if band:
            a, lo, hi, d = band
            v = v + d * np.clip((a - lo) / (hi - lo), 0, 1)
        v = np.where(self.hi < .95, v + edge * .5, v)
        v = np.where(self.lo < .95, v - edge, v)
        self.pix.shade(0, 0, ramp, v, dither, m)
        self._note(ramp, m)
        return self

    def cloth(self, ramp, value, where, form=.75, folds=.9, mottle=.35, scale=.22, contact=1.2, edge=.7, dither=.5, seed=3, band=None):
        """A garment's own colour: form from the drape, a dark and a light for every fold, and
        the slow unevenness of cloth that has been washed."""
        f = self.fold
        v = value + folds * np.where(f < 0, f * 1.15, f * .75) + mottle * (self.blotch(scale, seed) - .5) * 2
        return self.paint(ramp, v, where, form=form, contact=contact, edge=edge, dither=dither, band=band).tidy(where)

    def flat(self, c, where):
        """One plain colour, no shading."""
        self.pix.a[self.on & where] = (*rgb(c), 255)
        return self

    def line(self, ramp, value, where, dither=0):
        """Colour by rule but without form: seams, stitches, stripes."""
        self.pix.shade(0, 0, ramp, np.zeros((self.h, self.w)) + value, dither, self.on & where)
        return self

    def wear(self, ramp, value, amount=.3, where=None, scale=.09, seed=1, width=1.6):
        """Rubbed where hands reach: broken marks along outer edges."""
        m = self.on & (self.hi < width) & (self.blotch(scale, seed) > 1 - amount) & (self.open > .55)
        return self.line(ramp, value, m if where is None else m & where)

    def grime(self, ramp, value, amount=.35, where=None, scale=.16, seed=2):
        """Dirt gathers in corners."""
        k = (1 - self.open) * 1.4 + (self.blotch(scale, seed) - .5) * .7
        m = self.on & (k > 1 - amount)
        return self.line(ramp, value, m if where is None else m & where)

    def tidy(self, where=None, rounds=2, few=2):
        """No lonely pixels: one with fewer than `few` like it around it takes the commonest colour there.
        Before stitches, not after."""
        m = self.on if where is None else self.on & where
        yy, xx = np.nonzero(m)
        if not len(yy):
            return self
        box = np.s_[max(yy.min() - 1, 0):yy.max() + 2, max(xx.min() - 1, 0):xx.max() + 2]
        a, on, m = self.pix.a[box], self.on[box], m[box]
        for _ in range(rounds):
            c = a[..., :3].astype(int)
            key = np.where(on, c[..., 0] << 16 | c[..., 1] << 8 | c[..., 2], -1)
            pad = np.pad(key, 1, constant_values=-1)
            h, w = key.shape
            K = np.stack([pad[1 + y:1 + y + h, 1 + x:1 + x + w] for y in (-1, 0, 1) for x in (-1, 0, 1) if y or x], -1)
            same = (K == key[..., None]).sum(-1)
            n = (K[..., None] == K[..., None, :]).sum(-1) * (K >= 0)
            best = np.take_along_axis(K, n.argmax(-1)[..., None], -1)[..., 0]
            go = m & (same < few) & (n.max(-1) > same)
            a[go, 0], a[go, 1], a[go, 2] = best[go] >> 16 & 255, best[go] >> 8 & 255, best[go] & 255
        return self

    def nap(self, long=5, seed=7):
        """Short upright strokes, -1 to 1, one pixel wide: the pile of a brushed or shaggy cloth."""
        rng = np.random.default_rng(seed)
        Y, X = np.mgrid[:self.h, :self.w]
        return rng.random((self.h // long + 2, self.w))[(Y + rng.integers(0, long, self.w)[X]) // long, X] * 2 - 1

    def nudge(self, ramp, by, where, dither=.35):
        """Lighter or darker by a step or part of one, whatever is there already."""
        cols = np.array([rgb(c) for c in (RAMP[ramp] if isinstance(ramp, str) else ramp)], float)
        m = self.on & where
        a = self.pix.a[m][:, :3].astype(float)
        i = ((a[:, None] - cols[None]) ** 2).sum(-1).argmin(1)
        yy, xx = np.nonzero(m)
        t = BAYER[yy % 4, xx % 4] - .5
        b = np.broadcast_to(by, m.shape)[m] if np.ndim(by) else by
        j = np.clip(np.round(i + b + t * dither), 0, len(cols) - 1).astype(int)
        self.pix.a[m, :3] = cols[j].astype(np.uint8)
        return self

    def tinge(self, colour, much, where):
        """What is there, some way towards a colour."""
        m = self.on & where
        a = self.pix.a[m][:, :3].astype(float)
        self.pix.a[m, :3] = np.round(a + (np.array(rgb(colour), float) - a) * (much[m][:, None] if np.ndim(much) else much)).astype(np.uint8)
        return self

    def seam(self, ramp, d, where, dark=-1.0, light=.6):
        """A sunk line and the swell beside it. d from run()."""
        px = 1 / self.density
        self.nudge(ramp, dark, where & (d < px * .62), 0)
        return self.nudge(ramp, light, where & (d >= px * .62) & (d < px * 1.7), .4)

    def done(self, name, keep=False):
        """Spread colour past the edges of every piece, and hand the picture to the parts. keep: which colour is where, in palettes/."""
        a, on = self.pix.a, self.on.copy()
        if self.ramps and keep:
            (HERE / 'palettes').mkdir(exist_ok=True)
            np.savez_compressed(HERE / 'palettes' / f'{name}.npz', a=a[..., :3], which=self.which, on=self.on, ramps=np.array(self.ramps))
        for _ in range(3):
            for ax, st in ((0, 1), (0, -1), (1, 1), (1, -1)):
                src, ok = np.roll(a, st, ax), np.roll(on, st, ax)
                take = ok & ~on
                a[take] = src[take]
                on |= take
        a[~on] = (*rgb(('petrol', 1)), 255)
        if self.clear is not None:                               # pixels to be seen through, on a _cut material
            a[self.clear, 3] = 0
        self.wd.pictures[name] = self.pix
        for p in self.objs:
            p.stuff = name
        return self


# ---------------------------------------------------------------- skin and faces

HAIRLINE = [(0, 46), (30, 44), (50, 34), (66, 16), (76, -10), (84, -12), (90, 6), (104, 4), (112, -20), (140, -30), (180, -33)]


def skin(s, ramp, hair, blush='#d08a6a', value=2.45, line=HAIRLINE, bags=.6, stubble=0.0, parts=('head', 'hand'), lines=0.0):
    """Skin on the head and hands. No dither: flat steps with clean edges, as faces are drawn.
    line: where hair begins, degrees up at degrees round (None: nowhere). bags: how tired. lines: how old."""
    m, hd = s.of(*parts), s.of('head')
    x, y, z = s.x, s.y, s.z
    v = value + .25 * np.clip((z - 1.30) / .25, -.5, 1)
    g = lambda cx, cz, rx, rz: np.exp(-((np.abs(x) - cx) / rx) ** 2 - ((z - cz) / rz) ** 2) * (s.ny < .2) * hd
    v = v - 1.1 * g(.044, 1.468, .024, .009)                         # under the brow
    v = v - .75 * g(.021, 1.420, .007, .026) - .9 * g(.012, 1.377, .016, .006)      # beside and under the nose
    v = v - bags * g(.046, 1.427, .017, .006)
    v = v - .7 * g(0, 1.323, .022, .006) - .5 * g(.074, 1.362, .014, .024)
    v = v + .55 * g(0, 1.415, .008, .030) + .45 * g(.066, 1.402, .020, .012) + .3 * g(0, 1.51, .06, .018) + .35 * g(0, 1.297, .018, .009)
    if lines:
        k = np.abs(x)
        fold = np.exp(-((k - .034 - (1.385 - z) * .32) / .0055) ** 2) * (z > 1.335) * (z < 1.392)      # from the nose to the corners of the mouth
        crow = np.exp(-((z - 1.448 - (k - .085) * .5) / .004) ** 2) * (k > .080) * (k < .100)
        v = v - lines * (fold + .8 * crow + .6 * g(0, 1.516, .040, .004)) * hd * (s.ny < .1)
    s.paint(ramp, v, m, form=.95, contact=1.0, edge=.25, dither=0).tidy(m, 3, 3)
    warm = np.maximum(g(.064, 1.395, .021, .017), np.maximum(.9 * g(0, 1.394, .013, .010), .9 * hd * (np.abs(x) > .125) * np.exp(-((z - 1.43) / .05) ** 2)))
    s.tinge(blush, .5, hd & (warm > .5) & (s.ny < .3))
    if line is not None:
        a = np.degrees(np.arctan2(np.abs(x), -(y - .005)))
        e = np.degrees(np.arctan2(z - 1.465, np.hypot(x, y - .005)))
        up = e - np.interp(a, [p[0] for p in line], [p[1] for p in line])
        n = 7 * (s.blotch(.014, 21) - .5)
        ear = np.abs(x) > .122
        s.paint(hair, 1.2, hd & (up + n > 0) & ~ear, form=.5, dither=0)
    if stubble:
        j = hd & (z < 1.372) & (y < .0) & (z > 1.27) & (np.hypot(x / .05, (z - 1.347) / .012) > .8)
        s.nudge(ramp, -stubble, j, .5)
    return s


def face(w, ramp, brow, iris=('#2a1c18', '#5a3a26'), lip='#a85a48', **kw):
    """The eyes and the mouth: their own pictures, showing the first cell. kw: as faces.eyes()."""
    import faces
    for name, art, grid in (('eyes_cut', faces.eyes(ramp, brow, iris, **kw), faces.EYE_GRID), ('mouth_cut', faces.mouth(ramp, lip), faces.MOUTH_GRID)):
        a = art.a                                                # see-through pixels take the colour of the skin,
        a[a[..., 3] == 0, :3] = rgb(ramp[2])                     # so that no dark edge creeps in when small
        w.pictures[name] = art
        for p in w.of(name):
            p.stuff = name
            p.uv = np.stack([p.uv[..., 0] / grid[0], 1 - (1 - p.uv[..., 1]) / grid[1]], -1)


# ---------------------------------------------------------------- colours

def _oklab(h):
    c = lin(h)
    m = np.cbrt(np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]) @ c)
    return np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]]) @ m


def _hex(lab):
    m = (np.array([[1, .3963377774, .2158037573], [1, -.1055613458, -.0638541728], [1, -.0894841775, -1.2914855480]]) @ lab) ** 3
    c = np.clip(np.array([[4.0767416621, -3.3077115913, .2309699292], [-1.2684380046, 2.6097574011, -.3413193965], [-.0041960863, -.7034186147, 1.7076147010]]) @ m, 0, 1)
    c = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
    return '#%02x%02x%02x' % tuple(int(round(v * 255)) for v in c)


def ramp(colour, down=3, up=3, step=.075, cool=8, warm=9, dull=.10):
    """A run of colours round one: darker ones lean towards blue and keep their strength, lighter ones
    lean towards lamplight and lose some. The colour itself is number `down`."""
    L, a, b = _oklab(colour)
    C, h = math.hypot(a, b), math.degrees(math.atan2(b, a))
    C = max(C, .012)
    out = []
    for k in range(-down, up + 1):
        far = lambda to: (to - h + 180) % 360 - 180
        g = math.copysign(min(abs(far(265 if k < 0 else 95)), abs(k) * (cool if k < 0 else warm)), far(265 if k < 0 else 95))
        s = step * (1 - .10 * abs(k)) if k < 0 else step * (1 - .06 * k)
        L2 = np.clip(L + k * s, .06 + .02 * (k + down), .985)
        C2 = C * (1 - dull * k if k > 0 else 1 - .05 * abs(k))
        t = math.radians(h + g)
        out.append(_hex(np.array([L2, C2 * math.cos(t), C2 * math.sin(t)])))
    return out
