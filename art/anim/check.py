"""The numbers behind the pictures.

    python art/anim/check.py            every action
    python art/anim/check.py walk mop   some
    python art/anim/check.py file       reads human.glb back and compares every bone with what was solved
    python art/anim/check.py table      the tables in docs/native/ANIMATION_LIBRARY.md, written anew

slide   how far the part of a planted foot that touches the floor moves over it, from landing to
        leaving, in millimetres; in brackets the most in a thirtieth of a second
floor   the lowest and the highest the sole of the lower foot gets
seam    on a loop: the step from the last pose to the first, beside the steps before and after it
fast    the fastest any bone turns, degrees in a thirtieth of a second (a flip shows up here)
hands   how far a hand is from what it touches, at the moment it says it does
counter how deep any part of a hand goes into the counter, for what is done at it: the clerk 0.475
        from its edge and square to it, a customer 0.64 from the other edge and half turned"""
import json
import struct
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


AT_THE_COUNTER = dict(give=1, scan=1, till=1, accept=-1, pay=-1, ask=-1, talk=-1)      # 1 the clerk's side


def in_the_wood(a, side, rest=False):
    """How deep the hands are in the counter, or all the rest of them, a frame each. Its top is at 1.005."""
    top = np.array(R.names)[R.jo[np.arange(len(R.v)), R.we.argmax(1)]]
    v = np.array([n.startswith(('hand', 'thumb', *K.FINGERS)) != rest for n in top])
    keep = R.v, R.no, R.jo, R.we
    try:
        R.v, R.no, R.jo, R.we = (x[v] for x in keep)
        p = R.skin(a.Q, a.P)[0]
    finally:
        R.v, R.no, R.jo, R.we = keep
    past = p[..., 2] - .475 if side > 0 else -.64 - (.711 * p[..., 0] - .703 * p[..., 2])
    return np.minimum(1.005 - p[..., 1], past).max(1).clip(0) * 1000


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
        arm = getattr(a, a.notes.get('side', 'r'))
        want = arm.to[i] if np.ndim(arm.to) == 2 else arm.to
        out['hands'] = np.linalg.norm(a.at('grip_' + a.notes.get('side', 'r'))[i] - want) * 1000
    if name in AT_THE_COUNTER:
        out['counter'] = in_the_wood(a, AT_THE_COUNTER[name])
    if a.notes.get('mop'):
        head, d = a.pole
        far = [np.linalg.norm(np.cross(a.at(f'grip_{s}') - head, d), axis=-1).max() * 1000 for s in K.SIDES]
        g = a.at('grip_r') - K.rot(a.turned('grip_r'), K.Y) * acts.GRIP_R      # where the mop really is, hung from the right fist
        out['mop'] = far, (g[:, 1].min() * 1000, g[:, 1].max() * 1000)
    return out


def from_file(path=K.ROOT / 'native/assets/anim/human.glb'):
    """Every action of the .glb: frames and bones, in the world."""
    raw = path.read_bytes()
    n = struct.unpack('<I', raw[12:16])[0]
    j, blob = json.loads(raw[20:20 + n]), raw[28 + n:]

    def read(i):
        x = j['accessors'][i]
        v = j['bufferViews'][x['bufferView']]
        k = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[x['type']]
        return np.frombuffer(blob, '<f4', x['count'] * k, v.get('byteOffset', 0) + x.get('byteOffset', 0)).reshape(-1, k)

    out = {}
    for an in j['animations']:
        N = 0
        got = {}
        for c in an['channels']:
            sm = an['samplers'][c['sampler']]
            t = read(sm['input'])[:, 0]
            N = max(N, round(t[-1] * K.FPS) + 1)
            got[j['nodes'][c['target']['node']]['name'], c['target']['path']] = t, read(sm['output'])
        T = np.arange(N) / K.FPS
        Q, P = np.zeros((N, len(R.names), 4)), np.zeros((N, len(R.names), 3))
        for i, b in enumerate(R.names):
            q, p = np.broadcast_to(R.rest[i], (N, 4)), np.broadcast_to(R.off[i], (N, 3))
            if (b, 'rotation') in got:
                t, v = got[b, 'rotation']
                q = np.stack([np.interp(T, t, v[:, m]) for m in (3, 0, 1, 2)], 1)
                q = q / np.linalg.norm(q, axis=1, keepdims=True)
            if (b, 'translation') in got:
                t, v = got[b, 'translation']
                p = np.stack([np.interp(T, t, v[:, m]) for m in range(3)], 1)
            u = R.parent[i]
            Q[:, i], P[:, i] = (q, p) if u < 0 else (K.mul(Q[:, u], q), P[:, u] + K.rot(Q[:, u], p))
        out[an['name']] = Q, P
    table = next(json.loads(x['extras']['actions']) for x in j['nodes'] if 'actions' in x.get('extras', {}))
    return out, table


def tables():
    """What the document says about every action comes from the actions themselves."""
    rows = ['| Action | Seconds | | Marks | The place it is made for |', '| --- | --- | --- | --- | --- |']
    gaits = ['| Walk | One stride | in | so by nature | Each foot is on the floor |', '| --- | --- | --- | --- | --- |']
    for n, f in acts.ALL.items():
        a = f().solve()
        c = a.carry()
        kind = 'upper body' if a.notes.get('layer') else 'loop' if a.loop else ''
        marks = ' '.join(f'`{k}` ' + ' '.join(f'{x:g}' for x in (v if isinstance(v, list) else [v])) for k, v in a.marks.items())
        rows.append(f"| `{n}` | {a.T:g} | {kind} | {marks} | {', '.join(f'{v:g}' for v in c['at']) if 'at' in c else ''} |")
        if 'stride' in a.notes:
            land, leave = a.notes['down']['l']
            gaits.append(f"| `{n}` | {a.notes['stride']:g} | {a.T:g} s | {a.notes['stride'] / a.T:.2f} a second | {round((leave - land) % a.T / a.T * 100)} % of the time |")
    path = K.ROOT / 'docs/native/ANIMATION_LIBRARY.md'
    text = path.read_text(encoding='utf-8')
    for name, lines in (('stride', gaits), ('actions', rows)):
        a, b = f'<!-- {name} -->\n', f'<!-- /{name} -->'
        i, j = text.index(a) + len(a), text.index(b)
        text = text[:i] + '\n'.join(lines) + '\n' + text[j:]
    path.write_text(text, encoding='utf-8', newline='\n')
    print('written:', path)


if __name__ == '__main__':
    if sys.argv[1:] == ['table']:
        tables()
        sys.exit()
    if sys.argv[1:] == ['file']:
        got, table = from_file()
        print('missing from the file:', set(acts.ALL) - set(got) or 'nothing', '  marks and strides for:', len(table))
        worst = 0
        for n, f in acts.ALL.items():
            a = f().solve()
            Q, P = got[n]
            m = np.linalg.norm(P[:a.frames] - a.P, axis=-1).max() * 1000
            worst = max(worst, m)
            if m > 1 or len(P) != a.frames + a.loop:
                print(f'{n}: {m:.1f} mm apart, {len(P)} frames in the file, {a.frames} solved')
        print(f'every bone of every frame of {len(acts.ALL)} actions is within {worst:.2f} mm of what was solved')
        sys.exit()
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
        if 'counter' in o:
            line += f'   deepest in the counter {o["counter"].max():.0f} mm'
        print(line)
