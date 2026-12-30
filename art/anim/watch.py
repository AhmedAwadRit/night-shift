"""The puppet at work, drawn from numbers: what res://dev/anim_dump.gd wrote, at the size and from the
place the game shows it. No turn at the graphics card needed.

    python tools/native/gd.py headless res://dev/anim_dump.gd --dump --scene shelf --who base --out DIR/{scene}.json
    python art/anim/watch.py DIR/shelf.json out.jpg [from=0 to=9 each=1 zoom=3 across=12 view=game half=46x70 who=0]
    python art/anim/watch.py DIR/crowd.json out.jpg who=all      a row for everybody in it, one under the other

view is game, side, front, or yaw,down in degrees. The bodies are the plain one, left limbs blue and
right ones orange; goods are boxes; the counter and the rack are where the shop has them."""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw

import kit as K
import strip as S

R = K.RIG
THIN = slice(None, None, 4)                                   # points enough for a figure a hundred pixels tall
COLOURS = dict(mop=(224, 200, 150), sandwich=(226, 190, 90), water=(110, 170, 220), crate=(150, 110, 70))


def box(low, high, colour, step=.011):
    """The skin of a box as points."""
    low, high = np.asarray(low, float), np.asarray(high, float)
    P, N = [], []
    for ax in range(3):
        a, b = [i for i in range(3) if i != ax]
        u, v = np.meshgrid(np.arange(low[a], high[a] + step, step), np.arange(low[b], high[b] + step, step))
        for end, s in ((low[ax], -1), (high[ax], 1)):
            p = np.zeros((u.size, 3))
            p[:, a], p[:, b], p[:, ax] = u.ravel(), v.ravel(), end
            n = np.zeros(3)
            n[ax] = s
            P.append(p), N.append(np.broadcast_to(n, p.shape))
    P, N = np.concatenate(P), np.concatenate(N)
    return P, N, np.broadcast_to(np.asarray(colour, float), P.shape)


def shop():
    parts = [box((1.045, 0, 1.0), (1.91, 1.005, 6.0), (92, 120, 106), .013), box((1.2, 1.005, 1.25), (1.62, 1.16, 1.62), (110, 116, 126))]
    for y in (.02, .235, .665):
        parts.append(box((5.1, y - .02, 2.5), (6.9, y, 2.92), (120, 134, 126), .013))
        parts.append(box((5.1, y - .02, 2.08), (6.9, y, 2.5), (104, 118, 110), .013))
    return [np.concatenate(x) for x in zip(*parts)]


def person(f):
    n = len(R.names)
    Q, P = np.zeros((1, n, 4)), np.zeros((1, n, 3))
    for i, b in enumerate(R.names):
        v = f['bones'].get(b)
        if v:
            Q[0, i], P[0, i] = v[:4], v[4:]
    v, nn = R.skin(Q, P)
    face, w = S.FACE[THIN], S.BARY[THIN]
    return (v[0][R.fa[face]] * w[..., None]).sum(1), K.unit((nn[0][R.fa[face]] * w[..., None]).sum(1)), S.COLOUR[THIN]


def thing(t):
    p, n, c = box(t['low'], np.add(t['low'], t['size']), COLOURS.get(t['id'].split('/')[-1], (190, 90, 96)))
    if t['id'].endswith('mop'):                               # a pole and a head, not the box round them
        top = t['size'][1]
        a = np.linspace(0, top, 260)
        ring = np.linspace(0, 2 * np.pi, 7)[:-1]
        p = np.concatenate([np.stack([.013 * np.cos(r) + 0 * a, a, .013 * np.sin(r) + 0 * a], 1) for r in ring] + [box((-.15, 0, -.08), (.15, .05, .08), (0, 0, 0))[0]])
        n = np.broadcast_to(S.LIGHT, p.shape)
        c = np.broadcast_to(np.asarray(COLOURS['mop'], float), p.shape)
    M = np.stack([t['x'], t['y'], t['z']], 1)
    return p @ M.T + t['at'], K.unit(n @ M.T), c


def main(src, out, **o):
    data = json.load(open(src, encoding='utf-8'))
    view = o.get('view', 'game')
    cam = S.camera(tuple(float(v) for v in view.split(',')) if ',' in view else view)
    rx, up, eye = cam
    px, zoom, across = 64, int(o.get('zoom', 3)), int(o.get('across', 12))
    hw, hh = (int(v) for v in o.get('half', '46x70').split('x'))
    frames = [f for f in data['frames'] if float(o.get('from', 0)) <= f['t'] <= float(o.get('to', 1e9))][::int(o.get('each', 1))]
    room = shop()
    pics = []
    crowd = o.get('who') == 'all'
    if crowd:
        across = len(frames)
    for i, f in [(i, f) for i in range(len(frames[0]['folk'])) for f in frames] if crowd else [(None, f) for f in frames]:
        who = f['folk'][i] if crowd else [b for b in f['folk'] if b['subject']][0] if 'who' not in o else f['folk'][int(o['who'])]
        c = np.array((who['at'][0], .62, who['at'][1]))
        origin = (hw - round(float(c @ rx) * px), hh + round(float(c @ up) * px))
        im = Image.new('RGB', (2 * hw, 2 * hh), S.BACK)
        d = ImageDraw.Draw(im)
        for g in np.arange(-4, 5) * .5:                       # half-tile lines: a planted foot stays on its spot
            gx, gz = np.round(c[0] * 2) / 2 + g, np.round(c[2] * 2) / 2 + g
            for a, b in (((gx, 0, c[2] - 3), (gx, 0, c[2] + 3)), ((c[0] - 3, 0, gz), (c[0] + 3, 0, gz))):
                a, b = np.array(a), np.array(b)
                d.line([(origin[0] + p @ rx * px, origin[1] - p @ up * px) for p in (a, b)], fill=(40, 43, 58))
        near = np.abs((room[0] - c) @ rx * px) < hw + 4
        parts = [[v[near] for v in room]] + [person(b) for b in ([who] if crowd else f['folk'])] + [thing(t) for t in f['things']]
        P, N, C = (np.concatenate(x) for x in zip(*parts))
        s = S.splat(P, N, C, cam, px, im.size, origin)
        im.paste(Image.fromarray(s[..., :3]), (0, 0), Image.fromarray(s[..., 3]))
        im = im.resize((im.width * zoom, im.height * zoom), Image.NEAREST)
        ImageDraw.Draw(im).text((4, 2), f"{f['t']:.2f} {who['id'] if crowd else ''}", fill=(170, 170, 190), font=S.font(12))
        pics.append(im)
    w, h = pics[0].size
    sheet = Image.new('RGB', (min(across, len(pics)) * (w + 3), -(-len(pics) // across) * (h + 3)), (0, 0, 0))
    for i, im in enumerate(pics):
        sheet.paste(im, (i % across * (w + 3), i // across * (h + 3)))
    sheet.save(out, quality=88)
    print(out, sheet.size, len(pics), 'poses;', ', '.join(data['log']))


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if '=' not in x]
    main(*a, **dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x))
