# Task board

Who is doing what. The lead keeps this page; everybody else reports to the lead.
Statuses: **running**, **delivered** (work is in, not yet judged by somebody else), **accepted**
(looked at and good enough), **sent back**, **next**. Last brought up to date on 1 January 2027, 01:00.
At most four specialists work at once: the owner wants the processor to rest.

## Foundations

| Work | Where | Status |
| --- | --- | --- |
| Feature matrix (370 rows), event map, character and creature facts, 79 baseline pictures | `docs/native/FEATURE_PARITY.md` and friends | accepted |
| What to do about the 27 faults it found | [DECISIONS.md](DECISIONS.md) | decided |
| The rules in GDScript, the same as the browser's over 290 recorded nights; saves, 400 damaged ones tried | `native/sim`, `native/data` | accepted |
| Tools and skills from section 6 of the specification | `docs/native/TOOLS.md`, `ASSET_LICENSES.md` | accepted |
| Visual references and technique notes | `docs/native/REFERENCE_BOARD.md` | accepted |

## The picture

Nothing here counts as settled until somebody who did not make it has looked at it and it holds up
(target 8.5 of 10, nothing critical under 7). That review is running.

| Work | Where | Status |
| --- | --- | --- |
| Light, pixel rendering, mirror floor, weather | `native/view/stage`, `native/shaders` | delivered; left: performance table, power cut too dark, street lamps stay on in it |
| The clerk, eight disguises, the strangers, keepsakes, the empty apron | `art/people` | delivered |
| Eight true forms, each in three kinds | `art/creatures` | delivered |
| All 18 fittings and decorations; walls, floors, shopfront, doors, ceiling in three sizes | `art/fixtures` | delivered |
| Products: all 25 | `art/products` | delivered |
| Bus, stop, four cars, both sides of the street | `art/street` | delivered |
| Movement: clerk and customers | `art/anim`, `native/view/bodies` | running: planted feet done; the actions one sees most, the rest, getting on and off |
| Interface: all screens, logo, title picture | `native/ui` | delivered; running: idle events, the way from the title into the shop |
| Independent review | `VISUAL_QA.md` | running |

## The program

| Work | Where | Status |
| --- | --- | --- |
| Modes, choreography, input, settings, coach, story | `native/game` | delivered |
| Room, goods, guests, street, effects on the stage | `native/view` | delivered |
| Sound: carried over, deepened, played by Godot | `audio`, `native/audio` | delivered; left: its document, how to rebuild it, what it costs; nobody has listened to it |
| Demos 1 to 4 | `builds/` | handed over one after another |

## Left

| Work | Status |
| --- | --- |
| What the review finds | after the review |
| Performance at four sizes, window, full screen, borderless | next |
| A last play-through, saves, input, sound, native launch | after the corrections |
| Before and after pictures, asset inventory, known issues, handover | last |
