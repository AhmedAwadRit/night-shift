"""Film strips: what an action looks like, and whether it is honest.

    python art/anim/strip.py walk idle ...      every named action (or all of them) as a picture
    python art/anim/strip.py walk out=D:/dir at=game steps=15

Each picture has the poses from the side, from the front and from the game's camera, with the path
of the hands, the feet and the head drawn in; then the same poses at the size the game shows them.
The flesh is the plain body, splatted as points, so a picture takes a second. Left limbs are blue,
right ones orange."""
import importlib
import pathlib
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
import kit as K  # noqa: E402

R = K.RIG
GAME = 28, 35                                                # the game's camera: round to the right, and down
LIGHT = K.unit((.35, .85, .5))
AROUND = [(y, x) for y in (-1, 0, 1) for x in (-1, 0, 1) if (y, x) != (0, 0)]
SKIN, SHIRT, TROUSER, HAIR = (232, 176, 140), (196, 200, 190), (74, 80, 104), (70, 48, 44)
BLUE, ORANGE, DARK = (78, 158, 214), (240, 140, 60), (44, 40, 60)
BACK, FLOOR, INK = (24, 24, 34), (58, 62, 78), (240, 232, 210)


def _surface(n=70000, seed=3):
    """Points spread evenly over the skin, each knowing its triangle, and a colour for each."""
    rng = np.random.default_rng(seed)
    a, b, c = (R.v[R.fa[:, i]] for i in range(3))
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    f = np.sort(rng.choice(len(R.fa), n, p=area / area.sum()))
    r1, r2 = np.sqrt(rng.random(n)), rng.random(n)
    w = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1)
    top = np.array(R.names)[R.jo[np.arange(len(R.v)), R.we.argmax(1)]][R.fa[f, 0]]
    at = (R.v[R.fa[f]] * w[..., None]).sum(1)
    col = np.zeros((n, 3))
    for i, name in enumerate(top):
        side = BLUE if name.endswith('_l') else ORANGE
        if name.startswith(('upperarm', 'lowerarm', 'thigh', 'calf')):
            col[i] = side
        elif name.startswith(('foot', 'ball')):
            col[i] = np.array(side) * .55
        elif name.startswith(('hand', 'thumb', 'index', 'middle', 'ring', 'pinky')):
            col[i] = np.array(side) * .4 + np.array(SKIN) * .6
        elif name in ('head', 'neck_01'):
            col[i] = SKIN
        elif name in ('pelvis',):
            col[i] = TROUSER
        else:
            col[i] = SHIRT
    head = top == 'head'
    x, y, z = at.T
    col[head & (((y > 1.475) & (z < .075)) | (y > 1.545) | (z < -.045))] = HAIR
    for e in (-1, 1):
        col[head & (z > .05) & (np.hypot((x - e * .042) / .017, (y - 1.445) / .02) < 1)] = DARK
    col[head & (z > .05) & (np.hypot(x / .026, (y - 1.345) / .007) < 1)] = DARK
    return f, w, col


FACE, BARY, COLOUR = _surface()


def flesh(a, i):
    keep = a.__dict__.setdefault('_flesh', {})
    if i in keep:
        return keep[i]
    v, n = R.skin(a.Q[i:i + 1], a.P[i:i + 1])
    p = (v[0][R.fa[FACE]] * BARY[..., None]).sum(1)
    q = (n[0][R.fa[FACE]] * BARY[..., None]).sum(1)
    keep[i] = p, K.unit(q), COLOUR
    return keep[i]


def camera(view):
    """Right, up and towards the eye, for a view: side, front, back, left, top, or the game's own."""
    yaw, down = {'front': (0, 0), 'side': (-90, 0), 'left': (90, 0), 'back': (180, 0), 'top': (0, 89), 'game': GAME, 'three': (-40, 8)}[view] if isinstance(view, str) else view
    q = K.mul(K.turn(K.Y, yaw), K.turn(K.X, -down))
    return K.rot(q, K.X), K.rot(q, K.Y), K.rot(q, K.Z)


