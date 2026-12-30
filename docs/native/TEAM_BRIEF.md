# Team brief

Read this first, then [ART_DIRECTION.md](ART_DIRECTION.md), then the sections of
[SPEC.md](SPEC.md) named in your assignment. SPEC.md is the owner's own words and wins
any argument.

## What we are making

Night Shift exists and works as a browser game. It is becoming a standalone Windows game
in **Godot 4.8** (Forward+, Vulkan), with every model, animation, interface and sound
brought up to the standard of a finished commercial indie game. The rules, customers,
dialogue, story and the mirror floor are finished and must survive exactly.

What the game is: [docs/DESIGN.md](../DESIGN.md). It spoils the story. Read it.

## Where things live

| Folder | What | Rule |
| --- | --- | --- |
| `src/ public/ tests/ tools/*.mjs index.html` | The browser version, tag `browser-1.0` | **Frozen. Read it, never edit it.** |
| `native/` | The Godot project (`res://`) | |
| `native/sim/` | The rules. No nodes, no drawing. A port of `src/sim` | |
| `native/data/` | JSON exported from the browser version's data files | Generated, never typed |
| `native/view/ shaders/ ui/ audio/` | What draws, shows and plays it | |
| `native/assets/` | Finished models, textures, sounds, fonts | |
| `native/dev/ tests/` | Viewers, test scenes, tests | Not in the exported game |
| `art/` | Editable sources: `.blend` files, the Python that builds them, textures | `art/lib` is shared |
| `docs/native/` | Documents and evidence | |

You own only the folders in your assignment. Need a change elsewhere? Say so in your
report. Other people are working in this same folder at the same moment.

## Working on this machine

16 GB of memory, 8 cores, an AMD Radeon Pro 5500M, about 28 GB of free disk. Other
Claude sessions and the owner are using it too.

- **Blender only through** `python tools/native/bl.py [--mpfb] script.py [args]` and
  **Godot only through** `python tools/native/gd.py ...`. They take turns for you. Read
  the note at the top of each. Never start either program directly.
- In Blender render with Cycles or Workbench; EEVEE crashes on this graphics driver.
- Never stop, kill or reconfigure a process you did not start. You will see other
  Blender, Godot, node, python and Edge processes. They are not ours.
- Never open a window on the owner's screen, take focus, or make a noise. `gd.py` runs
  everything on a separate desktop nobody sees; that is why Godot is never started directly.
- Commit your own paths often: `python tools/native/save.py "what changed" path path`.
  Never `git add -A`, never switch branch, never push.
- Scratch files go in `C:/Users/ghost/AppData/Local/Temp/claude/s/456369044899/scratchpad/<your name>/`.
- Git Bash paths like `/c/Users` do not work inside Python or Godot. Use `C:/Users`.

## Hard limits

- Nothing is published, uploaded, posted or pushed. No paid services, no accounts, no
  API keys. Free downloads from a project's official home are fine.
- Look inside third-party code before running it.
- Licences: CC0, public domain, MIT, BSD, Apache, OFL are fine. Anything else needs the
  lead. Write every outside thing used into `docs/native/ASSET_LICENSES.md`.
- Study reference games. Never copy their models, textures, characters, interface or music.
- No text, picture or sound may give away what a customer really is before the floor does.
- Say what is true. A thing that failed, was skipped or was not looked at is reported
  that way. Never report a score you did not earn by looking.

## The world, in numbers

One unit is one floor tile, about a metre. `x` runs east, `z` runs south (towards the
camera), `y` is up. The shop's north-west corner is the origin. Same axes in the browser
version, so positions carry straight over.

- Shop 9 × 8 tiles, growing to 11 × 8 and 11 × 10. Walls 2.7 high. West wall at `x = 0`
  behind the till, glass front along `z = 0`, door centred on `x = 4.2`, 1.6 wide. South
  and east sides are cut away: only a low edge, then darkness.
- Counter: tiles `x` 1 to 2, from `z = 1`, five tiles long (seven in the biggest room).
  Staff walk in `x` 0 to 1. Customers stand at `x = 2.55`. Stockroom door at the south end
  of the west wall.
- Kerb at `z = -3`, bus centre line `z = -4.55`. The bus is 10.4 long, 2.95 high, 2.5
  wide and stops with its exit door opposite the shop door.
- **Heading** is an angle: 0 faces `+z` (towards the camera), positive turns towards `+x`.
- **Camera:** perspective, 24° vertical field of view, yaw 28° (it stands a little east of
  south), pitch 35° down, 8.4 units from top to bottom of the picture at its target. The
  target sits near (4.3, 0.6, 3.6). This is the owner's camera. Keep it.
- **Picture:** drawn at about 540 lines and scaled up by a whole number, so one unit is
  about 64 pixels in play. A person is about 100 pixels tall and their face about 16 wide.

