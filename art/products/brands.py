"""Lettering and marks for the packets. Drawn by hand, a letter at a time.

In this town people sell what they are called: Fontes (springs) has the water, Luz (light) the
bulbs, Salgado (salted) the salt, Pegado (stuck) the glue. All of them are ordinary surnames.

Three sizes of letter: `fat`, 6 x 10 with strokes of two, is still a word in play when it faces
the camera; `lean`, 4 x 6, and `tiny`, 3 x 5, are for the title screen and the hand. Whatever has
to be known in play is a shape or a colour, never a word."""
import random

from kit import RAMP, Pix, rgb  # noqa: F401

FACE = {
    'lean': {
        'A': '.##./#..#/#..#/####/#..#/#..#', 'B': '###./#..#/###./#..#/#..#/###.', 'C': '.###/#.../#.../#.../#.../.###', 'D': '###./#..#/#..#/#..#/#..#/###.',
        'E': '###/#../##./#../#../###', 'F': '###/#../##./#../#../#..', 'G': '.###/#.../#.../#.##/#..#/.###', 'H': '#..#/#..#/####/#..#/#..#/#..#', 'I': '#/#/#/#/#/#',
        'J': '..#/..#/..#/..#/#.#/.#.', 'K': '#..#/#.#./##../##../#.#./#..#', 'L': '#../#../#../#../#../###', 'M': '#...#/##.##/#.#.#/#...#/#...#/#...#', 'N': '#..#/##.#/##.#/#.##/#.##/#..#',
        'O': '.##./#..#/#..#/#..#/#..#/.##.', 'P': '###./#..#/#..#/###./#.../#...', 'Q': '.##./#..#/#..#/#..#/#.#./.#.#', 'R': '###./#..#/#..#/###./#.#./#..#', 'S': '.###/#.../.##./...#/...#/###.',
        'T': '###/.#./.#./.#./.#./.#.', 'U': '#..#/#..#/#..#/#..#/#..#/.##.', 'V': '#..#/#..#/#..#/#..#/.##./.##.', 'W': '#...#/#...#/#...#/#.#.#/##.##/#...#', 'Y': '#.#/#.#/#.#/.#./.#./.#.', 'X': '#..#/#..#/.##./.##./#..#/#..#', 'Z': '####/...#/..#./.#../#.../####', ' ': '../../../../../..',
        '&': '.#../#.#./.#../#.##/#.#./.#.#', '.': './././././#',
    },
    'fat': {
        'A': '.####./######/##..##/##..##/######/######/##..##/##..##/##..##/##..##', 'B': '#####./######/##..##/##..##/#####./#####./##..##/##..##/######/#####.',
        'C': '.#####/######/##..../##..../##..../##..../##..../##..../######/.#####', 'D': '#####./######/##..##/##..##/##..##/##..##/##..##/##..##/######/#####.',
        'E': '######/######/##..../##..../#####./#####./##..../##..../######/######', 'F': '######/######/##..../##..../#####./#####./##..../##..../##..../##....',
        'G': '.#####/######/##..../##..../##.###/##.###/##..##/##..##/######/.####.', 'H': '##..##/##..##/##..##/##..##/######/######/##..##/##..##/##..##/##..##',
        'I': '##/##/##/##/##/##/##/##/##/##', 'J': '....##/....##/....##/....##/....##/....##/##..##/##..##/######/.####.', 'L': '##..../##..../##..../##..../##..../##..../##..../##..../######/######',
        'M': '##....##/###..###/########/########/##.##.##/##.##.##/##....##/##....##/##....##/##....##', 'N': '##..##/###.##/###.##/######/######/##.###/##.###/##..##/##..##/##..##',
        'O': '.####./######/##..##/##..##/##..##/##..##/##..##/##..##/######/.####.', 'P': '#####./######/##..##/##..##/######/#####./##..../##..../##..../##....',
        'R': '#####./######/##..##/##..##/#####./#####./##.##./##..##/##..##/##..##', 'S': '.#####/######/##..../##..../#####./.#####/....##/....##/######/#####.',
        'T': '######/######/..##../..##../..##../..##../..##../..##../..##../..##..', 'U': '##..##/##..##/##..##/##..##/##..##/##..##/##..##/##..##/######/.####.',
        'V': '##..##/##..##/##..##/##..##/##..##/##..##/.####./.####./..##../..##..', 'K': '##..##/##..##/##.##./####../###.../###.../####../##.##./##..##/##..##', 'Z': '######/######/....##/...##./..##../..##../.##.../##..../######/######',
        ' ': '../../../../../../../../../..', '!': '##/##/##/##/##/##/../../##/##',
    },
    'chunk': {                                                                  # crisps: fat, and it does not stand still
        'B': '####./#####/##.##/####./##.##/##.##/#####/####.', 'A': '.###./#####/##.##/##.##/#####/#####/##.##/##.##', 'T': '######/######/..##../..##../..##../..##../..##../..##..',
    },
    'didot': {                                                                  # a newspaper: thick on the left, thin on the right
        'V': '##..#/##..#/##..#/.##.#/.###./..#../..#..', 'E': '####/##../##../###./##../##../####', 'S': '.###/##../##../.##./..##/..##/###.', 'P': '###./##.#/##.#/###./##../##../##..',
        'R': '###./##.#/##.#/###./##.#/##.#/##.#', 'A': '..#../..##./.#.#./.#.##/.####/#..##/#..##', 'D': '###./##.#/##.#/##.#/##.#/##.#/###.', 'L': '##../##../##../##../##../##../####',
        'G': '.###/##.#/##../##../##.#/##.#/.###', 'O': '.###./##..#/##..#/##..#/##..#/##..#/.###.',
    },
}


