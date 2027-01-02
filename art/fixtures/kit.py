"""What the fittings share, on top of art/lib. Read house.py and paint.py first.

    import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from kit import *

The rules every fitting follows:
- Unique parts are painted once, then copied. A wire, a ticket, a carton is one model.
- Big fittings are painted at 64 pixels a unit, things you could pick up at 128.
- Wire is geometry, never cut-out texture, and never thinner than 20 mm. See `wire`.
- Whatever the player may recolour wears `tint_panel`: greys, times a colour. See `tintable`.
- Paper is its own thin sheet with its own drawing, never paint on the thing behind it."""
import hashlib
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

import house as H
import paint as P
from pix import RAMP, Pix, rgb  # noqa: F401

BIG, SMALL = 64, 128
MINT = '#8fc3aa'
OUT = 'native/assets/models/fixtures'
SEE = 'docs/native/evidence/fixtures'
ARGS = H.args


def fine(name, k=4):
    """A ramp with k steps between neighbours, for surfaces where one house step is too loud.
    A value v on the house ramp is v * k here."""
    c = np.array([rgb(x) for x in (RAMP[name] if isinstance(name, str) else name)], float)
    t = np.arange((len(c) - 1) * k + 1) / k
    return [tuple(int(round(v)) for v in c[min(int(q), len(c) - 2)] * (1 - (q - min(int(q), len(c) - 2))) + c[min(int(q), len(c) - 2) + 1] * (q - min(int(q), len(c) - 2))) for q in t]


# Greys for whatever takes a tint. A little petrol in the darks, so that shadow turns cooler
# whatever colour the player picks; the light end is nearly white, so the colour stays true.
TINT = ['#2c3638', '#4b5759', '#717b7b', '#949c9a', '#b3b8b4', '#cdd0cb', '#e4e5e0', '#fbfbf7']


class Tiles:
    """The game's axes about the middle of a footprint: x right, h up, z towards the camera."""

    def __init__(self, cx, cz):
        self.cx, self.cz = cx, cz

    def at(self, x, h, z):
        return Vector((x - self.cx, self.cz - z, h))

    def slab(self, name, x, h, z, **kw):
        """A box from edge to edge: x, h and z are (from, to)."""
        return H.box(name, x[1] - x[0], z[1] - z[0], h[1] - h[0], at=self.at((x[0] + x[1]) / 2, h[0], (z[0] + z[1]) / 2), **kw)

    def back(self, p):
        """A Blender point as (x, h, z) in the game."""
        return (round(p[0] + self.cx, 3), round(p[2], 3), round(self.cz - p[1], 3))


# ---------------------------------------------------------------- shapes

def wire(name, pts, r=.0105, sides=4, caps=False, mat=None):
    """A drawn wire. Four sides standing on an edge: one face up, one down, one each way, so
    it always has a lit side and a dark one, and it costs eight triangles a stretch."""
    return H.tube(name, pts, r, seg=sides, caps=caps, mat=mat, smooth=1)


