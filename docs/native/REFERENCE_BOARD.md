# Reference board

What other games and real objects teach us, turned into instructions for this camera.
Nothing here is ours to copy: links only, no outside pictures in the repository.

**Find your part:** [numbers](#the-numbers-in-one-table) · [games](#1-the-games) ·
[your discipline](#2-instructions-by-discipline) · [how real things are built](#3-how-the-real-things-are-built) ·
[why it looks cheap](#4-how-it-could-go-wrong) · [Godot 4.8](#5-godot-48-technique-notes)

**How sure is it?** `[M]` measured by us on official store screenshots. `[S]` seen in those
screenshots. `[R]` read in the linked source. `[T]` tested in our own copy of Godot 4.8.
`[I]` inferred or general knowledge, not checked. Treat `[I]` as advice.

## The camera, in drawn pixels

One metre is about 64 pixels across. One drawn pixel is **16 mm**. `[I, from the brief]`

| What | Seen at | So |
| --- | --- | --- |
| Width, left to right | 64 px a metre | |
| Height of anything upright | 52 px a metre (82%) | A 2 m fridge is 105 px tall |
| Depth of the floor, and every top surface | 37 px a metre (57%) | Lids, hats, shoulders and shelf tops are a third of what you see |
| Faces that point south | 88% of their width | Labels go here |
| Faces that point east | 47% of their width | Second label, vents, plugs |
| Faces that point north or west | never | Do not build them, except for the title screen |
| **Undersides** | **never above the floor, always in the mirror** | Chins, hems, soles, shelf bottoms and hat brims need finishing |

## The numbers in one table

| Game | Picture is drawn at | Person tall | Middle brightness (0 to 255) | Brighter than 160 | Darker than 20 | Colour in one hue family |
| --- | --- | --- | --- | --- | --- | --- |
| Crow Country | 416 × 234 | 100 px | 26 | 3% | 43% | 96% |
| SIGNALIS | 640 × 360 | 77 to 82 px | 18 | 2% | 56% | 88% |
| Mouthwashing | 640 × 360 | close-ups | 22 | 1% | 52% | 82% |
| Paratopic | about 674 × 379 | first person | 36 | 1% | 18% | 92% |
| The Closing Shift | full resolution | first person | 15 | 11% | 61% | 55% |
| The Convenience Store | full resolution | first person | 61 | 17% | 27% | 63% |
| Dredge | full resolution | | 55 | 1% | 1% | 86% |
| Dave the Diver | mixed | | 34 | 2% | 31% | 81% |
| **Ours today, `docs/night.jpg`** | about 540 lines | 100 px | **113** | **27%** | **8%** | **45%, and 39% in a second** |

`[M]` Averages over three to six night or indoor store screenshots each. Hue family means a
60° slice of the colour wheel.

**What it says.** Our picture is two to six times brighter than every reference and spends
its colour evenly on two hues. The floor is a large part of it: the tile pattern is 30% warm
in the open floor and 80% warm at the front right, so it uses up the orange that is supposed
to mean the bus, the apron and "this needs you".

## 1. The games

Each has: what we want, how it is done, what stays theirs.

### Crow Country
[Store](https://store.steampowered.com/app/1996010/) ·
[interview on how it was made](https://www.kakuchopurei.com/?p=207273)
- **Want: density at the edges, calm in the middle.** The lounge has about sixty separate
  things in it, ten on the mantelpiece alone. All of them hug the walls and furniture. The
  floor stays one big readable shape. `[S]`
- **Want: nothing parallel.** Books, cans, planks and signs are each turned a few degrees and
  touch their neighbours. `[S]`
- **Want: one warm key light a room**, and black a few metres past it. `[S]`
- **How:** 416 × 234, enlarged 4.6 times. `[M]` Modelled in ProBuilder, and *all modelling and
  texturing was done while looking through the low-resolution camera*. `[R]`
- **Leave:** ball-jointed doll bodies, the yellow-green wash, theme-park crows. Its people are
  capsules on purpose. Our owner has ruled that out.

### SIGNALIS
[Store](https://store.steampowered.com/app/1262350/) ·
[interview](https://www.vice.com/en/article/signalis-game-rose-engine-interview)
- **Want: a person who reads at 80 pixels.** The closest match to our camera there is. The
  heroine is nearly black and still clear, because of four things: a flat hair colour, a skin
  patch about 5 × 5 pixels, one accent colour in **bands around the limbs**, and ten to twenty
  **single bright pixels** where buckles and bolts catch light. `[M]` `[S]`
- **Want: a floor that shuts up.** One flat value a tile, a one-pixel darker joint, four tiny
  rivets. The figure is always the busiest thing on it. `[S]`
- **Want: hard, long shadows from one light**, and one hue family with one accent under 10%. `[M]`
- **Want: the interface is a device.** Menus are one curved screen in four colours. A fuse box
  fills the picture, seen square on, and every control has its own state light. `[S]`
- **How:** 640 × 360 enlarged exactly 3 times, interface on the same grid. `[M]`
- **Leave:** red, black and white; Chinese and German labelling; anime portraits.

### Mouthwashing
[Store](https://store.steampowered.com/app/2475490/)
- **Want: faces with a history.** Brow, nose, cheeks, chins and ears are geometry. Wrinkles,
  eyelids and stubble are painted. Every face is asymmetrical and none is young or pretty. `[S]`
- **Want: folds painted as a pair,** a dark line with a lighter one beside it, running from
  where cloth is held: collar, armpit, elbow, belt. `[S]`
- **Want: one light colour a scene plus one small lamp of another.** `[S]`
- **How:** 640 × 360 with a visible ordered dither in the darks. `[M]` `[S]`
- **Leave:** gore, the mascot, red alarms, screen glitches, serif italics.

### The Closing Shift and The Convenience Store (Chilla's Art)
[Closing Shift](https://store.steampowered.com/app/1843090/) ·
[Convenience Store](https://store.steampowered.com/app/1228520/) ·
[interview](https://www.tokyoweekender.com/entertainment/tech-trends/chillas-art-horror-games/)
- **Want: fittings are the lamps.** Shelf strips, fridge headers, menu boards and the sign
  light the shop. The ceiling only fills. `[S]`
- **Want: repetition is what makes it a shop.** Twenty to thirty of the same pack, each a few
  degrees off, front row full and back row gappy, a label under every one. `[S]`
- **Want: from outside, the sign strip is the brightest thing**, the window below it is half
  covered by posters and shelf backs, and something dark stands in front. `[S]`
- **Leave:** first person, photo textures, heavy bloom, tape effects, chain-store lookalikes.

### Paratopic
[Store](https://store.steampowered.com/app/897030/) ·
[interview with tools](https://www.gamedeveloper.com/business/road-to-the-igf-arbitrary-metric-s-i-paratopic-i-)
- **Want: courage with emptiness** and one hue for a whole place (92%). `[M]`
- **Want: the thing you can take gets one clean outline**, nothing else does. `[S]`
- **Learn from its mistake:** wall textures have different pixel sizes side by side, and the
  result is noise. `[S]` It is the best argument for our one-pixel-size rule.
- **Leave:** photographed faces, olive murk.

### Coffee Talk
[Store](https://store.steampowered.com/app/914800/) ·
[artist's log](https://togeproductions.itch.io/coffee-talk-demo/devlog/66764/coffee-talk-devlog-2-bringing-doodles-to-life)
- **Want: people lean.** Elbows on the counter, chin on a hand, shoulders at an angle. Nobody
  stands square to the camera. `[S]`
- **Want: what you cannot use is dark, not missing.** Locked jars stay on the shelf as shapes. `[S]`
- **Want: controls that are a machine:** cream plastic, rust at the corners, a pale blue
  display, buttons with an icon and a word. `[S]`
- **Want: the world goes past the window** as dark shapes against one sign. `[S]`
- **How:** 400 lines tall. `[M]` Low-saturation brown throughout, and people's colours chosen
  to suit the room. Three to four days a character. `[R]`
- **Leave:** anime faces, fantasy races, the brick café.

### Papers, Please
[Store](https://store.steampowered.com/app/239030/) ·
[the maker's log, month by month](https://dukope.com/devlogs/papers-please/tig-00)
- **Want: three places at once.** The queue, the counter and the desk are always all visible.
  A paper is small on the counter and big on the desk. `[S]`
- **Want: every paper is known by colour, edge and stamp** even when half covered: scalloped,
  perforated, spiral-bound, folded. `[S]`
- **Want: dragging instead of clicking.** The first version sorted papers into columns by
  click, and its maker found it lifeless. `[R]`
- **How:** 570 × 320 drawn twice size. `[M]` About three shades an object, papers at most
  150 × 215 pixels, positions snap to whole drawn pixels while dragging, a bitmap font. `[R]`
- **Leave:** eagles, stamps of state, the green and maroon.

### Death and Taxes
[Store](https://store.steampowered.com/app/1166290/)
- **Want: colour means "touch me".** The desk is grey; only what you can use is yellow or
  blue. `[S]`
- **Want: the tool is the cursor.** You hold the marker. `[S]`
- **Leave:** ink drawing, skulls.

### Dredge
[Store](https://store.steampowered.com/app/1562430/) ·
[how the look was made](https://unity.com/resources/crafting-dredge-cozy-atmospheric-horror)
- **Want: night that is dark and never black.** One pixel in a hundred is darker than 20, even
  at midnight. The dark is a colour. `[M]`
- **Want: take sound away.** At night the music stops and leaves hull creaks, waves and the
  rare sting. Fear is about what is just out of sight. `[R]`
- **How:** details are modelled rather than painted so edges stay sharp; most things in a
  region share one colour-ramp sheet, 64 × 64 or 128 × 128. `[R]`
- **Leave:** the eye, the tentacles, the inventory puzzle.

### Dave the Diver
[Store](https://store.steampowered.com/app/1868140/) ·
[case study](https://unity.com/resources/dave-diver)
- **Want: everybody at the bar is doing something** and their order floats above them: grey
  while it is only information, bright the moment you can act on it. `[S]`
- **Want: big reactions to small successes,** then straight back to work. `[I]`
- **Leave:** neon pink, phone-game badges, mixed pixel sizes.

### Also worth an hour
- [David Holland's 3D pixel art in Godot](https://www.davidhol.land/articles/3d-pixel-art-rendering/):
  the best single article for our renderer. Whole-pixel camera, four-neighbour outlines,
  mirrored camera for water because screen-space reflections looked bad. `[R]`
- [Project Shadowglass](https://80.lv/articles/interview-how-project-shadowglass-creates-its-impossible-fully-3d-pixel-art-look):
  Godot, perspective, stable pixels. Warns that ambient light set wrong wipes out painted
  detail, and default light falloff smears the edge of a shadow. `[R]`
- [Texel splatting](https://arxiv.org/abs/2603.14587): why snapping the camera cannot fully
  work in perspective. `[R]` We need its first page, not its method.
- [Return of the Obra Dinn's look](https://blog.playstation.com/archive/2019/10/17/lucas-pope-on-return-of-the-obra-dinns-art-style):
  800 × 450, as little dither as possible, dither tied to the camera's turn. `[R]`
- [Umurangi Generation](https://store.steampowered.com/app/1223500/): faces cut into flat
  planes, two or three tones each, and still people. `[S]`

## 2. Instructions by discipline

Sizes are for the play camera. `px` means drawn pixels.

### Characters
1. Give everyone **one flat hat or hair shape** at least 12 px across. It is the first thing read.
2. Shoulders before faces: from 35° up you see hair, both shoulders, the chest slope, then shoes.
   Slope them, make them uneven, let the coat hang from them.
3. **Break the vertical.** Weight on one leg, a bag, a tilted head. Two mirrored halves read as a doll.
4. Hands 6 × 12 px, mitten plus thumb plus one split. Closed round something whenever possible.
5. Face: brow ridge casts a one-pixel shadow; eyes are one dark pixel each with one lighter below;
   mouth is one to three pixels. Change the brow line to change the mood.
6. Skin patch, collar and cuffs must differ in value from the coat by two ramp steps.
7. Finish the underside: chin, brim, hem, soles. The mirror looks up at everyone.

### Creatures
1. They are lit better and coloured harder than anything above the floor. Aim for twice the
   saturation and one step more contrast.
2. Same stance, same height within 20%, same timing as the disguise, so the eye connects them.
3. One moving part that never stops: antennae, a fish, a static line, a feather.
4. Silhouette test: solid black at 100 px, upside down. If it is not named in a second, redo it.
5. Pay for the top of them last. Upside down you see feet, belly and chin first.

### Clothing
1. A coat is panels. Back, two fronts that **overlap by 6 to 8 px**, a collar standing 4 to 5 px,
   sleeves set in with a seam, a hem that is not a circle.
2. Give cloth thickness at every open edge: hem, cuff, lapel, vent. One px of lining colour does it.
3. Fixings are single light pixels: buttons 1 px, toggles 3 × 1, buckles 3 × 2, eyelets 1. Eight to
   twenty a person. This is how SIGNALIS makes black clothes readable.
4. Folds start where cloth is held (armpit, elbow, waist, knee) and are painted as dark plus light.
5. Wear: shiny elbows, one hanging thread, a repaired pocket, wet shoulders and hem in the rain.

### Products
1. Silhouette from **above and front together**. The lid, cap or fold is a third of what you see.
2. Two colours and a white, no more. Label is one block, one bar, one mark.
3. Give each a crease, crimp, seam or tear tab in geometry. Bags have crimped ends; cans have a rim
   and a smaller base; cartons have a gable fold; bottles have a neck ring.
4. On the shelf: turn each 2° to 8°, push back 0 to 2 px, leave a gap where one was sold.
5. Nothing on the shelf is as bright as the thing in the clerk's hands.

### Interior
1. **Fill walls, counter and tops; leave the floor alone.** Forty to sixty small things, none on
   the walking floor.
2. Quiet the floor pattern: two close values, joints one step darker, warm colour under 10%.
3. Every fitting shows how it is held up: feet, castors, brackets, screws, a cable to a socket.
4. Put a 1 px light line on every edge that catches the tubes and a 1 px dark line under
   everything that sits on something.
5. Repeat, then break: nine straight labels and one handwritten.
6. Stories in threes: mug, note, cushion. Never a single symbolic object under a spotlight.

### Exterior and bus
1. The bus is panels: rain gutter, skirt flaps, rubber wheel-arch edge, window rubber, door leaves.
2. Lamps make pools about 6 m across with real darkness between them.
3. The far side of the road is shapes at two values only.
4. Wet road: reflections stretch **towards the camera**, three to five times as long as wide.
5. Bus windows are the warmest, brightest things outside. Put people-shapes behind them.

### Lighting
1. Targets for the play picture with the interface hidden: **middle brightness 45 to 65, 5% to 10%
   brighter than 160, 20% to 35% darker than 20** with the dark outside included. `[I, from the table]`
2. Three quarters of all colour in teal to mint. Orange and amber under 15%. Red under 2%.
3. Pools under tubes with a visible fall-off between them. Corners a third as bright as pools.
4. Fittings light themselves: fridge, grill, coffee machine, till display.
5. One shadow direction reads as truth. Let one or two tubes cast shadows; the rest only fill.
6. Faces and products must stay above 90 wherever a customer or the clerk can stand.

### Pixel rendering
1. One pixel size everywhere: people, floor, rain, sparks, mirror. The mirror picture is the same
   size as the main one, or its pixels double.
2. Dither only between neighbouring ramp steps and only in large soft gradients: floor falloff,
   sky, fog. Never on faces, labels or the interface.
3. No line thinner than 16 mm. Rails, wires and aerials are 20 mm or they flicker.
4. Judge at 540 lines enlarged. Never in Blender's window. (Crow Country's whole method.)

### Wet floor and reflections
1. The reflection is **darker and more saturated** than the thing, never blurrier.
2. Where a person is reflected, the floor pattern drops out. Already ours. Keep it.
3. Film of water: 1 px bright rim at its edge, no ripple unless somebody steps in it.
4. Reflected tubes are the brightest thing on the floor and must break at every tile joint.
5. Dirt is a matt patch with a hard edge. It hides the mirror; it is not a brown stain on top.

### Animation
1. Poses on twos: step the skeleton at 12 a second, move the body smoothly at full rate. `[I]`
2. Every action is anticipation, contact, settle: 2, 1 and 3 steps.
3. Contact has a pixel: a spark on the scan, a droplet from the mop, a crease in the bag.
4. Idle is asymmetrical and has a job: check watch, count change, shift the bag.
5. The disguise and the truth start each move on the same step.

### Interface
1. Physical first: paper, labels, till display, bus board. If it cannot be named as an object, redraw it.
2. Each paper has its own edge, colour and header so it is known when half covered.
3. Colour means "touch". Information that cannot be used is dim, never hidden.
4. Letters on the pixel grid, whole-number scale, at least 7 px capitals.
5. Drag, press, tear, stamp. Every one with a sound and a 1 to 2 px movement.

### Title screen
1. One lit rectangle in a dark frame, something dark in front of it, and a reflection below.
2. Sign strip brightest, window second, lettering third. Nothing else competes.
3. Something always happens and never calls for attention: rain, a tube that hesitates, a bus going by.
4. The menu is on something in the scene.

### Sound
1. Inside: tube hum, fridge compressor starting and stopping, rain as a muffled layer, a clock.
2. Take a layer away when it goes strange. Do not add one.
3. Outside opens with the door: rain gets its high notes back.
4. Footsteps belong to who they really are.

## 3. How the real things are built

In progress: photographs and measurements being checked.

| Thing | What a modeller gets wrong |
| --- | --- |
| **1970s to 80s city bus** ([Mercedes O305](https://en.wikipedia.org/wiki/Mercedes-Benz_O305), [MAN SL200](https://en.wikipedia.org/wiki/MAN_SL200)) | 11.0 to 11.3 m long, 2.5 m wide, 3.0 m high `[R]`. Engine at the back under the floor, so vents are low at the rear. Steps up inside every door. Front wheels sit **behind** the front door |
| **Lisbon's orange buses** ([Carris museum newsletter](https://museu.carris.pt/wp-content/uploads/2021/03/Newsletter-number-17_February-of-2021.pdf), [photo](https://showbus.com/gallery/foreign/port/carrissd.htm)) | Orange came in 1975 with new Volvos, later MAN and Iveco `[R]`. Bodies by CAMO, UTIC and Caetano, nearly alike `[R]` |
| **Wall tile** ([azulejo, 14 × 14 × 0.8 cm](https://luisa-paixao.com/en-ch/products/portuguese-decorative-azulejo-tile-hispano-moorish-14cm)) | 14 cm square is 9 px. The pattern usually needs **four tiles** to close. Joints are 1 to 2 mm: suggest them with one slightly darker px, never a white grid |
| **Gondola shelving** ([slot spacing](https://displaycentre.co.uk/?p=30923)) | Uprights are slotted every 50 mm `[R]`. The bottom shelf is deeper than the others (47 against 37 cm `[R]`) and stands on a kick plate. Each shelf has a lip with a label channel |
| **Hot dog roller grill** ([spec](https://cdn.shopify.com/s/files/1/2304/9095/files/Winco_EHDG-7R.pdf)) | Seven rollers, 58 × 34 × 18 cm `[R]`. Rollers run **left to right**, sausages lie along them. Two heat zones, two knobs, drip tray in front |
| **Mop bucket** ([one](https://outofeden.co.uk/products/kentucky-wheeled-mop-bucket-wringer-25l)) | 20 to 25 litres, four castors, wringer hooks over the back edge with a long side lever. Mop heads weigh 340 to 510 g and hang as thick clumps, not threads |
| **Trench coat** ([reference](https://en.wikipedia.org/wiki/Trench_coat)) | Ten buttons in two rows, belt with D-rings, buttoned shoulder straps, buckled cuff straps, often raglan sleeves `[R]` |
| **Duffel coat** ([reference](https://en.wikipedia.org/wiki/Duffel_coat)) | Three or four toggles in rope or leather loops, a hood that lies on the back, two big patch pockets, neck strap `[R]` |
| **Sodium street lamp** ([spectrum](https://www.lamptech.co.uk/Documents/SO%20Spectral.htm)) | The old low-pressure kind is a single yellow, 589 nm. Under it **no other colour exists**: a blue coat is black `[R]` |

## 4. How it could go wrong

| It looks cheap because | You notice it when | Do this |
| --- | --- | --- |
| Mixed pixel sizes | One prop looks pasted on | 64 texels a unit for building, 128 for people and goods; check with a one-texel checker |
| Everything is evenly lit | Squinting, the shop is one grey | Pools and corners, three to one |
| Texture noise instead of shapes | The wall crawls when the camera moves | Big flat shapes; fewer than one mark in 20 texels |
| Thin things | Rails blink on and off | Nothing under 16 mm |
| Perfect symmetry | People look like chess pieces | Offset feet, one shoulder down, coat open on one side |
| Boxes with labels | You can name the primitive | Crease, crimp, seam, lip, bevel 1 px |
| Things float | No dark line where they touch | Contact shadow, 1 px, baked or drawn |
| Every edge sharp and clean | It looks like a computer drew it | Light edge pixel, broken in two or three places |
| Colour everywhere | Eye has nowhere to land | One hue family, one accent |
| Smooth motion on pixel figures | Limbs shimmer | Step poses, move bodies smoothly |
| Reflection at half size | Doubled pixels in the floor | Same size as the picture |
| Dither on everything | Faces look dirty | Dither gradients only |
| Copies in rows | Shelves look like wallpaper | Turn, push back, remove one |

## 5. Godot 4.8 technique notes

Checked against the installed `4.8-stable` by asking it for its own class list. `[T]`

| Need | In 4.8 | Note |
| --- | --- | --- |
| Low-resolution picture | `Viewport.scaling_3d_mode = SCALING_3D_MODE_NEAREST` exists `[T]` | [Docs](https://docs.godotengine.org/en/4.8/classes/class_viewport.html): use 1/2, 1/3, 1/4. Interface stays sharp. A `SubViewport` gives more control over the camera's leftover fraction |
| Fluorescent tubes | `AreaLight3D` exists, new in 4.7 `[T]` | [Docs](https://docs.godotengine.org/en/4.8/tutorials/3d/lights_and_shadows.html): the most expensive light; one in view costs **every** object. Ignores per-vertex shading |
| Mirror floor | No mirror node. `Camera3D` still has no custom projection `[T]` | `RenderingServer.camera_set_xr_projections` exists `[T]` but is [experimental and breaks sun shadows](https://github.com/godotengine/godot/pull/116424). We do not need it: nothing lives under the floor |
| Who the mirror sees | `Camera3D.cull_mask` on layers `[T]` | Shadows follow it: see below |
| Baked light | `LightmapGI` | [Docs](https://docs.godotengine.org/en/4.8/tutorials/3d/global_illumination/using_lightmap_gi.html): with a Static light, moving things cast no shadow on baked surfaces. Our importer has light baking off |
| Haze | `Environment.volumetric_fog_*`, `FogVolume` `[T]` | [Docs](https://docs.godotengine.org/en/4.8/tutorials/3d/volumetric_fog.html): moving lights leave trails; set their fog energy to 0 |
| Stepped poses | `AnimationMixer.callback_mode_process = MANUAL`, then `advance(1.0 / 12.0)` `[T]` | No frame-rate setting exists on the player |
| Contact shadows | New in 4.8, **sun lights only** `[R]` | No help indoors |

**Correction to the first version of this page.** It said a creature only the mirror can see
would still throw a shadow on the real floor. We tested it and it does not: the picture and the
mirror each draw their own shadow maps, using only what their own camera can see. `[T]`
