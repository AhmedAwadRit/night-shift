# Reference board

What other games and real objects teach us, turned into instructions for this camera.
Nothing here is ours to copy: links only, no outside pictures in the repository.

**Find your part.** Everybody: [the smallest mark that shows](#the-camera-in-drawn-pixels),
[why it looks cheap](#4-how-it-could-go-wrong).

| You make | Read |
| --- | --- |
| People, clothes | [characters](#characters), [clothing](#clothing), [how coats are cut](#clothes) |
| Creatures | [creatures](#creatures), [animation](#animation) |
| Products | [products](#products), [on the counter](#on-the-counter) |
| Shop and fittings | [interior](#interior), [walls, floor and fittings](#walls-floor-and-fittings), [on the counter](#on-the-counter) |
| Street and bus | [exterior and bus](#exterior-and-bus), [outside](#outside) |
| Light, floor, picture | [the numbers](#the-numbers-in-one-table), [lighting](#lighting), [pixel rendering](#pixel-rendering), [wet floor](#wet-floor-and-reflections), [Godot 4.8](#5-godot-48-technique-notes) |
| Interface, title | [interface](#interface), [title screen](#title-screen), [Papers, Please](#papers-please), [Coffee Talk](#coffee-talk) |
| Sound | [sound](#sound), [Dredge](#dredge) |

**How sure is it?** `[M]` measured by us, on official store screenshots or on our own pictures.
`[S]` seen in those or in the linked photographs. `[R]` read in the linked source. `[T]` tested in our own copy of Godot 4.8.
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

**The smallest painted mark that always shows** `[T]`, tested in Godot 4.8 with our texture settings:

| Texture | Paint it at least | What happens to smaller marks |
| --- | --- | --- |
| 64 texels a unit: building, big fittings | **2 × 2 texels**, starting on an even texel | One texel: a third are missing on faces turned to us, all are faint on tops and sides |
| 128 texels a unit: people, creatures, products | **4 × 4 texels**, starting on a multiple of four | One texel: gone on tops and sides. Two or three: a third weak or missing in front, all faint on tops and sides |

Both are 3 cm on the object. It decides buttons, eyes, buckles, screws and price digits. Anything
finer is for the title screen only.

## The numbers in one table

| Game | Picture is drawn at | Person tall | Middle brightness (0 to 255) | Brighter than 160 | Darker than 20 | Colour in one hue family |
| --- | --- | --- | --- | --- | --- | --- |
| Crow Country | 416 × 234 | 100 px | 26 | 3% | 43% | 96% |
| SIGNALIS | 640 × 360 | 77 to 82 px | 18 | 2% | 56% | 88% |
| Mouthwashing | 640 × 360 | close-ups | 22 | 1% | 52% | 82% |
| Paratopic | 675 × 379 | first person | 36 | 1% | 18% | 92% |
| The Closing Shift | full resolution | first person | 15 | 11% | 61% | 55% |
| The Convenience Store | full resolution | first person | 61 | 17% | 27% | 63% |
| Dredge | full resolution | | 55 | 1% | 1% | 86% |
| Dave the Diver | mixed | | 34 | 2% | 31% | 81% |
| **Ours today, `docs/night.jpg`** | about 540 lines | 100 px | **113** | **27%** | **8%** | **45%, and 39% in a second** |

`[M]` Averages over two to six night or indoor store screenshots each. Hue family means a
60° slice of the colour wheel. Masking out our speech bubbles and interface changes nothing.

**What it says.** In the middle of the range our picture is two to seven times brighter than every
reference, and it spends its colour evenly on two hues. The floor is its largest bright surface.
Empty patches of the original's floors, first colours of each `[M]`:

| Floor | Middle brightness | Brighter than 160 | Warm share of its colour | From light to dark |
| --- | --- | --- | --- | --- |
| Lino | 148 | 0% | 0% | 19 |
| Checker | 91 | 34% | 0% | 90 |
| Terrazzo | 158 | 31% | **36%** | 70 |
| Rosette | 139 | 36% | **25%** | 95 |
| Marble | 140 | 3% | 0% | 26 |

So every floor is brighter than the whole picture should be. Checker, terrazzo and rosette have so
strong a pattern that whoever stands on it has to compete `[I]`, and two of them use up the orange
that is meant to say "the bus, the apron, this needs you". Lino and marble are the model: two close
values and nothing else.

## 1. The games

Each has: what we want, how it is done, what stays theirs.

### Crow Country
[Store](https://store.steampowered.com/app/1996010/) ·
[interview on how it was made](https://www.kakuchopurei.com/?p=207273)
- **Want: density at the edges, calm in the middle.** The lounge has some sixty separate things in
  it by our count, ten on the mantelpiece alone. All of them hug the walls and furniture. The floor
  stays one big readable shape. `[S]`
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
- **Want: night that is dark and never black.** One or two pixels in a hundred are darker than
  20, even at midnight. The dark is a colour. `[M]`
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
   mouth is one to three pixels. In paint, each of those pixels is 4 × 4 texels. Change the brow line to change the mood.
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
3. Fixings are single light pixels: buttons 1 px, toggles 3 × 1, buckles 3 × 2, eyelets 1. Paint
   each at least 4 texels across or it blinks. Eight to twenty a person. This is how SIGNALIS makes
   black clothes readable.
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
2. Quiet the floor pattern: two close values no more than 30 apart, joints one step darker, warm
   colour under 10%. Checker, terrazzo and rosette break this today.
3. Every fitting shows how it is held up: feet, castors, brackets, screws, a cable to a socket.
4. Put a 1 px light line on every edge that catches the tubes and a 1 px dark line under
   everything that sits on something.
5. Repeat, then break: nine straight labels and one handwritten.
6. Stories in threes: mug, note, cushion. Never a single symbolic object under a spotlight.

### Exterior and bus
1. The bus is panels: rain gutter, skirt flaps, rubber wheel-arch edge, window rubber, door leaves.
   Front door ahead of the front wheels, exit door between the axles.
2. Lamps make pools about 6 m across with real darkness between them.
3. The far side of the road is shapes at two values only.
4. Wet road: reflections stretch **towards the camera**, three to five times as long as wide. In the
   thin film only lamps, signs and lit windows are strong enough to show.
5. Bus windows are the warmest, brightest things outside. Put people-shapes behind them.

### Lighting
1. Targets for the play picture with the interface hidden: **middle brightness 45 to 65, 5% to 10%
   brighter than 160, 20% to 35% darker than 20** with the dark outside included. `[I, from the table]`
2. Three quarters of all colour in teal to mint. Orange and amber under 15%. Red under 2%.
3. Pools under tubes with a visible fall-off between them. Corners a third as bright as pools.
4. Fittings light themselves: fridge, grill, coffee machine, till display.
5. One shadow direction reads as truth. Let one or two tubes cast shadows; the rest only fill. Area
   lights are the expensive part ([costs](#what-ceiling-lamps-cost)).
6. Faces and products must stay above 90 wherever a customer or the clerk can stand.

### Pixel rendering
1. One pixel size everywhere: people, floor, rain, sparks, mirror. The mirror picture is the same
   size as the main one, or its pixels double.
2. Dither only between neighbouring ramp steps and only in large soft gradients: floor falloff,
   sky, fog. Never on faces, labels or the interface.
3. No built part thinner than 20 mm: rails, wires, aerials. No painted mark smaller than 3 cm.
4. Judge at 540 lines enlarged. Never in Blender's window. (Crow Country's whole method.)
5. The camera is never still in play, because it leans after the clerk. Snap it to whole pixels or
   every edge crawls all night ([measured](#how-still-the-pixels-are)).
6. A surface is three or four neighbouring steps of one ramp, plus one light edge. More steps read as
   a photograph, fewer as a toy. `[I]`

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
5. The camera stands in the street 5° above level. Down there real wet ground mirrors over half of
   what is behind it, so a full-strength reflection of the shop is true, not an effect.
6. This is the only view that sees north faces: finish the front of the shop, the backs of the
   window shelves, the bus stop, and everybody's other side.

### Sound
1. Inside: tube hum, fridge compressor starting and stopping, rain as a muffled layer, a clock.
2. Take a layer away when it goes strange. Do not add one.
3. Outside opens with the door: rain gets its high notes back.
4. Footsteps belong to who they really are, but only once the floor has shown it. Before that they
   are shoes.
5. The bus is heard before it is seen: engine idling, door hiss, then steps on wet ground. `[I]`
6. Each kind of product has its own pick-up sound: can, bag, glass, card, paper. `[I]`

## 3. How the real things are built

**Our own sizes in `TEAM_BRIEF.md` win.** These are for proportion and for parts. Dimensions are
`[R]`, looks are `[S]` from the linked photographs, the rest is marked. `px` is width × height in
the play camera for something facing south.

### Outside

| Thing | What a modeller would get wrong |
| --- | --- |
| **City bus, 1970s to 80s.** [MAN SL 200](https://de.wikipedia.org/wiki/MAN_SL_200), [an orange one](https://www.flickr.com/photos/96705822@N07/17498148712), [Mercedes O 305, inside too](https://de.wikipedia.org/wiki/Mercedes-Benz_O_305) | 11.0 to 11.3 × 2.5 × 3.0 m. **The front door is hard against the front corner, ahead of the wheels.** The second door is between the axles. Each door is two leaves, each leaf one tall round-cornered pane in black rubber. The destination box sits in a dome in the front of the roof, with a small one on the roof edge a little behind the front door. Windscreen nearly upright, in two halves, reaching lower than the side windows. Round headlamps, smaller round fog lamps in the bumper, orange indicators on the corners, black mirrors hanging from the top corners. Long tail behind the rear wheels, where the engine is |
| **Inside the bus** (same links) | Seats in pairs with a black padded roll along the top. Steel poles run from the seat backs into rails on a curved white ceiling. Boxes over the wheels with seats on them. Driver's wheel is big and nearly flat |
| **Lisbon's orange.** [Carris museum](https://museu.carris.pt/wp-content/uploads/2021/03/Newsletter-number-17_February-of-2021.pdf), [photos](https://showbus.com/gallery/foreign/port/carrissd.htm) | Orange came in 1975 with new Volvos, later MAN and Iveco `[R]`. Lighter roof, darker skirt or bumper. Borrow the idea, not the operator's name, crest or livery |
| **Bus shelter.** [Photos](https://en.wikipedia.org/wiki/Bus_stop) | About 3.9 × 1.4 × 2.3 m, 220 × 120 px (from a council drawing that has since gone offline). Square posts. The thin roof hangs over **towards the kerb**. The glass stops short of the ground and of the roof. Narrow bench fixed to the back posts, timetable in one bay |
| **Departure board.** [Flip-disc](https://en.wikipedia.org/wiki/Flip-disc_display) | Discs with clipped corners, yellow-green one side, matt black the other. Built from blocks with a gap between them. Faults are stuck dots, not flicker. Make a dot 2 px with a 1 px gap `[I]` |
| **Street lamp.** [Sodium](https://en.wikipedia.org/wiki/Sodium-vapor_lamp) | The old low-pressure kind is one yellow, 589 nm. **No other colour exists under it**: a red car and a black car look the same `[R]`. Paint coats out there in amber to black |
| **Wet road.** [Why wet things look wet](https://seblagarde.wordpress.com/2013/03/19/water-drop-3a-physically-based-wet-surfaces/) | Rough, porous things (tarmac, kerb, concrete, cloth, card) go **darker and shinier**. Smooth ones (paint, glaze, metal, glass) only gain highlights `[R]`. From the play camera real water mirrors about 4%, so only lamps and lit windows show. From the title camera it is about 58%, so everything does (computed) |
| **Shop from the street at night.** [Photo](https://en.wikipedia.org/wiki/Convenience_store) | Light strips outline the window. Somebody in the doorway is a pure silhouette. Crates stand on the pavement |
| **Lisbon kiosk.** [Description](https://www.portugal.com/history-and-culture/the-iconic-quiosques-of-lisbon-history-culture-and-how-residents-can-get-a-60-discount) | Six-sided, domed, Art Nouveau `[R]`. A small Iberian market has a shutter box and guide rails at every opening, a folding awning, a step and a sticking-out light-box sign `[I]`. **We found no good night photograph of one** |

### Walls, floor and fittings

| Thing | What a modeller would get wrong |
| --- | --- |
| **Azulejo.** [14 × 14 × 0.8 cm](https://luisa-paixao.com/en-ch/products/azulejo-padrao-14x14cm-8) | 8 × 7 px. The pattern only closes over **several tiles** `[R]`, usually four, and a border course finishes the top `[I]`. Joints are 1 to 2 mm: one slightly darker px at most, never a white grid |
| **Metro tile.** [Paris, 7.5 × 15 cm, bevelled](https://www.ratp.fr/en/discover/heritage/friezes-metro) | 8 × 4 px, and those 4 px are the whole tile: one light (top bevel), two flat, one dark (lower bevel and joint) `[I]` |
| **Terrazzo.** [Photos](https://en.wikipedia.org/wiki/Terrazzo) | Large panels split by thin metal strips. Chips are smaller than a drawn pixel, so it reads as **one flat tone with a sparse speckle**. The original's chips are about 13 px, the length of a hand `[M]` |
| **Gondola shelving.** [Slots](https://displaycentre.co.uk/?p=30923), [photo](https://www.flickr.com/photos/38425817@N00/271683094), [price label](https://www.flickr.com/photos/28832703@N00/4209700241) | Uprights slotted every 50 mm. Shelves 37 cm deep on a **deeper 47 cm base** with a kick plate. Bays 1.0 or 1.25 m. A coloured price rail runs the full length of every shelf |
| **Glass-door fridge.** [True GDM-23](https://s3.amazonaws.com/zcom-media/sites/a0i0L00000VH4TSQA1/media/mediamanager/True_Refrigeration_GDM-23-HC_TSL01_Spec_Sheet.pdf), [SKOPE](https://s3.amazonaws.com/zcom-media/sites/a0i0L00000VH4TSQA1/media/mediamanager/SKOPE_BME600N-AC_Spec_Sheet.pdf) | 69 to 74 cm wide, 2.0 to 2.2 m high. Five or six **wire** shelves, bottles in straight columns front to back, a price tag on every rail. Lit sign above, thick frame, full-height handle, machinery grille at the foot `[I]` |
| **Ice cream freezer.** [Elcold Focus 131](https://ceonline.co.uk/elcold-focus-131-eco-design-sliding-curved-glass-lid-chest-freezer-66l.html) | 130 × 65 × 85 cm. Two curved lids that **slide over each other**, so one always overlaps. Coloured trim round the rim, light inside, castors, so a dark gap underneath. Hanging wire baskets `[I]`. We look down into it: spend on what is inside |
| **Roller grill.** [Spec](https://cdn.shopify.com/s/files/1/2304/9095/files/Winco_EHDG-7R.pdf) | Seven rollers, 58 × 34 × 18 cm. Rollers run **left to right** and the sausages lie along them. Two heat zones, so two knobs. Drip tray |
| **Filter coffee machine.** [Bravilor Novo](https://business.ringtons.co.uk/?p=15909) | 21 × 39 × 42 cm: **narrow and deep**. From the side it is a C: tank at the back, filter holder hanging over the jug. Two hotplates, one at the foot and one **on top** with the second jug. 1.7 litre glass jugs |
| **Bean-to-cup machine.** [WMF 1100 S](https://www.wmf-coffeemachines.com/en_us/products/fully-automatic-coffee-machines/wmf-1100-s/specs/) | 33 × 56 × 50 cm. Clear bean hopper on top, one spout block that slides, grille tray. Its touch screen is recent; ours should have a column of buttons, each with its own light `[I]` |

### On the counter

| Thing | What a modeller would get wrong |
| --- | --- |
| **Electronic till.** [Photo: "Moderncashregisters"](https://en.wikipedia.org/wiki/Cash_register) | A plastic wedge: sloping keys in front, a hump behind with the display and the paper roll. It stands on a separate, **wider steel drawer**. A second display faces the customer. The row in that museum has a mustard one and an orange one, so an orange till is true to its time |
| **Card terminal.** [Photos](https://en.wikipedia.org/wiki/Payment_terminal) | Old: flat slab, green two-line display, swipe slot down the right side. Handheld: a bulge at the top for the paper roll, bottom keys red, yellow, green, and the card sticks out of the **bottom** end |
| **Receipt printer.** [Epson TM-T88V](https://shop.delfi.com/wp-content/uploads/2021/06/Epson-TM-T88V-Series-datasheet.pdf) | 15 × 20 × 15 cm, nearly a cube, 8 × 8 px. Roll 8 cm wide. Paper comes out of the **top**, through a toothed bar, and curls back `[I]` |
| **Mop and bucket.** [The Spanish *fregona*](https://es.wikipedia.org/wiki/Fregona), [photo](https://en.wikipedia.org/wiki/Mop) | **Not the American bucket on wheels with a lever press.** One oval plastic bucket, no wheels, with a cone-shaped basket moulded into one end of the rim (1964 `[R]`). Push the mop in and twist. The head is thick strips of cloth in a round plastic cap, on an aluminium tube with a coloured collar. Make the tube 30 mm or it blinks |

### Clothes

| Thing | What a modeller would get wrong |
| --- | --- |
| **Yellow raincoat.** [Photos](https://en.wikipedia.org/wiki/Raincoat) | Seams run from neck to armpit, so the shoulder is **one soft slope with no corner**. Thick cords at the hood, slanting pocket flaps, press studs under a strip. The cloth is stiff: a few long sharp planes, not many folds. Straight hem |
| **Parka.** [Photos](https://en.wikipedia.org/wiki/Parka) | A strip covers the zip. The fur edges the hood, which lies on the shoulders like a collar. Knitted cuffs sit **inside** the sleeve |
| **Duffel coat.** [Photos](https://en.wikipedia.org/wiki/Duffel_coat) | A **second layer of cloth over the shoulders** with a straight stitched edge across the chest. Three or four dark toggles, each loop ending in a stitched patch on both sides. Hood lies back as a thick roll showing its lining. Big flapped pockets. Boxy, no waist |
| **Trench coat.** [Photos](https://en.wikipedia.org/wiki/Trench_coat) | Ten buttons in two columns. A loose flap on **one** shoulder only. Shoulder straps buttoned at the neck end, belt with a buckle, cuff straps about 6 cm above the cuff. Wide lapels, flared hem |
| **Bib apron.** [Photos](https://en.wikipedia.org/wiki/Apron) | Straight-topped bib about 28 cm wide. The waist tie **gathers the cloth above and below it**. From our camera the neck strap and the knot behind show more than the front |
| **Sun visor.** [Photo](https://en.wikipedia.org/wiki/Visor) | An open band **with no top**: we look straight down at hair inside a ring. The brim curves down at the sides and has a bound edge |

## 4. How it could go wrong

| It looks cheap because | You notice it when | Do this |
| --- | --- | --- |
| Mixed pixel sizes | One prop looks pasted on | 64 texels a unit for building, 128 for people and goods; never mixed on one object |
| Everything is evenly lit | Squinting, the shop is one grey | Pools and corners, three to one |
| Texture noise instead of shapes | The wall crawls when the camera moves | Big flat shapes; fewer than one mark in 20 texels |
| Thin things | Rails blink on and off | Nothing built under 20 mm |
| Marks too small to be sampled | Buttons and eyes come and go as the camera leans | 2 texels at 64 a unit, 4 at 128 |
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

Checked against the installed `4.8-stable`. `[T]` means we ran it. The shared
`native/view/stage/stage.gd` already has the low picture, the mirror and the layers; notes about
it are about its first version.

| Need | Do this | Know this |
| --- | --- | --- |
| **Low picture, whole pixels** | `SubViewport` at about 540 lines with 1 px of margin all round, enlarged by a whole number, nearest sampling. In `stage.gd` | Offer **Exclusive Fullscreen**. On Windows ordinary Fullscreen is 1 px short and can drop to a smaller factor `[R]` ([docs](https://docs.godotengine.org/en/4.8/tutorials/rendering/multiple_resolutions.html)) |
| **Stable pixels while the camera moves** | Round the camera's place to whole drawn pixels along its own right and up. Slide the finished picture by what is left over | Measured below. [Example project](https://github.com/voithos/godot-smooth-pixel-camera-demo), made for 4.1 |
| **Mirror floor** | Second camera: height negated, pitch negated, same lens, **same size**, read upside down. Works in stock 4.8 `[T]`. In `stage.gd` | There is no mirror node and `Camera3D` takes no custom projection `[T]`. The [experimental way](https://github.com/godotengine/godot/pull/116424) breaks sun shadows `[R]`. We do not need it: nothing lives under the floor |
| **Creatures only the floor shows** | A layer that only the mirror's camera sees | They leave **no** shadow on the real floor `[T]`: each view draws its own shadow maps |
| **Hard shadows** | `positional_shadow/soft_shadow_filter_quality = 0` and light size 0 | Default is soft `[T]`. Contact shadows are new in 4.8 but only for sun lights `[R]`: indoors, paint the dark line |
| **Baked light** | Bake the street, or nothing. Shelves move and the shop grows | With a Static light, moving things cast no shadow on baked surfaces `[R]` ([docs](https://docs.godotengine.org/en/4.8/tutorials/3d/global_illumination/using_lightmap_gi.html)). If you bake, turn off `lightmap_gi/use_bicubic_filter`: it is on by default `[T]` and blurs the texels |
| **Dither, few colours** | Last step, at drawn size, before enlarging. 4 × 4 Bayer, no stronger than one ramp step, gradients only. Step colours to 32 levels a channel rather than to a fixed palette `[I]` | Tie the pattern to the snapped camera, not the window `[R]`. Ready-made, MIT: [ordered dithering](https://godotshaders.com/shader/arbitrary-color-reduction-ordered-dithering/). Its palette mode picks by brightness, not nearest colour `[R]`, so orange and teal of equal brightness would come out the same |
| **Rain on glass** | A drop is 1 to 2 px here. Paint a loop of drops and runs, step it 8 to 12 times a second, let each shift what is behind by one whole pixel `[I]` | Ready-made, CC0, for a window: [Raindrops glass](https://godotshaders.com/shader/raindrops-glass/). [Rain on Glass](https://godotshaders.com/?p=13124) says MIT, but it is for the whole screen, and a search result traces it to somebody else's Shadertoy work: ask the lead first |
| **Wet asphalt** | Darken and smooth the rough surfaces only. Puddles from noise with a hard edge. Lamp streaks: read the mirror picture at 3 to 5 places straight up the screen and keep the brightest `[I]` | In the original the puddles read the same mirror, so **they show the truth outside too** (`src/view/floor.ts`, line 145). Lead's decision: keep it or not |
| **Haze** | A dithered quad or cone in front of each street lamp `[I]`. The docs call quads the cheaper way `[R]` | [Volumetric fog](https://docs.godotengine.org/en/4.8/tutorials/3d/volumetric_fog.html) has 64 × 64 × 64 cells by default `[T]`. Thin volumes flicker, and moving lights leave trails unless `light_volumetric_fog_energy` is 0 `[R]` |
| **Stepped poses** | `callback_mode_process = ANIMATION_CALLBACK_MODE_PROCESS_MANUAL`, add up the time, call `advance(1.0 / 12.0)` each time a twelfth has passed. Move the body every frame | The player has no frame-rate setting `[T]`. Face swaps are discrete tracks: on an `AnimationPlayer` they lose to continuous ones in a blend unless `callback_mode_discrete` is DOMINANT `[R]` ([docs](https://docs.godotengine.org/en/4.8/classes/class_animationmixer.html)) |

### What ceiling lamps cost

`[T]` Six lamps, a small test shop, eight people walking, 960 × 540, AMD Radeon Pro 5500M.
Milliseconds, middle of six shuffled rounds. Compare the rows; this is not a budget.

| Six lamps | Picture | Mirror | Shadow triangles |
| --- | --- | --- | --- |
| Spots, no shadows | 0.91 | 0.71 | none |
| Spots, two with shadows | 1.04 | 0.80 | 8,184, twice |
| Spots, all with shadows | 1.30 | 0.97 | 27,576, twice |
| Spots, all with shadows, none in the mirror | 1.28 | 0.72 | 27,576, once |
| Omnis, two with shadows | 1.31 | 1.05 | 12,048, twice |
| **Area lights, no shadows** | **3.17** | **1.44** | none |
| **Area lights, all with shadows** | **4.92** | **2.68** | 33,096, twice |

- Each area light adds about 0.4 ms to the picture. Six shadowed spots cost less than **two**
  shadowed area lights (1.30 against 2.03). The [docs](https://docs.godotengine.org/en/4.8/tutorials/3d/lights_and_shadows.html)
  say why: one area light in view costs every object `[R]`.
- While anybody moves, the mirror draws every shadow a second time. Setting the mirror's
  `positional_shadow_atlas_size` to 0 stops that. The price: no shadows inside the reflection.
- `stage.gd` gives every tube a shadowed area light, four in the small shop and six in the big
  one. Try spots for most of them and compare the two pictures before paying for it.

### How still the pixels are

`[T]` In a test shop of plain boxes, sliding the camera 4 px in quarter steps changed **2.8%** of the
pixels in the middle of the picture at each step. Snapped to whole pixels, **0.2%**. It cannot reach zero: in perspective, things nearer or farther than the
target still drift by up to a third of a pixel (computed). Turning and zooming cannot be snapped,
so cut, or do them quickly.

This matters every second, not only in camera moves: in play the camera leans after the clerk,
by 12% of their walk sideways and 14% in depth (`wantShot` in `src/game.ts`). `stage.gd` does not
snap yet: `_shift` is always zero.

### Not tested

Stepped poses running, fog at this resolution, rain on glass, `SCALING_3D_MODE_NEAREST`, and how
spots and area lights compare to the eye.

**Correction.** The first version of this page warned that hidden creatures would throw shadows on
the real floor. That was wrong; see the table.
