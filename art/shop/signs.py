"""Everything flat in the room: posters, notices, papers in the window, signs, the clock's face.

Walls are seen from the side: what hangs on the west wall is drawn at EAST_ texels a unit, what
sticks to the window at SOUTH, what faces the road big enough for the title, 41 pixels a unit.
Nothing here says what anybody who comes in is. No pictures of people."""
from room import *
from room import Pix, np, random, rgb
from prints import SOUTH, double_u, hand, loud, paper, wide

SIDE = (32.0, 43.0)
ROAD = (42.0, 42.0)

BIG = {
    'S': ['.####', '##...', '##...', '####.', '.####', '...##', '...##', '...##', '####.'],
    'T': ['######', '######', '..##..', '..##..', '..##..', '..##..', '..##..', '..##..', '..##..'],
    'O': ['.####.', '##..##', '##..##', '##..##', '##..##', '##..##', '##..##', '##..##', '.####.'],
    'C': ['.####', '##...', '##...', '##...', '##...', '##...', '##...', '##...', '.####'],
    'K': ['##..##', '##..##', '##.##.', '####..', '###...', '####..', '##.##.', '##..##', '##..##'],
}


def stock():
    """Enamel, from when there was money for enamel. The trolley's handle has had a go at it."""
    p = Pix(36, 13, ('red', 1))
    p.rect(1, 1, 34, 11, ('red', 2))
    x = 2
    for ch in 'STOCK':
        p.art(x, 2, BIG[ch], {'#': ('cream', 3)})
        x += len(BIG[ch][0]) + 1
    for q in ((1, 1), (34, 1), (1, 11), (34, 11)):
        p.px(*q, ('slate', 4))
    p.rect(27, 12, 5, 1, ('slate', 1)).rect(28, 11, 3, 1, ('slate', 1))
    return p


def hold_on():
    """The bus company's: a strap to hold, and nothing else to look at."""
    p = Pix(20, 35, '#24504f')
    p.rect(0, 0, 20, 1, '#33696a')
    p.rect(9, 2, 2, 9, '#c9bb94')
    p.disc(10, 16, 6.2, '#d98a2f').disc(10, 16, 3.6, '#24504f')
    p.rect(8, 10, 4, 3, '#c9bb94')
    p.text(2, 24, 'HOLD', '#e9dfc2')
    p.text(6, 30, 'ON', '#e9dfc2')
    p.rect(17, 0, 3, 2, '#c3bda6')
    return p


def bingo():
    """Every other Saturday, in the canteen of the depot."""
    p = Pix(20, 35, '#d8c9a0')
    p.text(0, 2, 'BINGO', '#7d2f2a')
    p.rect(0, 8, 20, 1, '#7d2f2a')
    p.disc(7, 15, 5, '#a8463a').disc(7, 15, 3.2, '#efe4c4').disc(14, 21, 4.6, '#3c6e70').disc(14, 21, 2.8, '#efe4c4')
    p.rect(6, 13, 2, 4, '#4a2b22').rect(13, 20, 1, 3, '#24403f').rect(15, 20, 1, 3, '#24403f')
    p.rect(2, 28, 16, 1, '#8d7d58').rect(2, 30, 11, 1, '#8d7d58').rect(2, 32, 14, 1, '#8d7d58')
    p.rect(0, 34, 20, 1, '#b5a57c')
    p.a[31:, 17:] = 0
    return p


def cat():
    """The shop's cat, before it was the shop's. Two numbers have been taken."""
    p = Pix(20, 35, '#d9d6c4')
    p.text(2, 2, 'LOST', '#23292b')
    o, s, c = '#c9782f', '#94501f', '#efdcb8'
    p.rect(5, 12, 10, 8, o).rect(5, 10, 2, 2, o).rect(13, 10, 2, 2, o).rect(6, 20, 8, 2, o)
    p.rect(9, 12, 2, 2, s).rect(5, 15, 2, 1, s).rect(13, 15, 2, 1, s).rect(5, 17, 1, 1, s).rect(14, 17, 1, 1, s)
    p.rect(8, 17, 4, 3, c).px(9, 17, '#7a3b33').px(10, 17, '#7a3b33')
    p.rect(7, 14, 2, 2, '#1d2a22').rect(11, 14, 2, 2, '#1d2a22').px(7, 14, '#b9d08a').px(11, 14, '#b9d08a')
    p.rect(3, 24, 14, 1, '#8b8878').rect(3, 26, 9, 1, '#8b8878')
    p.rect(0, 28, 20, 1, '#a9a695')
    for x in range(0, 20, 4):
        p.rect(x + 3, 29, 1, 6, '#8b8878')
        p.rect(x + 1, 30, 1, 4, '#b4b1a0')
    for x in (4, 12):
        p.a[29:, x:x + 4] = 0
    return p


