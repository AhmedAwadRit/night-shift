"""The 25 things on sale, and the crate they come in, at 24 by 24. Shapes and colours are those of the models on
the shelves, so what you pick up and what the ticket shows are the same thing. Light from the top left."""
from draw import INK, Art

P = {}


def product(f):
    a = Art(24, 24)
    f(a)
    P[f.__name__] = a.edge()


@product
def sandwich(a):
    for i, c in reversed(list(enumerate(['#f6dda6', '#4f9b45', '#ffd23b', '#c94b42', '#e9c27e', '#cf9b54']))):
        a.poly([(1, 5 + i), (23, 5 + i), (12, 16 + i)], c)
    a.rect(1, 4, 22, 2, '#b8743a').rect(2, 4, 20, 1, '#d9a05c').rect(4, 6, 7, 1, '#fff0c8')
    a.dots('#e6c17c', (7, 8), (12, 9), (15, 8), (11, 12), (9, 7), (17, 7)).dots('#86c25b', (4, 9), (8, 13), (16, 12), (19, 9))


@product
def water(a):
    a.rect(8, 9, 8, 13, '#8fdcff').rect(9, 7, 6, 2, '#8fdcff').rect(10, 5, 4, 2, '#8fdcff')
    a.on(9, 7, 1, 14, '#e4faff').on(14, 9, 2, 13, '#4db4e6').on(8, 21, 8, 1, '#4db4e6')
    a.rect(8, 12, 8, 6, '#1f7fd6').on(9, 12, 1, 6, '#6fb6f2').on(14, 12, 2, 6, '#165aa0')
    a.dots('#ffffff', (10, 15), (11, 14), (12, 15), (13, 14))
    a.rect(10, 2, 4, 3, '#f4f8fb').rect(13, 2, 1, 3, '#b9c6cf')


@product
def newspaper(a):
    a.rect(4, 4, 18, 16, '#b5b1a2').rect(2, 5, 19, 16, '#f3f0e3').rect(2, 20, 19, 1, '#c9c5b4').rect(20, 5, 1, 16, '#c9c5b4')
    a.word(4, 7, 'NEWS', '#1d1d22').rect(4, 13, 15, 1, '#1d1d22')
    a.rect(4, 15, 7, 4, '#6b7678').rect(4, 17, 4, 2, '#4a5457').dots('#c0c8c5', (9, 15), (8, 15))
    for y in (15, 17):
        a.rect(12, y, 7, 1, '#8b887c')


@product
def painkillers(a):
    a.poly([(3, 9), (18, 9), (21, 5), (6, 5)], '#ffffff').poly([(18, 9), (21, 5), (21, 14), (18, 18)], '#b9c6cf')
    a.rect(3, 9, 15, 9, '#eef3f5').rect(3, 12, 15, 3, '#d93a30').poly([(18, 12), (21, 8), (21, 11), (18, 15)], '#96261f')
    a.rect(3, 9, 15, 1, '#ffffff').rect(5, 13, 8, 1, '#ffffff')
    a.rect(11, 16, 11, 6, INK).rect(12, 17, 9, 4, '#ffffff').rect(12, 17, 5, 4, '#d93a30').rect(12, 17, 4, 1, '#f08a80').rect(17, 20, 4, 1, '#b9c6cf')


@product
def socks(a):
    def sock(x, y, dark):
        a.rect(x, y, 7, 13, '#c94b42').rect(x, y + 11, 12, 6, '#c94b42').cut((x + 11, y + 11)).on(x + 11, y + 12, 1, 4, '#c94b42')
        for i in range(3, 17, 4):
            a.on(x, y + i, 12, 2, '#fff1d2')
        a.rect(x, y, 7, 3, '#fff1d2').on(x + 9, y + 11, 3, 6, '#fff1d2').on(x, y + 14, 2, 3, '#fff1d2')
        a.on(x + 6, y + 2, 1, 9, '#e0a48c' if not dark else '#8f3a34').on(x + 2, y + 16, 10, 1, '#d3a98a')
        if dark:
            a.on(x, y, 12, 1, '#d3c4a2')
    sock(2, 2, True)
    a.rect(8, 4, 1, 14, INK).rect(8, 4, 8, 1, INK)
    sock(9, 5, False)


