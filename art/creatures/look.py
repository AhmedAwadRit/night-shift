"""Draws a creature the way the game will, at the game's own pixel size, in about a second and
without Blender or Godot. Whole pixels, no smoothing, nearest texel: what is a mess here is a mess
in play. It is a sketch of the light, not the light; the last word is Godot's.

The view that decides is `floor`: the play camera reflected, so from 35 degrees below, then
turned upside down."""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'lib'))
ROOT = pathlib.Path(__file__).resolve().parents[2]

HEADINGS = {'at the counter': -45, 'facing west': -90, 'walking in': 0, 'leaving': 180, 'to the door': 135, 'facing east': 90}
_x = np.arange(256) / 255
LIN = np.where(_x <= .04045, _x / 12.92, ((_x + .055) / 1.055) ** 2.4)


def srgb(v):
    v = np.clip(v, 0, 1)
    return np.where(v <= .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055)


def lin(c):
    c = c.lstrip('#')
    return np.array([LIN[int(c[i:i + 2], 16)] for i in (0, 2, 4)])


# A rough shop: bright above, a good part of it handed back by the floor, two tubes.
SHOP = dict(up=lin('#eafff4') * .52, down=lin('#a9cdbb') * .50, lamps=(((-1.5, -1.9, 2.6), lin('#eafff4') * 3.6), ((2.2, 1.9, 2.6), lin('#d6f3de') * 2.6)))


# What Godot does with somebody seen from under the floor (lamps.gd _truth, house.gdshaderinc light()):
# one light from in front of the shop, a little of what bounces, and a faint sheen on everything that
# faces the shopfront. That sheen is why dark things go grey down there: turn their normals away.
MIRROR = dict(front=np.array([-.35, -1.0, .55]) / math.sqrt(.35 ** 2 + 1 + .55 ** 2), color=lin('#e4fff0') * .85, fill=lin('#d3e6dc') * .20)


def raster(xy, z, t, W, H):
    """Every (pixel, triangle) that meet: flat pixel number, triangle number, corner weights, depth."""
    a, b, c = xy[t[:, 0]], xy[t[:, 1]], xy[t[:, 2]]
    lo, hi = np.minimum(np.minimum(a, b), c), np.maximum(np.maximum(a, b), c)
    x0, y0 = np.maximum(np.ceil(lo - .5), 0).astype(int).T
    x1, y1 = np.minimum(np.floor(hi - .5), (W - 1, H - 1)).astype(int).T
    w, h = x1 - x0 + 1, y1 - y0 + 1
    area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    ok = np.nonzero((w > 0) & (h > 0) & (np.abs(area) > 1e-9))[0]
    n = w[ok] * h[ok]
    i = np.repeat(ok, n)
    k = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
    px, py = x0[i] + k % w[i], y0[i] + k // w[i]
    qx, qy = px + .5, py + .5
    A, B, C = a[i], b[i], c[i]
    u = ((B[:, 0] - qx) * (C[:, 1] - qy) - (B[:, 1] - qy) * (C[:, 0] - qx)) / area[i]
    v = ((C[:, 0] - qx) * (A[:, 1] - qy) - (C[:, 1] - qy) * (A[:, 0] - qx)) / area[i]
    s = 1 - u - v
    m = (u >= -1e-7) & (v >= -1e-7) & (s >= -1e-7)
    i, bc = i[m], np.stack([u[m], v[m], s[m]], 1)
    return py[m] * W + px[m], i, bc, (z[t[i]] * bc).sum(1)


def nearest(pix, depth, size):
    """The fragment in front at each pixel, or -1."""
    o = np.argsort(depth, kind='stable')
    win = np.full(size, -1)
    win[pix[o]] = o
    return win


def eye(heading, below=True, yaw=28, pitch=35):
    """Where the play camera is, seen from somebody with this heading."""
    a, p = math.radians(yaw - heading), math.radians(-pitch if below else pitch)
    return np.array([math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p)])


