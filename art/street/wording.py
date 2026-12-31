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