@product
def bulb(a):
    a.disc(12, 8, 6.4, '#ffe27a').on_disc(11, 7, 5, '#fff2a0').on_disc(9.6, 5.6, 2, '#ffffff').dots('#d98a1f', (11, 9), (13, 9), (12, 10), (11, 11), (13, 11), (12, 12))
    a.rect(10, 14, 5, 2, '#a9b2b8').rect(13, 14, 2, 2, '#6b7678')
    a.rect(5, 16, 14, 6, '#2766c4').rect(5, 16, 14, 1, '#5b93e0').rect(5, 18, 14, 2, '#ffd23b').rect(17, 16, 2, 6, '#1b4a93').rect(17, 18, 2, 2, '#c99a1c')


@product
def coffee(a):
    a.poly([(6, 6), (18, 6), (16.6, 22), (7.4, 22)], '#f5efe2').on(15, 6, 3, 16, '#cfc4ad').on(7, 6, 2, 16, '#ffffff')
    a.on(6, 10, 12, 8, '#8a5a33').on(7, 10, 2, 8, '#b07a4a').on(15, 10, 3, 8, '#66401f').on(6, 10, 12, 1, '#a56f41')
    a.rect(5, 4, 14, 2, '#3b322c').rect(6, 2, 12, 2, '#4d423a').rect(6, 2, 8, 1, '#7d6e62').rect(16, 4, 3, 2, '#231d19')
    a.disc(12, 14, 2.6, '#f5efe2').dots('#8a5a33', (12, 12), (11, 13), (12, 14), (11, 15))


@product
def crisps(a):
    a.poly([(5, 4), (19, 4), (20.5, 12), (19, 20), (5, 20), (3.5, 12)], '#ffc81f')
    a.on(5, 5, 2, 14, '#ffe27a').on(17, 5, 4, 15, '#d9951a').on(16, 9, 1, 8, '#eeb01c')
    a.rect(5, 2, 14, 3, '#e8401f').rect(5, 4, 14, 1, '#a82a12').rect(5, 20, 14, 2, '#e8401f').dots('#ff8a6a', *[(x, 2) for x in range(5, 19, 2)])
    a.dots('#a82a12', *[(x, 21) for x in range(6, 19, 2)])
    a.disc(12, 12, 5, '#ffffff', 4.4).disc(12, 12, 3, '#e8401f', 2.6).dots('#ff8a6a', (11, 11), (10, 11))


@product
def candles(a):
    # Each stands clear of its neighbours, or five candles and a ribbon look like a birthday cake.
    for x, y in ((3, 11), (8, 5), (13, 8), (18, 12)):
        a.rect(x, y, 4, 22 - y, '#fff3d8').rect(x + 3, y, 1, 22 - y, '#cbb88c').rect(x, y, 4, 1, '#ffffff').px(x + 1, y - 1, '#5b4a36').px(x + 1, y + 1, '#d3c4a2')
    for x in (7, 12, 17):
        a.rect(x, 9 if x == 7 else 12 if x == 17 else 8, 1, 7, INK).rect(x, 19, 1, 3, INK)
    a.rect(3, 15, 19, 4, '#d43a34').rect(3, 15, 19, 1, '#f0766a').rect(3, 18, 19, 1, '#96261f').rect(11, 14, 3, 6, '#e8574d').px(12, 16, '#96261f')
    for x, y in ((9, 3), (14, 6)):
        a.rect(x - 1, y - 1, 3, 2, '#ffb84a').px(x, y - 2, '#ffb84a').px(x, y, '#fff0c4')


@product
def fizz(a):
    a.rect(7, 4, 10, 17, '#e81f4f').rect(8, 3, 8, 1, '#e8edf0').rect(7, 4, 10, 1, '#aab4bb').rect(8, 21, 8, 1, '#aab4bb').rect(10, 2, 4, 1, '#aab4bb')
    a.on(8, 5, 2, 16, '#ff7a94').on(14, 5, 3, 16, '#ad1238')
    a.rect(7, 10, 10, 5, '#ffffff').on(14, 10, 3, 5, '#c9d0d6').dots('#ffffff', (9, 9), (12, 8), (11, 6)).dots('#e81f4f', (9, 12), (11, 11), (12, 13))


@product
def fishflakes(a):
    a.rect(5, 6, 14, 15, '#ff7a1c').rect(6, 21, 12, 1, '#c9560c').on(6, 6, 2, 15, '#ffae6e').on(16, 6, 3, 15, '#c9560c')
    a.rect(5, 10, 14, 8, '#17508f').on(6, 10, 2, 8, '#3f7fc4').on(16, 10, 3, 8, '#0f3866')
    a.rect(4, 2, 16, 5, '#ffd23b').rect(4, 2, 16, 1, '#fff0a0').rect(17, 3, 3, 4, '#c99a1c').rect(4, 6, 16, 1, '#c99a1c')
    a.disc(11, 14, 3.4, '#ffd23b', 2.3).dots('#ffd23b', (15, 12), (15, 13), (15, 14), (15, 15), (14, 14), (14, 13)).px(9, 13, '#0b1220')


