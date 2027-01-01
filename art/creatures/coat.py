"""Painting a creature. Knows, for every pixel of its sheet, which piece it belongs to, where on the
piece it is, where that is in space, which way it faces and how much open air is around it.

    c = Coat(fl)                                   # measure
    c.lay(CREAM, 3 + c.t, c.of('tuft', part='ruff'))   # a ramp by rule, ordered dither
    c.flat('#fbf6e6', c.of('eye') & (c.s ** 2 + c.t ** 2 < .1))
    color, glow = c.done()                         # two pictures, bleeding past every edge"""
import contextlib
import hashlib
import pathlib
import struct
import tempfile
import zlib
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import look
from look import raster
from pix import BAYER, RAMP, rgb


def noise(p, scale=1.0, seed=0):
    """Smooth value noise, 0..1, for points with any number of columns. scale: size of a blotch."""
    q = np.asarray(p, float) / scale + seed * 17.13
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)
    D, out = q.shape[-1], 0
    big = (374761393, 668265263, 2147483647)
    for c in range(1 << D):
        o = np.array([c >> k & 1 for k in range(D)])
        h = sum((i[..., k] + o[k]) * big[k] for k in range(D)) + seed * 144665 & 0xffffffff
        h = (h ^ (h >> 13)) * 1274126177 & 0xffffffff
        out = out + ((h ^ (h >> 16)) & 0xffff) / 65535 * np.prod(np.where(o, f, 1 - f), -1)
    return out


def png(path, a):
    """Write an array (rows from the top, 0..1, as painted) as a picture. Works in Blender too."""
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    h, w, n = a.shape
    raw = b''.join(b'\0' + r.tobytes() for r in a)
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    pathlib.Path(path).write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6 if n == 4 else 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def dice(i, seed=0):
    """A steady random number 0..1 for each whole number."""
    h = (np.asarray(i, np.int64) * 374761393 + seed * 668265263) & 0xffffffff
    h = (h ^ (h >> 13)) * 1274126177 & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffff) / 65535


def ways(n):
    """n directions spread evenly over a ball."""
    i = np.arange(n) + .5
    z = 1 - 2 * i / n
    a = np.pi * (1 + 5 ** .5) * i
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(a), r * np.sin(a), z], 1)


