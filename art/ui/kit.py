"""What the interface is made of: tickets and their rail, till roll, Odete's pink paper, the two dark glasses, a bay
of shelving, and the caps of keys and pads. Each entry is (picture, (left, top, right, bottom)): the four numbers are
how much of each edge must not stretch. Lit from the top left, like everything in the shop."""
from draw import INK, Art

KIT = {}
NONE = (0, 0, 0, 0)


def add(name, art, margins=NONE):
    KIT[name] = (art, margins)
    return art


# ------------------------------------------------------------- tickets

def ticket(name, face, light, dark, edge=INK, thick=1):
    a = Art(16, 16)
    a.rect(0, 0, 16, 16, edge)
    t = thick
    a.rect(t, t, 16 - 2 * t, 16 - 2 * t, face).rect(t, t, 16 - 2 * t, 1, light).rect(t, 15 - t, 16 - 2 * t, 1, dark)
    a.cut((0, 0), (15, 0), (0, 15), (15, 15))
    add(name, a, (4, 4, 4, 4))


ticket('ticket', '#f3ebd5', '#fffdf2', '#cbbb97')
ticket('ticket_hot', '#fff8e4', '#ffffff', '#d3c4a2')                       # The mouse is on it.
ticket('ticket_down', '#d8cfb8', '#b09f80', '#d8cfb8')
ticket('ticket_off', '#8d8a78', '#9e9b89', '#74715f')
ticket('ticket_your', '#fff8e4', '#ffffff', '#d3c4a2', '#e86a32', 2)        # Your turn: the one under your hand.
ticket('ticket_go', '#e86a32', '#ffb98a', '#b0451d')
ticket('ticket_go_your', '#f58f52', '#ffd0ae', '#c04c22', '#fff8e4', 2)
ticket('ticket_need', '#ffd587', '#fff0c4', '#d9a84e')
ticket('ticket_red', '#b23c35', '#e0756a', '#7c2422')
ticket('ticket_mint', '#b6e4c5', '#e2f7e9', '#7fb795')

# Two shades down one edge: the ticket is on the back of the one in front.
a = Art(16, 16)
a.rect(0, 0, 16, 16, INK).rect(1, 1, 14, 14, '#c9bfa6').rect(1, 1, 14, 1, '#ddd4bd').rect(1, 14, 14, 1, '#a5997c').cut((0, 0), (15, 0), (0, 15), (15, 15))
add('ticket_behind', a, (4, 4, 4, 4))

# The aluminium strip tickets stand in: a dark slot behind them, a lip in front.
a = Art(16, 5)
a.rect(0, 0, 16, 5, '#071011').rect(0, 0, 16, 1, '#1f4b49').rect(0, 1, 16, 1, '#17393a')
add('rail_back', a, (2, 0, 2, 0))
a = Art(16, 9)
a.rect(0, 0, 16, 9, '#236b5d').rect(0, 0, 16, 1, '#b6e4c5').rect(0, 1, 16, 1, '#4a9e88').rect(0, 6, 16, 1, '#1b5549').rect(0, 7, 16, 1, '#0f332f').rect(0, 8, 16, 1, INK)
a.rect(0, 0, 1, 9, '#1b5549').rect(15, 0, 1, 9, '#0f332f').px(0, 0, '#74bda5').px(15, 0, '#74bda5')
add('rail_lip', a, (3, 0, 3, 0))

# The slot a slider's ticket is pushed along.
a = Art(12, 7)
a.rect(0, 0, 12, 7, '#071011').rect(0, 6, 12, 1, '#2c625c').cut((0, 0), (11, 0), (0, 6), (11, 6))
add('groove', a, (3, 2, 3, 2))
a = Art(8, 3)
a.rect(0, 0, 8, 3, '#74bda5').rect(0, 0, 8, 1, '#b6e4c5')
add('groove_full', a, (1, 0, 1, 0))

# ------------------------------------------------------------- till roll

PAPER, SHADE, LINE = '#f8f4e8', '#e4ddc8', '#c9c0a6'
a = Art(12, 12, PAPER)
a.rect(0, 0, 1, 12, '#fffefa').rect(11, 0, 1, 12, LINE).rect(10, 0, 1, 12, SHADE)
add('paper', a, (3, 0, 3, 0))
a = Art(6, 4)
for x, h in enumerate((1, 2, 3, 3, 2, 1)):
    a.rect(x, 4 - h, 1, h, PAPER).px(x, 4 - h, '#ffffff')
