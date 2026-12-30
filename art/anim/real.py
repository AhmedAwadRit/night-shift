"""One stride of a real person, put on our skeleton, to learn from and to compare with.

    python -I art/anim/real.py OUT.jpg walk 137_29.bvh 17_08.bvh ...

Draws our own action first and then each recording, all on the same body, from the side and at the
size the game shows them. The recordings are CMU's (see docs/native/TOOLS.md, Movement). They stay
out of this repository and nothing here writes one down."""
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
import kit as K  # noqa: E402

UNIT = .056444                                               # one of theirs in metres
R = K.RIG


def load(path):
    """Joint places and turns for every moment, the T pose first left out. Faces z, left is x, like us."""
    lines = open(path).read().split('\n')
    names, up, off, chan, stack, i = [], [], [], [], [], 0
    while not lines[i].startswith('MOTION'):
        t = lines[i].split()
        i += 1
        if not t:
            continue
        if t[0] in ('ROOT', 'JOINT', 'End'):
            names.append(t[1] if t[0] != 'End' else names[stack[-1]] + '_end')
            up.append(stack[-1] if stack else -1), off.append((0, 0, 0)), chan.append([])
            stack.append(len(names) - 1)
        elif t[0] == 'OFFSET':
            off[stack[-1]] = [float(x) for x in t[1:4]]
        elif t[0] == 'CHANNELS':
            chan[stack[-1]] = t[2:]
        elif t[0] == '}':
            stack.pop()
    dt = float(lines[i + 2].split()[-1])
    d = np.array([[float(x) for x in s.split()] for s in lines[i + 3:] if s.strip()])
    n, k = len(d), 0
    P, Q = np.zeros((n, len(names), 3)), np.zeros((n, len(names), 4))
    ax = dict(X=K.X, Y=K.Y, Z=K.Z)
    for j in range(len(names)):
        p, q = np.tile(np.array(off[j], float), (n, 1)), np.tile((1., 0, 0, 0), (n, 1))
        for c in chan[j]:
            v = d[:, k]
            k += 1
            if c.endswith('position'):
                p[:, 'XYZ'.index(c[0])] += v
            else:
                q = K.mul(q, K.turn(ax[c[0]], v))
        if up[j] < 0:
            P[:, j], Q[:, j] = p, q
        else:
            P[:, j], Q[:, j] = P[:, up[j]] + K.rot(Q[:, up[j]], p), K.mul(Q[:, up[j]], q)
    return {a: b for b, a in enumerate(names)}, P[1:] * UNIT, Q[1:], dt, P[0] * UNIT


def stride(J, P, dt):
    """From one landing of the left foot to the next, on the straightest and most even stretch."""
    f = P[:, J['LeftToeBase']]
    w = max(1, round(.06 / dt))
    f = np.stack([np.convolve(np.pad(c, w, 'edge'), np.ones(2 * w + 1) / (2 * w + 1), 'valid') for c in f.T], 1)
    v = np.linalg.norm(np.gradient(f, dt, axis=0), axis=1)
    still = v < .22 * np.percentile(v, 92)
    on = np.flatnonzero(np.diff(still.astype(int)) == 1)
    found = []
    for a, b in zip(on, on[1:]):
        hip = P[a:b + 1, J['Hips']]
        go = (hip[-1] - hip[0]) * (1, 0, 1)
        far = np.linalg.norm(go)
        if .6 < (b - a) * dt < 2.2 and far > .15:
            across = P[a:b + 1, J['LeftUpLeg']] - P[a:b + 1, J['RightUpLeg']]
            face = np.cross(across, K.Y)                              # the way the hips look, against the way they go
            square = np.degrees(np.arccos(np.clip((K.unit(face * (1, 0, 1)) @ (go / far)).mean(), -1, 1)))
            bow = np.abs(np.cross(hip - hip[0], go / far)[:, 1]).max()
            loop = np.abs((P[a] - P[a, J['Hips']]) - (P[b] - P[b, J['Hips']])).max()
            found.append((far, square, loop + bow, a, b))
    straight = [f for f in found if f[1] < 20] or found
    usual = np.percentile([f[0] for f in straight], 60)
    return min((f for f in straight if f[0] > .8 * usual), key=lambda f: f[2])[3:]


