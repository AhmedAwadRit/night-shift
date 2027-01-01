"""What is drawn on the small things one puts up, and on what lies on the floor. Plain Python: run it to see the sheet.
python art/fixtures/small_prints.py out.png

A poster behind the till is 20 x 35: that is what the camera gives it. Everything on one has to say what it is in that."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from pix import Pix

from prints import double_u, paper

W, H = 20, 35


def _tape(p, *corners, c=('amber', 3)):
    for x, y in corners:
        p.rect(x, y, 3, 2, c)
    return p


# ---------------------------------------------------------------- posters

def ferns():
    """Seven kinds, and the third from the left is somebody's cousin."""
    p = paper(W, H, 'bone', 4)
    p.frame(1, 1, 18, 33, ('bone', 2))
    for i, (x, top, c) in enumerate(((4, 9, 'leaf'), (9, 4, 'leaf'), (14, 7, 'teal'))):
        a, b = ((c, 2), (c, 3))
        p.rect(x, top, 1, 25 - top, a)
        for k, y in enumerate(range(top + 1, 24, 2)):
            r = 1 if y < top + 4 else 2
            for s in (-1, 1):
                for j in range(1, r + 1):
                    p.px(x + s * j, y - j + 1, b if (k + j) % 2 else a)
        p.px(x + 1, top - 1, b)
    p.rect(3, 27, 3, 1, ('bone', 1)).rect(8, 27, 3, 1, ('bone', 1)).rect(13, 27, 3, 1, ('bone', 1))
    p.rect(4, 30, 12, 1, ('leaf', 1)).rect(6, 32, 8, 1, ('bone', 1))
    return p


def reservoir():
    """The wall is the one thing in it that is not water."""
    p = Pix(W, H, ('amber', 4))
    p.rect(0, 0, W, 8, ('water', 1))
    p.text(1, 2, 'VISIT', ('amber', 5))
    p.rect(0, 8, W, 6, ('amber', 3)).disc(13, 13, 3.4, ('orange', 3))
    p.rect(0, 14, W, 3, ('teal', 1)).rect(0, 13, 5, 1, ('teal', 1)).rect(1, 12, 2, 1, ('teal', 1)).rect(16, 13, 4, 1, ('teal', 1))
    p.rect(0, 16, W, 12, ('water', 2))
    for y, x, w in ((17, 10, 6), (19, 11, 4), (21, 9, 7), (23, 12, 3), (25, 3, 5), (18, 2, 3), (22, 1, 4)):
        p.rect(x, y, w, 1, ('water', 4) if x > 8 else ('water', 3))
    p.rect(0, 26, W, 2, ('bone', 3)).rect(0, 28, W, 7, ('bone', 1))
    for x in range(1, W, 4):
        p.rect(x, 28, 1, 7, ('bone', 2))
    p.rect(7, 30, 3, 5, ('petrol', 1)).rect(13, 30, 3, 5, ('petrol', 1))
    return p


def moths():
    p = paper(W, H, 'cream', 3)
    p.rect(0, 0, W, 2, ('wood', 2)).rect(0, H - 2, W, 2, ('wood', 2)).rect(0, 0, 1, H, ('wood', 2)).rect(W - 1, 0, 1, H, ('wood', 2))
    g = random.Random(5)
    C = (('wood', 2), ('wood', 4), ('slate', 2), ('putty', 2), ('orange', 2), ('plum', 2), ('slate', 4))
    for j in range(5):
        for i in range(3):
            c, x, y = g.choice(C), 2 + i * 6, 4 + j * 6
            if (i, j) == (1, 2):
                p.px(x + 2, y + 1, ('red', 3))                                   # one has gone. Its pin has not
                continue
            p.rect(x, y, 2, 2, c).rect(x + 3, y, 2, 2, c).rect(x + 1, y + 2, 1, 1, c).rect(x + 3, y + 2, 1, 1, c).rect(x + 2, y, 1, 3, ('wood', 1))
            p.px(x, y, ('cream', 4) if j % 2 else c).px(x + 4, y, ('cream', 4) if j % 2 else c)
    return p


