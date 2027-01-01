# Fittings

The counter and what is on it, the wire rack, the glass fridge, the stock crate, the trolley,
the shelves behind the till, the freezer, the coffee machine, the crate stand, the grill, and the
twelve things one buys to make it nicer. For whoever places them, and for whoever makes the next.

| Script | Makes | Triangles |
| --- | --- | --- |
| `counter.py [7] [flap] ship` | `counter`, `counter_7`, `counter_flap`, `counter_7_flap` | 5,600 to 7,100 |
| `rack.py ship` | `rack` | 2,580 |
| `fridge.py ship` | `fridge` | 2,136 |
| `crate.py ship` | `crate`, `trolley` | 528, 1,400 |
| `backbar.py ship` | `backbar` | 1,850, of which one shelf shows 1,200 to 1,430 |
| `freezer.py ship`, `coffee.py ship`, `stand.py ship`, `grill.py ship` | the model of that name | 3,058, 2,980, 2,532, 2,082 |
| `decor.py [names] ship` | `plant` `cactus` `bench` `lamp` `umbrellas` `gumball` | 1,000 to 2,660 |
| `lively.py [names] ship` | `heater` `aquarium` `cat` `jukebox` `claw` `photobooth` | 1,480 to 4,310 |

`kit.py` is what they share, `things.py` what stands on the counter, `prints.py` everything
written or drawn on paper, `peek.py` a picture in seconds, `set.tscn` all of it in the shop.

    python tools/native/bl.py art/fixtures/rack.py              build, sketch into review/
    python tools/native/bl.py art/fixtures/rack.py ship         and write the .glb and the .blend
    python art/fixtures/prints.py sheet.png                     every drawing, without Blender
    python tools/native/gd.py shot <repository>/art/fixtures/set.tscn --view night --out x.png
                                        --big: from where the bigger shops are seen. --trial: models from review/

Never edit a `.blend` in `blend/`: the next build writes over it. Change the script.

## Putting them in the shop

| Model | Origin | Where it goes | Turning |
| --- | --- | --- | --- |
| `counter`, `counter_flap` | floor, middle of the footprint | (1.5, 0, 3.5) | never |
| `counter_7`, `counter_7_flap` | same | (1.5, 0, 4.5) | never |
| `backbar` | on the wall, at the floor | (0, 0, 1.6 + 1.12 × shelf) | never |
| `rack`, `fridge` | floor, middle of the footprint | as `measured.json` | any quarter |
| `crate` | under its middle | floor, `crate_0`, or carried by `hand_l` and `hand_r` | any |
| `trolley` | floor, under its middle | its pusher stands behind, about .75 towards −z | any |

Customers are on the counter's +x side. The trolley's front is +z, its handle −z.

A name that starts like this means something:

- `slot_<place>_<item>`: where goods stand, exactly as the rules have it.
- `empty_<place>`: what a sold-out place looks like. **Hide it** until the product runs out.
- `once_*`: a joke. Show it on the first of a kind in the shop, hide it on the rest.
- `some_*`: not on all of them. Show it on every other one.
- `unit_0`, `unit_1`, `unit_2` on a back bar: show the one for that shelf, hide two.
- `light_<n>`: where a small lamp hangs. `Stage.lamp()` finds them by itself. The back bar's
  is a warm reading lamp (`#ffc98a`, weak, reach about 1.3); `lamps.gd` has no kind for it yet.
- `*_emit` materials shine and must go out in a power cut: `stage.wire(node)` does it.

In Godot, `find_child(name)` finds nothing in a model loaded from disk, because nobody owns its
nodes. Use `find_child(name, true, false)`.

## What moves

