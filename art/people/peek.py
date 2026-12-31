"""A quick look at cut clothes without Blender: a small software renderer. Seconds, not minutes.

    python art/people/peek.py moth out.png                          # artifacts/people/moth.npz from six sides
    python art/people/peek.py moth out.png face=.42@0,-.05,1.42     # and a close-up: size @ middle
    python art/people/peek.py moth out.png pose=walk:.2             # in one of the animator's poses

From Python: peek.sheet(parts, 'out.png'), or peek.view(...) for one picture as an array.
Clay with a dark line where one piece meets the next. The last picture is at play size."""
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SHADES = {'coat': '#8a8a62', 'head': '#d9a47a', 'hand': '#d9a47a', 'chest': '#d9a47a', 'leg': '#d9a47a', 'arm': '#d9a47a', 'hair': '#5a4438', 'fur': '#e0d4b6', 'button': '#efe6cc', 'trousers': '#5d5a56',
          'upper': '#7a5a42', 'sole': '#4a443c', 'shirt': '#cfd6cc', 'apron': '#e4572e', 'ap_pocket': '#b8431f', 'strap': '#b8431f', 'tie': '#b8431f', 'bow': '#b8431f', 'visor': '#e4572e', 'brim': '#e4572e',
          'scarf': '#8a4a44', 'hat': '#77705f', 'eyes_cut': '#2a1c18', 'mouth_cut': '#8a4a3a', 'lining': '#77401d', 'badge': '#fffbe8', 'leaf': '#5fbf52'}


def shade_of(name):
    if name in SHADES:
        return SHADES[name]
    h = sum(ord(c) * (i + 3) for i, c in enumerate(name)) % 97 / 97
    return '#%02x%02x%02x' % tuple(int(120 + 70 * np.sin(2 * np.pi * (h + k / 3))) for k in range(3))


def gather(parts):
    """All parts as one bag of triangles: corner places, corner normals, a colour and a number each."""
    X, N, C, I = [], [], [], []
    for k, p in enumerate(parts):
        F = p.F
        q = F[:, 3] >= 0
        T = np.vstack([F[:, :3], F[q][:, [0, 2, 3]]])
        a, b, c = (p.P[T[:, i]] for i in range(3))
        fn = np.cross(b - a, c - a)
        un = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12)
        if p.nor is not None:
            cn = p.nor[T]
        else:
            # shade smoothly up to the part's own angle
            n = np.zeros((len(p.P), 3))
            for i in range(3):
                np.add.at(n, T[:, i], fn)
            n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
            cn = n[T]
            sharp = (cn * un[:, None]).sum(-1) < np.cos(np.radians(p.angle * .75))
            cn = np.where(sharp[..., None], un[:, None], cn)
        s = shade_of(p.name).lstrip('#')
        X.append(np.stack([a, b, c], 1)), N.append(cn)
        C.append(np.tile([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)], (len(T), 1)))
        I.append(np.full(len(T), k))
    return np.vstack(X), np.vstack(N), np.vstack(C), np.concatenate(I)


