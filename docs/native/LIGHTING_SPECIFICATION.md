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
| Morning | sun, low from the north-east through the shopfront | `#ff9a4a` | 2.4 | | yes | `dawn`, from 0.35 on |
| What the floor shows | sun, low and to one side; only the mirror's camera has it, and only people are lit by it | `#e4fff0` | 0.85, always | | on each other | nothing: how dark it gets is worked out in the floor (`REFLECTION_SYSTEM.md`) |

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

**A shadow takes away 85% of its lamp, never all of it** (`SHADOW`). With all of it gone, white
paper under a shelf has black holes in it; at 70% the shadows begin to lose their shape. Picture:
`evidence/stage/shadow_share.jpg`.

**What stands still throws one shadow.** A lamp draws all its shadows again whenever anybody near
it moves, which is always, and that costs by the piece. So walls, shopfront and fittings are
gathered into a few large pieces for the lamps' use only (`shade.gd`), a third of a second after
the last `stage.furnish()` or `stage.still()`. On the benchmark night that took the draws in
shadows from 763 a frame to 329, and to 186 once the people were real models of a few parts each.

- A thing that is being carried must be left out of those lists, or its shadow stays behind.
- What has holes cut into it by its texture (`…_cut`) cannot join in and costs a draw a lamp.
- What moves should be few pieces. Most of the 186 are the stand-in bus, which is over thirty.

## Light that has bounced

What a lamp cannot reach directly is filled from a grid of 27 × 7 × 29 points, half a tile
apart, worked out on the graphics card (`bounce.gd`, `bounce.glsl`). Walls, floor, counter and
fittings are plain boxes with one average colour, so a fitting that is moved takes its colour
along: orange from the counter on the floor beside it, mint on the back of a coat, blue beside
the fridge. The game says `stage.furnish([stage.box("rack", node), …])`; each kind's colour, its
glow, and how much light gets through it are in `Stage.STUFF`. A rack is mostly air (`open` 0.65).
As a solid box it kept its own goods in the dark.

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

Each was chosen from pictures side by side (`evidence/stage/pixel_choices.jpg`):

| | Tried | Kept | Because |
| --- | --- | --- | --- |
| Dither | none, soft slopes only, everywhere | **soft slopes only** | none leaves bands on the plain wall; everywhere lays a net of dots over coats, counter and tiles |
| Steps | 24, 32, 44, 64 | **44** | at 24 the tiles fall into green and grey patches and the coats into dots, at 32 still a little; 64 looks the same as 44 |
| Outline | none, 0.7, 0.5, 0.3 (darker) | **0.5** | they are hard to tell apart at play distance. 0.5 still parts a dark coat from a dark floor; 0.3 fills the gaps in wire racks |
| Edge light | none, 0.35, 0.7 | **0.35** | none leaves the counter and boxes without a front edge; at 0.7 the sill has a white line drawn on it |
| Shadows | soft, hard | **hard** | soft ones crawl |
| A shadow takes | 100%, 85%, 70% | **85%** | above |

There is no bloom, blur, grain, scan lines or colour fringing anywhere, and no fog beyond a
faint cone under each street lamp.

**How large a pixel is** comes from `Stage.sizes(height of the window)`: always a whole number of
screen pixels, and what is left over at the edges shows more of the world instead of a border.

| Window | Fine | Standard | Chunky |
| --- | --- | --- | --- |
| 1280 × 720 | 1 (720 lines) | 2 (360) | 3 (240) |
| 1920 × 1080 | 2 (540) | 2 (540) | 3 (360) |
| 2560 × 1440 | 2 (720) | 3 (480) | 4 (360) |
| 3840 × 2160 | 3 (720) | 4 (540) | 6 (360) |

At 1080 lines fine and standard are the same, so the settings screen should offer two there.

**Quality** (`stage.quality`): 2 is the picture as meant. 1 throws shadows from every other tube,
coarser, and none in the street. 0 throws none, gathers no shade in corners and thins the rain.
The floor, the lamps and the colours are the same in all three, so nobody is seen better or worse
for a slow machine. Picture: `evidence/stage/quality.jpg`.

## States of the night

