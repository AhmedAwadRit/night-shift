"""Black shapes on a pixel grid: what a logo is before it has a colour."""
import numpy as np
from PIL import Image


class Shape:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.a = np.zeros((h, w), bool)

    def rect(self, x, y, w, h, on=True):
        self.a[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = on
        return self

    def poly(self, pts, on=True):
        """Filled, by pixel centres."""
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        x, y, inside = xx + .5, yy + .5, np.zeros((self.h, self.w), bool)
        for (x0, y0), (x1, y1) in zip(pts, [*pts[1:], pts[0]]):
            if y0 != y1:
                hit = ((y0 <= y) & (y < y1)) | ((y1 <= y) & (y < y0))
                inside ^= hit & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
        self.a[inside] = on
        return self

    def disc(self, cx, cy, rx, ry=None, on=True):
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        self.a[((xx + .5 - cx) / rx) ** 2 + ((yy + .5 - cy) / (ry or rx)) ** 2 <= 1] = on
        return self

    def put(self, o, x, y, on=True):
        for v in range(o.h):
            for u in range(o.w):
                if o.a[v, u] and 0 <= y + v < self.h and 0 <= x + u < self.w:
                    self.a[y + v, x + u] = on
        return self

    def over(self):
        """Upside down."""
        o = Shape(self.w, self.h)
        o.a = self.a[::-1].copy()
        return o

    def grow(self, n=1):
        o = Shape(self.w, self.h)
        a = self.a
        for _ in range(n):
            p = np.pad(a, 1)
            a = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        o.a = a.copy()
        return o

    def image(self, ink=0, paper=255):
        return Image.fromarray(np.where(self.a, ink, paper).astype('uint8'), 'L')


def small(shape, wide):
    """As it is seen from further away: averaged, not picked."""
    i = shape.image()
    return i.resize((wide, max(1, round(shape.h * wide / shape.w))), Image.BOX)