def view(bag, yaw=0, pitch=12, middle=(0, 0, .80), size=1.75, wh=(420, 640), line=True, back=(38, 46, 48), light=(-.35, -.55, .85), two=False):
    """yaw: 0 from the front, 90 from the figure's left. size: metres from top to bottom."""
    X, N, C, I = bag
    y, p = np.radians(yaw), np.radians(pitch)
    f = np.array([-np.sin(y) * np.cos(p), np.cos(y) * np.cos(p), -np.sin(p)])          # where the camera looks
    r = np.array([np.cos(y), np.sin(y), 0])
    u = np.cross(r, f)
    w, h = wh
    k = h / size
    q = X - np.asarray(middle, float)
    S = np.stack([q @ r * k + w / 2, h / 2 - q @ u * k, q @ f], -1)
    L = (r * light[0] - f * .55 + u * light[2])
    L = L / np.linalg.norm(L)
    area = (S[:, 1, 0] - S[:, 0, 0]) * (S[:, 2, 1] - S[:, 0, 1]) - (S[:, 1, 1] - S[:, 0, 1]) * (S[:, 2, 0] - S[:, 0, 0])
    seen = (np.abs(area) > 1e-9) if two else area < -1e-9
    lo, hi = S[..., :2].min(1), S[..., :2].max(1)
    seen &= (hi[:, 0] >= 0) & (hi[:, 1] >= 0) & (lo[:, 0] < w) & (lo[:, 1] < h)
    lit = np.clip(N @ L, -.3, 1) * .62 + .40 + .10 * np.clip(N @ -f, 0, 1)
    big = np.ceil((hi - lo).max(1) * 1.5).astype(int)
    at, dep, hue, who = [], [], [], []
    ids, n0 = np.nonzero(seen)[0], 0
    for n1 in (3, 6, 12, 24, 48, 96, 192, 384, 900):         # triangles of about one size at a time, as many dots each
        t = ids[(big[ids] > n0) & (big[ids] <= n1)]
        n0 = n1
        if not len(t):
            continue
        i, j = np.meshgrid(np.arange(n1 + 1), np.arange(n1 + 1), indexing='ij')
        m = i + j <= n1
        B = np.stack([i[m], j[m], n1 - i[m] - j[m]], 1) / n1
        for t in np.array_split(t, max(1, len(t) * len(B) // 2_000_000)):
            q = np.einsum('kc,tcx->tkx', B, S[t])
            x, y_ = np.floor(q[..., 0]).astype(int), np.floor(q[..., 1]).astype(int)
            ok = (x >= 0) & (y_ >= 0) & (x < w) & (y_ < h)
            at.append((y_ * w + x)[ok]), dep.append(q[..., 2][ok])
            hue.append((lit[t] @ B.T)[ok]), who.append(np.broadcast_to(t[:, None], ok.shape)[ok])
    Z, col, num = np.full(h * w, 1e9), np.zeros((h * w, 3)) + np.array(back) / 255, np.full(h * w, -1)
    if at:
        at, dep, hue, who = (np.concatenate(k) for k in (at, dep, hue, who))
        o = np.argsort(-dep, kind='stable')
        at, dep, hue, who = at[o], dep[o], hue[o], who[o]
        Z[at], num[at] = dep, I[who]
        col[at] = C[who] * hue[:, None]
    Z, col, num = Z.reshape(h, w), col.reshape(h, w, 3), num.reshape(h, w)
    if line:
        e = np.zeros((h, w), bool)
        for ax in (0, 1):
            d = (np.roll(num, 1, ax) != num) | (np.abs(np.roll(Z, 1, ax) - Z) > .035)
            e |= d
        e &= num >= 0
        col[e] *= .45
    return (np.clip(col, 0, 1) ** .85 * 255).astype(np.uint8)


def posed(parts, M, action, time=0.0):
    """The same parts in one of the animator's poses."""
    import flesh
    import moves
    G = moves.Moves().at(action, time)
    from copy import copy
    out = []
    for p in parts:
        q = copy(p)
        R = flesh.move(p.P, p.W, M, back=True)
        q.P = flesh.move(R, p.W, G)
        q.nor = None
        out.append(q)
    return out


VIEWS = ((0, 10), (90, 10), (180, 10), (45, 35), (118, 35), (208, 35))


def sheet(parts, out, views=VIEWS, close=(), wh=(400, 640), size=1.75, middle=(0, 0, .80), play=True):
    """views: (yaw, pitch). close: (yaw, pitch, size, middle)."""
    from PIL import Image
    bag = gather(parts)
    ims = [view(bag, y, p, middle, size, wh) for y, p in views] + [view(bag, y, p, m, s, wh) for y, p, s, m in close]
    n = min(6, len(ims))
    rows = [np.hstack(ims[i:i + n] + [np.zeros_like(ims[0])] * (n - len(ims[i:i + n]))) for i in range(0, len(ims), n)]
    A = np.vstack(rows)
    if play:
        tiny = np.hstack([view(bag, y, 35, middle, 128 / 64, (76, 128), line=False) for y in (28, 73, 118, 163, 208, 253, 298, 343)])
        tiny = tiny.repeat(2, 0).repeat(2, 1)
        pad = np.zeros((tiny.shape[0], A.shape[1], 3), np.uint8) + np.array([38, 46, 48], np.uint8)
        pad[:, :min(tiny.shape[1], A.shape[1])] = tiny[:, :A.shape[1]]
        A = np.vstack([A, pad])
    Image.fromarray(A).save(out)
    return A


def load(who):
    """The parts of artifacts/people/<who>.npz and the stance they hang in."""
    import flesh
    import sew
    d = np.load(ROOT / f'artifacts/people/{who}.npz')
    out = []
    for i, n in enumerate(d['names']):
        p = sew.Part(str(n), d[f'{i}_P'], d[f'{i}_F'], d[f'{i}_W'], d[f'{i}_uv'], str(d['mats'][i]), float(d['angles'][i]))
        p.nor = d[f'{i}_nor'] if f'{i}_nor' in d else None
        out.append(p)
    return out, flesh.stance(flesh.EASY)


if __name__ == '__main__':
    sys.path[:0] = [str(HERE), str(ROOT / 'art/lib')]
    who, out = sys.argv[1:3]
    parts, M = load(who)
    close, views = [], VIEWS
    for a in sys.argv[3:]:
        k, v = a.split('=')
        if k == 'pose':
            n, t = (v.split(':') + ['0'])[:2]
            parts = posed(parts, M, n, float(t))
        elif k == 'views':
            views = [tuple(float(i) for i in q.split(',')) for q in v.split(';')]
        else:
            s, m = v.split('@')
            m = [float(i) for i in m.split(',')]
            yaw, pitch = (m[3], m[4]) if len(m) > 3 else (25, 12)
            close.append((yaw, pitch, float(s), m[:3]))
    sheet(parts, out, views, close)
