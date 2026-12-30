"""A second's look at a shape, without Blender. For working out form; the real pictures
still come from house.review() and Godot.

    import quick as Q
    Q.sheet('out.jpg', [Q.part(v, f, '#b5b1a2')], [('front', 'front', (0, 0, .8), 1.7), ...])

A part is a dict: v (n,3), f (m,3 or 4, -1 for no fourth corner), and a colour, or uv
(one per corner, m x 4 x 2) with tex (h, w, 3 or 4 bytes)."""
import math

import numpy as np

DIRS = {'front': (0, -1, .06), 'back': (0, 1, .06), 'left': (-1, 0, .06), 'right': (1, 0, .06), 'three': (.62, -.8, .25), 'three_l': (-.62, -.8, .25),
        'rear': (-.62, .8, .3), 'rear_r': (.62, .8, .3), 'top': (0, -.35, 1), 'under': (.3, -.8, -.5), 'face': (.3, -1, .1)}


def cam(turn=0.0, pitch=35, yaw=28):
    """The game's camera, with the figure turned by `turn` degrees."""
    y, p = math.radians(yaw - turn), math.radians(pitch)
    return (math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float) / 255
    return np.asarray(c, float)


def part(v, f, color='#b5b1a2', uv=None, tex=None, smooth=48, two=False, nor=None):
    f = np.asarray(f, int)
    if f.ndim == 2 and f.shape[1] == 3:
        f = np.hstack([f, -np.ones((len(f), 1), int)])
    return dict(v=np.asarray(v, float), f=f, color=color, uv=uv, tex=tex, smooth=smooth, two=two, nor=nor)


def tris(f):
    """Triangles, the face each came from, and which corner of it each corner is."""
    q = f[:, 3] >= 0
    i = np.arange(len(f))
    t = np.vstack([f[:, [0, 1, 2]], f[q][:, [0, 2, 3]]])
    src = np.concatenate([i, i[q]])
    cor = np.vstack([np.tile([0, 1, 2], (len(f), 1)), np.tile([0, 2, 3], (q.sum(), 1))])
    # edges that are real: ab, bc, ca. The middle of a quad is not.
    real = np.vstack([np.stack([np.ones(len(f), bool), np.ones(len(f), bool), ~q], 1), np.tile([False, True, True], (q.sum(), 1))])
    return t, src, cor, real


def normals(v, f, angle):
    """One normal per triangle corner, smooth up to an angle."""
    t, src, cor, real = tris(f)
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    fn = np.zeros((len(f), 3))
    np.add.at(fn, src, n)
    un = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12)
    if angle <= 0:
        return un[src][:, None].repeat(3, 1)
    c = math.cos(math.radians(angle))
    # corners grouped by vertex
    keep = f.ravel() >= 0
    vi, fi = f.ravel()[keep], np.repeat(np.arange(len(f)), 4)[keep]
    o = np.argsort(vi, kind='stable')
    vi, fi = vi[o], fi[o]
    start = np.searchsorted(vi, np.arange(len(v) + 1))
    m = int((start[1:] - start[:-1]).max())
    tab = np.full((len(v), m), -1)
    pos = np.arange(len(vi)) - start[vi]
    tab[vi, pos] = fi
    around = tab[t]                                   # tri, corner, m
    ok = around >= 0
    nn = un[around]
    dot = np.einsum('tcmk,tk->tcm', nn, un[src])
    w = ok & (dot > c)
    out = np.einsum('tcmk,tcm->tck', fn[around], w)
    return out / (np.linalg.norm(out, axis=2, keepdims=True) + 1e-12)


