# Baseline pictures of the browser version

What Night Shift looked like before the native version, 1920 × 1080, JPEG quality 88. Every
one was looked at before it was kept.

**The two that stand in for the owner's own screenshots** are
[night1-first-customer.jpg](night1-first-customer.jpg) and
[late-night-busy.jpg](late-night-busy.jpg). Use those two for before-and-after.

## Getting one again

```
node docs/native/baseline/take.mjs --shots <driver's shots folder> [name | prefix*]
```

It needs the browser version's own server (`npm run dev`, <http://localhost:5188>) and a test
browser that takes JSON steps on port 5197 (`size`, `inset`, `nav`, `js`, `shot`). About eight
seconds a picture. The address of each is in the tables below, after `http://localhost:5188/`.
Most then have people, dirt or the camera put in place through `window.game`; exactly what is
done is the `js` beside each name in [shots.mjs](shots.mjs), and the short names used there are
explained at the top of [take.mjs](take.mjs).

- `seed=4` in the address fixes who comes, on which bus, wanting what. `?night=N` and `?day=N`
  play the nights before it with a bot first, always the same way, so the shop, the money and
  the friendships are the same every time. Rain, sparks and blinking are not seeded.
- `?look` is the model viewer page. Nothing in it is random: seeds of disguises are in
  `shots.mjs` (10 to 18), strangers are numbered in the picture.
- Any address with `night`, `day`, `fresh` or `bot` in it plays a throwaway save. The four with
  no address use the page’s real save, which has to be empty to begin with; the recipes
  that write to it empty it again afterwards.
- At 1920 × 1080 the browser version draws 640 × 360 and enlarges it three times. The model
  pictures (`px=540`) are drawn at 960 × 540 and enlarged twice.
- `measured.json` is not a picture: widths, heights, depths and shelf places measured from the
  same models, in floor tiles.

## The pictures

### The two that stand in for the owner’s own screenshots

| Picture | What it shows | Address |
| --- | --- | --- |
| [night1-first-customer](night1-first-customer.jpg) | STAND-IN FOR THE OWNER’S FIRST PICTURE. Night 1, the first customer at the counter, the N1 waiting outside. | `?fresh&seed=4` |
| [late-night-busy](late-night-busy.jpg) | STAND-IN FOR THE OWNER’S SECOND PICTURE. A busy late night in the full-size shop: moth, reservoir, pigeons and fossil at the counter, statue and frost waiting for a place, their reflections in the floor. | `?day=14&stop&seed=4` |

### Title

| Picture | What it shows | Address |
| --- | --- | --- |
| [title-new](title-new.jpg) | Title screen with nothing saved. | `(nothing)` |
| [title-continue](title-continue.jpg) | Title screen with a save: the shop behind it is the player’s own. | `(nothing)` |

### The first night

| Picture | What it shows | Address |
| --- | --- | --- |
| [night1-start](night1-start.jpg) | Night 1 as it opens: worn lino the day shift left, nobody here, the first thing the coach says. | `?fresh&seed=4` |
| [night1-look-down](night1-look-down.jpg) | Night 1, bus 3. The first moth is at the counter on a dirty floor, and the coach says where to look. | `?fresh&bot=expert&stop&seed=4` |
| [night1-first-moth](night1-first-moth.jpg) | Night 1. The moment the floor first gives somebody away: time slows to a third for 2.4 seconds and the camera goes down to the reflection. | `?fresh&bot=expert&stop&seed=4` |
| [night1-same-words](night1-same-words.jpg) | Night 1, 2.6 seconds of game time later: the camera is back and the coach asks the question the whole game is about. | `?fresh&bot=expert&stop&seed=4` |

### The eight regulars at the counter, with what the floor shows

