"""Eyes and mouths: small sheets of drawings, one cell showing at a time. The same layout for everybody.

    eyes  = faces.eyes(skin, brow, iris)       # Pix, 4 x 3 cells of 24 x 12, brows included
    mouth = faces.mouth(skin, lip)             # Pix, 4 x 2 cells of 16 x 8

To change an expression the game moves the picture by whole cells: uv offset = (column / 4, row / 3)
for the eyes and (column / 4, row / 2) for the mouth. The model is made showing cell 0.

At play the picture is drawn at half its size, and every two by two pixels become one. So whatever has
to be read there sits on even rows and columns and is two thick: a line of brow, a row of nothing, and
two dark pixels by two for each eye. A mood moves the brow by a whole pixel. Single pixels are for
the title screen."""
import pathlib
import sys

sys.path.append(str(pathlib.Path(__file__).resolve().parents[1] / 'lib'))
from pix import Pix  # noqa: E402

EYES = ['open', 'half', 'shut', 'wide', 'left', 'right', 'up', 'down', 'sad', 'cross', 'happy', 'tired']
MOUTHS = ['shut', 'small_smile', 'smile', 'frown', 'talk_a', 'talk_b', 'o', 'wobble']
EYE_CELL, EYE_GRID = (24, 12), (4, 3)
MOUTH_CELL, MOUTH_GRID = (16, 8), (4, 2)

# One eye, twelve columns from the nose outwards. Rows: lash line, last open row, where the iris
# looks (out, down), and the brow's upper edge at eight columns from the third outwards.
LOOK = {
    'open':  (6, 9, 0, 0, (2, 2, 2, 2, 2, 2, 2, 3)),
    'half':  (7, 9, 0, 0, (3, 3, 3, 3, 3, 3, 3, 4)),
    'wide':  (5, 10, 0, 0, (0, 0, 0, 0, 0, 0, 0, 1)),
    'left':  (6, 9, 2, 0, (2, 2, 2, 2, 2, 2, 2, 3)),
    'right': (6, 9, -2, 0, (2, 2, 2, 2, 2, 2, 2, 3)),
    'up':    (5, 9, 0, -1, (1, 0, 0, 0, 0, 0, 1, 2)),
    'down':  (7, 10, 0, 1, (3, 3, 3, 3, 3, 3, 3, 4)),
    'sad':   (6, 9, 0, 0, (0, 0, 0, 1, 2, 3, 4, 4)),
    'cross': (7, 9, 0, 0, (5, 4, 4, 3, 2, 2, 1, 1)),
    'tired': (7, 9, 0, 0, (2, 2, 2, 2, 3, 4, 4, 5)),
}


def mix(a, b, k):
    a, b = ([int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)] for c in (a, b))
    return '#%02x%02x%02x' % tuple(round(x + (y - x) * k) for x, y in zip(a, b))


def eyes(skin, brow, iris=('#2a1c18', '#5a3a26'), white='#e9e4d4', lash='#33201a', big=0, thick=2, mild=0, heavy=0):
    """skin: five colours, dark to light. big: rounder eyes, open further to the sides. thick: 1 for a
    fine brow. mild: how far the outer ends of the resting brows droop, 0 to 2. heavy: tired lids."""
    w, h = EYE_CELL
    p = Pix(w * EYE_GRID[0], h * EYE_GRID[1])
    soft, c0, c1 = mix(brow, skin[2], .45), 3 - big, 8 + big
    for i, name in enumerate(EYES):
        ox, oy = i % EYE_GRID[0] * w, i // EYE_GRID[0] * h
        for side in (1, -1):                          # 1 is the figure's left eye, on our right
            put = lambda c, r, col: 0 <= r < h and 0 <= c < 12 and p.px(ox + (12 + c if side > 0 else 11 - c), oy + r, col)
            if name in ('shut', 'happy'):
                r = 8 if name == 'shut' else 6
                for c in range(c0, c1 + 1):
                    end = c in (c0, c1)
                    k = r - end if name == 'shut' else r + end + (c in (c0 + 1, c1 - 1)) + end
                    put(c, k, lash), put(c, k + 1, mix(lash, skin[1], .45))
                rows = (3, 3, 3, 3, 3, 3, 4, 4) if name == 'shut' else (1, 0, 0, 0, 0, 0, 1, 2)
                if name == 'happy':
                    for c in range(c0 + 1, c1):
                        put(c, 10, skin[1])
            else:
                top, low, dx, dy, rows = LOOK[name]
                if name in ('open', 'left', 'right', 'half', 'down'):
                    rows = tuple(r + max(0, k - 4) * mild // 2 for k, r in enumerate(rows))
                dx = dx * side
                for r in range(5, top):               # a lid coming down
                    for c in range(c0, c1 + 1):
                        put(c, r, skin[2] if r < top - 1 else skin[1])
                for r in range(top + 1, low + 1):
                    for c in range(c0 + (r == low), c1 + 1 - (r == low)):
                        put(c, r, white)
                put(c0, top + 1, skin[1])
                r0 = max(top + 1, 7 + dy)
                for r in range(r0, min(low, 9 + dy) + 1):
                    for c in range(max(c0, 4 + dx), min(c1, 7 + dx) + 1):
                        put(c, r, iris[1] if r == 9 + dy and top < 7 else iris[0])
                put(6 + dx, r0, '#cfc3ab')
                for c in range(c0, c1 + 1):
                    put(c, top, lash)
                put(c1 + 1, top + 1, lash)
                for c in range(c0 + 1, c1):
                    put(c, low + 1, skin[1])
                    if heavy:
                        put(c, top - 1, skin[1])
                    if heavy or name == 'tired':
                        put(c, min(low + 2, 11), skin[1])
            for k, r in enumerate(rows):
                put(2 + k, r, brow if k < 7 or thick > 1 else soft)
                if k < 7:
                    put(2 + k, r + 1, brow if thick > 1 else soft)
    return p


def mouth(skin, lip='#a85a48', inside='#4a1a1a', teeth='#e6dcc6', line='#5c2a22'):
    w, h = MOUTH_CELL
    p = Pix(w * MOUTH_GRID[0], h * MOUTH_GRID[1])
    A = {
        'shut': ['', '', '', '', '....llllllll....', '....pppppppp....', '......ssss......'],
        'small_smile': ['', '', '...l........l...', '..lll......lll..', '....llllllll....', '.....pppppp.....', '......ssss......'],
        'smile': ['', '', '..lttttttttttl..', '..lttttttttttl..', '...liiiiiiiil...', '....liiiiiil....', '......pppp......', '......ssss......'],
        'frown': ['', '', '', '', '....llllllll....', '...llllllllll...', '..lll.pppp.lll..', '..ll...ss...ll..'],
        'talk_a': ['', '', '', '....llllllll....', '....liiiiiil....', '....liippiil....', '.....pppppp.....', '......ssss......'],
        'talk_b': ['', '', '....llllllll....', '....lttttttl....', '....liiiiiil....', '....liiiiiil....', '....liippiil....', '.....pppppp.....'],
        'o': ['', '', '......llll......', '.....liiiil.....', '.....liiiil.....', '.....liiiil.....', '......llll......', '......pppp......'],
        'wobble': ['', '', '', '....lll...lll...', '..lllllllllllll.', '..ll..llll..lll.', '......pppp......', '......ssss......'],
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
