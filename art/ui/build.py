"""python art/ui/build.py [contact-sheet.png]

Packs every drawn piece of the interface into native/assets/ui/atlas.png and writes where each one is into
native/ui/core/atlas.gd, with the edges that must not stretch. Run it after changing anything drawn in here."""
import pathlib
import sys

from draw import Art, sheet
from icons import ROUTES, SIGNS
from kept import KEPT
from kit import KIT
from lamps import BIG, FACES, FONT
import danger  # noqa: F401  These three add their pieces to KIT.
import marks  # noqa: F401
import money  # noqa: F401
from products import P

ROOT = pathlib.Path(__file__).resolve().parents[2]
WIDE = 256


def pack(items):
    """Rows, tallest first, one empty pixel between."""
    x = y = row = 0
    at = {}
    for name, p in sorted(items.items(), key=lambda i: (-i[1].h, -i[1].w, i[0])):
        if x + p.w > WIDE:
            x, y, row = 0, y + row + 1, 0
        at[name] = (x, y)
        x += p.w + 1
        row = max(row, p.h)
    out = Art(WIDE, y + row)
    for name, (x, y) in at.items():
        p = items[name]
        out.a[y:y + p.h, x:x + p.w] = p.a
    return out, at


def main():
    items = {**{k: p for k, (p, _) in KIT.items()}, **{'item_' + k: p for k, p in P.items()}, **{'kept_' + k: p for k, p in KEPT.items()}, **ROUTES, **SIGNS}
    art, at = pack(items)
    out = ROOT / 'native/assets/ui/atlas.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    art.save(str(out))
    rows = []
    for name in sorted(at):
        m = KIT[name][1] if name in KIT else (0, 0, 0, 0)
        rows.append('\t"%s": [%s, %s],' % (name, 'Rect2(%d, %d, %d, %d)' % (*at[name], items[name].w, items[name].h), 'Vector4i(%d, %d, %d, %d)' % m))
    gd = ['class_name UiAtlas', 'extends RefCounted', '## Written by art/ui/build.py. Where each drawn piece is in atlas.png, and how much of its left, top,',
          '## right and bottom edge must not stretch.', '', 'const AT := {', *rows, '}', '',
          '## Five by seven lamps a letter, one number a column, the lowest bit at the top. Taken from the browser', '## version\'s own sign.',
          'const LAMPS := {', *['\t%s: [%s],' % ('"\\""' if c == '"' else '"%s"' % c.replace('\\', '\\\\'), ', '.join(map(str, cols))) for c, cols in FONT.items()], '}', '',
          '## Large figures, thirteen lamps high: how wide, then one number a row, the leftmost lamp in the highest bit.',
          'const BIG := {', *['\t"%s": [%s],' % (c, ', '.join(str(v) for v in [w, *rows_])) for c, (w, rows_) in BIG.items()], '}', '',
          '## Who is on the next bus: a colour, then seven rows of seven.',
          'const FACES := {', *['\t"%s": ["%s", %s],' % (k, c, ', '.join('"%s"' % r for r in f)) for k, (c, f) in FACES.items()], '}', '']
    (ROOT / 'native/ui/core/atlas.gd').write_text('\n'.join(gd), encoding='utf8', newline='\n')
    print(len(items), 'pieces', art.w, 'x', art.h)
    if len(sys.argv) > 1:
        sheet([(k, p) for k, (p, _) in KIT.items()], k=5, cols=12, bg=('#5d8a84',)).save(sys.argv[1])


main()
