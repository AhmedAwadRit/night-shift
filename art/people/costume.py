"""Who comes to the convention: ordinary people in a creature they have made themselves.

    python art/people/costume.py                    # all of them, into native/assets/models/people/costume_*.glb
    python art/people/costume.py moth pigeons       # only these

Trousers, trainers and hands are cut and painted here as for everybody else. What goes over them is
art/creatures/costume.py: the creature itself, laid over a person's bones, in felt. Then what gives it away,
if somebody looks: a zip up the back, and a badge on a ribbon.

They walk, wait and pay with everybody's actions (native/assets/anim/human.glb); how is in BodyManner."""
import io
import json
import pathlib
import struct
import subprocess
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'art/lib')]

import colour
import dress
import tailor as T
from cloth import unit
from PIL import Image

OUT = ROOT / 'native/assets/models/people'
# What is worn underneath and shows below: trousers, trainers, gloves. `badge`: the colours of the pass.
WEAR = dict(
    moth=dict(trousers='#3a4a6a', shoes='#d8d4c8', hand='#5b3a66', hem=.085, badge=('#e8a03a', '#fff4d8'), ribbon='#2f8fa0'),
    reservoir=dict(trousers='#4a3f38', shoes='#c23b32', hand='#3f8fa6', hem=.080, badge=('#d8503a', '#fff4e4'), ribbon='#e0b83c', hidden=.36),
    beetroot=dict(trousers='#2c3a52', shoes='#e4e0d4', hand='#8a1f4c', hem=.080, badge=('#3a8a5a', '#f4fbe8'), ribbon='#e8e2d0'),
    pigeons=dict(trousers='#5a6172', shoes='#c8503c', hand='#4a505e', hem=.085, badge=('#3a6ac0', '#eef4ff'), ribbon='#d84a6a', body='#5c6478', hidden=.62),
    frost=dict(trousers='#3a4654', shoes='#e0ddd2', hand='#7fb4dc', hem=.085, badge=('#c8503c', '#fff4e4'), ribbon='#e8783a', hidden=.44),
    statue=dict(trousers='#8a8a90', shoes='#d2483a', hand='#b8bcc0', hem=.080, badge=('#3a6a4a', '#f4fbe8'), ribbon='#3f78b0', hidden=.50, one_hand=True),
    fossil=dict(trousers='#201e26', shoes='#e8e4d8', hand='#26242c', hem=.085, badge=('#d8503a', '#fff4e4'), ribbon='#d8a03a', body='#201e26', hidden=.62, hood=False),
    signal=dict(trousers='#c8c6be', shoes='#2c3442', hand='#d8d6ce', hem=.085, badge=('#e0a83a', '#fff4e4'), ribbon='#4a9ac0', body='#c8c6be', hidden=.62, bands='#b8402c', hood=False),
    wax=dict(trousers='#2c2a30', shoes='#d8d4c8', hand='#d8cba4', hem=.080, badge=('#4a7a9a', '#eef6ff'), ribbon='#c8503c', hidden=.34),
    tailor=dict(trousers='#3a3444', shoes='#d2b43a', hand='#3a3440', hem=.085, badge=('#a83a5a', '#fff0f4'), ribbon='#3a9a7a', hidden=.55),
    windup=dict(trousers='#2c3a5c', shoes='#e8e4d8', hand='#e8c8b0', hem=.085, badge=('#3a8a5a', '#f4fbe8'), ribbon='#4a86c8', hidden=.84),
)


def under(name):
    """Legs, feet and hands, and for some a pullover with a hood."""
    k = WEAR[name]
    p = T.Somebody('plain')
    p.shoes('trainer', laces=3)
    p.trousers(hidden=k.get('hidden', .50), hem=k['hem'], long=1.04, bottom=.115)
    look = dict(trousers=k['trousers'], shoes=k['shoes'], sole='#f0ece0', skin=k['hand'], blush=k['hand'], hair='#222222', shorn=False, damp=.1, worn=.3, bags=0, shoe_kind='trainer' if 'trainer' in getattr(colour, 'SHOES', {}) else 'laced')
    if 'body' in k:
        p.top('coat', ease=.030, shoulder=.016, wide=.026, neck=(.088, .092), hem=.60, flare=.03, taper=.04, sleeve=(.092, .084, .070), past=.030, oval=(1.10, .86), rows=10, gap=.016, stiff=.8, squash=.5, near=.010)
        p.inside(rows=5, step=2)
        if k.get('hood', True):
            p.head('plain')
            p.hat('hood', tr=p.tr, droop=.004)
        look |= dict(coat=k['body'], weave='knit', lining='#3a404e', face=dict(iris=('#101018', '#202838')))
    p.hands()
    if k.get('one_hand'):                                              # the other arm is foam, and the real one is inside
        p.parts = [q for q in p.parts if q.name != 'hand' or q.P[:, 0].mean() < 0]
    extra = None
    if 'bands' in k:
        red = dress.ramp(k['bands'])

        def extra(s, w, R):
            s.cloth(red, 3.0, s.of('coat', 'trousers') & (np.floor(s.z / .105) % 2 == 0), form=.9, folds=1, mottle=.2, dither=0)
    return p, look, extra


