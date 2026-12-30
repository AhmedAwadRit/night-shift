# Light

How the picture is lit, what each light is for, and which numbers hold it together. The code
is `native/view/stage/lamps.gd` (every light), `bounce.gd` (light that has bounced),
`weather.gd` (rain and haze) and `native/shaders/`. How the floor uses all this is in
`REFLECTION_SYSTEM.md`.

## What the light says

One small lit room in a large wet dark. You should want to stand in the bright part.

- **Mint is the shop.** Four tubes, a pool under each, dark teal in the corners between them.
- **Cold blue is the fridge.** The brightest cold thing in the room, and it says so on the floor.
- **Warm white is the staff side.** The clerk's shirt and visor are the first thing you find.
- **Amber is outside.** Street lamps, and the bus with its yellow windows: the way home.
- **Strong orange is kept for the bus, its signs, the visor and price tags.** The floor gives
  up its own orange for that (`Stage.floor_look`).
- **Nothing is black.** The darkest colour on the screen is a very dark teal, `#050d0e`.
- **Light never tells on anybody.** Only the floor may.

## Every light

All of them are in `lamps.gd`, and nothing else in the game may make one. Energy is Godot's own
unit. "Follows" says what turns it down.

| Light | Kind and place | Colour | Energy | Reach | Shadow | Follows |
| --- | --- | --- | --- | --- | --- | --- |
| Ceiling tubes, 4 (6 in the big shop) | spot straight down from 3.05, 79° each side, soft rim | `#d9f5e2` | 2.6 | 7.5 | yes | `tube(i)`, `power` |
| Over the staff side, 2 | round, (0.72, 2.3, 1.9) and (0.72, 2.3, 4.4) | `#ffeccc` | 0.55 | 2.7 | no | power, and three quarters on the tubes |
| The clerk's own | round, 2.0 above and a little in front; falls on nobody else | `#fff0da` | 0.16 to 0.66 | 2.4 | no | tubes; a little is left in the dark |
| Street lamps, 3 | spot straight down from 4.6 at (-3.2, -3.6), (13.2, -3.6), (4.6, -9.5), 58° | `#ffa040` | 7, 7, 5 | 8 | first two | dawn. The first has been failing for years |
| Bus headlights | spot, 24°, with the bus | `#ffeac0` | 9 | 11 | no | `bus(x, windows, headlights)` |
| Bus windows | not a lamp: bounced light only | `#ffd08a` | | | | `bus()` |
| Morning | sun, low from the north-east through the shopfront | `#ff9a4a` | 1.5 | | yes | `dawn`, from 0.35 on |
| What the floor shows | sun, from low and to one side, on `BELOW` things only | `#e4fff0` | 0.05 to 0.85 | | on each other | tubes. This is "darkness hides" |

Fittings that shine (`Stage.lamp(kind, node)`), hung at the model's `light_0`, `light_1` … if it
has them:

| Kind | Colour | Energy | Reach | | Kind | Colour | Energy | Reach |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fridge | `#aadcff` | 0.85 | 2.6 | | aquarium | `#7fe3ff` | 0.6, wavers | 2.2 |
| freezer | `#a8dcff` | 0.4 | 1.8 | | jukebox | `#ff9ad0` | 0.5, wavers | 2.0 |
| counter case | `#ffc27a` | 0.3 | 1.3 | | claw machine | `#fff0c8` | 0.5 | 2.0 |
| coffee | `#ffb45e` | 0.32 | 1.5 | | photo booth | `#fff2d8` | 0.45 | 1.8 |
| grill | `#ff8a3c` | 0.5 | 1.6 | | heater | `#ff7a30` | 0.45, wavers | 1.6 |
| till | `#ffbe6a` | 0.2 | 1.1 | | floor lamp | `#ffcf87` | 1.7, shadow | 3.6 |

**No area lights.** They look right for tubes and cost five times as much on this card: 7.6 ms
for six with the mirror, against 2.3 ms for six spots. A tube's length shows in the floor and in
the bounced light instead.

**Shadows are hard** (`soft_shadow_filter_quality = 0`). The engine softens them with a pattern
fixed to the window, so with the camera moving 4% of the picture crawled in every penumbra.
Hard ones stand still and look painted.

**What stands still throws one shadow.** A lamp draws all its shadows again whenever anybody near
it moves, which is always, and that costs by the piece. So walls, shopfront and fittings are
gathered into a few large pieces for the lamps' use only (`shade.gd`), a third of a second after
the last `stage.furnish()` or `stage.still()`. A thing that is being carried must be left out of
those lists, or its shadow stays behind.

## Light that has bounced

What a lamp cannot reach directly is filled from a grid of 27 × 7 × 29 points, half a tile
apart, worked out on the graphics card (`bounce.gd`, `bounce.glsl`). Walls, floor, counter and
fittings are plain boxes with one average colour (`Stage.furnish`), so a fitting that is moved
takes its colour along: orange from the counter on the floor beside it, mint on the back of a
coat, blue beside the fridge.

It takes about half a second, spread over frames, whenever something is moved, and nothing at
all in between. Each tube, the fittings' glow, the night, the dawn and the bus are kept apart
and only added up, so a flicker or a power cut costs nothing and is right at once.
`Stage.settle()` finishes it now, for the first frame of a night.

