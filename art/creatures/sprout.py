"""What comes up afterwards, where somebody was: the Beetroot's own leaves, younger."""
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
import beetroot as B  # noqa: E402
from flesh import Flesh, V  # noqa: E402
from frost import Two  # noqa: E402
from motion import Act, lean, mul, nod  # noqa: E402

B.CROWN = V(0, 0, -.03)
B.LEAVES = [(20, .30, .18, .44, .25, .7), (110, .46, .17, .48, .27, .9), (195, .26, .20, .50, .26, .6), (300, .50, .16, .42, .25, 1.0)]
MATERIALS, SLOTS, STAND, LOOKS = B.MATERIALS, B.SLOTS, {'still': {}}, (1,)
SHOOT = [f'leaf_{i + 1}_{k}' for i in range(4) for k in (1, 2, 3)]


def build(seed=9):
    fl = Flesh(128, seed)
    B.leaves(fl)
    return fl


def bones():
    b = {'head': (None, (0, 0, -.03), (0, 0, .1))}
    for i in range(4):
        P = B.leaf_line(i, 12)[0]
        for k, (m, e) in enumerate(((0, 4), (4, 8), (8, 12)), 1):
            b[f'leaf_{i + 1}_{k}'] = (f'leaf_{i + 1}_{k - 1}' if k > 1 else 'head', P[m], P[e])
    return b


RIG = Two(bones())
paint = B.paint


def sway():
    a = Act(RIG, 3, loop=True)
    for i in range(4):
        for k in (1, 2, 3):
            a.turn(f'leaf_{i + 1}_{k}', mul(nod((1 + k) * a.wave(1, .2 * i + .1 * k)), lean((1 + k) * a.wave(1, .3 * i + .1 * k + .25))))
    return a.tidy()


ACTIONS = dict(sway=sway)
CLOSE = {'all': ((0, 0, .3), 1.0)}

if __name__ == '__main__':
    import show
    show.main('sprout', *sys.argv[1:])
