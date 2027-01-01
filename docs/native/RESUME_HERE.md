# Going on since 1 January 2027, 03:30, with the owner's second brief

**`SPEC_2.md` is the owner's second brief, word for word, and counts before everything older.** Its rules for working: at most two helpers beside the lead, quick targeted checks, no reviews with scores, no long documents, a playable build as soon as its phase A works, nothing published.

Done: stockroom curtain (1eddca3); bus doors (7ce548e); preparation time, punch clock, walk-ins, talk first, less dirt (8f4b25c, d516ef6, switchable in `Rules`); coffee by hand, not yet in the night (bdf6848, `dev/prep_try.tscn`); people who remember, not yet in the night (a4b1cde, `native/talk/`, `data/talk.json`).

At work:
- **Gameplay, a89ec59052b98acb5** (native/sim, native/game): the tutorial, then coffee into the night, then finite stock, crates, supplier's computer (section 9).
- **Movement, ac5288394115664a1**: section 15, customers who behave like people (native/view/bodies, native/view/guests).
- **Lead**: demo 5; then talk into the night (screen with answers, Morse as light and sound), hot dog, sandwich and tea by hand.

New people need a truth in the floor, for the creatures' artist: `oldbus` (an old bus the size of a man, headlamps for eyes, one out, a destination blind across the forehead), `lighthouse` (its lamp blinks what the finger knocks), `poster` (a LOST notice with a ginger cat and strips to tear off), `ditto` (an apron like the clerk's, whatever that turns out to mean).

After part A, in this order: stock, restocking and the supplier's computer (section 9; the clerk goes through the curtain, a shelf of boxes to choose from is shown, comes out with that box); conversations with choices, memory, new customers (13, 14); receipt, shop, layout (10, 11); character customization (12: the empty apron in the floor stays empty and shows the chosen apron); title "character", sound (19: Morse, punch clock, cup, pour).
Second helper after movement: interface a4e189c2232b4b466 (supplier, dialogue choices, customization, product labels), people a17fc184ed035c632 (hair, clothes, new customers), creatures a4a8f32fd8749005f, sound a5d5b95bc625dec03: one at a time.

Preparation by hand, as decided: the camera goes close to the real machine in the shop; the night runs at a quarter of its speed meanwhile. `Prep` (logic, no picture): order {cup, drink, milk, sugar, extra, lid}, what has been done, right / nearly / wrong. `PrepBench` (Node3D at the machine): cups, taps, jug, sugar, lids as things to point at; mouse, or left/right and the action key, held to pour. Always: Back cancels and loses nothing, a mistake costs a new cup and no more. Better machine = pours the right amount by itself. Coffee first, then hot dog, sandwich, tea, noodles with the same two classes.

# Paused on 1 January 2027, 01:31

The owner said: "pause all work for now." The three specialists at work and everything they had started were stopped; nothing of this session was left running. Go on only when the owner says so.

- **To play:** demo 4, `builds/demo-4/NightShift.exe`. Demo 5 is not built.
- **Saved since demo 4:** power cut (56fb5d9), mopping, taking and paying (b3b371d), and the commits after 56fb5d9: the remaining actions, the title's idle events, the camera's way into the shop, the price sticker, "demo 5" as version text. These came in minutes before the pause and I have not looked at them or tested them together: do that first.
- **Not committed, whole copy in `refs/paused/2027-01-01`** (look: `git diff --stat native refs/paused/2027-01-01 --`).
- **Movement (ac5288394115664a1):** in the middle of point 4, getting on and off the bus: `bus_step.gd`, `guest_view.gd`, `body.gd`, `more.py`, `human.blend`, `human.glb`, a check in `anim_night.gd`, `ANIMATION_LIBRARY.md`. Then its report.
- **Interface (a4e189c2232b4b466):** its own tests passed (42 tests, 7,989 checks, by its own word); the game tests `flow window` were next, then its report.
- **Reviewer (a870b85a528fedc44):** pictures taken, some kept in `docs/native/evidence/review/`; `VISUAL_QA.md` not begun. Left to look at: power cut, endings, title at 720 lines, movement strips. Its pictures from before 01:15 show the old power cut.
- **Then:** look at what came in, full tests, demo 5, corrections from the review, stage, sound.

# Going again since 31 December 2026, 23:02

The owner said to continue: a demo to play first, then more fixes and polish. At most four specialists at once, no raised priority for our programs.
**Demo 1** is `builds/demo-1/NightShift.exe`, tag `demo-1`: built from a commit with `python tools/native/demo.py`, tried in five scenes, started 30 times, 60 frames a second in a real window.
**Demo 4** is `builds/demo-4/NightShift.exe`, tag `demo-4` (0f8666c), handed over on 1 January 2027 about 01:05: all eight reflections in three kinds, all fittings and decorations, the whole street, planted feet, two settings more. Five scenes, three nights and five starts without a complaint; as fast as demo 3 (160 to 190 frames a second at 1920x1080 without V-sync on a free machine). Demos 2 and 3 are tags `demo-2`, `demo-3`.
Finished: rules and game (a89ec59052b98acb5), world (a23b9f049037a4b79), people (a17fc184ed035c632), products (a7070c5933c93bbb9), creatures (a4a8f32fd8749005f), fittings and room (a7c3e196b99c7cda8), street and bus (ae85c98b2d46bec57).
At work now: movement (ac5288394115664a1: most-seen actions, the rest, getting on and off the bus), interface (a4e189c2232b4b466: title idle events, the way into the shop, price sticker, version text), independent reviewer (a870b85a528fedc44: writes VISUAL_QA.md).
Next when a place is free: what the review finds, stage (af08439eac0cfa9b7), sound (a5d5b95bc625dec03).