def n2():
    p = Pix(W, H, ('navy', 1))
    p.frame(0, 0, W, H, ('navy', 3))
    p.art(2, 3, ['##...##', '###..##', '###..##', '####.##', '##.#.##', '##.#.##', '##.####', '##..###', '##..###', '##...##'], {'#': ('amber', 3)})
    q = Pix(3, 5)
    q.text(0, 0, '2', ('amber', 3))
    p.blit(q.big(2), 11, 3)
    p.rect(1, 17, 18, 8, ('orange', 3)).rect(1, 17, 18, 1, ('orange', 4)).rect(1, 22, 18, 1, ('cream', 3)).rect(1, 24, 18, 1, ('orange', 1))
    for i in range(5):
        p.rect(2 + i * 3, 19, 2, 2, ('water', 4))
    p.rect(17, 19, 2, 4, ('water', 4))
    for x in (4, 14):
        p.rect(x, 24, 3, 3, ('slate', 0)).px(x + 1, 25, ('slate', 4))
    p.frame(10, 18, 4, 4, ('red', 3))                                            # number four
    for y, w in ((29, 14), (31, 10)):
        p.rect(3, y, w, 1, ('navy', 4))
    return p


def film():
    """It ran for years. Nobody can say what happens in it."""
    p = Pix(W, H, ('plum', 0))
    p.rect(0, 0, W, 12, ('plum', 1)).disc(14, 7, 4.2, ('amber', 4)).disc(12.6, 6, 3.4, ('plum', 1))
    for x, y in ((3, 3), (7, 6), (2, 9)):
        p.px(x, y, ('amber', 5))
    for k in range(9):                                                          # two lamps, coming
        p.rect(7 - k // 2 - 1, 17 + k, 3 + k // 2, 1, ('amber', 2 if k > 5 else 3)).rect(11, 17 + k, 3 + k // 2, 1, ('amber', 2 if k > 5 else 3))
    p.rect(5, 11, 10, 7, ('slate', 0)).rect(6, 12, 8, 3, ('water', 1)).rect(6, 16, 2, 2, ('amber', 5)).rect(12, 16, 2, 2, ('amber', 5))
    for x in (2, 17):                                                           # and who is waiting for it
        p.rect(x, 20, 1, 6, ('petrol', 0)).px(x, 19, ('petrol', 0))
    p.rect(0, 26, W, 9, ('red', 1))
    p.text(0, 28, 'NIGHT', ('cream', 4))
    return p


def pigeons():
    """Employee of the month, seven months running."""
    p = Pix(W, H, ('wood', 2))
    p.frame(0, 0, W, H, ('amber', 1)).frame(1, 1, W - 2, H - 2, ('amber', 2)).rect(2, 2, W - 4, H - 4, ('bone', 3))
    at = [(4, 4), (11, 4), (4, 11), (11, 11), (4, 18), (11, 18), (8, 25)]
    for i, (x, y) in enumerate(at):
        c = ('slate', 2 + (i * 5) % 3)
        p.rect(x - 1, y - 1, 6, 6, ('mint', 2) if i % 2 else ('water', 4))
        p.rect(x + 1, y, 2, 3, c).rect(x, y + 3, 4, 2, c).px(x + 1, y + 2, ('plum', 3) if i % 2 else ('teal', 4))
        p.px(x + 3, y + 1, ('amber', 3)).px(x + 2, y, ('red', 3))
    p.rect(6, 32, 8, 1, ('amber', 1))
    return p


def morse():
    """Odete's own. What people order, and how it sounds on a counter."""
    CODE = dict(T='-', E='.', A='.-', C='-.-.', O='---')
    p = paper(W, H, 'plum', 5)
    _tape(p, (0, 0), (17, 0), c=('bone', 3))
    for i, k in enumerate('TEACO'):
        y = 4 + i * 6
        p.text(1, y, k, ('navy', 2))
        x = 6
        for s in CODE[k]:
            w = 3 if s == '-' else 1
            p.rect(x, y + 2, w, 1, ('red', 2))
            x += w + 1
    return p


def notice():
    """The same one, as it was before the rain: every strip on it, and somebody has been over the cat with a pencil."""
    p = Pix(W, H, ('bone', 4))
    p.text(2, 2, 'LOST', ('slate', 0))
    o, s, c = ('slate', 3), ('slate', 1), ('bone', 3)
    p.rect(5, 12, 10, 8, o).rect(5, 10, 2, 2, o).rect(13, 10, 2, 2, o).rect(6, 20, 8, 2, o)
    for i in range(5, 15, 2):
        p.line(i, 19, i + 1, 13, ('slate', 4))
    p.rect(9, 12, 2, 2, s).rect(5, 15, 2, 1, s).rect(13, 15, 2, 1, s)
    p.rect(8, 17, 4, 3, c).px(9, 17, ('red', 2)).px(10, 17, ('red', 2))
    p.rect(7, 14, 2, 2, ('slate', 0)).rect(11, 14, 2, 2, ('slate', 0)).px(7, 14, ('leaf', 4)).px(11, 14, ('leaf', 4))
    p.rect(3, 24, 14, 1, ('bone', 1)).rect(3, 26, 9, 1, ('bone', 1)).rect(0, 28, W, 1, ('bone', 2))
    for x in range(0, W, 4):
        p.rect(x + 3, 29, 1, 6, ('bone', 1)).rect(x + 1, 30, 1, 4, ('bone', 2))
    for x, y in ((0, 0), (19, 0), (0, 34), (19, 34)):
        p.px(x, y, ('red', 3))
    return p


POSTERS = dict(ferns=ferns, reservoir=reservoir, moths=moths, n2=n2, film=film, pigeons=pigeons, morse=morse, notice=notice)


# ---------------------------------------------------------------- clocks

def dial(n=22, face='#e9e6d6', ink='#1b2325', long_=3):
    p = Pix(n, n)
    c = n / 2
    p.disc(c, c, c, ink).disc(c, c, c - 1.2, face)
    for i in range(12):
        a = math.tau * i / 12
        for k in range(long_ if i % 3 == 0 else 1):
            r = c - 2.4 - k
            p.px(int(c + math.sin(a) * r - .01), int(c - math.cos(a) * r - .01), ink)
    return p


# ---------------------------------------------------------------- on the floor

def mat():
    """Coconut. What it says is only true of the top side."""
    w, h = 116, 52
    p = Pix(w, h)
    g = random.Random(8)
    n = [[9.0 + g.uniform(-1.6, 1.6) for _ in range(w)] for _ in range(h)]
    import numpy as np
    ramp = ['#2a1b10', '#3c2817', '#4e3520', '#61432a', '#745235', '#876242', '#9a7350', '#ad845e']
    p.shade(0, 0, ramp, np.array(n) / 2.2, dither=.5)
    for k, c in ((2, '#17393a'), (3, '#1f4b49')):
        p.frame(k, k, w - 2 * k, h - 2 * k, c)
    for _ in range(260):                                                        # worn where the feet go
        x, y = int(g.gauss(w / 2, 17)), int(g.gauss(h / 2, 9))
        if 4 < x < w - 4 and 4 < y < h - 4:
            p.px(x, y, '#9a7350')
    words, x = 'THIS WAY UP', 12
    for ch in words:
        if ch == 'W':
            q = Pix(5, 5)
            double_u(q, 0, 0, '#101a18')
        else:
            q = Pix(3, 5)
            q.text(0, 0, ch, '#101a18')
        p.blit(q.big(2), x, 21)
        x += q.w * 2 + 2 if ch != ' ' else 6
    return p


def runner():
    """The pattern is meant to hide what happens to it. It nearly does."""
    w, h = 186, 52
    p = Pix(w, h, '#22384a')
    o, t, c, r = '#d9692f', '#2f8270', '#d9cba6', '#8c2f2c'
    for j in range(-1, h // 13 + 1):
        for i in range(-1, w // 18 + 1):
            x, y = i * 18 + (9 if j % 2 else 0), j * 13
            p.rect(x + 2, y + 2, 9, 3, o).rect(x + 8, y + 2, 3, 8, o).rect(x + 3, y + 7, 3, 3, t).rect(x + 13, y + 5, 3, 3, c).rect(x + 14, y + 9, 2, 2, r).px(x + 4, y + 8, c)
    for y, k in ((0, '#16242f'), (1, '#d9cba6'), (2, '#16242f'), (h - 3, '#16242f'), (h - 2, '#d9cba6'), (h - 1, '#16242f')):
        p.rect(0, y, w, 1, k)
    g = random.Random(3)
    for _ in range(420):
        x, y = g.randrange(w), int(g.gauss(h / 2, 8))
        if 3 < y < h - 3:
            p.px(x, y, '#2c4558')
    return p


def rug():
    """Rings, as when something has just gone under."""
    n = 122
    p = Pix(n, n)
    c = n / 2
    for r, k in ((61, '#1a1626'), (59, '#c9803a'), (56, '#31203c'), (48, '#5b3062'), (45, '#d9b27a'), (43.5, '#31203c'), (35, '#6e2a38'), (32, '#d9b27a'), (30.5, '#31203c'), (22, '#c9803a'), (19, '#31203c'), (11, '#8c3d52'), (8, '#d9b27a'), (6.5, '#241a30')):
        p.disc(c, c, r, k)
    g = random.Random(6)
    import numpy as np
    for _ in range(900):
        x, y = g.randrange(n), g.randrange(n)
        if p.a[y, x, 3]:
            p.a[y, x, :3] = np.clip(p.a[y, x, :3].astype(int) + g.choice((-14, 12)), 0, 255)
    for i in range(36):                                                         # petals in the widest ring
        a = math.tau * i / 36
        x, y = c + math.sin(a) * 52, c - math.cos(a) * 52
        p.rect(int(x) - 1, int(y) - 1, 2, 2, '#c9803a' if i % 3 else '#d9b27a')
    return p


# ---------------------------------------------------------------- on and in other things

def crossword():
    p = paper(26, 20, 'bone', 4)
    g = random.Random(4)
    for j in range(5):
        for i in range(5):
            p.rect(2 + i * 3, 3 + j * 3, 2, 2, ('slate', 0) if g.random() < .3 else ('bone', 3))
    for y in range(3, 18, 2):
        p.rect(19, y, 5, 1, ('bone', 1))
    return p


def cold():
    """Over the open cooler."""
    p = Pix(112, 11, '#1b4f62')
    p.rect(0, 0, 112, 1, '#3f97ad').rect(0, 10, 112, 1, '#0e2c38')
    for k, x in (('COLD', 7), ('THINGS', 35)):
        for ch in k:
            p.text(x, 3, ch, '#dff6f4')
            x += 4
    for x in (68, 78, 88, 98):
        p.rect(x + 2, 3, 1, 5, '#8fd6e0').rect(x, 5, 5, 1, '#8fd6e0').px(x + 1, 4, '#8fd6e0').px(x + 3, 4, '#8fd6e0').px(x + 1, 6, '#8fd6e0').px(x + 3, 6, '#8fd6e0')
    return p


def reduced():
    """On a stick in the bin."""
    p = Pix(22, 17, ('amber', 3))
    p.frame(0, 0, 22, 17, ('red', 2))
    p.text(3, 3, 'LAST', ('red', 2))
    p.text(2, 10, 'WEEKS', ('red', 2), gap=1)
    return p


def weight():
    """Kilos round the outside. The red part begins where it stops being kilos."""
    n = 30
    p = Pix(n, n)
    c = n / 2
    p.disc(c, c, c, '#a5630f').disc(c, c, c - 1.4, '#efe8d0')
    for i in range(24):
        a = math.tau * (i / 24) * .8 - math.tau * .4
        r0 = c - 3
        for k in range(3 if i % 4 == 0 else 1):
            p.px(int(c + math.sin(a) * (r0 - k)), int(c - math.cos(a) * (r0 - k)), '#9c302d' if i > 17 else '#1b2325')
    p.text(12, 19, 'KG', '#1b2325')
    return p


def plate():
    p = Pix(24, 13, '#16305a')
    p.frame(0, 0, 24, 13, '#d3c4a2')
    p.text(3, 2, 'YOUR', '#efe8d0')
    p.rect(3, 9, 18, 1, '#d3c4a2')
    return p


def stopping():
    p = Pix(22, 9, '#151a1c')
    p.text(3, 2, 'STOP', '#ff6a4a')
    return p


def tuning():
    p = Pix(26, 7, '#e9b25a')
    for x in range(2, 25, 3):
        p.rect(x, 1, 1, 2 if x % 2 else 3, '#5e3a12')
    p.rect(17, 0, 1, 7, '#b3261e')
    return p


OTHER = dict(dial=dial, mat=mat, runner=runner, rug=rug, crossword=crossword, cold=cold, reduced=reduced, weight=weight, plate=plate, stopping=stopping, tuning=tuning)

if __name__ == '__main__':
    k = 6
    out = Pix(8 * (W * k + 8) + 8, H * k + 16 + 62 * 5 + 200, '#3a4a46')
    for i, f in enumerate(POSTERS.values()):
        q = f()
        for dy in range(q.h):
            for dx in range(q.w):
                out.rect(8 + i * (W * k + 8) + dx * k, 8 + dy * k, k, k, tuple(q.a[dy, dx, :3]))
    x, y, row = 8, H * k + 20, 0
    for n, f in OTHER.items():
        q = f().big(3 if n not in ('mat', 'runner', 'rug') else 2)
        if x + q.w > out.w:
            x, y, row = 8, y + row + 6, 0
        out.blit(q, x, y)
        x, row = x + q.w + 8, max(row, q.h)
    out.save(sys.argv[1])