def shoot(m, direction, scale=64, black=False, light=None, box=None, turn=0.0, power=1.0):
    """m: dict(v n t uv mat) plus sheets=[(colour, glow or None, kind)]. Returns see-through RGBA.
    turn: heading, so the light stays with the room while the creature turns."""
    v, n, t = m['v'], m['n'], m['t']
    d = np.asarray(direction, float) / np.linalg.norm(direction)
    light = light or (MIRROR if d[2] < -.4 else SHOP)
    right = np.cross((0, 0, 1), d)
    right = right / np.linalg.norm(right) if np.linalg.norm(right) > 1e-6 else np.array([1., 0, 0])
    up = np.cross(d, right)
    X, Y, Z = v @ right * scale, -(v @ up) * scale, v @ d
    if box is None:
        used = np.unique(t)
        box = X[used].min() - 2, Y[used].min() - 2, X[used].max() + 2, Y[used].max() + 2
    x0, y0 = math.floor(box[0]), math.floor(box[1])
    W, H = math.ceil(box[2]) - x0, math.ceil(box[3]) - y0
    pix, ti, bc, z = raster(np.stack([X - x0, Y - y0], 1), Z, t, W, H)
    out = np.zeros((H * W, 4))
    if black:
        out[np.unique(pix), 3] = 1
        return (out.reshape(H, W, 4) * 255).astype(np.uint8)
    mat = m['mat'][ti]
    uv = (m['uv'][ti] * bc[..., None]).sum(1)
    face = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]) @ d > 0
    col, glow, kind = np.zeros((len(pix), 4)), np.zeros((len(pix), 3)), np.zeros(len(pix), int)
    keep = np.ones(len(pix), bool)
    level = max(0, int(round(math.log2(128 / scale)))) if scale < 128 else 0
    for i, sh in enumerate(m['sheets']):
        q = mat == i
        if not q.any():
            continue
        small = sh.setdefault('small', {})
        for what, to in (('color', col), ('glow', glow)):
            if sh.get(what) is None:
                continue
            for l in range(level + 1):  # the engine shrinks the sheet by averaging, then picks the nearest
                if (what, l) not in small:
                    tex = small[what, l - 1] if l else sh[what]
                    hh, ww = tex.shape[0] // 2, tex.shape[1] // 2
                    small[what, l] = tex[:hh * 2, :ww * 2].reshape(hh, 2, ww, 2, -1).mean((1, 3)) if l else tex
            tex = small[what, level]
            hh, ww = tex.shape[:2]
            r = tex[np.clip((uv[q, 1] / 2 ** level).astype(int), 0, hh - 1), np.clip((uv[q, 0] / 2 ** level).astype(int), 0, ww - 1)]
            to[q] = r[:, :to.shape[1]]
        kind[q] = {'': 0, 'wet': 1, 'glass': 2}[sh.get('kind', '')]
        if not sh.get('two', True):
            keep[q] &= face[ti[q]]
        if sh.get('kind', '') != 'glass':
            keep[q] &= col[q, 3] > .5
    N = (n[t[ti]] * bc[..., None]).sum(1)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    N[~face[ti]] *= -1
    P = (v[t[ti]] * bc[..., None]).sum(1)
    a = math.radians(turn)
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    Nw, Pw, dw = N @ R.T, P @ R.T, R @ d
    if 'front' in light:
        h = light['front'] + dw
        h = np.maximum(Nw @ (h / np.linalg.norm(h)), 0)
        s = np.where(kind > 0, .75, .06)
        L = light['fill'] + np.clip(Nw @ light['front'] * .86 + .14, 0, 1)[:, None] * light['color']
        sheen = (h ** (8 + s * 90) * s * 1.257)[:, None] * light['color']
        light = dict(lamps=())
    else:
        k = (Nw[:, 2:] * .5 + .5)
        L, sheen = light['down'] * (1 - k) + light['up'] * k, 0
    spec = np.zeros(len(pix))
    for at, c in light['lamps']:
        q = np.asarray(at) - Pw
        r2 = (q ** 2).sum(1)
        q = q / np.sqrt(r2)[:, None]
        L = L + (np.maximum((Nw * q).sum(1), 0) / (1 + r2))[:, None] * c
        h = q + dw
        h /= np.linalg.norm(h, axis=1, keepdims=True) + 1e-9
        spec += np.maximum((Nw * h).sum(1), 0) ** 36 / (1 + r2) * 1.6
    rgb = col[:, :3] * L * power + glow + (np.where(kind > 0, spec, 0)[:, None] + sheen) * power
    solid = np.nonzero(keep & (kind < 2))[0]
    win = nearest(pix[solid], z[solid], W * H)
    got = win >= 0
    out[got, :3], out[got, 3] = rgb[solid][win[got]], 1
    deep = np.full(W * H, -1e9)
    deep[got] = z[solid][win[got]]
    thin = np.nonzero(keep & (kind == 2) & (z > deep[pix]))[0]
    if len(thin):
        o = thin[np.lexsort((z[thin], pix[thin]))]
        first = np.concatenate([[0], np.nonzero(np.diff(pix[o]))[0] + 1])
        rank = np.arange(len(o)) - np.repeat(first, np.diff(np.concatenate([first, [len(o)]])))
        for r in range(int(rank.max()) + 1):
            j = o[rank == r]
            p, al = pix[j], col[j, 3:]
            out[p, :3] = out[p, :3] * (1 - al) * (out[p, 3:] > 0) + rgb[j] * np.where(out[p, 3:] > 0, al, 1)
            out[p, 3] = out[p, 3] + (1 - out[p, 3]) * al[:, 0]
    out[:, :3] = srgb(out[:, :3])
    return (out.reshape(H, W, 4) * 255 + .5).astype(np.uint8)


