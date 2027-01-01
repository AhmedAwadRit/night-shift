"""Bones, poses, follow-through and actions. Arrays only, so a whole action can be looked at as a
film strip in seconds; build.py writes the same numbers into Blender.

A pose is {bone: turn}. A turn is a quaternion in the creature's own axes as it stands at rest
(X its left, Y back, Z up), made at the bone's joint and carried by its parents. So `nod` is a turn
about X for every bone, whichever way the bone happens to point.

    a = Act(RIG, 3.0, loop=True)
    a.turn('head', nod(4 * a.wave(1)))                 # layer simple curves
    a.reach('arm_l_1', 'arm_l_2', target)              # put a hand or a foot somewhere
    a.loose([ANTENNAE, TAIL], hz=(3, 1.6), damp=.3)    # last: let the soft parts trail behind"""
import math

import numpy as np

from flesh import V, other, unit

FPS = 30


# ---------------------------------------------------------------- turns

def turn(axis, deg):
    a = np.radians(np.asarray(deg, float)) / 2
    return np.concatenate([np.cos(a)[..., None], np.sin(a)[..., None] * unit(axis)], -1)


def nod(d):     # + looks down
    return turn((1, 0, 0), d)


def lean(d):    # + tips towards its right, and lifts a thing that points left
    return turn((0, 1, 0), -np.asarray(d, float))


def twist(d):   # + turns towards its left
    return turn((0, 0, 1), d)


def mul(*q):
    r = np.asarray(q[0], float)
    for b in q[1:]:
        b = np.asarray(b, float)
        w, x, y, z = (r[..., i] for i in range(4))
        W, X, Y, Z = (b[..., i] for i in range(4))
        r = np.stack([w * W - x * X - y * Y - z * Z, w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W], -1)
    return r


def matrix(q):
    w, x, y, z = (np.asarray(q, float)[..., i] for i in range(4))
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1),
                     np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1),
                     np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1)], -2)


def flipped(q):
    """The same turn on the other side of the body."""
    return np.asarray(q, float) * (1, 1, -1, -1)


def between(a, b):
    """The shortest turn that brings direction a to direction b."""
    a, b = np.broadcast_arrays(unit(a), unit(b))
    w = 1 + (a * b).sum(-1, keepdims=True)
    return unit(np.concatenate([np.maximum(w, 1e-6), np.cross(a, b)], -1))


def part_way(q, k):
    """A share of a turn, by the short way round."""
    q = np.asarray(q, float)
    q = np.where(q[..., :1] < 0, -q, q)
    a = np.arccos(np.clip(q[..., 0], -1, 1))
    s = np.sin(a)
    ax = np.where(s[..., None] > 1e-6, q[..., 1:] / np.maximum(s, 1e-6)[..., None], 0)
    b = a * k
    return np.concatenate([np.cos(b)[..., None], np.sin(b)[..., None] * ax], -1)


# ---------------------------------------------------------------- skeleton

