"""Everything written, printed or drawn on paper in the fittings. Plain Python: run it to see
the sheet without Blender.   python art/fixtures/prints.py out.png

A stroke that is thinner than one pixel of the game's own picture drops out here and there, and
then a word is noise. So lettering that must be read in play is cut to what the camera gives
it in the bigger shops, where it stands further back (56 pixels a unit, not 65): SOUTH for what
faces the camera side, EAST for what faces the customers, GATE for the far corner by the
window, where everything is smallest. Everything else is for the third look."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from pix import Pix

SOUTH = (46.0, 43.0)        # texels a unit, across and up
EAST = (26.5, 43.0)
GATE = (41.0, 42.0)


def hand(p, x, y, words, c, seed=0, gap=1):
    """Odete's capitals: the small letters, but nobody rules lines for a till note."""
    g = random.Random(seed)
    j = 0
    for k, ch in enumerate(words):
        if ch != ' ' and k:
            j = max(-1, min(1, j + g.choice((-1, 0, 0, 0, 1))))
        x = p.text(x, y + j, ch, c, gap=gap) if ch != ' ' else x + 3
    return x


def loud(p, x, y, words, c, k=2, seed=0):
    """The same hand with a thick marker."""
    g = random.Random(seed)
    for ch in words:
        if ch != ' ':
            q = Pix(3, 5)
            q.text(0, 0, ch, c)
            p.blit(q.big(k), x, y + g.choice((-1, 0, 0, 1)))
        x += 3 * k + 1
    return x


def double_u(p, x, y, c):
    """The house letters are three wide, and three wide a W is an H."""
    return p.art(x, y, ['#   #', '#   #', '# # #', '# # #', ' # # '], {'#': c})


def wide(words, gap=1):
    return len(words) * (3 + gap) - gap


def paper(w, h, ramp='cream', v=3, lip=True):
    p = Pix(w, h, (ramp, v))
    if lip:
        p.rect(0, h - 1, w, 1, (ramp, v - 1)).rect(w - 1, 0, 1, h, (ramp, v - 1))
    return p


def notice():
    """On the end of the counter, where the queue for the bus can see it. Whoever wrote it had
    been asked once too often."""
    p = paper(30, 28, 'cream', 3)
    ink, red = ('petrol', 1), ('red', 2)
    p.art(6, 3, ['##...##', '###..##', '###..##', '####.##', '##.#.##', '##.#.##', '##.####', '##..###', '##..###', '##...##'], {'#': red})
    p.art(15, 2, ['.#####.', '#######', '##...##', '##...##', '##...##', '##...##', '##...##', '##...##', '#######', '.#####.'], {'#': red})
    hand(p, 3, 14, 'CHANGE', ink, 4)
    hand(p, 2, 21, 'FOR BUS', ink, 2)
    for x, y, w in ((0, 0, 4), (26, 0, 4), (0, 25, 3)):                        # brown tape; one corner has let go
        p.rect(x, y, w, 3, ('amber', 2)).rect(x, y, w, 1, ('amber', 3))
    p.rect(28, 25, 2, 3, ('cream', 1)).rect(29, 24, 1, 1, ('cream', 1))
    return p


def prices():
    p = paper(43, 42, 'cream', 2)
    ink = ('navy', 2)
    for i, (a, b) in enumerate((('COFFEE', '3.0'), ('CRISPS', '2.0'), ('SOCKS', '6.0'), ('BULB', '3.5'), ('ASKING', '0.0'))):
        y = 3 + i * 8
        hand(p, 2, y, a, ink if i < 4 else ('red', 2), i)
        p.text(30, y, b, ink if i < 4 else ('red', 2))
    return p


def timetable():
    p = paper(28, 38, 'bone', 3)
    p.rect(0, 0, 28, 9, ('navy', 2))
    p.text(2, 2, 'N12', ('amber', 3))
    p.rect(17, 3, 8, 1, ('navy', 5)).rect(17, 5, 6, 1, ('navy', 5))
    for j in range(8):
        for i in range(4):
            if (i, j) not in ((3, 6), (3, 7), (2, 7)):
                p.rect(2 + i * 6, 12 + j * 3, 4, 1, ('slate', 1 if i else 3))
    x, y = 13, 22                                                              # one time ringed in red
    p.rect(x, y, 6, 1, ('red', 2)).rect(x, y + 4, 6, 1, ('red', 2)).rect(x - 1, y + 1, 1, 3, ('red', 2)).rect(x + 6, y + 1, 1, 3, ('red', 2))
    return p


def postcard():
    p = paper(21, 15, 'cream', 3)
    p.rect(1, 1, 18, 5, ('water', 4)).rect(1, 6, 18, 3, ('water', 2)).rect(1, 9, 18, 1, ('water', 5)).rect(1, 10, 18, 3, ('amber', 4))
    p.rect(12, 2, 3, 2, ('amber', 5)).rect(4, 8, 5, 3, ('red', 3)).rect(6, 5, 1, 4, ('wood', 1)).rect(4, 5, 5, 1, ('leaf', 2)).rect(3, 6, 2, 1, ('leaf', 2)).rect(8, 6, 2, 1, ('leaf', 2))
    return p


def banknote(a, b):
    p = Pix(19, 9, (a, 3))
    p.frame(0, 0, 19, 9, (a, 4)).frame(1, 1, 17, 7, (a, 2))
    q = Pix(7, 5)
    q.disc(3.5, 2.5, 3.2, (b, 4), 2.6)
    p.blit(q, 6, 2)
    p.rect(9, 3, 1, 2, (a, 1)).text(2, 2, '5', (a, 1))
    return p


def drawing():
    """The bus, by somebody who had to be kept busy for ten minutes."""
    p = paper(26, 18, 'bone', 4)
    o = ('orange', 3)
    p.frame(3, 4, 19, 9, o).rect(4, 9, 17, 3, o)
    for x in (5, 9, 13, 17):
        p.rect(x, 6, 3, 2, ('water', 3))
    for x in (7, 17):
        q = Pix(5, 5)
        q.disc(2.5, 2.5, 2.4, ('slate', 1))
        q.px(2, 2, ('bone', 3))
        p.blit(q, x - 2, 11)
    p.rect(1, 16, 23, 1, ('slate', 3)).rect(23, 2, 1, 1, ('amber', 3)).rect(22, 1, 3, 1, ('amber', 3)).rect(23, 0, 1, 1, ('amber', 3))
    return p


