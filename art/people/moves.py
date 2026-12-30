"""The animation library, read straight from native/assets/anim/human.glb without Blender: how every
bone stands at a moment of an action. For seeing cloth in motion a second after it is cut.

    m = moves.Moves()
    P = flesh.move(rest_points, weights, m.at('walk', .2))

    python art/people/moves.py moth out.jpg walk:0 walk:.2 mop:.4 take_low:.5     # a clay sheet of those moments"""
import json
import pathlib
import struct
import sys

import numpy as np

import flesh

FILE = pathlib.Path(__file__).resolve().parents[2] / 'native/assets/anim/human.glb'
TURN = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])            # Blender's axes to the file's
KIND = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}
WIDE = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def _mat(t, q, s):
    x, y, z, w = q
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = R * s, t
    return M


class Moves:
    def __init__(self, path=FILE):
        b = pathlib.Path(path).read_bytes()
        n = struct.unpack('<I', b[12:16])[0]
        self.j, self.bin = json.loads(b[20:20 + n]), b[28 + n:]
        self.nodes = self.j['nodes']
        self.up = {c: i for i, k in enumerate(self.nodes) for c in k.get('children', [])}
        sk = self.j['skins'][0]
        inv = self._get(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
        self.joints = {self.nodes[k]['name']: (k, inv[i]) for i, k in enumerate(sk['joints'])}
        self.acts = {}
        for a in self.j['animations']:
            self.acts[a['name']] = [(c['target']['node'], c['target']['path'], self._get(a['samplers'][c['sampler']]['input'])[:, 0], self._get(a['samplers'][c['sampler']]['output'])) for c in a['channels']]
        self.names = sorted(self.acts)

    def _get(self, i):
        a = self.j['accessors'][i]
        v = self.j['bufferViews'][a['bufferView']]
        k = WIDE[a['type']]
        t = np.dtype('<' + KIND[a['componentType']])
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.frombuffer(self.bin, t, a['count'] * k, o).reshape(-1, k).astype(float)

    def long(self, name):
        return max(t[-1] for _, _, t, _ in self.acts[name])

    def at(self, name, when):
        """Bones x 3 x 4: from the rest pose to this moment, in our axes."""
        v = {i: [np.array(k.get('translation', [0, 0, 0]), float), np.array(k.get('rotation', [0, 0, 0, 1]), float), np.array(k.get('scale', [1, 1, 1]), float)] for i, k in enumerate(self.nodes)}
        for node, path, t, o in self.acts.get(name, []):
            j = int(np.clip(np.searchsorted(t, when) - 1, 0, max(len(t) - 2, 0)))
            f = 0 if len(t) < 2 else np.clip((when - t[j]) / max(t[j + 1] - t[j], 1e-9), 0, 1)
            a, b = o[j], o[min(j + 1, len(o) - 1)]
            if path == 'rotation' and a @ b < 0:
                b = -b
            q = a * (1 - f) + b * f
            if path == 'rotation':
                q = q / np.linalg.norm(q)
            v[node]['translation rotation scale'.split().index(path)] = q
        G = {}

        def world(i):
            if i not in G:
                M = _mat(*v[i])
                G[i] = world(self.up[i]) @ M if i in self.up else M
            return G[i]
        out = np.zeros((len(flesh.BONES), 3, 4))
        for i, n in enumerate(flesh.BONES):
            k, inv = self.joints[n]
            M = world(k) @ inv
            out[i, :, :3], out[i, :, 3] = TURN.T @ M[:3, :3] @ TURN, TURN.T @ M[:3, 3]
        return out


CLAY = {'coat': '#7a7848', 'storm': '#87854f', 'pocket': '#87854f', 'flap': '#97925e', 'lining': '#a05f2e', 'cuff_in': '#a05f2e', 'cuff': '#97925e', 'hood': '#7a7848', 'fur': '#e6d9b8', 'cord': '#e6d9b8', 'toggle': '#83592f', 'button': '#c89a60',
        'trousers': '#4b5866', 'hem_in': '#303a44', 'sole': '#8d8270', 'upper': '#b9ad98', 'tongue': '#a89c88', 'laces': '#f0e8d8', 'hair': '#4b3930', 'head': '#dcab86', 'hand': '#dcab86', 'forearm': '#dcab86',
        'shirt': '#d3d9cf', 'collar': '#e6ebe0', 'roll': '#e6ebe0', 'apron': '#e4572e', 'visor': '#e4572e', 'belt': '#6a4a30'}


def dressed(made, M=None):
    """Parts of a cut-out file for the quick viewer, in a pose (or as they hang)."""
    import quick as Q
    z = np.load(made)
    out = []
    for i, n in enumerate(str(k) for k in z['names']):
        if n.endswith('_cut'):
            continue
        P = z[f'{i}_P'] if M is None else flesh.move(z[f'{i}_R'], z[f'{i}_W'], M)
        out.append(Q.part(P, z[f'{i}_F'], CLAY.get(n, next((v for k, v in CLAY.items() if n.startswith(k)), '#b5b1a2')), smooth=70))
    return out


if __name__ == '__main__':
    import quick as Q
    who, out, *when = sys.argv[1:]
    m, cells = Moves(), []
    from PIL import Image
    rows = []
    for w in when:
        a, t = w.split(':')
        parts = dressed(FILE.parents[3] / f'artifacts/people/{who}.npz', m.at(a, float(t)))
        f = f'{out}.{len(rows)}.png'
        Q.sheet(f, parts, [(f'{w} three', 'three', (0, 0, .8), 1.8), ('left', 'right', (0, 0, .8), 1.8), ('rear', 'rear', (0, 0, .8), 1.8), ('game', Q.cam(), (0, 0, .75), 1.9, 'game')], px=300, cols=4)
        rows.append(Image.open(f).convert('RGB'))
        pathlib.Path(f).unlink()
    w = max(r.width for r in rows)
    two = 2 if len(rows) > 3 else 1
    h = rows[0].height
    s = Image.new('RGB', (w * two, h * -(-len(rows) // two)))
    for i, r in enumerate(rows):
        s.paste(r, (i % two * w, i // two * h))
    s.save(out, quality=90)