Sizes now, in units (width × height × depth). Keep footprints; heights within 5%.

| Thing | Size | | Thing | Size |
| --- | --- | --- | --- | --- |
| Clerk | 1.60 tall | | Wire rack (2 tiles) | 1.94 × 1.03 × 0.83, two places of 8 |
| Person | 1.55 to 1.72 | | Crate stand | 0.80 × 0.60 × 0.78, one place of 6 |
| Moth's coat / moth | 1.61 / 1.90 | | Glass fridge | 0.87 × 1.68 × 0.85, one place of 8 |
| Reservoir | 1.61 / 1.85 | | Chest freezer (2) | 1.93 × 0.71 × 0.85, two places of 8 |
| Beetroot | 1.47 / 1.75 | | Coffee machine | 0.92 × 1.69 × 0.84, up to 2 cups |
| Pigeons | 1.61 / 1.65 | | Hot dog grill | 0.92 × 1.37 × 0.84, 3 places |
| Frost | 1.73 / 2.05 | | Plant, cactus, lamp | 1.39, 1.04, 1.45 high |
| Statue | 1.68 / 2.10 | | Bench (2), fish tank (2) | 0.47, 1.34 high |
| Fossil | 1.44 / 1.80 (2.1 long) | | Gumball, claw, jukebox | 1.10, 1.92, 1.40 high |
| Signal | 1.70 / 2.25 | | Cat, umbrellas, heater, photo booth (2) | 0.41, 0.85, 0.68, 1.98 |

Products are drawn large so they read: a sandwich is 0.41 × 0.36 × 0.25, a bottle 0.16 ×
0.36. Their exact old sizes are what the shelves are spaced for; keep within 10%.

## File and name rules

- **Blender front view is the front.** Faces `-Y` in Blender, which becomes `+Z` in Godot:
  heading 0. Z up, metres, scale 1, transforms applied. Origin on the floor at the centre
  of the footprint; products at the middle of their base.
- One `.glb` per thing, textures inside it: `native/assets/models/<group>/<id>.glb`, where
  the group is `people creatures products fixtures shop street` and the id is the game's
  own id (`moth`, `fishflakes`, `rack`). Export with `house.export()`.
- Material names end in what they need: `_glass` (see-through), `_emit` (glows), `_cut`
  (hard-edged holes), `_two` (both sides), `_wet` (shiny). Nothing else is special.
- Things that move are separate objects with their origin at the hinge: `door`, `lid`,
  `drawer`, `fan`. Places for things to go are empties: `slot_0_00` … `slot_1_07`,
  `light_0`, `hand_r`, `scan`, `cup_0`.
- Rigs are armature objects named `rig`. Human bones use MPFB's `game_engine` names.
- **A mark must be at least 2 × 2 pixels at 64 a unit, or 4 × 4 at 128, starting on an even
  number, or it flickers and vanishes at play distance** (measured). Smaller marks are a
  bonus for the title screen, never the only thing that says what something is.
- Textures are point-sampled, never blurred: 64 pixels a unit for the building, floor,
  street and big fittings; 128 a unit for people, creatures, products and anything held.

## The kit in `art/lib`

Read these three files before you model anything. They are short, and they are how the
whole game comes to look like one hand made it.

- `house.py`: clean start, shapes (`box lathe prism tube surface cut bevelled`), house
  materials, `H.review()` (the contact sheet you look at), `H.stats()`, `H.export()`,
  `H.keep()` (the editable `.blend`).
- `paint.py`: `Skin` unwraps and packs a model at the right density, then knows for every
  texture pixel where it is, which way it faces, how boxed in it is and whether an edge
  runs through it. Paint by rules, add decals and wear, and it makes the material.
- `pix.py`: drawing on pixels, the palette ramps, two pixel fonts for labels.
- `example_jar.py`: a jar of pickles, start to finish, in forty lines.

The kit is a floor, not a ceiling. Hand-shape anything it cannot do. If you improve it for
everybody, tell the lead what you want changed instead of editing it: others are using it.

## What counts as done

CREATE → RENDER → INSPECT → COMPARE → FIX → RENDER AGAIN → SEE IT IN GODOT. Look at every
picture you make with the Read tool, at the size the player will see it as well as close
up, and be harder on it than the owner would be. A script that ran is not a finished
model. If a method keeps giving poor results, change the method.

Evidence goes in `docs/native/evidence/<group>/` as `.jpg`, at most 1600 pixels wide.
Keep only pictures that show something.

## Your report

Your last message goes to the lead, not the owner. Under 450 words: what exists now and
where, what you looked at and what you saw, what is unfinished or wrong, anything another
person must know. Paths, not adjectives.