def ticket_lottery():
    p = paper(12, 17, 'cream', 2)
    p.rect(0, 0, 12, 4, ('plum', 3))
    for j in range(4):
        for i in range(4):
            p.rect(1 + i * 3, 6 + j * 3, 1, 1, ('slate', 2))
    p.rect(4, 9, 1, 1, ('red', 3)).rect(3, 8, 3, 1, ('red', 3)).rect(3, 10, 3, 1, ('red', 3))
    return p


def sticky(a, b, ramp='amber', v=4):
    """a over b, three letters each, or four."""
    n = max(wide(a), wide(b)) + 4
    p = Pix(n, 19, (ramp, v))
    p.rect(0, 0, n, 2, (ramp, v - 1)).rect(0, 18, n, 1, (ramp, v - 1))
    hand(p, 2, 4, a, ('navy', 1), 3)
    hand(p, 2, 12, b, ('navy', 1), 8)
    return p


# ---------------------------------------------------------------- the sweets case

SWEETS = {
    'noor': ('navy', 'amber', 'bars'), 'tio': ('red', 'cream', 'twists'), 'lima': ('leaf', 'amber', 'rounds'), 'brisa': ('teal', 'mint', 'tubes'),
    'fofa': ('plum', 'cream', 'rounds'), 'gema': ('amber', 'wood', 'twists'), 'polar': ('water', 'bone', 'tubes'), 'caroco': ('wood', 'orange', 'bars'),
}


def sweet_front(a, b, w=17, h=6):
    p = Pix(w, h, (a, 2))
    p.rect(0, 0, w, 1, (a, 3)).rect(0, h - 2, w, 1, (b, 3))
    return p


def sweet_card(k, a, b, w=17, h=10):
    """Seen side-on at half width, so everything on it is wide and there is only one thing."""
    p = Pix(w, h, (a, 2))
    p.rect(0, 0, w, 1, (a, 4))
    i = list(SWEETS).index(k)
    if i % 4 == 0:
        p.rect(3, 3, 11, 2, (b, 4)).rect(3, 6, 7, 2, (b, 3))
    elif i % 4 == 1:
        p.disc(8.5, 5.4, 5.5, (b, 3), 3.6)
        p.rect(6, 4, 5, 3, (a, 3))
    elif i % 4 == 2:
        for x in range(0, w, 6):
            p.rect(x, 1, 3, h - 1, (b, 3))
    else:
        p.rect(2, 7, 13, 1, (b, 3)).rect(4, 5, 9, 2, (b, 3)).rect(6, 3, 5, 2, (b, 4))
    return p


def sweet_top(a, b, kind, w=17, h=9):
    p = Pix(w, h, (a, 0))
    for j in range(3):
        if kind == 'bars':
            for x in range(1, w - 2, 5):
                p.rect(x, j * 3, 4, 2, (a, 3)).rect(x, j * 3, 4, 1, (b, 3) if x % 2 else (a, 4))
        elif kind == 'tubes':
            p.rect(1, j * 3, w - 2, 2, (b, 3)).rect(1, j * 3 + 1, w - 2, 1, (a, 3))
            for x in range(3, w, 5):
                p.rect(x, j * 3, 1, 2, (a, 4))
        elif kind == 'rounds':
            for x in range(1 + j % 2, w - 1, 3):
                p.rect(x, j * 3, 2, 2, (b, 3)).px(x, j * 3, (b, 4))
        else:
            for x in range(1 + 2 * (j % 2), w - 2, 4):
                p.rect(x, j * 3, 3, 2, (a, 4)).px(x + 1, j * 3, (b, 4)).px(x, j * 3 + 1, (b, 2))
    return p


def sweets():
    out = {}
    for k, (a, b, kind) in SWEETS.items():
        out[k + '_front'], out[k + '_card'], out[k + '_top'] = sweet_front(a, b), sweet_card(k, a, b), sweet_top(a, b, kind)
        out[k + '_side'] = Pix(4, 4, (a, 1))
    return out


def jar(a, b, seed=0):
    """Round the outside of a jar: glass over boiled sweets, and a lid's worth of space."""
    p = Pix(28, 12, ('mint', 1))
    g = random.Random(seed)
    for j in range(3, 12):
        for i in range(0, 28, 2):
            c = g.choice(((a, 3), (a, 3), (b, 3), (a, 2)))
            p.rect(i + j % 2, j, 2, 1, c)
    for x in (3, 17):
        p.rect(x, 1, 1, 10, ('mint', 4))
    return p


def dim(p, k):
    """For things that glow by their own light in the engine: it adds the drawing to itself."""
    p.a[..., :3] = (p.a[..., :3] * k).astype('uint8')
    return p


def counter_sheet():
    a = dict(notice=notice(), prices=prices(), timetable=timetable(), postcard=postcard(), note_a=banknote('plum', 'cream'), note_b=banknote('leaf', 'bone'), drawing=drawing(), lottery=ticket_lottery(),
             use_hip=sticky('USE', 'HIP'), ring_ana=sticky('RING', 'ANA', 'mint', 3))
    for k, c in (('a', ('orange', 3)), ('b', ('leaf', 3)), ('c', ('cream', 3))):
        a['fruit_' + k] = Pix(4, 3, c)
        a['fruit_' + k].rect(1, 1, 2, 1, ('cream', 4) if k != 'c' else ('water', 2))
    return a


def sweets_sheet():
    """The case has its own light, so these are painted at two thirds and glow."""
    a = dict(jar_a=jar('red', 'cream', 1), jar_b=jar('leaf', 'amber', 2), lid=Pix(6, 6, ('red', 2)), tick=Pix(6, 3, ('amber', 3)))
    a['lid'].rect(1, 1, 4, 4, ('red', 3)).rect(1, 1, 3, 1, ('red', 4))
    a['tick'].rect(1, 1, 3, 1, ('slate', 1))
    a.update(sweets())
    return {k: dim(p, .68) for k, p in a.items()}


# ---------------------------------------------------------------- the wire rack

def ticket(seed=0, ramp='cream', v=3):
    """Printed by the wholesaler: a bar for the name, blocks for the price."""
    g = random.Random(seed)
    p = Pix(18, 7, (ramp, v))
    p.rect(1, 1, g.randint(7, 10), 1, ('slate', 2)).rect(1, 3, g.randint(5, 8), 1, ('slate', 3)).rect(12, 1, 5, 4, ('slate', 1)).rect(14, 2, 1, 2, (ramp, v)).rect(0, 6, 18, 1, (ramp, v - 1))
    return p


