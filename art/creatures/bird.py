"""One of the seven, by itself, for when they no longer care to be somebody (native/view/kills/pigeons.gd).
The same bird as in pigeons.py. Three looks: grey, brown, and the white one."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
import pigeons as P  # noqa: E402
import pigeons_acts as A  # noqa: E402
from flesh import Flesh, nets, soft  # noqa: E402
from frost import Two  # noqa: E402
from motion import Act, mul, nod, twist  # noqa: E402

P.PLACE = [(0, 0, 0, 0, 1.06)] * 7
P.COLOURS = {1: ('#8b9ab5',) * 7, 2: ('#b87a5c',) * 7, 3: ('#eef0f2',) * 7}
P.KINDS = {1: ('bars',) * 7, 2: ('check',) * 7, 3: ('white',) * 7}
MATERIALS, SLOTS, STAND, LOOKS = P.MATERIALS, P.SLOTS, {'still': {}}, (1, 2, 3)
CLOSE = {'all': ((0, 0, .25), .9)}


def build(seed=5):
    fl = Flesh(128, seed)
    P.bird(fl, 0, nets(P.solid, (-.16, -.30, .05), (.16, .30, .51), .034))
    return fl


def bones():
    b = {k: v for k, v in P.bones().items() if '_0' in k}
    b['bird_0'] = ('root', *b['bird_0'][1:])
    return {'root': (None, (0, 0, .02), (0, 0, .2)), **b}


RIG = Two(bones())
paint = P.paint


def flap():
    """Three beats, to be played as fast as it is going."""
    a = Act(RIG, .6, loop=True)
    b = math.tau * 3 * a.t / a.T
    A.one(a, 0, by=(0, 0, .018 * np.sin(b - 1.4)), pitch=-8, wing=1, flap=(16 + 50 * np.sin(b), 28 * np.sin(b - 1.1)), tuck=62, tail=-6, neck=.5)
    return a.tidy()


def stand():
    a = Act(RIG, 3, loop=True)
    look = A.snaps(a, 7)
    A.one(a, 0, look=look, squat=.006 * a.wave(2))
    return a.tidy()


def peck():
    a = Act(RIG, .8, loop=True)
    d = np.clip(a.keys((0, 0), (.22, 1), (.30, .8), (.38, 1), (.62, 0)), 0, 1)
    A.one(a, 0, pitch=46 * d, look=(8 * a.wave(1), -46 * d), neck=.9 * d, tail=10 * d, squat=.02 * d)
    return a.tidy()


ACTIONS = dict(stand=stand, flap=flap, peck=peck)

if __name__ == '__main__':
    import show
    show.main('bird', *sys.argv[1:])