def board():
    """What Odete wants known. Cork, eight pins, and one of them holding nothing."""
    p = Pix(32, 28, '#8a5f35')
    g = random.Random(2)
    for _ in range(46):
        p.px(g.randrange(32), g.randrange(28), g.choice(('#7a5230', '#99703f')))
    ink = '#2b3134'
    p.blit(paper(15, 14, 'cream', 2), 1, 2)
    hand(p, 3, 4, 'MOP', ink, 3)
    p.text(3, 10, '4AM', '#8f3518')
    p.rect(18, 1, 13, 11, '#cda352').rect(18, 11, 13, 1, '#93723a')
    p.text(19, 3, 'BIN', ink)
    p.rect(20, 9, 8, 1, '#8a6526')
    p.blit(paper(13, 12, 'bone', 3), 17, 14)
    p.text(19, 16, 'ICE', '#234a63')
    p.rect(19, 22, 9, 1, '#8b887c').rect(19, 24, 6, 1, '#8b887c')
    p.blit(paper(10, 8, 'mint', 2), 3, 18)
    p.rect(5, 20, 6, 1, '#3f6d60').rect(5, 22, 4, 1, '#3f6d60')
    for x, y, c in ((8, 2, 'red'), (24, 1, 'teal'), (23, 14, 'red'), (8, 18, 'navy'), (15, 23, 'red')):
        p.px(x, y, (c, 3))
    return p


def dial():
    """A station clock that lost its station."""
    p = Pix(20, 20)
    p.disc(10, 10, 10, '#1d2a2b').disc(10, 10, 8.4, '#d3d2bf')
    for i in range(12):
        a = math.tau * i / 12
        x, y = 10 + math.sin(a) * 6.9, 10 - math.cos(a) * 6.9
        p.px(int(x - .01), int(y - .01), '#2a3234')
        if i % 3 == 0:
            p.px(int(x - .01 - math.sin(a) * 1.2), int(y - .01 + math.cos(a) * 1.2), '#2a3234')
    return p


def exting():
    p = Pix(9, 8, ('red', 2))
    p.rect(4, 1, 1, 6, ('bone', 4)).rect(2, 4, 5, 1, ('bone', 4)).rect(3, 5, 3, 1, ('bone', 4))
    return p


def calendar():
    """March. Nobody has the heart to turn over the ferry."""
    p = Pix(12, 24, '#d9d6c4')
    p.rect(0, 0, 12, 10, '#7fa3a6').rect(0, 6, 12, 4, '#3f6f78').rect(3, 5, 6, 2, '#e9e2cb').rect(5, 3, 2, 2, '#b8431f').rect(0, 9, 12, 1, '#2b4f57')
    for y in range(12, 23, 3):
        for x in range(1, 11, 2):
            p.px(x, y, '#8b8878' if (y, x) != (18, 5) else '#b5372c')
    p.rect(4, 17, 3, 3, '#b5372c').px(5, 18, '#d9d6c4')
    p.rect(0, 23, 12, 1, '#a9a695')
    return p


def licence():
    p = Pix(12, 12, '#4b2c1a')
    p.rect(1, 1, 10, 10, '#d3c9a5').rect(3, 3, 6, 1, '#6b5c3c').rect(2, 5, 8, 1, '#a19468').rect(2, 7, 5, 1, '#a19468').rect(8, 7, 2, 3, '#9c302d')
    return p


def vent():
    p = Pix(14, 11, '#6b7672')
    for y in range(1, 10, 2):
        p.rect(1, y, 12, 1, '#1c2628')
    p.rect(0, 0, 14, 1, '#98a49c').rect(6, 8, 1, 3, '#d9d6c4')
    return p


def aid():
    p = Pix(11, 14, '#cfd3c6')
    p.rect(0, 0, 11, 1, '#e9ece0').rect(0, 13, 11, 1, '#8f958a').rect(4, 3, 3, 8, '#2f7a5e').rect(2, 5, 7, 3, '#2f7a5e')
    return p