add('paper_top', a)
a = Art(6, 4)
for x, h in enumerate((1, 2, 3, 3, 2, 1)):
    a.rect(x, 0, 1, h, PAPER).px(x, h - 1, LINE)
add('paper_foot', a)
a = Art(12, 6)
a.rect(0, 0, 12, 6, SHADE).rect(0, 0, 12, 1, '#b5ab8d').rect(0, 3, 12, 3, '#efe9d9').rect(0, 0, 1, 6, '#fffefa').rect(11, 0, 1, 6, LINE)
add('paper_fold', a, (3, 0, 3, 0))                                          # Where it comes over the edge of the slot.


# A passenger's ticket: the stub with what they need, then what they say. Both have half a hole punched out of
# the corners where they meet, as bus tickets do.
def slip(name, face, light, dark, side):
    a = Art(18, 18)
    a.rect(0, 0, 18, 18, INK).rect(1, 1, 16, 16, face).rect(1, 1, 16, 1, light).rect(1, 16, 16, 1, dark)
    x = 17 if side == 'l' else 0
    for y in (0, 17):
        for i, j in ((0, 0), (1, 0), (0, 1), (2, 0), (0, 2), (1, 1)):
            a.a[abs(y - j), abs(x - i)] = 0
        for i, j in ((3, 0), (2, 1), (1, 2), (0, 3)):
            a.px(abs(x - i), abs(y - j), INK)
    o = 0 if side == 'l' else 17
    a.cut((o, 0), (o, 17))
    a.rect(x, 4, 1, 10, face if side == 'l' else dark)
    add(name, a, (5, 5, 5, 5))


slip('slip', PAPER, '#ffffff', LINE, 'r')
for tone, c in {'ask': ('#b6e4c5', '#e2f7e9', '#7fb795'), 'hint': ('#ffd587', '#fff0c4', '#d9a84e'), 'thanks': ('#c2e07e', '#e6f5bd', '#8fb24a'),
                'upset': ('#e88a80', '#f7bdb5', '#b35048'), 'note': ('#d8d4c4', '#efece0', '#a9a594')}.items():
    slip('stub_' + tone, *c, 'l')

# ------------------------------------------------------------- Odete's paper

a = Art(28, 28)
a.rect(0, 0, 28, 28, '#f4a9bd').rect(0, 0, 28, 5, '#e893a9').rect(0, 5, 28, 1, '#fbc3d2').rect(0, 0, 1, 28, '#fbc3d2').rect(27, 0, 1, 28, '#d97f98').rect(0, 27, 28, 1, '#d97f98')
for i in range(9):                                                          # The corner that never lies flat.
    for j in range(9):
        if i + j > 8:
            a.a[19 + j, 19 + i] = 0
        elif i + j > 5:
            a.px(19 + i, 19 + j, '#ffd9e3' if i + j == 8 else '#d97f98' if i + j == 6 else '#fbc3d2')
add('pink', a, (4, 7, 10, 10))

# ------------------------------------------------------------- glass

a = Art(20, 20)                                                             # The board outside: painted steel, two bolts.
a.rect(0, 0, 20, 20, INK).rect(1, 1, 18, 18, '#2e3639').rect(1, 1, 18, 1, '#6b7678').rect(1, 1, 1, 17, '#4a5457').rect(1, 17, 18, 2, '#1b2023').rect(18, 1, 1, 18, '#1b2023')
a.rect(4, 4, 12, 12, '#0b0f10').rect(5, 5, 10, 10, '#050807').rect(4, 16, 12, 1, '#4a5457')
add('case_board', a, (6, 6, 6, 6))
a = Art(20, 20)                                                             # The till: putty plastic gone yellow.
a.rect(0, 0, 20, 20, INK).rect(1, 1, 18, 18, '#9e9379').rect(1, 1, 18, 2, '#d8cfb8').rect(1, 2, 1, 16, '#bdb298').rect(1, 17, 18, 2, '#5b5243').rect(18, 2, 1, 17, '#7d725d')
a.cut((0, 0), (19, 0), (0, 19), (19, 19))
a.rect(4, 5, 12, 10, '#3b352c').rect(5, 6, 10, 8, '#04100c').rect(4, 15, 12, 1, '#d8cfb8')
add('case_till', a, (6, 7, 6, 6))
a = Art(16, 7)                                                              # The slot the paper comes out of.
a.rect(0, 0, 16, 7, INK).rect(1, 1, 14, 5, '#7d725d').rect(1, 1, 14, 1, '#d8cfb8').rect(3, 3, 10, 2, '#0b0f10').cut((0, 0), (15, 0))
add('slot', a, (5, 0, 5, 0))
a = Art(4, 12)                                                              # What the board hangs from.
a.rect(0, 0, 4, 12, INK).rect(1, 0, 1, 12, '#6b7678').rect(2, 0, 1, 12, '#2e3639')
add('hanger', a, (0, 0, 0, 0))