# ---------------------------------------------------------------- laying pictures out

TILE = np.array([(0x2c, 0x3c, 0x3a), (0x1f, 0x4b, 0x49)], float)


def tiles(w, h, seed=0, k=1.0):
    """Two quiet tile values with a darker joint: what play puts behind a reflection."""
    y, x = np.mgrid[0:h, 0:w] / k
    u, v = (x * .88 - y * .75) / 56 + seed * .37, (x * .47 + y * 1.4) / 56 + seed * .21
    a = TILE[((np.floor(u) + np.floor(v)) % 2).astype(int)]
    j = (np.abs(u - np.round(u)) < .018) | (np.abs(v - np.round(v)) < .018)
    a[j] *= .74
    return a


def on_floor(rgba, wet=1.0, seed=0, k=1.0, plain=False):
    """Put a see-through picture on the floor, upside down. wet 0..1: how strong the mirror is."""
    a = rgba[::-1].astype(float)
    g = np.full((*a.shape[:2], 3), (0x1f, 0x4b, 0x49), float) if plain else tiles(a.shape[1], a.shape[0], seed, k)
    m = a[..., 3:] / 255 * (.38 + .6 * wet)
    return np.clip(g * (1 - m) + a[..., :3] * m, 0, 255).astype(np.uint8)


def upright(rgba, back=(0x1f, 0x3a, 0x3a)):
    a = rgba.astype(float)
    m = a[..., 3:] / 255
    return np.clip(np.array(back) * (1 - m) + a[..., :3] * m, 0, 255).astype(np.uint8)


def sheet(path, rows, note='', limit=1600):
    """rows: lists of (label, picture, enlarge, also at real size)."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(14)
    done = []
    for r in rows:
        cells = []
        for label, a, k, real in r:
            im = Image.fromarray(a)
            big = im.resize((im.width * k, im.height * k), Image.NEAREST) if k > 1 else im
            cells.append((label, big, im if real and k > 1 else None))
        done.append(cells)
    wide = lambda c: max(c[1].width + (c[2].width + 5 if c[2] else 0), 8 * len(c[0]) + 6) + 8
    W = max([sum(map(wide, r)) for r in done] + [8 * len(note) + 12])
    H = sum(max(c[1].height for c in r) + 22 for r in done) + 24
    s = Image.new('RGB', (W, H), '#0b1418')
    d = ImageDraw.Draw(s)
    d.text((6, 3), note, fill='#f3ebd5', font=font)
    y = 24
    for r in done:
        x = 0
        for label, big, one in r:
            d.text((x + 3, y + 1), label, fill='#ffb84a', font=font)
            s.paste(big, (x, y + 19))
            if one:
                s.paste(one, (x + big.width + 5, y + 19))
            x += wide((label, big, one))
        y += max(c[1].height for c in r) + 22
    if s.width > limit:
        s = s.resize((limit, round(s.height * limit / s.width)), Image.LANCZOS)
    p = pathlib.Path(path) if pathlib.Path(path).is_absolute() else ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    s.save(p, quality=92)
    print('LOOK', path, s.size)


def floor(m, headings=('at the counter', 'walking in', 'leaving', 'facing east'), k=4, scale=64, black=False, wet=1.0, real=True, below=True, label='', power=1.0):
    """One row for sheet(): the creature in the floor, from the play camera, at each heading."""
    row = []
    for i, h in enumerate(headings):
        g = HEADINGS[h] if isinstance(h, str) else h
        a = shoot(m, eye(g, below), scale, black, turn=g, power=power)
        pic = on_floor(a, wet, i, scale / 64, plain=black) if below else upright(a)
        row.append((f'{label}{h}', pic, k, real))
    return row


SIDES = {'front': (0, -1, .06), 'back': (0, 1, .06), 'its left': (1, 0, .06), 'its right': (-1, 0, .06), 'three quarters': (.62, -.8, .3), 'behind': (.62, .8, .3), 'top': (0, -.3, 1), 'under': (.3, -.7, -.7)}


def around(m, sides='front|back|its left|three quarters|behind', k=2, scale=128, black=False, box=None, power=1.0):
    return [(s, upright(shoot(m, SIDES[s], scale, black, box=box, power=power)), k, False) for s in (sides.split('|') if '|' in sides else [sides])]