| Picture | What it shows | Address |
| --- | --- | --- |
| [regular-moth](regular-moth.jpg) | In play the floor shows whoever is at the counter from their left side, facing the counter: here the near wing with its blue eye, the striped body, the ruff and one antenna. | `?day=8&stop&seed=4` |
| [regular-reservoir](regular-reservoir.jpg) | Standing water with a fish in it, and a lily pad for a hat. The water gives off its own light. | `?day=8&stop&seed=4` |
| [regular-beetroot](regular-beetroot.jpg) | A beetroot from the side: legs, root and leaves, the tail behind, and its eyes just showing at the left edge. The disguise has a leaf sticking out of the hat. | `?day=8&stop&seed=4` |
| [regular-pigeons](regular-pigeons.jpg) | Seven pigeons, one on top of another. The white one is fifth. | `?day=8&stop&seed=4` |
| [regular-frost](regular-frost.jpg) | A lump of frozen snow with crystals on its back. The disguise is in a T-shirt and shorts, and its breath shows. | `?day=8&stop&seed=4` |
| [regular-statue](regular-statue.jpg) | Marble on a plinth, mended with gold, one arm ending at the wrist. | `?day=8&stop&seed=4` |
| [regular-fossil](regular-fossil.jpg) | A small dinosaur’s bones, tail and all, with a museum label on its chest. | `?day=8&stop&seed=4` |
| [regular-signal](regular-signal.jpg) | A radio mast with a television for a head. | `?day=8&stop&seed=4` |

### The eight standing still: disguise above, true form below, four sides

| Picture | What it shows | Address |
| --- | --- | --- |
| [sheet-moth](sheet-moth.jpg) | Moth: what everybody sees (top) and what the floor sees (bottom), from the front, three-quarter, side and back. | `?look&set=decor&nobus&px=540` |
| [sheet-reservoir](sheet-reservoir.jpg) | Reservoir: what everybody sees (top) and what the floor sees (bottom), from the front, three-quarter, side and back. | `?look&set=decor&nobus&px=540` |
| [sheet-beetroot](sheet-beetroot.jpg) | Beetroot: what everybody sees (top) and what the floor sees (bottom), from the front, three-quarter, side and back. | `?look&set=decor&nobus&px=540` |
| [sheet-pigeons](sheet-pigeons.jpg) | Pigeons: what everybody sees (top) and what the floor sees (bottom), from the front, three-quarter, side and back. | `?look&set=decor&nobus&px=540` |
| [sheet-frost](sheet-frost.jpg) | Frost: what everybody sees (top) and what the floor sees (bottom), from the front, three-quarter, side and back. | `?look&set=decor&nobus&px=540` |
| [sheet-statue](sheet-statue.jpg) | Statue: what everybody sees (top) and what the floor sees (bottom), from the front, three-quarter, side and back. | `?look&set=decor&nobus&px=540` |
| [sheet-fossil](sheet-fossil.jpg) | Fossil: what everybody sees (top) and what the floor sees (bottom), from the front, three-quarter, side and back. | `?look&set=decor&nobus&px=540` |
| [sheet-signal](sheet-signal.jpg) | Signal: what everybody sees (top) and what the floor sees (bottom), from the front, three-quarter, side and back. | `?look&set=decor&nobus&px=540` |

### Everybody and everything to build from

| Picture | What it shows | Address |
| --- | --- | --- |
| [goods](goods.jpg) | All 25 things the shop can sell, with their names. | `?look&set=decor&nobus&px=540` |
| [fittings](fittings.jpg) | Every fitting and decoration, empty. | `?look&set=decor&nobus&px=540` |
| [strangers](strangers.jpg) | Sixteen of the ordinary people the game can make up: numbers 1 to 16. | `?look&set=decor&nobus&px=540` |
| [clerk](clerk.jpg) | The clerk above the floor (top) and what the floor shows of the clerk before anything has been handed back (bottom): walking about, holding one thing, holding three, carrying a stock crate, mopping, and from behind. | `?look&set=decor&nobus&px=540` |
| [keepsakes](keepsakes.jpg) | What the floor shows of the clerk, from nothing to everything, in the order the regulars first come in. In play the badge is seldom the last. Shown the right way up. | `?look&set=decor&nobus&px=540` |
| [keepsakes-busy](keepsakes-busy.jpg) | The same reflection at work: standing, walking, holding something, carrying stock, mopping. Top: the seven things without the badge. Bottom: with it. The umbrella and the mittens go where the arms go. Shown the right way up. | `?look&set=decor&nobus&px=540` |
| [line-up](line-up.jpg) | Everybody at one scale, a line every half tile: the clerk, somebody ordinary, and the eight as they come in (top) and as they are (bottom). | `?look&set=decor&nobus&px=540` |

