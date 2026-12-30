"""Bodies at house proportions, on the one skeleton everybody shares. Plain numpy.

    import flesh
    b = flesh.body('plain')          # or slight heavy broad old
    b.co, b.quad, b.w                # skin, faces, weights (points x bones)
    b.near(points)                   # nearest skin: distance, position, normal, weights

A MakeHuman body is carried over bone by bone: the flesh round each of its bones is moved,
turned and scaled to where our bone is. The skeleton is therefore identical for every
build, and only the flesh differs."""
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent

# ---------------------------------------------------------------- the skeleton
# Left side and middle, metres: where each bone starts and ends, standing 1.60 tall.
# The right side is the mirror image.
_S = np.array
SHOULDER, ELBOW, WRIST = _S([.180, .012, 1.178]), _S([.326, .017, 1.016]), _S([.443, -.029, .874])
HIP, KNEE, ANKLE, BALL, TOE = _S([.090, .0, .765]), _S([.099, -.014, .425]), _S([.107, .014, .088]), _S([.116, -.106, .028]), _S([.121, -.176, .026])

JOINTS = {
    'Root': ((0, 0, 0), (0, .10, 0)),
    'pelvis': ((0, .002, .775), (0, .004, .845)),
    'spine_01': ((0, .004, .845), (0, .004, .905)),
    'spine_02': ((0, .004, .905), (0, .006, .972)),
    'spine_03': ((0, .006, .972), (0, .018, 1.15)),
    'neck_01': ((0, .018, 1.222), (0, -.006, 1.332)),
    'head': ((0, -.006, 1.332), (0, -.006, 1.595)),
    'clavicle_l': ((.020, -.012, 1.190), SHOULDER),
    'upperarm_l': (SHOULDER, ELBOW),
    'lowerarm_l': (ELBOW, WRIST),
    'thigh_l': (HIP, KNEE),
    'calf_l': (KNEE, ANKLE),
    'foot_l': (ANKLE, BALL),
    'ball_l': (BALL, TOE),
}
PARENT = {'pelvis': 'Root', 'spine_01': 'pelvis', 'spine_02': 'spine_01', 'spine_03': 'spine_02', 'neck_01': 'spine_03', 'head': 'neck_01',
          'clavicle_l': 'spine_03', 'upperarm_l': 'clavicle_l', 'lowerarm_l': 'upperarm_l', 'hand_l': 'lowerarm_l',
          'thigh_l': 'pelvis', 'calf_l': 'thigh_l', 'foot_l': 'calf_l', 'ball_l': 'foot_l'}

# The hand has its own axes: `along` to the fingertips, `palm` out of the palm, `side` to the thumb.
HAND = 1.07          # everything about the hand below is multiplied by this


def _unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


_along = _unit(_unit(WRIST - ELBOW) + [-.05, -.06, -.02])
_side = np.array([.10, -1.0, .06])
_side = _unit(_side - _along * (_side @ _along))
_palm = np.cross(_along, _side)          # left hand: towards the thigh
HAND_AXES = np.stack([_side, _palm, _along], 1)


def on_hand(side, palm, along):
    """A point on the left hand, in metres from the wrist (before the hand's own size)."""
    return WRIST + HAND_AXES @ np.array([side, palm, along], float) * HAND


def _fingers():
    J = {'hand_l': (WRIST, on_hand(0, .0, .080))}
    # knuckle: sideways, along; then lengths of the three joints
    rows = {'index': (.030, .0835, (.036, .026, .022)), 'middle': (.009, .0875, (.038, .028, .024)), 'ring': (-.012, .0850, (.036, .026, .023)), 'pinky': (-.031, .0785, (.029, .021, .019))}
    fan = {'index': .05, 'middle': 0.0, 'ring': -.045, 'pinky': -.10}
    for n, (s, a, ls) in rows.items():
        p, bend, last = np.array([s, .002, a]), .10, 'hand_l'
        for i, l in enumerate(ls):
            bend += .16
            d = _unit([fan[n], np.sin(bend), np.cos(bend)])
            J[f'{n}_0{i + 1}_l'] = (on_hand(*p), on_hand(*(p + d * l)))
            PARENT[f'{n}_0{i + 1}_l'], last = last, f'{n}_0{i + 1}_l'
            p = p + d * l
    p, last = np.array([.026, .010, .020]), 'hand_l'
    for i, (l, d) in enumerate(((.036, (.72, .34, .62)), (.030, (.52, .30, .80)), (.026, (.34, .30, .89)))):
        d = _unit(d)
        J[f'thumb_0{i + 1}_l'] = (on_hand(*p), on_hand(*(p + d * l)))
        PARENT[f'thumb_0{i + 1}_l'], last = last, f'thumb_0{i + 1}_l'
        p = p + d * l
    return J


