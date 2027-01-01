"""What an animator needs, in plain numpy: everybody's skeleton, curves with uneven timing, springs,
and the solving that puts feet on floors and hands on things.

An action is a set of curves on a dozen handles (hips, chest, head, two arms, two feet), not on
fifty bones. `Act.solve()` turns them into bones. It never touches Blender: `strip.py` draws the
result in a second, and `build.py` carries it into Blender and out as human.glb.

Axes are Godot's, standing at the origin: x is the figure's left, y up, z the way it faces. Metres
and degrees. For hips, chest and head: pitch bends forward, yaw turns to the figure's left, roll
tips to its right, each measured in the world, not from the block below. That way the head stays
level by itself, and "hips, then chest, then head" is three curves one after the other."""
import json
import pathlib
import struct

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
FPS = 30
SIDES = ('l', 'r')


# ---------------------------------------------------------------- turning things. Quaternions are w x y z

def mul(*qs):
    a = np.asarray(qs[0], float)
    for b in qs[1:]:
        b = np.asarray(b, float)
        aw, ax, ay, az = np.moveaxis(a, -1, 0)
        bw, bx, by, bz = np.moveaxis(b, -1, 0)
        a = np.stack([aw * bw - ax * bx - ay * by - az * bz, aw * bx + ax * bw + ay * bz - az * by,
                      aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw], -1)
    return a


def inv(q):
    return np.asarray(q, float) * (1, -1, -1, -1)


def rot(q, v):
    q, v = np.asarray(q, float), np.asarray(v, float)
    u = q[..., 1:]
    c = 2 * np.cross(u, v)
    return v + q[..., :1] * c + np.cross(u, c)


def turn(axis, deg):
    """Turned by some degrees (a number or a curve) about an axis (one, or one a frame)."""
    h = np.radians(np.asarray(deg, float)) / 2
    axis = unit(np.asarray(axis, float))
    h = np.broadcast_to(h, np.broadcast_shapes(h.shape, axis.shape[:-1]))
    return np.concatenate([np.cos(h)[..., None], np.sin(h)[..., None] * axis], -1)


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


X, Y, Z = np.eye(3)


def block(pitch, yaw, roll):
    """How the hips, the chest or the head is turned."""
    return mul(turn(Y, yaw), turn(X, pitch), turn(Z, roll))


def from_axes(x, y):
    """The turn that takes a bone's own x and y to these. y is kept, x is made square to it."""
    y = unit(y)
    x = unit(x - (x * y).sum(-1, keepdims=True) * y)
    return from_matrix(np.stack([x, y, np.cross(x, y)], -1))


def from_matrix(m):
    m = np.asarray(m, float)
    t = np.stack([1 + m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2], 1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2],
                  1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2]], -1)
    k = t.argmax(-1)
    a, b, c = m[..., 2, 1] - m[..., 1, 2], m[..., 0, 2] - m[..., 2, 0], m[..., 1, 0] - m[..., 0, 1]
    d, e, f = m[..., 1, 0] + m[..., 0, 1], m[..., 0, 2] + m[..., 2, 0], m[..., 2, 1] + m[..., 1, 2]
    all4 = np.stack([np.stack([t[..., 0], a, b, c], -1), np.stack([a, t[..., 1], d, e], -1), np.stack([b, d, t[..., 2], f], -1), np.stack([c, e, f, t[..., 3]], -1)], -2)
    q = np.take_along_axis(all4, k[..., None, None].repeat(4, -1), -2)[..., 0, :]
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def between(a, b, w):
    """Part of the way from one turn to another."""
    a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float))
    w = np.asarray(w, float)[..., None] if np.ndim(w) else w
    d = (a * b).sum(-1, keepdims=True)
    b = np.where(d < 0, -b, b)
    h = np.arccos(np.clip(np.abs(d), 0, 1))
    s = np.sin(h)
    small = s < 1e-5
    s = np.where(small, 1, s)
    q = np.where(small, a * (1 - w) + b * w, (np.sin((1 - w) * h) * a + np.sin(w * h) * b) / s)
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def twist_of(q, axis):
    """The part of a turn that spins about an axis."""
    p = (q[..., 1:] * axis).sum(-1, keepdims=True)
    t = np.concatenate([q[..., :1], p * axis], -1)
    return t / np.maximum(np.linalg.norm(t, axis=-1, keepdims=True), 1e-9)


# ---------------------------------------------------------------- the skeleton everybody shares