def one_each():
    """Lettered to be read in play: SOUTH."""
    p = paper(35, 8, 'putty', 4, lip=False)
    p.rect(0, 7, 35, 1, ('putty', 3))
    hand(p, 2, 1, 'ONE EACH', ('red', 1), 6)
    return p


def scrawl():
    p = paper(16, 11, 'amber', 4)
    p.text(1, 2, 'N', ('navy', 1))
    p.text(5, 3, 'E', ('navy', 1))
    double_u(p, 9, 3, ('navy', 1))
    return p


def talker():
    """The same from both sides, because it is seen from both."""
    p = Pix(17, 17)
    p.disc(8.5, 8.5, 8.4, ('orange', 2))
    p.disc(8.5, 8.1, 7.4, ('orange', 3))
    p.rect(7, 3, 3, 7, ('cream', 4)).rect(7, 12, 3, 2, ('cream', 4))
    return p


def liner():
    """A carton, slit and laid flat so small things stop falling through."""
    p = Pix(56, 47, ('putty', 3))
    g = random.Random(8)
    for i in range(0, 56, 2):
        p.rect(i, 0, 1, 47, ('putty', 3)).rect(i, g.randint(0, 40), 1, g.randint(4, 14), ('putty', 2) if g.random() < .3 else ('putty', 3))
    p.rect(0, 15, 56, 1, ('putty', 1)).rect(0, 16, 56, 1, ('putty', 4)).rect(41, 0, 1, 47, ('putty', 2))
    for x in (8, 22):                                                          # this way up, once
        p.rect(x + 3, 22, 2, 12, ('red', 1)).rect(x + 1, 24, 6, 2, ('red', 1)).rect(x + 2, 23, 4, 1, ('red', 1)).rect(x, 26, 8, 1, ('red', 1))
    p.rect(6, 36, 26, 2, ('red', 1))
    p.rect(0, 0, 56, 1, ('putty', 5)).rect(0, 46, 56, 1, ('putty', 1))
    return p


def gone():
    """Hung in a place when the last one has been sold. Orange, because it needs somebody."""
    p = Pix(25, 12, ('orange', 3))
    p.rect(0, 0, 25, 1, ('orange', 4)).rect(0, 11, 25, 1, ('orange', 1)).rect(24, 1, 1, 10, ('orange', 2))
    hand(p, 3, 4, 'EMPTY', ('petrol', 0), 11)
    p.rect(11, 0, 3, 2, ('slate', 4))
    return p


def crushed():
    """The inside of a display tray once everything has been taken out of it."""
    p = Pix(40, 24, ('putty', 3))
    p.rect(0, 0, 40, 2, ('putty', 1)).rect(0, 0, 2, 24, ('putty', 2)).rect(0, 22, 40, 2, ('putty', 4)).rect(26, 2, 1, 20, ('putty', 2)).rect(27, 2, 1, 20, ('putty', 4))
    for x, y in ((5, 6), (13, 6), (5, 14), (13, 14), (31, 9)):
        p.frame(x, y, 6, 6, ('putty', 2))
    return p


def rack_sheet():
    a = {f'ticket_{i}': ticket(i, *(('cream', 3) if i != 2 else ('amber', 4))) for i in range(4)}
    a.update(one_each=one_each(), scrawl=scrawl(), liner=liner(), gone=gone(), crushed=crushed(), card=Pix(6, 6, ('putty', 3)), card_dark=Pix(6, 6, ('putty', 1)))
    return a


# ---------------------------------------------------------------- the glass fridge

GASPAR = {'G': ['.###', '#...', '#...', '#.##', '#..#', '#..#', '.###'], 'A': ['.##.', '#..#', '#..#', '####', '#..#', '#..#', '#..#'], 'S': ['.###', '#...', '#...', '.##.', '...#', '...#', '###.'],
          'P': ['###.', '#..#', '#..#', '###.', '#...', '#...', '#...'], 'R': ['###.', '#..#', '#..#', '###.', '#.#.', '#..#', '#..#']}


def gaspar(p, x, y, c, shade=None):
    """The maker's lettering. Lemonade since before the terminus had a roof."""
    for ch in 'GASPAR':
        if shade:
            p.art(x + 1, y + 1, GASPAR[ch], {'#': shade})
        p.art(x, y, GASPAR[ch], {'#': c})
        x += 5
    return x


def lemon(p, x, y):
    return p.art(x, y, ['      gg ', '  yyyygG ', ' yYYyyyy ', 'yYYyyyyyo', 'yyyyyyyyo', ' yyyyyyo ', '  yyooo  '],
                 {'y': ('amber', 3), 'Y': ('amber', 5), 'o': ('amber', 2), 'g': ('leaf', 3), 'G': ('leaf', 2)})


def header():
    """Lit from behind by two tubes, one of them tired. SOUTH."""
    p = Pix(45, 12, ('cream', 3))
    for x in range(45):
        v = 3 if x < 27 else 2                                                  # the tired end
        p.rect(x, 0, 1, 12, ('cream', v))
        if 24 <= x < 27:
            for y in range(12):
                if (x + y) % 2:
                    p.px(x, y, ('cream', 2))
    p.rect(0, 0, 45, 1, ('cream', 1)).rect(0, 11, 45, 1, ('cream', 1)).rect(0, 10, 45, 1, ('leaf', 3))
    lemon(p, 2, 2)
    gaspar(p, 13, 2, ('teal', 1))
    p.rect(38, 11, 4, 1, ('wood', 1)).px(40, 10, ('wood', 1))                    # what flies do in light boxes
    return p


def header_side():
    """Only the lemon: at the width a side is seen, letters fall apart and a lemon does not."""
    p = Pix(44, 12, ('cream', 2))
    p.rect(0, 0, 44, 1, ('cream', 1)).rect(0, 11, 44, 1, ('cream', 1)).rect(0, 10, 44, 1, ('leaf', 3))
    for x in (0, 28):
        p.rect(x + 2, 4, 12, 3, ('leaf', 2)).rect(x + 2, 4, 12, 1, ('leaf', 3))
    return lemon(p, 17, 2)


def kick_here():
    """The arrow points at the place."""
    p = paper(17, 12, 'cream', 3)
    p.text(1, 1, 'KICK', ('petrol', 1))
    p.rect(3, 9, 11, 1, ('red', 2)).rect(12, 8, 1, 3, ('red', 2)).rect(11, 7, 1, 1, ('red', 2)).rect(11, 11, 1, 1, ('red', 2))
    p.rect(5, 0, 7, 1, ('amber', 2))
    return p


