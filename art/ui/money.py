"""Money, and what it lies in: three coins, three notes, the drawer of the till and the rubber tray beside it. Nobody's
real money: the notes carry a moth, the last bus and the roof of the shop. What a piece
is worth can be told by its colour, its size and its figure, by any one of the three."""
from draw import INK, Art, rgb
from kit import NONE, add

FIG = {
    '0': ('.###.', '##.##', '##.##', '##.##', '##.##', '##.##', '.###.'),
    '1': ('..##.', '.###.', '..##.', '..##.', '..##.', '..##.', '.####'),
    '2': ('.###.', '##.##', '...##', '..##.', '.##..', '##...', '#####'),
    '5': ('#####', '##...', '####.', '...##', '...##', '##.##', '.###.'),
}
BRASS = ('#6b3d0c', '#a5630f', '#d9a53a', '#f2cf6d', '#fff0c4')
STEEL = ('#3c474b', '#7d898c', '#b9c4c6', '#e1e8e8', '#ffffff')


def figure(a, x, y, s, c, light=None):
    for ch in s:
        for j, row in enumerate(FIG[ch]):
            for i, k in enumerate(row):
                if k == '#':
                    if light:
                        a.px(x + i + 1, y + j + 1, light)
        for j, row in enumerate(FIG[ch]):
            for i, k in enumerate(row):
                if k == '#':
                    a.px(x + i, y + j, c)
        x += 6
    return a


def coin(name, d, figure_, rim, core=None):
    """Lying flat under the strip light: a dark edge below, a bright one at the top left."""
    a = Art(d + 2, d + 3)
    r = d / 2
    c = r + 1
    a.disc(c, c + 1, r, rim[0]).disc(c, c, r, rim[1]).disc(c - .4, c - .4, r - 1, rim[2])
    a.disc(c, c, r - 2.2, rim[1]).disc(c + .3, c + .3, r - 2.6, rim[2])
    if core:
        a.disc(c, c, r - 4, core[0]).disc(c, c, r - 4.6, core[1]).disc(c + .3, c + .3, r - 5, core[2])
    top = core or rim
    for i in range(3, d - 3):                                                # The light runs across it in one band.
        for k in (0, 1, 4):
            x, y = i + 1, round(d * .62) - i // 2 - 2 + k
            if 0 <= y < a.h and a.a[y, x, 3] and ((x + .5 - c) ** 2 + (y + .5 - c) ** 2) ** .5 < r - 2.8:
                inner = core and ((x + .5 - c) ** 2 + (y + .5 - c) ** 2) ** .5 < r - 5
                a.px(x, y, (top if inner or not core else rim)[3])
    w = 6 * len(figure_) - 1
    figure(a, round(c - w / 2), round(c - 3.5), figure_, top[0], top[4])
    a.edge(INK)
    return add(name, a)


coin('coin_50', 19, '50', BRASS)
coin('coin_1', 21, '1', STEEL)
coin('coin_2', 24, '2', STEEL, BRASS)


