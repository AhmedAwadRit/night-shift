"""What is left on paper: a stain with its darker rim, and drops. Drawn white and see-through in three steps, so that the
game can make them blood, water or wax."""
import numpy as np

from draw import Art
from kit import add


def stain(name, w, h, blobs, seed, holes=()):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    f = np.zeros((h, w))
    for x, y, r in blobs:
        f += np.clip(1.6 - np.hypot(xx + .5 - x, yy + .5 - y) / r, 0, 1.6) ** 2
    # An edge that has crept along the fibres: soft noise, two sizes of it.
    for step, much in ((9, .34), (4, .2)):
        g = rng.random((h // step + 3, w // step + 3)) - .5
        gy, gx = yy / step, xx / step
        iy, ix = gy.astype(int), gx.astype(int)
        ty, tx = gy - iy, gx - ix
        f += much * ((g[iy, ix] * (1 - tx) + g[iy, ix + 1] * tx) * (1 - ty) + (g[iy + 1, ix] * (1 - tx) + g[iy + 1, ix + 1] * tx) * ty)
    for x, y, r in holes:
        f -= np.clip(1.5 - np.hypot(xx + .5 - x, yy + .5 - y) / r, 0, 1.5) * .9
    a = Art(w, h)
    inside = f > .55
    p = np.pad(inside, 2)
    deep = np.ones_like(inside)
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        deep &= p[2 + dy:2 + dy + h, 2 + dx:2 + dx + w]
    a.a[inside] = (255, 255, 255, 188)
    a.a[inside & ~deep] = (255, 255, 255, 240)                              # It dries from the edge, which is where it is darkest.
    a.a[f > 1.9] = (255, 255, 255, 172)
    return add(name, a)


stain('stain', 84, 62, ((34, 28, 21), (52, 36, 17), (20, 40, 10), (62, 22, 9), (71, 47, 3.4), (8, 20, 3), (76, 12, 2.4), (44, 57, 3)), 5, ((38, 30, 8),))
stain('drops', 46, 40, ((9, 8, 5), (22, 17, 3.4), (34, 9, 2.4), (30, 29, 4.4), (41, 33, 2), (12, 28, 2.6)), 9)
