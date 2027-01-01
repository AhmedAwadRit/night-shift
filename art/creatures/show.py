"""Look at a creature in seconds, without Blender or Godot.

    python art/creatures/show.py moth out.jpg sides            from every side, twice as fine as play
    python art/creatures/show.py moth out.jpg floor [pose]     in the wet floor, as in play, and in black
    python art/creatures/show.py moth out.jpg close head       one part at title-screen size and more
    python art/creatures/show.py moth out.jpg sheet            its texture
    python art/creatures/show.py moth out.jpg looks wait 0     all of its kind, side by side
    python art/creatures/show.py moth out.jpg strip walk [every] [counter+front]
                                                                an action, one picture every so many frames,
                                                                in the floor (counter in out east west, or a
                                                                heading like -63) or upright (front, back,
                                                                its left, three quarters, behind)

The creature's own file says how it is built (build), painted (paint) and moved (ACTIONS)."""
import hashlib
import importlib
import pathlib
import pickle
import sys
import tempfile
import time

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
import json  # noqa: E402

import look  # noqa: E402


def ready(name, rays=42, say=True, which=1):
    """The creature built, packed, painted and bound to its bones. Remembered until its file changes.
    which: the first of its kind, or another look."""
    t = time.time()
    c = importlib.import_module({'signal': 'mast'}.get(name, name))
    here = pathlib.Path(__file__).resolve().parent
    key = f'{which}-' + hashlib.md5(b''.join((here / f'{f}.py').read_bytes() for f in ('flesh', 'coat', c.__name__)) + str(rays).encode()).hexdigest()[:12]
    kept = pathlib.Path(tempfile.gettempdir()) / 'nightshift-creatures' / f'{name}-{key}.pkl'
    if kept.exists():
        m, w, about = pickle.loads(kept.read_bytes())
    else:
        fl = c.build()
        fl.pack()
        coat = c.paint(fl, rays, which)
        off = json.loads(getattr(c, 'NOTES', {}).get('hidden', '[]'))              # parts the game shows only at times
        keep = np.repeat([p not in off for p in fl.piece], [len(f) - 2 for f in fl.f])
        coat.m = {k: v[keep] if len(v) == len(keep) and k != 'v' else v for k, v in coat.m.items()}
        m, w = dict(coat.m, sheets=coat.sheets([k for k, _ in c.SLOTS], [t for _, t in c.SLOTS])), fl.w
        about = f'{fl.tris} triangles, {len(fl.patches)} patches, {len(c.RIG.names)} bones, sheet {fl.size[0]}x{fl.size[1]} {fl.used:.0%} full'
        kept.parent.mkdir(exist_ok=True)
        for old in kept.parent.glob(f'{name}-{which}-*.pkl'):
            old.unlink(missing_ok=True)
        kept.write_bytes(pickle.dumps((m, w, about)))
    c.RIG.bind(m, w)
    if say:
        print(f'{name}: {about}, {time.time() - t:.0f}s')
    return c, m


CLOSE = {'head': ((0, -.12, 1.5), .62), 'chest': ((0, 0, 1.15), .9), 'wing': ((.5, .2, 1.0), 1.1), 'tail': ((0, .1, .6), .8), 'feet': ((0, 0, .25), .6), 'all': ((0, 0, .95), 2.1)}


def close(m, at, span, direction, k, scale=384):
    """A window on one part. scale: pixels a unit."""
    d = np.asarray(direction, float) / np.linalg.norm(direction)
    r = np.cross((0, 0, 1), d)
    r /= np.linalg.norm(r)
    u = np.cross(d, r)
    x, y, h = np.asarray(at) @ r * scale, -(np.asarray(at) @ u) * scale, span * scale / 2
    return look.upright(look.shoot(m, d, scale, box=(x - h, y - h, x + h, y + h)))


FLOOR = {'counter': -45, 'in': 0, 'out': 180, 'east': 90, 'west': -90}   # at the counter the rules turn everybody to -0.78


def main(name, out, what='sides', *a):
    c, m = ready(name)
    n = f'{name}, {len(m["t"])} triangles'
    if what == 'sides':
        rows = [look.around(m, 'front|back|its left|three quarters|behind', 1, 192), look.around(m, 'under|top', 1, 192)]
    elif what == 'floor':
        rows = []
        for pose, p in c.STAND.items():
            if a and pose not in a:
                continue
            q = c.RIG.bent(m, p)
            rows += [look.floor(q, k=4, label=pose + ', '), look.floor(q, k=1, black=True, real=False)]
    elif what == 'close':
        at, span = getattr(c, 'CLOSE', CLOSE)[a[0]]
        p = c.STAND.get(a[1], {}) if len(a) > 1 else {}
        q = c.RIG.bent(m, p)
        rows = [[(t, close(q, at, span, d, 1), 1, False) for t, d in (('front', (.2, -1, .1)), ('three quarters', (.8, -.7, .25)), ('from below', (.5, -.8, -.6)), ('behind', (.5, .9, .2)))]]
    elif what == 'sheet':
        t = m['sheets'][0]['color']
        rows = [[('colour', (look.srgb(np.clip(t[..., :3], 0, 1)) * 255).astype(np.uint8), 1, False)]]
        if m['sheets'][0]['glow'] is not None:
            rows.append([('its own light', (look.srgb(np.clip(m['sheets'][0]['glow'], 0, 1)) * 255).astype(np.uint8), 1, False)])
    elif what == 'looks':
        act = c.ACTIONS[a[0] if a else 'wait']()
        rows = [[], []]
        for k in c.LOOKS:
            q = c.RIG.bent(m if k == 1 else ready(name, which=k)[1], *act.at(int(a[1]) if len(a) > 1 else 0))
            for row, h in zip(rows, (-60, 0)):
                row.append((f'{k}, heading {h}', look.on_floor(look.shoot(q, look.eye(h), 64, turn=h, box=(-66, -136, 66, 40)), 1, 0), 4, True))
    elif what == 'strip':
        act = c.ACTIONS[a[0]]()
        every = int(a[1]) if len(a) > 1 else max(1, round(act.frames / 12))
        views = a[2].split('+') if len(a) > 2 else ['counter', 'front']
        fr = list(range(0, act.frames, every))
        rows = []
        for v in views:
            row = []
            for f in fr:
                q = c.RIG.bent(m, *act.at(f))
                if v in FLOOR or v.lstrip('-').isdigit():
                    h = FLOOR[v] if v in FLOOR else int(v)
                    pic = look.on_floor(look.shoot(q, look.eye(h), 64, turn=h, box=(-62, -132, 62, 36)), 1, 0)
                    row.append((f'{v} {f}', pic, 2, False))
                else:
                    row.append((f'{v} {f}', look.upright(look.shoot(q, look.SIDES[v], 96, box=(-92, -206, 92, 6))), 1, False))
            n_ = max(1, 1500 // (row[0][1].shape[1] * row[0][2] + 8))
            rows += [row[i:i + n_] for i in range(0, len(row), n_)]
        n = f'{name}: {a[0]}, {act.frames} frames, {"loop" if act.loop else "once"}'
    else:
        sys.exit(__doc__)
    look.sheet(out, rows, n)


if __name__ == '__main__':
    main(*sys.argv[1:]) if len(sys.argv) > 2 else sys.exit(__doc__)
