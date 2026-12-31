"""What is written on the bus and at the stop. Capitals three by five, doubled, where the play
camera has to read them. The line has no name and no badge: only numbers, and what it asks of you."""
from street import *
from street import Pix


def words(s, c, k=2, back=None, pad=2):
    """Words as a picture, k texels to a dot."""
    w = len(s) * 4 - 1
    p = Pix(w, 5)
    p.text(0, 0, s, c)
    p = p.big(k)
    if back is None:
        return p
    q = Pix(p.w + pad * 2, p.h + pad * 2, back)
    return q.blit(p, pad, pad)


def outside(s):
    cream, dark, amber = ('cream', 3), ('petrol', 0), ('amber', 3)
    k = 64
    side = lambda art, x, h, s_: s.decal(art, at=T.at(x, h, s_ * 1.25), right=(s_, 0, 0), density=k, depth=.08)
    # Fleet number, by the front door and at the back on both sides.
    side(words('417', cream, 3), 4.44, .69, 1)
    side(words('417', cream, 3), -4.8, .69, 1)
    side(words('417', cream, 3), 4.8, .69, -1)
    # What each door is for, on the panel beside it.
    side(words('OUT', dark, 2, cream, 3), 1.12, .74, 1)
    s.decal(words('417', dark), at=T.at(5.3, 2.32, .2), right=(0, 1, 0), density=k, depth=.02)
    s.decal(words('NS 04 17', dark, 1), at=T.at(-5.245, 1.355, -.24), right=(0, -1, 0), density=k, depth=.03)


# ---------------------------------------------------------------- the stop

ROUTES = [('N1', 'TOWN CENTRE', 'orange'), ('N12', 'LAMP WORKS', 'amber'), ('N4', 'RESERVOIR', 'water'), ('N7', 'ALLOTMENTS', 'plum'),
          ('N22', 'BUS DEPOT', 'slate'), ('N9', 'COLD STORES', 'navy'), ('N15', 'MUSEUM', 'bone'), ('N20', 'RADIO MAST', 'leaf')]


def four():
    """The 4, as it has always been: it is what this whole place is called after. Seen from the shop
    and from the road, and lit from inside by something weak."""
    p = Pix(32, 28, '#d2542a')
    p.rect(0, 0, 32, 1, '#e8794a').rect(0, 27, 32, 1, '#9a3a1a')
    big = Pix(8, 10).art(0, 0, ['....##..', '...###..', '..####..', '.##.##..', '##..##..', '##..##..', '########', '########', '....##..', '....##..'], {'#': '#f3ebd5'}).big(2)
    return p.blit(big, 8, 4)


