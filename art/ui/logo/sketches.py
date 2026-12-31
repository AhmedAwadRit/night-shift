"""Eight ideas for the name, as black shapes, before any colour. python art/ui/logo/sketches.py <folder>"""
import math
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from shape import Shape, small  # noqa: E402


def letter(c, w, h, s, b, mid=None, slab=None):
    """Upright capitals from bars: s wide standing, b high lying, the middle bar at `mid`."""
    o = Shape(w, h)
    m = (h - b) // 2 if mid is None else mid
    q = (w - s) // 2
    if c == 'N':
        o.rect(0, 0, s, h).rect(w - s, 0, s, h).poly([(0, 0), (s + 1, 0), (w, h), (w - s - 1, h)])
    elif c == 'I':
        o.rect(q, 0, s, h)
        if slab:
            o.rect(slab, 0, w - slab * 2, b).rect(slab, h - b, w - slab * 2, b)
    elif c == 'G':
        o.rect(0, 0, s, h).rect(0, 0, w, b).rect(0, h - b, w, b).rect(w - s, m, s, h - m).rect(w // 2, m, w - w // 2, b).rect(w - s, 0, s, b + max(3, b // 3))
    elif c == 'H':
        o.rect(0, 0, s, h).rect(w - s, 0, s, h).rect(0, m, w, b)
    elif c == 'T':
        o.rect(0, 0, w, b).rect(q, 0, s, h)
    elif c == 'S':
        o.rect(0, 0, w, b).rect(0, m, w, b).rect(0, h - b, w, b).rect(0, 0, s, m + b).rect(w - s, m, s, h - m)
        o.rect(w - s, 0, s, b + max(3, b // 3)).rect(0, h - b - max(3, b // 3), s, b)
    elif c == 'F':
        o.rect(0, 0, s, h).rect(0, 0, w, b).rect(0, m, w - s // 2, b)
    return o


def ripple(o, y0, most=3.0):
    """What lies below y0 is water: rows slide sideways, further the nearer they are."""
    import numpy as np
    a = o.a.copy()
    for y in range(y0, o.h):
        d = (y - y0) / (o.h - y0)
        k = round(most * d ** 0.8 * math.sin(y * 0.9 + 6 * math.sin(y * 0.11)))
        o.a[y] = np.roll(a[y], k)
    return o


def floor():
    """1. What the floor shows. Five stand in a line; in the wet floor each of them is somebody else, but for the last."""
    w, h, g, gap = 56, 66, 10, 4
    o = Shape(w * 5 + g * 4 + 8, h * 2 + gap)
    for i in range(5):
        x = 4 + i * (w + g)
        o.put(letter('NIGHT'[i], w, h, 17, 14, 26, 6), x, 0)
        o.put(letter('SHIFT'[i], w, h, 17, 14, 26, 6).over(), x, h + gap)
    return ripple(o, h + gap)


def corner():
    """2. The sign on the corner. One runs along the wall, the other hangs off it, and they share a letter."""
    c, g = 60, 4
    o = Shape(c * 5 + g * 4, c * 5 + g * 4)
    for i in range(5):
        for word, x, y in (('NIGHT', i, 1), ('SHIFT', 3, i)):
            if word == 'SHIFT' and i == 1:
                continue
            X, Y = x * (c + g), y * (c + g)
            o.rect(X, Y, c, c)
            o.put(letter(word[i], 38, 42, 11, 10, 16, 5), X + 11, Y + 9, False)
    o.rect(3 * (c + g) + c // 2 - 4, 0, 8, c * 5 + g * 4) if False else None
    return o


def tubes():
    """3. The shop's own tubes, straight ones, with their caps and pins. Nothing is bent."""
    t, w, h, g = 9, 50, 66, 15
    o = Shape(320, h * 2 + 16)

    def tube(x0, y0, x1, y1):
        dx, dy = x1 - x0, y1 - y0
        n = math.hypot(dx, dy)
        ux, uy = dx / n, dy / n
        px, py = -uy, ux

        def bar(a, b, r, on=True):
            o.poly([(x0 + ux * a + px * r, y0 + uy * a + py * r), (x0 + ux * b + px * r, y0 + uy * b + py * r),
                    (x0 + ux * b - px * r, y0 + uy * b - py * r), (x0 + ux * a - px * r, y0 + uy * a - py * r)], on)
        bar(3, n - 3, t / 2)
        bar(8, 10, t / 2 + 1, False)
        bar(n - 10, n - 8, t / 2 + 1, False)
        for e in (0, n - 3):                                                   # Two pins at either end.
            for r in (-2.5, 2.5):
                o.poly([(x0 + ux * e + px * (r - 1), y0 + uy * e + py * (r - 1)), (x0 + ux * (e + 3) + px * (r - 1), y0 + uy * (e + 3) + py * (r - 1)),
                        (x0 + ux * (e + 3) + px * (r + 1), y0 + uy * (e + 3) + py * (r + 1)), (x0 + ux * e + px * (r + 1), y0 + uy * e + py * (r + 1))])

    k = t / 2
    L = {
        'N': [(k, 0, k, h), (w - k, 0, w - k, h), (t + 3, 4, w - t - 3, h - 4)],
        'I': [(w / 2, 0, w / 2, h)],
        'G': [(k, 0, k, h), (t + 3, k, w, k), (t + 3, h - k, w, h - k), (w - k, h / 2 - 1, w - k, h - t - 2), (w / 2 - 3, h / 2 - 8, w, h / 2 - 8)],
        'H': [(k, 0, k, h), (w - k, 0, w - k, h), (t + 3, h / 2, w - t - 3, h / 2)],
        'T': [(0, k, w, k), (w / 2, t + 2, w / 2, h)],
        'S': [(0, k, w, k), (k, t + 2, k, h / 2 - 6), (0, h / 2, w, h / 2), (w - k, h / 2 + 6, w - k, h - t - 2), (0, h - k, w, h - k)],
        'F': [(k, 0, k, h), (t + 3, k, w, k), (t + 3, h / 2 - 2, w - 6, h / 2 - 2)],
    }
    for r, word in enumerate(('NIGHT', 'SHIFT')):
        for i, c in enumerate(word):
            for x0, y0, x1, y1 in L[c]:
                X, Y = i * (w + g) + 5, r * (h + 16)
                tube(X + x0, Y + y0, X + x1, Y + y1)
    return o


def ticket():
    """4. The ticket. There is hardly anything in the name but upright strokes, and a shop has something for those."""
    o = Shape(320, 118)
    h = 66
    x = 0
    ends = []
    for c in 'NIGHT SHIFT':
        if c == ' ':
            x += 12
            continue
        w = {'I': 9, 'N': 32, 'H': 30, 'T': 28, 'S': 26, 'G': 30, 'F': 25}[c]
        o.put(letter(c, w, h, 9, 7, 28), x, 0)
        for u in {'N': (0, w - 9), 'H': (0, w - 9), 'I': (0,), 'T': ((w - 9) // 2,), 'F': (0,), 'G': (0, w - 9), 'S': ()}[c]:
            ends.append((x + u, 9))
        x += w + 5
    for u, w in ends:
        o.rect(u, 60, w, 58)
    have = o.a[100].copy()
    u, k = 0, 0
    thin = (2, 3, 1, 4, 2, 1, 3, 2)
    while u < x - 5:
        w = thin[k % 8]
        if not have[max(0, u - 3):u + w + 3].any():
            o.rect(u, 76, w, 42)
        u += w + (3, 2, 4, 2)[k % 4]
        k += 1
    return o


def shutter():
    """5. Half shut. NIGHT is on the shutter, SHIFT is what stands behind it."""
    o = Shape(320, 186)
    for i in range(8):
        o.rect(0, i * 11, 320, 9)
    o.rect(0, 88, 320, 7).rect(134, 95, 52, 5)
    for i, c in enumerate('NIGHT'):
        o.put(letter(c, 48, 72, 14, 12, 28, 5), 20 + i * 58, 8, False)
        o.put(letter('SHIFT'[i], 48, 70, 14, 12, 28, 5), 20 + i * 58, 112)
    o.rect(0, 88, 6, 98).rect(314, 88, 6, 98).rect(0, 182, 320, 4)
    return o


def bus():
    """6. The bus. Whoever sits in it is a letter."""
    o = Shape(320, 104)
    o.rect(4, 4, 312, 78).rect(0, 10, 320, 66).rect(8, 0, 304, 82)
    for i, c in enumerate('NIGHT SHIFT'):
        if c == ' ':
            continue
        x = 9 + i * 27 + (4 if i > 5 else 0)
        o.put(letter(c, 21, 40, 7, 6, 16, 2), x, 14, False)
    o.rect(6, 64, 270, 3, False)
    for cx in (62, 246):
        o.disc(cx, 82, 19, on=False).disc(cx, 84, 16).disc(cx, 84, 6, on=False)
    o.rect(308, 58, 9, 7, False)
    return o


def stop():
    """7. The stop. Both words end at the same T, and wait under its roof."""
    w, h, g = 50, 54, 9
    o = Shape(320, h * 2 + 40)
    for i in range(4):
        o.put(letter('NIGH'[i], w, h, 15, 12, 21, 5), i * (w + g), 22)
        o.put(letter('SHIF'[i], w, h, 15, 12, 21, 5), i * (w + g), 22 + h + 10)
    o.rect(0, 0, 320, 14).rect(256, 0, 20, h * 2 + 32).rect(238, h * 2 + 32, 56, 8)
    return o


def flaps():
    """8. The flaps. Five letters turn, and only four of them have to."""
    c, h, g = 56, 72, 7
    o = Shape(c * 5 + g * 4, h * 2 + g)
    for r, word in enumerate(('NIGHT', 'SHIFT')):
        for i, ch in enumerate(word):
            X, Y = i * (c + g), r * (h + g)
            o.rect(X + 2, Y, c - 4, h).rect(X, Y + 2, c, h - 4)
            o.put(letter(ch, 36, 52, 11, 10, 20, 4), X + 10, Y + 10, False)
            o.rect(X, Y + h // 2 - 1, c, 2, False).rect(X, Y + h // 2 - 5, 2, 10, False).rect(X + c - 2, Y + h // 2 - 5, 2, 10, False)
    return o


ALL = [floor, corner, tubes, ticket, shutter, bus, stop, flaps]


def board(out):
    """Every idea large, then as it is seen at 320, 160, 80 and 40 pixels, and the other way round."""
    for i, f in enumerate(ALL, 1):
        s = f()
        W, k = 1400, 3 if s.w * 3 + 40 < 1000 else 2
        big = s.image().resize((s.w * k, s.h * k), Image.NEAREST)
        page = Image.new('L', (W, max(big.height + 60, 560)), 255)
        d = ImageDraw.Draw(page)
        d.text((20, 10), f.__doc__, fill=0)
        page.paste(big, (20, 40))
        y = 40
        for wide in (320, 160, 80, 40):
            t = small(s, wide) if wide != s.w else s.image()
            page.paste(t, (1020, y))
            y += t.height + 14
        n = Image.eval(small(s, 160), lambda v: 255 - v)
        page.paste(0, (1200, 40 + 340, 1380, 40 + 340 + n.height + 20) if s.h < 200 else (1220, 380, 1390, 380 + n.height + 10))
        page.paste(n, (1210, 390) if s.h < 200 else (1225, 385))
        page.save(out / f'{i}_{f.__name__}.png')
        s.image().save(out / f'{i}_{f.__name__}_1x.png')


if __name__ == '__main__':
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    board(out)
    print('drawn into', out)