def run(name, pts, r=.0105, mat=None):
    """A wire with mitred corners whose four flats face up, down and sideways, so that every
    copy catches the tubes along its top. For shelves and grids; `wire` is for loose curves."""
    P = [Vector(p) for p in pts]
    D = [(b - a).normalized() for a, b in zip(P, P[1:])]
    side = D[0].cross(Vector((0, 0, 1)))
    side = side.normalized() if side.length > .1 else Vector((1, 0, 0))
    up = side.cross(D[0])
    O = [(side * i + up * j) * r for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    v, f = [P[0] + o for o in O], [(0, 1, 2, 3)]
    for i in range(1, len(P)):
        if i < len(D):
            m = (D[i - 1] + D[i]).normalized()
            v += [P[i] + o - D[i - 1] * (o.dot(m) / D[i - 1].dot(m)) for o in O]
            q = D[i - 1].rotation_difference(D[i])
            O = [q @ o for o in O]
        else:
            v += [P[i] + o for o in O]
        a, b = 4 * i - 4, 4 * i
        f += [(a + j, b + j, b + (j + 1) % 4, a + (j + 1) % 4) for j in range(4)]
    f.append(tuple(range(len(v) - 1, len(v) - 5, -1)))
    return H.mesh(name, v, f, mat=mat)


def lay(o, at=(0, 0, 0), turn=0.0, tilt=0.0, roll=0.0, name=None):
    """A copy of a painted part, somewhere else. Shares nothing with the first one."""
    c = o.copy()
    c.data = o.data.copy()
    H.link(c)
    c.parent = None
    c.matrix_world = Matrix.Translation(Vector(at)) @ Euler((math.radians(tilt), math.radians(roll), math.radians(turn))).to_matrix().to_4x4()
    if name:
        c.name = name
    return c


def fix(o):
    """Bake where a thing stands into its points, so its own place is the origin."""
    o.data.transform(o.matrix_basis)
    o.matrix_basis = Matrix()
    o.data.update()
    return o


def weld(objs, name, origin=None):
    """Join painted parts into one object, its origin at `origin` (world)."""
    objs = [o for o in objs if o]
    for o in objs:
        m = o.matrix_world.copy()
        o.parent = None
        o.matrix_basis = Matrix()
        o.data.transform(m)
    o = H.join(objs, name) if len(objs) > 1 else objs[0]
    o.name = o.data.name = name
    if origin is not None:
        o.data.transform(Matrix.Translation(-Vector(origin)))
        o.location = origin
    o.data.update()
    return o


def hang(o, parent, keep=True):
    """Make o a child of parent without moving it."""
    bpy.context.view_layer.update()
    m = o.matrix_world.copy()
    o.parent = parent
    o.matrix_parent_inverse = Matrix()
    if keep:
        o.matrix_basis = parent.matrix_world.inverted() @ m
    return o


def sheet(name, w, h, curl=0.0, n=1, mat=None, thick=0.0):
    """A piece of paper lying flat, its lower edge at the origin and its face up. curl lifts
    the far end. Its drawing covers it from corner to corner."""
    v, f, uv = [], [], []
    for i in range(n + 1):
        t = i / n
        a = curl * max(0, t - .45) ** 2 * 3
        v += [(-w / 2, h * t - a * .25, a), (w / 2, h * t - a * .25, a)]
    for i in range(n):
        f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        uv += [(0, i / n), (1, i / n), (1, (i + 1) / n), (0, (i + 1) / n)]
    return H.mesh(name, v, f, uvs=uv, mat=mat)


def round_rect(x, z, r, n=3):
    """A rounded rectangle seen from above, x and z its half sizes: points (x, z), from the
    front left corner on round by the right."""
    out = []
    for i, (sx, sz) in enumerate(((-1, 1), (1, 1), (1, -1), (-1, -1))):
        for k in range(n + 1):
            a = math.radians(180 + 90 * i + 90 * k / n)
            out.append((sx * (x - r) + r * math.cos(a), sz * (z - r) - r * math.sin(a)))
    return out


def loft(name, loops, tiles, close=(False, False), mat=None, smooth=50):
    """Skin over closed loops of as many points each: loops are (points (x, z), height)."""
    n = len(loops[0][0])
    v = [tiles.at(x, h, z) for pts, h in loops for x, z in pts]
    f = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(loops) - 1) for i in range(n)]
    if close[0]:
        f.append(tuple(range(n))[::-1])
    if close[1]:
        f.append(tuple(range(len(v) - n, len(v))))
    return H.smoothed(H.mesh(name, v, f, mat=mat), smooth)


def bent(o, at, tiles, turn=0.0, tilt=0.0, roll=0.0):
    """Turn a part about a point in the game's axes: turn on the floor, tilt back, roll sideways."""
    p = tiles.at(*at)
    o.data.transform(Matrix.Translation(p) @ Euler((math.radians(tilt), math.radians(roll), math.radians(turn))).to_matrix().to_4x4() @ Matrix.Translation(-p))
    o.data.update()
    return o


def gone_cards(paper, name, at, reach, tiles, lift=0.0):
    """Sold out: one card for whoever stands in front, one for either side. at: where the
    front one stands; reach: how far the others are from the middle, (across, back)."""
    x, h, z = at
    o = [paper.upright('gone', 'gone', tiles.at(x, h, z), w=25 / SOUTH[0], h=12 / SOUTH[1], lean=8)]
    for k in (1, -1) if reach else ():
        o.append(paper.upright('gone', 'gone', tiles.at(x + k * reach[0], h, z - reach[1]), face=90 * k, w=12 / EAST[0], h=12 / SOUTH[1], lean=8))
    return o