def numbers():
    """What stops here, on enamel under the flag."""
    p = Pix(24, 15, ('cream', 3))
    for i, c in enumerate(('orange', 'amber', 'water', 'plum', 'slate', 'navy', 'bone', 'leaf')):
        p.rect(1 + i % 4 * 6, 1 + i // 4 * 7, 5, 6, (c, 2)).rect(2 + i % 4 * 6, 3 + i // 4 * 7, 3, 2, ('cream', 3))
    return p


def times():
    p = Pix(22, 34, ('cream', 3))
    p.rect(0, 0, 22, 6, ('orange', 2))
    p.rect(3, 2, 12, 2, ('cream', 4))
    for i in range(12):
        y = 8 + i * 2
        p.rect(2, y, 3, 1, ('petrol', 1))
        for k in range(4 if i % 3 else 3):
            p.rect(7 + k * 4, y, 2, 1, ('petrol', 2))
    p.rect(13, 20, 7, 7, ('cream', 4)).rect(14, 22, 5, 1, ('red', 2)).rect(14, 24, 4, 1, ('red', 2))
    return p


def map_():
    """All eight lines leave from the same place. Nobody has marked where that is."""
    p = Pix(56, 52, ('cream', 3))
    p.rect(0, 0, 56, 7, ('orange', 2)).text(3, 1, 'NIGHT LINES', ('cream', 4))
    ends = [(47, 13), (50, 25), (45, 38), (30, 45), (12, 44), (6, 32), (9, 18), (26, 12)]
    for (n, name, c), (x, y) in zip(ROUTES, ends):
        mx = 28 + (x - 28) * .45
        for q in (0, 1):
            p.line(28, 28 + q, mx, 28 + q, (c, 2)).line(mx, 28 + q, x, y + q, (c, 2))
        p.rect(x - 1, y - 1, 4, 4, ('petrol', 1)).rect(x, y, 2, 2, ('cream', 4))
        p.rect(max(1, x - 5), y + 4, 10, 1, ('putty', 1))
    p.rect(26, 26, 5, 5, ('petrol', 0)).rect(27, 27, 3, 3, ('orange', 3))
    p.rect(2, 48, 20, 1, ('putty', 2)).rect(26, 48, 14, 1, ('putty', 2))
    return p


def band():
    p = Pix(109, 10, '#c04c22')
    x = 2
    for w_ in ('BAY 4', 'ALL NIGHT LINES'):
        x = p.text(x, 2, w_, ('cream', 3)) + 5
    return p


def sells():
    p = Pix(24, 23, ('slate', 1))
    p.frame(0, 0, 24, 23, ('slate', 4))
    for i in range(8):
        x, y = 2 + i % 4 * 5, 10 + i // 4 * 6
        p.rect(x, y, 4, 4, ('cream', 3)).rect(x, y + 3, 4, 1, ('cream', 1)).rect(x + 1, y + 1, 2, 1, (ROUTES[i][2], 2))
    return p


def slots():
    p = Pix(24, 23, ('slate', 4))
    p.bevel(0, 0, 24, 23, ('slate', 5), ('slate', 2))
    p.rect(17, 3, 2, 7, ('slate', 0)).rect(16, 2, 4, 1, ('slate', 5))
    p.rect(3, 3, 9, 3, ('slate', 0)).rect(3, 6, 9, 1, ('slate', 5))
    p.rect(16, 13, 5, 5, ('slate', 2)).rect(17, 14, 3, 3, ('slate', 0))
    return p


def sorry():
    """In Odete's hand: the machine gives no change either."""
    p = Pix(26, 15, ('cream', 3))
    p.text(6, 2, 'ASK', ('petrol', 1), gap=2)
    p.rect(4, 10, 14, 2, ('petrol', 1)).rect(17, 8, 2, 6, ('petrol', 1)).rect(19, 9, 2, 4, ('petrol', 1)).rect(21, 10, 1, 2, ('petrol', 1))     # and an arrow, towards the shop
    p.rect(0, 0, 4, 2, ('amber', 2)).rect(22, 0, 4, 2, ('amber', 2))
    return p


def litter():
    p = Pix(12, 12, ('cream', 3))
    p.rect(2, 7, 8, 3, ('teal', 1)).rect(3, 2, 2, 4, ('teal', 1)).rect(5, 5, 3, 1, ('teal', 1)).rect(7, 2, 2, 2, ('teal', 1))
    return p


def drain():
    p = Pix(40, 19, ('slate', 2))
    p.frame(0, 0, 40, 19, ('slate', 3))
    for i in range(9):
        p.rect(3 + i * 4, 2, 2, 15, '#04080a')
    p.rect(3, 9, 34, 1, ('slate', 2))
    p.rect(20, 13, 5, 3, ('wood', 2)).rect(24, 12, 2, 2, ('amber', 1))
    return p


def screen():
    p = Pix(24, 8, '#0c1a10')
    p.text(3, 1, 'SORRY', '#58b06a')
    return p


def advert():
    """GASPAR, whose lemonade is in the shop's fridge. Two tubes behind it, the lower one going."""
    from kit import np
    from prints import gaspar, lemon
    a = Pix(30, 53, '#c8b88a')
    for y in range(53):                                                            # evening over a lemonade sea
        a.rect(0, y, 30, 1, ('#2f8270', '#3f9280', '#74bda5', '#b6d3a8', '#e8d79a', '#f0c86a')[min(5, y // 7)])
    a.rect(0, 40, 30, 13, '#1b5549')
    for i, y in enumerate((41, 44, 47, 50)):
        a.rect(3 + i * 3, y, 8, 1, '#4a9e88').rect(17 - i * 2, y + 1, 6, 1, '#2f8270')
    a.disc(15, 34, 11, '#ffd587').disc(15, 34, 9, '#ffb84a')
    a.rect(4, 40, 22, 1, '#d98a1f')
    # The bottle: neck, shoulders, a lemon for a label.
    a.rect(13, 14, 4, 3, '#e86a32').rect(13, 17, 4, 5, '#d6f3de').rect(12, 22, 6, 2, '#d6f3de').rect(11, 24, 8, 23, '#d6f3de')
    a.rect(11, 24, 2, 23, '#fbf6e6').rect(17, 24, 2, 23, '#8fc3aa').rect(12, 28, 6, 18, '#f3dc7a').rect(12, 28, 1, 18, '#fbf6e6')
    lemon(a, 10, 32)
    gaspar(a, 1, 3, '#fbf6e6', '#0f332f')
    p = a.big(2)
    k = np.ones((106, 60)) * .42
    y = np.arange(106)[:, None]
    k = k * (1 - .34 * np.clip((y - 58) / 30, 0, 1)) * (1 - .22 * (np.abs(y - 54) < 3))
    p.a[..., :3] = (p.a[..., :3] * k[..., None]).astype(np.uint8)
    return p


def sheets():
    return dict(numbers=numbers(), times=times(), map=map_(), band=band(), sells=sells(), slots=slots(), sorry=sorry(), litter=litter(), drain=drain())