def raster(P, W, H):
    """P: triangles in pixels (x, y down, depth towards the eye). Returns triangle id, barycentrics, depth."""
    A = P[:, 0, :2]
    e1, e2 = P[:, 1, :2] - A, P[:, 2, :2] - A
    det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    x0, y0 = np.maximum(np.floor(P[:, :, 0].min(1)), 0).astype(int), np.maximum(np.floor(P[:, :, 1].min(1)), 0).astype(int)
    x1, y1 = np.minimum(np.ceil(P[:, :, 0].max(1)), W).astype(int), np.minimum(np.ceil(P[:, :, 1].max(1)), H).astype(int)
    w, h = x1 - x0, y1 - y0
    good = (np.abs(det) > 1e-12) & (w > 0) & (h > 0)
    inv = np.where(good, 1 / np.where(good, det, 1), 0)
    big = np.maximum(w, h)
    K, Z, I, Q = [], [], [], []
    lo = 0
    for hi in (3, 6, 12, 24, 48, 96, 192, 4096):
        g = np.nonzero(good & (big > lo) & (big <= hi))[0]
        lo = hi
        if not len(g):
            continue
        for part in np.array_split(g, min(len(g), int(len(g) * hi * hi / 3e6) + 1)):
            m = int(big[part].max())
            dy, dx = np.mgrid[0:m, 0:m]
            X, Y = x0[part][:, None] + dx.ravel(), y0[part][:, None] + dy.ravel()
            px, py = X + .5 - A[part, 0][:, None], Y + .5 - A[part, 1][:, None]
            b1 = (px * e2[part, 1][:, None] - py * e2[part, 0][:, None]) * inv[part][:, None]
            b2 = (e1[part, 0][:, None] * py - e1[part, 1][:, None] * px) * inv[part][:, None]
            ok = (b1 >= -1e-9) & (b2 >= -1e-9) & (b1 + b2 <= 1 + 1e-9) & (X < W) & (Y < H)
            i, j = np.nonzero(ok)
            t = part[i]
            q = np.stack([1 - b1[i, j] - b2[i, j], b1[i, j], b2[i, j]], 1)
            K.append(Y[i, j] * W + X[i, j])
            Z.append((q * P[t, :, 2]).sum(1))
            I.append(t)
            Q.append(q)
    z, tid, bar = np.full(W * H, -1e18), np.full(W * H, -1), np.zeros((W * H, 3))
    if K:
        K, Z, I, Q = (np.concatenate(v) for v in (K, Z, I, Q))
        o = np.argsort(Z, kind='stable')
        K, Z, I, Q = K[o], Z[o], I[o], Q[o]
        z[K], tid[K], bar[K] = Z, I, Q      # nearest is written last
    return tid.reshape(H, W), bar.reshape(H, W, 3), z.reshape(H, W)


KEY = (np.array([-.45, -.55, .72]), rgb('#e8f5ea'), .78)
FILL = (np.array([.8, -.45, .2]), rgb('#8fa8c0'), .30)
RIM = (np.array([.25, .85, .5]), rgb('#ffc97a'), .30)


