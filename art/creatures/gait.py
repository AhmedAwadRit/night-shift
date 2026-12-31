"""What everything on two legs has in common: feet that stay where they are put, hands that are led
by where they should be, a walk whose steps are as long as the rules' prints."""
import math

import numpy as np

from flesh import V, unit
from motion import mul, nod, twist


def rest(a, bone):
    return a.rig.head[a.rig.i[bone]]


def full(a, *xyz):
    return np.stack([np.broadcast_to(np.asarray(x, float), a.frames) for x in xyz], -1)


def foot(a, s, by=(0, 0, 0), pitch=0, yaw=0, pole=(.25, -1, .1)):
    """Put a foot down: how far its ankle is from where it stands at rest (out, forward, up), how far the
    toes point down, how far round to the left it is turned."""
    k = 1 if s == 'l' else -1
    o, f, u = by
    at = rest(a, f'leg_{s}_3') + full(a, np.asarray(o) * k, -np.asarray(f), u)
    a.reach(f'leg_{s}_1', f'leg_{s}_2', at, pole=(pole[0] * k, pole[1], pole[2]))
    i = a.rig.i[f'leg_{s}_3']
    d = a.rig.tail[i] - a.rig.head[i]
    p, y = np.radians(np.broadcast_to(pitch, a.frames)), np.radians(np.broadcast_to(yaw, a.frames))
    Y, Z = d[1] * np.cos(p) - d[2] * np.sin(p), d[1] * np.sin(p) + d[2] * np.cos(p)
    a.aim(f'leg_{s}_3', np.stack([d[0] * np.cos(y) - Y * np.sin(y), d[0] * np.sin(y) + Y * np.cos(y), Z], -1))
    return a


def stand(a, l=(0, 0, 0), r=(0, 0, 0), pitch=(0, 0), yaw=(0, 0), **k):
    """Both feet where they are, whatever the hips do."""
    return foot(foot(a, 'l', l, pitch[0], yaw[0], **k), 'r', r, pitch[1], yaw[1], **k)


def walk(a, step, down=.56, high=(.07, .07), roll=(16, 16), out=0.0, ahead=0.0, times=1, **k):
    """In place: each foot stands still on the moving floor for `down` of its round, then swings over.
    step: from one print to the next. times: rounds of two steps in the loop. Left lands first."""
    for j, s in enumerate('lr'):
        p = (times * a.t / a.T + .5 * j) % 1
        far = 2 * step * down
        st, sw = np.clip(p / down, 0, 1), np.clip((p - down) / (1 - down), 0, 1)
        e = sw * sw * (3 - 2 * sw)
        y = ahead + far / 2 - np.where(p < down, st * far, far * (1 - e))
        off = np.clip((st - .62) / .38, 0, 1) ** 1.6                      # the heel leaves first
        z = np.where(p < down, .045 * off, .045 * (1 - sw) ** 2 + high[j] * np.sin(math.pi * sw ** .8))
        ang = np.where(p < down, roll[j] * off - .5 * roll[j] * np.clip(1 - st * 6, 0, 1), roll[j] * (1 - 1.5 * e))
        foot(a, s, (out, y, z), ang, **k)
    n = times
    a.notes.update(stride=2 * step * n)
    return a.mark('step_l', [round(a.T * i / n, 4) for i in range(n)]).mark('step_r', [round(a.T * (i + .5) / n, 4) for i in range(n)])


def hands(a, l=(0, 0, 0), r=(0, 0, 0), palm=(0, 0), pole=None, by='chest', arm='arm'):
    """Hands from where they rest: (out, forward, up). They go with the chest."""
    R, T = a.carried(by)
    y = np.arctan2(R[:, 1, 0], R[:, 0, 0])
    for s, k, d, p in (('l', 1, l, palm[0]), ('r', -1, r, palm[1])):
        o, f, u = [np.broadcast_to(np.asarray(x, float), a.frames) for x in d]
        to = np.stack([o * k * np.cos(y) + f * np.sin(y), o * k * np.sin(y) - f * np.cos(y), u], -1)
        q = None if pole is None else V(pole[0] * k, *pole[1:])
        a.reach(f'{arm}_{s}_1', f'{arm}_{s}_2', R @ rest(a, f'{arm}_{s}_3') + T + to, q)
        a.turn(f'{arm}_{s}_3', nod(np.broadcast_to(p, a.frames)))
    return a


def body(a, hips=0, chest=0, neck=0, head=0, side=0, turn=0, look=0, tip=0, by=(0, 0, 0)):
    """The column: nods from the hips up, a lean to its right, a turn to its left, the head's own turn
    and tilt. by: how far the hips are from where they stand (left, forward, up)."""
    side, turn = np.asarray(side, float), np.asarray(turn, float)
    a.move('hips', full(a, by[0], -np.asarray(by[1], float), by[2]))
    from motion import lean
    a.turn('hips', mul(nod(hips), lean(.5 * side), twist(.4 * turn)))
    a.turn('chest', mul(nod(chest), lean(.5 * side), twist(.6 * turn)))
    a.turn('neck', mul(nod(neck), twist(.35 * np.asarray(look, float))))
    a.turn('head', mul(nod(head), lean(tip), twist(.65 * np.asarray(look, float))))
    return a


def dangle(a, bones, hz=3.0, damp=.14, plumb=.85, air=.3):
    """What hangs goes on hanging: straight down as at rest, whatever carries it, and swings after it."""
    g = a.rig
    for b in bones:
        d = unit(g.tail[g.i[b]] - g.head[g.i[b]])
        R, _ = a.carried(g.parent[g.i[b]])
        yaw = np.arctan2(R[:, 1, 0], R[:, 0, 0])
        w = np.stack([d[0] * np.cos(yaw) - d[1] * np.sin(yaw), d[0] * np.sin(yaw) + d[1] * np.cos(yaw), np.full(a.frames, d[2])], -1)
        a.aim(b, w, plumb)
    a.loose([[b] for b in bones], hz, damp, air)
    return a


def ends(a, idle, bones=None, first=.25, last=.3):
    """An action that happens once begins and ends as idle begins."""
    e = np.clip(np.minimum(a.t / first, (a.T - a.t) / last), 0, 1)
    e = (e * e * (3 - 2 * e))[:, None]
    one = V(1, 0, 0, 0)
    for b in bones or a.rig.names:
        if b in a.pose or b in idle.pose:
            q0 = idle.pose[b][0] if b in idle.pose else one
            q = a.pose.get(b, np.tile(one, (a.frames, 1)))
            q = np.where((q * q0).sum(-1, keepdims=True) < 0, -q, q)
            a.pose[b] = unit(q * e + q0 * (1 - e))
        for mine, his, none in ((a.shift, idle.shift, 0.), (a.sizes, idle.sizes, 1.)):
            if b in mine or b in his:
                mine[b] = mine.get(b, np.full((a.frames, 3), none)) * e + (his[b][0] if b in his else none) * (1 - e)
    return a.tidy()