class Rig:
    """Bones and flesh of a .glb, read from the file itself so nothing is typed twice."""

    def __init__(self, path=ROOT / 'native/assets/models/people/base.glb'):
        raw = pathlib.Path(path).read_bytes()
        n = struct.unpack('<I', raw[12:16])[0]
        j, blob = json.loads(raw[20:20 + n]), raw[28 + n:]
        nodes = j['nodes']
        up = {c: i for i, x in enumerate(nodes) for c in x.get('children', [])}
        skin = j['skins'][0]
        order, todo = [], [i for i in skin['joints'] if up.get(i) not in skin['joints']]
        while todo:
            i = todo.pop(0)
            order.append(i)
            todo += nodes[i].get('children', [])
        self.names = [nodes[i]['name'] for i in order]
        self.at = {x: k for k, x in enumerate(self.names)}
        self.parent = [order.index(up[i]) if up.get(i) in order else -1 for i in order]
        q = np.array([nodes[i].get('rotation', (0, 0, 0, 1)) for i in order], float)[:, [3, 0, 1, 2]]
        self.rest = q / np.linalg.norm(q, axis=1, keepdims=True)                 # turned from the bone above
        self.off = np.array([nodes[i].get('translation', (0, 0, 0)) for i in order], float)
        self.RQ, self.RP = np.zeros((len(order), 4)), np.zeros((len(order), 3))   # in the world, at rest
        for k, p in enumerate(self.parent):
            self.RQ[k] = self.rest[k] if p < 0 else mul(self.RQ[p], self.rest[k])
            self.RP[k] = self.off[k] if p < 0 else self.RP[p] + rot(self.RQ[p], self.off[k])

        def read(i):
            a = j['accessors'][i]
            v = j['bufferViews'][a['bufferView']]
            k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
            ty = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]
            st = v.get('byteStride', 0) or np.dtype(ty).itemsize * k
            o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
            r = np.lib.stride_tricks.as_strided(np.frombuffer(blob, 'u1', count=st * (a['count'] - 1) + np.dtype(ty).itemsize * k, offset=o), (a['count'], np.dtype(ty).itemsize * k), (st, 1))
            r = np.frombuffer(r.tobytes(), ty).reshape(a['count'], k).astype(float)
            return r / {'i1': 127, 'u1': 255, '<i2': 32767, '<u2': 65535}[ty] if a.get('normalized') else r

        v, no, jo, we, fa, self.look = [], [], [], [], [], []
        home = [order.index(i) for i in skin['joints']]
        for x in nodes:
            if 'mesh' not in x or 'skin' not in x:
                continue
            for p in j['meshes'][x['mesh']]['primitives']:
                at, base = p['attributes'], sum(map(len, v))
                v.append(read(at['POSITION'])), no.append(read(at['NORMAL'])), we.append(read(at['WEIGHTS_0']))
                jo.append(np.array(home)[read(at['JOINTS_0']).astype(int)])
                fa.append(read(p['indices']).astype(int).reshape(-1, 3) + base)
        self.v, self.no, self.jo, self.we, self.fa = (np.concatenate(q) for q in (v, no, jo, we, fa))
        self.we = self.we / self.we.sum(1, keepdims=True)
        P = self.place
        feet = self.v[(self.jo[np.arange(len(self.v)), self.we.argmax(1)] == self.at['foot_l']) | (self.jo[np.arange(len(self.v)), self.we.argmax(1)] == self.at['ball_l'])]
        self.heel, self.toe = float(feet[:, 2].min()), float(feet[:, 2].max())    # how far the foot reaches back and forward
        self.arm = np.linalg.norm(P('lowerarm_l') - P('upperarm_l')), np.linalg.norm(P('hand_l') - P('lowerarm_l'))
        self.leg = np.linalg.norm(P('calf_l') - P('thigh_l')), np.linalg.norm(P('foot_l') - P('calf_l'))

    def place(self, bone):
        return self.RP[self.at[bone]]

    def skin(self, Q, P):
        """Flesh of some frames: points and normals. Q, P are every bone in the world, a frame each."""
        d = mul(Q, inv(self.RQ))
        o = P - rot(d, self.RP)
        v = n = 0
        for k in range(self.jo.shape[1]):
            b, w = self.jo[:, k], self.we[:, k, None]
            v = v + w * (rot(d[:, b], self.v) + o[:, b])
            n = n + w * rot(d[:, b], self.no)
        return v, unit(n)


