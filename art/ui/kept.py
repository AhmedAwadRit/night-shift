"""The eight things that were yours, as people hand them back, at 24 by 24. Worn, and mostly blue: somebody once chose
them to go together. Named after whoever brings each one."""
from draw import INK, Art

KEPT = {}


def kept(f):
    a = Art(24, 24)
    f(a)
    KEPT[f.__name__] = a.edge()


@kept
def moth(a):                                                                # A wool scarf, folded over a peg, with a fringe.
    a.rect(7, 2, 10, 4, '#3f6fb0').rect(5, 4, 6, 15, '#3f6fb0').rect(13, 4, 6, 12, '#2f5486')
    for y in (8, 14):
        a.on(5, y, 6, 2, '#f3ebd5').on(13, y - 2, 6, 2, '#cbbb97')
    a.on(7, 2, 10, 1, '#7fa6dc').on(5, 4, 1, 15, '#6d97d2').on(10, 6, 1, 13, '#2f5486')
    for x in (5, 7, 9):
        a.rect(x, 19, 1, 3, '#f3ebd5')
    for x in (13, 15, 17):
        a.rect(x, 16, 1, 3, '#cbbb97')


@kept
def reservoir(a):                                                           # An umbrella, rolled, blue handle, with a face somebody drew on it.
    a.poly([(12, 2), (17, 13), (12, 15), (7, 13)], '#47525c').poly([(12, 2), (12, 15), (7, 13)], '#66747f')
    a.rect(11, 1, 2, 2, '#c0c8c5').rect(11, 15, 2, 5, '#8f7448')
    a.rect(11, 19, 2, 3, '#3f8fe0').rect(13, 21, 3, 2, '#3f8fe0').rect(16, 18, 2, 4, '#3f8fe0').on(11, 19, 1, 3, '#8fc4f7').on(16, 18, 1, 3, '#8fc4f7')
    a.dots('#ffffff', (10, 9), (13, 9), (10, 12), (11, 13), (12, 13), (13, 12)).rect(8, 14, 8, 1, '#2e3639')


@kept
def beetroot(a):                                                            # A pair of boots.
    def boot(x, y, c, d, l):
        a.rect(x, y, 6, 12, c).rect(x, y + 9, 10, 5, c).on(x, y, 6, 2, l).on(x, y + 2, 1, 9, l).on(x + 5, y + 2, 1, 7, d).on(x, y + 13, 10, 1, INK).on(x, y + 12, 10, 1, d)
        a.on(x + 8, y + 9, 2, 1, l)
    boot(3, 3, '#5f4430', '#40301f', '#8a6748')
    boot(11, 7, '#7a583c', '#523823', '#b08a62')
    a.dots('#4f9b45', (4, 15), (13, 20), (18, 18))


@kept
def pigeons(a):                                                             # A felt hat with a band and a feather that is not its own.
    a.poly([(7, 6), (10, 5), (12, 7), (14, 5), (17, 6), (18, 14), (6, 14)], '#6b5540').rect(2, 14, 20, 3, '#6b5540').rect(4, 17, 16, 1, '#4a3a2b')
    a.on(6, 11, 12, 3, '#233f63').on(6, 11, 12, 1, '#3f6fb0').on(7, 6, 2, 5, '#937859').on(2, 14, 20, 1, '#937859').on(16, 7, 2, 4, '#4a3a2b')
    a.poly([(16, 12), (20, 3), (21, 5), (18, 12)], '#c0c8c5').dots('#7d898a', (19, 6), (18, 9), (19, 8))


@kept
def frost(a):                                                               # Mittens on a string.
    for x, y in ((6, 2), (7, 1), (8, 1), (9, 1), (10, 2), (11, 2), (12, 2), (13, 2), (14, 1), (15, 1), (16, 2), (17, 3), (17, 4), (5, 3), (5, 4)):
        a.px(x, y, '#e6d2a4')

    def mitt(x, y, flip):
        a.rect(x, y, 7, 3, '#f3ebd5').rect(x, y + 3, 7, 8, '#c94b42').rect(x + 1, y + 11, 5, 2, '#c94b42')
        t = x + 7 if not flip else x - 2
        a.rect(t, y + 5, 2, 4, '#c94b42').on(x, y + 6, 7, 1, '#f3ebd5').on(x + (0 if not flip else 6), y + 3, 1, 8, '#e88a80' if not flip else '#8f3a34')
        a.on(x, y + 1, 7, 1, '#cbbb97')
    mitt(2, 5, False)
    mitt(15, 8, True)


@kept
def statue(a):                                                              # A pocket watch, going.
    for x, y in ((3, 3), (4, 2), (5, 2), (6, 3), (7, 4), (8, 4), (9, 3), (10, 2)):
        a.px(x, y, '#d9a52e')
    a.rect(10, 2, 4, 3, '#d9a52e').rect(11, 3, 2, 1, '#7a5a12')
    a.disc(12, 14, 8, '#d9a52e').disc(12, 14, 6.2, '#fff8e2').on_disc(9.5, 11, 2, '#ffffff')
    for x, y in ((12, 8), (12, 19), (6, 13), (17, 13)):
        a.px(x, y, '#8b887c')
    a.rect(11, 10, 2, 5, INK).rect(12, 14, 4, 1, INK).px(12, 14, '#c94b42').on(5, 9, 1, 8, '#ffe08a').on(18, 12, 2, 6, '#a5780f')


@kept
def fossil(a):                                                              # A trench coat, on a hanger.
    a.rect(11, 1, 1, 3, '#8d8872').rect(12, 1, 2, 1, '#8d8872').px(13, 2, '#8d8872')
    a.poly([(9, 4), (15, 4), (20, 7), (21, 16), (18, 16), (18, 22), (6, 22), (6, 16), (3, 16), (4, 7)], '#b99b63')
    a.on(3, 7, 2, 9, '#dcc08a').on(19, 7, 2, 9, '#8c7142').on(6, 13, 12, 2, '#7d6236').rect(11, 13, 2, 2, '#f3ebd5')
    a.poly([(9, 4), (12, 9), (11, 11), (7, 6)], '#dcc08a').poly([(15, 4), (12, 9), (13, 11), (17, 6)], '#8c7142').on(12, 10, 1, 12, '#8c7142')
    a.dots('#5a4522', (10, 11), (14, 11), (10, 17), (14, 17), (10, 20), (14, 20))


@kept
def signal(a):                                                              # A name badge. What it says cannot be read yet.
    a.rect(2, 6, 20, 13, '#f8f4e8').rect(2, 6, 20, 4, '#e86a32').on(2, 6, 20, 1, '#f39a6e').on(2, 18, 20, 1, '#cbbb97').on(21, 10, 1, 8, '#cbbb97')
    a.rect(9, 4, 6, 3, '#8d8872').rect(10, 5, 4, 1, '#c0c8c5')
    for x, w in ((5, 2), (8, 1), (10, 3), (14, 2), (17, 2)):
        a.rect(x, 13, w, 3, '#5a5343').px(x, 14, '#8a7f66')
    a.cut((2, 6), (21, 6), (2, 18), (21, 18))
