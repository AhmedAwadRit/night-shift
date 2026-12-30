"""Eyes and mouths: small sheets of drawings, one cell showing at a time. The same layout for everybody.

    eyes  = faces.eyes(skin, brow, iris)       # Pix, 4 x 3 cells of 24 x 12, brows included
    mouth = faces.mouth(skin, lip)             # Pix, 4 x 2 cells of 16 x 8

To change an expression the game moves the picture by whole cells: uv offset = (column / 4, row / 3)
for the eyes and (column / 4, row / 2) for the mouth. The model is made showing cell 0.

At play a texture pixel is half a screen pixel, so anything that tells one mood from another
moves by two."""
import pathlib
import sys

sys.path.append(str(pathlib.Path(__file__).resolve().parents[1] / 'lib'))
from pix import Pix  # noqa: E402

EYES = ['open', 'half', 'shut', 'wide', 'left', 'right', 'up', 'down', 'sad', 'cross', 'happy', 'tired']
MOUTHS = ['shut', 'small_smile', 'smile', 'frown', 'talk_a', 'talk_b', 'o', 'wobble']
EYE_CELL, EYE_GRID = (24, 12), (4, 3)
MOUTH_CELL, MOUTH_GRID = (16, 8), (4, 2)

# One eye, twelve columns from the nose outwards. Rows: lash line, last open row, where the iris
# looks (out, down), and the brow's height at seven columns from the nose outwards.
LOOK = {
    'open':  (4, 7, 0, 0, (2, 1, 1, 1, 1, 1, 2)),
    'half':  (6, 7, 0, 1, (3, 2, 2, 2, 2, 3, 3)),
    'wide':  (3, 8, 0, 0, (0, 0, 0, 0, 0, 0, 1)),
    'left':  (4, 7, 2, 0, (2, 1, 1, 1, 1, 1, 2)),
    'right': (4, 7, -2, 0, (2, 1, 1, 1, 1, 1, 2)),
    'up':    (3, 7, 0, -1, (1, 0, 0, 0, 0, 0, 1)),
    'down':  (6, 8, 0, 1, (3, 2, 2, 2, 2, 2, 3)),
    'sad':   (5, 8, 0, 0, (0, 0, 1, 2, 3, 3, 4)),
    'cross': (5, 7, 0, 0, (4, 3, 3, 2, 1, 1, 1)),
    'tired': (5, 7, 0, 0, (1, 1, 2, 2, 3, 3, 4)),
}


def eyes(skin, brow, iris=('#2a1c18', '#5a3a26'), white='#e9e4d4', lash='#33201a', big=0, thick=2):
    """skin: five colours, dark to light. big: rounder eyes, by a row and a column."""
    w, h = EYE_CELL
    p = Pix(w * EYE_GRID[0], h * EYE_GRID[1])
    for i, name in enumerate(EYES):
        ox, oy = i % EYE_GRID[0] * w, i // EYE_GRID[0] * h
        for side in (1, -1):                          # 1 is the figure's left eye, on our right
            put = lambda c, r, col: 0 <= r < h and 0 <= c < 12 and p.px(ox + (12 + c if side > 0 else 11 - c), oy + r, col)
            if name in ('shut', 'happy'):
                a, b = (6, 7) if name == 'shut' else (7, 6)
                for c in range(4, 9):
                    put(c, b, lash)
                put(3, a, lash), put(9, a, lash)
                for c in range(4, 9):
                    put(c, b - 1 if name == 'shut' else b + 1, skin[2])
                if name == 'happy':
                    put(4, 8, skin[1]), put(8, 8, skin[1])
                rows = (3, 2, 2, 2, 3, 3, 4) if name == 'shut' else (2, 1, 1, 1, 1, 1, 2)
            else:
                top, low, dx, dy, rows = LOOK[name]
                low += big
                if side < 0:
                    dx = -dx
                for r in range(4, top):               # a lid coming down
                    for c in range(3, 9):
                        put(c, r, skin[2] if r < top - 1 else skin[1])
                for r in range(top + 1, low + 1):
                    for c in range(3 if r < low or low - top < 3 else 4, 9 + big):
                        put(c, r, white)
                put(3, top + 1, skin[1])
                cy = (top + 1 + low) / 2 + dy
                for r in range(top + 1, low + 1):
                    for c in range(4 + dx + (dx < 0), 7 + dx + (dx < 0) + big):
                        if abs(r - cy) <= 1.6 and 3 <= c <= 8 + big:
                            put(c, r, iris[0] if r - cy < .6 else iris[1])
                r = max(top + 1, int(cy - 1))
                if low - top >= 2:
                    put(5 + dx + (dx < 0) + big, r, '#fff6e0')
                for c in range(3, 9 + big):
                    put(c, top, lash)
                put(9 + big, top + 1, lash)
                for c in range(4, 8 + big):
                    put(c, low + 1, skin[1])
            for k, r in enumerate(rows):
                c = 2 + k
                put(c, r, brow)
                if thick > 1 and k < 5:
                    put(c, r + 1, brow)
    return p


