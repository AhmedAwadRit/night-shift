# The floor that tells the truth

The floor shows what customers really are, and shows it better when it is clean, wet and lit.
That is the game. This page says how it is done, which numbers are rules, and what would
break it. The code is `native/shaders/floor.gdshader`, `mirror.gdshaderinc`,
`house.gdshaderinc`, `wet.gdshaderinc` and `native/view/stage/stage.gd`.

## Who is seen where

| Named in code | Above the floor | In the floor | Used for |
| --- | --- | --- | --- |
| `Stage.BOTH` (1) | yes | yes | the shop, goods, ordinary people |
| `Stage.ABOVE` (2) | yes | no | a coat; also the floor itself, rain and lamp haze |
| `Stage.BELOW` (4) | no | yes | what is really wearing the coat |
| `Stage.HUNG` (16) | no | yes | ceiling, tubes and fan. The stage sets it; the light on people does not fall on them |

`Stage.show_only(node, layers)` sets it for a node and everything under it. A coat and its
truth are two models in the same place, facing the same way, each with its own animation: the
Moth's wings may move while the parka stands still.

A **skeleton makes somebody**. `HouseMaterial.dress_all()` marks every mesh that hangs on a
`Skeleton3D`, and only marked things get the care described below. A person without a rig is
treated like furniture and breaks up on a dry floor.

**Call `show_only` for everybody, strangers too**: `Stage.show_only(stranger, Stage.BOTH)`. It
finds whoever has bones and lets the light in the floor fall on them (`Stage.SOMEBODY`, 32). Without
the call a stranger's reflection is a dark shape beside a well-lit moth.

**The clerk** is an apron with nobody in it: in `people/clerk.glb` the part called `apron` is
`BOTH` and all the rest `ABOVE` (`bench --view clerk`).

## The rules

These lines are the browser game's, number for number, except the one marked. `Grime.clarity_at()`
in `native/sim/grime.gd` uses the same ones to decide how well somebody is seen. The picture may
change; these may not, or the game would say one thing and show another.

The grid has two bytes a cell, dirt then water, sixteen cells to a tile (the brief says eight;
the game has always had sixteen, and the shader takes any number).

| | |
| --- | --- |
| clean | `1 - smoothstep(0.04, 0.42, dirt)` |
| wet | `water * clean` |
| how strongly the floor reflects, `k` | `clean * mix(gloss, max(gloss, 0.93), wet)` |
| gloss of the four floors, dry | 0.70 lino, 0.81, 0.90, 0.97 marble |
| what is left of the floor's own colour | `1 - k * 0.78`, or `1 - k * 0.985` in the close-up |
| light on this spot | `light_at()` in `native/sim/night.gd`: every tube within 4.4 tiles, by distance and by how bright it is now |
| strength of a reflected person | `k * 1.18 * (0.03 + 0.97 * light)` |
| strength of everything else | `k * 0.72`, lamps up to `k * 1.06` (**changed**: it was 1.06 for all. The counter in the floor was louder than the customers) |
| mud | `smoothstep(0.1, 0.62, dirt + speckle)` |
| forgetting | where somebody is reflected, the floor drops its own pattern and joints |

Footprints come from the rules too. Soles, claws, birds' feet and the Moth's dust are drawn
into the grid by `Grime.stamp()`, and **they are clues**, so the shader reads each cell exactly
where it is: no bending, no smoothing between cells. (An earlier version let the edges of puddles
wander by moving the lookup. It looked good and made every footprint unreadable. Smoothing gave
each print a pale halo.) Mud is brown and matt, dust is pale and only shows where it is dry, and
the wet prints of the Reservoir and the Frost are darker and shinier than the floor around them.
`bench --view feet` lays all nine kinds side by side; `evidence/stage/footprints.jpg` has them
under the browser game's own. Dust and water are the faintest, as they were there.

## How the mirror works

1. **A second camera stands under the floor**, as far below as the real one is above, looking
   up through it. It is the same lens, so its picture has the same pixels, upside down. Turning
   it over in the usual way flips every triangle inside out; here the picture stays upside down
   and the floor reads it from the bottom instead. Nothing has to be turned and nothing under
   the floor has to be cut off, because nothing is there.
2. **It is drawn first, in the same frame.** `bench --check` moves everybody and compares: 0.000%
   of the picture is late.
3. **The floor reads it pixel for pixel** (`texelFetch`, whole pixels only). So a reflection has
   exactly the pixels of the thing above it. Breaking up means reading a pixel some whole
   number of places away, never a blur.
4. **People are marked.** Seen from below, their colours are stored as negative numbers. The
   floor takes the sign as "this is somebody" and the size as the colour. It costs nothing, it
   is exact to the pixel, and it is what lets the floor treat people and shelves differently.