def glyph(ch, face):
    return FACE[face][ch].split('/')


def wide(words, face='tiny', gap=1):
    if face == 'tiny':
        return len(words) * (3 + gap) - gap
    return sum(len(glyph(c, face)[0]) + gap for c in words) - gap


def word(p, x, y, words, ink, face='tiny', gap=1, shade=None, step=None, second=None):
    """Write it. shade: a colour one texel down and right. step(i): how far letter i sits below the
    line. second: colour of the lower half of every letter. Returns where the next one would go."""
    if face == 'tiny':
        for i, c in enumerate(words):
            dy = step(i) if step else 0
            if shade:
                p.text(x + 1, y + 1 + dy, c, shade)
            p.text(x, y + dy, c, ink)
            x += 3 + gap
        return x
    for i, c in enumerate(words):
        g, dy = glyph(c, face), step(i) if step else 0
        for turn in ((1, shade), (0, ink)):
            if turn[1] is None:
                continue
            for j, row in enumerate(g):
                for k, b in enumerate(row):
                    if b == '#':
                        c2 = second if second and not turn[0] and j >= len(g) // 2 else turn[1]
                        p.px(x + k + turn[0], y + j + turn[0] + dy, c2)
        x += len(g[0]) + gap
    return x


def middle(p, y, words, ink, face='tiny', gap=1, cx=None, **kw):
    """The same, centred on cx, or on the middle of the picture."""
    w = wide(words, face, gap)
    return word(p, int(round((p.w if cx is None else 2 * cx) / 2 - w / 2)), y, words, ink, face, gap, **kw)


def upright(words, ink, face='fat', gap=2, back=None, **kw):
    """A word as a picture turned to read upwards."""
    h = len(glyph('A', face)) if face != 'tiny' else 5
    q = Pix(wide(words, face, gap), h, back)
    word(q, 0, 0, words, ink, face, gap, **kw)
    r = Pix(h, q.w)
    r.a[:] = q.a[:, ::-1].transpose(1, 0, 2)
    return r


def lines(p, x, y, widths, ink, pitch=2, h=1):
    """Small print: words nobody reads, as bars."""
    for i, w in enumerate(widths):
        cx = x
        for part in (w if hasattr(w, '__len__') else (w,)):
            p.rect(cx, y + i * pitch, part, h, ink)
            cx += part + 1
    return p


def barcode(p, x, y, w=13, h=6, seed=0, ink=('petrol', 0), paper=('mint', 5)):
    """Bars of one and two texels on their own white patch. Nothing in play, right in the hand."""
    g = random.Random(seed)
    p.rect(x, y, w, h, paper)
    i = 1
    while i < w - 1:
        n = g.choice((1, 1, 2))
        n = min(n, w - 1 - i)
        p.rect(x + i, y + (0 if i in (1, w - 2) else 0), n, h - (0 if i <= 1 else 1), ink)
        i += n + g.choice((1, 1, 2))
    return p


def gun(p, x, y, price, back=('orange', 4), ink=('navy', 0)):
    """What the price gun leaves: notched ends, two or three figures."""
    w = wide(price) + 4
    p.rect(x, y, w, 7, back)
    for j in (0, 3, 6):
        p.px(x, y + j, ('wood', 2)).px(x + w - 1, y + j, ('wood', 2))
    word(p, x + 2, y + 1, price, ink)
    return w


def biro(p, x, y, words, ink, seed=0):
    """Odete's hand: the small capitals, and nobody ruled the line."""
    g = random.Random(seed)
    j = 0
    for i, ch in enumerate(words):
        if i:
            j = max(-1, min(1, j + g.choice((-1, 0, 0, 1))))
        if ch != ' ':
            word(p, x, y + j, ch, ink)
        x += 4 if ch != ' ' else 2
    return x


# ---------------------------------------------------------------- marks

LAMB = ['..www.www...', '.wwwwwwwwkk.', 'wwwwwwwwkkkk', 'wwwwwwwwwkk.', '.wwwwwwww...', '..k.k..k.k..', '..k.k..k.k..']
JETS = ['..aa.a.aa..', '.a..aaa..a.', 'a.a.aaa.a.a', 'a..a.a.a..a', '.....a.....', '.aaaaaaaaa.', '..aaaaaaa..']
ONION = ['.....g..g..', '......gg...', '.....oo....', '...oolooo..', '..olooloooo', '.oloolooroo', '.oloolooroo', '..olooroo..', '...ooooo...', '....r.r....']
FISH = ['....yyy.........', '..yyyyyyyy....yy', '.yyyyyyyyyyy.yyy', 'yyeyyyyyyyyyyyy.', 'yyyyyyyyyyyyyyy.', '.yyyyyyyyyyy.yyy', '..yyyyyyyy....yy', '....yy..........']
WHEAT = ['..a..', 'a.a.a', '.aaa.', 'a.a.a', '.aaa.', '..a..', '..a..']


def art(p, x, y, rows, /, **key):
    return p.art(x, y, rows, key)
