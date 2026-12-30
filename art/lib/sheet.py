"""Lays pictures out on one labelled sheet. Called by house.review()."""
import sys

from PIL import Image, ImageDraw, ImageFont

out, note, size, k, *rest = sys.argv[1:]
size, k = int(size), int(k)
cells = []
for label, f in zip(rest[::2], rest[1::2]):
    im = Image.open(f).convert('RGB')
    if label.startswith('game'):
        im = im.resize((im.width * k, im.height * k), Image.NEAREST)
        if im.width > size * 1.5:
            j = max(1, int(size * 1.5 / (im.width / k)))
            im = Image.open(f).convert('RGB')
            im = im.resize((im.width * j, im.height * j), Image.NEAREST)
    elif im.width < size:
        im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    cells.append((label, im))
cols = min(4, len(cells))
rows = [cells[i:i + cols] for i in range(0, len(cells), cols)]
W = max(sum(c.width for _, c in r) + 6 * (len(r) - 1) for r in rows)
H = sum(max(c.height for _, c in r) + 24 for r in rows) + 26
sheet = Image.new('RGB', (W, H), '#0b1418')
d = ImageDraw.Draw(sheet)
f = ImageFont.load_default(15)
d.text((6, 4), note, fill='#f3ebd5', font=f)
y = 26
for r in rows:
    x = 0
    for label, im in r:
        sheet.paste(im, (x, y + 20))
        d.text((x + 4, y + 1), label, fill='#ffb84a', font=f)
        x += im.width + 6
    y += max(c.height for _, c in r) + 24
if sheet.width > 1700:
    sheet = sheet.resize((1700, round(sheet.height * 1700 / sheet.width)), Image.LANCZOS)
sheet.save(out, quality=90)
