"""The name of the game, in light. NIGHT stands in lit letters on the edge of the roof. In the wet street under it, where
its reflection should be, stands SHIFT: every letter is somebody else down there, but for the last.

    python art/ui/logo/logo.py

writes  art/ui/logo/out/            the logo for everywhere outside the game: 320, 160 and 80 wide, in one colour, in one line,
                                    and the icon with room round it for places that cut a circle out of it
        native/assets/ui/icon.*     the program's icon, 16 to 256, each small size drawn for itself
        native/assets/ui/logo/      what the letters on the roof are made from (native/ui/logo/roof_sign.gd)"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from letters import HALF, SIGN, TINY  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
GAME = HERE.parents[2] / 'native/assets/ui'

NIGHT = '#071013'
LIT = ['#c97a36', '#f0c582', '#fae3b0', '#fff2d0', '#fffae6']
OFF = ['#3d3022', '#57523f', '#686450', '#706c57', '#706c57']
WET = ['#d3f0d7', '#b2dfc4', '#8bc8ab', '#64ab93', '#458b7b', '#2f6c61', '#1f4f49']
RIM = (0.5, 1.5, 2.7, 4.0, 5.6)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def inside(a):
    """How far in from the edge each pixel is, with round corners."""
    p = np.pad(a, 2)
    q = ~p[1:-1, 1:-1] & (p[2:, 1:-1] | p[:-2, 1:-1] | p[1:-1, 2:] | p[1:-1, :-2])
    ey, ex = np.nonzero(q)
    yy, xx = np.nonzero(p[1:-1, 1:-1])
    out = np.zeros(q.shape)
    out[yy, xx] = np.sqrt((yy[:, None] - ey) ** 2 + (xx[:, None] - ex) ** 2).min(1)
    return out[1:-1, 1:-1]


def blur(a, r):
    return np.asarray(Image.fromarray((a * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)), float) / 255


def push(d, h, i=0):
    """How far a row of the water has slid, d rows under the edge. Two rows go together."""
    k = d // 2 * 2 * 66.0 / h
    if k < 8:
        return 0
    return round((0.6 + 3.0 * (k / 66.0) ** 1.4) * h / 66.0 * math.sin(k * 0.62 + i * 0.5 + 1.3 * math.sin(k * 0.21 + i * 0.3)))


def face(shape, ramp, rims=RIM):
    """One letter as it looks from the front: RGBA."""
    d = inside(shape.a)
    o = np.zeros((*shape.a.shape, 4), 'uint8')
    for lo, c in zip(rims, ramp):
        o[d > lo] = (*rgb(c), 255)
    return o


def sign(cut, margin, lit=(1, 1, 1, 1, 1), night=True):
    """The whole of it, RGBA. On nothing if not `night`: the light in the air is then see-through."""
    big = cut.h > 40
    w, line = cut.wide + 2 * margin, margin + cut.h
    h = line + cut.line + cut.h + margin
    px = np.zeros((h, w, 4), 'uint8')
    if night:
        px[:] = (*rgb(NIGHT), 255)
    rims = RIM if big else (0.5, 1.5, 2.6) if cut.h > 20 else (0.5,)
    lit_ramp = LIT if big else [LIT[0], LIT[2], LIT[4]] if cut.h > 20 else [LIT[3]]
    off_ramp = OFF if big else [OFF[0], OFF[2], OFF[4]] if cut.h > 20 else [OFF[3]]
    up, down = cut.word('NIGHT'), [s.over() for s in cut.word('SHIFT')]
    xs = [margin + i * (cut.w + cut.gap) for i in range(5)]
    light = np.zeros((h, w))
    for i in range(5):
        light[margin:line, xs[i]:xs[i] + cut.w] += up[i].a * lit[i]
    k = cut.h / 66.0
    # Light in the wet air, in four steps.
    if cut.h > 20:
        g = blur(np.clip(light, 0, 1), 3.2 * k) * 0.75 + blur(np.clip(light, 0, 1), 10 * k) * 0.6
        yy, xx = np.mgrid[0:h, 0:w]
        th = (np.array([[0, 2], [3, 1]]) / 4.0)[yy % 2, xx % 2]
        for lo, c, a in ((0.06, '#0b1717', 24), (0.16, '#131e1a', 44), (0.28, '#21231a', 72), (0.42, '#36291a', 110)):
            m = g > lo + (th - .4) * 0.03
            m[line:] = False
            px[m] = (*rgb(c), 255) if night else (*rgb('#e08a3c'), a)

    def rect(x, y, ww, hh, c):
        px[max(0, y):max(0, y + hh), max(0, x):max(0, x + ww)] = (*rgb(c), 255)
    # Two rails and their posts, with rust where water stands on the bolts.
    if big:
        for y in (margin + 11, margin + 45):
            rect(8, y, w - 16, 5, '#143c39'), rect(8, y, w - 16, 1, '#2f6a61'), rect(8, y + 4, w - 16, 1, '#0a1f20')
        for i in range(6):
            x = margin - 7 + i * (cut.w + cut.gap)
            rect(x, margin + 6, 4, line - margin - 6, '#143c39'), rect(x, margin + 6, 1, line - margin - 6, '#2f6a61')
            rect(x + 3, margin + 6, 1, line - margin - 6, '#0a1f20')
            for y in (margin + 13, margin + 47):
                rect(x + 1, y, 2, 1, '#5b9a8b')
                if (i, y > margin + 20) in ((1, True), (4, False), (4, True)):
                    rect(x + 1, y + 1, 1, 9, '#5a3420'), rect(x + 2, y + 2, 1, 5, '#40281c')
    elif cut.h > 20:
        for y in (margin + 6, margin + 22):
            rect(4, y, w - 8, 2, '#1c4c47'), rect(4, y, w - 8, 1, '#2f6a61')
    # The letters: a tin box with a lit front.
    for i in range(5):
        for s, c in ((3, '#0c2928'), (2, '#174440'), (1, '#24615a')) if big else ((1, '#174440'),):
            for y, x in zip(*np.nonzero(up[i].a)):
                if margin + y + s < line:
                    px[margin + y + s, xs[i] + x + s] = (*rgb(c), 255)
        a, b = face(up[i], lit_ramp, rims).astype(float), face(up[i], off_ramp, rims).astype(float)
        f = (b + (a - b) * lit[i]).round().astype('uint8')
        if big:
            # What has collected at the bottom of each in twenty summers.
            rng = np.random.default_rng(40 + i)
            for x in rng.choice(np.nonzero(up[i].a[-3])[0], 9):
                f[cut.h - 3 - int(rng.integers(0, 3)), x, :3] = rgb('#b98448')
        m = f[..., 3] > 0
        px[margin:line, xs[i]:xs[i] + cut.w][m] = f[m]
    # The edge of the roof, as orange as the bus.
    e = max(1, margin // 4)
    if big:
        for y, c in ((1, '#ee7a42'), (2, '#c55222'), (3, '#5a2412')):
            rect(e, line + y, w - 2 * e, 1, c)
    else:
        rect(e, line + 1, w - 2 * e, max(1, cut.line - 2), '#e86a32')
    # What the street makes of it.
    top = line + cut.line
    for i in range(5):
        d = inside(down[i].a)
        for y in range(cut.h):
            f = y / cut.h * (len(WET) - 1)
            n = int(f) + (f - int(f) > (y % 2) * 0.5 + 0.25)
            s = push(y, cut.h, i) if cut.h > 20 else (0 if y < cut.h // 2 else (y % 2))
            broken = big and y > 46 and y % 4 == 3
            for x in np.nonzero(down[i].a[y])[0]:
                if broken and d[y, x] < 4:
                    continue
                c = WET[min(6, n + (1 if d[y, x] < 1.6 and cut.h > 20 else 0))]
                xx = xs[i] + x + s
                if 0 <= xx < w:
                    px[top + y, xx] = (*rgb(c), 255)
    if big:
        # The orange edge, broken up, and three drops landing.
        for x, n, y in ((30, 9, 0), (47, 4, 1), (88, 5, 0), (143, 7, 1), (201, 5, 0), (216, 9, 1), (268, 6, 0), (330, 8, 1)):
            for q in range(n):
                if not down_at(px, top + y, x + q):
                    px[top + y, x + q] = (*rgb('#7a3418'), 255)
        for x, y, r in ((82, 40, 7), (216, 56, 9), (283, 30, 6)):
            for q in range(-r, r + 1):
                v = round(math.sqrt(1 - (q / (r + .3)) ** 2) * r * 0.34)
                for s in (-v, v):
                    if not down_at(px, top + y + s, x + q):
                        px[top + y + s, x + q] = (*rgb('#2a5f58' if s > 0 else '#1c4541'), 255)
    return px


def down_at(px, y, x):
    return px[y, x, 1] > 90


def one(cut):
    """In one colour, for a stamp, a till roll, a black and white page. White on nothing."""
    h = 2 * cut.h + cut.line
    o = np.zeros((h, cut.wide + 8), bool)
    for i, (a, b) in enumerate(zip(cut.word('NIGHT'), cut.word('SHIFT'))):
        x = 4 + i * (cut.w + cut.gap)
        o[:cut.h, x:x + cut.w] = a.a
        for y in range(cut.h):
            s = push(y, cut.h, i) if cut.h > 20 else 0
            o[cut.h + cut.line + y, x + s:x + s + cut.w] |= b.over().a[y]
    return white(o)


def one_line(cut):
    """Upright and side by side, for places that have no floor."""
    o = np.zeros((cut.h, 10 * cut.w + 8 * cut.gap + cut.w * 5 // 8), bool)
    x = 0
    for word in ('NIGHT', 'SHIFT'):
        for s in cut.word(word):
            o[:, x:x + cut.w] = s.a
            x += cut.w + cut.gap
        x += cut.w * 5 // 8 - cut.gap
    return white(o)


def white(a):
    o = np.zeros((*a.shape, 4), 'uint8')
    o[a] = 255
    return o


# ------------------------------------------------------------------ the icon

# The first letter of either word: N on the edge of the roof, and under it S. Drawn by hand at each small size. # lit,
# + its rim, = the edge, o and . the water, bright and deep.
ICONS = {
    16: """