def drop_faces(o, test):
    """Take away faces nobody can ever see: test(face) says which."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if test(f)], context='FACES')
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    return o


# ---------------------------------------------------------------- materials

def tintable(o_or_mat, colour=MINT):
    """Multiply a painted grey by a colour that Godot sees as the material's own albedo."""
    m = o_or_mat
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    t = next(x for x in n if x.type == 'TEX_IMAGE')
    x = n.new('ShaderNodeMix')
    x.data_type, x.blend_type, x.clamp_result = 'RGBA', 'MULTIPLY', False
    a, c, r = (next(s for s in q if s.type == 'RGBA' and s.identifier.startswith(k)) for q, k in ((x.inputs, 'A_'), (x.inputs, 'B_'), (x.outputs, 'Result_')))
    next(s for s in x.inputs if s.identifier == 'Factor_Float').default_value = 1.0
    c.default_value = (*H.lin(colour), 1)
    l.new(t.outputs['Color'], a)
    l.new(r, b.inputs['Base Color'])
    return m


class Papers:
    """Every flat drawing of a fitting on one texture: notices, tickets, cards, cartons.
    Give it all the drawings at once, {name: Pix}; then cut sheets and cartons out of it."""

    def __init__(self, name, art, pad=2):
        self.name, self.art, self.at = name, art, {}
        order = sorted(art, key=lambda k: (-art[k].h, -art[k].w))
        for W, Hh in sorted(((1 << a, 1 << b) for a in range(4, 11) for b in range(4, 11) if abs(a - b) < 2), key=lambda t: t[0] * t[1]):
            x = y = row = 0
            at = {}
            for k in order:
                w, h = art[k].w + 2 * pad, art[k].h + 2 * pad
                if x + w > W:
                    x, y, row = 0, y + row, 0
                if w > W or y + h > Hh:
                    break
                at[k] = (x + pad, y + pad)
                x, row = x + w, max(row, h)
            if len(at) == len(art):
                break
        self.at, self.pix = at, Pix(W, Hh, ('petrol', 1))
        for k, (x, y) in at.items():
            q = np.pad(art[k].a, ((pad, pad), (pad, pad), (0, 0)), mode='edge')
            self.pix.a[y - pad:y - pad + q.shape[0], x - pad:x - pad + q.shape[1]] = q
        self.mat = H.mat(name, self.pix)

    def uv(self, k, v0=0.0, v1=1.0):
        """Corners of a drawing: bottom left, bottom right, top right, top left."""
        (x, y), p = self.at[k], self.art[k]
        W, Hh = self.pix.w, self.pix.h
        a, b = x / W, (x + p.w) / W
        lo, hi = 1 - (y + p.h) / Hh, 1 - y / Hh
        c, d = lo + (hi - lo) * v0, lo + (hi - lo) * v1
        return [(a, c), (b, c), (b, d), (a, d)]

    def sheet(self, name, k, density=SMALL, w=None, h=None, at=(0, 0, .003), turn=0.0, curl=0.0, n=1):
        """A piece of paper lying on its back, its middle at `at`. curl lifts its far end."""
        p = self.art[k]
        w, h = w or p.w / density, h or p.h / density
        v, f, uv = [], [], []
        for i in range(n + 1):
            t = i / n
            a = curl * max(0, t - .4) ** 2 * 3
            v += [(-w / 2, h * (t - .5) - a * .3, a), (w / 2, h * (t - .5) - a * .3, a)]
        for i in range(n):
            f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
            uv += self.uv(k, i / n, (i + 1) / n)
        o = H.mesh(name, v, f, uvs=uv, mat=self.mat)
        o.data.transform(Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(turn), 4, 'Z'))
        return o

    def upright(self, name, k, at, face=0.0, lean=0.0, density=SMALL, w=None, h=None, roll=0.0):
        """A sheet on a wall, its middle at `at`. face 0 looks to the front, 90 to the right."""
        o = self.sheet(name, k, density, w, h, at=(0, 0, 0))
        o.data.transform(Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(face), 4, 'Z') @ Matrix.Rotation(math.radians(90 - lean), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Z'))
        return o

    def carton(self, name, w, d, h, front, top=None, side=None, back=None, at=(0, 0, 0), lip=0.0):
        """A box wearing drawings. The bottom is left off; so is the back unless it has one."""
        x, y = w / 2, d / 2
        v = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, h), (x, -y, h), (x, y, h + lip), (-x, y, h + lip)]
        f, uv = [(0, 1, 5, 4)], self.uv(front)
        for k, q in ((top or front, (4, 5, 6, 7)), (side or front, (1, 2, 6, 5)), (side or front, (3, 0, 4, 7))) + (((back, (2, 3, 7, 6)),) if back else ()):
            f.append(q)
            uv = uv + self.uv(k)
        o = H.mesh(name, [Vector(p) + Vector(at) for p in v], f, uvs=uv, mat=self.mat)
        return o