@product
def salt(a):
    a.rect(7, 4, 10, 18, '#1d58b8').rect(8, 3, 8, 1, '#3f7fd8').on(8, 4, 2, 18, '#5b93e0').on(14, 4, 3, 18, '#123c80')
    a.rect(7, 8, 10, 9, '#ffffff').on(15, 8, 2, 9, '#c9d4dd')
    a.rect(12, 1, 5, 2, '#d6dde3').rect(16, 2, 1, 1, '#8b9aa5').rect(12, 1, 3, 1, '#ffffff')
    a.art(9, 9, ['.###', '#...', '#...', '.##.', '...#', '...#', '###.'], {'#': '#1d58b8'})


@product
def plantfood(a):
    a.poly([(8, 8), (16, 8), (19, 11), (19, 22), (5, 22), (5, 11)], '#1f8f3e').on(6, 9, 2, 13, '#4fbf6a').on(16, 9, 3, 13, '#146029')
    a.rect(9, 6, 6, 2, '#1f8f3e').rect(8, 2, 8, 4, '#f4f8fb').rect(14, 2, 2, 4, '#b9c6cf').rect(8, 5, 8, 1, '#b9c6cf')
    a.rect(7, 12, 10, 8, '#fff6cf')
    a.rect(11, 15, 1, 4, '#2f7337').dots('#3fbf4d', (12, 14), (13, 13), (14, 13), (13, 14), (14, 14), (12, 15), (13, 15)).dots('#2f7337', (10, 15), (9, 14), (8, 14), (9, 15), (10, 16))


@product
def pickles(a):
    a.poly([(6, 7), (18, 7), (20, 10), (20, 20), (18, 22), (6, 22), (4, 20), (4, 10)], '#86a024').on(17, 8, 3, 14, '#66801a').on(4, 9, 16, 1, '#c6dc62')
    for x, y in ((6, 10), (11, 11), (15, 10), (5, 15), (9, 16), (14, 15), (7, 19), (12, 20)):
        a.on(x, y - 1, 3, 5, '#e4e2b6').on(x - 1, y, 5, 3, '#e4e2b6').on(x, y - 1, 2, 2, '#fffdea').on(x - 1, y, 2, 1, '#fffdea').on(x + 3, y + 1, 1, 2, '#b9b884').on(x, y + 3, 3, 1, '#b9b884')
    a.on(5, 10, 1, 10, '#e6f5a8')
    a.rect(6, 2, 12, 5, '#d9a52b').rect(6, 2, 12, 1, '#ffe08a').rect(15, 3, 3, 4, '#a5741a').rect(6, 6, 12, 1, '#a5741a')


@product
def birdseed(a):
    a.poly([(5, 5), (19, 5), (20.5, 13), (19.5, 22), (4.5, 22), (3.5, 13)], '#e6c98c').on(5, 6, 2, 16, '#f6e3b4').on(17, 6, 4, 16, '#bb985a')
    a.rect(5, 2, 14, 4, '#2f8f4a').rect(5, 2, 14, 1, '#6fc487').rect(5, 5, 14, 1, '#1d5e30')
    a.disc(11, 13.5, 4, '#3f86d8', 3).disc(14.5, 10.5, 2.2, '#3f86d8').dots('#ffb01f', (17, 10), (17, 11), (18, 10)).px(15, 10, '#0b1220')
    a.dots('#2a5fa3', (8, 13), (9, 14), (10, 14), (11, 14), (7, 12), (6, 11)).dots('#8a5a2c', (8, 19), (11, 20), (14, 19), (16, 17), (13, 18), (9, 17)).dots('#e8892c', (10, 17), (12, 17))


@product
def biscuits(a):
    a.rect(5, 5, 11, 17, '#c9252b').on(6, 5, 2, 17, '#ef6a62').on(13, 5, 3, 17, '#8c1418')
    a.disc(10.5, 4.5, 5.5, '#e9b45f', 2.6).on_disc(10, 4, 3.6, '#f9dc9c', 1.4).rect(5, 11, 11, 5, '#fff2c4').rect(13, 11, 3, 5, '#d3c4a2').rect(7, 13, 5, 1, '#c9252b')
    a.disc(16.5, 17.5, 5.6, INK).disc(16.5, 17.5, 4.6, '#d99a45').on_disc(16, 17, 3.4, '#f0be70').dots('#9a6228', (15, 16), (17, 15), (18, 18), (15, 19), (17, 17))