JOINTS.update(_fingers())


def _mirror(p):
    return np.array([-p[0], p[1], p[2]])


for _n in [n for n in JOINTS if n.endswith('_l')]:
    JOINTS[_n[:-2] + '_r'] = tuple(_mirror(p) for p in JOINTS[_n])
for _n in [n for n in PARENT if n.endswith('_l')]:
    _p = PARENT[_n]
    PARENT[_n[:-2] + '_r'] = _p[:-2] + '_r' if _p.endswith('_l') else _p
JOINTS = {k: (np.asarray(a, float), np.asarray(b, float)) for k, (a, b) in JOINTS.items()}
BONES = list(JOINTS)
INDEX = {n: i for i, n in enumerate(BONES)}

# ---------------------------------------------------------------- carrying flesh over

# How much wider and deeper the flesh round each bone gets, against MakeHuman's.
GIRTH = {'pelvis': (1.06, 1.06), 'spine_01': (1.10, 1.08), 'spine_02': (1.12, 1.08), 'spine_03': (1.18, 1.08), 'neck_01': (1.36, 1.36), 'head': (1.74, 1.36),
         'clavicle_l': (.98, .98), 'upperarm_l': (1.08, 1.08), 'lowerarm_l': (1.30, 1.30), 'hand_l': (1.24, 1.24), 'thigh_l': (1.13, 1.13), 'calf_l': (1.18, 1.18),
         'foot_l': (1.26, 1.12), 'ball_l': (1.26, 1.12)}
STAND = ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head')      # these are scaled upright, never tilted
CROWN = 1.595
# Our faces are not theirs enlarged: less forehead, more face. Heights of chin, mouth, nose, eyes, brow, crown.
FACE = (1.283, 1.345, 1.384, 1.452, 1.482, CROWN)
FACE_WAS = (.0, .188, .285, .500, .588, 1.0)          # the same six, from chin to crown, on any MakeHuman head


def _between(a, b):
    """The rotation that takes direction a to b the short way."""
    a, b = _unit(a), _unit(b)
    v, c = np.cross(a, b), a @ b
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def _moves(d, girth, face):
    """For every MakeHuman bone, a function that carries points to our bone."""
    names = [str(n) for n in d['bones']]
    old = {n: (d['head'][i], d['tail'][i]) for i, n in enumerate(names)}
    out = {}
    up = dict(zip(STAND, STAND[1:]))
    full = d['full_co']
    mid = full[(np.abs(full[:, 0]) < .004) & (full[:, 1] < old['head'][0][1] - .06)]
    crown = full[:, 2].max()
    under = mid[(mid[:, 2] > old['head'][0][2] - .10) & (mid[:, 2] < old['head'][0][2] - .04)]
    chin = under[under[:, 1] < under[:, 1].min() + .022][:, 2].min()
    heights = chin + np.array(FACE_WAS) * (crown - chin)
    for n in names:
        if n == 'Root':
            continue
        base = n if n in GIRTH else n[:-2] + '_l' if n[:-2] + '_l' in GIRTH else 'hand_l'
        g = girth.get(base, GIRTH[base])
        (h0, t0), (h1, t1) = old[n], JOINTS[n]
        if n == 'head':
            def f(p, h0=h0, h1=h1, g=g):
                z = np.interp(p[:, 2], heights, face)
                z = np.where(p[:, 2] < heights[0], face[0] + (p[:, 2] - heights[0]) * 1.2, z)
                return np.stack([h1[0] + (p[:, 0] - h0[0]) * g[0], h1[1] + (p[:, 1] - h0[1]) * g[1], z], 1)
        elif n in STAND:
            nx = up[n]
            top0, top1 = (heights[0], face[0]) if nx == 'head' else (old[nx][0][2], JOINTS[nx][0][2])
            A = np.diag([g[0], g[1], (top1 - h1[2]) / (top0 - h0[2])])
            f = lambda p, A=A, h0=h0, h1=h1: (p - h0) @ A.T + h1
        else:
            u = _unit(t0 - h0)
            k = g[1] if n.startswith('hand') else np.linalg.norm(t1 - h1) / np.linalg.norm(t0 - h0)
            A = _between(t0 - h0, t1 - h1) @ (g[0] * (np.eye(3) - np.outer(u, u)) + k * np.outer(u, u))
            f = lambda p, A=A, h0=h0, h1=h1: (p - h0) @ A.T + h1
        out[n] = f
    return names, out