class Rig:
    """bones: {name: (parent, joint, end)}. A name ending in _l, or with _l_ in it, is copied to the
    right side."""

    def __init__(self, bones):
        self.names, self.parent, self.head, self.tail = [], [], [], []
        both = [(n, p, V(*h), V(*t)) for n, (p, h, t) in bones.items()]
        both += [(other(n), p and other(p), V(*h) * (-1, 1, 1), V(*t) * (-1, 1, 1)) for n, (p, h, t) in bones.items() if other(n) != n]
        while both:  # parents first, whichever side they are on
            k = next(k for k, b in enumerate(both) if b[1] is None or b[1] in self.names)
            n, p, h, t = both.pop(k)
            self.names.append(n)
            self.parent.append(self.names.index(p) if p else -1)
            self.head.append(h)
            self.tail.append(t)
        self.i = {n: k for k, n in enumerate(self.names)}
        self.head, self.tail = np.array(self.head), np.array(self.tail)
        y = unit(self.tail - self.head)                      # each bone's own axes, as build.py lays them
        z = np.where(np.abs(y[:, 1:2]) < .9, V(0, -1, 0), V(0, 0, 1))
        z = unit(z - y * (y * z).sum(1, keepdims=True))
        self.axes = np.stack([np.cross(y, z), y, z], -1)

    def own_size(self, bone, s):
        """A size along the creature's axes, as the bone's own. Right for bones that stand straight."""
        s = np.asarray(s, float)
        same = np.ptp(s, axis=-1, keepdims=True) < 1e-9                  # the same every way is the same for any bone
        return np.where(same, s, s @ np.abs(self.axes[self.i[bone]]))

    def place(self, pose, shift=None, size=None):
        """How every bone carries things: R (..., bones, 3, 3) and T (..., bones, 3)."""
        shape = np.broadcast_shapes((), *(np.shape(q)[:-1] for d in (pose, shift or {}, size or {}) for q in d.values()))
        R, T = np.zeros((*shape, len(self.names), 3, 3)), np.zeros((*shape, len(self.names), 3))
        for i, n in enumerate(self.names):
            r = matrix(pose[n]) if n in pose else np.eye(3)
            if size and n in size:
                a = self.axes[i]
                r = r @ (a * self.own_size(n, size[n])[..., None, :]) @ a.T
            h = self.head[i]
            t = h - r @ h + (np.asarray(shift[n], float) if shift and n in shift else 0)
            p = self.parent[i]
            if p < 0:
                R[..., i, :, :], T[..., i, :] = r, t
            else:
                R[..., i, :, :], T[..., i, :] = R[..., p, :, :] @ r, (R[..., p, :, :] @ np.broadcast_to(t, (*shape, 3))[..., None])[..., 0] + T[..., p, :]
        return R, T

    def bind(self, m, weights):
        """Remember which bones hold each point."""
        J, W = np.zeros((len(weights), 4), int), np.zeros((len(weights), 4))
        for k, w in enumerate(weights):
            top = sorted(w.items(), key=lambda t: -t[1])[:4]
            s = sum(x for _, x in top)
            for j, (b, x) in enumerate(top):
                J[k, j], W[k, j] = self.i[b], x / s
        m['J'], m['W'] = J, W
        return m

    def bent(self, m, pose, shift=None, size=None):
        """The mesh in a pose, ready for look.shoot()."""
        R, T = self.place(pose, shift, size)
        v = np.einsum('nj,njab,nb->na', m['W'], R[m['J']], m['v']) + np.einsum('nj,nja->na', m['W'], T[m['J']])
        n = np.einsum('nj,njab,nb->na', m['W'], R[m['J']], m['n'])
        return dict(m, v=v, n=unit(n))


def _swing(H, G, f, L, damp, air, loop, laps, sub):
    """One weight on a spring: where it is from its joint, for every frame. H: the joint, G: from the
    joint to where the pose wants the weight. Plain numbers, because that is ten times as fast."""
    F, dt, a2, b2 = len(H), 1 / (FPS * sub), f * f, 2 * damp * f
    (hx, hy, hz), (gx, gy, gz) = H[0], G[0]
    x, y, z, u, v, w = hx + gx, hy + gy, hz + gz, 0., 0., 0.
    out = [None] * F
    for i in list(range(F)) * (laps if loop else 1):
        j = (i + 1) % F if loop else min(i + 1, F - 1)
        (hx, hy, hz), (gx, gy, gz), (kx, ky, kz), (lx, ly, lz) = H[i], G[i], H[j], G[j]
        out[i] = (x - hx, y - hy, z - hz)
        kx, ky, kz, lx, ly, lz = kx - hx, ky - hy, kz - hz, lx - gx, ly - gy, lz - gz
        mx, my, mz = (kx + lx) * FPS * (1 - air), (ky + ly) * FPS * (1 - air), (kz + lz) * FPS * (1 - air)
        for s in range(sub):
            q = s / sub
            u += (a2 * (hx + gx + (kx + lx) * q - x) - b2 * (u - mx)) * dt
            v += (a2 * (hy + gy + (ky + ly) * q - y) - b2 * (v - my)) * dt
            w += (a2 * (hz + gz + (kz + lz) * q - z) - b2 * (w - mz)) * dt
            q += 1 / sub
            px, py, pz = hx + kx * q, hy + ky * q, hz + kz * q
            ax, ay, az = x + u * dt - px, y + v * dt - py, z + w * dt - pz
            r = L / (math.sqrt(ax * ax + ay * ay + az * az) or 1e-9)
            x, y, z = px + ax * r, py + ay * r, pz + az * r
    return np.array(out)