def note(name, w, h, figure_, ramp, motif):
    """ramp: dark, middle, paper, light."""
    d, m, p, l = ramp
    a = Art(w + 2, h + 2)
    a.rect(1, 1, w, h, p).rect(1, 1, w, 1, l).rect(1, h, w, 1, m).rect(w, 1, 1, h, m)
    a.frame(3, 3, w - 4, h - 4, m)
    for y in range(5, h - 2):                                               # Fine lines that cross, as on anything worth copying.
        for x in range(5, w - 2):
            if (x + y * 2) % 7 == 0 or (x - y * 2) % 9 == 0:
                a.px(x, y, l)
    a.rect(w // 2 - 1, 1, 1, h, l).rect(w // 2, 1, 1, h, tuple((u + 2 * v) // 3 for u, v in zip(rgb(m), rgb(p))))    # It has been folded in somebody's pocket.
    fw = 6 * len(figure_)
    a.rect(4, 4, fw + 2, 10, p)
    figure(a, 5, 5, figure_, d)
    a.rect(w - fw - 3, h - 11, fw + 2, 9, p)
    figure(a, w - fw - 2, h - 10, figure_, d)
    motif(a, d, m, l)
    a.edge(INK)
    return add(name, a)


def moth(a, d, m, l):
    x, y = a.w // 2, a.h // 2
    a.disc(x - 5, y - 1, 6, m, 5).disc(x + 6, y - 1, 6, m, 5).disc(x - 4, y + 5, 3.5, m, 4).disc(x + 5, y + 5, 3.5, m, 4)
    a.disc(x - 5, y - 1, 2, l).disc(x + 6, y - 1, 2, l).px(x - 5, y - 1, d).px(x + 5, y - 1, d)
    a.rect(x, y - 5, 1, 12, d).dots(d, (x - 2, y - 8), (x + 2, y - 8), (x - 1, y - 7), (x + 1, y - 7), (x - 1, y), (x + 1, y))


def bus(a, d, m, l):
    x, y = a.w // 2 - 11, a.h // 2 - 7
    a.rect(x, y, 23, 13, m).rect(x, y, 23, 1, d).rect(x, y + 12, 23, 1, d).rect(x, y, 1, 13, d).rect(x + 22, y, 1, 13, d)
    for i in range(4):
        a.rect(x + 2 + i * 5, y + 2, 4, 5, l)
    a.rect(x + 1, y + 8, 21, 1, l).rect(x + 20, y + 9, 2, 2, l)
    a.disc(x + 5.5, y + 13, 2.4, d).disc(x + 17.5, y + 13, 2.4, d).px(x + 5, y + 12, l).px(x + 17, y + 12, l)


def roof(a, d, m, l):
    x, y = a.w // 2 - 13, a.h // 2 - 9
    a.disc(x + 21, y + 4, 4.4, l).disc(x + 23, y + 3, 3.6, a_paper(a))
    a.rect(x, y + 8, 27, 2, d).rect(x + 2, y + 10, 23, 8, m).rect(x + 4, y + 12, 8, 4, l).rect(x + 15, y + 11, 5, 7, d).rect(x + 16, y + 12, 3, 4, l)
    a.rect(x + 3, y + 3, 14, 5, m).rect(x + 4, y + 4, 12, 3, l).rect(x + 6, y + 5, 2, 1, d).rect(x + 9, y + 5, 2, 1, d).rect(x + 12, y + 5, 2, 1, d)
    a.rect(x - 2, y + 18, 31, 1, d)


def a_paper(a):
    return tuple(int(v) for v in a.a[2, 2, :3])


note('note_5', 54, 29, '5', ('#3b352c', '#8b887c', '#cdc8b6', '#efece0'), moth)
note('note_10', 58, 31, '10', ('#6e1f20', '#c2604f', '#eda890', '#fbd9c6'), bus)
note('note_20', 62, 33, '20', ('#172333', '#4d6f96', '#9dbcd6', '#dcebf5'), roof)

# The same small, for a speech bubble: what somebody has just put down.
for n, d, rim in (('50', 11, BRASS), ('1', 11, STEEL), ('2', 13, STEEL)):
    a = Art(d + 2, d + 2)
    c = d / 2 + 1
    a.disc(c, c, d / 2, rim[1]).disc(c - .3, c - .3, d / 2 - .8, rim[3] if n != '2' else rim[2])
    if n == '2':
        a.disc(c, c, d / 2 - 2, BRASS[3])
    w = 4 * len(n) - 1
    a.word(round(c - w / 2), round(c - 2.5), n, INK)
    add('small_coin_' + n, a.edge(INK))
for n, (d, m, p, l) in {'5': ('#3b352c', '#8b887c', '#cdc8b6', '#efece0'), '10': ('#6e1f20', '#c2604f', '#eda890', '#fbd9c6'), '20': ('#172333', '#4d6f96', '#9dbcd6', '#dcebf5')}.items():
    a = Art(23, 13)
    a.rect(1, 1, 21, 11, p).rect(1, 1, 21, 1, l).rect(1, 11, 21, 1, m).rect(3, 3, 17, 7, m).rect(4, 4, 15, 5, p)
    a.word(round(11.5 - (4 * len(n) - 1) / 2), 4, n, d)
    add('small_note_' + n, a.edge(INK))

# ------------------------------------------------------------- what it lies in

a = Art(24, 24)                                                             # The drawer: the till's own putty plastic, pulled out towards you.
a.rect(0, 0, 24, 24, INK).rect(1, 1, 22, 22, '#9e9379').rect(1, 1, 22, 1, '#5b5243').rect(1, 2, 1, 21, '#bdb298').rect(22, 2, 1, 21, '#7d725d')
add('drawer', a, (4, 4, 4, 4))
a = Art(20, 20)                                                             # One compartment, deep, with the light falling on its far wall.
a.rect(0, 0, 20, 20, '#5b5243').rect(1, 1, 18, 18, '#14100c').rect(1, 1, 18, 2, '#070504').rect(1, 1, 1, 18, '#070504').rect(2, 17, 16, 2, '#2a241c').rect(0, 19, 20, 1, '#d8cfb8')
add('cup', a, (4, 4, 4, 4))
a = Art(20, 20)
a.rect(0, 0, 20, 20, '#5b5243').rect(1, 1, 18, 18, '#3b2c18').rect(1, 1, 18, 2, '#1d150b').rect(1, 1, 1, 18, '#1d150b').rect(2, 17, 16, 2, '#584326').rect(0, 19, 20, 1, '#fff0c4')
add('cup_your', a, (4, 4, 4, 4))
a = Art(9, 30)                                                              # The arm that holds the notes down, on its spring.
a.rect(2, 0, 5, 24, '#6b7678').rect(3, 0, 1, 24, '#c0c8c5').rect(5, 0, 2, 24, '#4a5457').rect(1, 22, 7, 7, '#939d9c').rect(1, 22, 7, 1, '#e1e8e8').rect(1, 27, 7, 2, '#4a5457')
add('clip', a.edge(INK))
a = Art(16, 12)                                                             # Its front, which the tickets stand in.
a.rect(0, 0, 16, 12, '#bdb298').rect(0, 0, 16, 1, INK).rect(0, 1, 16, 1, '#f3ebd5').rect(0, 2, 16, 1, '#d8cfb8').rect(0, 9, 16, 2, '#7d725d').rect(0, 11, 16, 1, INK)
add('drawer_lip', a, (2, 4, 2, 4))

a = Art(24, 24)                                                             # The tray: black rubber with little ribs, so that a coin can be picked up again.
a.rect(0, 0, 24, 24, INK).rect(1, 1, 22, 22, '#2e3639').rect(1, 1, 22, 1, '#6b7678').rect(1, 1, 1, 22, '#4a5457').rect(3, 3, 18, 18, '#14191b').rect(3, 20, 18, 1, '#4a5457')
a.cut((0, 0), (23, 0), (0, 23), (23, 23))
add('tray', a, (5, 5, 5, 5))
a = Art(6, 6, '#14191b')
a.rect(1, 1, 2, 1, '#2a3235').rect(1, 2, 2, 1, '#0b0f10').rect(4, 4, 2, 1, '#2a3235').rect(4, 5, 2, 1, '#0b0f10')
add('ribs', a)
a = Art(32, 32, '#5d7f78')                                                  # The counter, from above: laminate somebody chose for not showing anything.
for i, (x, y) in enumerate(((3, 4), (11, 2), (19, 7), (27, 3), (6, 12), (15, 14), (24, 13), (30, 18), (2, 20), (10, 22), (18, 20), (26, 24), (5, 28), (14, 30), (22, 29), (29, 29))):
    a.rect(x, y, 2 if i % 3 else 1, 1, ('#86a59d', '#48665f', '#7496a0', '#3c5852')[i % 4])
add('counter', a)
