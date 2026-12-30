# Task board

Who is doing what. The lead keeps this page; everybody else reports to the lead.
Statuses: **running**, **delivered** (work is in, not yet judged), **accepted** (looked at
and good enough), **sent back**, **next**. Last brought up to date on 30 December, 17:40.

## Foundations

| Work | Owner of | Status |
| --- | --- | --- |
| Feature matrix (370 rows), event map, character and creature facts, 79 baseline pictures | `docs/native/FEATURE_PARITY.md` and friends | accepted |
| What to do about the 27 faults it found | [DECISIONS.md](DECISIONS.md) | decided |
| The rules in GDScript, proven against 290 recorded nights; saves, 400 damaged ones tried | `native/sim`, `native/data` | delivered |
| Tools and skills from section 6 of the specification | `docs/native/TOOLS.md`, `ASSET_LICENSES.md` | accepted |
| Visual references and technique notes | `docs/native/REFERENCE_BOARD.md` | accepted |
| Sound: carried over, deepened, played by Godot | `audio`, `native/audio` | running: being packed into banks |

## Visual benchmark

Nothing below counts as settled until somebody who did not make it has looked at it and it
holds up (target 8.5 of 10, nothing critical under 7).

| Work | Owner of | Status |
| --- | --- | --- |
| Light, pixel rendering, mirror floor, weather, viewer, benchmark scene | `native/view/stage`, `native/shaders` | running: performance, last views |
| Shared body and rig, the clerk, the Moth's parka | `art/people` | running: apron, face |
| The Moth | `art/creatures` | running: last notes |
| Counter and till, wire rack, glass fridge, crate, trolley, back bar | `art/fixtures` | running: last notes |
| Interface: design system, night, day, title, all screens | `native/ui` | running: tests |
| Products: all 25 | `art/products` | delivered; last polish running |
| Animation: clerk and customers, the puppet | `art/anim`, `native/view/bodies` | running |
| Independent review of the benchmark | | next, when the eight products are in |

## The program

| Work | Owner of | Status |
| --- | --- | --- |
| Modes, choreography, input, settings, coach, story | `native/game` | running |
| Room, goods, guests, street, effects on the stage | `native/view/world.gd` and its folders | running |
| Independent play-through, story check, saves, input, sound, native launch | | waiting |

## After the benchmark

| Work | Status |
| --- | --- |
| Floors, walls, shopfront, sliding door, stockroom door, ceiling | running |
| Seven more disguises, the endless strangers, the clerk's empty apron and eight keepsakes | follows the clerk |
| Seven more true forms | follows the Moth |
| Fifteen more fittings, decorations | next, for a second fittings artist |
| Street, shelter, bus stop, the bus inside and out | next |
| Logo, title picture "The Last Bus", idle events, move into the shop | running: logo first |
| Full animation set, hand contact, mop on floor | waiting |
| Performance, resolutions, display modes | waiting |
| Before and after pictures, handover | waiting |
