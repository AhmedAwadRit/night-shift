"""What the things outside share, on top of art/fixtures/kit.py. Read that first.

Everything is spoken of in the game's axes: x right (a bus and a car drive towards +x), h up,
z towards the shop and the camera. T.at(x, h, z) turns that into a Blender point. The road lies
at h -.12, the pavement at 0, the kerb's edge at z -3."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'fixtures')]
from kit import *  # noqa: E402,F401,F403
from kit import ARGS, Coat, H, Matrix, P, Papers, Pix, Tiles, Vector, bpy, fine, hang, lay, math, np, random, weld  # noqa: E402,F401
from pix import rgb  # noqa: E402,F401

T = Tiles(0, 0)
OUT = 'native/assets/models/street'
ROAD = -.12


class Skinned(Coat):
    """A Coat that says how much of its sheet it fills."""

    def done(self, name, **kw):
        print(f"SKIN {name}: {self.w} x {self.h}, {self.used:.0%} used")
        return super().done(name, **kw)


class Faces:
    """Faces one at a time, corners (x, h, z) in any order round, `out` a direction they look in."""

    def __init__(self):
        self.v, self.at, self.f = [], {}, []

    def add(self, pts, out):
        q = []
        for p in pts:
            k = tuple(round(float(c), 4) for c in p)
            if k not in self.at:
                self.at[k] = len(self.v)
                self.v.append(k)
            if self.at[k] not in q:
                q.append(self.at[k])
        if len(q) < 3:
            return self
        n = np.zeros(3)
        c = np.array([self.v[i] for i in q])
        for i in range(1, len(q) - 1):
            n += np.cross(c[i] - c[0], c[i + 1] - c[0])
        self.f.append(q if n @ np.asarray(out, float) > 0 else q[::-1])
        return self

    def grid(self, us, vs, put, out, holes=()):
        """A wall of cells between the marks us and vs; put(u, v) gives the point. holes: (u0, u1, v0, v1)."""
        for a, b in zip(us, us[1:]):
            for c, d in zip(vs, vs[1:]):
                m, n = (a + b) / 2, (c + d) / 2
                if not any(h[0] < m < h[1] and h[2] < n < h[3] for h in holes):
                    self.add([put(a, c), put(b, c), put(b, d), put(a, d)], out)
        return self

    def done(self, name, smooth=0):
        o = H.mesh(name, [T.at(*p) for p in self.v], self.f)
        return H.smoothed(o, smooth) if smooth else o


def marks(*lists):
    """All the places where something begins or ends, in order, each once."""
    return sorted({round(float(x), 4) for l in lists for x in l})


def plate(name, corners, mat, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    """One four-cornered face, corners in game axes, bottom left first and going round so that it faces you."""
    return H.mesh(name, [T.at(*c) for c in corners], [(0, 1, 2, 3)], uvs=list(uv), mat=mat)


def face_x(o, way=1):
    """Something turned about the upright, laid down so that its top looks along x (+1 or -1)."""
    o.data.transform(Matrix.Rotation(math.radians(90 * way), 4, 'Y'))
    return o


def face_z(o, way=1):
    """The same, its top towards the shop (+1) or the road (-1)."""
    o.data.transform(Matrix.Rotation(math.radians(90 * way), 4, 'X'))
    return o


def shift(o, x, h, z):
    o.data.transform(Matrix.Translation(T.at(x, h, z)))
    return o


def wears(o, name):
    """What this will be made of: a name ending in _emit or _glass is kept when it is painted."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


def rounded(u0, u1, v0, v1, r, n=2):
    """Corners of a rectangle with round corners, anticlockwise from bottom left."""
    p = []
    for cu, cv, a in ((u0 + r, v0 + r, 180), (u1 - r, v0 + r, 270), (u1 - r, v1 - r, 0), (u0 + r, v1 - r, 90)):
        for i in range(n + 1):
            t = math.radians(a + 90 * i / n)
            p.append((cu + r * math.cos(t), cv + r * math.sin(t)))
    return p


def rubber(name, rect, put, out, w=.045, r=.11, proud=.006, deep=.075):
    """The black seal round a pane: put(u, v, out) gives a point, `out` how far from the wall."""
    u0, u1, v0, v1 = rect
    a, b = rounded(u0, u1, v0, v1, r), rounded(u0 + w, u1 - w, v0 + w, v1 - w, max(.02, r - w))
    F, n = Faces(), len(a)
    mu, mv = (u0 + u1) / 2, (v0 + v1) / 2
    mid = np.array(put(mu, mv, 0.0))
    for i in range(n):
        j = (i + 1) % n
        F.add([put(*a[i], proud), put(*a[j], proud), put(*b[j], proud), put(*b[i], proud)], out)
        q = (np.array(put(*b[i], 0.0)) + np.array(put(*b[j], 0.0))) / 2
        F.add([put(*b[i], proud), put(*b[j], proud), put(*b[j], -deep), put(*b[i], -deep)], mid - q)
    return F.done(name)


def trial(name, objs):
    return H.export(f'art/street/review/{name}.glb', objs)


def ship(name, objs):
    s = H.export(f'{OUT}/{name}.glb', objs)
    H.keep(f'art/street/blend/{name}.blend')
    return s


# ---------------------------------------------------------------- one colour a face

SHADES = {'slate': 'slate', 'orange': 'orange', 'amber': 'amber', 'wood': 'wood', 'putty': 'putty', 'petrol': 'petrol', 'teal': 'teal'}


def swatch(o, ramp, base, form=3.0):
    """Paint a thing face by face, one colour each, off one small sheet that all such things
    share. For seals, wipers, wires: too thin for a painting of their own."""
    names = list(SHADES)
    m = bpy.data.materials.get('trim')
    if not m:
        p = Pix(32, 8)
        for j, n in enumerate(names):
            for i, c in enumerate(fine(SHADES[n], 4)):
                p.px(i, j, c)
        m = H.mat('trim', p)
    top = len(fine(SHADES[ramp], 4)) - 1
    me = o.data
    me.materials.clear()
    me.materials.append(m)
    uv = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers.active
    for f in me.polygons:
        f.material_index = 0
        v = min(top, max(0, round(base + form * (float(np.array(f.normal) @ P.LIGHT) - .35))))
        for l in f.loop_indices:
            uv.data[l].uv = ((v + .5) / 32, 1 - (names.index(ramp) + .5) / 8)
    return o