# ------------------------------------------------------------- a bay of shelving

a = Art(10, 12)
a.rect(0, 0, 10, 12, '#2c625c').rect(0, 0, 1, 12, INK).rect(1, 0, 1, 12, '#74bda5').rect(2, 0, 1, 12, '#3f7f74').rect(8, 0, 1, 12, '#17393a').rect(9, 0, 1, 12, INK)
a.rect(4, 3, 2, 6, '#071011').rect(4, 9, 2, 1, '#4a9e88')
add('post', a)
a = Art(10, 5)
a.rect(0, 0, 10, 5, INK).rect(1, 1, 8, 3, '#236b5d').rect(1, 1, 8, 1, '#b6e4c5').rect(1, 3, 8, 1, '#1b5549')
add('post_cap', a)
a = Art(12, 12, '#163233')
a.rect(0, 0, 12, 1, '#1b3b3b').rect(5, 6, 2, 2, '#102a2a')
add('back', a)
a = Art(12, 4)                                                              # A shelf seen from just above.
a.rect(0, 0, 12, 3, '#3f7f74').rect(0, 0, 12, 1, '#8fc3aa').rect(0, 3, 12, 1, '#071011')
add('shelf', a, (2, 0, 2, 0))
a = Art(12, 12)                                                             # A well cut into the back panel, for lists.
a.rect(0, 0, 12, 12, '#0d2323').rect(0, 0, 12, 1, '#071011').rect(0, 0, 1, 12, '#071011').rect(0, 11, 12, 1, '#2c625c').rect(11, 0, 1, 12, '#1f4b49')
add('well', a, (3, 3, 3, 3))
a = Art(6, 10)
a.rect(0, 0, 6, 10, INK).rect(1, 1, 4, 8, '#4a9e88').rect(1, 1, 4, 1, '#b6e4c5').rect(1, 8, 4, 1, '#1b5549')
add('grip', a, (2, 3, 2, 3))

# ------------------------------------------------------------- papers of the trade

a = Art(20, 26)                                                             # A time card: manila, a notch at the top corner.
a.rect(0, 0, 20, 26, INK).rect(1, 1, 18, 24, '#e6d2a2').rect(1, 1, 18, 1, '#f7e8c4').rect(1, 24, 18, 1, '#b3996a').rect(1, 1, 1, 24, '#f7e8c4')
for i in range(5):
    a.rect(15 + i, 0, 5 - i, 1 + i, INK)
    for j in range(5):
        if i > j:
            a.a[j, 15 + i] = 0
a.line(15, 0, 19, 4, INK)
add('card', a, (4, 8, 8, 4))
a = Art(26, 32)                                                             # A lost-property tag, for a string.
a.rect(0, 0, 26, 32, INK).rect(1, 1, 24, 30, '#d9b071').rect(1, 1, 24, 1, '#f0d29c').rect(1, 30, 24, 1, '#a67d42').rect(24, 1, 1, 30, '#bb9150')
for i in range(7):
    for j in range(7 - i):
        a.cut((i, j), (25 - i, j))
    a.px(i, 6 - i, INK).px(25 - i, 6 - i, INK)
    a.px(i, 7 - i, INK).px(25 - i, 7 - i, INK)