def warning():
    p = Pix(9, 8, ('amber', 3))
    p.art(0, 0, ['    #    ', '   #.#   ', '   #.#   ', '  #.#.#  ', '  #.#.#  ', ' #.....# ', ' #..#..# ', '#########'], {'#': ('slate', 0), '.': ('amber', 3)})
    p.rect(0, 0, 3, 3, ('cream', 3)).rect(6, 0, 3, 3, ('cream', 3)).rect(0, 3, 2, 2, ('cream', 3)).rect(7, 3, 2, 2, ('cream', 3)).px(0, 5, ('cream', 3)).px(8, 5, ('cream', 3)).px(0, 6, ('cream', 3)).px(8, 6, ('cream', 3))
    return p


def plate():
    p = Pix(9, 6, ('slate', 4))
    p.rect(0, 0, 9, 1, ('slate', 5)).rect(1, 2, 6, 1, ('slate', 1)).rect(1, 4, 4, 1, ('slate', 2)).px(8, 5, ('slate', 2))
    return p


def dial():
    p = Pix(9, 9)
    p.disc(4.5, 4.5, 4.5, ('slate', 1))
    p.disc(4.5, 4.5, 3.6, ('cream', 3))
    p.rect(2, 2, 1, 1, ('water', 3)).rect(1, 4, 1, 1, ('water', 3)).rect(6, 2, 1, 1, ('red', 3)).line(4, 4, 6, 3, ('red', 2)).px(4, 4, ('slate', 0))
    return p


def door_glass():
    """What is on the glass: a wipe, wet, a sticker, PULL. Stickers stay in the bottom seven
    rows: from the play camera everything above that is in front of something for sale."""
    w, h = 37, 43
    p = Pix(w, h, ('mint', 3))
    p.a[..., 3] = 18
    g = random.Random(5)
    c = lambda n, a: (*[int(v) for v in bytes.fromhex(('b6e4c5', 'd6f3de', 'effdf2')[n])], a)
    for y in range(h):                                                         # the ceiling, twice
        for x in range(w):
            d = x + y * .62
            if 22 <= d < 28 or 31 <= d < 33:
                p.a[y, x] = c(2, 46)
    for i in range(16):                                                        # somebody's sleeve
        for j in range(3):
            y, x = int(15 + j * 2 + (i - 8) ** 2 * .05), 11 + i
            p.a[y, x] = c(1, 74 if (i * 7 + j * 3) % 5 else 40)
    top = [32 + round(3 * abs(((x * .15) % 2) - 1) + g.uniform(-1, 1)) for x in range(w)]
    for x in range(w):                                                         # condensation, thicker lower down
        for y in range(top[x], h):
            p.a[y, x] = c(1, 70 + int(9 * (y - top[x])))
    for x in (3, 8, 13, 19, 24, 32, 35):                                       # and where it has run
        y0 = top[x] + g.randint(0, 3)
        p.a[y0:h, x] = c(0, 26)
        p.a[h - 1 - g.randint(0, 3), x] = c(2, 190)
    s = Pix(19, 7, ('teal', 2))
    s.rect(0, 0, 19, 1, ('teal', 4))
    for i, ch in enumerate(('####', '#..#', '####', '#...', '#...'), 1):        # a square P: a round one is read as F
        s.art(1, i, [ch.replace('.', ' ')], {'#': ('cream', 4)})
    s.text(6, 1, 'ULL', ('cream', 4))
    p.a[35:42, 17:36] = s.a
    r = Pix(11, 9)
    r.disc(5.5, 4.5, 5.4, ('cream', 4), 4.4)
    lemon(r, 1, 1)
    m = r.a[..., 3] > 0
    p.a[33:42, 1:12][m] = r.a[m]
    p.a[33:35, 8:11] = c(1, 60)                                                # a corner of it picked off
    return p


def side_glass():
    w, h = 21, 50
    p = Pix(w, h, ('mint', 3))
    p.a[..., 3] = 18
    for y in range(h):
        for x in range(w):
            if 14 <= x + y * .5 < 19 or 21 <= x + y * .5 < 22:
                p.a[y, x] = (*bytes.fromhex('effdf2'), 40)
            if y > 44:
                p.a[y, x] = (*bytes.fromhex('d6f3de'), 60 + 8 * (y - 44))
    return p


def fridge_sheet():
    a = {f'ticket_{i}': ticket(i + 7) for i in range(3)}
    a.update(kick=kick_here(), warning=warning(), plate=plate(), dial=dial(), gone=gone(), crushed=crushed(), card=Pix(6, 6, ('putty', 3)), card_dark=Pix(6, 6, ('putty', 1)))
    return a


# ---------------------------------------------------------------- the freezer

def deck():
    """Stencilled on when it still went to sea every night at half past ten."""
    p = Pix(26, 7)
    for i, ch in enumerate('DECK 3'):
        q = Pix(3, 5)
        q.text(0, 0, ch, ('bone', 3))
        p.blit(q, 1 + i * 4, 1)
    return p


def not_a_seat():
    p = paper(23, 17, 'cream', 3)
    hand(p, 3, 3, 'NOT A', ('petrol', 1), 3)
    hand(p, 4, 10, 'SEAT', ('red', 2), 5)
    p.rect(8, 0, 6, 2, ('amber', 2)).rect(8, 0, 6, 1, ('amber', 3))
    return p


def dial_cold():
    p = Pix(12, 12)
    p.disc(5.5, 5.5, 5.4, ('slate', 1)).disc(5.5, 5.5, 4.2, ('bone', 4))
    p.rect(2, 7, 3, 2, ('water', 2)).line(5, 6, 3, 4, ('red', 2)).px(5, 6, ('slate', 0))
    return p


def buttons():
    """Seven kinds of hot drink, once. The canteen's engineer taped over what had run out, and
    then there was no canteen."""
    p = Pix(24, 34, ('slate', 1))
    p.rect(0, 0, 24, 1, ('slate', 3)).rect(0, 33, 24, 1, ('slate', 0))
    for i in range(6):
        y = 2 + i * 5
        p.rect(2, y, 14, 4, ('bone', 2)).rect(2, y + 3, 14, 1, ('bone', 0)).rect(4, y + 1, (8, 6, 9, 5, 8, 7)[i], 1, ('slate', 1))
        p.disc(20, y + 1.5, 1.6, ('slate', 3))
        if i != 1:
            p.rect(1, y + (i % 2), 21, 3, ('amber', 2)).rect(1, y + (i % 2), 21, 1, ('amber', 3))
    p.disc(20, 8.5, 2, ('leaf', 4)).px(20, 8, ('leaf', 5))
    return p


