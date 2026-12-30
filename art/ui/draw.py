"""A little more than art/lib/pix.py for drawing icons: shapes, painting only on what is there, outlines."""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'lib'))
from pix import Pix, RAMP, rgb  # noqa: E402

INK = '#0b1f1b'


class Art(Pix):
    def poly(self, pts, c):
        """Filled, by pixel centres."""
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        x, y, inside = xx + .5, yy + .5, np.zeros((self.h, self.w), bool)
        for (x0, y0), (x1, y1) in zip(pts, [*pts[1:], pts[0]]):
            if y0 == y1:
                continue
            hit = ((y0 <= y) & (y < y1)) | ((y1 <= y) & (y < y0))
            inside ^= hit & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
        self.a[inside] = (*rgb(c), 255)
        return self

    def on(self, x, y, w, h, c):
        """Paint only where something is drawn already: light and shade that stay inside the shape."""
        q = self.a[self._box(x, y, w, h)]
        q[q[..., 3] > 0] = (*rgb(c), 255)
        return self

    def on_disc(self, cx, cy, rx, c, ry=None):
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        m = (((xx + .5 - cx) / rx) ** 2 + ((yy + .5 - cy) / (ry or rx)) ** 2 <= 1) & (self.a[..., 3] > 0)
        self.a[m] = (*rgb(c), 255)
        return self

    def dots(self, c, *pts):
        for x, y in pts:
            self.px(x, y, c)
        return self

    def word(self, *a, **k):
        self.text(*a, **k)
        return self

    def cut(self, *pts):
        for x, y in pts:
            self.a[y, x] = 0
        return self

    def edge(self, c=INK):
        """A line around the outside. Leave one empty pixel on every side for it."""
        s = np.pad(self.a[..., 3] > 0, 1)
        n = s[:-2, 1:-1] | s[2:, 1:-1] | s[1:-1, :-2] | s[1:-1, 2:]
        self.a[n & ~s[1:-1, 1:-1]] = (*rgb(c), 255)
        return self


def sheet(items, k=8, cols=9, bg=('#f3ebd5', '#1b3a37'), pad=3):
    """A contact sheet to look at: every picture on paper and on petrol, enlarged."""
    items = list(items)
    cw = max(p.w for _, p in items) + pad * 2
    ch = max(p.h for _, p in items) + pad * 2 + 7
    rows = (len(items) + cols - 1) // cols
    out = Pix(cols * cw, rows * ch * len(bg), '#000000')
    for b, col in enumerate(bg):
        for i, (n, p) in enumerate(items):
            x, y = (i % cols) * cw, (i // cols + b * rows) * ch
            out.rect(x, y, cw, ch, col)
            out.blit(p, x + pad + (cw - pad * 2 - p.w) // 2, y + pad)
            out.text(x + 2, y + ch - 6, n[:cw // 4].replace('_', ' '), INK if b == 0 else '#8fc3aa')
    return out.big(k)