def on_us(path, frames=None):
    """The recording as one of our actions, solved: same bones, same size of leg."""
    J, P, Q, dt, T0 = load(path)
    a, b = stride(J, P, dt)
    T = (b - a) * dt
    act = K.Act(round(T * K.FPS) / K.FPS, loop=True)
    n = act.frames
    at = a + np.arange(n) / n * (b - a)
    i, f = np.floor(at).astype(int), (at % 1)[:, None, None]
    p, q = P[i] * (1 - f) + P[i + 1] * f, K.between(Q[i], Q[i + 1], np.broadcast_to(f[..., 0], Q[i].shape[:2]))
    # the end runs into the beginning, and the way they walk is our z
    u = (np.arange(n) / n)[:, None, None]
    go = P[b, J['Hips']] - P[a, J['Hips']]
    p = p - (P[b] - P[a] - go) * u - go * (1, 0, 1) * u
    yaw = np.degrees(np.arctan2(go[0], go[2]))
    back = K.turn(K.Y, -yaw)
    mid = p[:, J['Hips']].mean(0) * (1, 0, 1)
    p, q = K.rot(back, p - mid), K.mul(back, q)
    leg = np.linalg.norm(T0[J['LeftUpLeg']] - T0[J['LeftLeg']]) + np.linalg.norm(T0[J['LeftLeg']] - T0[J['LeftFoot']])
    s = sum(R.leg) / leg
    floor = np.percentile(p[:, [J['LeftToeBase'], J['RightToeBase']], 1], 4)
    p = (p - (0, floor, 0)) * s
    stand = (T0[J['LeftUpLeg']] - T0[J['LeftToeBase']])[1] * s
    act.stride, act.leg = np.linalg.norm(go * (1, 0, 1)) * s, leg
    act.Q, act.P = np.zeros((n, len(R.names), 4)), np.zeros((n, len(R.names), 3))
    act.short = {}
    act.P[:, 0], act.Q[:, 0] = R.RP[0], R.RQ[0]
    hips = p[:, J['Hips']].copy()
    up = p[:, [J['LeftUpLeg'], J['RightUpLeg']]].mean(1)
    hips[:, 1] = R.place('pelvis')[1] + up[:, 1] - stand + .012
    act.P[:, R.at['pelvis']] = hips
    turn = {'hips': q[:, J['Hips']], 'chest': q[:, J['Spine1']], 'head': q[:, J['Head']]}
    for bone, t in (('pelvis', turn['hips']), ('spine_01', K.between(turn['hips'], turn['chest'], .28)), ('spine_02', K.between(turn['hips'], turn['chest'], .62)),
                    ('spine_03', turn['chest']), ('neck_01', K.between(turn['chest'], turn['head'], .42)), ('head', turn['head'])):
        act.put(bone, K.mul(t, R.RQ[R.at[bone]]))
    for side, S in (('l', 'Left'), ('r', 'Right')):
        ank = p[:, J[S + 'Foot']] - up + act.P[:, [R.at['thigh_l'], R.at['thigh_r']]].mean(1)
        ank[:, 1] = p[:, J[S + 'Foot'], 1] - (T0[J[S + 'Foot']] - T0[J[S + 'ToeBase']])[1] * s + R.place('foot_l')[1]
        hip = act.P[:, R.at[f'thigh_{side}']]
        knee = p[:, J[S + 'Leg']] - (p[:, J[S + 'UpLeg']] + p[:, J[S + 'Foot']]) / 2
        k, e, act.short[f'leg_{side}'] = K.two(hip, ank, *R.leg, knee + .02 * K.rot(turn['hips'], K.Z), .006)
        d1, d2 = k - hip, e - k
        ax = np.cross(d1, d2)
        act.put(f'thigh_{side}', K.from_axes(-ax, d1)), act.put(f'calf_{side}', K.from_axes(ax, d2))
        act.put(f'foot_{side}', K.mul(q[:, J[S + 'Foot']], R.RQ[R.at[f'foot_{side}']]))
        act.put(f'ball_{side}', K.mul(q[:, J[S + 'ToeBase']], R.RQ[R.at[f'ball_{side}']]))
        d1, d2 = p[:, J[S + 'ForeArm']] - p[:, J[S + 'Arm']], p[:, J[S + 'Hand']] - p[:, J[S + 'ForeArm']]
        ax = np.cross(d1, d2)
        act.put(f'upperarm_{side}', K.from_axes(ax, d1))
        fore = K.from_axes(ax, d2)
        act.put(f'lowerarm_{side}', fore)
        act.put(f'hand_{side}', K.mul(fore, K.turn(K.Y, 25 if side == 'l' else -25), K.inv(R.RQ[R.at[f'lowerarm_{side}']]), R.RQ[R.at[f'hand_{side}']]))
    return act


if __name__ == '__main__':
    from PIL import Image, ImageDraw
    import acts
    import strip as S
    out, ours, *paths = sys.argv[1:]
    rows = []
    for x in [ours] + paths:
        if x in acts.ALL:
            a = acts.ALL[x]().solve()
            label, st = f'keyed: {x}', a.notes['stride']
        else:
            a = on_us(x)
            label, st = f'real: {pathlib.Path(x).stem}', a.stride
        n = 9
        fr = [round(i * a.frames / n) for i in range(n)]
        side = S.view_strip(a, fr, 'side', 110, 100, 205, trails=True)
        game = S.view_strip(a, fr, 'game', 64, 62, 124, trails=False)
        game = game.resize((game.width * 2, game.height * 2), Image.NEAREST)
        pic = Image.new('RGB', (side.width + game.width, 248 + 20), S.BACK)
        pic.paste(side, (0, 40)), pic.paste(game, (side.width, 20))
        ImageDraw.Draw(pic).text((6, 3), f'{label}   stride {st:.2f} m in {a.T:.2f} s = {st / a.T:.2f} m/s, {120 / a.T:.0f} steps a minute; at the game\'s 1.9 it would be {120 / (st / 1.9):.0f}', fill=S.INK, font=S.font(14))
        rows.append(pic)
    pic = Image.new('RGB', (rows[0].width, sum(r.height for r in rows)), S.BACK)
    y = 0
    for r in rows:
        pic.paste(r, (0, y))
        y += r.height
    pic.save(out, quality=88)
    print(out, pic.size)