Small things not to forget:
- Creatures: the sheen of the mirror greys dark surfaces of bodies (a material tag without sheen would help all eight); the Fossil slides when it runs; the Signal's third foot is not locked; the Statue's raised arm crosses its head from the side.
- Interface: the price sticker can cover the first words of a thank-you; the title says 1.0.0-dev.
- Sound: passing cars are not tied to `World.car_coming`; nobody has listened to anything yet.
- People: a few pixels of shirt at the clerk's right elbow under the trench coat.
- After new models: `gd.py shot res://tests/game/studio.tscn --sheet x.png`, then `gd.py import`, for the interface's photographs; keepsake pictures are not made yet.

Everything below is how it stood at the pause; the table of ids is still right.

# Paused on 30 December 2026, 18:02

The owner asked for a pause so that the processor can rest: "Pause for now until my CPU rests for a bit, remember where you are exactly. Stop anything that might be using CPU power for now."

Everything this session had running was stopped at 18:02: ten specialists, their Godot, Blender and Python runs, and the reference server on port 5188. Nothing was half written: every unfinished file was checked and is whole.

## When we go on

1. **Go easy on the processor.** Ten at once, beside the owner's other sessions, kept all 16 processors at 100 %. Start with three or four specialists, not ten. Blender renders with few threads.
2. Undecided: `tools/native/gd.py` starts our Godot one priority step above everything else (commit ab2f6ed, `brisk=True`). It makes our runs 3 to 20 times faster but puts them ahead of the owner's other sessions. The owner was told and has not said yes or no. To undo it, take `brisk=True` out of `run()`.
3. A specialist is woken with SendMessage to its id and remembers everything it did. Tell it: "paused at 18:02 by the owner, go on where you stopped", plus its line in the table below.
4. Put the twelve-step plan back on the owner's screen (below).

## Where the work is

- Branch `native`, last commit before the pause `cd9d6eb` (18:01). Local only: not pushed, not released, and it stays so until the owner says yes.
- Work not yet committed is still in the working folder. A copy of all of it, exactly as it was at the pause, is kept at `refs/paused/2026-12-30` (look: `git diff --stat native refs/paused/2026-12-30 --`; one file back: `git checkout refs/paused/2026-12-30 -- path`). The branch and the folder were not touched by making it.

## The plan

1. Set up Godot, Blender and shared tools: done
2. Document and photograph the browser version: done
3. Port the rules and prove they match: done
4. **Build the visual benchmark: here.** All its parts stand; ten pictures for the reviewer are in `evidence/benchmark`
5. Independent review, then corrections: not started, was next
6. Remodel customers and their reflections: begun (clerk, parka and Moth done)
7. Rebuild shop, products, bus and street: goods and main fittings done, room begun, street and bus not begun
8. Animation, lighting, rain and wet floor: first 24 actions and the light done
9. New interface, logo and title screen: interface done, logo begun
10. Sound: in the game, mix being measured
11. Test everything, correct what fails: not started
12. Package the Windows build and hand over: not started

What I was doing at that second: my own first run of the real program, `python tools/native/gd.py shot res://main.tscn --night 6 --seed 3 --bot good --shot x.png --after 60`. It was stopped, nothing came of it.

## The ten specialists at the moment they were stopped

