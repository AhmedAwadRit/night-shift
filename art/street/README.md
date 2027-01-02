# The street

The bus, the stop, cars, the far side. Everything stands in the game's axes: x right (what drives,
drives towards +x), h up, z towards the shop. Pavement 0, road −.12, kerb's edge z −3.
`street.py` stands on `art/fixtures/kit.py`; read that first.

    python tools/native/bl.py art/street/bus.py ship       bus.glb
    python tools/native/bl.py art/street/stop.py ship      stop.glb
    python tools/native/bl.py art/street/cars.py ship      car_0.glb � car_3.glb
    python tools/native/bl.py art/street/van.py ship       van.glb
    python tools/native/bl.py art/street/far.py ship       far.glb
    python tools/native/gd.py import                       the game reads imported copies
    python tools/native/gd.py shot <repository>/art/street/set.tscn --trial --view near --out x.png

Without `ship` a model goes to `review/`, and `set.tscn --trial` shows it from there in the game's
own light: `play near doors road nose tail mirror high stop cars far title
van van_play van_back van_load van_nose van_road`, `--shut`, `--away`, `--cars`, `--open 97`, `--unlit`.

| File | Draws |
| --- | --- |
| `bus.py` | body, windows, leaves, wheels, underside |
| `cabin.py` | inside of the bus and who sits there |
| `wording.py` | every word, map and picture out here |
| `stop.py` | shelter, pole with the 4, ticket machine, bin, lamp posts, drains, suitcase, far kerb and railing |
| `cars.py` | saloon, van, estate, taxi: one list of measures each |
| `van.py` | the wholesaler's van, with what it brings |
| `far.py` | across the road, and the town behind the shop |

## The bus

Names are the ones in the head of `native/view/street/street.gd`. What is particular:

- Wheels hang beside `body`, not in it: the bus kneels, the wheels stay on the road.
- `wiper_0` and `wiper_1` are nodes of their own in `body`, their origin at the spindle; `street.gd` swings them about x.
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

## The stop

One node each for what may change: `fixed`, `lit` (the 4, the machine's screen), `ad`, `glass`. To make
the advertisement flicker, set `glow` on `ad`. The lamp posts stand under the stage's own lamps
(`HEADS` in `native/view/stage/lamps.gd`): move one and the light stays behind. The stage draws the
road, its lines and the kerb; only the two drains are ours. The machine stands where the play
camera sees it through the window, clear of the bus's door and of where people walk.

## Cars

Wheels have a radius of .3, because `street.gd` turns them so. The game sends up to four, so there are
four: a missing one would be a plain box. Glass is painted: dark, two streaks and somebody's head.

## The van

`van.glb` brings what was ordered and stands before the shop, so it has more in it than the cars: 3,150
triangles. Axes and wheels are theirs. In it:

- `body`: its only `_emit` are the head and tail lamps, so `glow` on `body` dims those. `blink`: the four hazard lamps.
- `back_0` (the shop's side) and `back_1`: origin at the hinge, foot of the door. They open outwards with
  `rotation.y` **plus** for `back_0` and **minus** for `back_1`, up to 100°.
- `load`, with `load_0` … `load_4`: one crate each, in the order in which they can be taken out.
- A bent four-cornered face goes into `Faces` as two halves: the shade is measured on a copy that Blender halves its
  own way, and what lies under that copy comes out as a dark patch.

Who drives it is `art/people/driver.py`, `people/driver.glb`; not a `person_N`, or it would come in as a customer.

## Far

Two values, no lights. `over` is seen from the shop, `behind` from the road, and each stands before
the other's camera, so only one may be visible. **The game does not load it yet.** It needs, in
`street.gd`, at the end of `_init`:

    _far = Models.get_one("street", "far")
    add_child(_far)
    front(false)

    func front(on: bool) -> void:
        Models.part(_far, "behind").visible = on
        Models.part(_far, "over").visible = not on

and `_street.front(on)` in `World.front()`. Not `stage.still()`, not `stage.wire()`.
