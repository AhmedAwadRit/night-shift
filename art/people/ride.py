"""Does a leg come through a coat? Counted, in every action the animator has made.

    ride.pokes(trousers, coat)        # each (points at rest, faces, weights)

What helps is cloth.tails(): each half of a coat goes along with the leg on its own side."""
import numpy as np
from scipy.spatial import cKDTree

import cloth as C
import flesh
import moves

_M = {}


def every(step=.2):
    """All moments of all actions: [(name, when, bones)]."""
    if step not in _M:
        m = moves.Moves()
        _M[step] = [(n, t, m.at(n, t)) for n in m.names for t in np.arange(0, m.long(n) + 1e-6, step)]
    return _M[step]


def pokes(under, over, step=.2, deep=.0015, below=None, say=True):
    """under, over: (points, faces, weights). Counts the points of the outer sheet that are inside the inner
    one, in every action. below: leave out what is lower than this at rest. Returns {action: (worst mm, when, how many)}."""
    P, F, W = over
    ok = np.ones(len(P), bool) if below is None else P[:, 2] < below
    out = {}
    for name, t, M in every(step):
        a, b = C.dense(flesh.move(under[0], under[2], M), under[1], .012)
        q = flesh.move(P[ok], W[ok], M)
        d, i = cKDTree(a).query(q)
        s = ((q - a[i]) * b[i]).sum(1)
        s = np.where(d < .06, s, 1)
        k = s < -deep
        was = out.get(name, (0, 0, 0))
        if k.any() and -s.min() * 1000 > was[0]:
            was = (round(float(-s.min() * 1000), 1), round(float(t), 2), int(k.sum()))
        out[name] = was
    if say:
        bad = {k: v for k, v in sorted(out.items(), key=lambda q: -q[1][0]) if v[0]}
        print('   comes through (mm, when, points):', bad or 'nowhere')
    return out
