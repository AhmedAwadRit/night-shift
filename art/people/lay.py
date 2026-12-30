"""Pictures side by side with labels. Called by rig.sheet()."""
import sys

from PIL import Image, ImageDraw, ImageFont

out, cols, note, *r = sys.argv[1:]
cells = [(n, Image.open(f).convert('RGB')) for n, f in zip(r[::2], r[1::2])]
rows = [cells[i:i + int(cols)] for i in range(0, len(cells), int(cols))]
W = max(sum(c.width + 4 for _, c in q) for q in rows)
s = Image.new('RGB', (W, sum(max(c.height for _, c in q) + 18 for q in rows)), '#0b1418')
d, f, y = ImageDraw.Draw(s), ImageFont.load_default(13), 0
for q in rows:
    x = 0
    for n, im in q:
        s.paste(im, (x, y + 18))
        d.text((x + 3, y + 1), n, fill='#ffb84a', font=f)
        x += im.width + 4
    y += max(c.height for _, c in q) + 18
if s.width > 1600:
    s = s.resize((1600, round(s.height * 1600 / s.width)), Image.LANCZOS)
s.save(out, quality=88)