add('tag', a, (8, 14, 8, 4))
a = Art(11, 11)                                                             # The ring its string goes through. It is not stretched with the tag.
a.disc(5.5, 5.5, 5.2, INK).disc(5.5, 5.5, 4.2, '#c94b42').on(2, 2, 5, 1, '#e8857a').disc(5.5, 5.5, 2.2, INK)
add('tag_ring', a)
a = Art(7, 7)                                                               # A nail in the wall, with nothing on it.
a.disc(3.5, 3.5, 3.4, INK).disc(3.5, 3.5, 2.4, '#8d979a').dots('#d7dde0', (2, 2), (3, 2), (2, 3))
add('nail', a)
a = Art(16, 12)                                                             # One slat of the shutter.
a.rect(0, 0, 16, 12, '#6b7678').rect(0, 0, 16, 1, '#1b2023').rect(0, 1, 16, 1, '#939d9c').rect(0, 2, 16, 2, '#7d898a').rect(0, 8, 16, 2, '#4a5457').rect(0, 10, 16, 2, '#2e3639')
add('slat', a)
a = Art(16, 14)
a.rect(0, 0, 16, 14, '#4a5457').rect(0, 0, 16, 1, INK).rect(0, 1, 16, 2, '#939d9c').rect(0, 10, 16, 2, '#2e3639').rect(0, 12, 16, 2, '#0b0f10')
add('slat_foot', a)
a = Art(24, 7)
a.rect(0, 0, 24, 7, INK).rect(1, 1, 22, 5, '#ffb84a').rect(1, 1, 22, 1, '#fff0c4').rect(1, 5, 22, 1, '#a5630f').rect(4, 3, 16, 2, '#1b2023')
add('slat_grip', a)