### The floor

| Picture | What it shows | Address |
| --- | --- | --- |
| [floor-1-dirty](floor-1-dirty.jpg) | Dirty: nothing shows, not even that something is being hidden. | `?day=8&stop&seed=4` |
| [floor-2-clean-dry](floor-2-clean-dry.jpg) | Mopped, then dried: plain, but soft at the edges. | `?day=8&stop&seed=4` |
| [floor-3-clean-wet](floor-3-clean-wet.jpg) | Just mopped, still wet: sharp. As plain as this floor ever shows anybody. | `?day=8&stop&seed=4` |
| [floor-tier-0-lino](floor-tier-0-lino.jpg) | Floor upgrade 0 of 3, lino, mopped and nearly dry. | `?day=8&stop&seed=4` |
| [floor-tier-1-tile](floor-tier-1-tile.jpg) | Floor upgrade 1 of 3, tile, mopped and nearly dry. | `?day=8&stop&seed=4` |
| [floor-tier-2-terrazzo](floor-tier-2-terrazzo.jpg) | Floor upgrade 2 of 3, terrazzo, mopped and nearly dry. | `?day=8&stop&seed=4` |
| [floor-tier-3-marble](floor-tier-3-marble.jpg) | Floor upgrade 3 of 3, marble, mopped and nearly dry. | `?day=8&stop&seed=4` |

### What the night does

| Picture | What it shows | Address |
| --- | --- | --- |
| [bus-coming](bus-coming.jpg) | A bus pulling in, 2.1 seconds into its 3.4. | `?night=9&stop&seed=4` |
| [bus-open](bus-open.jpg) | Doors open, passengers getting off, the pavement telling on them too. | `?night=9&stop&seed=4` |
| [power-cut](power-cut.jpg) | A power cut: red battery light, the machine lamps out, only the street and the bus still lit. The rules say the floor shows nothing now (sight 0.00), but the picture still does, only dimmer, and the reservoir as bright as ever. See the end of FEATURE_PARITY.md. | `?day=8&stop&seed=4` |
| [tube-out](tube-out.jpg) | One strip light out, the one over the customers (x 3, z 2): that side of the shop is a little darker, and in the floor the dead tube is a dull bar where the others are white. As with the power cut, the rules say a floor without light shows nothing, and the picture shows it anyway. | `?day=8&stop&seed=4` |
| [stranded](stranded.jpg) | Missed the bus: they sit down on the bench with their patience over their head. | `?day=8&stop&seed=4` |
| [helper-mop](helper-mop.jpg) | Looked after once the bus had gone, a reservoir does the floor until morning. | `?day=8&stop&seed=4` |
| [helper-stock](helper-stock.jpg) | Looked after once the bus had gone, a moth keeps the shelves full. | `?day=8&stop&seed=4` |
| [dawn](dawn.jpg) | Dawn on night 9: the last sixteen seconds, for tidying up. | `?night=9&stop&seed=4` |
| [lights-out](lights-out.jpg) | After closing: the strip lights go off one by one behind the receipt (the receipt is hidden here). | `?night=9&stop&seed=4` |

### The eight incidents

| Picture | What it shows | Address |
| --- | --- | --- |
| [incident-moth](incident-moth.jpg) | Moth and candles: up to the nearest strip light, which breaks at 1.2 seconds. | `?day=8&stop&seed=4` |
| [incident-reservoir](incident-reservoir.jpg) | Reservoir and fizzy drink: it comes apart into a wide, spotless puddle. | `?day=8&stop&seed=4` |
| [incident-beetroot](incident-beetroot.jpg) | Beetroot and pickled onions: runs about, dropping soil. | `?day=8&stop&seed=4` |
| [incident-pigeons](incident-pigeons.jpg) | Pigeons and fizzy drink: seven separate pigeons, and the shelves with them. | `?day=8&stop&seed=4` |
| [incident-frost](incident-frost.jpg) | Frost and coffee: stamps, and the floor freezes round it for 34 seconds. | `?day=8&stop&seed=4` |
| [incident-statue](incident-statue.jpg) | Statue and pickled onions: dust, then fifteen seconds of not moving at all. | `?day=8&stop&seed=4` |
| [incident-fossil](incident-fossil.jpg) | Fossil and superglue: a roar that costs the bus eight seconds and three things off the shelves. | `?day=8&stop&seed=4` |
| [incident-signal](incident-signal.jpg) | Signal and water: sparks, just before the whole street goes dark for nine seconds. | `?day=8&stop&seed=4` |