The mirror draws people, fittings, the shell, lights and the ceiling. It has no shadow maps
(`positional_shadow_atlas_size = 0`): with them it redrew every shadow whenever anybody moved,
and a moth stood in the shade of its own parka. The one light people are recognised by is a sun of
its own that only this camera has (`_truth` in `lamps.gd`), and people shade each other in it.

## What the floor does with it

- **At rest, people stay whole.** Only the outline is ragged: a pixel is taken from the broken
  picture only where the whole one and the broken one disagree about whether anybody is there.
- **Things break up when it is dry.** Two-pixel strips slide sideways by up to 2 pixels on lino,
  1.4, 0.8 and 0 on the better floors, and every tile leans its own way a little, so a line is
  broken at a joint. Water closes the strips up.
- **The floor makes a bed for people.** Twenty looks within about a third of a tile ask "is
  anybody here?"; the pattern fades out around them in four dithered steps. It follows the
  body, not a circle under it.
- **Water moves only when it was disturbed.** Rings run from the feet of whoever is walking
  (`set_people` works out who), up to 1.1 tiles, and die when they stand. Otherwise a film
  wavers by about half a pixel.
- **The mop leaves arcs** across its path for a quarter of a minute (`stage.mop`), brightest on
  their edges, in eight directions only, so they stay a pattern of strokes and never a map.
- **Drying** starts in blotches a shade lighter than wet or dry. There is no line round a wet
  place at any time.
- **Dirt is matt.** It is not brown paint on a mirror: there is no mirror there.
- **Darkness hides**, by the same sum as in the rules, worked out for every pixel of floor: under
  a dead tube somebody fades, two steps further on they are back. The bed around them fades with
  them. With every tube out 3% is left, an ember, which the player can find but not read.
- **Joints do not reflect** until water fills them, and tubes are broken at every joint. Two or
  three hard reflections of tubes are what says "wet"; keep them.
- **Seen more slantwise everything shines more**, by up to a quarter.

## What keeps the secret

Nothing may give a customer away except the floor (and puddles, below). `bench --secret` puts the
same coat in the same three places, once as a stranger and once with a moth in it, at night, in a
power cut and in the morning, without a floor and with a filthy one, and compares every pixel.
All six are 0.000% different. Run it after any change to lamps, layers or the floor.

- What is `BELOW` casts no shadow above. Every lamp's `shadow_caster_mask` leaves it out.
- The light people are recognised by is not in the play camera's picture at all: its own `layers`
  is `BELOW`.
- Rings and contact shade are the same for everybody. They come from where somebody stands and
  how fast they walk, never from how large they are. (They did once: a moth stood in a wider
  smudge than a stranger, and a dirty floor told on it.)
- The floor never shows a coat from below, not even for a frame: `ABOVE` is not in the
  mirror camera's mask.

**Puddles outside tell the truth too.** That is the browser game's behaviour and was confirmed
as a decision. Road and pavement (`ground.gdshader`, and any model material ending in
`_puddle`) read the same mirror. The road lies 0.12 lower than the floor, so it reads a little
further up, by twice the drop. Between puddles there is only a thin film, which shows nothing
but lamps, signs and lit windows, drawn out towards us.

## Rare events this allows

Not built. Each needs only a `BELOW` node and no change here: a reflected bus that arrives a
moment before the real one, a reflection that stays after its owner has left, a product that
exists only in the floor, an apron that moves by itself.

## Do not change

- **The table of rules**, unless `Grime` changes with it.
- **The order of the viewports** in `Stage._init`: mirror, view, finish. Any other order puts
  the floor a frame behind, and everybody slides on it.
- **The two cameras' `frustum_offset`, `size` and `near` are set together** in `Stage._aim`. If
  they differ by a fraction of a pixel, the reflection comes loose at the feet.
- **Whole pixels.** Any filtering or fractional offset turns a face into grey.
- **Linear tone mapping** in the environment and `use_hdr_2d` on both viewports. The marks are
  negative numbers, and any other tone mapper throws them away. Exposure, colour and steps
  belong in `screen.gdshader`.
- **`shadow_caster_mask` on new lights.** A lamp made anywhere but in `lamps.gd` will throw a
  moth's shadow on the wall.

## Looking at it

```
python tools/native/gd.py shot res://dev/bench.tscn --view mirror --view clerk --view feet --view dirty --view dark --out look_{view}.png
python tools/native/gd.py shot res://dev/bench.tscn --check
python tools/native/gd.py shot res://dev/bench.tscn --secret
python tools/native/gd.py shot res://dev/viewer.tscn --model COAT.glb --below TRUTH.glb --out look.png
```

Pictures, in `docs/native/evidence/stage/`: `states.jpg` (the same place clean, dirty, dark and in
the morning), `footprints.jpg`, `floors.jpg` (the eight patterns), `then_and_now.jpg`.