@product
def ice(a):
    a.poly([(8, 7), (16, 7), (20, 11), (21, 19), (19, 22), (5, 22), (3, 19), (4, 11)], '#aee4fb')
    for x, y in ((6, 10), (12, 9), (4, 15), (10, 15), (15, 15)):
        a.on(x, y, 5, 5, '#d8f6ff').on(x, y, 5, 1, '#ffffff').on(x, y, 1, 5, '#ffffff').on(x + 5, y, 1, 6, '#5fb4dc').on(x, y + 5, 5, 1, '#5fb4dc')
    a.rect(9, 5, 6, 2, '#1f6fd6').rect(9, 5, 6, 1, '#6fb0f5').poly([(7, 2), (17, 2), (14, 5), (10, 5)], '#cdefff').dots('#5fb4dc', (11, 3), (13, 3), (12, 4))


@product
def peas(a):
    a.poly([(3, 6), (21, 6), (22, 13), (21, 21), (3, 21), (2, 13)], '#1fa03c').on(3, 7, 2, 14, '#5fd078').on(19, 7, 3, 14, '#12692a')
    a.rect(3, 3, 18, 3, '#ffffff').rect(3, 5, 18, 1, '#b9c6cf').dots('#d9e6ec', *[(x, 3) for x in range(4, 21, 2)])
    a.poly([(4, 20), (4.5, 16.5), (9, 12), (16, 8.6), (20.4, 8), (19.6, 12), (15, 16.6), (8.6, 19.8)], '#0f5a22')
    for x, y in ((8, 16.6), (11.8, 14.4), (15.7, 12)):
        a.on_disc(x, y, 2.3, '#5fd040').on_disc(x - .5, y - .5, 1.4, '#c4ff8f')
    a.poly([(4, 20), (9.4, 18.4), (15.4, 15), (19.6, 10), (19.6, 12.6), (15.6, 17.6), (9, 20.8)], '#8ff05a').on(6, 20, 5, 1, '#4fc23a')
    a.dots('#ffffff', (6, 9), (7, 8), (7, 10), (8, 9), (7, 9))


@product
def lolly(a):
    a.rect(10, 17, 4, 5, '#e9c890').rect(13, 17, 1, 5, '#b98f52')
    a.rect(6, 5, 12, 12, '#ffd21f').rect(7, 3, 10, 2, '#ffd21f').rect(9, 2, 6, 1, '#ffd21f').rect(7, 17, 10, 1, '#d9a51a')
    a.on(6, 2, 12, 6, '#f0244a').on(6, 8, 12, 5, '#ff7a1c').on(7, 4, 2, 4, '#ff8aa0').on(7, 8, 2, 5, '#ffb27a').on(7, 13, 2, 4, '#fff0a0')
    a.on(16, 4, 2, 4, '#b01233').on(16, 8, 2, 5, '#c9560c').on(16, 13, 2, 4, '#d9a51a')


@product
def chocolate(a):
    a.rect(6, 1, 12, 9, '#6f4526')
    for x in (6, 12):
        a.rect(x, 1, 5, 4, '#8f5c34').rect(x, 1, 5, 1, '#b98250').rect(x, 6, 5, 3, '#8f5c34')
    a.poly([(4, 9), (6, 7), (8, 9), (10, 7), (12, 9), (14, 7), (16, 9), (18, 7), (20, 9), (20, 12), (4, 12)], '#ffce3a')
    a.rect(4, 10, 16, 12, '#5b2a8c').rect(4, 10, 16, 1, '#ffce3a').rect(4, 11, 2, 11, '#8a55c0').rect(18, 11, 2, 11, '#3f1a66')
    a.rect(7, 14, 10, 4, '#ffffff').rect(8, 15, 8, 1, '#5b2a8c').rect(8, 16, 5, 1, '#5b2a8c')


