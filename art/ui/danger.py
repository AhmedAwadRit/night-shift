"""The three lamps beside the bus board: bulkhead lights behind a guard, full, on their last legs, and out. What they say is
told three times over: by how bright the glass is, by what can be seen inside it, and by the crack across a dead one."""
from draw import INK, Art
from kit import add


def lamp(name, glass, d=17):
    a = Art(d, d)
    c = d / 2
    a.disc(c, c, c, INK).disc(c, c, c - 1, '#6b7678').disc(c + .5, c + .5, c - 1.6, '#2e3639').disc(c, c, c - 2.4, INK)
    glass(a, c, c - 3.2)
    return add(name, a)


def full(a, c, r):
    a.disc(c, c, r, '#ffb21e').disc(c, c, r - 1, '#ffd587').disc(c - .5, c - .5, r - 2.6, '#fff6dc')
    a.dots('#fff6dc', (int(c) - 3, int(c) - 2), (int(c) - 2, int(c) - 3))


def dim(a, c, r):
    m = int(c)
    a.disc(c, c, r, '#3d2008').disc(c, c, r - 1, '#57300d')
    a.dots('#ff9a2e', (m - 2, m + 1), (m - 1, m), (m, m + 1), (m + 1, m), (m + 2, m + 1)).dots('#a5630f', (m - 2, m + 2), (m + 2, m + 2), (m - 1, m - 1), (m + 1, m - 1))


def out(a, c, r):
    m = int(c)
    a.disc(c, c, r, '#1b2226').disc(c, c, r - 1, '#242e33')
    a.dots('#7d898c', (m + 3, m - 3), (m + 2, m - 2), (m + 1, m - 2), (m, m - 1), (m, m), (m - 1, m + 1), (m - 2, m + 1), (m - 3, m + 2), (m + 1, m + 1), (m + 2, m + 2)).dots('#4a5457', (m - 3, m - 1), (m - 2, m - 2))


for n, g in (('full', full), ('dim', dim), ('out', out)):
    lamp('lamp_' + n, g)
    lamp('small_lamp_' + n, g, 11)