def splat(points, normals, colours, cam, px, size, origin, line=True):
    """Points as a picture (with alpha): the nearest wins, lit softly, with an outline."""
    w, h = size
    rx, up, eye = cam
    ix = np.round(points @ rx * px + origin[0]).astype(int)
    iy = np.round(origin[1] - points @ up * px).astype(int)
    d = points @ eye
    ok = (ix >= 0) & (ix < w) & (iy >= 0) & (iy < h)
    if normals is not None:
        lit = .52 + .55 * np.clip(normals @ LIGHT, 0, 1) + .12 * np.clip(normals @ eye, 0, 1)
        colours = np.clip(colours * lit[:, None], 0, 255)
    k = np.flatnonzero(ok)[np.argsort(d[ok], kind='stable')]
    im, z = np.zeros((h, w, 4), np.uint8), np.full((h, w), -9.)
    im[iy[k], ix[k], :3], im[iy[k], ix[k], 3], z[iy[k], ix[k]] = colours[k], 255, d[k]
    for _ in range(2 if px > 90 else 1):                      # pinholes take the colour of what is around them
        near = np.stack([np.roll(z, o, (0, 1)) for o in AROUND])
        best = near.max(0)
        m = (best - z > .03) & ((near > best - .05).sum(0) >= 5)
        j, i = np.nonzero(m)
        g = near[:, j, i].argmax(0)
        o = np.array(AROUND)[g]
        y, x = (j - o[:, 0]) % h, (i - o[:, 1]) % w
        im[j, i], z[j, i] = im[y, x], z[y, x]
    if line:                                                 # a gap in depth is an edge
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            m = (np.roll(z, (dy, dx), (0, 1)) - z > .05) & (im[..., 3] > 0)
            im[m, :3] = im[m, :3] * .45
    return im


def view_strip(a, frames, view, px, gap, tall, trails=True, travel=0., scale=1, label=None):
    """A row of poses. `travel` moves each pose along by how far the walk has come (metres a second)."""
    cam = camera(view)
    rx, up, eye = cam
    width, height = int(gap * len(frames)), tall
    pic = Image.new('RGB', (width, height), BACK)
    draw = ImageDraw.Draw(pic)
    base = height - (.2 if view != 'game' else .58) * px
    if view in ('front', 'side', 'left', 'back'):
        draw.rectangle((0, base, width, height), fill=(38, 40, 54))
        draw.line((0, base, width, base), fill=FLOOR)
    marks = [('hand_l', BLUE), ('hand_r', ORANGE), ('foot_l', BLUE), ('foot_r', ORANGE), ('head', (220, 210, 190))]
    for c, i in enumerate(frames):
        o = (gap * (c + .5), base)
        if view == 'game':                                    # a square metre of floor under the feet
            q = [np.array(p) for p in ((-.5, 0, -.5), (.5, 0, -.5), (.5, 0, .5), (-.5, 0, .5))]
            draw.polygon([(o[0] + p @ rx * px, o[1] - p @ up * px) for p in q], outline=FLOOR, fill=(34, 36, 50))
        p, n, col = flesh(a, i)
        P, N, C = [p], [n], [col]
        for pts, colour, nor in a.props:
            pts = pts[i] if pts.ndim == 3 else pts
            P.append(pts), C.append(np.broadcast_to(np.asarray(colour, float), pts.shape))
            N.append(np.broadcast_to(LIGHT, pts.shape) if nor is None else (nor[i] if nor.ndim == 3 else nor))
        half = int(gap * .95)
        im = splat(np.concatenate(P), np.concatenate(N), np.concatenate(C), cam, px, (2 * half, height), (half, base))
        pic.paste(Image.fromarray(im[..., :3]), (int(o[0]) - half, 0), Image.fromarray(im[..., 3]))
        if trails:
            for bone, colour in marks:
                q = a.at(bone if bone != 'head' else 'crown')
                xy = np.stack([o[0] + q @ rx * px, o[1] - q @ up * px], 1)
                xy = [tuple(t) for t in xy] + ([tuple(xy[0])] if a.loop else [])
                draw.line(xy, fill=tuple(int(t * .8) for t in colour), width=1)
                x, y = xy[i]
                draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill=colour)
    if scale != 1:
        pic = pic.resize((int(width * scale), int(height * scale)), Image.NEAREST)
    return pic