Baked light maps were not used: the player moves the fittings.

## From light to pixels

The world is drawn at about 540 lines and enlarged by a whole number. Then two passes, both at
the small size, so every pixel stays one clean square:

1. **`ink.gdshader`**: a dark line (to half) on the first pixel behind whatever stands in front
   of something, a light one (up by a third) on edges that would catch it, and shade gathered
   where surfaces meet.
2. **`screen.gdshader`**: strong light rolls off towards white, colour up by 12%, 44 steps of
   brightness, and a 4 × 4 ordered dither.

Each was chosen from pictures side by side:

| | Tried | Kept | Because |
| --- | --- | --- | --- |
| Dither | none, soft slopes only, everywhere | **soft slopes only** | none leaves bands on the wall; everywhere puts dots on faces and labels |
| Steps | 24, 32, 44, 64, no limit | **44** | at 24 and 32 coats and the dark floor turn to dots; from 64 on it is no longer pixel art |
| Outline | none, 0.7, 0.5, 0.3 | **0.5** | none loses dark coats against the dark floor; at 0.3 wire racks turn black |
| Edge light | none, 0.35, 0.7 | **0.35** | none leaves boxes without a front; at 0.7 it reads as a drawn line |
| Shadows | soft, hard | **hard** | soft ones crawl |

There is no bloom, blur, grain, scan lines or colour fringing anywhere, and no fog beyond a
faint cone under each street lamp.

## States of the night

| | What to call | What happens |
| --- | --- | --- |
| A tube fails | `stage.tube(i, level)` | its pool, its share of the bounced light and its reflection go together |
| Closing | `tube` one after the other | the browser game waits 0.9 s, then one every 0.34 s |
| Power cut | `stage.power(0)` | everything electric goes, `wire()`d screens and signs too. What is left comes from the street, through the glass |
| Morning | `stage.dawn(t)` | sky first, then a low sun through the shopfront from 0.35 on; street lamps fade |
| The bus | `stage.bus(x, windows, headlights)` | warm light on kerb and shopfront wherever it stands |
| A fade | `stage.cover(colour, seconds)` | |

## Adding something that shines

- In the model: name the material `…_emit`, and put an empty called `light_0` where the lamp is.
- In the game: `stage.lamp("fridge", node)`. A new kind is one line in `KINDS`. Keep it under
  1.0 and give it a reach of about two tiles: it is there to colour what stands next to it.
- If it only glows and lights nothing, `stage.wire(node)`, so that it goes dark in a power cut.
- Paint things in their own colour at full light. Do not paint light, shadow or gloss into a
  texture: it would stay when the lamp goes out.

## The form floor tiles come in

One picture a pattern: `native/assets/textures/floor_<kind>.png`, the kinds being those of
`FLOORS` in `native/data/style.json`. 256 × 256, RGBA, 8 bits, four tiles by four at 64 pixels
a tile, and it must meet itself on all four sides. It is a recipe, not a painting, because each
pattern is sold in three or four sets of colours:

| Red | Green | Blue | Alpha |
| --- | --- | --- | --- |
| share of the second colour | share of the third; what the two leave is the first | 128 is neither; 255 is 1.65 times as light, 0 is 0.35 times | 255, down to 128 in a joint, never less |

- One of its pixels is one drawn pixel across, and a little over half of one in depth. Joints
  two wide; nothing thinner carries.
- Leave out gloss, light, dirt, water and footprints: the shader puts them on, and prints are
  clues. Wear that never changes is yours: a scuff, a cracked tile, one laid the wrong way.
- The floor is brought down to one low brightness and its colours to within a few steps of each
  other, and under a reflection it vanishes. Shapes, tone and joints survive that; contrast
  does not.
- A joint does not reflect until water fills it. How shiny each grade is comes from the rules.
- See it without an import: `bench.tscn --view night --view mirror --compare floor=lino,wave`.
  The present eight were drawn by `make_floors.py` beside them and may all be replaced.

**A ceiling** goes in with `stage.ceiling(node)`. Only the floor shows it, from below, at 2.82:
tiles and lamp housings at each of `Stage.tube_spots(w, d)`, with room for two burning tubes 1.5
long at 2.73, which are the stage's. A node called `fan` turns. The bench takes
`assets/models/shop/ceiling_9x8.glb` as soon as it is there. **Walls**: tell the bounced light
their average colour with `stage.walls(colour)`.

## Do not change

- **The middle of the picture stays between 45 and 65 of 255.** It was 113 once and nothing
  glowed. If something is hard to see, light that thing, not the room.
- **The floor stays the quietest thing in the room**: one low brightness (`FLOOR_BRIGHT` 0.34),
  its two colours within a few steps of each other (`FLOOR_APART` 0.13).
- **Every lamp's `shadow_caster_mask` leaves out `BELOW`**, or a moth's shadow falls on the wall.
- **The mirror has no shadow maps.**
- **Exposure and colour belong in `screen.gdshader`,** not in the environment (see
  `REFLECTION_SYSTEM.md`).

## Measured

NUMBERS
