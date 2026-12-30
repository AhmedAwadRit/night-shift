"""The Blender half: takes sewn Parts (sew.save), paints them, and makes one skinned model.

    d = D.Wardrobe('moth.npz')          # one object per part, standing as they hang
    s = D.Cloth(d.objs)                 # house.paint.Skin, plus folds, seams and stitches
    s.cloth(OLIVE, 2.4, s.of('coat'))
    ...
    d.finish(s, 'moth', rig)            # material, one mesh, rest pose, weights

Painted as they hang, because that is how they are seen; put back in the rest pose after."""
import math

import bpy
import numpy as np
from mathutils.kdtree import KDTree

import flesh
import house as H
import paint as P
import rig as R


class Wardrobe:
    def __init__(self, path):
        d = np.load(path)
        self.d, self.objs, self.rest, self.w = d, [], {}, {}
        self.names = [str(n) for n in d['names']]
        count = {}
        for i, n in enumerate(self.names):
            Pt, F, uv = d[f'{i}_P'], d[f'{i}_F'], d[f'{i}_uv']
            faces = [[int(k) for k in f if k >= 0] for f in F]
            flat = np.concatenate([u[:len(f)] for u, f in zip(uv, faces)])
            count[n] = count.get(n, 0) + 1
            mt = str(d['mats'][i]) or n
            o = H.mesh(n, Pt, faces, flat, H.mat(mt, color='#8a8856'))
            H.smoothed(o, float(d['angles'][i]))
            self.objs.append(o)
            o['part'] = i
            self.rest[i], self.w[i] = d[f'{i}_R'], d[f'{i}_W']

    def of(self, *names):
        return [o for o in self.objs if o.name.split('.')[0] in names]

    def line(self, part, kind):
        """The named runs of points of every part called this."""
        out = []
        for i, n in enumerate(self.names):
            if n == part:
                j = 0
                while f'{i}_l_{kind}_{j}' in self.d:
                    out.append(self.d[f'{i}_l_{kind}_{j}'])
                    j += 1
        return out

    def finish(self, rig, groups):
        """groups: {'coat': [names]} makes one object of each group, back at rest and on the skeleton."""
        out = []
        for name, members in groups.items():
            obs = self.of(*members)
            W = []
            for o in obs:
                i = o['part']
                assert len(o.data.vertices) == len(self.rest[i]), (o.name, len(o.data.vertices), len(self.rest[i]))
                o.data.vertices.foreach_set('co', self.rest[i].astype(np.float32).ravel())
                o.data.update()
                W.append(self.w[i])
                # edges marked sharp by angle stay as they were judged when hanging
            o = H.join(obs, name) if len(obs) > 1 else obs[0]
            o.name = o.data.name = name
            # same picture, one slot
            keep, idx = {}, [p.material_index for p in o.data.polygons]
            slots = list(o.data.materials)
            for m in slots:
                keep.setdefault(m.name, len(keep))
            o.data.materials.clear()
            for m in keep:
                o.data.materials.append(bpy.data.materials[m])
            o.data.polygons.foreach_set('material_index', [keep[slots[i].name] for i in idx])
            R.bind(o, np.vstack(W), rig, names=[str(b) for b in self.d['bones']])
            out.append(o)
        return out


class Cloth(P.Skin):
    """The house painter with a tailor's eye."""

    def __init__(self, wardrobe, objs=None, **kw):
        self.wd = wardrobe
        super().__init__(objs or wardrobe.objs, **kw)
        self._folds()

    def _unwrap(self, angle):
        pass                                          # the pattern is the layout

    def _folds(self):
        """The fine drape, read into every pixel: which way the cloth faces and how it folds."""
        self.fold = np.zeros((self.h, self.w))
        for k, o in enumerate(self.objs):
            i = o['part']
            if f'{i}_fp' not in self.wd.d:
                continue
            fp, fn, fc = (self.wd.d[f'{i}_{q}'] for q in ('fp', 'fn', 'fc'))
            t = KDTree(len(fp))
            for j, p in enumerate(fp):
                t.insert(p, j)
            t.balance()
            for y, x in zip(*np.nonzero(self.ob == k)):
                s = t.find_n(self.p[y, x], 3)
                w = np.array([1 / (q[2] + 1e-4) for q in s])
                j = [q[1] for q in s]
                n = w @ fn[j]
                self.n[y, x] = n / (np.linalg.norm(n) + 1e-9)
                self.fold[y, x] = w @ fc[j] / w.sum()

    def run(self, lines, step=.003, within=None):
        """Distance to the nearest of some runs of points, and how far along it that is. Metres."""
        pts, at, off = [], [], 0.0
        for q in lines:
            for a, b in zip(q[:-1], q[1:]):
                ln = float(np.linalg.norm(b - a))
                for t in np.arange(0, ln, step):
                    pts.append(a + (b - a) * t / max(ln, 1e-9))
                    at.append(off + t)
                off += ln
        k = KDTree(len(pts))
        for i, p in enumerate(pts):
            k.insert(p, i)
        k.balance()
        d, s = np.full((self.h, self.w), 9.0), np.zeros((self.h, self.w))
        m = self.on if within is None else self.on & within
        for y, x in zip(*np.nonzero(m)):
            _, i, r = k.find(self.p[y, x])
            d[y, x], s[y, x] = r, at[i]
        return d, s

    # ---------------------------------------------------------------- paint

    def cloth(self, ramp, value, where, form=.75, folds=.9, mottle=.35, scale=.22, contact=1.2, edge=.7, dither=.5, seed=3, band=None):
        """A garment's own colour: form from the drape, a dark and a light for every fold, and
        the slow unevenness of cloth that has been washed."""
        f = self.fold
        v = value + folds * np.where(f < 0, f * 1.15, f * .75) + mottle * (self.blotch(scale, seed) - .5) * 2
        return self.paint(ramp, v, where, form=form, contact=contact, edge=edge, dither=dither, band=band)

    def nudge(self, ramp, by, where, dither=.35):
        """Lighter or darker by a step or part of one, whatever is there already."""
        cols = np.array([P.rgb(c) for c in (P.RAMP[ramp] if isinstance(ramp, str) else ramp)], float)
        m = self.on & where
        a = self.pix.a[m][:, :3].astype(float)
        i = ((a[:, None] - cols[None]) ** 2).sum(-1).argmin(1)
        yy, xx = np.nonzero(m)
        from pix import BAYER
        t = BAYER[yy % 4, xx % 4] - .5
        b = np.broadcast_to(by, m.shape)[m] if np.ndim(by) else by
        j = np.clip(np.round(i + b + t * dither), 0, len(cols) - 1).astype(int)
        self.pix.a[m, :3] = cols[j].astype(np.uint8)
        return self

    def seam(self, ramp, d, where, dark=-1.0, light=.6):
        """A sunk line and the swell beside it. d from run()."""
        px = 1 / self.density
        self.nudge(ramp, dark, where & (d < px * .62), 0)
        return self.nudge(ramp, light, where & (d >= px * .62) & (d < px * 1.7), .4)

    def stitch(self, colour, d, s, where, at=.016, on=2, off=1):
        """A row of stitches `at` metres from an edge."""
        px = 1 / self.density
        m = where & (np.abs(d - at) < px * .5) & (np.floor(s / px) % (on + off) < on)
        return self.flat(colour, m)


