"""The whole range at once, seen as in the game: in colour, in grey, as shadows, and with every
label covered. If two of them could be taken for each other in the last three, change one.
No Blender.

    python art/products/lineup.py [out.png]"""
import io
import json
import pathlib
import struct
import sys

from kit import HERE, _lin, _srgb, big, board, draw, grey
from PIL import Image

import first
import more

MAKE = {**first.MAKE, **more.MAKE}
# What shares a fitting stands together.
ORDER = [['newspaper', 'painkillers', 'socks', 'bulb', 'candles', 'fishflakes', 'salt', 'plantfood'],
         ['pickles', 'birdseed', 'biscuits', 'crisps', 'chocolate', 'glue', 'batteries', 'foil'],
         ['sandwich', 'water', 'fizz', 'milk', 'ice', 'peas', 'lolly', 'coffee', 'hotdog']]


def cover(c, n=8):
    """A hand over the lettering: the picture with everything on it smeared over n texels."""
    a = c.pix.a.copy()
    for k in c.at:
        q = a[c.cut(k)]
        for y in range(0, q.shape[0], n):
            for x in range(0, q.shape[1], n):
                b = q[y:y + n, x:x + n]
                b[..., :3] = _srgb(_lin(b[..., :3]).mean((0, 1))) * 255
    return a


def covered(c):
    old, c.pix.a = c.pix.a, cover(c)
    c.__dict__.pop('mips', None)
    try:
        return draw([(c, None)])
    finally:
        c.pix.a = old
        c.__dict__.pop('mips', None)


def repaint(glb, a, out):
    """The same model with another picture on it, to look at in Godot."""
    b = pathlib.Path(glb).read_bytes()
    n = struct.unpack('<I', b[12:16])[0]
    j, body = json.loads(b[20:20 + n]), b[28 + n:]
    f = io.BytesIO()
    Image.fromarray(a).save(f, 'png')
    png = f.getvalue() + b'\0' * (-len(f.getvalue()) % 4)
    for i in j['images']:
        j['bufferViews'][i['bufferView']].update(byteOffset=len(body), byteLength=len(f.getvalue()))
    body += png
    j['buffers'][0]['byteLength'] = len(body)
    t = json.dumps(j).encode()
    t += b' ' * (-len(t) % 4)
    pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(out).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(body)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(body), 0x004E4942) + body)


def rows(made, how, k):
    return [[(n, big(how(made[n]), k)) for n in row if n in made] for row in ORDER]


def seen(c):
    return draw([(c, None)])


def shadow(c):
    return draw([(c, None)], flat=True, back='#9db5a8')


if __name__ == '__main__':
    made = {n: MAKE[n]() for row in ORDER for n in row}
    board(rows(made, seen, 4) + rows(made, lambda c: grey(seen(c)), 2) + rows(made, shadow, 2) + rows(made, covered, 2),
          sys.argv[1] if len(sys.argv) > 1 else HERE / 'review' / 'lineup.png', wide=2000)