RIG = Rig()
FINGERS = ('index', 'middle', 'ring', 'pinky')
MASS = dict(pelvis=.14, spine_02=.16, spine_03=.20, head=.085, upperarm=.028, lowerarm=.018, hand=.008, thigh=.10, calf=.045, foot=.016)


# ---------------------------------------------------------------- curves

def pchip(x, y, t):
    """A smooth curve through keys that never swings past them, flat where it turns back."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) == 1:
        return np.full(t.shape + y.shape[1:], y[0])
    h = np.diff(x)
    h = h.reshape((-1,) + (1,) * (y.ndim - 1))
    d = np.diff(y, axis=0) / h
    m = np.zeros_like(y)
    if len(x) > 2:
        a, b = h[:-1], h[1:]
        w1, w2 = 2 * b + a, b + 2 * a
        same = d[:-1] * d[1:] > 0
        with np.errstate(divide='ignore', invalid='ignore'):
            m[1:-1] = np.where(same, (w1 + w2) / (w1 / np.where(same, d[:-1], 1) + w2 / np.where(same, d[1:], 1)), 0)
    i = np.clip(np.searchsorted(x, t, 'right') - 1, 0, len(x) - 2)
    H = h[i]
    s = np.clip((t - x[i]) / (x[i + 1] - x[i]), 0, 1).reshape((-1,) + (1,) * (y.ndim - 1))
    return y[i] * (1 + 2 * s) * (1 - s) ** 2 + m[i] * H * s * (1 - s) ** 2 + y[i + 1] * s * s * (3 - 2 * s) - m[i + 1] * H * s * s * (1 - s)


class Foot:
    """Where a foot is. (x, z) is the spot on the floor under the ankle when it stands flat; `yaw`
    turns the toes out; `heel` lifts the heel with the toes left flat; `tip` rolls on over the
    toes; `toe` lifts the toes about the heel; `y` is the whole foot off the floor; `knee` swings
    the knee out."""
    x = z = y = yaw = heel = tip = toe = knee = 0.


class Arm:
    """An arm that hangs. `fwd` swings it forward from straight down, `out` away from the side,
    `spin` turns it so that the elbow points out and the forearm folds across the body; `bend`
    folds the elbow; `wrist` curls the hand to the palm, `side` tips it to the thumb, `palm` turns
    the palm down (90) or up (-90) from facing in. `up`, `front` move the shoulder. `hang` is how
    much of it is left to gravity when the chest leans. `fist` closes the fingers, `thumb` the
    thumb, `point` keeps the first finger straight.

    To touch something set `to` (where the middle of the fist goes), `hold` 0..1 (how much),
    `thumbs` (which way the thumb side points), `fingers` (which way the fingers go) and `elbow`
    (which way the elbow points). All in the world."""
    fwd, out, spin, bend, wrist, side, palm, up, front, hang = 3., 7., 8., 14., 4., 0., 0., 0., 0., .85
    fist, thumb, point = .16, .2, 0.
    to = thumbs = fingers = None
    hold, elbow, stretch = 0., (0., -1., -.35), 1.


class Block:
    x = y = z = pitch = yaw = roll = 0.


class Act:
    """One action. Set the handles to numbers or to curves, then solve()."""

    def __init__(self, seconds, loop=False):
        self.T, self.loop = seconds, loop
        self.frames = round(seconds * FPS) + (0 if loop else 1)     # a loop leaves out the first pose coming round again
        self.t = np.arange(self.frames) / FPS
        self.u = self.t / seconds
        self.hips, self.chest, self.head = Block(), Block(), Block()
        self.l, self.r = Arm(), Arm()
        self.fl, self.fr = Foot(), Foot()
        self.fl.x, self.fr.x = RIG.place('foot_l')[0], RIG.place('foot_r')[0]
        self.fl.z = self.fr.z = RIG.place('foot_l')[2]
        self.weight = self.lean = None                              # -1 all on the right foot, 1 all on the left
        self.marks, self.notes, self.props, self.things = {}, {}, [], []

    # -- curves
    def k(self, *keys, every=None):
        """A curve through (second, value) keys. On a loop it comes round; `every` repeats sooner."""
        if every or self.loop:
            T = every or self.T
            ks = sorted((s % T, v) for s, v in keys)
            x = [s + T * i for i in (-1, 0, 1) for s, _ in ks]
            return pchip(x, [v for _ in range(3) for _, v in ks], self.t % T)
        return pchip([s for s, _ in keys], [v for _, v in keys], self.t)

    def wave(self, size, every=None, at=0., mid=0.):
        """Up and down: at its highest at second `at`."""
        return mid + size * np.cos((self.t - at) / (every or self.T) * 2 * np.pi)

    def late(self, x, s):
        """The same curve, some seconds later: what follows."""
        x = self.full(x)
        if self.loop:
            t = np.arange(-self.frames, 2 * self.frames) / FPS
            return np.interp(self.t - s, t, np.tile(x, 3)) if x.ndim == 1 else np.stack([np.interp(self.t - s, t, np.tile(c, 3)) for c in x.T], -1)
        return np.interp(self.t - s, self.t, x) if x.ndim == 1 else np.stack([np.interp(self.t - s, self.t, c) for c in x.T], -1)

    def loose(self, x, hz=3., damp=.45):
        """Hung on a spring from the curve: comes late, goes past, settles."""
        x = self.full(x)
        w, sub = hz * 2 * np.pi, 8
        dt = 1 / FPS / sub
        p, v = x[0].copy() if x.ndim > 1 else float(x[0]), 0 * x[0]
        out = np.zeros_like(x)
        for turn_ in range(4 if self.loop else 1):
            for i in range(self.frames):
                a, b = x[i - 1] if self.loop or i else x[0], x[i]
                for s in range(sub):
                    g = a + (b - a) * (s + 1) / sub
                    v = v + (w * w * (g - p) - 2 * damp * w * v) * dt
                    p = p + v * dt
                out[i] = p
        return out

    def full(self, x):
        x = np.asarray(x, float)
        return np.broadcast_to(x, (self.frames,) + x.shape) if x.ndim == 0 or x.shape[0] != self.frames else x

    def mark(self, name, second):
        """A moment the game may want to know: a foot landing, a hand touching. More than one is a list."""
        second = round(float(second), 3)
        old = self.marks.get(name)
        self.marks[name] = second if old is None else (old if isinstance(old, list) else [old]) + [second]

    def prop(self, points, colour, normals=None):
        """Something drawn beside the figure in the strips: points, the same for all frames or a set each."""
        self.props.append((np.asarray(points, float), colour, normals))

    # -- bones
    def solve(self):
        R, n = RIG, self.frames
        self.Q, self.P = np.zeros((n, len(R.names), 4)), np.zeros((n, len(R.names), 3))
        f, self.short = self.full, {}
        hx, hy, hz = f(self.hips.x), f(self.hips.y), f(self.hips.z)
        for go in range(5 if self.weight is not None else 1):
            self._trunk(hx, hy, hz)
            hy = hy - self._sink()
            self._trunk(hx, hy, hz)
            for s, foot in zip(SIDES, (self.fl, self.fr)):
                self._leg(s, foot)
            for s, arm in zip(SIDES, (self.l, self.r)):
                self._arm(s, arm)
            if self.weight is not None:                              # put the middle of the weight over the feet
                c = self.middle()
                w = (f(self.weight) + 1) / 2
                fx, fz = (w * f(getattr(self.fl, a)) + (1 - w) * f(getattr(self.fr, a)) for a in 'xz')
                hx = hx + (fx + f(self.hips.x) - c[:, 0]) * .9
                hz = hz + (fz + .045 + f(self.lean if self.lean is not None else 0) + f(self.hips.z) - c[:, 2]) * .9
        return self

    def put(self, bone, q):
        """Turn a bone to face so in the world, and everything on it."""
        i = RIG.at[bone]
        self.Q[:, i] = q
        self._down(i)

    def _down(self, i):
        R = RIG
        for k in range(i + 1, len(R.names)):
            p = R.parent[k]
            if p == i or p in self._moved:
                self.P[:, k] = self.P[:, p] + rot(self.Q[:, p], R.off[k])
                self.Q[:, k] = mul(self.Q[:, p], R.rest[k])
                self._moved.add(k)
        self._moved.clear()

    _moved = set()

    def _trunk(self, x, y, z):
        R, f = RIG, self.full
        self.P[:, 0], self.Q[:, 0] = R.RP[0], R.RQ[0]
        i = R.at['pelvis']
        self.P[:, i] = R.RP[i] + np.stack([x, y, z], -1)
        hips, chest, head = (block(f(b.pitch), f(b.yaw), f(b.roll)) for b in (self.hips, self.chest, self.head))
        for bone, q in (('pelvis', hips), ('spine_01', between(hips, chest, .28)), ('spine_02', between(hips, chest, .62)), ('spine_03', chest),
                        ('neck_01', between(chest, head, .42)), ('head', head)):
            self.put(bone, mul(q, R.RQ[R.at[bone]]))
        self.chest_turn = chest

    def _sink(self):
        """How far the hips have to come down for both legs to reach, smoothly over time."""
        need = np.zeros(self.frames)
        for s, k in zip(SIDES, (self.fl, self.fr)):
            a, hip = self._ankle(s, k)[0], self.P[:, RIG.at[f'thigh_{s}']]
            flat = ((a - hip)[:, ::2] ** 2).sum(-1)
            need = np.maximum(need, hip[:, 1] - a[:, 1] - np.sqrt(np.maximum((sum(RIG.leg) - .008) ** 2 - flat, 1e-4)))
        if self.frames < 5:
            return np.maximum(need, 0)
        pad = np.concatenate([need[-3:], need, need[:3]]) if self.loop else np.pad(need, 3, 'edge')
        top = np.max([np.roll(pad, i) for i in (-1, 0, 1)], 0)       # a little early, a little long, then rounded off
        soft = np.convolve(top, (.25, .5, .25), 'same')[3:-3]
        return np.maximum(np.maximum(soft, need), 0)

    def _ankle(self, s, k):
        """The ankle, and the turns that brought it there."""
        R, f = RIG, self.full
        m = 1 if s == 'l' else -1
        ankle, ball = R.place(f'foot_{s}'), R.place(f'ball_{s}')
        yaw = turn(Y, m * f(k.yaw))
        here = np.stack([f(k.x), f(k.y), f(k.z)], -1)
        ground = ankle * (1, 0, 1)
        a, b = np.broadcast_to(ankle - ground, (self.frames, 3)), np.broadcast_to(ball - ground, (self.frames, 3))
        tip, back = np.array([0, 0, R.toe - ankle[2] - .012]), np.array([0, 0, R.heel - ankle[2] + .012])
        h, t, u = turn(X, f(k.heel)), turn(X, f(k.tip)), turn(X, -f(k.toe))
        a = b + rot(h, a - b)                                       # up on the ball of the foot
        a, b = tip + rot(t, a - tip), tip + rot(t, b - tip)         # and over the toes
        a = back + rot(u, a - back)                                 # or back on the heel
        return here + rot(yaw, a), yaw, h, t, u

    def _leg(self, s, k):
        R, f = RIG, self.full
        m = 1 if s == 'l' else -1
        a, yaw, h, t, u = self._ankle(s, k)
        hip = self.P[:, R.at[f'thigh_{s}']]
        out = turn(Y, m * (f(k.yaw) * .7 + f(k.knee)))
        knee, end, self.short[f'leg_{s}'] = two(hip, a, *R.leg, rot(out, Z), .006)
        d1, d2 = knee - hip, end - knee
        ax = np.cross(d1, d2)
        ax = np.where(np.linalg.norm(ax, axis=-1, keepdims=True) > 1e-6, ax, rot(out, X))
        self.put(f'thigh_{s}', from_axes(-ax, d1))                  # plus x lifts a thigh and folds a knee
        self.put(f'calf_{s}', from_axes(ax, d2))
        self.put(f'foot_{s}', mul(yaw, u, t, h, R.RQ[R.at[f'foot_{s}']]))
        self.put(f'ball_{s}', mul(yaw, u, t, R.RQ[R.at[f'ball_{s}']]))

    def _arm(self, s, k):
        R, f = RIG, self.full
        m = 1 if s == 'l' else -1
        chest = self.chest_turn
        self.put(f'clavicle_{s}', mul(chest, turn(Z, m * f(k.up)), turn(Y, -m * f(k.front)), R.RQ[R.at[f'clavicle_{s}']]))
        # left to hang: turned with the chest, but only partly tipped with it
        flat = unit(np.concatenate([chest[:, :1], 0 * chest[:, :1], chest[:, 2:3], 0 * chest[:, :1]], -1))
        base = between(chest, flat, f(k.hang))
        q = mul(base, turn(X, -f(k.fwd)), turn(Z, m * f(k.out)))
        d = rot(q, -Y)
        ax = rot(mul(turn(d, m * -f(k.spin)), q), -X)
        e = rot(turn(ax, f(k.bend)), d)
        i = R.at[f'upperarm_{s}']
        shoulder = self.P[:, i].copy()
        elbow = shoulder + d * R.arm[0]
        wrist = elbow + e * R.arm[1]
        fore = from_axes(ax, e)
        hand0 = mul(inv(R.RQ[R.at[f'lowerarm_{s}']]), R.RQ[R.at[f'hand_{s}']])
        # the palm faces in when the arm hangs: the rest pose already has it so
        hand = mul(fore, turn(Y, m * f(k.palm)), hand0, turn(Z, m * f(k.side)), turn(X, f(k.wrist)))
        w = f(k.hold)
        if k.to is not None and w.max() > 0:
            grip = R.at[f'grip_{s}']
            want = hand
            if k.thumbs is not None:
                ty = unit(np.broadcast_to(np.asarray(k.thumbs, float), (self.frames, 3)))
                tz = np.broadcast_to(np.asarray(k.fingers if k.fingers is not None else (0, 0, 1), float), (self.frames, 3))
                want = mul(from_axes(np.cross(ty, tz), ty), inv(R.rest[grip]))
            at = f3(k.to, self.frames) - rot(want, R.off[grip])
            at = wrist + (at - wrist) * w[:, None]
            hand = between(hand, want, w)
            # the shoulder goes with it
            pull = np.clip((np.linalg.norm(at - shoulder, axis=-1) - sum(R.arm) * .80) / .12, 0, 1) * w * f(k.stretch)
            q = self.Q[:, R.at[f'clavicle_{s}']]
            root = self.P[:, R.at[f'clavicle_{s}']]
            a, b = unit(shoulder - root), unit(at - root)
            q = mul(turn(np.cross(a, b) + 1e-9 * Y, np.degrees(np.arccos(np.clip((a * b).sum(-1), -1, 1))).clip(0, 26) * pull), q)
            self.put(f'clavicle_{s}', q)
            shoulder = self.P[:, i].copy()
            pole = np.broadcast_to(np.asarray(k.elbow, float) * (m if np.ndim(k.elbow) == 1 and False else 1, 1, 1), (self.frames, 3))
            free = unit(elbow - (shoulder + wrist) / 2)
            pole = unit(free * (1 - w[:, None]) + unit(pole) * w[:, None])
            elbow, wrist, self.short[f'arm_{s}'] = two(shoulder, at, *R.arm, pole, .012)
            d1, d2 = elbow - shoulder, wrist - elbow
            c = np.cross(d1, d2)
            ax = np.where(np.linalg.norm(c, axis=-1, keepdims=True) > 1e-5, c, ax)
            d, fore = d1, from_axes(ax, d2)
        self.put(f'upperarm_{s}', from_axes(ax, d))
        # a forearm turns along its length with the hand: it takes most of the twist
        tw = twist_of(mul(inv(mul(fore, hand0)), hand), rot(inv(hand0), Y))
        tw = np.where(tw[:, :1] < 0, -tw, tw)
        a = 2 * np.degrees(np.arctan2((tw[:, 1:] * rot(inv(hand0), Y)).sum(-1), tw[:, 0]))
        a = np.degrees(np.unwrap(np.radians(a)))                    # past half a turn it goes on, it does not flip
        a = a - 360 * np.round(a.mean() / 360)
        self.twist = getattr(self, 'twist', {})
        self.twist[s] = a
        self.put(f'lowerarm_{s}', mul(fore, turn(Y, a * .6)))
        self.put(f'hand_{s}', hand)
        fist, point, thumb = f(k.fist), f(k.point), f(k.thumb)
        for j, name in enumerate(FINGERS):
            c = fist * (1 - point if name == 'index' else 1) * (1 + (j - 1.5) * .10 * (1 - fist))
            for part, deg in zip(('01', '02', '03'), (62, 80, 55)):
                b = R.at[f'{name}_{part}_{s}']
                self.put(R.names[b], mul(self.Q[:, R.parent[b]], R.rest[b], turn(X, deg * c)))
        for part, deg in zip(('01', '02', '03'), (26, 40, 40)):
            b = R.at[f'thumb_{part}_{s}']
            self.put(R.names[b], mul(self.Q[:, R.parent[b]], R.rest[b], turn(X, deg * thumb)))

    def middle(self):
        """The middle of the body's weight, a frame each."""
        R, c, m = RIG, 0, 0
        kids = dict(upperarm='lowerarm', lowerarm='hand', thigh='calf', calf='foot', foot='ball')
        for b, w in MASS.items():
            for s in ('_l', '_r') if b in ('upperarm', 'lowerarm', 'hand', 'thigh', 'calf', 'foot') else ('',):
                i = R.at[b + s]
                p = self.P[:, i]
                if b in kids:
                    p = (p * .55 + self.P[:, R.at[kids[b] + s]] * .45)
                elif b == 'head':
                    p = p + rot(self.Q[:, i], (0, .12, .02))
                c, m = c + p * w, m + w
        return c / m

    def at(self, bone):
        return self.P[:, RIG.at[bone]]

    def turned(self, bone):
        return self.Q[:, RIG.at[bone]]

    def own(self):
        """What Blender keys: every bone turned from its own rest, in its own axes; and how far the hips moved."""
        R = RIG
        up = np.array(R.parent)
        b = np.zeros_like(self.Q)
        b[:, 0] = mul(inv(R.rest[0]), self.Q[:, 0])
        b[:, 1:] = mul(inv(R.rest[1:]), inv(self.Q[:, up[1:]]), self.Q[:, 1:])
        b *= np.sign(b[:1, :, :1] + 1e-12)
        for i in range(1, len(b)):
            b[i] *= np.where((b[i] * b[i - 1]).sum(-1, keepdims=True) < 0, -1, 1)
        p = R.at['pelvis']
        return b, rot(inv(R.rest[p]), rot(inv(R.RQ[0]), self.P[:, p] - R.RP[p]))


    def carry(self):
        """Where a carried thing is, for the game: measured from the hands that have it, so that it
        stays in them whatever else the body is doing. A row a frame: across, up, ahead of the point
        between the grips, and how much of it is the right hand's (1 only the right, 0.5 both)."""
        out = {}
        if self.things:
            R, L = self.at('grip_r'), self.at('grip_l')
            base, turned = self.things[0]
            base = f3(base, self.frames)
            if 'layer' not in self.notes or len(self.things) == 1:
                d = np.linalg.norm(L - (base + (.052, 0, -.02)), axis=-1)
                s = np.clip((.12 - d) / .10, 0, 1)
                w = 1 - .5 * s * s * (3 - 2 * s)
                if self.notes.get('layer'):
                    w[:] = .5 if np.linalg.norm(R - base, axis=-1).max() < .4 else 0.
                if self.notes.get('both'):                          # a handle for each hand, from first to last
                    w[:] = .5
                off = base - (R * w[:, None] + L * (1 - w[:, None]))
                out['thing'] = [[round(float(v), 3) for v in (*o, x)] for o, x in zip(off, w)]
            if turned is not None:                                   # tipped to its side, in degrees, right side down
                up = rot(turned, Y)
                fl = self.turned('spine_03')
                side = rot(fl, X) * (1, 0, 1)
                out['tilt'] = [round(float(v), 1) for v in np.degrees(np.arctan2(-(up * unit(side)).sum(-1), up[:, 1]))]
            when = self.marks.get('touch', self.marks.get('release', self.marks.get('beep')))
            if self.notes.get('both'):
                out['at'] = self.notes['hand']
            elif when is not None:
                out['at'] = [round(float(v), 3) for v in base[round(when * FPS)]]
        elif 'hand' in self.notes:
            out['at'] = self.notes['hand']
        return out


def f3(v, n):
    v = np.asarray(v, float)
    return np.broadcast_to(v, (n, 3)) if v.ndim == 1 else v


def two(a, to, l1, l2, pole, soft):
    """Two bones from a to a place, the joint between them pushed towards the pole. Near full
    stretch it gives out gently instead of snapping straight. Returns the joint, the end, and how
    far short of the place the end stops."""
    d = to - a
    far = np.linalg.norm(d, axis=-1, keepdims=True)
    u = d / np.maximum(far, 1e-9)
    edge = (l1 + l2) - soft
    L = np.where(far > edge, edge + soft * .98 * (1 - np.exp(-(far - edge) / soft)), far)
    L = np.maximum(L, abs(l1 - l2) + .02)
    pole = np.broadcast_to(np.asarray(pole, float), d.shape)
    p = unit(pole - (pole * u).sum(-1, keepdims=True) * u)
    c = np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1)
    return a + u * l1 * c + p * l1 * np.sqrt(1 - c * c), a + u * L, (far - L)[..., 0]