# ---------------------------------------------------------------- skin and faces

HAIRLINE = [(0, 46), (30, 44), (50, 34), (66, 16), (76, -10), (84, -12), (90, 6), (104, 4), (112, -20), (140, -30), (180, -33)]


def skin(s, ramp, hair, blush='#d08a6a', value=2.45, line=HAIRLINE, bags=.6, stubble=0.0, parts=('head', 'hand')):
    """Skin on the head and hands. No dither: flat steps with clean edges, as faces are drawn.
    line: where hair begins, degrees up at degrees round. bags: how tired."""
    m, hd = s.of(*parts), s.of('head')
    x, y, z = s.x, s.y, s.z
    v = value + .25 * np.clip((z - 1.30) / .25, -.5, 1)
    g = lambda cx, cz, rx, rz: np.exp(-((np.abs(x) - cx) / rx) ** 2 - ((z - cz) / rz) ** 2) * (s.ny < .2)
    v = v - 1.1 * g(.044, 1.468, .024, .009)                         # under the brow
    v = v - .75 * g(.021, 1.420, .007, .026) - .9 * g(.012, 1.377, .016, .006)      # beside and under the nose
    v = v - bags * g(.046, 1.427, .017, .006)
    v = v - .7 * g(0, 1.323, .022, .006) - .5 * g(.074, 1.362, .014, .024)
    v = v + .55 * g(0, 1.415, .008, .030) + .45 * g(.066, 1.402, .020, .012) + .3 * g(0, 1.51, .06, .018) + .35 * g(0, 1.297, .018, .009)
    s.paint(ramp, v, m, form=.95, contact=1.0, edge=.25, dither=0)
    warm = np.maximum(g(.062, 1.395, .020, .013), np.maximum(.9 * g(0, 1.394, .013, .010), .9 * (np.abs(x) > .125) * np.exp(-((z - 1.43) / .05) ** 2)))
    s.flat(blush, hd & (warm > .62) & (s.n @ P.LIGHT > -.25))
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


def face(w, ramp, brow, iris=('#2a1c18', '#5a3a26'), lip='#a85a48', big=0, thick=2, lash='#33201a'):
    """The eyes and the mouth: their own pictures, showing the first cell."""
    import faces
    for name, art, grid in (('eyes_cut', faces.eyes(ramp, brow, iris, big=big, thick=thick, lash=lash), faces.EYE_GRID), ('mouth_cut', faces.mouth(ramp, lip), faces.MOUTH_GRID)):
        # see-through pixels take the colour of the skin, so that no dark edge creeps in when small
        a = art.a
        a[a[..., 3] == 0, :3] = P.rgb(ramp[2])
        for o in w.of(name):
            m = H.mat(name + '_', H.image(name, art))
            m.name = name
            o.data.materials.clear()
            o.data.materials.append(m)
            uv = np.zeros(len(o.data.loops) * 2)
            o.data.uv_layers.active.data.foreach_get('uv', uv)
            uv = uv.reshape(-1, 2)
            uv = np.stack([uv[:, 0] / grid[0], 1 - (1 - uv[:, 1]) / grid[1]], 1)
            o.data.uv_layers.active.data.foreach_set('uv', uv.astype(np.float32).ravel())
            o.data.update()
