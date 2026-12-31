"""The letters of the name, drawn for it. They stand, so they are heavy at the foot: whoever is at a counter all night is.

One line of people: each takes the same room, because what one of them is in the floor has to fit under what stands on it.
Nothing is made smaller by a computer. Every size has its own cut: its own strokes, its own corners."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from shape import Shape  # noqa: E402


class Cut:
    """How the letters are cut for one size, in pixels.

    w, h    one letter
    stem    an upright stroke
    bar     a lying stroke; foot: the lowest one, which carries
    mid     where a middle bar begins: the height of the counter, the same in all of them
    slope   how wide the slanting stroke of the N is where it leaves the top
    corner  how much is taken off a corner of G and S
    lip     how far the ends of T, F, G and S hang down
    gap     between two letters; line: between the two words, the edge of the roof included"""

    def __init__(self, w, h, stem, bar, foot, mid, slope, corner, lip, gap, line, serif):
        self.w, self.h, self.stem, self.bar, self.foot, self.mid = w, h, stem, bar, foot, mid
        self.slope, self.corner, self.lip, self.gap, self.line, self.serif = slope, corner, lip, gap, line, serif

    @property
    def wide(self):
        return 5 * self.w + 4 * self.gap

    def letter(self, c):
        o, w, h, s, b, f, m = Shape(self.w, self.h), self.w, self.h, self.stem, self.bar, self.foot, self.mid
        r, lip, n = w - s, self.lip, self.corner
        mb = b - (1 if b > 3 else 0)
        if c == 'N':
            o.rect(0, 0, s, h).rect(r, 0, s, h).poly([(0, 0), (self.slope, 0), (w, h), (w - self.slope, h)])
        elif c == 'I':
            t = s + (w - s) % 2
            o.rect((w - t) // 2, 0, t, h).rect(self.serif + max(1, self.serif // 2) if self.serif > 1 else 1, 0, w - 2 * (self.serif + max(1, self.serif // 2) if self.serif > 1 else 1), b)
            o.rect(max(0, self.serif // 2), h - f, w - 2 * max(0, self.serif // 2), f)
        elif c == 'G':
            o.rect(0, 0, s, h).rect(0, 0, w, b).rect(0, h - f, w, f).rect(r, m, s, h - m).rect(w // 2 - (1 if w > 30 else 0), m, w - w // 2 + 1, mb).rect(r, 0, s, b + lip)
            self._off(o, (0, 0), (w - 1, 0), (0, h - 1))
        elif c == 'H':
            o.rect(0, 0, s, h).rect(r, 0, s, h).rect(0, m, w, b)
        elif c == 'T':
            t = s + (w - s) % 2
            o.rect(0, 0, w, b + (1 if b > 3 else 0)).rect((w - t) // 2, 0, t, h)
            if lip > 1:
                o.rect(0, b, max(2, s // 3), lip).rect(w - max(2, s // 3), b, max(2, s // 3), lip)
        elif c == 'S':
            o.rect(0, 0, w, b).rect(0, m, w, b).rect(0, h - f, w, f).rect(0, 0, s, m + b).rect(r, m, s, h - m)
            o.rect(r, 0, s, b + lip).rect(0, h - f - lip, s, lip)
            self._off(o, (0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))
            self._off(o, (0, m + b - 1), (w - 1, m), less=1)
        elif c == 'F':
            o.rect(0, 0, s, h).rect(0, 0, w, b).rect(0, m, w - max(1, s // 2), mb)
            if lip > 1:
                o.rect(w - max(2, s // 3), b, max(2, s // 3), lip)
        return o

    def _off(self, o, *corners, less=0):
        n = self.corner - less
        for x, y in corners:
            dx = 1 if x == 0 else -1
            dy = 1 if y == 0 or (x == self.w - 1 and y == self.mid) else -1
            for i in range(max(0, n)):
                for j in range(n - i):
                    o.a[y + dy * j, x + dx * i] = False

    def word(self, s):
        return [self.letter(c) for c in s]


#             w   h  stem bar foot mid slope corner lip gap line serif
SIGN = Cut(56, 66, 17, 13, 15, 25, 23, 5, 5, 10, 5, 6)      # 320 wide: the sign itself
HALF = Cut(28, 33, 8, 6, 7, 13, 11, 2, 3, 5, 4, 3)          # 160 wide
TINY = Cut(14, 16, 4, 3, 3, 6, 5, 1, 1, 2, 3, 1)            # 78 wide
