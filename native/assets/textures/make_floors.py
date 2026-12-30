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


FIRED = (rnd(TX, TY, 7) - 0.5) * 0.10          # each tile came out of the kiln a little different
Z = np.zeros((W, W))


def bevel(w=2):
    """Light along the two edges nearest the tubes, dark along the others."""
    return np.where((x <= w) | (y <= w), 0.07, 0) - np.where((x >= S - 1 - w) | (y >= S - 1 - w), 0.08, 0)


def lino():
    # Sheets two tiles square, marbled in the length of the roll, worn grey in the middle.
    sheet = (X // 128 + Y // 128) % 2
    along = np.where(sheet == 1, noise(32, 3) * 0.5 + rnd(X // 11, Y // 2, 5) * 0.5, noise(32, 4) * 0.5 + rnd(X // 2, Y // 11, 6) * 0.5)
    tone = (along - 0.5) * 0.10
    fleck = rnd(X // 2, Y // 2, 9)
    c = np.where(fleck > 0.972, 0.75, 0.0)
    tone += np.where(fleck < 0.03, 0.09, 0)
    seam = ((X % 128) < 2) | ((Y % 128) < 2)
    lip = ((X % 128) == 2) | ((Y % 128) == 2)
    tone += np.where(seam, -0.2, 0) + np.where(lip, 0.05, 0)
    out('lino', np.where(sheet == 1, 0.0, 1.0) * (1 - c), c, tone, np.where(seam, 0.7, 0))


def checker():
    dark = (TX + TY) % 2 == 0
    grout = (x < 2) | (y < 2)
    tone = FIRED + bevel(3) + (noise(16, 2) - 0.5) * 0.05
    scuff = (rnd(X // 5, Y // 1, 12) > 0.985) & ~grout
    tone += np.where(scuff, 0.05, 0)
    out('checker', np.where(grout, 0, dark), np.where(grout, 1.0, 0), np.where(grout, -0.06, tone), grout)


def octagon():
    s = ax + ay
    dot = s > 45
    grout = ((ax > 30) | (ay > 30) | ((s > 43) & (s <= 45)))
    grout &= ~(dot & (s > 46))
    tone = FIRED + np.where(~dot & (s > 40.5), -0.05, 0) + np.where(~dot & ((cx < -27) | (cy < -27)), 0.06, 0)
    tone += np.where(dot & (s < 48), -0.1, 0) + (noise(16, 8) - 0.5) * 0.04
    out('octagon', np.where(dot & ~grout, 1.0, 0), np.where(grout, 1.0, 0), np.where(grout, -0.05, tone), grout)


def cross():
    grout = (x < 1) | (y < 1)
    bar = (ax < 6) | (ay < 6)
    mid = (ax < 6) & (ay < 6)
    ray = (np.abs(ax - ay) < 3.2) & (D > 13) & (D < 34) & ~bar
    star = CORNER < 13
    ring = (CORNER >= 13) & (CORNER < 15.5)
    b = (bar & ~mid) | star
    c = mid | ray
    tone = FIRED + np.where(ring, -0.12, 0) + np.where(bar & ((ax == 5.5) | (ay == 5.5)), -0.10, 0) + (noise(8, 5) - 0.5) * 0.05
    tone += np.where(ray & (ax > ay), 0.05, 0)
    out('cross', np.where(b & ~grout, 1.0, 0), np.where(c & ~grout, 1.0, 0), np.where(grout, -0.2, tone), grout)


def terrazzo():
    b, c, tone = Z.copy(), Z.copy(), (noise(8, 3) - 0.5) * 0.05
    r = np.random.default_rng(5)
    for _ in range(1500):
        px, py = r.integers(0, W, 2)
        big = r.random() < 0.16
        n = r.integers(3, 6)
        rad = r.uniform(2.6, 5.2) if big else r.uniform(0.9, 2.2)
        a0 = r.uniform(0, 6.28)
        dx = (X - px + W / 2) % W - W / 2
        dy = (Y - py + W / 2) % W - W / 2
        inside = np.ones((W, W), bool)
        for i in range(n):          # a chip is a few straight breaks
            a = a0 + i * 6.283 / n + r.uniform(-0.3, 0.3)
            inside &= dx * np.cos(a) + dy * np.sin(a) < rad * r.uniform(0.6, 1.05)
        kind = r.random()
        b[inside], c[inside] = (1, 0) if kind < 0.42 else (0, 1) if kind < 0.68 else (0.35, 0)
        tone[inside] = r.uniform(-0.12, 0.14)
        tone[inside & (dy < -rad * 0.35)] += 0.05
    strip = ((X % 128) < 2) | ((Y % 128) < 2)     # brass
    b[strip], c[strip] = 0, 1
    tone[strip] = np.where((X + Y)[strip] % 7 < 5, 0.08, -0.05)
    out('terrazzo', b, c, tone, np.where(strip, 0.25, 0))


def rosette():
    grout = (x < 1) | (y < 1)
    ang = np.arctan2(cy, cx)
    petal = 20 * (0.60 + 0.40 * np.abs(np.cos(ang * 4)))
    b, c, tone = Z.copy(), Z.copy(), FIRED + (noise(8, 2) - 0.5) * 0.05
    ring = (CORNER > 16) & (CORNER < 23)
    b[ring] = 1
    tone[(CORNER > 16) & (CORNER < 17.2)] -= 0.08
    thin = (CORNER > 26) & (CORNER < 28.6)
    c[thin] = 1
    boss = CORNER < 9
    c[boss] = 1
    tone[CORNER < 3.5] -= 0.18
    p = D < petal
    b[p], c[p] = 1, 0
    tone[p & (D > petal - 2.6)] += 0.13
    tone[p & (np.abs(np.sin(ang * 4)) < 0.10) & (D > 6)] -= 0.10
    eye = D < 5.2
    b[eye], c[eye] = 0, 0
    tone[eye] += 0.10
    c[D < 2.2] = 1
    b[grout] = c[grout] = 0
    tone[grout] = -0.22
    out('rosette', b, c, tone, grout)


def wave():
    # Lisbon pavement: black and white stones set by hand along a wave.
    w = np.sin(X / 128 * 2 * np.pi) * 14
    band = ((Y + w) % 64) < 32
    gx = X // 8
    gy = np.floor((Y + np.round(w)) / 8).astype(int)
    fx, fy = X % 8, (Y + np.round(w)) % 8
    edge = (fx < 1) | (fy < 1)
    tone = (rnd(gx % 32, gy % 32, 4) - 0.5) * 0.17 + np.where(fx + fy < 5, 0.05, 0) - np.where(fx + fy > 11, 0.05, 0)
    out('wave', np.where(edge, 0, np.where(band, 0.0, 1.0)), np.where(edge, 0.7, 0), np.where(edge, -0.14, tone), np.where(edge, 0.5, 0))


def marble():
    grout = (x < 1) | (y < 1)
    turn = rnd(TX, TY, 2) * 40
    q = X * np.where((TX + TY) % 2, 1, 0.6) + Y * np.where((TX + TY) % 2, 0.6, 1)
    v = np.sin((q + turn * 9) * 0.075 + (noise(32, 6) - 0.5) * 7 + (noise(16, 7) - 0.5) * 2.2)
    fine = np.sin((q * 0.8 - turn * 5) * 0.16 + (noise(16, 9) - 0.5) * 8)
    vein = np.clip(1 - np.abs(v) / 0.055, 0, 1)
    soft = np.clip(1 - np.abs(v) / 0.42, 0, 1) ** 2
    thread = np.clip(1 - np.abs(fine) / 0.05, 0, 1) * (noise(32, 11) > 0.5)
    c = np.clip(vein * 0.85 + thread * 0.45, 0, 1)
    b = np.where((TX + TY) % 2, 0.12, 0.75) * (1 - c) + soft * 0.2 * (1 - c)
    tone = FIRED * 0.6 + (noise(64, 1) - 0.5) * 0.08 - soft * 0.05
    out('marble', np.where(grout, 0.6, b), np.where(grout, 0.4, c), np.where(grout, -0.16, tone), grout * 0.6)


ALL = [lino, checker, octagon, cross, terrazzo, rosette, wave, marble]
for f in ALL:
    if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
        f()