def spread(wi, wv, names):
    """MakeHuman's four strongest weights as a full table over our bones."""
    w = np.zeros((len(wi), len(BONES)))
    m = np.array([INDEX.get(n, 0) for n in names])
    for k in range(wi.shape[1]):
        ok = wi[:, k] >= 0
        np.add.at(w, (np.nonzero(ok)[0], m[wi[ok, k]]), wv[ok, k])
    return w / np.maximum(w.sum(1, keepdims=True), 1e-9)


class Flesh:
    def __init__(self, co, quad, w):
        self.co, self.quad, self.w = co, quad, w
        t = np.vstack([quad[:, :3], quad[quad[:, 3] >= 0][:, [0, 2, 3]]])
        n = np.zeros_like(co)
        fn = np.cross(co[t[:, 1]] - co[t[:, 0]], co[t[:, 2]] - co[t[:, 0]])
        for k in range(3):
            np.add.at(n, t[:, k], fn)
        self.n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
        self.tri = t
        self._tree = None

    def near(self, p, only=None):
        """Nearest skin to each point: distance (minus inside), place, outward direction, weights."""
        from scipy.spatial import cKDTree
        if self._tree is None:
            self._tree = cKDTree(self.co)
        p = np.atleast_2d(p)
        d, i = self._tree.query(p, k=4)
        k = 1 / np.maximum(d, 1e-5) ** 2
        k /= k.sum(1, keepdims=True)
        q, n = np.einsum('ik,ikj->ij', k, self.co[i]), np.einsum('ik,ikj->ij', k, self.n[i])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        s = ((p - q) * n).sum(1)
        return s, q, n, np.einsum('ik,ikj->ij', k, self.w[i])


def carry(d, part, girth=None, face=FACE, co=None):
    """Points of one of the meshes in a build, at house proportions."""
    names, M = _moves(d, girth or {}, face)
    co = d[f'{part}_co'].astype(float) if co is None else co
    wi, wv = d[f'{part}_wi'], d[f'{part}_wv']
    out, tot = np.zeros_like(co), np.zeros(len(co))
    for k in range(wi.shape[1]):
        for b, n in enumerate(names):
            m = wi[:, k] == b
            if m.any() and n in M:
                out[m] += wv[m, k, None] * M[n](co[m])
                tot[m] += wv[m, k]
    return out / tot[:, None], spread(wi, wv, names)


def load(name):
    return np.load(HERE / 'builds' / f'{name}.npz')


def slope(co, trap=.030, tip=.014, cap=.012):
    """MakeHuman's shoulders are a shelf. Ours run down from the neck and round off into the arm."""
    co = co.copy()
    x, y, z = np.abs(co[:, 0]), co[:, 1], co[:, 2]
    up = np.clip((z - 1.14) / .07, 0, 1) * (z < 1.31)
    near = np.exp(-((y - .015) / .075) ** 2)
    co[:, 2] += up * near * (trap * np.exp(-((x - .082) / .040) ** 2) - tip * np.exp(-((x - .190) / .040) ** 2))
    # the outer top of the arm, which becomes the corner of the shoulder when the arm hangs
    d = np.exp(-(((x - .232) / .040) ** 2 + ((z - 1.185) / .040) ** 2)) * near
    co[:, 0] -= np.sign(co[:, 0]) * cap * d * .8
    co[:, 2] -= cap * d * .6
    return co