### The day screen

| Picture | What it shows | Address |
| --- | --- | --- |
| [day-shelves](day-shelves.jpg) | Before night 3, Shelves: who is coming (faces for those served before, a dark shape and “Somebody new” for the rest), the bonus terms, what is needed and not out yet, what is on the shelves. The tip at the bottom shows up to night 3. | `?day=3&stop&seed=4` |
| [day-fittings](day-fittings.jpg) | Before night 9, Fittings: things to put goods on first, then things to make the shop nicer. | `?day=9&stop&seed=4` |
| [day-fittings-2](day-fittings-2.jpg) | The same list scrolled to the end. | `?day=9&stop&seed=4` |
| [day-kit](day-kit.jpg) | Before night 9, Improvements. | `?day=9&stop&seed=4` |
| [day-look](day-look.jpg) | Before night 9, Look: floors, walls, and colours. | `?day=9&stop&seed=4` |
| [day-look-2](day-look-2.jpg) | The same tab scrolled to the end: counter, apron, and the sign outside. | `?day=9&stop&seed=4` |
| [day-inspect](day-inspect.jpg) | One shelf clicked: move, turn, sell, and everything that could stand on it. | `?day=9&stop&seed=4` |
| [day-place](day-place.jpg) | Placing a new fitting: a see-through copy on a green patch with the tiles it needs, and the price on the button. | `?day=9&stop&seed=4` |
| [day-refused](day-refused.jpg) | The same held over the doorway: the patch goes red and the panel says why not. | `?day=9&stop&seed=4` |

### Things on paper and cards

| Picture | What it shows | Address |
| --- | --- | --- |
| [note-first](note-first.jpg) | Odete’s first note, over night 1. | `(nothing)` |
| [notebook](notebook.jpg) | The notebook before night 9. | `?day=9&stop&seed=4` |
| [pause](pause.jpg) | Pause, in the middle of night 9. | `?night=9&stop&seed=4` |
| [settings](settings.jpg) | Settings from the title screen. | `(nothing)` |
| [receipt](receipt.jpg) | The receipt at the end of night 9, played by the expert bot. | `?night=9&bot=expert&stop&seed=4` |
| [keepsake](keepsake.jpg) | A keepsake handed over: the coat is off, the picture has gone in close, and 1.3 seconds later the card comes up. | `?day=8&stop&seed=4` |
| [keepsake-badge](keepsake-badge.jpg) | The last one, the name badge, asks for a name. | `?day=9&stop&seed=4` |
| [badge-night](badge-night.jpg) | The rest of the night after the badge: everything handed back shows on the clerk above the floor as well, until the next scene is set up. | `?day=14&stop&seed=4` |

### The last bus and the two endings

| Picture | What it shows | Address |
| --- | --- | --- |
| [last-bus](last-bus.jpg) | All eight things found: one more bus, NOT IN SERVICE. | `?night=14&stop&seed=4` |
| [last-bus-outside](last-bus-outside.jpg) | The one time the clerk can go out of the door. | `?night=14&stop&seed=4` |
| [ending-left](ending-left.jpg) | Got on: the shop from outside, with nobody in it. | `?night=14&stop&seed=4` |
| [ending-left-name](ending-left-name.jpg) | Got on, further into the lines. The picture keeps pulling back. | `?night=14&stop&seed=4` |
| [ending-stayed-1](ending-stayed-1.jpg) | Stayed: the bus has gone. | `?night=14&stop&seed=4` |
| [ending-stayed-2](ending-stayed-2.jpg) | Stayed: out on the clean floor, and there is somebody in it. | `?night=14&stop&seed=4` |
| [ending-stayed-3](ending-stayed-3.jpg) | Stayed: the reflection waves. Nobody above the floor does. | `?night=14&stop&seed=4` |
