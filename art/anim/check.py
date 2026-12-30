"""The numbers behind the pictures.

    python art/anim/check.py            every action
    python art/anim/check.py walk mop   some

slide   how far the part of a planted foot that touches the floor moves over it, from landing to
        leaving, in millimetres; in brackets the most in a thirtieth of a second
floor   the lowest and the highest the sole of the lower foot gets
seam    on a loop: the step from the last pose to the first, beside the steps before and after it
fast    the fastest any bone turns, degrees in a thirtieth of a second (a flip shows up here)
hands   how far a hand is from what it touches, at the moment it says it does"""
import sys

import numpy as np

import acts
import kit as K

R = K.RIG


def degrees_between(a, b):
    return np.degrees(2 * np.arccos(np.clip(np.abs((a * b).sum(-1)), 0, 1)))


def soles(a, side):
    """The lowest point of a foot, a frame each."""
    ids = [R.at[f'{n}_{side}'] for n in ('foot', 'ball')]
    v = np.isin(R.jo[np.arange(len(R.v)), R.we.argmax(1)], ids)
    keep = R.v, R.no, R.jo, R.we
    try:
        R.v, R.no, R.jo, R.we = (x[v] for x in keep)
        return R.skin(a.Q, a.P)[0]
    finally:
        R.v, R.no, R.jo, R.we = keep


def slip(p, speed, frames, loop):
    """The skin nearest the floor, followed from one frame to the next: a foot that rolls from heel
    to toe does not slip, one that drags does."""
    n, total, worst = len(p), 0, 0
    for i in frames:
        a, b = p[i % n], p[(i + 1) % n]
        low = a[:, 1] < a[:, 1].min() + .003
        d = (b[low] - a[low]).mean(0) * (1, 0, 1) + (0, 0, speed / K.FPS)
        total, worst = total + np.linalg.norm(d), max(worst, np.linalg.norm(d))
    return total * 1000, worst * 1000


def report(name, a):
    out = {}
    a.solve()
    low, skin = {}, {}
    for s in K.SIDES:
        skin[s] = soles(a, s)
        low[s] = skin[s][..., 1].min(1)
    out['floor'] = np.minimum(low['l'], low['r'])
    if a.loop and 'stride' in a.notes:
        v = a.notes['stride'] / a.T
        got = []
        for s in K.SIDES:
            on, off = a.plant[s]
            n = round(((off - on) % a.T) * K.FPS)
            got.append(slip(skin[s], v, range(round(on * K.FPS), round(on * K.FPS) + n), True))
        out['slide'] = tuple(np.max(got, 0))
    else:
        got = []
        for s in K.SIDES:
            down = (a.full((a.fl if s == 'l' else a.fr).y) < 1e-6) & (low[s] < .006)
            still = [i for i in range(a.frames - 1) if down[i] and down[i + 1]]
            f = a.fl if s == 'l' else a.fr
            z = a.full(f.z)
            still = [i for i in still if abs(z[i + 1] - z[i]) < 1e-6]      # a step taken on purpose is not a slip
            got.append(slip(skin[s], 0, still, False))
        out['slide'] = tuple(np.max(got, 0))
    step = degrees_between(a.Q[1:], a.Q[:-1])
    b = np.unravel_index(step.argmax(), step.shape)
    out['fast'] = step.max(), R.names[b[1]], b[0] / K.FPS
    if a.loop:
        go = np.linalg.norm(np.diff(np.concatenate([a.P, a.P[:1]]), axis=0), axis=-1).max(1) * 1000
        out['seam'] = degrees_between(a.Q[0], a.Q[-1]).max(), go[-1], (go[-2] + go[0]) / 2
    if 'hand' in a.notes:
        t = a.marks.get('touch', a.marks.get('release', a.marks.get('beep', a.marks.get('key'))))
        t = t[-1] if isinstance(t, list) else t
        i = round(t * K.FPS)
        want = a.r.to[i] if np.ndim(a.r.to) == 2 else a.r.to
        out['hands'] = np.linalg.norm(a.at('grip_r')[i] - want) * 1000
    if a.notes.get('mop'):
        head, d = a.pole
        far = [np.linalg.norm(np.cross(a.at(f'grip_{s}') - head, d), axis=-1).max() * 1000 for s in K.SIDES]
        g = a.at('grip_r') - K.rot(a.turned('grip_r'), K.Y) * acts.GRIP_R      # where the mop really is, hung from the right fist
        out['mop'] = far, (g[:, 1].min() * 1000, g[:, 1].max() * 1000)
    return out


if __name__ == '__main__':
    names = sys.argv[1:] or list(acts.ALL)
    print(f'{"":10} {"slide mm":>12}  {"sole mm":>11}  {"seam deg, mm (neighbours)":28}  {"fastest":34}  hands')
    for n in names:
        o = report(n, acts.ALL[n]())
        fl = o['floor']
        line = f'{n:10} {o["slide"][0]:5.1f} ({o["slide"][1]:4.1f})  {fl.min() * 1000:5.0f} {fl.max() * 1000:5.0f}  '
        line += (f'{o["seam"][0]:6.1f}  {o["seam"][1]:5.0f} ({o["seam"][2]:.0f})' if 'seam' in o else '').ljust(28)
        line += f'  {o["fast"][0]:5.1f} {o["fast"][1]} at {o["fast"][2]:.2f}'.ljust(36)
        if 'hands' in o:
            line += f'  {o["hands"]:.0f} mm off'
        if 'mop' in o:
            line += f'  off the pole: left {o["mop"][0][0]:.0f}, right {o["mop"][0][1]:.0f} mm; mop head {o["mop"][1][0]:.0f} to {o["mop"][1][1]:.0f} mm above the floor'
        print(line)