def no_tea():
    """There is a button for it."""
    p = paper(17, 18, 'cream', 3)
    hand(p, 5, 3, 'NO', ('red', 2), 6)
    hand(p, 3, 11, 'TEA', ('petrol', 1), 9)
    p.rect(6, 0, 5, 2, ('amber', 2)).rect(6, 0, 5, 1, ('amber', 3))
    return p


def fascia():
    """Orange enamel. The canteen's cup is on it, and its steam has been picked at."""
    p = Pix(42, 12, ('orange', 3))
    p.rect(0, 0, 42, 1, ('orange', 4)).rect(0, 11, 42, 1, ('orange', 2))
    p.rect(11, 1, 22, 6, ('slate', 0)).rect(11, 6, 22, 1, ('orange', 1)).disc(35.8, 3.7, 3.2, ('slate', 0))      # behind the bar and the lamp, or nobody sees them
    p.art(2, 2, ['  ##  ', ' #  # ', '######  ', '########', '###### #', '########', ' ####   '], {'#': ('cream', 3)})
    return p


def sugar():
    p = Pix(12, 9, ('bone', 3))
    for i in range(4):
        p.rect(i * 3, 0, 2, 7, (('bone', 4), ('red', 3), ('bone', 4), ('water', 3))[i]).rect(i * 3 + 2, 0, 1, 7, ('slate', 2))
    p.rect(0, 7, 12, 2, ('slate', 3))
    return p


def coffee_sheet():
    return dict(buttons=buttons(), tea=no_tea(), sugar=sugar(), plate=plate(), cups=cups(), cups_top=cups_top())


def this_way_up():
    """Two arrows and a line. The crate under it stands on its head, so they point at the floor."""
    p = Pix(15, 11)
    for x in (0, 8):
        p.art(x, 0, ['  ###  ', '  ###  ', '  ###  ', '  ###  ', '#######', ' ##### ', '  ###  ', '   #   '], {'#': ('navy', 1)})
    return p


def fruit_mark():
    """Whose crate it was: a quince, and a name nobody can place."""
    p = Pix(24, 5)
    p.art(0, 0, ['   # ', ' ### ', '#####', '#####', ' ### '], {'#': ('leaf', 2)})
    p.text(8, 0, 'OLGA', ('leaf', 2))
    return p


def price_card():
    p = Pix(18, 11, ('amber', 3))
    p.rect(0, 0, 18, 1, ('amber', 4)).rect(0, 10, 18, 1, ('amber', 2)).rect(2, 2, 14, 2, ('petrol', 1)).rect(4, 5, 10, 4, ('petrol', 1)).rect(6, 6, 2, 2, ('amber', 3)).rect(10, 6, 2, 2, ('amber', 3))
    return p


def straw():
    """Wood wool: curls of it, over what is left of a newspaper."""
    p = Pix(46, 42, '#7d6334')
    g = random.Random(21)
    for _ in range(70):
        x, y, r = g.uniform(0, 46), g.uniform(0, 42), g.uniform(2, 5)
        a, c = g.uniform(0, 6.3), g.choice(('#5f4a26', '#a98849', '#c9a263', '#c9a263', '#e0c284'))
        for k in range(9):
            b = a + k * .25
            p.px(int(x + r * math.cos(b)), int(y + r * .7 * math.sin(b)), c)
    return p


def stand_sheet():
    return dict(price=price_card(), gone=gone(), straw=straw())


def hot_dogs():
    """Painted by whoever sold them out of a car park on Saturdays."""
    p = Pix(33, 21, ('cream', 3))
    p.frame(0, 0, 33, 21, ('red', 2))
    loud(p, 3, 2, 'HOT', ('red', 2), 2, 2)
    p.art(26, 3, [' # ', '# #', '# #', ' # ', ' # '], {'#': ('orange', 3)})
    for i, ch in enumerate('DOGS'):
        q = Pix(3, 5)
        q.text(0, 0, ch, ('petrol', 1))
        p.blit(q, 3 + i * 4, 14)
    p.art(20, 14, ['  #######  ', ' ######### ', '###########', ' ######### '], {'#': ('amber', 2)}).rect(21, 15, 9, 1, ('red', 3))
    return p


