"""The whole shelf at once: in colour, in grey and as shadows. No Blender.

    python art/products/lineup.py [out.png]"""
import sys

from kit import HERE, big, board, draw, grey

import first
import more

MAKE = {**first.MAKE, **more.MAKE}
# In the order they meet each other: what shares a fitting stands together.
ORDER = [['newspaper', 'painkillers', 'socks', 'bulb', 'candles', 'fishflakes', 'salt', 'plantfood'],
         ['pickles', 'birdseed', 'biscuits', 'crisps', 'chocolate', 'glue', 'batteries', 'foil'],
         ['sandwich', 'water', 'fizz', 'milk', 'ice', 'peas', 'lolly', 'coffee', 'hotdog']]


def line_up(made, how, k=4, px=64.0):
    return [[(n, big(how(draw([(made[n], None)], px=px)), k)) for n in row if n in made] for row in ORDER]


if __name__ == '__main__':
    made = {n: MAKE[n]() for row in ORDER for n in row}
    out = sys.argv[1] if len(sys.argv) > 1 else HERE / 'review' / 'lineup.png'
    rows = line_up(made, lambda a: a)
    rows += line_up(made, grey, 2)
    rows += [[(n, big(draw([(made[n], None)], flat=True, back='#9db5a8'), 2)) for n in row] for row in ORDER]
    board(rows, out)
