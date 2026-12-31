"""Paints the eight floors, as recipes rather than colours, so that every palette works.

    python native/assets/textures/make_floors.py [kind ...]

Each picture is four tiles by four at 64 pixels a tile. Red says how much of the second
colour, green how much of the third (the rest is the first), blue lighter or darker
(128 is neither), alpha where a joint runs: 255 none, 128 all joint. It must never come
near 0: Godot's import repaints clear pixels in the colour of the nearest that is not.
shaders/floor.gdshader puts the colours in."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

S, N = 64, 4
W = S * N
HERE = Path(__file__).parent
Y, X = np.mgrid[0:W, 0:W]
TX, TY = X // S, Y // S
x, y = X % S, Y % S
cx, cy = x - 31.5, y - 31.5
ax, ay = np.abs(cx), np.abs(cy)
D = np.hypot(cx, cy)
CORNER = np.hypot(32 - ax, 32 - ay)


def rnd(a, b, k):
    a, b = np.asarray(a, np.int64), np.asarray(b, np.int64)
    h = (a * 374761393 + b * 668265263 + k * 974634777) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def noise(px, seed):
    """Smooth, wraps at the picture's edge. px is the size of a blob."""
    n = W // px
    gx, gy = X / px, Y / px
    ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
    fx, fy = gx - ix, gy - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    v = lambda i, j: rnd((ix + i) % n, (iy + j) % n, seed)
    return (v(0, 0) * (1 - fx) + v(1, 0) * fx) * (1 - fy) + (v(0, 1) * (1 - fx) + v(1, 1) * fx) * fy