# How far from the plain body each build is taken: MakeHuman's own differences are too polite for us.
MORE = {'slight': 1.5, 'heavy': 2.2, 'broad': 1.6, 'old': 1.3}


def body(name='plain', part='full', girth=None, face=FACE, more=None):
    d = load(name)
    co, w = carry(d, part, girth, face)
    k = MORE.get(name, 1) if more is None else more
    if k != 1:
        base, _ = carry(load('plain'), part, girth, face)
        head = w[:, INDEX['head']] > .5
        co = np.where(head[:, None], base + (co - base) * min(k, 1.35), base + (co - base) * k)
    return Flesh(slope(co), d[f'{part}_quad'].astype(int), w)


# ---------------------------------------------------------------- moving it, outside Blender

def turn(axis, degrees):
    """A rotation about one of the world's axes: 'x' 'y' 'z' or any direction."""
    a = _unit({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(axis, axis) if isinstance(axis, str) else axis)
    t = np.radians(degrees)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def stance(turns):
    """Where each bone goes when joints turn. turns: {bone: 3x3, about the world's axes as they are at rest}.
    Name a left bone and the right one mirrors it. Returns bones x 3 x 4."""
    F = np.diag([-1.0, 1, 1])
    t = dict(turns)
    for n, r in turns.items():
        if n.endswith('_l') and n[:-2] + '_r' not in t:
            t[n[:-2] + '_r'] = F @ r @ F
    M = np.zeros((len(BONES), 3, 4))
    for n in BONES:
        i, p = INDEX[n], PARENT.get(n)
        up = M[INDEX[p]] if p else np.hstack([np.eye(3), np.zeros((3, 1))])
        r, h = t.get(n, np.eye(3)), JOINTS[n][0]
        M[i, :, :3] = up[:, :3] @ r
        M[i, :, 3] = up[:, :3] @ (h - r @ h) + up[:, 3]
    return M


def move(P, W, M, back=False):
    """Points carried by the bones they belong to, or back again."""
    A = np.einsum('pb,bij->pij', W / np.maximum(W.sum(1, keepdims=True), 1e-9), M)
    if not back:
        return np.einsum('pij,pj->pi', A[:, :, :3], P) + A[:, :, 3]
    return np.linalg.solve(A[:, :, :3], (P - A[:, :, 3])[..., None])[..., 0]


# How somebody stands about: shoulders let go, arms hanging a little way out, elbows not quite straight.
EASY = {'clavicle_l': turn('y', 9), 'upperarm_l': turn('x', 3) @ turn('y', 20), 'lowerarm_l': turn('x', -10)}


def posed(b, M):
    return Flesh(move(b.co, b.w, M), b.quad, b.w)


def mitten(b):
    """The same body with fists for hands, so that sleeves do not snag on fingers while they are draped."""
    co = b.co.copy()
    for s, m in (('_l', 1), ('_r', -1)):
        ids = [i for i, n in enumerate(BONES) if n.endswith(s) and (n.startswith('hand') or n[:5] in ('thumb', 'index', 'middl', 'ring_', 'pinky'))]
        k = b.w[:, ids].sum(1)
        a, u = WRIST * [m, 1, 1], HAND_AXES[:, 2] * [m, 1, 1]
        d = co - a
        t = d @ u
        r = d - t[:, None] * u
        ln = np.linalg.norm(r, axis=1, keepdims=True)
        fist = a + u * t[:, None] + r / np.maximum(ln, 1e-6) * np.minimum(ln, .042)
        co += (fist - co) * np.clip(k * 1.6, 0, 1)[:, None]
    return Flesh(co, b.quad, b.w)