| Part | How |
| --- | --- |
| `till/drawer` | slides .24 along its own +z. Coins and notes are inside |
| `display/screen` | `screen_emit`, painted black: draw the money here, as `price()` in `set.gd` does. Any picture fits, but no dot may be smaller than a pixel: 23 × 8 dots, figures 3 × 5. It is turned 28°, exactly as the camera is, so rows of dots stay rows: leave it so |
| `printer/paper` | grows from its own origin: scale y |
| `bell`, `mug`, `pens`, `charity_tin`, `gum_box`, `change_mat`, `receipts`, `dishcloth` | origin at the foot |
| `scanner`, `reader` | origin at the foot. `leads` is one mesh and does not follow, so nudge, do not carry |
| `flap` | hinge at z = 2: `rotation.x` 0 is down, 92° is up, leaning on nothing: it has stiff hinges |
| `fridge/door` | `rotation.y` 0 is shut, −95° is open. Glass and `hand_r` go with it |
| `trolley/castor_0`, `castor_1` | swing about y; `wheel_0` to `wheel_3` turn about their own x |
| `trolley/tag` | hangs from its string: swing it |
| `backbar` `unit_0/fan/fan_blades` | turn about their own z |
| `crate/crate_goods` | hide it and the crate is empty |
| `coffee/lamp`, `bar` | coloured by the game; `bar` grows from its left end |
| `grill/roller_0` to `roller_5` | turn about x; burnt in a spiral, so that the turning shows. `heat` and `lamp` are coloured by the game |
| `plant/leaves` | origin where the stem leaves the earth: sway about z |
| `heater/fan` | turns about z; its tips are painted orange for the same reason |
| `aquarium/fish_0` to `fish_4` | nose towards +z, origin in the middle of the fish. The game sets their places: x within .68, z within .16, so nothing taller than .72 may stand in that strip of the tank |
| `cat/body`, `head` | `body` breathes (scale y, origin on the cushion), `head` is its child and nods about z |
| `jukebox/arc`, `disc` | `arc` is coloured by the game; `disc` turns about z |
| `claw/claw` | hangs from its origin; the game moves it x within .24, z within .2, and .42 down |

Empties on the counter: `serve_0` to `serve_2` (goods for each customer; the seven-long ones have
`serve_3` too, as the rules do), `money` on the mat, `scan` in front of the red window, `bag`. With a
flap, `serve_0` stays on the part that does not lift. Do not leave the trolley bare: an empty crate on `crate_0` says what it is for.

**Colour.** `tint_panel` is painted in greys and multiplied by the material's own colour, mint
`#8fc3aa` as delivered. In Godot set the `albedo` parameter to the player's colour. Greys run
from `#2c3638` to nearly white (`TINT` in `kit.py`), petrol in the darks, so shadows stay cool in
every colour.

## How it was made

**Paint.** 64 texels a unit on big fittings, 128 on anything you could pick up. One texel is about
one pixel of the game's picture, so a mark that matters is two texels. `Coat` is `paint.Skin`
plus boards, scratches, rings, rust and stamps. `fine(ramp, 4)` puts three steps between two house
colours: use it on every large quiet surface. Paint one of each part, then copy it (`lay`).

**Wire** is geometry. `run()` draws a wire with mitred corners and four flat sides, one always up, so
its top edge is lit in every copy. Radius .0105: at 20 mm a wire is one pixel and a bit, and thinner
ones break up. Then take wires away: fourteen ribs a shelf, far fewer than a real one has. Colour
matters more than number: in cream the rack was the brightest thing in the shop. It is now a mint
grey (`WIRE`), only the front edges light. Goods come first. A rack made of cut-out texture was never
tried; the one `_cut` drawing here is the round guard of the fan on the back bar.

**Glass** is a drawing with see-through paint on a `_glass` material, one sheet, no thickness.
Alpha of 255: 18 to 22 for the pane, about 45 for two slanting streaks of ceiling light, 60 to 80
for smears and hands, 70 rising to 170 for condensation in the bottom fifth, 255 for a sticker. The
sheet that lies on the counter is 8 and 24. Anything opaque on a door stays in its bottom seven
rows, or it covers what is for sale. What makes it look thick is a dark seal round it.