# ---------------------------------------------------------------- what gives it away

def beams(P, F):
    """Triangles in groups by where they are, so that a straight line meets few of them."""
    return P[F]


def first(tri, xz, back):
    """The outermost point of the suit at this x and z, seen from behind or from in front; or nothing."""
    a, b, c = tri[:, 0][:, [0, 2]], tri[:, 1][:, [0, 2]], tri[:, 2][:, [0, 2]]
    d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    d = np.where(np.abs(d) < 1e-12, 1e-12, d)
    u = ((xz[0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (xz[1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / d
    v = ((b[:, 0] - a[:, 0]) * (xz[1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (xz[0] - a[:, 0])) / d
    m = (u >= 0) & (v >= 0) & (u + v <= 1)
    if not m.any():
        return None
    y = tri[m, 0, 1] + u[m] * (tri[m, 1, 1] - tri[m, 0, 1]) + v[m] * (tri[m, 2, 1] - tri[m, 0, 1])
    return y.max() if back else y.min()


def strip(tri, line, wide, back, gap, smooth=4):
    """A ribbon over the suit along (x, z), and a little proud of it."""
    L = np.array(line, float)
    y = np.array([max((q for q in (first(tri, (x + o, z), back) for o in (-wide * .4, 0, wide * .4)) if q is not None), default=np.nan) if back else
                  min((q for q in (first(tri, (x + o, z), back) for o in (-wide * .4, 0, wide * .4)) if q is not None), default=np.nan) for x, z in L])
    ok = ~np.isnan(y)
    y = np.interp(np.arange(len(y)), np.nonzero(ok)[0], y[ok])
    for _ in range(smooth):                                            # a zip bridges the hollows
        k = np.r_[y[:1], (y[:-2] + 2 * y[1:-1] + y[2:]) / 4, y[-1:]]
        y = np.maximum(y, k) if back else np.minimum(y, k)
    y += gap if back else -gap
    C = np.stack([L[:, 0], y, L[:, 1]], 1)
    t = unit(np.gradient(C, axis=0))
    n = np.tile((0, 1.0 if back else -1.0, .0), (len(C), 1))
    n = unit(n - t * (n * t).sum(1, keepdims=True))
    s = np.cross(t, n)
    along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    return C, s * wide / 2, n, along


PAGE = 64


def page(k):
    """One small picture for the zip, the ribbon and the badge. Rows from the top."""
    from pix import rgb
    a = np.zeros((PAGE, PAGE, 3), np.uint8)
    hexa = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)
    # 0..7: the zip, 8 wide, repeats every 4: dark tape, teeth
    for y in range(PAGE):
        for x in range(8):
            a[y, x] = hexa('#1c2026') if x in (0, 7) else hexa('#343a44') if x in (1, 6) else hexa('#d8dce0') if (y // 2 + (x > 3)) % 2 else hexa('#7c868e')
    # 8..13: the ribbon
    r = hexa(k['ribbon'])
    a[:, 8:14] = r
    a[:, 8] = (r * .68).astype(np.uint8)
    a[:, 13] = (r * .68).astype(np.uint8)
    a[::6, 10:12] = np.minimum(255, r.astype(int) + 60)
    # 16..40 x 0..32: the badge: a coloured head, a face nobody took trouble over, two lines
    c, w = hexa(k['badge'][0]), hexa(k['badge'][1])
    b = np.broadcast_to(w, (32, 24, 3)).copy()
    b[:9] = c
    b[3:6, 6:18] = w
    b[11:20, 3:11] = (c * .5 + w * .5).astype(np.uint8)
    b[12:15, 5:9], b[16:20, 4:10] = hexa('#40343a'), hexa('#40343a')
    for y, n in ((12, 20), (15, 18), (18, 21), (23, 19), (26, 14)):
        b[y, 13 if y < 21 else 3:n] = hexa('#5a5450')
    b[0], b[-1], b[:, 0], b[:, -1] = (x * .8 for x in (c, w, b[:, 0], b[:, -1]))
    a[:32, 16:40] = b
    a[:32, 40:64] = (w * .8).astype(np.uint8)                          # its back
    a[32:, 16:] = hexa('#c8ccd0')                                       # the slider and the clip
    return a


def extras(P, W, F, k, back=None, zip_=(1.30, .60), neck=1.225, low=1.0, half=.085):
    """Zip (or none) and badge: points, normals, places on the page, weights (from whatever is nearest on the suit), faces.
    back: the triangles the zip is sewn to, if not to all of them."""
    tri = P[F]
    X, Nn, U, Fa = [], [], [], []

    def quad_strip(C, s, n, v0, v1, along, rate):
        a = sum(len(x) for x in X)
        X.append(np.concatenate([C - s, C + s]))
        Nn.append(np.concatenate([n, n]))
        t = along * rate / PAGE
        U.append(np.concatenate([np.stack([np.full(len(C), v0 / PAGE), t], 1), np.stack([np.full(len(C), v1 / PAGE), t], 1)]))
        m = len(C)
        for i in range(m - 1):
            q = (a + i, a + m + i, a + m + i + 1, a + i + 1)
            Fa.extend([(q[0], q[1], q[2]), (q[0], q[2], q[3])])

    def card(mid, right, up, n, w, h, x0, y0, x1, y1):
        a = sum(len(x) for x in X)
        X.append(np.array([mid + right * i * w / 2 + up * j * h / 2 for j in (1, -1) for i in (-1, 1)]))
        Nn.append(np.tile(n, (4, 1)))
        U.append(np.array([(x / PAGE, y / PAGE) for y in (y0, y1) for x in (x0, x1)]))
        Fa.extend([(a, a + 2, a + 3), (a, a + 3, a + 1)])
    if zip_:
        C, s, n, al = strip(tri if back is None else P[back], [(0, z) for z in np.linspace(zip_[0], zip_[1], 20)], .034, True, .007)
        quad_strip(C, s, n, 0, 8, al, 128)
        # the slider, a hand's breadth below the top: nobody can do up their own back
        i = 2
        card(C[i] + n[i] * .006 + np.array([0, 0, -.022]), np.array([-1.0, 0, 0]), np.array([0, 0, 1.0]), n[i], .020, .052, 34, 36, 44, 60)
    # the ribbon: from the sides of the neck to the breastbone
    for side in (1, -1):
        t = np.linspace(0, 1, 9)
        line = [(side * (half * (1 - q) + .004), neck + (low - neck) * q) for q in t]
        C, s, n, al = strip(tri, line, .020, False, .010, 2)
        quad_strip(C, s, n, 8, 14, al, 128)
    y = min(q for q in (first(tri, (x, low - z), False) for x in (-.03, 0, .03) for z in (.03, .07, .11)) if q is not None) - .018
    mid = np.array([0, y, low - .062])
    lean = np.array([0, -.12, 1.0]) / np.linalg.norm([0, .12, 1.0])
    out = np.array([0, -1.0, -.12]) / np.linalg.norm([0, 1.0, .12])
    card(mid, np.array([1.0, 0, 0]), lean, out, .084, .112, 16, 0, 40, 32)
    card(mid - out * .004, np.array([-1.0, 0, 0]), lean, -out, .084, .112, 40, 0, 64, 32)
    X, Nn, U = np.concatenate(X), np.concatenate(Nn), np.concatenate(U)
    used = np.unique(F)
    from scipy.spatial import cKDTree
    _, near = cKDTree(P[used]).query(X, k=3)
    w = W[used][near].mean(1)
    # a card does not bend
    m = len(X) - 8
    w[m:] = w[m:].mean(0)
    return X, Nn, U, w, np.array(Fa)


# ---------------------------------------------------------------- one file of the two

def add(path, pieces, pictures, lights=None):
    """Put more meshes into a .glb on the same skeleton. pieces: [(mesh name, [(material, P, N, U, W, F)], bone names)];
    everything z up, as it is made. lights: {picture: what of it shines by itself}."""
    b = path.read_bytes()
    n = struct.unpack('<I', b[12:16])[0]
    J, data = json.loads(b[20:20 + n]), bytearray(b[28 + n:])
    order = [J['nodes'][i]['name'] for i in J['skins'][0]['joints']]
    rig = next(i for i, k in enumerate(J['nodes']) if k['name'] == 'rig')

    def put(a, kind=None, target=None, comp=None, box=False):
        while len(data) % 4:
            data.append(0)
        v = {'buffer': 0, 'byteOffset': len(data), 'byteLength': a.nbytes}
        if target:
            v['target'] = target
        data.extend(a.tobytes())
        J['bufferViews'].append(v)
        if kind is None:
            return len(J['bufferViews']) - 1
        k = {'bufferView': len(J['bufferViews']) - 1, 'componentType': comp, 'count': len(a), 'type': kind}
        if box:
            k['min'], k['max'] = [float(x) for x in a.min(0)], [float(x) for x in a.max(0)]
        J['accessors'].append(k)
        return len(J['accessors']) - 1
    number, shown = {}, {}
    yup = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1).astype('<f4')
    for name, prims, names in pieces:
        slot, out = np.array([order.index(x) for x in names]), []
        for stuff, P, N, U, W, F in prims:
            top = np.argsort(-W, 1)[:, :4]
            w4 = np.take_along_axis(W, top, 1)
            w4 = w4 / w4.sum(1, keepdims=True)
            at = {'POSITION': put(yup(P), 'VEC3', 34962, 5126, True), 'NORMAL': put(yup(unit(N)), 'VEC3', 34962, 5126), 'TEXCOORD_0': put(U.astype('<f4'), 'VEC2', 34962, 5126),
                  'JOINTS_0': put(slot[top].astype('u1'), 'VEC4', 34962, 5121), 'WEIGHTS_0': put(w4.astype('<f4'), 'VEC4', 34962, 5126)}
            ind = put(F.ravel().astype('<u2' if len(P) < 65536 else '<u4'), 'SCALAR', 34963, 5123 if len(P) < 65536 else 5125)
            if stuff not in number:
                number[stuff] = len(J['materials'])
                pic = next(k for k in pictures if stuff.startswith(k))
                for key, a in ((pic, pictures[pic]), (pic + '_light', (lights or {}).get(pic))):
                    if a is not None and key not in shown:
                        f = io.BytesIO()
                        Image.fromarray(a).save(f, 'PNG', optimize=True)
                        J['images'].append({'bufferView': put(np.frombuffer(f.getvalue(), 'u1')), 'mimeType': 'image/png', 'name': key})
                        J['textures'].append({'sampler': 0, 'source': len(J['images']) - 1})
                        shown[key] = len(J['textures']) - 1
                m = {'name': stuff, 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': .95, 'baseColorTexture': {'index': shown[pic]}}}
                if pic + '_light' in shown:
                    m['emissiveTexture'], m['emissiveFactor'] = {'index': shown[pic + '_light']}, [1, 1, 1]
                if '_cut' in stuff:
                    m['alphaMode'], m['alphaCutoff'] = 'MASK', .5
                if '_two' in stuff:
                    m['doubleSided'] = True
                J['materials'].append(m)
            out.append({'attributes': at, 'indices': ind, 'material': number[stuff]})
        J['meshes'].append({'name': name, 'primitives': out})
        J['nodes'][rig].setdefault('children', []).append(len(J['nodes']))
        J['nodes'].append({'name': name, 'mesh': len(J['meshes']) - 1, 'skin': 0})
    while len(data) % 4:
        data.append(0)
    J['buffers'] = [{'byteLength': len(data)}]
    t = json.dumps(J, separators=(',', ':')).encode()
    t += b' ' * (-len(t) % 4)
    path.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(t) + len(data), len(t), 0x4E4F534A) + t + struct.pack('<II', len(data), 0x004E4942) + bytes(data))


# Where the zip runs, where the ribbon lies.
MARKS = dict(moth=dict(zip_=(1.28, .70), neck=1.17, low=.97, half=.100), reservoir=dict(zip_=(1.22, .34), neck=1.19, low=1.12, half=.105), beetroot=dict(zip_=(1.30, .62), neck=1.34, low=1.16, half=.17), pigeons=dict(zip_=(1.14, .68), neck=1.20, low=1.06, half=.09),
             frost=dict(zip_=(1.20, .62), neck=1.17, low=.95, half=.12), statue=dict(zip_=(1.19, .48), neck=1.20, low=1.00, half=.08), fossil=dict(zip_=(1.14, .82), neck=1.20, low=.95, half=.09), signal=dict(zip_=(1.16, .76), neck=1.20, low=1.04, half=.09),
             wax=dict(zip_=(1.16, .30), neck=1.19, low=1.0, half=.09), tailor=dict(zip_=(1.20, .98), neck=1.20, low=1.0, half=.09), windup=dict(zip_=(1.17, .80), neck=1.18, low=.99, half=.09))


def whole(p, names):
    """Some parts of somebody as one body of triangles."""
    P, W, F, n = [], [], [], 0
    for q in p.parts:
        if q.name in names:
            four = q.F[q.F[:, 3] >= 0]
            P.append(q.rest), W.append(q.W), F.append(np.vstack([q.F[:, :3], four[:, [0, 2, 3]]]) + n)
            n += len(q.rest)
    return np.concatenate(P), np.concatenate(W), np.concatenate(F)


def vampire():
    """Somebody has hired evening dress and powdered their face. The ribbon is all that gives it away."""
    import flesh
    import late
    p, look, tall, extra = late.vampire()
    path = OUT / 'costume_vampire.glb'
    colour.paint(p, look, 'costume_vampire', path=path, tall=tall, extra=extra)
    P, W, F = whole(p, ('coat', 'lapel', 'collar', 'inner', 'silk', 'button'))
    X, N, U, w, f = extras(P, W, F, dict(ribbon='#c8503c', badge=('#3a6ac0', '#eef4ff')), zip_=None, neck=1.19, low=.99, half=.10)
    add(path, [('pass', [('pass_vampire_two', X, N, U, w, f)], flesh.BONES)], {'pass_vampire': page(dict(ribbon='#c8503c', badge=('#3a6ac0', '#eef4ff')))})
    print('wrote', path.relative_to(ROOT).as_posix(), f'{path.stat().st_size >> 10} KB')


def make(name):
    if name == 'vampire':
        return vampire()
    p, look, extra = under(name)
    path = OUT / f'costume_{name}.glb'
    colour.paint(p, look, f'costume_{name}', path=path, extra=extra)
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / 'suit.npz'
        subprocess.run([sys.executable, str(ROOT / 'art/creatures/costume.py'), name, str(f)], check=True)
        s = dict(np.load(f))
    prims = []
    for i, tag in enumerate(s['tags']):
        m = s['M'] == i
        if not m.any():
            continue
        # every corner for itself, then those that are the same once
        v, uv = s['F'][m].ravel(), s['U'][m].reshape(-1, 2)
        key = np.hstack([v[:, None], np.round(uv * 8192).astype(np.int64)])
        _, one, idx = np.unique(key, axis=0, return_index=True, return_inverse=True)
        v1 = v[one]
        prims.append((f'suit_{name}' + (f'_{tag}' if tag else ''), s['P'][v1], s['N'][v1], uv[one], s['W'][v1], idx.ravel().reshape(-1, 3)))
    import flesh
    P, F, back = s['P'], s['F'], None
    W = np.zeros((len(P), len(flesh.BONES)))
    W[:, [flesh.BONES.index(b) for b in s['names']]] = s['W']
    if 'body' in WEAR[name]:                                           # the zip is in the pullover then
        q, w, f = whole(p, ('coat',))
        back = f + len(P)
        P, W, F = np.concatenate([P, q]), np.concatenate([W, w]), np.concatenate([F, back])
    X, N, U, W, F = extras(P, W, F, WEAR[name], back, **MARKS[name])
    add(path, [('suit', prims, list(s['names'])), ('pass', [(f'pass_{name}_two', X, N, U, W, F)], flesh.BONES)], {f'suit_{name}': s['picture'], f'pass_{name}': page(WEAR[name])}, {f'suit_{name}': s['lights']} if 'lights' in s else None)
    print('wrote', path.relative_to(ROOT).as_posix(), f'{path.stat().st_size >> 10} KB')


if __name__ == '__main__':
    for who in [a for a in sys.argv[1:] if '=' not in a] or [*WEAR, 'vampire']:
        make(who)