def out(name, b, c, tone, joint):
    im = np.stack([b, c, 0.5 + tone, 1 - 0.5 * np.clip(joint, 0, 1)], -1)
    Image.fromarray((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(HERE / f'floor_{name}.png')
    print(name)


Z = np.zeros((W, W))
# Dearer floors have larger pieces and fewer joints: sheet from a roll, half-tile squares, a
# pattern set in cement, slabs two tiles wide. Wear that never changes is painted here, and
# each floor has one thing somebody did wrong or put right.


def grid(n):
    """Squares n pixels wide: which one, where in it, how each came out of the kiln."""
    i, j, u, v = X // n, Y // n, X % n, Y % n
    return i, j, u, v, (rnd(i, j, 7) - .5) * .11


def crack(tone, pts):
    """A line of breaks, light on one side."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for k in range(n + 1):
            px, py = round(x0 + (x1 - x0) * k / n) % W, round(y0 + (y1 - y0) * k / n) % W
            tone[py, px], tone[(py + 1) % W, px] = -.26, .07


def lino():
    # Lengths off a roll, two tiles wide, marbled the way they ran through the press, paler
    # where people walk.
    ran = noise(32, 3) * .4 + rnd(X // 9, Y // 3, 5) * .3 + rnd(X // 23, Y // 2, 6) * .3
    tone, b = (ran - .5) * .13, np.where((X // 128) % 2, .25, .85)
    walked = noise(64, 8) * .6 + noise(32, 9) * .4
    tone += np.where(walked > .62, .045, 0) + np.where(walked > .72, .035, 0)
    seam = X % 128 < 2
    fleck = rnd(X // 3, Y // 2, 9)
    c = np.where((fleck > .985) & ~seam, .7, 0)
    tone += np.where(seam, -.2, 0) + np.where(X % 128 == 2, .06, 0)
    for px, py in ((60, 200), (188, 214), (98, 70)):           # something hot, something heavy
        tone[(X - px) ** 2 + ((Y - py) * 1.3) ** 2 < 9] = -.2
    out('lino', b * (1 - c), c, tone, np.where(seam, .7, 0))


def checker():
    i, j, u, v, fired = grid(32)
    dark = (i + j) % 2 == 0
    dark ^= (i == 5) & (j == 2)                                # the last box had only the one colour left
    grout = (u < 2) | (v < 2)
    tone = fired + np.where((u == 2) | (v == 2), .06, 0) - np.where((u == 31) | (v == 31), .06, 0) + (noise(16, 2) - .5) * .04
    crack(tone, [(66, 170), (75, 178), (80, 189), (95, 191)])
    chip = (np.hypot(X - 193, Y - 98) < 4) | (np.hypot(X - 35, Y - 222) < 3)
    tone = np.where(chip, -.16, tone)
    out('checker', np.where(grout, 0, dark), np.where(grout, 1., 0), np.where(grout, -.08, tone), grout)


def octagon():
    i, j, u, v, fired = grid(32)
    a, b_ = np.abs(u - 15.5), np.abs(v - 15.5)
    s = a + b_
    dot = s > 22.6
    grout = ((a > 14.6) | (b_ > 14.6)) & ~dot | (s > 20.8) & (s <= 22.6)
    lost = (np.hypot((X - 96 + 128) % 256 - 128, (Y - 160 + 128) % 256 - 128) < 11) & dot         # one small one is only cement
    tone = fired + np.where(~dot & (v < 3), .05, 0) - np.where(~dot & (v > 27), .05, 0) + (noise(16, 8) - .5) * .03
    grout |= lost
    out('octagon', np.where(dot & ~grout, 1., 0), np.where(grout, 1., 0), np.where(grout, -.08, tone), grout)


def cross():
    # Eight-pointed stars, and what is left between them, which is crosses.
    star = (np.maximum(ax, ay) < 21.5) | (ax + ay < 30.4)
    edge = star & ~((np.maximum(ax, ay) < 19.5) | (ax + ay < 27.6))
    half = (np.minimum(CORNER, 99) < 8)
    fired = np.where(star, (rnd(TX, TY, 7) - .5) * .13, (rnd((X + 32) // 64 % 4, (Y + 32) // 64 % 4, 5) - .5) * .13)
    eye = (np.maximum(ax, ay) < 5.4) | (ax + ay < 7.6)
    ring = star & (ax + ay > 15) & (ax + ay < 18.2) & ~edge
    lozenge = 64 - ax - ay < 9.5
    turned = (TX == 2) & (TY == 1)                              # this star went in face down
    b = np.where(star, ring & ~turned, 1.)
    c = np.where(star, eye & ~turned, lozenge)
    tone = fired + (noise(8, 5) - .5) * .04 + np.where(turned & star, .07, 0) + np.where(ring & (ay > ax), -.05, 0) + np.where(np.where(star, eye & ~turned, lozenge), .2, 0)
    b, c = np.where(c > 0, 0, b), c.astype(float)
    out('cross', np.where(edge, 0, b), np.where(edge, .4, c), np.where(edge, -.17, tone), edge * .8)


def terrazzo():
    # Poured, ground and polished, in fields two tiles wide between strips of brass.
    b, c, tone = Z.copy(), Z.copy(), (noise(64, 3) - .5) * .05 + np.where((X // 128 + Y // 128) % 2, .025, -.015)
    r = np.random.default_rng(5)
    for k in range(760):
        px, py = r.integers(0, W, 2)
        rad = r.uniform(3.4, 6.2) if k < 90 else r.uniform(1.7, 3.0) if k < 330 else r.uniform(.9, 1.5)
        a0, n = r.uniform(0, 6.28), r.integers(4, 7)
        dx, dy = (X - px + W / 2) % W - W / 2, (Y - py + W / 2) % W - W / 2
        inside = np.ones((W, W), bool)
        for i in range(n):
            a = a0 + i * 6.283 / n + r.uniform(-.25, .25)
            inside &= dx * np.cos(a) + dy * np.sin(a) < rad * r.uniform(.6, 1.0)
        kind = r.random()
        b[inside], c[inside] = (.9, 0) if kind < .5 else (0, .8) if kind < .68 else (0, 0)
        tone[inside] = r.uniform(-.1, .04) if kind < .5 else r.uniform(.1, .2) if kind < .68 else .3
    strip = (X % 128 < 2) | (Y % 128 < 2)
    b[strip], c[strip], tone[strip] = 0, 1, .26
    node = (np.minimum(X % 128, 127 - X % 128 + 1) < 5) & (np.minimum(Y % 128, 127 - Y % 128 + 1) < 5)
    b[node], c[node], tone[node] = 0, 1, .34
    out('terrazzo', b, c, tone, np.where(strip & ~node, .2, 0))


def rosette():
    # Pressed cement, four squares to a flower; a thin ring keeps each flower to itself.
    i, j, u, v, fired = grid(32)
    q = (i == 6) & (j == 3)
    qx, qy = np.where(q, cy - 32, cx), np.where(q, -cx, cy)    # one quarter lies the wrong way round
    d, ang = np.hypot(qx, qy), np.arctan2(qy, qx)
    k = np.abs((ang / (np.pi / 4) + .5) % 1 - .5) * (np.pi / 4)           # angle from the nearest petal
    petal = (d > 6) & (d < 22) & (d * np.sin(k) < 4.3 * np.sin(np.clip((d - 5) / 18, 0, 1) * np.pi) ** .8)
    band = (d > 25.5) & (d < 29.5)
    star = CORNER < 11
    b = np.where(petal | star, 1., 0)
    c = np.where((d < 4.6) | band & ~star | (CORNER < 4.6), 1., 0)
    tone = fired * .8 + (noise(8, 2) - .5) * .04 + np.where(petal & (d * np.sin(k) < .8), -.1, 0) + np.where((d > 29.5) & ~star, -.08, 0) + np.where(band & ~star, .24, 0) + np.where((d < 4.6) | (CORNER < 4.6), .24, 0)
    line = (u < 1) | (v < 1)
    out('rosette', np.where(c > 0, 0, b), c, np.where(line, tone - .12, tone), line * .45)


def wave():
    # Small stones set by hand along a line somebody drew with a string.
    w = np.sin(X / 128 * 2 * np.pi) * 17
    yy = Y + np.round(w)
    band = (yy % 128) < 56
    row = np.floor(yy / 8).astype(int)
    shift = (rnd(row % 32, 3, 1) * 8).astype(int)
    gx, fx, fy = (X + shift) // 8, (X + shift) % 8, yy % 8
    r = rnd(gx % 32, row % 32, 4)
    edge = (fx < 1) | (fy < 1)
    tone = (r - .5) * .16 + np.where(fy == 1, .04, 0) - np.where(fy == 7, .05, 0)
    b = np.where(band, 0., 1.)
    b = np.where((r > .985), 1 - b, b)                          # he took what was in the bucket
    out('wave', np.where(edge, b * .7, b), np.where(edge, .3, 0), np.where(edge, -.13, tone), np.where(edge, .32, 0))


def marble():
    # Slabs two tiles wide, sawn from one block and laid like an open book, a thin line of the
    # third colour let in all round, a small dark square where four meet.
    m = 128
    i, j = X // m, Y // m
    u, v = X % m, Y % m
    u, v = np.where(i % 2, m - 1 - u, u), np.where(j % 2, m - 1 - v, v)
    r = np.random.default_rng(12)

    def soft(px, s):
        g = np.random.default_rng(s).random((m // px + 2, m // px + 2))
        gx, gy = u / px, v / px
        ix, iy = gx.astype(int), gy.astype(int)
        fx, fy = gx - ix, gy - iy
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        return (g[iy, ix] * (1 - fx) + g[iy, ix + 1] * fx) * (1 - fy) + (g[iy + 1, ix] * (1 - fx) + g[iy + 1, ix + 1] * fx) * fy

    bend = (soft(32, 1) - .5) * 52 + (soft(16, 2) - .5) * 20
    c, haze = Z.copy(), Z.copy()
    for k, (at, lean, wide) in enumerate(((18, .55, 1.7), (74, .8, 1.1), (128, .62, 2.1), (176, .7, .9))):
        d = np.abs(u + v * lean + bend * (.8 + .15 * k) - at)
        c = np.maximum(c, np.clip(1.25 - d / wide, 0, 1) * np.clip(soft(16, 5 + k) * 2.2 - .35, .15, 1))
        haze = np.maximum(haze, np.clip(1 - d / 15, 0, 1) ** 2)
    e = np.minimum(np.minimum(X % m, m - 1 - X % m), np.minimum(Y % m, m - 1 - Y % m))
    inlay = (e >= 7) & (e < 9)
    frame_ = e < 7
    cab = np.maximum(np.minimum(X % m, m - X % m), np.minimum(Y % m, m - Y % m)) < 11
    b = np.clip(.12 + haze * .5, 0, 1) * (1 - c)
    b, c = np.where(frame_, .95, b), np.where(frame_, c * .3, c)
    b, c = np.where(inlay | cab, 0, b), np.where(inlay | cab, 1., c)
    joint = (e < 1) & ~cab
    # The shop's light takes the colour out of a floor, so what makes this one dear is in the tone.
    vein = np.where(frame_ | inlay | cab, 0, c)
    tone = (soft(32, 9) - .5) * .12 + haze * -.07 - vein * .24 + np.where(frame_, -.13, .1) + np.where((i + j) % 2, .035, -.035)
    tone = np.where(inlay, .3, tone)
    tone = np.where(cab, -.3, tone)
    out('marble', b, c, np.where(joint, -.15, tone), joint * .6)


ALL = [lino, checker, octagon, cross, terrazzo, rosette, wave, marble]
for f in ALL:
    if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
        f()
