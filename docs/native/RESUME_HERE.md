# Where the native Night Shift stands

The one progress file. Last brought up to date on 1 January 2027, 10:05. What it said before is in the git history of this file.

**The owner's words count, in this order:** `SPEC_2.md` (second brief, 1 January 2027, 03:31), then `SPEC.md`. At most two helpers beside the lead, quick targeted checks, no scoring, no long documents. Nothing is pushed, published or released before the owner says yes: branch `native` is local only. When the owner asks for rest, stop everything this session started.

**To play:** `builds/demo-7/NightShift.exe` (tag `demo-7`). Older ones are beside it and stay.

## Done from the second brief

| Section | State |
| --- | --- |
| 2 stockroom curtain, 3 preparation and punch clock, 4 walk-ins, 5 talk first, 7 less dirt | demo 5 |
| 6 first-shift tutorial | demo 6 |
| 8 coffee, tea, hot dog by hand | demo 6; a sandwich by hand is left out, it is sold ready |
| 13, 14 conversations, memory, four people with a story, Morse | demo 6 |
| 9 counted stock, boxes, supplier's computer, van | demo 7 |
| 10 receipt with costs and news, day screen before the next night | demo 7 |
| 11 arranging, storing, undo, 24 small things, 7 new fittings | demo 7 |
| 12 clothes and looks for the clerk; the floor shows the chosen apron only | demo 7 |
| 17 title, line "Your clerk" | demo 7 |
| 18 notes: who wants what, who comes back, how it's made | after demo 7 (d55f414) |

| 15, 16 movement: a box in both hands, eight strangers' habits, disappointments, Ditto copies the clerk, boots | after demo 7 (8aeabc7) |
| 19 sound: real Morse knocks, voices of the four, making by hand, boxes, van, computer, punch clock | after demo 7 (210ffd1) |
| People talk about what hangs in the shop, what the clerk has on, and being mopped under | after demo 7 |

Nobody is at work. Both helpers have reported and sleep.

## Then

1. Speed with a fully dressed clerk: `gd.py shot res://tests/game/by_hand.tscn --part 5 --out x.png`. Only with the charger in: on 1 January at 09:21 and 10:01 the laptop's battery was empty.
2. Section 22, once: sim, ui, talk, game, view, audio and shopfit tests; `by_hand.tscn` parts 1 and 2 (played, 0 wrong); an old save; both endings; every window size.
3. Section 23: version text in `project.godot` to demo 8, last Windows build into `builds/demo-8`, tag, short changelog, what is not tested.

## Known, not yet put right

- People of the bus and the poster slide one or two pixels when they run; boots can show a speck at the hem when running.
- Nobody has listened to the sound. Exclusive full screen, a real controller and touch were never tried by hand.

## How to go on

- Helpers are woken with SendMessage to their id and remember everything: gameplay a89ec59052b98acb5, people a17fc184ed035c632, creatures a4a8f32fd8749005f, interface a4e189c2232b4b466, stage af08439eac0cfa9b7, fittings a7c3e196b99c7cda8, street ae85c98b2d46bec57, products a7070c5933c93bbb9, world a23b9f049037a4b79.
- `python tools/native/gd.py import | shot | headless | play`; `python tools/native/save.py "message" paths` commits only those paths; `python tools/native/demo.py <worktree>` builds from the last commit and tries it.
- Pictures of the interface's goods, clothes and people: `gd.py shot res://tests/game/studio.tscn --only look_ --sheet x.png`, then `gd.py import`.
- Scenes of the running game: `gd.py shot res://dev/play_try.tscn --what talk,coffee,arrange,you,paper,notes --out x.png`.
- At the very end: remove the worktrees `demo` and `fit` in the scratch folder and the branch `shopfit`, clear `night-shift.*` from localhost:5188 in the built-in browser, delete `edge-profile-2` and `-3`.
