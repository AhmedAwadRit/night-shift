"""Pixel painting on numpy arrays. Works inside Blender and outside it."""
import struct
import zlib

import numpy as np

RAMP = {k: v.split() for k, v in {
    'petrol': '#071011 #102a2a #17393a #1f4b49 #2c625c #3f7f74',
    'teal': '#0f332f #1b5549 #236b5d #2f8270 #4a9e88 #74bda5',
    'mint': '#4f8a78 #6fa892 #8fc3aa #b6e4c5 #d6f3de #effdf2',
    'cream': '#8a7c62 #b09f80 #d3c4a2 #f3ebd5 #fbf6e6',
    'orange': '#5e2313 #8f3518 #c04c22 #e86a32 #f58f52 #ffb98a',
    'amber': '#6b3d0c #a5630f #d98a1f #ffb84a #ffd587 #fff0c4',
    'red': '#3f1414 #6e1f20 #9c302d #c94b42 #e0756a #f0a79b',
    'navy': '#0b1220 #172333 #243449 #35495f #4d6580 #7590a8',
    'putty': '#3b352c #5b5243 #7d725d #9e9379 #bdb298 #d8cfb8',
    'slate': '#1b2023 #2e3639 #4a5457 #6b7678 #939d9c #c0c8c5',
    'wood': '#2c1a10 #4b2c1a #6f4526 #966239 #bb854f #d9ab74',
    'leaf': '#14301c #1f4d2a #2f7337 #4f9b45 #86c25b #c2e07e',
    'water': '#0c2c4a #14508a #1f7fc0 #4db4e6 #96dcf6 #d8f6ff',
    'plum': '#2a1530 #4a2352 #743a7d #a45ba5 #cf8fc8 #efc6e3',
    'bone': '#5c5a52 #8b887c #b5b1a2 #d8d4c4 #efece0',
    'skin_a': '#8a4b3a #b56f52 #d8966f #efba91 #f9d6b3',
    'skin_b': '#5a2e20 #82462f #a96645 #c98a62 #e0ab84',
    'skin_c': '#2e1712 #4a271c #6b3b29 #8c5439 #ab7150',
    'hair_dark': '#14100f #241b19 #3a2a24 #57403a',
    'hair_brown': '#2e1c12 #4d301d #754b2b #a0703f',
    'hair_ginger': '#451c0e #7a3417 #ab5423 #d58443',
    'hair_grey': '#4c4a4a #7a7876 #a9a7a2 #d6d4cd',
}.items()}
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16