# Below the floor line, for somebody you have never seen there: floor tiles, and the dust and boot marks on them.
a = Art(44, 60, '#465149')
for y in range(0, 60, 10):
    for x in range(0, 44, 11):
        if (x // 11 + y // 10) % 2:
            a.rect(x, y, 11, 10, '#414b44')
        a.rect(x, y, 10, 1, '#4f5b52')
for y in range(9, 60, 10):
    a.rect(0, y, 44, 1, '#333c36')
for x in range(10, 44, 11):
    a.rect(x, 0, 1, 60, '#333c36')
for x, y in ((9, 7), (25, 30), (12, 45)):                                    # Boot marks: a sole and a heel.
    a.on(x, y, 4, 7, '#5f523c').on(x + 1, y - 1, 2, 1, '#5f523c').on(x, y + 9, 4, 3, '#5f523c').on(x, y + 2, 4, 1, '#4a4334').on(x, y + 4, 4, 1, '#4a4334')
for x, y in ((3, 3), (5, 21), (19, 12), (31, 5), (38, 17), (35, 47), (22, 55), (4, 36), (40, 38), (29, 22), (17, 34), (7, 57), (33, 57), (24, 3), (41, 52), (18, 26)):
    a.on(x, y, 2, 1, '#6d6147')
for x, y in ((14, 21), (32, 40), (2, 48), (27, 49), (36, 28), (20, 41), (8, 30), (15, 3)):
    a.on(x, y, 1, 1, '#7d7153')
add('dirt', a)


def coat(w, h):
    """Somebody you have not met: the shape of a coat and a hat."""
    a = Art(44, 60)
    c, l = '#2f4a48', '#3f625f'
    a.disc(22, 12, 5.4, c, 6).rect(13, 9, 18, 2, c).poly([(16, 9), (28, 9), (26, 3), (18, 3)], c)
    a.poly([(16, 18), (28, 18), (33, 23), (34, 43), (31, 43), (31, 50), (13, 50), (13, 43), (10, 43), (11, 23)], c)
    a.rect(15, 50, 5, 8, c).rect(24, 50, 5, 8, c).rect(14, 57, 7, 2, c).rect(23, 57, 7, 2, c)
    a.on(18, 4, 2, 5, l).on(12, 23, 2, 20, l).on(17, 19, 2, 30, l)
    return a.edge('#1b3231')


add('nobody', coat(44, 60))
face = Art(30, 30)
face.a[:] = coat(44, 60).a[1:31, 7:37]
add('nobody_face', face)

# ------------------------------------------------------------- the pointer: cut from a ticket, and the clerk's own hand

for name, rows in {
    'pointer': """
X.......
XX......
XoX.....
XooX....
XoooX...
XooooX..
XoooooX.
XooooooX
XooooXXX
XooXoX..
XoXXooX.
XX..XoX.
.....X..""",
    'pointer_hand': """
....XX.......
...XooX......
...XooX......
...XooX......
...XooXXX....
...XooXooXX..
.XXXooXooXsX.
XosXooooooosX
XoooooooooosX
.XooooooooosX
.XoooooooosX.
..XoooooosX..
..XXXXXXXXX..
..XtttttttX..
..XXXXXXXXX..""",
    'pointer_grab': """
....XXXXX....
..XXoXoXoXX..
..XooXoXoXsX.
.XXooXoXooXsX
XosXooooooosX
XoooooooooosX
.XooooooooosX
.XoooooooosX.
..XoooooosX..
..XXXXXXXXX..
..XtttttttX..
..XXXXXXXXX..""",
}.items():
    rows = rows.strip('\n').split('\n')
    a = Art(max(map(len, rows)), len(rows))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.':
                a.px(x, y, {'X': INK, 'o': '#f8f4e8', 's': '#cbbb97', 't': '#4a9e88'}[c])
    add(name, a)

# ------------------------------------------------------------- keys and pads

LETTER = {
    'A': ['.##.', '#..#', '#..#', '####', '#..#', '#..#', '#..#'], 'B': ['###.', '#..#', '#..#', '###.', '#..#', '#..#', '###.'],
    'X': ['#...#', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '#...#'], 'Y': ['#...#', '#...#', '.#.#.', '..#..', '..#..', '..#..', '..#..'],
    'L': ['#..', '#..', '#..', '#..', '#..', '#..', '###'], 'R': ['###.', '#..#', '#..#', '###.', '#.#.', '#..#', '#..#'],
    '1': ['.#.', '##.', '.#.', '.#.', '.#.', '.#.', '###'], '2': ['##.', '..#', '..#', '.#.', '#..', '#..', '###'], '3': ['##.', '..#', '..#', '##.', '..#', '..#', '##.'],
    'T': ['###', '.#.', '.#.', '.#.', '.#.', '.#.', '.#.'],
    'cross': ['#.....#', '.#...#.', '..#.#..', '...#...', '..#.#..', '.#...#.', '#.....#'], 'circle': ['..###..', '.#...#.', '#.....#', '#.....#', '#.....#', '.#...#.', '..###..'],
    'square': ['#######', '#.....#', '#.....#', '#.....#', '#.....#', '#.....#', '#######'], 'triangle': ['...#...', '...#...', '..#.#..', '..#.#..', '.#...#.', '.#...#.', '#######'],
}


def cap(name, face, light, side):
    a = Art(14, 16)
    a.rect(0, 0, 14, 16, INK).rect(1, 1, 12, 14, side).rect(1, 1, 12, 11, face).rect(1, 1, 12, 1, light)
    a.cut((0, 0), (13, 0), (0, 15), (13, 15)).px(1, 11, side).px(12, 11, side)
    add(name, a, (4, 4, 4, 5))


cap('key', '#f3ebd5', '#ffffff', '#b09f80')
cap('key_your', '#e86a32', '#ffb98a', '#8f3518')
cap('key_off', '#6f7d78', '#8d9a94', '#46524e')


def round_button(name, letter, colour):
    a = Art(16, 16)
    a.disc(8, 8, 8, INK).disc(8, 8, 7, '#0b1220').disc(8, 7.4, 6.6, '#35495f').disc(8, 8, 6.2, '#243449')
    g = LETTER[letter]
    a.art(8 - (len(g[0]) + 1) // 2 + (len(g[0]) % 2 == 0), 5, g, {'#': colour})
    add(name, a)


for n, c in {'A': '#86c25b', 'B': '#f0806f', 'X': '#7fbdf5', 'Y': '#ffd23b'}.items():
    round_button('xbox_' + n.lower(), n, c)
for n, c in {'cross': '#a9c8ff', 'circle': '#ff8f8f', 'square': '#f3a6dd', 'triangle': '#7fe0b4'}.items():
    round_button('ps_' + n, n, c)


def shoulder(name, letters, trigger):
    a = Art(20, 16)
    if trigger:
        a.poly([(3, 1), (17, 1), (20, 7), (20, 15), (0, 15), (0, 7)], INK).poly([(4, 2), (16, 2), (19, 7.5), (19, 14), (1, 14), (1, 7.5)], '#35495f')
        a.on(1, 12, 18, 2, '#172333').on(5, 2, 10, 1, '#7590a8')
    else:
        a.poly([(4, 2), (16, 2), (20, 6), (20, 14), (0, 14), (0, 6)], INK).poly([(4.4, 3), (15.6, 3), (19, 6.4), (19, 13), (1, 13), (1, 6.4)], '#35495f')
        a.on(1, 12, 18, 1, '#172333').on(5, 3, 10, 1, '#7590a8')
    w = sum(len(LETTER[c][0]) + 1 for c in letters) - 1
    x = 10 - w // 2
    for c in letters:
        a.art(x, 5, LETTER[c], {'#': '#f3ebd5'})
        x += len(LETTER[c][0]) + 1
    add(name, a)


for s in 'LR':
    shoulder('xbox_%sb' % s.lower(), s + 'B', False)
    shoulder('xbox_%st' % s.lower(), s + 'T', True)
    shoulder('ps_%s1' % s.lower(), s + '1', False)
    shoulder('ps_%s2' % s.lower(), s + '2', True)


def stick(name, letter, press):
    a = Art(16, 16)
    a.disc(8, 8, 8, INK).disc(8, 8, 7, '#172333').disc(8, 8, 5.4, '#4d6580').disc(8, 8, 4.8, '#35495f')
    if letter:
        g = LETTER[letter]
        a.art(8 - len(g[0]) // 2, 4 if not press else 2, g, {'#': '#f3ebd5'})
    if press:
        a.rect(6, 10, 5, 1, '#ffb84a').rect(7, 11, 3, 1, '#ffb84a').px(8, 12, '#ffb84a')
    add(name, a)


for s in 'LR':
    stick('pad_%s' % s.lower(), s, False)
    stick('pad_%s3' % s.lower(), s, True)


def cross(name, lit=()):
    a = Art(16, 16)
    a.rect(5, 0, 6, 16, INK).rect(0, 5, 16, 6, INK).rect(6, 1, 4, 14, '#35495f').rect(1, 6, 14, 4, '#35495f').rect(6, 1, 4, 1, '#7590a8').rect(1, 6, 5, 1, '#7590a8').rect(10, 6, 5, 1, '#7590a8').rect(6, 14, 4, 1, '#172333')
    for d in lit:
        a.rect(*{'up': (6, 1, 4, 5), 'down': (6, 10, 4, 5), 'left': (1, 6, 5, 4), 'right': (10, 6, 5, 4)}[d], '#ffb84a')
    add(name, a)


cross('pad_dpad')
for d in ('up', 'down', 'left', 'right'):
    cross('pad_' + d, (d,))


def small(name, rows):
    a = Art(16, 16)
    a.rect(0, 3, 16, 10, INK).rect(1, 4, 14, 8, '#35495f').rect(1, 4, 14, 1, '#7590a8').rect(1, 11, 14, 1, '#172333').cut((0, 3), (15, 3), (0, 12), (15, 12))
    a.art(8 - len(rows[0]) // 2, 5, rows, {'#': '#f3ebd5'})
    add(name, a)


small('xbox_menu', ['#######', '.......', '#######', '.......', '#######'])
small('xbox_view', ['#####..', '#...#..', '#.#####', '###...#', '..#####'])
small('ps_options', ['#######', '#######', '.......', '#######', '#######'])
small('ps_create', ['#..#..#', '.#.#.#.', '.......', '#######', '#######'])

a = Art(16, 16)
a.poly([(3, 6), (5, 1), (11, 1), (13, 6), (13, 12), (10, 16), (6, 16), (3, 12)], INK).poly([(4, 6), (5.6, 2), (10.4, 2), (12, 6), (12, 12), (9.6, 15), (6.4, 15), (4, 12)], '#f3ebd5')
a.rect(4, 7, 8, 1, INK).rect(8, 1, 1, 7, INK).on(4, 2, 4, 5, '#e86a32').on(3, 1, 1, 6, INK)
add('mouse_left', a)
b = Art(16, 16)
b.a[:] = a.a
b.a[b.a[..., 0] == 0xe8] = (0xf3, 0xeb, 0xd5, 255)
b.rect(9, 2, 3, 5, '#e86a32').rect(12, 1, 1, 6, INK).rect(11, 2, 1, 2, INK).rect(11, 2, 1, 2, '#e86a32')
add('mouse_right', b)
a = Art(16, 16)
a.art(3, 1, ['...##.....', '...##.....', '...##.....', '...####...', '...######.', '##.#######', '##########', '##########', '.#########', '..########', '..#######.', '...######.', '...######.'], {'#': '#f3ebd5'})
add('touch', a.edge())