def view(parts, d, at, span, px, ss=2, wire=False, bg='#1f4b49', lights=(KEY, FILL, RIM), amb=.34, cavity=1.0, aim=None):
    d = np.asarray(DIRS[d] if isinstance(d, str) else d, float)
    d = d / np.linalg.norm(d)
    r = np.cross([0, 0, 1.0], d)
    r = r / np.linalg.norm(r) if np.linalg.norm(r) > 1e-6 else np.array([1.0, 0, 0])
    u = np.cross(d, r)
    N = px * ss
    at = np.asarray(at, float)
    T, Nn, col, src_part, uvs, wires = [], [], [], [], [], []
    for pi, p in enumerate(parts):
        t, src, cor, real = tris(p['f'])
        nn = normals(p['v'], p['f'], p['smooth']) if p.get('nor') is None else p['nor'][t]
        P = p['v'][t]
        g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) @ d
        front = g > 0
        keep = np.ones(len(t), bool) if p['two'] else front
        nn = np.where((~front)[:, None, None], -nn, nn)
        T.append(P[keep])
        Nn.append(nn[keep])
        c = p['color']
        c = np.tile(rgb(c), (len(p['f']), 1)) if isinstance(c, str) or np.ndim(c) == 1 else np.asarray(c, float)
        col.append((c[p['v'].shape[0] * 0 + t] if len(c) == len(p['v']) and len(c) != len(p['f']) else c[src][:, None].repeat(3, 1))[keep])
        src_part.append(np.full(keep.sum(), pi))
        uvs.append(np.asarray(p['uv'], float)[src[:, None], cor][keep] if p['uv'] is not None else np.zeros((keep.sum(), 3, 2)))
        wires.append(real[keep])
    T, Nn, col, src_part, uvs, wires = (np.concatenate(q) for q in (T, Nn, col, src_part, uvs, wires))
    rel = T - at
    S = np.stack([(rel @ r) / span * N + N / 2, N / 2 - (rel @ u) / span * N, rel @ d], -1)
    # see-through texels: draw, drop what is clear, draw again
    drop = np.zeros(len(T), bool)
    tid, bar, z = raster(S, N, N)
    cut = [i for i, p in enumerate(parts) if p['tex'] is not None and p['tex'].shape[2] == 4 and (p['tex'][..., 3] < 128).any()]
    solid = None
    if cut:
        solid = np.isin(src_part, cut)
        t2, b2, z2 = raster(S[~solid], N, N)
        back = np.nonzero(~solid)[0]
    img = np.tile(rgb(bg), (N, N, 1))
    hit = tid >= 0

    def tex_of(tt, bb):
        c = np.einsum('nk,nkj->nj', bb, col[tt])
        a = np.ones(len(tt))
        w = np.einsum('nk,nkj->nj', bb, uvs[tt])
        for i, p in enumerate(parts):
            if p['tex'] is not None:
                m = src_part[tt] == i
                th, tw = p['tex'].shape[:2]
                x = np.clip((w[m, 0] % 1.0) * tw, 0, tw - 1).astype(int)
                y = np.clip((1 - (w[m, 1] % 1.0)) * th, 0, th - 1).astype(int)
                q = p['tex'][y, x]
                c[m] = q[:, :3] / 255
                if p['tex'].shape[2] == 4:
                    a[m] = q[:, 3] / 255
        return c, a
    tt, bb = tid[hit], bar[hit]
    c, a = tex_of(tt, bb)
    if solid is not None:
        # where the front texel is clear, take the solid layer behind it
        clear = np.zeros((N, N), bool)
        clear[hit] = a < .5
        t3 = np.where(clear, np.where(t2 >= 0, back[np.maximum(t2, 0)], -1), tid)
        b3 = np.where(clear[..., None], b2, bar)
        z = np.where(clear, z2, z)
        tid, bar, hit = t3, b3, t3 >= 0
        tt, bb = tid[hit], bar[hit]
        c, a = tex_of(tt, bb)
    n = np.einsum('nk,nkj->nj', bb, Nn[tt])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    L = np.full((len(n), 3), amb) * (0.75 + .25 * n[:, 2:3])
    for ld, lc, ls in lights:
        ld = ld / np.linalg.norm(ld)
        L += ls * np.clip(n @ ld, 0, None)[:, None] * lc
    out = (c ** 2.2) * L * 1.18
    if cavity:
        from scipy.ndimage import gaussian_filter
        zz = np.where(hit, z, z[hit].min() if hit.any() else 0)
        ao = np.zeros((N, N))
        for rad, k in ((.012, 26), (.035, 9)):
            s = max(.8, rad / span * N)
            w = gaussian_filter(hit.astype(float), s)
            blur = gaussian_filter(np.where(hit, zz, 0), s) / np.maximum(w, 1e-6)
            ao += np.clip((blur - zz) * k, -.25, .6)
        out *= np.clip(1 - cavity * ao[hit], .35, 1.2)[:, None]
    img[hit] = np.clip(out, 0, 1) ** (1 / 2.2)
    if wire:
        q = S[tt]
        area = np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0]))
        line = np.zeros(len(tt), bool)
        for e, (i, j, k) in enumerate(((0, 1, 2), (1, 2, 0), (2, 0, 1))):
            ln = np.hypot(q[:, i, 0] - q[:, j, 0], q[:, i, 1] - q[:, j, 1])
            line |= wires[tt][:, e] & (bb[:, k] * area / np.maximum(ln, 1e-6) < .5 * ss)
        w = img[hit]
        w[line] = w[line] * .25
        img[hit] = w
    if ss > 1:
        img = img.reshape(px, ss, px, ss, 3).mean((1, 3))
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


def sheet(out, parts, views, px=400, wire=False, cols=4, width=1600, **kw):
    """views: (label, direction, centre, height in units[, 'game']). 'game' draws at 64 pixels a unit."""
    from PIL import Image, ImageDraw, ImageFont
    cells = []
    for v in views:
        name, d, at, span = v[:4]
        if len(v) > 4 and v[4] == 'game':
            n = max(16, math.ceil(span * 64))
            im = Image.fromarray(view(parts, d, at, n / 64, n, ss=1, cavity=.6, **kw))
            k = max(1, px // n)
            im = im.resize((n * k, n * k), Image.NEAREST)
        else:
            im = Image.fromarray(view(parts, d, at, span, px, wire=wire or 'wire' in name, **kw))
        cells.append((name, im))
    rows = [cells[i:i + cols] for i in range(0, len(cells), cols)]
    W = max(sum(c.width + 4 for _, c in q) for q in rows)
    Hh = sum(max(c.height for _, c in q) + 18 for q in rows)
    s = Image.new('RGB', (W, Hh), '#0b1418')
    g, f, y = ImageDraw.Draw(s), ImageFont.load_default(13), 0
    for q in rows:
        x = 0
        for n, im in q:
            s.paste(im, (x, y + 18))
            g.text((x + 3, y + 1), n, fill='#ffb84a', font=f)
            x += im.width + 4
        y += max(c.height for _, c in q) + 18
    if s.width > width:
        s = s.resize((width, round(s.height * width / s.width)), Image.LANCZOS)
    s.save(out, quality=88)
    return out