................
..###.....###...
..####....###...
..#####...###...
..###.###.###...
..###...#####...
..###....####...
..###.....###...
================
..ooooooooooo...
..........ooo...
..ooooooooooo...
..ooo...........
..---.....---...
..-----------...
................""",
    24: """
........................
...+++++........++++....
...######.......####....
...#######......####....
...########.....####....
...####.####....####....
...####..####...####....
...####...####..####....
...####....####.####....
...####.....########....
...####......#######....
...####.......######....
========================
........................
...oooooooooooooooooo...
...oooooooooooooooooo...
................ooooo...
..ooooooooooooooooooo...
..oooooooooooooooooo....
..-----.................
...-----.........----...
...------------------...
.....---------------....
........................""",
}


def icon_big(n, room=0):
    """32 and up: the same two letters, cut wide. With `room`, that much wider and higher, and all its corners."""
    from letters import Cut
    c = {
        32: Cut(24, 13, 6, 3, 3, 5, 9, 1, 1, 0, 3, 0),
        48: Cut(36, 19, 9, 5, 5, 7, 14, 2, 1, 0, 4, 0),
        64: Cut(48, 26, 12, 6, 7, 10, 18, 3, 2, 0, 5, 0),
    }[n]
    w = n + room
    px = np.zeros((w, w, 4), 'uint8')
    px[:] = (*rgb('#0c2523'), 255)
    x = (w - c.w) // 2
    y = (w - 2 * c.h - c.line) // 2
    m = y + c.h
    rows = np.linspace(0, 1, w - m)
    for r in range(m, w):
        px[r] = (*rgb('#0a1b1d' if rows[r - m] < 0.6 else '#081517'), 255)
    shapes = c.letter('N'), c.letter('S').over()
    # Its light on the wall behind.
    g = np.zeros((w, w))
    g[y:m, x:x + c.w] = shapes[0].a
    g = blur(g, n / 20) + blur(g, n / 9) * 0.6
    for lo, col in ((0.12, '#173029'), (0.3, '#2b3427'), (0.55, '#4a3b25')):
        q = g > lo
        q[m:] = False
        px[q] = (*rgb(col), 255)
    s = max(1, n // 32)
    for yy, xx in zip(*np.nonzero(shapes[0].a)):
        for k in range(1, s + 1):
            if y + yy + k < m and x + xx + k < w:
                px[y + yy + k, x + xx + k] = (*rgb('#0b2b29'), 255)
    f = face(shapes[0], [LIT[0], LIT[2], LIT[4]] if n > 32 else [LIT[1], LIT[4]], (0.5, 1.5, 2.6))
    q = f[..., 3] > 0
    px[y:m, x:x + c.w][q] = f[q]
    px[m:m + c.line] = (*rgb('#e86a32'), 255)
    px[m + c.line - max(1, n // 48)] = (*rgb('#8f3a1a'), 255)
    if n > 32:
        px[m] = (*rgb('#f58a55'), 255)
    for r in range(c.h):
        k = r / c.h
        col = WET[min(5, int(k * 5.4))]
        z = 0 if k < 0.3 else round(math.sin(r // 2 * 1.7) * n / 40)
        for xx in np.nonzero(shapes[1].a[r])[0]:
            if 0 <= x + xx + z < w:
                px[m + c.line + r, x + xx + z] = (*rgb(col), 255)
    # Corners a tin sign has lost.
    for i in range(0 if room else max(1, n // 24)):
        for j in range(max(1, n // 24) - i):
            for a, b in ((i, j), (i, n - 1 - j), (n - 1 - i, j), (n - 1 - i, n - 1 - j)):
                px[a, b] = 0
    return px


def icon_small(n):
    rows = ICONS[n].strip('\n').split('\n')
    assert len(rows) == n and all(len(r) == n for r in rows), (n, len(rows), [len(r) for r in rows])
    px = np.zeros((n, n, 4), 'uint8')
    m = next(i for i, r in enumerate(rows) if '=' in r)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            back = '#0c2523' if y < m else '#081719'
            px[y, x] = (*rgb({'#': '#fff4d6', '+': '#f3c987', '=': '#e86a32', 'o': '#a8d9bd', '-': '#5fa38d'}.get(c, back)), 255)
    for a, b in ((0, 0), (0, n - 1), (n - 1, 0), (n - 1, n - 1)):
        px[a, b] = 0
    return px


def icons():
    a = {n: icon_small(n) for n in ICONS} | {n: icon_big(n) for n in (32, 48, 64)}
    for n in (128, 256):
        a[n] = a[64].repeat(n // 64, 0).repeat(n // 64, 1)
    return {n: Image.fromarray(a[n]) for n in sorted(a)}


def main():
    out, logo = HERE / 'out', GAME / 'logo'
    out.mkdir(exist_ok=True), logo.mkdir(parents=True, exist_ok=True)

    def save(a, path):
        Image.fromarray(a).save(path, optimize=True)
    save(sign(SIGN, 20), out / 'night_shift.png')
    save(sign(SIGN, 20, night=False), out / 'night_shift_clear.png')
    save(sign(SIGN, 20, (1, 1, 0.0, 1, 1)), out / 'night_shift_g_out.png')
    save(sign(HALF, 8), out / 'night_shift_160.png')
    save(sign(TINY, 2), out / 'night_shift_80.png')
    save(one(SIGN), out / 'night_shift_one_colour.png')
    save(one_line(SIGN), out / 'night_shift_one_line.png')
    save(one_line(HALF), out / 'night_shift_one_line_small.png')
    save(icon_big(64, 20).repeat(12, 0).repeat(12, 1), out / 'night_shift_round.png')
    i = icons()
    i[256].save(GAME / 'icon.png', optimize=True)
    i[256].save(GAME / 'icon.ico', format='ICO', sizes=[(n, n) for n in i], append_images=[i[n] for n in i if n != 256])
    # For the roof: each letter's front lit and its front dead, side by side in rows, then the ones in the street.
    for name, word, ramp in (('night', 'NIGHT', LIT), ('night_off', 'NIGHT', OFF), ('shift', 'SHIFT', ['#4f9c86', '#8bc8ab', '#b2dfc4', '#d3f0d7', '#e4f8e4'])):
        s = np.zeros((SIGN.h, 5 * SIGN.w, 4), 'uint8')
        for k, shape in enumerate(SIGN.word(word)):
            s[:, k * SIGN.w:(k + 1) * SIGN.w] = face(shape, ramp)
        save(s, logo / f'{name}.png')
    # And the light each of them throws into the rain, white, half as large and with room round it.
    for name, word in (('night_glow', 'NIGHT'), ('shift_glow', 'SHIFT')):
        s = np.zeros((66, 5 * 60), 'uint8')
        for k, shape in enumerate(SIGN.word(word)):
            a = np.zeros((132, 120))
            a[33:99, 32:88] = shape.a
            a = blur(a, 5) * 0.55 + blur(a, 13) * 0.6
            s[:, k * 60:(k + 1) * 60] = (np.clip(a, 0, 1) * 255).reshape(66, 2, 60, 2).mean((1, 3))
        save(s, logo / f'{name}.png')
    return i


if __name__ == '__main__':
    main()
