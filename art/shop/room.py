"""What the parts of the building share, on top of art/fixtures/kit.py. Read that first.

Everything here stands where it stands in the game: x right, h up, z towards the camera, the
room's north-west corner at zero. T.at(x, h, z) turns that into a Blender point.

The building has a history, and the bigger rooms show it. The first shop is nine tiles by
eight. Two more to the east were the dry cleaner's: another shopfront, another tile under the
window, and the stub of the wall between them. Two more to the south were built on: a stub of
the old back wall, and the old stockroom doorway tiled over with whatever was left that year."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'fixtures')]
from kit import *  # noqa: E402,F401,F403
from pix import rgb  # noqa: E402,F401
from kit import H, P, Matrix, Papers, Pix, Tiles, Vector, bpy, fine, math, np, random, weld  # noqa: E402

OUT = 'native/assets/models/shop'
SEE = 'docs/native/evidence/shop'
SIZES = {'9x8': (9, 8), '11x8': (11, 8), '11x10': (11, 10)}
T = Tiles(0, 0)
HIGH, LOW = 2.7, .52             # native/view/room/shell.gd
DOOR, HALF = 4.2, 1.0            # middle of the way in, and half its width
WALL = (32, 48)                  # texels a unit on walls, along and up: one to a drawn pixel
PIER = (5.0, 5.5, .12)           # from, to, how far out
STUB = .2                        # what is left of a wall that was taken down
WAS_W, WAS_D = 9, 8              # the first shop
F = fine('slate', 1)


def old_door(d):
    """Middle of the stockroom's doorway."""
    return d - .85


def trial(name, objs):
    return H.export(f'art/shop/review/{name}.glb', objs)


def ship(name, objs):
    s = H.export(f'{OUT}/{name}.glb', objs)
    H.keep(f'art/shop/blend/{name}.blend')
    return s


# ---------------------------------------------------------------- walls in plan

class Run:
    """A stretch of wall seen from above: points (x, z), the room on the left as you walk.
    `s` is how far along the whole painting it starts."""

    def __init__(self, pts, s=0.0):
        self.p = [np.array(q, float) for q in pts]
        self.s = [s]
        for a, b in zip(self.p, self.p[1:]):
            self.s.append(self.s[-1] + float(np.hypot(*(b - a))))

    end = property(lambda r: r.s[-1])

    def out(self, i, o):
        """Point i, moved o into the room, its corner mitred."""
        n = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if a >= 0 and b < len(self.p):
                d = (self.p[b] - self.p[a]) / np.hypot(*(self.p[b] - self.p[a]))
                n.append(np.array([d[1], -d[0]]))
        if len(n) == 1:
            return self.p[i] + n[0] * o
        m = (n[0] + n[1]) / 2
        return self.p[i] + m * o / (m @ m)


def sweep(name, run, prof, wide, tall, mat):
    """Push a moulding along a wall. prof: (out, h, row) from the bottom up, row counted in
    texels from the top of a painting `wide` by `tall`."""
    v, f, uv = [], [], []
    n = len(prof)
    for i in range(len(run.p)):
        for o, h, r in prof:
            x, z = run.out(i, o)
            v.append(T.at(x, h, z))
    for i in range(len(run.p) - 1):
        a, b = run.s[i] * WALL[0] / wide, run.s[i + 1] * WALL[0] / wide
        for j in range(n - 1):
            if prof[j] is None or prof[j + 1] is None:
                continue
            p, q = i * n + j, (i + 1) * n + j
            r0, r1 = 1 - prof[j][2] / tall, 1 - prof[j + 1][2] / tall
            f.append((q, p, p + 1, q + 1))
            uv += [(b, r0), (a, r0), (a, r1), (b, r1)]
    return H.mesh(name, v, f, uvs=uv, mat=mat)


def flat(name, colour, tag=''):
    """A plain colour, for what is cut and what is dark."""
    m = bpy.data.materials.get(name + tag)
    return m or H.mat(name + tag, color=colour)


def plate(name, corners, mat, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    """One four-cornered face, corners in game axes, going round so that it faces you."""
    return H.mesh(name, [T.at(*c) for c in corners], [(0, 1, 2, 3)], uvs=list(uv), mat=mat)