def mouth(skin, lip='#a85a48', inside='#4a1a1a', teeth='#e6dcc6', line='#5c2a22'):
    w, h = MOUTH_CELL
    p = Pix(w * MOUTH_GRID[0], h * MOUTH_GRID[1])
    A = {
        'shut': ['', '', '', '', '.....llllll.....', '......pppp......', '......ssss......'],
        'small_smile': ['', '', '...l........l...', '...ll......ll...', '....llllllll....', '......pppp......', ''],
        'smile': ['', '..l..........l..', '..ll........ll..', '...lttttttttl...', '....liiiiiil....', '.....lppppl.....', '......ssss......'],
        'frown': ['', '', '', '.....llllll.....', '....llppppll....', '...ll......ll...', '...l..ssss..l...'],
        'talk_a': ['', '', '.....llllll.....', '....liiiiiil....', '....liippiil....', '.....pppppp.....', '......ssss......'],
        'talk_b': ['', '......llll......', '....llttttll....', '....liiiiiil....', '....liiiiiil....', '....liippiil....', '.....pppppp.....', '......ssss......'],
        'o': ['', '......llll......', '.....liiiil.....', '.....liiiil.....', '.....liiiil.....', '......pppp......', '......ssss......'],
        'wobble': ['', '', '......ll....l...', '....lllllll.ll..'.replace('.ll..', 'll...'), '...ll....llll...', '...l..pppp......', '......ssss......'],
    }
    key = {'l': line, 'p': lip, 'i': inside, 't': teeth, 's': skin[1]}
    for i, name in enumerate(MOUTHS):
        p.art(i % MOUTH_GRID[0] * w, i // MOUTH_GRID[0] * h, A[name], key)
    return p


MOODS = {'calm': ('open', 'shut'), 'tired': ('tired', 'shut'), 'worried': ('sad', 'wobble'), 'pleased': ('happy', 'smile'), 'upset': ('cross', 'frown'), 'surprised': ('wide', 'o'), 'kind': ('open', 'small_smile')}


def wear(src, out, eyes='open', mouth='shut'):
    """A copy of a finished .glb with another face on, for looking at. The game does the same thing by
    sliding the picture: (column / 4, row / 3) for the eyes, (column / 4, row / 2) for the mouth."""
    import json
    import struct
    import numpy as np
    b = bytearray(pathlib.Path(src).read_bytes())
    n = struct.unpack('<I', b[12:16])[0]
    j, at, done = json.loads(bytes(b[20:20 + n])), 28 + n, set()
    for m in j['meshes']:
        for p in m['primitives']:
            name = j['materials'][p['material']]['name']
            for key, cell, cells, (c, r) in (('eyes_cut', eyes, EYES, EYE_GRID), ('mouth_cut', mouth, MOUTHS, MOUTH_GRID)):
                k = p['attributes']['TEXCOORD_0']
                if name.startswith(key) and k not in done:
                    done.add(k)
                    a = j['accessors'][k]
                    v = j['bufferViews'][a['bufferView']]
                    o = at + v.get('byteOffset', 0) + a.get('byteOffset', 0)
                    uv = np.frombuffer(b, '<f4', a['count'] * 2, o).reshape(-1, 2) + np.array([cells.index(cell) % c / c, cells.index(cell) // c / r], '<f4')
                    b[o:o + uv.nbytes] = uv.astype('<f4').tobytes()
    pathlib.Path(out).write_bytes(bytes(b))


if __name__ == '__main__':
    src, out = sys.argv[1:3]
    for name in sys.argv[3:] or MOODS:
        wear(src, f'{out}_{name}.glb', *MOODS[name])