@product
def glue(a):
    a.rect(4, 2, 16, 20, '#ffde2e').rect(4, 2, 16, 5, '#1b1c22').rect(18, 7, 2, 15, '#d9a51a').rect(10, 3, 4, 2, '#fff6cf').rect(4, 7, 1, 15, '#fff0a0')
    a.rect(10, 7, 4, 4, '#e8281f').rect(11, 6, 2, 1, '#e8281f').rect(10, 7, 1, 4, '#ff8a80')
    a.poly([(9, 11), (15, 11), (17, 20), (7, 20)], '#ffffff').on(15, 13, 2, 7, '#c9d0d6').rect(9, 14, 6, 3, '#2f86e0').rect(6, 20, 12, 1, '#b9c6cf')


@product
def milk(a):
    a.rect(5, 10, 10, 12, '#ffffff').rect(15, 10, 4, 12, '#b9cbd9').poly([(5, 10), (15, 10), (16, 5), (7, 5)], '#e4edf2').poly([(15, 10), (19, 10), (17, 5), (16, 5)], '#93aabb')
    a.rect(6, 2, 12, 3, '#ffffff').rect(6, 2, 12, 1, '#7fbdf5').rect(6, 4, 12, 1, '#b9cbd9').rect(5, 10, 10, 1, '#c9d6df')
    a.rect(5, 15, 10, 4, '#2f86e0').rect(15, 15, 4, 4, '#1b5da3').rect(5, 15, 10, 1, '#7fbdf5')
    a.poly([(5, 15), (8, 12), (10, 15)], '#2f86e0').poly([(10, 15), (13, 13), (15, 15)], '#2f86e0').dots('#ffffff', (7, 17), (8, 17), (11, 17), (12, 17))


@product
def hotdog(a):
    a.poly([(4, 6), (20, 6), (22, 9), (22, 12), (2, 12), (2, 9)], '#e9b468').on(4, 6, 16, 2, '#fbe0a6')
    a.rect(1, 9, 22, 5, '#c2401f').cut((1, 9), (22, 9), (1, 13), (22, 13)).on(2, 9, 20, 1, '#ee7a52').on(1, 13, 22, 1, '#7f2510')
    a.poly([(2, 14), (22, 14), (23, 16), (21, 20), (3, 20), (1, 16)], '#e2a352').on(1, 14, 22, 1, '#fbe0a6').on(2, 15, 20, 1, '#f0bd70').on(2, 18, 20, 2, '#b5763a')
    for i, y in enumerate([11, 10, 10, 11, 12, 12] * 3):
        a.px(3 + i, y, '#ffe23a').px(3 + i, y + 1, '#d9a51a')