def cord(name, pts, r=.009, sides=5, colour=('slate', 1), light=('slate', 3), curly=True):
    """A lead. Curly ones are ringed light and dark; the rings are a drawing that repeats."""
    o = H.tube(name, pts, r, seg=sides, caps=True, smooth=80)
    me = o.data
    key = 'cord_' + ''.join(map(str, colour)) + ('_c' if curly else '')
    m = bpy.data.materials.get(key)
    if not m:
        p = Pix(1, 4, colour)
        if curly:
            p.rect(0, 0, 1, 1, light).rect(0, 2, 1, 1, light)
        m = H.mat(key, p)
    me.materials.clear()
    me.materials.append(m)
    run = [0.0]
    for a, b in zip(pts, pts[1:]):
        run.append(run[-1] + (Vector(b) - Vector(a)).length)
    uv = me.uv_layers.new(name='UVMap').data
    for l in me.loops:
        uv[l.index].uv = (.5, run[min(l.vertex_index // sides, len(run) - 1)] * 24)
    return o


# ---------------------------------------------------------------- painting

class Coat(P.Skin):
    """A Skin that also knows boards, scratches, rings and rust. Set `tiles` to speak in game axes."""

    def __init__(self, objs, density=BIG, tiles=None, **kw):
        super().__init__(objs, density=density, **kw)
        self.tiles = tiles
        if tiles:
            self.gx, self.gz = self.x + tiles.cx, tiles.cz - self.y

    def _ao(self, rays, reach, near, floor):
        """The slow part, kept in the review folder until a shape changes."""
        k = hashlib.md5(repr((rays, reach, floor, self.w, self.h)).encode())
        for o in [*self.objs, *near]:
            k.update(np.round([o.matrix_world @ v.co for v in o.data.vertices], 5).tobytes())
        k.update(np.round(self.p, 4).tobytes())
        f = H.ROOT / f'art/fixtures/review/shade/{k.hexdigest()}.npy'
        if f.exists():
            self.open = np.load(f).astype(float)
            return
        super()._ao(rays, reach, near, floor)
        f.parent.mkdir(parents=True, exist_ok=True)
        np.save(f, self.open.astype(np.float16))

    # where things are -------------------------------------------------

    @property
    def along(self):
        """Distance along a wall, whichever way it faces."""
        return np.where(np.abs(self.nx) > np.abs(self.ny), self.y, self.x)

    def px(self, d):
        """A distance in units, in texture pixels."""
        return np.asarray(d) * self.density

    # surfaces -----------------------------------------------------------

    def boards(self, pitch, seed=0, start=0.0, axis=None):
        """Upright boards. Returns which board each pixel is on, a small value for it, and
        how many pixels it is from the joint on its left."""
        a = (self.along if axis is None else axis) - start
        i = np.floor(a / pitch).astype(int)
        r = np.random.default_rng(seed).uniform(-1, 1, 512)
        return i, r[i % 512], self.px(a - i * pitch)

    def scratches(self, n, where, u, v, ramp, value, length=(.05, .3), lean=.35, seed=0, width=.8):
        """Straight marks something heavy left. u runs along them, v across."""
        g = random.Random(seed)
        U, V = np.asarray(u), np.asarray(v)
        ys, xs = np.nonzero(where)
        if not len(ys):
            return self
        m = np.zeros_like(where)
        for _ in range(n):
            k = g.randrange(len(ys))
            u0, v0, L, t = U[ys[k], xs[k]], V[ys[k], xs[k]], g.uniform(*length), g.uniform(-lean, lean)
            d = np.abs((V - v0) - t * (U - u0))
            m |= where & (self.px(d) < width / 2) & (np.abs(U - u0) < L / 2)
        return self.line(ramp, value, m)

    def ring(self, u, v, r, where, ramp, value, w=1.0, gap=.25, seed=0):
        """What a wet cup leaves: a ring, never closed."""
        a = np.arctan2(v, u)
        d = np.abs(np.hypot(u, v) - r)
        hole = np.sin(a + seed) > 1 - gap * 2
        return self.line(ramp, value, where & (self.px(d) < w / 2) & ~hole)

    def rust(self, where, amount=.3, scale=.05, seed=4):
        """Where the coat has cracked at a weld: a brown bruise with a dark heart."""
        b = self.blotch(scale, seed)
        self.line('wood', 3, where & (b > 1 - amount))
        return self.line('wood', 1.6, where & (b > 1 - amount * .55))

    def stamp(self, where, art, **kw):
        """A decal that only lands where you say. On a bench every thing has its own zero, so
        a label meant for one of them would otherwise print on them all."""
        on = self.on
        self.on = on & where
        self.decal(art, **kw)
        self.on = on
        return self

    def alpha(self, where, a):
        """How see-through these pixels are, 0 to 255."""
        self.pix.a[self.on & where, 3] = a
        return self


# ---------------------------------------------------------------- lettering

from prints import EAST, GATE, SOUTH, hand, loud, paper, wide  # noqa: E402,F401


def tag(price, w=20, h=9, back=('cream', 3), ink=('slate', 0), seed=0):
    """A shelf ticket: a bar for the name, the price in figures."""
    p = Pix(w, h, back)
    p.rect(1, 1, w - 2 - wide(price) - 1, 2, ('putty', 2))
    p.rect(1, 4, max(2, (w - 3 - wide(price)) * 2 // 3), 1, ('putty', 3))
    p.text(w - wide(price) - 1, 2, price, ink)
    p.rect(0, h - 1, w, 1, ('putty', 3))
    return p


# ---------------------------------------------------------------- stock

def measured(kind):
    """What the rules of the game know about a fitting. Sizes and shelf places come from here."""
    return json.loads((H.ROOT / 'docs/native/baseline/measured.json').read_text('utf8'))['fittings'][kind]


def slots(kind):
    """Empties slot_<place>_<item>, exactly where the rules put stock."""
    return [H.empty(f'slot_{p}_{i:02d}', (x, -z, h)) for p, place in enumerate(measured(kind)['slots']) for i, (x, h, z) in enumerate(place)]


def stock(kind, goods, parent=None):
    """For looking only, never for export: the browser version's products on the shelves.
    goods: one (product, how many) for each place, or None."""
    out = []
    for place, g in zip(measured(kind)['slots'], goods):
        if not g:
            continue
        old = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(H.ROOT / f'native/assets/models/stand_in/products/{g[0]}.glb'))
        new = [o for o in bpy.data.objects if o not in old]
        o = weld([o for o in new if o.type == 'MESH'], f'stock_{g[0]}')
        for e in new:
            if e.name in bpy.data.objects and e is not o and e.type == 'EMPTY':
                bpy.data.objects.remove(e)
        n = random.Random(3)
        out += [lay(o, (x, -z, h), turn=n.uniform(-6, 6)) for x, h, z in place[:g[1]]]
        bpy.data.objects.remove(o)
    return out


# ---------------------------------------------------------------- looking

def look(name, objs, views='game', extra='', close=None, **kw):
    """A quick sheet in the review folder, which git ignores."""
    H.review(f'art/fixtures/review/{name}.jpg', objs, views=views, extra=extra, close=close, **kw)


def trial(name, objs):
    """A build to try in the viewer before it is good enough to ship."""
    return H.export(f'art/fixtures/review/{name}.glb', objs)


def ship(name, objs):
    """Export for the game and keep the editable file."""
    s = H.export(f'{OUT}/{name}.glb', objs)
    H.keep(f'art/fixtures/blend/{name}.blend')
    return s