**Laminate** is one flat face let into a hardwood edge that stands 4 mm proud; the edge catches the
light, the top does not. Warm grey, not cream. `laminate()` in `counter.py`: worn lighter where
each customer leans, darker at the back, stains, the clean outline of an older and bigger till, one
seam with a chip in it, scratches along the way bags are dragged. The edge is worn to pale wood at
the same places.

**Lit things** use the drawing itself as light, so paint those drawings dim (`prints.dim`, .5 to
.9): the header sign at .7, sweets, the back wall of the fridge. The lamp in the fridge is a
plain bright strip; the second one is dead.

**Paper** is its own thin sheet (`Papers`), never paint on what is behind it. All sheets of a
fitting share one texture.

**Lettering** that must be read in play is cut to the camera, and to the camera of the two bigger
shops: it stands further back there, 56 pixels a unit and not 65, and the far corner by the window
gets only 49. A stroke thinner than a pixel drops out here and there, and the word is noise; one that
is wider is only doubled here and there. So, in texels a unit across and up: `SOUTH` (46 × 43)
for what faces the front, `EAST` (26.5 × 43) for what faces the customers, `GATE` (41 × 42) for the
far corner. Look at every sign with `--big` too. Capitals 3 × 5, no fewer. A round P is read as F or
A and F as P, and a W three wide is an H (`double_u`): draw it wider or choose another word (the gate
says CREW, not STAFF). Five words on a fitting are plenty.

Turn what has to be read towards the camera: between 28° and 40° its rows stay rows. Flat on the wall
behind the till they climb three pixels in four, and in the bigger shops the engine then takes a
smaller copy of the drawing: ROTA can be read in the first shop only. So the sold-out cards there are
folded and stand at an angle.

**Sold out** is what the box left: a crushed tray, bare wire, and an orange GONE card that the camera can
read.

**Wear has a cause.** Kick marks where feet are, a corner of the rack bent by the trolley, mint
paint from the counter on the trolley's buffer. If you cannot say who did it, leave it out.

**Round and soft things.** `loft` skins over rounded rectangles (`round_rect`), `ball` in `lively.py` is a
stretched sphere, `melted` runs balls together into one skin and thins it out: the cat is ten balls and a
tail. Stripes are painted by angle round the middle of the curled body, so the tail gets its rings for free.

**Things that turn** need a mark that is not the same all the way round, or nobody sees them turn.

## What the play camera sees

It stands 28° east of south and looks down 35°. In the first shop a unit to +x is 56 px across, one to
+z is 30 px back and 32 down, one up is 52; in the bigger two an eighth less. So of a box you see the
top (57 %), the south side (88 %) and the east side (47 %). North and west are never seen, except from the
title screen, which looks in through the front window at the counter's north end. Undersides show in
the wet floor.

On the wall behind the till, whatever hangs between .8 and 1.33 is hidden by the lowest shelf.

## Traps

- Two parts with one name in a scene become `hand_l` and `hand_l.001`, also in the game. Rename the
  first before building the second, as `crate.py` does.
- Blender paths longer than 260 characters fail without a word. Keep file names short.
- The game reads imported copies: `gd.py import` after every `ship`, or it shows the old one.
- `peek` is a sketch. Bright things look calmer in it than in Godot. Judge there.
- `H.stats` in the log: `zero_faces` 0 and `inside_out` empty, or the light will be wrong.

## Not to be explained

The box under the counter is the lost property box. It is open and it is empty. Do not fill it, light it
or point at it, and make no umbrella or coat jokes elsewhere. In the laminate at the clerk's edge there
are eleven tally marks. No mirrors and no pictures of people anywhere: only the floor shows who
somebody is.

GASPAR, the lemonade company that lent the fridge and never asked for its crates back, is made
up. So is every other name here. No outside models, pictures or textures were used.

`small.py` makes the small things that hang or stand in one place (posters, clocks, what is on the counter, neon in the
window; their prints are in `small_prints.py`) and ships them to `native/assets/models/decor`. `extra.py` makes the
later fittings: bargain bin, open cooler, table, weighing machine, doormat and two carpets.
