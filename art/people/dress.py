"""The Blender half: takes sewn Parts (sew.save), paints them, and makes one skinned model.

    d = D.Wardrobe('moth.npz')          # one object per part, standing as they hang
    s = D.Cloth(d.objs)                 # house.paint.Skin, plus folds, seams and stitches
    s.cloth(OLIVE, 2.4, s.of('coat'))
    ...
    d.finish(s, 'moth', rig)            # material, one mesh, rest pose, weights

Painted as they hang, because that is how they are seen; put back in the rest pose after."""
import math
import pathlib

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
            if f'{i}_nor' in d:
                o.data.normals_split_custom_set_from_vertices([tuple(v) for v in d[f'{i}_nor']])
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
        groups = {name: self.of(*members) for name, members in groups.items()}      # before any are joined
        for name, obs in groups.items():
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


ABOVE = np.array([0, -.40, .92])               # people turn round, so their painted light comes from above


class Cloth(P.Skin):
    """The house painter with a tailor's eye."""

    def __init__(self, wardrobe, objs=None, calm=5, **kw):
        self.wd = wardrobe
        super().__init__(objs or wardrobe.objs, **kw)
        self.open = self.soft(self.open, calm)
        self.which, self.ramps = np.zeros((self.h, self.w), np.uint8), []
        self._folds()

    def _note(self, ramp, where):
        """Remember which run of colours these pixels were picked from, for repaint.py."""
        r = ' '.join(P.RAMP[ramp] if isinstance(ramp, str) else ramp)
        if r not in self.ramps:
            self.ramps.append(r)
        self.which[where] = self.ramps.index(r) + 1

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

    def paint(self, ramp, value, where=None, form=.55, contact=1.3, edge=.8, dither=.3, band=None):
        """As the house painter's, but lit from above."""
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
                f = 1.0 if n @ self.n[y, x] > 0 else -1.0            # the inside of a sheet folds the other way
                self.n[y, x] = n * f / (np.linalg.norm(n) + 1e-9)
                self.fold[y, x] = f * (w @ fc[j]) / w.sum()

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
        return self.paint(ramp, v, where, form=form, contact=contact, edge=edge, dither=dither, band=band).tidy(where)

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

    def done(self, name, **kw):
        old = bpy.data.materials.get(name)
        if old:
            old.name = name + ' as cut'                          # or the new one would be called apron.001
        keep = pathlib.Path(__file__).resolve().parent / 'palettes'
        keep.mkdir(exist_ok=True)
        np.savez_compressed(keep / f'{name}.npz', a=self.pix.a[..., :3], which=self.which, on=self.on, ramps=np.array(self.ramps))
        made = super().done(name, **kw)
        if getattr(self, 'clear', None) is not None:             # pixels to be seen through, on a _cut material
            self.pix.a[self.clear, 3] = 0
            for im in {n.image for m in made.values() for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'}:
                im.pixels.foreach_set((self.pix.a[::-1].astype(np.float32) / 255).ravel())
                im.update()
                im.pack()
        return made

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

    def tinge(self, colour, much, where):
        """What is there, some way towards a colour."""
        m = self.on & where
        a = self.pix.a[m][:, :3].astype(float)
        self.pix.a[m, :3] = np.round(a + (np.array(P.rgb(colour), float) - a) * much).astype(np.uint8)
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
    s.paint(ramp, v, m, form=.95, contact=1.0, edge=.25, dither=0).tidy(m, 3, 3)
    warm = np.maximum(g(.064, 1.395, .021, .017), np.maximum(.9 * g(0, 1.394, .013, .010), .9 * (np.abs(x) > .125) * np.exp(-((z - 1.43) / .05) ** 2)))
    s.tinge(blush, .55, hd & (warm > .5) & (s.ny < .3))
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


def dyed(path, **colours):
    """Give materials of a finished .glb a colour that multiplies their paint: dyed(path, apron='#e4572e').
    The game changes it with material.set_shader_parameter("albedo", Color)."""
    import json
    import struct
    p = H.ROOT / path
    b = p.read_bytes()
    n = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + n])
    for m in j['materials']:
        if m['name'] in colours:
            m.setdefault('pbrMetallicRoughness', {})['baseColorFactor'] = [*H.lin(colours[m['name']])[:3], 1]
    t = json.dumps(j, separators=(',', ':')).encode()
    t += b' ' * (-len(t) % 4)
    rest = b[20 + n:]
    p.write_bytes(b[:8] + struct.pack('<I', 20 + len(t) + len(rest)) + struct.pack('<I', len(t)) + b[16:20] + t + rest)


def face(w, ramp, brow, iris=('#2a1c18', '#5a3a26'), lip='#a85a48', big=0, thick=2, lash='#33201a', white='#e9e4d4', mild=0):
    """The eyes and the mouth: their own pictures, showing the first cell."""
    import faces
    for name, art, grid in (('eyes_cut', faces.eyes(ramp, brow, iris, white=white, big=big, thick=thick, lash=lash, mild=mild), faces.EYE_GRID), ('mouth_cut', faces.mouth(ramp, lip), faces.MOUTH_GRID)):
        # see-through pixels take the colour of the skin, so that no dark edge creeps in when small
        a = art.a
        a[a[..., 3] == 0, :3] = P.rgb(ramp[2])
        old = bpy.data.materials.get(name)
        if old:
            old.name = name + ' as cut'                          # or the new one would be called eyes_cut.001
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