def travelling(a, stride, frames, px=130, view='side', turns=1.0):
    """The same figure further and further along the floor: a planted foot has to stay on its spot."""
    rx, up, eye = camera(view)
    v = stride / a.T
    n = len(frames)
    dist = v * max(frames) / K.FPS
    W, H = int((dist + 1.1) * px), int(1.9 * px)
    pic = Image.new('RGB', (W, H), BACK)
    d = ImageDraw.Draw(pic)
    base = H - 18
    d.rectangle((0, base, W, H), fill=(38, 40, 54))
    for m in np.arange(0, dist + 1.2, .1):
        x = .5 * px + m * px
        d.line((x, base, x, base + (8 if round(m * 10) % 5 == 0 else 4)), fill=(120, 126, 150))
    for c, f in enumerate(frames):
        i = f % a.frames
        p, nn, col = flesh(a, i)
        fade = .45 + .55 * (c + 1) / n
        half, x = int(.8 * px), int((.5 + v * f / K.FPS) * px)
        im = splat(p, nn, col, camera(view), px, (2 * half, H), (half, base))
        A = (im[..., 3] * fade).astype(np.uint8)
        pic.paste(Image.fromarray(im[..., :3]), (x - half, 0), Image.fromarray(A))
    return pic


def font(s):
    try:
        return ImageFont.truetype('C:/Windows/Fonts/consola.ttf', s)
    except OSError:
        return ImageFont.load_default()


def sheet(name, a, out, count=10, frames=None, big=150, views=('side', 'front', 'game')):
    if frames is None:
        n = min(count, a.frames)
        frames = [round(i * (a.frames if a.loop else a.frames - 1) / (n if a.loop else n - 1)) for i in range(n)]
    gap = int(big * .98)
    rows = [view_strip(a, frames, v, big, gap, int(big * (1.86 if v != 'game' else 2.1))) for v in views]
    # the size the game shows, three times as large, and as large as it is
    small = view_strip(a, frames, 'game', 64, 66, 134, trails=False)
    rows.append(small.resize((small.width * 2, small.height * 2), Image.NEAREST))
    W, H = max(r.width for r in rows), sum(r.height for r in rows) + 24
    pic = Image.new('RGB', (W, H), BACK)
    d = ImageDraw.Draw(pic)
    marks = '  '.join(f'{k} {v}' for k, v in a.marks.items())
    d.text((6, 5), f'{name}   {a.T:.2f} s{" loop" if a.loop else ""}   {a.notes or ""}   {marks}', fill=INK, font=font(14))
    y = 24
    for r in rows:
        pic.paste(r, (0, y))
        y += r.height
    for c, i in enumerate(frames):
        d.text((gap * c + 6, 24 + 4), f'{i / K.FPS:.2f}', fill=(150, 150, 170), font=font(12))
    if small.width * 2 + small.width < W:
        pic.paste(small, (small.width * 2 + 8, y - small.height))
    pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
    pic.save(out, quality=90)
    return pic


if __name__ == '__main__':
    names = [x for x in sys.argv[1:] if '=' not in x]
    opt = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x)
    acts = importlib.import_module('acts')
    for n in names or acts.ALL:
        t = time.time()
        a = acts.ALL[n]().solve()
        p = f'{opt.get("out", ".")}/{n}.jpg'
        sheet(n, a, p, int(opt.get('n', 10)))
        print(f'{n}: {p}  {time.time() - t:.1f} s')