# ---------------------------------------------------------------- actions

class Act:
    """One action. Everything is worked out for every frame at once: a curve is an array."""

    def __init__(self, rig, seconds, loop=False):
        self.rig, self.T, self.loop = rig, seconds, loop
        self.frames = round(seconds * FPS) + (0 if loop else 1)
        self.t = np.arange(self.frames) / FPS
        self.pose, self.shift, self.sizes, self.marks, self.notes = {}, {}, {}, {}, {}

    # ---- curves
    def wave(self, cycles=1, late=0.0):
        """A sine that fits the loop. late: a share of its own cycle."""
        return np.sin(math.tau * (cycles * self.t / self.T - late))

    def keys(self, *points):
        """A line through (second, value) points that never overshoots and stops at every turning
        point. In a loop the ends meet by themselves. Values may be numbers or (x, y, z)."""
        x, y = np.array([p[0] for p in points], float), np.array([p[1] for p in points], float)
        one = y.ndim == 1
        y = y.reshape(len(x), -1)
        if self.loop:
            x, y = np.concatenate([x - self.T, x, x + self.T]), np.vstack([y, y, y])
        h = np.diff(x)[:, None]
        d = np.diff(y, axis=0) / h
        m = np.zeros_like(y)
        same = d[:-1] * d[1:] > 0
        w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
        with np.errstate(divide='ignore', invalid='ignore'):
            m[1:-1] = np.where(same, (w1 + w2) / (w1 / d[:-1] + w2 / d[1:]), 0)
        i = np.clip(np.searchsorted(x, self.t, 'right') - 1, 0, len(x) - 2)
        f = np.clip((self.t - x[i])[:, None] / h[i], 0, 1)
        r = y[i] * (1 + 2 * f) * (1 - f) ** 2 + h[i] * m[i] * f * (1 - f) ** 2 + y[i + 1] * f * f * (3 - 2 * f) + h[i] * m[i + 1] * f * f * (f - 1)
        return r[:, 0] if one else r

    def follow(self, x, hz, damp=.35):
        """What something soft does when it is led by x: comes late, goes past, settles."""
        x = np.asarray(x, float)
        w0 = math.tau * hz
        if self.loop:
            w = np.fft.fftfreq(self.frames, 1 / FPS) * math.tau
            H = w0 ** 2 / (w0 ** 2 - w ** 2 + 2j * damp * w0 * w)
            return np.fft.ifft(np.fft.fft(x, axis=0) * H.reshape(-1, *[1] * (x.ndim - 1)), axis=0).real
        y, v, out, n = x[0] * 1.0, x[0] * 0.0, [], 16
        for i in range(len(x)):
            out.append(y)
            for k in range(n):
                goal = x[i] + (x[min(i + 1, len(x) - 1)] - x[i]) * k / n
                v = v + (w0 ** 2 * (goal - y) - 2 * damp * w0 * v) / (FPS * n)
                y = y + v / (FPS * n)
        return np.array(out)

    # ---- posing
    def turn(self, bone, q):
        q = np.broadcast_to(q, (self.frames, 4))
        self.pose[bone] = mul(q, self.pose[bone]) if bone in self.pose else np.array(q)
        return self

    def both(self, bone, q, late=0):
        """The same on the left and, mirrored, on the right."""
        self.turn(bone, q)
        return self.turn(other(bone), flipped(q if not late else np.roll(q, late, 0)))

    def move(self, bone, xyz):
        self.shift[bone] = self.shift.get(bone, 0) + np.broadcast_to(np.stack(np.broadcast_arrays(*xyz), -1) if isinstance(xyz, tuple) else xyz, (self.frames, 3))
        return self

    def size(self, bone, xyz):
        """Swell or shrink what this bone holds, along X, Y and Z, from its joint. Only for bones
        that carry no others."""
        assert self.rig.i[bone] not in self.rig.parent, f'{bone} carries others'
        self.sizes[bone] = self.sizes.get(bone, 1) * np.broadcast_to(np.stack(np.broadcast_arrays(*xyz), -1) if isinstance(xyz, tuple) else xyz, (self.frames, 3))
        return self

    def put(self, bone, at, ahead, up=(0, 0, 1)):
        """Set a bone down somewhere in space, looking along `ahead`: a fish on its way. At rest it
        lies along its own line with +Z up."""
        i = self.rig.i[bone]
        R, T = self.carried(self.rig.parent[i])
        full = lambda v: np.broadcast_to(np.asarray(v, float), (self.frames, 3))
        def basis(d, u):
            d = unit(d)
            x = unit(np.cross(d, u))
            return np.stack([x, d, np.cross(x, d)], -1)
        want = basis(full(ahead), full(up))
        rest = basis(self.rig.tail[i] - self.rig.head[i], V(0, 0, 1))
        r = np.swapaxes(R, -1, -2) @ want @ rest.T
        w = np.sqrt(np.maximum(0, 1 + r[:, 0, 0] + r[:, 1, 1] + r[:, 2, 2])) / 2
        q = np.stack([w, *(np.copysign(np.sqrt(np.maximum(0, 1 + a * r[:, 0, 0] + b * r[:, 1, 1] + c * r[:, 2, 2])) / 2, s) for (a, b, c), s in
                          (((1, -1, -1), r[:, 2, 1] - r[:, 1, 2]), ((-1, 1, -1), r[:, 0, 2] - r[:, 2, 0]), ((-1, -1, 1), r[:, 1, 0] - r[:, 0, 1])))], -1)
        self.pose[bone] = unit(q)
        self.shift[bone] = (np.swapaxes(R, -1, -2) @ (full(at) - T)[..., None])[..., 0] - self.rig.head[i]
        return self

    def mark(self, name, second):
        self.marks[name] = [round(x, 4) for x in second] if isinstance(second, (list, tuple)) else round(second, 4)
        return self

    # ---- asking where things are
    def carried(self, bone):
        """How this bone carries things, over time: R (frames, 3, 3), T (frames, 3)."""
        i = self.rig.i[bone] if isinstance(bone, str) else bone
        if i < 0:
            return np.tile(np.eye(3), (self.frames, 1, 1)), np.zeros((self.frames, 3))
        n, h = self.rig.names[i], self.rig.head[i]
        R, T = self.carried(self.rig.parent[i])
        r = matrix(self.pose[n]) if n in self.pose else np.tile(np.eye(3), (self.frames, 1, 1))
        t = h - r @ h + self.shift.get(n, 0)
        return R @ r, (R @ t[..., None])[..., 0] + T

    def where(self, bone, point=None):
        """Where a bone's joint is, or any point it carries (given as it is at rest)."""
        R, T = self.carried(bone)
        p = self.rig.head[self.rig.i[bone]] if point is None else V(*point)
        return R @ p + T

    # ---- reaching
    def aim(self, bone, direction, amount=1.0):
        """Point a bone along a direction."""
        i = self.rig.i[bone]
        R, _ = self.carried(self.rig.parent[i])
        rest = self.rig.tail[i] - self.rig.head[i]
        d = np.einsum('fba,fb->fa', R, np.broadcast_to(unit(direction), (self.frames, 3)))
        q = between(rest, d)
        self.pose[bone] = q if np.ndim(amount) == 0 and amount == 1 else part_way(q, np.broadcast_to(amount, self.frames))
        return self

    def reach(self, upper, lower, target, pole=None):
        """Bend two bones so that the end of the second is at the target. The elbow keeps to the side
        it has at rest unless a pole says otherwise."""
        g = self.rig
        a, b = g.i[upper], g.i[lower]
        l1, l2 = np.linalg.norm(g.tail[a] - g.head[a]), np.linalg.norm(g.tail[b] - g.head[b])
        R, T = self.carried(g.parent[a])
        h = R @ g.head[a] + T + (np.einsum('fab,fb->fa', R, self.shift[upper]) if upper in self.shift else 0)
        d = np.broadcast_to(target, (self.frames, 3)) - h
        far = np.linalg.norm(d, axis=-1, keepdims=True)
        u = d / far
        far = np.clip(far, abs(l1 - l2) * 1.01 + 1e-4, (l1 + l2) * .9995)
        if pole is None:
            pole = R @ (g.tail[a] - (g.head[a] + g.tail[b]) / 2)
        w = np.broadcast_to(pole, (self.frames, 3))
        w = unit(w - u * (w * u).sum(-1, keepdims=True))
        x = (far ** 2 + l1 ** 2 - l2 ** 2) / (2 * far)
        knee = u * x + w * np.sqrt(np.maximum(l1 ** 2 - x ** 2, 1e-9))
        self.aim(upper, knee)
        self.aim(lower, u * far - knee)
        return self

    # ---- soft parts
    def loose(self, chains, hz, damp=.3, air=.35, share=1.0, laps=3):
        """Let chains of bones trail behind whatever carries them. Each bone's end is a small weight on
        a spring that pulls it to where the pose wants it. hz: how stiff, one number, or (root, tip).
        air: how much still air holds it back. In a loop it runs round until it repeats itself."""
        g, sub = self.rig, 6
        depth = max(map(len, chains))
        for k in range(depth):
            names = [c[k] for c in chains if len(c) > k]
            idx = [g.i[n] for n in names]
            f = np.array([hz if np.ndim(hz) == 0 else hz[0] + (hz[1] - hz[0]) * k / max(1, len(c) - 1) for c in chains if len(c) > k])[:, None] * math.tau
            rest = g.tail[idx] - g.head[idx]
            L = np.linalg.norm(rest, axis=1, keepdims=True)
            par = [self.carried(g.parent[i]) for i in idx]
            R = np.stack([p[0] for p in par], 1)
            H = np.stack([p[0] @ g.head[i] + p[1] for p, i in zip(par, idx)], 1)
            base = np.stack([self.pose.get(n, np.tile([1., 0, 0, 0], (self.frames, 1))) for n in names], 1)
            goal = np.einsum('fmab,fmb->fma', R, np.einsum('fmab,mb->fma', matrix(base), rest))
            out = np.stack([_swing(H[:, m].tolist(), goal[:, m].tolist(), float(f[m, 0]), float(L[m, 0]), damp, air, self.loop, laps, sub) for m in range(len(names))], 1)
            for m, n in enumerate(names):
                want = np.einsum('fba,fb->fa', R[:, m], unit(out[:, m]))
                now = np.einsum('fab,b->fa', matrix(base[:, m]), rest[m])
                q = between(now, want)
                self.pose[n] = mul(q if share == 1 else part_way(q, share), base[:, m])
        return self

    def settle(self, like, first=6, last=8):
        """For an action that happens once: begin and end in a given pose ({bone: turn}, {bone: move})."""
        a = np.clip(self.t * FPS / first, 0, 1)
        b = np.clip((self.frames - 1 - self.t * FPS) / last, 0, 1)
        k = (a * a * (3 - 2 * a) * b * b * (3 - 2 * b))[:, None]
        pose, shift, *_ = like
        for n in set(self.pose) | set(pose):
            p = np.broadcast_to(pose.get(n, np.array([1., 0, 0, 0])), (self.frames, 4))
            q = self.pose.get(n, p)
            q = np.where((p * q).sum(-1, keepdims=True) < 0, -q, q)
            self.pose[n] = unit(p * (1 - k) + q * k)
        for n in set(self.shift) | set(shift):
            p = np.broadcast_to(shift.get(n, np.zeros(3)), (self.frames, 3))
            self.shift[n] = p * (1 - k) + self.shift.get(n, p) * k
        return self

    # ---- looking at it
    def at(self, f):
        f = int(f) % self.frames if self.loop else min(int(f), self.frames - 1)
        return tuple({n: q[f] for n, q in d.items()} for d in (self.pose, self.shift, self.sizes))

    def tidy(self):
        """No turn may jump to its opposite sign between two frames."""
        for n, q in self.pose.items():
            flip = np.cumprod(np.where((q[1:] * q[:-1]).sum(-1) < 0, -1, 1))
            q[1:] *= flip[:, None]
        return self

    def seam(self):
        """In a loop: the biggest step from the last frame to the first, against the biggest step
        anywhere else, in units at the bones' ends. About 1 or less is a clean loop."""
        R, T = self.rig.place(self.pose, self.shift, self.sizes)
        e = np.einsum('fbij,bj->fbi', R, self.rig.tail) + T
        d = np.linalg.norm(np.diff(np.concatenate([e, e[:1]]), axis=0), axis=-1).max(-1)
        return float(d[-1] / d[:-1].max())