@product
def noodles(a):
    # A paper cup, sticks in it, and what hangs over the edge.
    a.poly([(5, 9), (19, 9), (17, 22), (7, 22)], '#f4ead2').on(15, 9, 4, 13, '#cdbd98').on(6, 9, 2, 13, '#ffffff')
    a.on(5, 13, 14, 6, '#d43a34').on(6, 13, 2, 6, '#f0766a').on(15, 13, 4, 6, '#96261f')
    a.dots('#fff3d8', (9, 15), (10, 16), (11, 15), (12, 16), (13, 15), (14, 16))
    a.rect(4, 6, 16, 3, '#ffd872').rect(4, 8, 16, 1, '#d9982e').dots('#fff3c0', (5, 6), (8, 6), (9, 7), (13, 6), (16, 7)).dots('#d9982e', (7, 7), (11, 7), (14, 7))
    a.rect(7, 9, 1, 3, '#ffd872').rect(10, 9, 1, 2, '#ffd872').rect(4, 8, 1, 3, '#ffd872')
    for i in range(6):
        a.px(14 + i, 6 - i, '#b5763a').px(17 + i // 2, 6 - i, '#8a5a33')


@product
def slush(a):
    # A clear cup of blue ice with a round lid and a straw.
    a.poly([(6, 9), (18, 9), (16, 22), (8, 22)], '#4db4e6').on(7, 9, 2, 13, '#bfeaff').on(14, 9, 4, 13, '#1f7fd6')
    a.dots('#dff6ff', (10, 11), (12, 13), (11, 16), (13, 18), (10, 19), (13, 11)).dots('#1f7fd6', (11, 12), (10, 14), (12, 17))
    a.poly([(6, 8), (7, 5), (9, 4), (15, 4), (17, 5), (18, 8)], '#8fdcff').on(8, 4, 3, 4, '#e4faff').on(15, 5, 3, 3, '#4db4e6')
    a.rect(5, 8, 14, 1, '#f4f8fb').rect(15, 8, 4, 1, '#b9c6cf')
    a.rect(13, 1, 2, 6, '#e8401f').px(13, 2, '#ff8a6a').px(13, 4, '#ff8a6a').rect(13, 1, 5, 1, '#e8401f').rect(13, 0, 5, 1, '#ff8a6a')


@product
def waffle(a):
    a.disc(12, 11, 9.4, '#b5692a').disc(12, 11, 8.4, '#e9a94e')
    for i in range(4, 21, 4):
        a.on(i, 3, 1, 17, '#a85f22').on(3, i - 1, 18, 1, '#a85f22').on(i + 1, 3, 1, 17, '#f6cf86')
    a.rect(9, 7, 6, 5, '#fff0b8').rect(9, 7, 6, 1, '#ffffff').rect(9, 11, 6, 1, '#e2c26a')
    a.dots('#8a3f12', (8, 12), (8, 13), (9, 13), (9, 14), (15, 12), (16, 13), (16, 14), (16, 15), (12, 13), (12, 14))
    a.poly([(2, 15), (22, 15), (19, 22), (5, 22)], '#f3f0e3').on(17, 15, 5, 7, '#c9c5b4').dots('#e86a32', *[(x, 18) for x in range(5, 20, 3)])


@product
def meal(a):
    # A tray with a film over it, and on the sleeve what it is supposed to look like.
    a.rect(2, 8, 20, 12, '#2f6b4f').rect(2, 8, 20, 1, '#86c9a0').rect(2, 19, 20, 1, '#1b4231').rect(20, 9, 2, 10, '#1f4d39').poly([(4, 5), (20, 5), (22, 8), (2, 8)], '#4a9e78')
    a.disc(11, 14, 5.4, '#ffffff', 4.2).disc(11, 14, 4.2, '#b9c6cf', 3.0)
    a.rect(8, 12, 4, 4, '#a5552a').rect(8, 12, 4, 1, '#d98a55').rect(12, 12, 3, 2, '#86c25b').rect(12, 14, 3, 2, '#ffd23b')
    a.rect(4, 10, 3, 1, '#ffb84a').rect(16, 17, 4, 1, '#ffb84a').rect(16, 10, 3, 3, '#e8401f').px(17, 11, '#ffffff')


@product
def batteries(a):
    a.rect(3, 2, 18, 20, '#243449').rect(3, 2, 18, 4, '#29c4d6').rect(3, 2, 18, 1, '#96f0fa').rect(10, 3, 4, 1, '#f4f8fb').rect(19, 6, 2, 16, '#172333')
    for x in (4, 8, 12, 16):
        a.px(x + 1, 8, '#dfe6ea').rect(x, 9, 3, 5, '#e8892c').rect(x, 14, 3, 6, '#17181c').rect(x, 9, 1, 5, '#ffc98a').rect(x, 14, 1, 6, '#6b7678').rect(x + 2, 9, 1, 5, '#a55a12')


@product
def foil(a):
    a.poly([(12, 7), (22, 11), (22, 16), (12, 14)], '#f7fcff')
    a.rect(3, 4, 19, 7, '#c3d2dd').rect(3, 5, 19, 2, '#ffffff').rect(3, 9, 19, 2, '#8ba0ae').rect(2, 5, 1, 5, '#8ba0ae').dots('#8ba0ae', (6, 7), (12, 8), (17, 7))
    a.rect(2, 11, 20, 10, '#e63a2e').rect(2, 11, 20, 1, '#ff9a8c').rect(2, 20, 20, 1, '#96261f').rect(5, 13, 14, 5, '#ffffff').word(6, 13, 'FOIL', '#1d2a3c')
    a.dots('#dfeaf2', *[(x, 11) for x in range(3, 22, 2)])


@product
def crate(a):
    a.rect(3, 6, 18, 4, '#3a2413')
    for x, c in ((4, '#c94b42'), (8, '#ffd23b'), (12, '#4db4e6'), (16, '#4f9b45')):
        a.rect(x, 4, 4, 6, c).rect(x, 4, 1, 6, '#ffffff')
    for y in (9, 13, 17):
        a.rect(1, y, 22, 4, '#bb854f').rect(1, y, 22, 1, '#e3bd86').rect(1, y + 3, 22, 1, '#6f4526')
    a.rect(1, 8, 3, 13, '#966239').rect(20, 8, 3, 13, '#7b4e2c').rect(1, 8, 3, 1, '#e3bd86').dots('#4b2c1a', (2, 11), (2, 15), (2, 19), (21, 11), (21, 15), (21, 19)).rect(9, 14, 6, 2, '#4b2c1a')