def routes():
    """The night lines. Whoever drew it began with this stop, so this stop is in the middle."""
    p = Pix(32, 32, '#d4d3bd')
    p.rect(0, 0, 32, 7, '#24504f')
    p.text(2, 1, 'NIGHT', '#e9dfc2')
    p.rect(24, 2, 5, 3, '#d98a2f')
    for c, pts in (('#8f3518', ((2, 12), (10, 12), (16, 19), (29, 19))), ('#35495f', ((16, 9), (16, 30))), ('#2f7a5e', ((3, 28), (12, 19), (16, 19), (24, 11), (30, 11))), ('#743a7d', ((3, 21), (13, 21), (22, 30))), ('#a5630f', ((28, 28), (16, 19)))):
        for a, b in zip(pts, pts[1:]):
            p.line(*a, *b, c).line(a[0], a[1] + 1, b[0], b[1] + 1, c)
    for x, y in ((2, 12), (28, 19), (16, 9), (3, 27), (29, 11), (3, 21), (22, 29), (27, 27)):
        p.rect(x - 1, y - 1, 3, 3, '#23292b')
    p.rect(14, 17, 5, 5, '#23292b').rect(15, 18, 3, 3, '#e86a32')
    return p


def oddone():
    """Somebody's kitchen had these. One was the right size."""
    p = Pix(8, 12, '#b98a55')
    p.rect(0, 0, 8, 1, '#d1a871').rect(0, 0, 1, 12, '#7b5836')
    p.disc(4.5, 6, 2.7, '#6b3a1e', 4).disc(4.5, 6, 1, '#d9a441', 1.4)
    p.px(4, 2, '#8c5a2c')
    return p


def hole():
    """Where a tile was. The comb marks are thirty years old."""
    p = Pix(8, 12, '#6f6a5c')
    for y in range(1, 12, 3):
        p.rect(0, y, 8, 1, '#8d8674').rect(0, y + 1, 8, 1, '#565246')
    p.rect(0, 0, 8, 1, '#343630').rect(0, 0, 1, 12, '#3d3f38')
    return p


def fruit():
    """Off whatever was for supper, a tile each. They went round the odd one."""
    p = Pix(24, 36)
    C = ('#a8382e', '#d9d2b4', '#2c5f8f', '#2f7337', '#c9a02e', '#a8382e', '#2c5f8f', '#d9d2b4')
    n = 0
    for r in range(3):
        for c in range(3):
            if (r, c) == (1, 1):
                continue
            x, y = c * 8 + 2 + (n * 5) % 3, r * 12 + 4 + (n * 7) % 3
            p.rect(x, y, 4, 5, C[n]).rect(x + 1, y + 1, 2, 2, '#efe7cc' if C[n] != '#d9d2b4' else '#a8382e')
            n += 1
    return p


# ---------------------------------------------------------------- in the window