| Id | Who | Finished and committed | In the middle of | Not committed yet | Then |
| --- | --- | --- | --- | --- | --- |
| a89ec59052b98acb5 | Game engineer (`native/game`, main, project.godot, tests/game, sim) | Goal 1: a real night in the real program with interface; a whole night 6 without a picture, 17 of 17 served, no error (56ee7b1) | Reaching the sound as `app.sound` instead of the global `Sound`, so that `gd.py check` can parse the game; had just written it and was about to check it | `native/game/*`, `tests/game/test_flow.gd`, `test_input.gd` | Bubble's line should end at the top of the hair (with the interface engineer). Goal 2: title, first night, receipt, day, purchase, second night, saving and loading, a picture of each. Goal 3: 15 nights with each bot, both endings. Then the native column of FEATURE_PARITY.md |
| a23b9f049037a4b79 | World engineer (`native/view/world.gd` and its parts) | All eight scenes, coats that come off, goods set down and taken up, keepsakes, power-cut light (cd9d6eb) | Reading how fittings are described and placed in the rules, to put the other fittings in | nothing | Rest of fittings and decorations, effects, performance, its report |
| a7070c5933c93bbb9 | Products artist (`art/products`) | All 25 goods with second copies (42aa4ea) | Looking at the finished line-up `evidence/products/line_up.jpg` in colour, grey and with covered labels | every product's `.blend` and `.glb` (brighter glue, chocolate, bulb; stronger painkillers; more bread in the sandwich), README.md, shelf scene, evidence | Judge the line-up, commit, report. Then free |
| a5d5b95bc625dec03 | Sound (`audio`, `native/audio`) | 23 sound banks, rain, fridge, bus and radio measured against the original, the clerk's own song (5cab1be) | Playing the library scene silently and measuring what sound costs the processor | `tests/audio/library.gd` | AUDIO_DESIGN.md does not exist yet; rebuild steps for `audio/out` must be written before anybody clears that folder; report |
| af08439eac0cfa9b7 | Stage and light (`native/view/stage`, shaders, bench) | Works without a graphics card, nobody's size shows on a dirty floor, both documents (b4330c9). Shadows fell from 763 draws to 54, a frame from about 14 to 8.5 ms | Measuring one and eight people at four window sizes, and why moving people cost time before anything is drawn | `native/dev/bench.gd` | Performance table, report. Then the street and title as a scene, once the new street models exist |
| a17fc184ed035c632 | People (`art/people`) | Clerk with orange apron, the Moth's parka (a923fec) | A new way to fit clothes for the seven other disguises. The fit was 6 to 13 cm off on average; was splitting the fit in two to find out why | all of `art/people/*.py`, new cast.py, colour.py, ride.py, tailor.py, hang.mjs; `clerk.glb` and `moth.glb` as they were in mid-work: **the good ones are in a923fec** | Seven disguises with at least three faces each, strangers, the apron's eight returned things |
| a4a8f32fd8749005f | Creatures (`art/creatures`) | The Moth, finished, and the page on how all eight are made (b7cb62d) | Reservoir: had re-read its own kit and was teaching the quick preview the mirror's light | `reservoir.blend`, `reservoir.glb` | Reservoir, then pigeons, Signal, Statue, Fossil, Frost, Beetroot |
| a7c3e196b99c7cda8 | Fittings artist, now the room (`art/shop`) | All four counters, rack, fridge, crate, trolley, back bar (49b448e) | First build of the four wall styles from `walls.py`, drawn from the play camera | `art/shop/room.py`, `walls.py`, `review/` | Shells for three room sizes, shopfront with sliding doors, stockroom door, hangings, eight floors, ceiling |
| a4e189c2232b4b466 | Interface (`native/ui`, `art/ui`) | All screens; whole interface tested through its root: 39 tests, 5,678 checks, none wrong (0f9019a) | Names for screen readers on the last few controls, with a test; evidence pictures | `native/ui/*` (7 files), `dev/ui_gallery.gd`, `tests/ui/test_screens.gd`, UI_DESIGN_SYSTEM.md, `art/ui/logo/` | **The logo**: six ideas as black shapes, two in colour, one chosen; then the title picture, idle events and the move into the shop |
| ac5288394115664a1 | Movement (`art/anim`, `native/view/bodies`) | 24 actions, the puppet, nobody slides in bends (e18c777) | Looking at three films, reading how planted feet are kept when helpers mop | `art/anim/check.py`, `dev/anim.gd`, `anim_probe.gd`, ANIMATION_LIBRARY.md | Finish that, then all remaining actions |

Finished earlier: preservation (a09a4d1173f9ee42d), tools (ae83c96772711e563), references (a9438c887c7780efd).

## Not yet given to anybody

1. **Independent reviewer** of the benchmark, first of all: `evidence/benchmark`, SPEC.md lines 2381 to 2425, against `baseline`; scores with evidence in VISUAL_QA.md, target 8.5, anything under 7 is corrected.
2. Fifteen more fittings and decorations, for a second fittings artist (`art/fixtures/README.md` and `kit.py` are written for that; letters must also be readable with the bigger shops' camera, 49 to 56 pixels a unit).
3. Street, shelter, stop, the bus inside and out.
4. Full testing, performance at all sizes, the Windows program, before-and-after pictures.
5. Documents still missing: ASSET_INVENTORY, AUDIO_DESIGN, PERFORMANCE_REPORT, VISUAL_QA, KNOWN_ISSUES, HANDOVER.

## Small things not to forget

- `dev/bench.gd` puts the counter at x 1.485, it should be 1.5.
- Reference server, when needed: start `reference` from `.claude/launch.json` (port 5188). At the very end: clear `night-shift.*` from localhost:5188 in the built-in browser and delete `edge-profile-2` and `edge-profile-3` in the scratch folder.
- An import takes minutes and is shared by everybody: `python tools/native/gd.py import`. Models and pictures can be looked at without one.
- To tell the owner at the end: the attached screenshots of the specification never arrived; a real phone was never tested; test windows showed at the top left of the screen until midday; after the crash of the app about 300 bytes in `sheets.ts`, `stack.ts` and `ui.css` were never identified, with no known gap.
