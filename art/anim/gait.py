"""Feet that walk and run. The figure stays where it is and the floor goes by underneath, at one even
speed: a foot that is down goes back with the floor and with nothing else."""
import numpy as np

import kit as K


def feet(a, stride, down=.60, front=.34, lift=.045, strike=18, push=40, over=24, out=7, narrow=.02, slap=.09, knee=4., shift=0., kick=0.):
    """Two feet through one stride of the loop. The left lands at second 0, the right half way.

    down    how much of its time a foot is on the floor
    front   how far ahead of the hips it lands
    lift    how high the foot is carried, on top of what the ankle does
    strike  how far the toes are up when the heel lands (below 0: lands on the ball of the foot)
    push    how far the heel is up as the toes leave; `over`: how far it then rolls over the toes
    slap    how soon the foot is flat after the heel lands
    narrow  how much nearer the middle the feet come than when standing
    kick    how high the foot is thrown up behind, running"""
    a.notes['stride'] = stride
    a.gait = dict(down=down, stride=stride)
    ends = {}
    for foot, side, at in ((a.fl, 'l', 0.), (a.fr, 'r', .5)):
        u = (a.u - at - shift) % 1.0
        w = np.clip((u - down) / (1 - down), 0, 1)

        def loop(*keys):
            """Keys at parts of a stride; those in the swing are given as 1 + part of the swing."""
            k = sorted(((x if x <= 1 else down + (x - 1) * (1 - down)) % 1.0, v) for x, v in keys)
            x = [s + i for i in (-1, 0, 1) for s, _ in k]
            return K.pchip(x, [v for _ in range(3) for _, v in k], u)

        e = w * w * w * (w * (6 * w - 15) + 10)                      # leaves the floor's speed gently, comes back to it
        e = e * .55 + (w * w * (3 - 2 * w)) * .45
        foot.z = front - stride * u + stride * e
        foot.x = foot.x - np.sign(foot.x) * narrow * (1 - .6 * np.sin(np.pi * w) ** 2)
        foot.yaw = out + 4 * np.sin(np.pi * w) ** 2
        foot.knee = knee
        if strike >= 0:
            foot.toe = loop((0, strike), (slap, 0), (down, 0), (1.42, 0), (1.80, strike * 1.05), (1.97, strike))
        else:
            foot.toe = 0.
        first = 0 if strike >= 0 else -strike
        foot.heel = loop((0, first), (slap, first * .4 if strike < 0 else 0), (min(.30, down * .5), 0), (down * .82, push * .62), (down, push), (1.34, push * .55 + kick * 150), (1.74, 4 + first * .8), (1.97, first))
        foot.tip = loop((0, 0), (down * .8, 0), (down, over), (1.22, over * .9), (1.52, 0), (1.9, 0))
        foot.y = lift * (np.sin(np.pi * np.clip(w * 1.02, 0, 1)) ** 1.5) + kick * np.sin(np.pi * np.clip(w / .78, 0, 1)) ** 2
        ends[side] = (at + shift) % 1.0
        a.mark(f'step_{side}', ends[side] * a.T)
    a.plant = {s: [round(e * a.T, 4), round(((e + down) % 1.0) * a.T, 4)] for s, e in ends.items()}
    a.notes['down'] = {s: v for s, v in a.plant.items()}
    return a
