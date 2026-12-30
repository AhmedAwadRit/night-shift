"""The same person in other colours, without Blender and in a second.

One regular is not one person: every passenger has other skin, other hair, another coat. The paint
remembers which run of colours each pixel was picked from (`dress.Cloth.done` keeps that in
`palettes/`), so another run can be put in its place, step for step.

    python art/people/repaint.py moth b coat=#3b4757 skin=#7d4e32 hair=#1d1c22 trousers=#51493d
    python art/people/repaint.py moth b coat=#3b4757 ... --look out.glb      # a whole .glb, to look at

makes native/assets/models/people/moth_b.png, moth_b_eyes.png and moth_b_mouth.png. The game puts them on
the materials `moth`, `eyes_cut` and `mouth_cut` with set_shader_parameter("albedo_texture", ...).
A colour stands for the middle of a run; the darker and lighter steps follow the way the old ones did.
The names that can be changed are RUNS in the person's own script."""
import importlib
import io
import json
import pathlib
import struct
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'lib')]
OUT = HERE.parents[1] / 'native/assets/models/people'
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])


def rgb(c):
    return np.array([int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)], float)


def lab(c):
    """Bytes to OKLab, where equal steps look equal."""
    c = np.asarray(c, float) / 255
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return np.cbrt(c @ M1.T) @ M2.T


def unlab(q):
    c = (np.asarray(q) @ np.linalg.inv(M2).T) ** 3 @ np.linalg.inv(M1).T
    c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - .055)
    return np.clip(np.round(c * 255), 0, 255)


def run(old, middle, at=None):
    """A run of colours like `old`, but round another middle. at: which step the middle is."""
    q = lab([rgb(c) for c in old])
    at = len(old) // 2 if at is None else at
    m, new = q[at], lab(rgb(middle))
    d = q[:, 0] - m[0]
    up, down = max(d.max(), 1e-6), max(-d.min(), 1e-6)
    k = np.where(d > 0, min(1, (.965 - new[0]) / up), min(1, (new[0] - .12) / down))
    C = np.linalg.norm(q[:, 1:], axis=1) / max(np.linalg.norm(m[1:]), 1e-6)
    C = np.clip(C, .5, 1.25)
    lean = (q[:, 1:] - m[1:] * C[:, None]) * .7                      # shadows cool and lights warm, as before
    out = np.concatenate([(new[0] + d * k)[:, None], new[1:] * C[:, None] + lean], 1)
    return ['#%02x%02x%02x' % tuple(int(v) for v in c) for c in unlab(out)]


def spread(a, on, rounds=3):
    """Colour past the edge of every piece, so that no seam shows."""
    a, on = a.copy(), on.copy()
    for _ in range(rounds):
        for ax, st in ((0, 1), (0, -1), (1, 1), (1, -1)):
            take = np.roll(on, st, ax) & ~on
            a[take] = np.roll(a, st, ax)[take]
            on |= take
    return a


def repaint(who, **colours):
    """The three pictures of somebody in other colours: body, eyes, mouth (RGBA arrays)."""
    import faces
    me = importlib.import_module(who)
    z = np.load(HERE / 'palettes' / f'{who}.npz')
    a, which, ramps = z['a'].astype(float), z['which'], [str(r).split() for r in z['ramps']]
    runs = dict(me.RUNS)
    for name, c in colours.items():
        old = me.RUNS[name]
        runs[name] = new = run(old, c, getattr(me, 'MIDDLE', {}).get(name)) if isinstance(c, str) else c
        for k, r in enumerate(ramps):
            if r != old:
                continue
            m = which == k + 1
            o, n = np.array([rgb(c) for c in old]), np.array([rgb(c) for c in new])
            i = ((a[m][:, None] - o[None]) ** 2).sum(-1).argmin(1)
            a[m] = n[i] + (a[m] - o[i]) * .7                         # a blush stays a blush
    a = spread(np.clip(a, 0, 255), z['on'])
    body = np.dstack([a, np.full(a.shape[:2], 255.)]).astype(np.uint8)
    f = dict(me.FACE)
    if 'lip' in f and 'skin' in colours:
        l, s = lab(rgb(f['lip'])), lab(rgb(me.RUNS['skin'][2]))
        f['lip'] = '#%02x%02x%02x' % tuple(int(v) for v in unlab(lab(rgb(runs['skin'][2])) + (l - s) * .8))
    eyes = {k: f[k] for k in ('iris', 'white', 'big', 'thick', 'lash', 'mild') if k in f}
    out = [body, faces.eyes(runs['skin'], runs['hair'][3], **eyes).a, faces.mouth(runs['skin'], f.get('lip', '#a85a48')).a]
    for q in out[1:]:
        q[q[..., 3] == 0, :3] = rgb(runs['skin'][2])
    return out


def png(a):
    from PIL import Image
    f = io.BytesIO()
    Image.fromarray(a).save(f, 'PNG', optimize=True)
    return f.getvalue()


def redress(src, out, pictures):
    """A copy of a .glb with other pictures in it: {'moth': png bytes}."""
    b = pathlib.Path(src).read_bytes()
    n = struct.unpack('<I', b[12:16])[0]
    j, data = json.loads(b[20:20 + n]), bytearray(b[28 + n:])
    for i in j['images']:
        if i.get('name') in pictures:
            data += b'\0' * (-len(data) % 4)
            p = pictures[i['name']]
            j['bufferViews'].append({'buffer': 0, 'byteOffset': len(data), 'byteLength': len(p)})
            i['bufferView'] = len(j['bufferViews']) - 1
            data += p
    data += b'\0' * (-len(data) % 4)
    j['buffers'][0]['byteLength'] = len(data)
    t = json.dumps(j, separators=(',', ':')).encode()
    t += b' ' * (-len(t) % 4)
    pathlib.Path(out).write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(data)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(data), b'BIN\0') + data)


if __name__ == '__main__':
    who, tail, *rest = sys.argv[1:]
    look = rest[rest.index('--look') + 1] if '--look' in rest else None
    src = rest[rest.index('--from') + 1] if '--from' in rest else OUT / f'{who}.glb'
    made = repaint(who, **dict(r.split('=') for r in rest if '=' in r))
    if look:
        redress(src, look, dict(zip((who, 'eyes_cut', 'mouth_cut'), map(png, made))))
    else:
        for a, end in zip(made, ('', '_eyes', '_mouth')):
            (OUT / f'{who}_{tail}{end}.png').write_bytes(png(a))