def rgb(c):
    """'#rrggbb', ('orange', 3) or an (r, g, b) of bytes, as three bytes."""
    if isinstance(c, str):
        return tuple(int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
    if len(c) == 2:
        r = RAMP[c[0]]
        return rgb(r[max(0, min(len(r) - 1, c[1]))])
    return tuple(int(v) for v in c[:3])


PALETTE = np.array([rgb(c) for r in RAMP.values() for c in r], float)


class Pix:
    """A picture you draw on. y runs down. Colours as in rgb(); None leaves things alone."""

    def __init__(self, w, h, c=None):
        self.a = np.zeros((h, w, 4), np.uint8)
        if c is not None:
            self.rect(0, 0, w, h, c)

    w = property(lambda s: s.a.shape[1])
    h = property(lambda s: s.a.shape[0])

    def _box(self, x, y, w, h):
        return slice(max(0, y), max(0, min(self.h, y + h))), slice(max(0, x), max(0, min(self.w, x + w)))

    def view(self, x, y, w, h):
        """A window onto part of the picture. Drawing on it draws on the picture."""
        p = Pix.__new__(Pix)
        p.a = self.a[self._box(x, y, w, h)]
        return p

    def rect(self, x, y, w, h, c, alpha=255):
        self.a[self._box(x, y, w, h)] = (*rgb(c), alpha)
        return self

    def px(self, x, y, c, alpha=255):
        return self.rect(x, y, 1, 1, c, alpha)

    def frame(self, x, y, w, h, c):
        for q in ((x, y, w, 1), (x, y + h - 1, w, 1), (x, y, 1, h), (x + w - 1, y, 1, h)):
            self.rect(*q, c)
        return self

    def bevel(self, x, y, w, h, light, dark):
        """Lit from the top left, the way everything in the shop is."""
        self.rect(x, y + h - 1, w, 1, dark).rect(x + w - 1, y, 1, h, dark)
        return self.rect(x, y, w, 1, light).rect(x, y, 1, h, light)

    def line(self, x0, y0, x1, y1, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
        for i in range(n + 1):
            self.px(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), c)
        return self

    def disc(self, cx, cy, rx, c, ry=None):
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        self.a[((xx + .5 - cx) / rx) ** 2 + ((yy + .5 - cy) / (ry or rx)) ** 2 <= 1] = (*rgb(c), 255)
        return self

    def shade(self, x, y, ramp, v, dither=1.0, mask=None):
        """Paint a map of values onto a ramp: 0 is its first colour, len-1 its last. Ordered dither."""
        v = np.asarray(v, float)
        cols = np.array([rgb(c) for c in (RAMP[ramp] if isinstance(ramp, str) else ramp)], np.uint8)
        h, w = v.shape
        t = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
        i = np.clip(np.floor(v + 0.5 + (t - 0.5) * dither), 0, len(cols) - 1).astype(int)
        ys, xs = self._box(x, y, w, h)
        i = i[:ys.stop - ys.start, :xs.stop - xs.start]
        m = np.ones(i.shape, bool) if mask is None else np.asarray(mask, bool)[:i.shape[0], :i.shape[1]]
        part = self.a[ys, xs]
        part[m] = np.dstack([cols[i], np.full(i.shape, 255, np.uint8)])[m]
        return self

    def grad(self, x, y, w, h, ramp, v0, v1, across=False, dither=1.0):
        t = np.linspace(v0, v1, w if across else h)
        return self.shade(x, y, ramp, np.tile(t, (h, 1)) if across else np.tile(t[:, None], (1, w)), dither)

    def blit(self, o, x, y):
        ys, xs = self._box(x, y, o.w, o.h)
        s = o.a[max(0, -y):max(0, -y) + ys.stop - ys.start, max(0, -x):max(0, -x) + xs.stop - xs.start]
        m = s[..., 3] > 127
        self.a[ys, xs][m] = s[m]
        return self

    def art(self, x, y, rows, key):
        """Draw from text: key maps a character to a colour; anything else is see-through."""
        for j, r in enumerate(rows):
            for i, k in enumerate(r):
                if k in key:
                    self.px(x + i, y + j, key[k])
        return self

    def text(self, x, y, s, c, font='tiny', gap=1):
        """Returns where the next letter would go. 'tiny' is 3x5 capitals and figures."""
        import json
        import pathlib
        global _FONTS
        if _FONTS is None:
            _FONTS = json.loads((pathlib.Path(__file__).parent / 'glyphs.json').read_text('utf8'))
        f = _FONTS[font]
        for ch in (s.upper() if font == 'tiny' else s):
            g = f.get(ch, f.get(' '))
            for j, r in enumerate(g):
                for i, k in enumerate(r):
                    if k == '#':
                        self.px(x + i, y + j, c)
            x += len(g[0]) + gap
        return x

    def snap(self):
        """Every colour to the nearest one in the house palette."""
        m = self.a[..., 3] > 0
        c = self.a[m][:, :3].astype(float)
        if len(c):
            u, inv = np.unique(c, axis=0, return_inverse=True)
            d = ((u[:, None] - PALETTE[None]) ** 2 * (2, 4, 3)).sum(-1)
            self.a[m, :3] = PALETTE[d.argmin(1)][inv.ravel()].astype(np.uint8)
        return self

    def big(self, k):
        p = Pix.__new__(Pix)
        p.a = self.a.repeat(k, 0).repeat(k, 1)
        return p

    def save(self, path):
        h, w = self.a.shape[:2]
        raw = b''.join(b'\0' + self.a[y].tobytes() for y in range(h))
        chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
        open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))
        return self


_FONTS = None