class Coat:
    def __init__(self, fl, rays=42, fine=100, reach=None):
        """rays: directions tried for how open each pixel is. fine: pixels a unit while trying."""
        self.fl = fl
        m = self.m = fl.arrays()
        W, H = self.w, self.h = fl.size
        N = W * H
        self.corner = (0, 0)
        # The rectangle each patch owns, with a border so colour can bleed.
        self.pid = np.full((H, W), -1)
        for i, p in enumerate(fl.patches):
            x, y = p['at']
            self.pid[max(0, y - 1):y + p['h'] + 1, max(0, x - 1):x + p['w'] + 1] = i
        uv = m['uv'].reshape(-1, 2)
        ct = m['t'].reshape(-1)
        pix, ti, bc, _ = raster(uv, np.zeros(len(uv)), np.arange(len(uv)).reshape(-1, 3), W, H)
        first = np.full(N, -1)
        first[pix[::-1]] = np.arange(len(pix))[::-1]
        on = first >= 0
        k = first[on]
        c = ct.reshape(-1, 3)[ti[k]]
        get = lambda a: (a[c] * bc[k][..., None]).sum(1)
        self.p, self.n, self.st = np.zeros((N, 3)), np.zeros((N, 3)), np.zeros((N, 2))
        self.p[on], self.n[on], self.st[on] = get(m['v']), get(m['n']), get(m['st'])
        self.on = on.reshape(H, W)
        for a in ('p', 'n', 'st'):
            setattr(self, a, getattr(self, a).reshape(H, W, -1))
        self.n /= np.linalg.norm(self.n, axis=-1, keepdims=True) + 1e-9
        self._spread(('p', 'n', 'st'), 3)
        self.s, self.t = self.st[..., 0], self.st[..., 1]
        self.x, self.y, self.z = self.p[..., 0], self.p[..., 1], self.p[..., 2]
        self.open = np.ones((H, W))
        if rays:
            # Remembered from one run to the next, and between Blender and the preview: it is the slow part.
            key = hashlib.md5(b''.join(np.round(m[k], 5).astype(np.float32).tobytes() for k in ('v', 'uv', 't', 'n')) + f'{rays} {fine} {W} {H}'.encode()).hexdigest()[:16]
            kept = pathlib.Path(tempfile.gettempdir()) / 'nightshift-creatures' / f'air-{key}.npy'
            if kept.exists():
                self.open = np.load(kept)
            else:
                self._air(rays, fine)
                kept.parent.mkdir(exist_ok=True)
                for old in sorted(kept.parent.glob('air-*.npy'), key=lambda q: q.stat().st_mtime)[:-40]:
                    old.unlink(missing_ok=True)
                np.save(kept, self.open)
        self.color = np.zeros((H, W, 4))
        self.color[..., 3] = 1
        self.lum = np.zeros((H, W, 3))

    def _spread(self, names, times):
        """Fill in pixels just past the edge of a piece from their neighbours on the same piece."""
        self.solid = self.on.copy()
        for _ in range(times):
            for ax, st in ((0, 1), (0, -1), (1, 1), (1, -1)):
                take = ~self.on & np.roll(self.on, st, ax) & (self.pid == np.roll(self.pid, st, ax)) & (self.pid >= 0)
                for a in names:
                    v = getattr(self, a)
                    v[take] = np.roll(v, st, ax)[take]
                self.on |= take

    def _air(self, rays, fine):
        """How much of the air around each pixel is open: looked at from many sides, how often is it
        the thing in front? Deep fur is dark, tips are light, and it costs seconds."""
        m, q = self.m, self.on
        P, Nn = self.p[q] + self.n[q] * .004, self.n[q]
        lo, hi = m['v'].min(0), m['v'].max(0)
        mid, R = (lo + hi) / 2, np.linalg.norm(hi - lo) / 2 + .03
        S = int(2 * R * fine) + 2

        def one(d):
            a = np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0))
            a /= np.linalg.norm(a)
            b = np.cross(d, a)
            f = lambda v: (np.stack([((v - mid) @ a + R) * fine, ((v - mid) @ b + R) * fine], 1), (v - mid) @ d)
            xy, z = f(m['v'])
            pix, _, _, zz = raster(xy, z, m['t'], S, S)
            top = np.full(S * S, -9.)
            np.maximum.at(top, pix, zz)
            pxy, pz = f(P)
            i = pxy.astype(int)
            seen = pz > top[i[:, 1] * S + i[:, 0]] - .012
            w = np.clip(Nn @ d + .25, 0, 1)
            return w * seen, w

        got, all_ = 0, 0
        with ThreadPoolExecutor(5) as pool:
            for g, w in pool.map(one, ways(rays)):
                got, all_ = got + g, all_ + w
        self.open[q] = got / np.maximum(all_, 1e-6)

    # ------------------------------------------------ choosing

    def of(self, *kinds, **info):
        """Pixels on pieces of these kinds whose notes match: of('tuft', part='ruff')."""
        hit = np.array([(not kinds or p['kind'] in kinds) and all(p.get(k) in v if isinstance(v, (tuple, list, set)) else p.get(k) == v for k, v in info.items()) for p in self.fl.patches] + [False])
        return hit[self.pid] & self.on

    def note(self, name, other=0.0):
        """A piece's own note, for every pixel on it."""
        return np.array([p.get(name, other) for p in self.fl.patches] + [other], float)[self.pid]

    def own(self, seed=0):
        """A steady random number for each piece."""
        return dice(self.pid + 1, seed)

    @contextlib.contextmanager
    def within(self, where):
        """Work on the smallest rectangle that holds these pixels: much faster for one piece."""
        y, x = np.nonzero(where)
        if not len(y):
            yield
            return
        y0, x0 = y.min(), x.min()
        at = np.s_[y0:y.max() + 1, x0:x.max() + 1]
        size, corner = (self.h, self.w), self.corner
        big = {k: v for k, v in self.__dict__.items() if isinstance(v, np.ndarray) and v.shape[:2] == size}
        for k, v in big.items():
            setattr(self, k, v[at])
        self.h, self.w = self.pid.shape
        self.corner = (corner[0] + y0, corner[1] + x0)
        yield
        self.h, self.w = size
        self.corner = corner
        self.__dict__.update(big)

    def place(self):
        """Pixel column and row within the piece."""
        yy, xx = np.mgrid[self.corner[0]:self.corner[0] + self.h, self.corner[1]:self.corner[1] + self.w]
        at = np.array([p['at'] for p in self.fl.patches] + [(0, 0)])[self.pid]
        return xx - at[..., 0], yy - at[..., 1]

    # ------------------------------------------------ painting

    def lay(self, ramp, value, where, dither=.5):
        """A ramp at a value: 0 is its first colour. Steps are dithered in order, never blended."""
        cols = np.array([rgb(c) for c in (RAMP[ramp] if isinstance(ramp, str) else ramp)], float) / 255
        y, x = np.nonzero(where)
        v = np.broadcast_to(np.asarray(value, float), (self.h, self.w))[y, x]
        i = np.clip(np.floor(v + .5 + (BAYER[y % 4, x % 4] - .5) * dither), 0, len(cols) - 1).astype(int)
        self.color[y, x, :3] = cols[i]
        return self

    def flat(self, c, where):
        self.color[where, :3] = np.array(rgb(c)) / 255
        return self

    def stamp(self, where, pix, at=(0, 0), shine=None):
        """Print a picture (pix.Pix) on a piece, a texel for a texel. at: column and row of its corner."""
        X, Y = self.place()
        X, Y = X.astype(int) - at[0], Y.astype(int) - at[1]
        m = where & (X >= 0) & (Y >= 0) & (X < pix.w) & (Y < pix.h)
        q = pix.a[np.clip(Y, 0, pix.h - 1), np.clip(X, 0, pix.w - 1)]
        m &= q[..., 3] > 0
        self.color[m, :3] = q[m][:, :3] / 255
        return self if shine is None else self.shine(shine, m)

    def locks(self, where, depth=.42, seed=7):
        """Cut the ends of tufts into separate locks, each its own length, three pixels or so wide.
        Returns a number for each lock and how near its middle each pixel is, for streaks."""
        n = np.maximum(self.note('n', 1), 1)
        u = np.clip((self.s + 1) / 2, 0, .9999) * n
        k = np.floor(u)
        mid = 1 - np.abs(2 * (u - k) - 1)                      # 1 in the middle of a lock, 0 between two
        own = dice(self.pid * 131 + k, seed)
        side = np.abs((k + .5) / n * 2 - 1)
        end = self.end = 1 - depth * .55 * own - depth * .45 * side ** 2          # where each lock stops
        self.clear(np.where(self.t < end - depth * .62 * (1 - mid) ** 1.4, 1, 0), where)
        return dice(self.pid * 131 + k, seed + 1), mid

    def shine(self, amount, where, tint=None):
        """Light of its own: a share of what is painted there, or of a tint."""
        a = np.broadcast_to(np.asarray(amount, float), (self.h, self.w))[where][:, None]
        self.lum[where] = (self.color[where, :3] if tint is None else np.array(rgb(tint)) / 255) * a
        return self

    def clear(self, alpha, where):
        self.color[where, 3] = np.broadcast_to(np.asarray(alpha, float), (self.h, self.w))[where]
        return self

    def done(self):
        """Colour past every edge, so shrinking the sheet never pulls in the background."""
        on = self.on.copy()
        for _ in range(4):
            for ax, st in ((0, 1), (0, -1), (1, 1), (1, -1)):
                take = np.roll(on, st, ax) & ~on
                for a in (self.color, self.lum):
                    a[take] = np.roll(a, st, ax)[take]
                on |= take
        self.color[~on] = (.12, .08, .12, 1)
        return self.color, self.lum

    def sheets(self, kinds=('',), two=(True,)):
        """For look.shoot(): the same picture for each material slot, in light rather than bytes."""
        c, g = self.done()
        L = np.where(c[..., :3] <= .04045, c[..., :3] / 12.92, ((c[..., :3] + .055) / 1.055) ** 2.4)
        G = np.where(g <= .04045, g / 12.92, ((g + .055) / 1.055) ** 2.4)
        tex = np.dstack([L, c[..., 3]])
        small = {}
        return [dict(color=tex, glow=G if G.any() else None, kind=k, two=t, small=small) for k, t in zip(kinds, two)]


def web(p, cell=.15, seed=0):
    """The net of light on the bottom of a pool: how far each point is from a line of it, in units."""
    q = np.asarray(p, float) / cell
    i = np.floor(q).astype(np.int64)
    one, two = np.full(q.shape[:-1], 9.), np.full(q.shape[:-1], 9.)
    for o in np.ndindex(3, 3, 3):
        j = i + np.array(o) - 1
        k = j[..., 0] * 73856093 + j[..., 1] * 19349663 + j[..., 2] * 83492791 + seed * 7919
        at = j + np.stack([dice(k, 1), dice(k, 2), dice(k, 3)], -1)
        d = np.linalg.norm(q - at, axis=-1)
        two = np.where(d < one, one, np.minimum(two, d))
        one = np.minimum(one, d)
    return (two - one) * cell / 2