| | What to call | What happens |
| --- | --- | --- |
| A tube fails | `stage.tube(i, level)` | its pool, its share of the bounced light and its reflection go together |
| Closing | `tube` one after the other | the browser game waits 0.9 s, then one every 0.34 s |
| Power cut | `stage.power(0)` | everything electric goes, street lamps, the stop, `wire()`d screens and signs too. The green box over the stockroom door runs on a battery and lights its end of the shop (`lamps.way_out()`); the bus shines 3.6 times as far in, the night 1.35 times, as eyes get used to the dark; of people in the floor an ember is left: 3%, except whoever glows |
| Morning | `stage.dawn(t)`, and `stage.rain(0)` | the sky first, in the puddles too, then a low sun through the shopfront from 0.35 on; street lamps fade |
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
`assets/models/shop/ceiling_9x8.glb` as soon as it is there. Two things we got wrong first: a
brown stain overhead looks, in the floor, like dirt no mop reaches, so stains are only darker; and
a fan with four blades looked like a cross of tape stuck to the floor, so it has three round
ones. **Walls**: tell the bounced light their average colour with `stage.walls(colour)`.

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

`bench --perf`, 30 December 2026, Radeon Pro 5500M, i9-9880H, 16 GB, Windows 10, Godot 4.8. **The
machine was never free**: other work on it (2 to 5 Blenders, about ten Godots, 25 Pythons, two
browsers, the virus scanner) kept the processor at 100% throughout. Each line is 200 frames, in four
turns, with the bus at the stop, a tube flickering, the camera leaning and everybody moving.
Milliseconds, best tenth to middle:

| | Drawn | A frame | Graphics card | Processor, drawing | Draws + in shadows |
| --- | --- | --- | --- | --- | --- |
| 1280 × 720 | 642 × 362 | 9.0 to 10.8 | 4.2 | 3.4 to 4.9 | 317 + 190 |
| 1920 × 1080 | 962 × 542 | 9.3 to 11.5 | 3.1 to 6.5 | 3.4 to 5.0 | 317 + 190 |
| 2560 × 1440 | 856 × 482 | 9.0 to 10.7 | 2.3 to 5.4 | 3.4 to 5.1 | 317 + 190 |
| 3840 × 2160 | 962 × 542 | 8.8 to 10.6 | 3.0 to 4.9 | 3.4 to 5.4 | 317 + 190 |
| fine at 2560 × 1440 | 1282 × 722 | 9.0 to 11.2 | 4.3 to 5.5 | 3.5 to 4.6 | 317 + 190 |
| chunky | 642 × 362 | 8.9 to 10.9 | 3.9 to 4.3 | 3.5 to 4.8 | 317 + 190 |
| the street, bus and all | 962 × 542 | 8.9 to 10.8 | 3.2 to 5.9 | 3.5 to 5.5 | 295 + 190 |
| eight customers, seven of them something else in the floor | 962 × 542 | 11.7 to 15.6 | 5.1 to 8.4 | 4.9 to 7.0 | 367 + 321 |
| quality 1 | 962 × 542 | 7.9 to 10.0 | 2.6 to 4.9 | 2.9 to 4.1 | 317 + 85 |
| quality 0 | 962 × 542 | 6.6 to 9.1 | 2.4 to 4.6 | 2.5 to 3.2 | 317 + 4 |

Of a frame at 1080 lines, best tenth, card and processor: the mirror 1.1 and 1.2, the view with its
shadows 1.7 and 1.8, colours and steps 0.2 and 0.1, enlarging 0.1 and 0.1; the stage's own script 0.3.

- The first lines have the clerk and two customers. A frame has 16.7 ms, so there is room to spare
  for them even on a machine this busy, and a little for eight.
- **A steady 60 is not proven.** Single frames of 100 to 700 ms came in every run, from the other
  programs, and in the busiest run of the day the same code took 15 to 26 ms, and 20 to 31 with
  eight customers. Measure again when the machine is free.
- What costs is people who move: 4 of the 10 ms, 3 of them because every lamp near them draws its
  shadows again (`--cost`). Goods are nearly free. So keep people to few pieces, and use
  `quality(1)` before anything else.
- How large the window is hardly matters, because the drawing is always about 540 lines.

`bench --check`: every pixel is square in ten window sizes at all three pixel sizes, and there is
never a border. Sliding the camera changes 0.3% of the pixels a step. 0.000% of the picture is a
frame late. `bench --secret`: see `REFLECTION_SYSTEM.md`.