def stripes(w, h, a=('red', 2), b=('cream', 3), k=6):
    p = Pix(w, h)
    for i in range(0, w, k):
        p.rect(i, 0, k, h, a if i // k % 2 == 0 else b)
        r = a if i // k % 2 == 0 else b
        p.rect(i, h - 2, k, 1, (r[0], r[1] - 1))
    return p


def grill_glass():
    p = Pix(40, 18)
    p.a[:] = (200, 225, 205, 16)
    for i in range(18):
        for x in (6, 7, 8, 24):
            if 0 <= x + i // 2 < 40:
                p.a[i, x + i // 2] = (240, 255, 240, 44)
    g = random.Random(4)
    for _ in range(26):                          # fat
        p.a[g.randrange(8, 18), g.randrange(40)] = (225, 190, 120, 90)
    p.a[0] = p.a[-1] = (230, 250, 235, 120)
    return p


def grill_sheet():
    return dict(sign=hot_dogs(), gone=gone(), plate=plate(), permit=permit())


def permit():
    """To stand in the car park, for a season long over."""
    p = Pix(9, 13, ('water', 1))
    p.frame(0, 0, 9, 13, ('bone', 3)).art(3, 2, ['###', '# #', '# #', '###', '#  ', '#  '], {'#': ('bone', 4)}).rect(2, 9, 5, 2, ('amber', 3))
    return p


def fire():
    """The bucket's. Four letters, stencilled."""
    p = Pix(17, 5)
    p.text(1, 0, 'FIRE', ('cream', 3))
    return p


def shade_cloth():
    """The lamp's shade, lit from inside: pleats, a hot middle, a scorch nobody mentions."""
    W, high = 96, 24
    p = Pix(W, high)
    r = [(0x7a, 0x3c, 0x10), (0xb8, 0x66, 0x1c), (0xe2, 0x98, 0x36), (0xf7, 0xc4, 0x66), (0xff, 0xe6, 0xa4)]
    for y in range(high):
        for x in range(W):
            v = 3.6 - abs(y - 13) / 13 * 1.5 - (.75 if x % 6 == 0 else .3 if x % 6 == 5 else 0)
            if y < 2 or y > high - 3:
                v = 1.0 if y in (1, high - 2) else 1.7
            d = ((x - 8) / 3.4) ** 2 + ((y - 15) / 3.2) ** 2
            v -= max(0, 1.5 - d) * 1.1
            p.a[y, x] = (*r[int(max(0, min(4, v + .5)))], 255)
    return p


def one_coin():
    p = Pix(9, 9, ('cream', 3))
    p.frame(0, 0, 9, 9, ('red', 1)).disc(4, 4, 2.8, ('amber', 3)).art(3, 2, [' # ', '## ', ' # ', ' # ', '###'], {'#': ('red', 1)})
    return p


def brass_plate():
    p = Pix(14, 6, ('amber', 2))
    p.rect(0, 0, 14, 1, ('amber', 3)).rect(0, 5, 14, 1, ('amber', 1)).rect(2, 2, 9, 1, ('wood', 1)).rect(3, 4, 6, 1, ('wood', 1))
    return p


def decor_sheet():
    return dict(coin=one_coin(), brass=brass_plate())


TALL = dict(N='#   # ##  # ##  # # # # #  ## #  ## #   #', E='##### #     #     ####  #     #     #####', A=' ###  #   # #   # ##### #   # #   # #   #',
            R='####  #   # #   # ####  # #   #  #  #   #', L='#     #     #     #     #     #     #####', Y='#   # #   #  # #   #     #     #     #  ',
            P='####  #   # #   # ####  #     #     #    ', H='#   # #   # #   # ##### #   # #   # #   #', O=' ###  #   # #   # #   # #   # #   #  ### ',
            T='#####   #     #     #     #     #     #  ', S=' #### #     #      ###      #     # #### ')


def tall(p, x, y, words, c):
    """Sign writer's capitals, five by seven."""
    for ch in words:
        g = TALL[ch]
        p.art(x, y, [g[i * 6:i * 6 + 5].ljust(5) for i in range(7)], {'#': c})
        x += 6
    return x


def stop_flag():
    """The stop outside, for fish."""
    p = Pix(7, 7, ('orange', 3))
    p.text(2, 1, '4', ('cream', 4))
    return p


def struck():
    """A price, and somebody who thought better of it."""
    p = Pix(18, 11, ('amber', 3))
    p.rect(0, 0, 18, 1, ('amber', 4)).rect(0, 10, 18, 1, ('amber', 2)).text(3, 3, '180', ('petrol', 1))
    for x in range(1, 17):
        p.px(x, 8 - x * 6 // 17, ('red', 3)).px(x, 9 - x * 6 // 17, ('red', 2))
    return p


def deep():
    """The roll of sea that goes behind a tank: always bluer than any sea."""
    W, high = 86, 27
    p = Pix(W, high)
    for y in range(high):
        p.rect(0, y, W, 1, ('#1f6f96', '#1c6289', '#17527a', '#13426a', '#0f3459')[min(4, y * 5 // high)])
    g = random.Random(6)
    for x0, r in ((8, 9), (30, 6), (52, 11), (76, 8)):
        p.disc(x0, high + 1, r, '#0c2947', ry=r * .8)
    for x in (3, 18, 24, 41, 63, 68, 83):
        top = g.randrange(6, 16)
        for y in range(top, high):
            p.px(x + int(1.4 * math.sin(y * .7 + x)), y, '#0e3a4e')
    return p


def titles():
    """What is in it. All three sides."""
    p = Pix(27, 9, ('bone', 3))
    for i, c in enumerate(('red', 'navy', 'leaf')):
        p.rect(i * 9 + 1, 1, 7, 7, ('bone', 4)).rect(i * 9 + 1, 1, 7, 2, (c, 2)).rect(i * 9 + 2, 4, 5, 1, ('slate', 2)).rect(i * 9 + 2, 6, 3 + i % 2, 1, ('slate', 3))
    return p


def lull():
    """The jukebox's make. Every record it has is a slow one."""
    p = Pix(23, 7, ('slate', 0))
    p.rect(0, 0, 23, 1, ('amber', 2)).rect(0, 6, 23, 1, ('amber', 1))
    for i, ch in enumerate('LULL'):
        p.text(2 + i * 5 + (i > 0), 1, ch, ('amber', 4))
    return p


def nearly():
    """The claw machine's name. Lit from behind."""
    p = Pix(39, 11, '#ffd66b')
    p.rect(0, 0, 39, 1, '#e08a1e').rect(0, 10, 39, 1, '#e08a1e').rect(0, 0, 1, 11, '#e08a1e').rect(38, 0, 1, 11, '#e08a1e')
    tall(p, 2, 2, 'NEARLY', '#8c1f3c')
    return p


def push():
    p = Pix(17, 7, ('slate', 1))
    p.text(1, 1, 'PUSH', ('bone', 3))
    return p


def photos():
    p = Pix(86, 11, '#ffe9b8')
    p.rect(0, 0, 86, 1, '#c96a24').rect(0, 10, 86, 1, '#c96a24')
    x = tall(p, 4, 2, 'PHOTOS', '#43204f')
    p.disc(x + 6.5, 5.5, 3.4, '#c96a24').disc(x + 6.5, 5.5, 1.6, '#fff8e4')
    p.text(x + 14, 3, '4 A COIN', '#8c1f3c')
    return p


CAT = {'o': '#e8963c', 's': '#b8621c', 'c': '#fff0dc', 'k': '#2a1a14', 'n': '#d86f6f'}


def strip():
    """Four pictures of somebody who would not sit still. Comes out of the slot like this."""
    p = Pix(13, 45, ('bone', 4))
    back = (('water', 2), ('water', 2), ('water', 2), ('water', 2))
    cats = (
        ['s.....s', 'os...so', 'ooososo', 'okosoko', 'occncco', '.occco.', 'ooooooo', 'ooooooo'],
        ['.......', 's.....s', 'os...so', 'ooososo', 'osososo', 'occncco', '.occco.', 'ooooooo'],
        ['...s..s', '...osso', '...oook', '..ooooc', '.oooooo', 'soosooo', 'oosooso', 'oosooso'],
        ['.......', '.......', '.......', 'oo.....', '.so....', '..o....', '..os...', '..oo...'])
    for i, c in enumerate(cats):
        y = 1 + i * 11
        p.rect(1, y, 11, 10, back[i])
        p.art(3, y + 2, c, CAT)
    return p


def lively_sheet():
    return dict(stop=stop_flag(), struck=struck(), deep=deep(), titles=titles(), lull=lull(), push=push(), strip=strip(), coin=one_coin(), plate=plate())


def freezer_sheet():
    a = {f'ticket_{i}': ticket(i + 21) for i in range(3)}
    a.update(deck=deck(), seat=not_a_seat(), dial=dial_cold(), warning=warning(), plate=plate(), gone=gone())
    return a


# ---------------------------------------------------------------- the crate and the trolley

# Bottle yellow after twenty summers on loading bays.
YELLOW = ['#4d3514', '#7f5a1f', '#b0832f', '#d0a548', '#e2c06b', '#efd9a0']


def crate_long(worn=False):
    """Six letters fill it from post to post, so they are as small as the crate makes them."""
    p = Pix(25, 7, YELLOW[3])
    p.rect(0, 0, 25, 1, YELLOW[4]).rect(0, 6, 25, 1, YELLOW[2])
    p.text(1, 1, 'GASPAR', ('leaf', 1))
    if worn:
        for x, y, w in ((13, 4, 7), (15, 5, 5)):
            p.rect(x, y, w, 1, YELLOW[4])
    return p


def crate_short():
    p = Pix(20, 7, YELLOW[3])
    p.rect(0, 0, 20, 1, YELLOW[4]).rect(0, 6, 20, 1, YELLOW[2])
    p.art(5, 0, ['      ## ', '  #####  ', ' ####### ', '######## ', '######## ', ' ######  ', '  ####   '], {'#': ('leaf', 1)})
    return p


def crate_floor():
    """What the wet floor sees of it: a grid of ribs."""
    p = Pix(32, 22, YELLOW[1])
    for x in range(0, 32, 5):
        p.rect(x, 0, 1, 22, YELLOW[3])
    for y in range(0, 22, 5):
        p.rect(0, y, 32, 1, YELLOW[3])
    return p.frame(0, 0, 32, 22, YELLOW[2])


def goods():
    """Nothing in a stock crate may look like a product: it might be about to become any of them."""
    a = {}
    b = Pix(12, 17, ('putty', 3))
    b.rect(0, 0, 12, 1, ('putty', 4)).rect(5, 0, 2, 17, ('amber', 2)).rect(5, 0, 2, 1, ('amber', 3)).rect(2, 10, 3, 4, ('slate', 1)).rect(8, 11, 3, 1, ('slate', 1)).rect(8, 13, 2, 1, ('slate', 1))
    a['box_a'] = b
    b = Pix(12, 11, ('putty', 4))
    b.rect(5, 0, 2, 11, ('amber', 3)).rect(0, 5, 5, 1, ('putty', 2)).rect(7, 5, 5, 1, ('putty', 2))
    a['box_a_top'] = b
    b = Pix(10, 14, ('bone', 3))
    b.rect(0, 0, 10, 1, ('bone', 4)).rect(0, 4, 10, 4, ('teal', 2)).rect(2, 5, 6, 1, ('bone', 4)).rect(2, 10, 5, 1, ('slate', 3)).rect(2, 12, 3, 1, ('slate', 3))
    a['box_b'] = b
    b = Pix(10, 9, ('bone', 3))
    b.rect(0, 4, 10, 1, ('bone', 2)).rect(0, 0, 3, 9, ('teal', 3)).rect(6, 2, 2, 1, ('slate', 3))
    a['box_b_top'] = b
    b = Pix(13, 12, ('navy', 3))
    for x in range(0, 13, 4):
        b.rect(x, 1, 3, 10, ('navy', 4)).rect(x, 1, 1, 10, ('navy', 5))
    b.rect(0, 0, 13, 1, ('navy', 5)).rect(2, 3, 1, 5, ('water', 5)).rect(9, 2, 1, 7, ('water', 4)).rect(0, 7, 13, 2, ('orange', 2))
    a['wrap'] = b
    b = Pix(13, 9, ('navy', 4))
    for x in range(1, 13, 4):
        for y in (1, 5):
            b.rect(x, y, 2, 2, ('navy', 5))
    b.line(1, 7, 6, 2, ('water', 5)).line(8, 6, 11, 3, ('water', 4))
    a['wrap_top'] = b
    b = Pix(9, 17, ('wood', 4))
    b.rect(0, 0, 9, 3, ('wood', 5)).rect(0, 3, 9, 1, ('wood', 3)).rect(2, 3, 1, 14, ('wood', 3)).rect(6, 6, 1, 11, ('wood', 3)).rect(3, 9, 3, 4, ('red', 2))
    a['bag'] = b
    b = Pix(9, 10, ('plum', 2))
    b.rect(0, 0, 9, 1, ('plum', 3)).rect(1, 3, 7, 3, ('plum', 4)).rect(2, 4, 5, 1, ('plum', 1)).rect(1, 8, 4, 1, ('plum', 4))
    a['box_c'] = b
    b = Pix(9, 8, ('plum', 3))
    b.rect(0, 3, 9, 1, ('plum', 2)).rect(2, 5, 4, 1, ('plum', 5))
    a['box_c_top'] = b
    b = Pix(8, 14, ('leaf', 1))
    b.rect(2, 0, 1, 14, ('leaf', 3)).rect(5, 0, 2, 14, ('leaf', 0)).rect(0, 5, 8, 5, ('cream', 2)).rect(1, 6, 4, 2, ('amber', 3))
    a['bottle'] = b
    a['cap'] = Pix(4, 4, ('red', 2))
    return a


def crate_sheet():
    return {'long': crate_long(), 'long_worn': crate_long(True), 'short': crate_short(), 'floor': crate_floor(), **goods()}


def luggage():
    """The trolley is the terminus's own, and not for this."""
    p = Pix(31, 15, ('petrol', 1))
    p.frame(0, 0, 31, 15, ('slate', 4))
    p.text(2, 2, 'LUGGAGE', ('cream', 3))
    p.text(8, 9, 'ONLY', ('cream', 3))
    p.rect(24, 9, 4, 2, ('slate', 3)).rect(1, 13, 5, 1, ('slate', 3))
    for x, y in ((1, 1), (29, 1), (1, 13), (29, 13)):
        p.px(x, y, ('slate', 5))
    return p


def crew():
    """The same foundry as the trolley's plate: the terminus had one left over. It is as wide
    as what shows of the gate beside a raised flap. GATE. STAFF came out as STAPP."""
    p = Pix(19, 15, ('petrol', 1))
    p.rect(0, 0, 19, 1, ('slate', 4)).rect(0, 14, 19, 1, ('slate', 3))
    p.text(1, 2, 'CRE', ('cream', 3))
    double_u(p, 13, 2, ('cream', 3))
    p.text(2, 8, 'ONLY', ('cream', 3))
    return p


def stock_only():
    """On the clerk's side somebody has put that right with two strips of tape. This side
    leans towards the camera, so it has room for twelve rows and no more."""
    p = Pix(31, 12, ('petrol', 1))
    p.rect(1, 0, 28, 7, ('amber', 4)).rect(1, 6, 28, 1, ('amber', 2)).rect(0, 1, 1, 4, ('amber', 4)).rect(29, 2, 1, 4, ('amber', 4))
    p.text(6, 1, 'STOCK', ('navy', 1))                                       # SHOP came out as SHOA
    p.text(8, 7, 'ONLY', ('cream', 3))
    return p


def bagtag():
    """Somebody's suitcase once went the wrong way."""
    p = Pix(7, 11, ('wood', 5))
    p.rect(0, 0, 1, 1, ('wood', 3)).rect(6, 0, 1, 1, ('wood', 3)).rect(3, 1, 1, 1, ('orange', 3)).rect(1, 4, 5, 1, ('slate', 1)).rect(1, 6, 3, 1, ('slate', 1)).rect(1, 9, 5, 1, ('red', 2))
    return p


# ---------------------------------------------------------------- behind the till

def rota():
    """Days have gaps in them. Nights do not. Tall letters, because this wall is seen so far from
    the side that every two texels the row steps down one, and short ones come apart."""
    p = Pix(22, 17, ('cream', 3))
    p.rect(21, 0, 1, 17, ('cream', 2)).rect(0, 16, 22, 1, ('cream', 2))
    x = 1
    for rows in (GASPAR['R'], ['.##.', '#..#', '#..#', '#..#', '#..#', '#..#', '.##.'], ['#####'] + ['..#..'] * 6, GASPAR['A']):
        p.art(x, 1, rows, {'#': ('petrol', 0)})
        x += len(rows[0]) + 1
    for i in range(10):
        x = 1 + i * 2
        if i not in (2, 6, 9):
            p.rect(x, 9, 2, 2, ('mint', 1 + i % 2))
        p.rect(x, 12, 2, 3, ('navy', 3 + i % 2))
    return p


def cctv():
    """Bay 4, from a camera nobody has cleaned since the wasps. There is never anyone on it."""
    p = Pix(20, 16, '#1d2a2a')
    p.rect(0, 0, 20, 5, '#101a1a').rect(0, 9, 20, 7, '#33443f').rect(0, 9, 20, 1, '#5b7168')
    p.rect(3, 2, 1, 8, '#6d857b').rect(3, 2, 4, 1, '#6d857b').rect(6, 3, 2, 1, '#dff3e4').rect(5, 11, 5, 1, '#6d857b').rect(4, 12, 7, 1, '#566b63')
    p.rect(12, 5, 7, 5, '#26362f').rect(12, 4, 8, 1, '#7d968b').rect(13, 7, 3, 2, '#4c6058')
    p.rect(0, 14, 20, 1, '#8da69a').rect(1, 1, 5, 1, '#a9c2b5')
    return p


def cups():
    """The cups stand beside it. From the bigger shops CUPS came out as CUES."""
    p = Pix(17, 12, ('putty', 3))
    p.rect(0, 0, 17, 1, ('putty', 4)).rect(0, 11, 17, 1, ('putty', 2)).text(1, 4, 'LIDS', ('navy', 1))
    return p


def cups_top():
    p = Pix(17, 12, ('putty', 4))
    p.rect(0, 5, 17, 2, ('amber', 2)).rect(0, 5, 17, 1, ('amber', 3))
    return p


def grille():
    """The front of a desk fan. Cut out, because it is round and nobody will count the wires."""
    p = Pix(24, 24)
    for y in range(24):
        for x in range(24):
            r, a = math.hypot(x - 11.5, y - 11.5), math.atan2(y - 11.5, x - 11.5)
            if 10.4 < r < 12:
                p.px(x, y, ('bone', 4 if y < 12 else 2))
            elif 6.4 < r < 7.4 or (3 < r < 11 and abs(math.sin(a * 4)) * r < .75):
                p.px(x, y, ('bone', 2))
            elif r < 3.3:
                p.px(x, y, ('orange', 3) if r < 1.8 else ('bone', 3))
    return p


def gone_folded():
    """The same card, folded so that it stands on a shelf by itself."""
    p = Pix(17, 9, ('orange', 3))
    p.rect(0, 0, 17, 1, ('orange', 4)).rect(0, 8, 17, 1, ('orange', 2)).text(1, 2, 'GONE', ('slate', 0))
    return p


def hold_tight():
    """Off the same bus as the rack."""
    p = Pix(21, 14, ('teal', 1))
    p.rect(0, 0, 21, 1, ('teal', 3)).rect(0, 13, 21, 1, ('teal', 0))
    p.text(3, 1, 'HOLD', ('cream', 3))
    p.text(1, 8, 'TIGHT', ('cream', 3))
    p.rect(0, 0, 2, 1, ('wood', 2)).rect(19, 13, 2, 1, ('wood', 2))
    return p


def bell_push():
    p = Pix(8, 8)
    p.disc(4, 4, 4, ('slate', 4)).disc(4, 4, 2.9, ('red', 2)).disc(4, 4, 1.8, ('red', 3))
    return p.px(3, 2, ('red', 5))


def backbar_sheet():
    a = {f'ticket_{i}': ticket(i + 21) for i in range(2)}
    a.update(rota=rota(), cups=cups(), cups_top=cups_top(), hold=hold_tight(), bell=bell_push(), gone=gone_folded(), crushed=crushed(), card=Pix(6, 6, ('putty', 3)), card_dark=Pix(6, 6, ('putty', 1)), cup=Pix(4, 4, ('bone', 4)))
    return a


if __name__ == '__main__':
    art = {**counter_sheet(), **sweets_sheet(), **rack_sheet(), 'talker': talker(), **fridge_sheet(), 'header': header(), 'header_side': header_side(), 'door': door_glass(), 'side': side_glass(), **crate_sheet(), 'lug': luggage(), 'lug_shop': stock_only(), 'bagtag': bagtag(), **backbar_sheet(), 'cctv': cctv(), 'grille': grille()}
    W, x, y, row = 300, 2, 2, 0
    sheet = Pix(W, 200, ('petrol', 1))
    for k in sorted(art, key=lambda k: -art[k].h):
        p = art[k]
        if x + p.w > W:
            x, y, row = 2, y + row + 2, 0
        sheet.blit(p, x, y)
        x, row = x + p.w + 2, max(row, p.h)
    sheet.big(4).save(sys.argv[1])