def back(w, h, seed=0):
    """A poster from behind: the print comes through a little."""
    p = Pix(w, h, '#8f9688')
    g = random.Random(seed)
    p.rect(3, 3, w - 6, h // 3, '#868e81').rect(4, h // 2, w - 8, 3, '#868e81').rect(4, h // 2 + 6, w - 12, 2, '#868e81')
    p.rect(w - 1, 0, 1, h, '#7d8578').rect(0, h - 1, w, 1, '#7d8578')
    for x, y in ((0, 0), (w - 4, 0), (0, h - 3), (w - 4, h - 3)):
        p.rect(x, y, 4, 3, '#a8a37d')
    return p


def cup_ad():
    p = Pix(26, 30, '#c04c22')
    p.rect(0, 0, 26, 1, '#e86a32')
    p.rect(7, 12, 11, 10, '#f3ebd5').rect(18, 14, 3, 1, '#f3ebd5').rect(20, 14, 1, 5, '#f3ebd5').rect(18, 18, 3, 1, '#f3ebd5')
    p.rect(8, 12, 9, 1, '#4b2c1a').rect(5, 22, 15, 1, '#d3c4a2')
    for x, y in ((9, 7), (10, 6), (9, 9), (10, 8), (14, 7), (15, 6), (14, 9), (15, 8)):
        p.px(x, y, '#ffd587')
    p.text(8, 24, 'HOT', '#fff0c4')
    return p


def ice_ad():
    p = Pix(26, 30, '#2f7f8a')
    p.rect(0, 0, 26, 1, '#5fb0b4')
    p.rect(9, 3, 9, 14, '#efe0b0').rect(10, 2, 7, 1, '#efe0b0').rect(9, 11, 9, 6, '#c9546a').rect(11, 5, 1, 9, '#fbf6e6').rect(12, 17, 3, 5, '#bb854f')
    p.text(8, 24, 'ICE', '#fbf6e6')
    return p


def hours():
    """White letters on the glass itself."""
    p = Pix(30, 22)
    c = '#dfe6d6'
    q = Pix(24, 5)
    q.text(0, 0, '22-06', c)
    p.text(8, 1, 'OPEN', c)
    p.blit(q.view(0, 0, 19, 5).big(1), 6, 8)
    p.rect(3, 15, 24, 1, c)
    p.text(4, 17, 'NIGHTS', c)
    return p


def itself():
    """For those who push."""
    p = Pix(24, 19, '#e4d9b4')
    p.rect(0, 18, 24, 1, '#b09f80')
    double_u(p, 2, 1, '#8f3518')
    hand(p, 8, 1, 'AIT', '#8f3518', 3)
    p.text(2, 7, 'ITS', '#2b3134', gap=1)
    hand(p, 2, 13, 'SLO', '#2b3134', 4)
    double_u(p, 14, 13, '#2b3134')
    return p


def sheet_room():
    return dict(stock=stock(), poster_0=bingo(), poster_1=hold_on(), poster_2=cat(), board=board(), dial=dial(), exting=exting(), odd=oddone(), hole=hole(), fruit=fruit(), calendar=calendar(), licence=licence(), vent=vent(), aid=aid(), routes=routes())


def lit(p, k=.5):
    """Paper on a window at night is lit from behind."""
    q = Pix(p.w, p.h)
    q.a[:] = p.a
    q.a[..., :3] = (p.a[..., :3] * k).astype(np.uint8)
    return q


# ---------------------------------------------------------------- the street side

def riser():
    """Painted tiles under the window, four to a flower, a dark course below and a yellow line above."""
    p = Pix(16, 22, '#aeb5a6')
    y, x = np.mgrid[0:22, 0:16]
    u, v = (x + .5) % 16 - 8, (y - 3 + .5) % 16 - 8
    f = (y >= 3) & (y < 19)
    d = np.abs(u) + np.abs(v)
    c = np.abs(np.abs(u) - np.abs(v))
    p.a[f & (d > 9.5)] = (*rgb('#2a5f78'), 255)
    p.a[f & (d < 7) & (d > 4.2)] = (*rgb('#1f4b66'), 255)
    p.a[f & (c < 1) & (d > 7) & (d < 13)] = (*rgb('#7c94a0'), 255)
    p.a[f & (d < 2.4)] = (*rgb('#b98a2c'), 255)
    p.a[f & (x % 8 == 0), :3] = (p.a[f & (x % 8 == 0), :3] * .82).astype(np.uint8)
    p.a[f & ((y - 3) % 8 == 0), :3] = (p.a[f & ((y - 3) % 8 == 0), :3] * .82).astype(np.uint8)
    p.rect(0, 0, 16, 1, '#8b978e').rect(0, 1, 16, 1, '#b98a2c').rect(0, 2, 16, 1, '#1f4b66').rect(0, 19, 16, 3, '#1b3038').rect(0, 19, 16, 1, '#35535c')
    return p


def riser_cleaner():
    """Next door's: brown, square, 1974."""
    p = Pix(12, 22, '#6b4a30')
    p.rect(0, 0, 12, 1, '#8b978e').rect(0, 19, 12, 3, '#1b2426')
    for y in (1, 10):
        for x in (0, 6):
            p.rect(x + 1, y + 1, 5, 8, '#7a5637' if (x + y) % 4 else '#654328').rect(x + 1, y + 1, 5, 1, '#93693f')
    return p


def ghost():
    """Letters that were screwed on for thirty years and have been sold."""
    p = Pix(40, 13, '#3d5b57')
    for x in range(0, 40, 10):
        p.rect(x, 0, 1, 13, '#2b4442')
    p.text(2, 4, 'DRY CLEAN', '#6d8c84')
    p.rect(0, 0, 40, 1, '#4b6a64').rect(0, 12, 40, 1, '#213634')
    return p


def to_let():
    p = Pix(20, 16, '#c9c4ab')
    p.rect(0, 0, 20, 1, '#e4dfc8').rect(0, 15, 20, 1, '#8b8878')
    p.text(6, 2, 'TO', '#8f3518')
    p.text(4, 9, 'LET', '#8f3518')
    return p


def gas():
    p = Pix(16, 9, '#c9a02e')
    p.rect(0, 0, 16, 1, '#e2c46a').rect(0, 8, 16, 1, '#8a6a1c')
    p.text(3, 2, 'GAS', '#23292b')
    return p


def sheet_road():
    return dict(ghost=ghost(), to_let=to_let(), gas=gas())


def sheet_window():
    return dict(back_a=back(28, 26, 1), back_b=back(28, 26, 2), note_back=back(24, 19, 3), cup=cup_ad(), ice=ice_ad(), hours=hours(), itself=itself())
