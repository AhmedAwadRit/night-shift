"""Anyone. The notice that hangs by the clock: LOST, and a ginger cat. As tall as a person now, and still
bent the way it was bent round the lamp post. One staple at the top, and everything hangs from that, so it
has shoulders. One corner has come loose and curled. It walks on its two lower corners.

The drawing and the lettering are the ones on the wall (`cat()` in art/shop/signs.py), six times as big.
`strip_0` to `strip_6`, from its right to its left, are what is left to tear off."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, chain, grid, hose, soft, unit  # noqa: E402
from frost import Two  # noqa: E402

MATERIALS = ('emit',)
SLOTS = (('', False),)
STAND = {'still': {}}
LOOKS = (1,)

WIDE, CUT, TOP = .9375, .340, 1.700                                                # 120 texels across; the line to tear along; the staple
ROUND = .900                                                                       # of the lamp post, more or less
LEGS = 18 / 128                                                                        # the two corners it stands on
STRIPS = np.linspace(-WIDE / 2 + LEGS, WIDE / 2 - LEGS, 8)
THIN = .0035
CURL = .165                                                                        # of the loose corner. Any more and it takes the T with it.


def sag(u):
    """How far the top edge has come down from the staple, by how far along it is."""
    a = np.abs(u) / (WIDE / 2)
    return .060 * a ** 1.5 + .015 * np.clip(u / (WIDE / 2), 0, 1)


def place(u, z):
    """A point of the sheet, (across, up), where it is when it stands. Bent round a post that is not there,
    drawn in at the waist, and the feet turned out."""
    u, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float))
    k = np.clip((z - CUT) / (TOP - CUT), 0, 1)
    r = ROUND * (1.10 - .22 * np.sin(math.pi * k) + .25 * np.clip((.45 - z) / .45, 0, 1))
    a = u / r
    x, y = r * np.sin(a), r * (1 - np.cos(a))
    y = y - .070 + .050 * np.sin(math.pi * k * 1.05) - .035 * k ** 3                # it bows at the top: it hangs from there
    y = y + .010 * np.sin(u * 17 + z * 5) * (1 - .6 * k)                            # damp, and dried, and damp
    return np.stack([x, y, z - sag(u) * soft((z - 1.05) / .65)], -1)


def both(fl, P, weight, u, v, **info):
    """A sheet with its two faces. Rows from below, columns from its right to its left. u, v: where each
    point was when it lay flat. weight(u, v): who carries it."""
    n = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
    w = [[weight(a, b) for a, b in zip(*r)] for r in zip(u, v)]
    grid(fl, P + n * THIN, w, 'front', normals=n, px=np.stack([u, -v], -1), **info)
    grid(fl, (P - n * THIN)[:, ::-1], [r[::-1] for r in w], 'back', normals=-n[:, ::-1], px=np.stack([-u, -v], -1)[:, ::-1], **info)


SPINE = chain(['hips', 'chest', 'neck', 'head'], [.62, .96, 1.26, 1.52])
SHIN = {s: chain([f'leg_{s}_1', f'leg_{s}_2', f'leg_{s}_3'], [0, .15, .29]) for s in 'lr'}


def carried(u, z):
    """A column up the middle, a sleeve on either side, and the last of it goes with the feet."""
    k, a = 'l' if u > 0 else 'r', abs(u) / (WIDE / 2)
    side = float(soft((a - .42) / .45) * soft((z - .78) / .22))
    high = float(soft((z - 1.12) / .30))
    low = float(soft((.62 - z) / .26) * soft((a - .55) / .3)) * .8
    o = {b: x * (1 - side) * (1 - low) for b, x in SPINE(z).items()}
    return o | {b: x for b, x in ((f'arm_{k}_1', side * (1 - high)), (f'arm_{k}_2', side * high), (f'leg_{k}_1', low)) if x > 1e-4}


def build(seed=5):
    fl = Flesh(128, seed)
    uu, zz = np.meshgrid(np.linspace(-WIDE / 2, WIDE / 2, 25), np.concatenate([np.linspace(CUT, 1.10, 15), np.linspace(1.10, TOP, 18)[1:]]))
    P = place(uu, zz)
    # the corner that came loose: its left one, and it has curled forwards and over
    far = np.clip((uu - WIDE / 2 + zz - TOP) * .7071 + CURL, 0, 1)
    a = np.minimum(far / .036, 4.4)
    X, Z = unit(np.gradient(P, axis=1)), unit(np.gradient(P, axis=0))
    P = P + (X + Z) * .7071 * (.036 * np.sin(a) - far)[..., None] + unit(np.cross(X, Z)) * (.036 * (1 - np.cos(a)))[..., None]
    both(fl, P, carried, uu, zz, what=0)
    # ---- the corners it stands on. The last of them bends forwards and lies on the floor.
    for s, k in (('l', 1), ('r', -1)):
        a, b = np.meshgrid(np.linspace(-LEGS / 2, LEGS / 2, 4) + k * (WIDE / 2 - LEGS / 2), [CUT, .265, .19, .12, .065])
        Q = place(a, b)
        Q = np.concatenate([Q, [Q[-1] + V(0, -.018, -.038), Q[-1] + V(0, -.060, -.056), Q[-1] + V(0, -.115, -.058), Q[-1] + V(0, -.160, -.050)]])
        a, b = np.meshgrid(a[0], [CUT, .265, .19, .12, .065, .025, -.02, -.075, -.12])
        both(fl, Q, lambda u, z, s=s: SHIN[s](CUT - z), a, b, what=1)
    # ---- the staple
    t = place(0, TOP)
    for k in (-1, 1):
        hose(fl, [t + V(.052 * k, .030, -.052), t + V(.052 * k, -.016, -.052)], .0115, {'head': 1}, 'staple', 5)
    hose(fl, [t + V(-.056, -.017, -.052), t + V(.056, -.017, -.052)], .0135, {'head': 1}, 'staple', 6, root=True)
    # ---- what there is to tear off
    for i in range(7):
        fl.part(f'strip_{i}')
        u = np.linspace(STRIPS[i] + .004, STRIPS[i + 1] - .004, 3)
        z = np.array([CUT + .004, .285, .225, .165, .105, .060])
        a, b = np.meshgrid(u, z)
        Q = place(a, b) - V(0, 1, 0) * (.030 * (np.clip(CUT - b, 0, 1) / .28) ** 1.6 * (1 + .4 * math.sin(i * 2.1)))[..., None]
        both(fl, Q, lambda u, z, i=i: {f'strip_{i}_1': 1 - float(soft((CUT - .05 - z) / .16)), f'strip_{i}_2': float(soft((CUT - .05 - z) / .16))}, a, b, what=2, strip=i)
    return fl


def bones():
    U = WIDE / 2 - LEGS / 2
    f = lambda u, z: place(u, z)
    b = {'hips': (None, f(0, .40), f(0, .72)), 'chest': ('hips', f(0, .72), f(0, 1.10)), 'neck': ('chest', f(0, 1.10), f(0, 1.40)), 'head': ('neck', f(0, 1.40), f(0, TOP)), 'hold': (None, (0, -.44, .85), (0, -.44, .95))}
    for s, k in (('l', 1), ('r', -1)):
        a = f(k * U, CUT)
        foot = f(k * U, .045)
        b |= {f'arm_{s}_1': ('chest', f(k * .20, .98), f(k * .33, 1.18)), f'arm_{s}_2': (f'arm_{s}_1', f(k * .33, 1.18), f(k * .44, 1.50)), f'arm_{s}_3': (f'arm_{s}_2', f(k * .44, 1.50), f(k * .455, 1.58)),
              f'leg_{s}_1': ('hips', a + V(0, 0, .06), f(k * U, .215) + V(0, -.012, 0)), f'leg_{s}_2': (f'leg_{s}_1', f(k * U, .215) + V(0, -.012, 0), foot), f'leg_{s}_3': (f'leg_{s}_2', foot, foot + V(0, -.12, -.035))}
    for i in range(7):
        u = (STRIPS[i] + STRIPS[i + 1]) / 2
        b |= {f'strip_{i}_1': ('hips', f(u, CUT), f(u, .215)), f'strip_{i}_2': (f'strip_{i}_1', f(u, .215), f(u, .06))}
    return b


RIG = Two(bones())

# ---------------------------------------------------------------- paint
WHITE = ('#5c5e60', '#8a8b84', '#b2b0a0', '#d9d6c4', '#efecdc', '#fbf9ee')
STEEL = ('#2a3238', '#66727a', '#a8b4b8', '#e4ecec', '#ffffff')
INK = '#23292b'


def on_the_wall():
    """The notice by the clock, pixel for pixel: cat() in art/shop/signs.py without its strips. If that
    one changes, change this."""
    from pix import Pix
    p = Pix(20, 29)
    p.text(2, 2, 'LOST', INK)
    o, s, c = '#c9782f', '#94501f', '#efdcb8'
    p.rect(5, 12, 10, 8, o).rect(5, 10, 2, 2, o).rect(13, 10, 2, 2, o).rect(6, 20, 8, 2, o)
    p.rect(9, 12, 2, 2, s).rect(5, 15, 2, 1, s).rect(13, 15, 2, 1, s).rect(5, 17, 1, 1, s).rect(14, 17, 1, 1, s)
    p.rect(8, 17, 4, 3, c).px(9, 17, '#7a3b33').px(10, 17, '#7a3b33')
    p.rect(7, 14, 2, 2, '#1d2a22').rect(11, 14, 2, 2, '#1d2a22').px(7, 14, '#b9d08a').px(11, 14, '#b9d08a')
    p.rect(3, 24, 14, 1, '#8b8878').rect(3, 26, 9, 1, '#8b8878')
    p.rect(0, 28, 20, 1, '#a9a695')
    return p


def paint(fl, rays=40, look=1):
    from coat import Coat, dice, noise
    from pix import Pix
    c = Coat(fl, rays)
    P, z, s, t = c.p, c.z, c.s, c.t
    X, Y = c.place()
    X, Y = X.astype(int), Y.astype(int)
    n, big = noise(P, .030, 1), noise(P, .22, 2)
    air = c.open - .55
    F, B = c.of('front'), c.of('back')
    u, v = X / 128 - WIDE / 2, np.zeros_like(z)
    for w, top in ((0, TOP), (1, CUT), (2, CUT + .004)):
        v = np.where(c.note('what') == w, top - Y / 128, v)
    # paper, with the damp in it
    val = 3.15 + 1.5 * air + (big - .5) * 1.0 + (n - .5) * .5
    tide = noise(np.stack([P[..., 0], P[..., 1], P[..., 2]], -1), .34, 5) + .30 * np.clip((.55 - v) / .5, 0, 1)
    val = val - .8 * (tide > .62) - .9 * (np.abs(tide - .62) < .012)
    c.lay(WHITE, val, F | B, .5).shine(.42, F | B)
    for w in (.34, .68):                                                            # it was folded in someone's pocket once
        c.lay(WHITE, val - .9, (F | B) & (np.abs(v - CUT - (TOP - CUT) * w) < .005), .4)
    c.lay(WHITE, val - .8, (F | B) & (c.note('what') == 0) & (np.abs(u) < .004), .4)
    # ---- what is printed on it
    small = on_the_wall()
    k = 6
    W0 = F & (c.note('what') == 0)
    row = Y // k
    col = np.clip(X // k, 0, 19)
    a = small.a
    ok = W0 & (row >= 0) & (row < 29) & (X >= 0)
    q = np.where(ok[..., None], a[np.clip(row, 0, 28), col], 0)
    m = ok & (q[..., 3] > 0)
    flat = q[..., :3] / 255.
    thin = (noise(P, .016, 11) - .5) * .16 + (big - .5) * .10                          # a cheap copier, running out
    c.color[m, :3] = np.clip(flat + thin[..., None], 0, 1)[m]
    c.shine(.46, m)
    # fur, whiskers, and the stripes a bit finer than the wall could show
    fx, fy = X / k, Y / k
    fur = m & (np.abs(flat[..., 0] - 0xc9 / 255) < .01) & (np.abs(noise(np.stack([fx * 1.1, fy * .55], -1), .55, 12) - .5) < .07)
    c.flat('#b0641f', fur).shine(.44, fur)
    for sx in (-1, 1):
        for j, (dy, sl) in enumerate(((17.9, -.10), (18.7, .05), (19.5, .20))):
            x = (fx - 10) * sx
            c.flat('#3c3a34', W0 & (x > 2.6) & (x < 7.6) & (np.abs(fy - dy - sl * (x - 2.6)) < .10))
    # the rain got to it: what was printed has run
    for src, hue, seed, reach in ((INK, '#5c6468', 3, 24), ('#c9782f', '#dca468', 4, 30), ('#1d2a22', '#5c6a5c', 5, 20)):
        here = W0 & (np.abs(flat - np.array([int(src[i:i + 2], 16) for i in (1, 3, 5)]) / 255).max(-1) < .02) & m
        H, Wd = here.shape
        run = np.zeros_like(here)
        L = (dice(c.pid * 977 + X // 3, seed) ** 2.6 * reach).astype(int)
        for d in range(1, reach):
            sh = np.zeros_like(here)
            sh[d:] = here[:-d]
            run |= sh & (L > d)
        run &= W0 & ~m
        c.flat(hue, run).shine(.42, run)
    # small print
    p = Pix(112, 30)
    p.text(3, 0, 'GINGER. WHITE FRONT.', '#4a4e4c')
    p.text(3, 8, 'ANSWERS TO BISCUIT.', '#4a4e4c')
    p.text(3, 16, "DOESN'T, REALLY.", '#4a4e4c')
    # (the two grey lines of the notice on the wall, read from nearer by)
    lines = W0 & (Y >= 24 * k - 2) & (Y < 28 * k - 2)
    c.lay(WHITE, val, lines, .5).shine(.42, lines)
    Xs, Ys = X - 15, Y - (24 * k - 2)
    pa = p.a
    g = lines & (Xs >= 0) & (Xs < 112) & (Ys >= 0) & (Ys < 30)
    on = g & (pa[np.clip(Ys, 0, 29), np.clip(Xs, 0, 111), 3] > 0)
    c.flat('#4a4e4c', on).shine(.42, on)
    # ---- the line to tear along, and a telephone number the long way down every strip
    c.flat('#a9a695', F & (np.abs(v - CUT - .012) < .005) & (X % 6 < 4))
    S = F & (c.note('what') == 2)
    L_ = F & (c.note('what') == 1)
    digits = Pix(36, 5)
    digits.text(0, 0, '0417 882', '#3c4244')
    da = np.rot90(digits.a, 3)                                                       # top to bottom
    dx, dy = X - 4, Y - 4
    on = S & (dx >= 0) & (dx < da.shape[1] * 1) & (dy >= 0) & (dy < da.shape[0]) & (da[np.clip(dy, 0, da.shape[0] - 1), np.clip(dx, 0, da.shape[1] - 1), 3] > 0)
    c.lay(WHITE, val + .25 * ((c.note('strip').astype(int) % 2) * 2 - 1) + .2, S, .5).shine(.44, S)
    c.flat('#3c4244', on).shine(.44, on)
    c.lay(WHITE, 1.3, (S | L_) & ((X == 0) | (X >= 11) & S & (X == 11)), .3)
    # the dirt of the floor on what it walks on
    low = (c.note('what') == 1) & (v < .10 + .05 * (noise(P, .04, 15) - .5))
    c.lay(('#66706a', '#8c9286', '#aeb09e', '#c8c7b4'), 1.4 + 1.6 * n + 6 * np.clip(v, -.1, .1), (F | B) & low, .7).shine(.30, (F | B) & low)
    # ---- behind: what was printed shows through, and two bits of somebody else's tape
    mir = B & (c.note('what') == 0)
    bx = np.clip((119 - X) // k, 0, 19)
    br = np.clip(Y // k, 0, 28)
    th = mir & (a[br, bx, 3] > 0) & (Y // k < 24)
    c.lay(WHITE, val - .75, th, .6)
    lum = a[br, bx, :3].mean(-1)
    c.lay(WHITE, val - 1.5, th & (lum < 90), .6)
    for x0, y0, sl in ((18, 40, .2), (84, 60, -.15)):
        tape = mir & (np.abs(X - x0) < 13) & (np.abs(Y - y0 - sl * (X - x0)) < 6)
        c.lay(('#8a7434', '#b89c4c', '#dcc478', '#f0e0a8'), 1.6 + (n - .5) * 1.6 + .6 * (np.abs(X - x0) > 11), tape, .5).shine(.40, tape)
    # the corner that has curled: you look at the back of it, and it keeps the light off what is under it
    d = ((np.where(B, -u, u) - WIDE / 2 + v - TOP) * .7071 + CURL)
    c.lay(('#7c7460', '#a49a80', '#c4baa0', '#dcd4bc'), 1.5 + (n - .5) + 7 * np.clip(d - .07, 0, .2), B & (c.note('what') == 0) & (d > .012), .5).shine(.36, B & (c.note('what') == 0) & (d > .012))
    c.lay(WHITE, val - 1.1, F & (c.note('what') == 0) & (d > -.030) & (d < .035) & ~m, .6)
    # a rust mark under the staple
    d = np.hypot(u, (v - TOP + .055) * .5)
    c.lay(('#8a5a34', '#b88a5c', '#d4b08a'), 1.0 + 1.5 * (d > .05) + n * .6, (F | B) & (c.note('what') == 0) & (v < TOP - .052) & (np.abs(np.abs(u) - .050) < .012) & (noise(np.stack([u * 40, v * 3, 0 * v], -1), .5, 17) * .22 > TOP - .052 - v), .6)
    q = c.of('staple')
    c.lay(STEEL, 2.6 + 1.4 * np.clip(c.n[..., 2], -1, 1) + (n - .5), q, .4).shine(.62, q)
    return c


import poster_acts as acts  # noqa: E402

acts.RIG = RIG
ACTIONS = acts.ACTIONS

if __name__ == '__main__':
    import show
    show.main('poster', *sys.argv[1:])
