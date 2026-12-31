# The street

The bus, the stop, cars, the far side. Everything stands in the game's axes: x right (what drives,
drives towards +x), h up, z towards the shop. Pavement 0, road −.12, kerb's edge z −3.
`street.py` stands on `art/fixtures/kit.py`; read that first.

    python tools/native/bl.py art/street/bus.py ship       bus.glb
    python tools/native/gd.py import                       the game reads imported copies
    python tools/native/gd.py shot <repository>/art/street/set.tscn --trial --view near --out x.png

Without `ship` a model goes to `review/`, and `set.tscn --trial` shows it from there in the game's
own light: `play near doors road nose tail mirror high stop cars far title`, `--shut`, `--away`.

| File | Draws |
| --- | --- |
| `bus.py` | body, windows, leaves, wheels, underside |
| `cabin.py` | inside of the bus and who sits there |
| `wording.py` | every word out here |

## The bus

Names are the ones in the head of `native/view/street/street.gd`. What is particular:

- Wheels hang beside `body`, not in it: the bus kneels, the wheels stay on the road.
- Leaves are hinged at their outer edge, foot of the door, and swing 81° towards the shop.
- `inside` is `inside_emit`: it is lit by its own picture. `lit()` in `cabin.py` turns a house ramp into
  what it looks like under a tired bulb. Bright floor and walls, dark seats and coats: from the
  play camera one looks down through the windows, so the floor is what makes them glow.
- `windows` is one sheet of `_glass_emit`: alpha 9 clear, 26 a streak, up to 112 the mist at the
  bottom. More than that and nobody can be seen behind it.
- Anything of the inside that reaches into a wheel arch shines out of it. Take that face away.
- Seals, wipers, gutter: `swatch()`, one colour a face from one small shared sheet. Painted in
  `Skin` a ring round a window takes as much sheet as the window.

8,500 triangles, of which 3,000 inside. The line has no name and no badge, only the number 417.
