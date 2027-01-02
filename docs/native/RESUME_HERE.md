# Where the native Night Shift stands

The one progress file. Last brought up to date on 2 January 2027. What it said before is in the git history of this file.

**The owner's words count, in this order:** `SPEC_4.md` (fourth brief, 2 January 2027, fourteen points), `SPEC_3.md` (third brief, 2 January 2027, with everything said since), `SPEC_2.md` (second brief, 1 January 2027, 03:31), then `SPEC.md`. At most two helpers beside the lead, quick targeted checks, no scoring, no long documents. On 1 January 2027 the owner asked for the game to be a native download and for the GitHub page to say so. Demo 9 is released (tag `demo-9`, `NightShift-Windows.zip`), `main` was moved forward to `native`, and https://ahmedawadrit.github.io/night-shift/ is now the download page out of `site/`, with the browser version kept at `/browser/`. Push `native` after each commit without asking. A new release, `main` and the page wait for a yes. To release: a file over 100 MB cannot be pushed and the browser pane uploads at most 10 MB, so demo 9 went up in 40 MB pieces on a throwaway branch whose workflow joined them, compared the checksum and ran `gh release create`. Then change the address, number and size in `site/index.html` and `README.md` and run `npm run deploy`. When the owner asks for rest, stop everything this session started.

**The Mac version** (asked for on 1 January 2027, "runs on macOS 12.7.6", to be published without asking further) is `NightShift-Mac.dmg`, in the same release as the Windows version and out of the same commit.
- It is made with Godot **4.6.3**, not 4.8: 4.7 and 4.8 crash on Macs with an Intel processor (godotengine/godot#123421). So nothing in `native` may need a newer Godot than 4.6. `tools/native/mac.sh` makes it, out of the last commit, on a Mac.
- Nobody has a Mac here. `git push -f origin native:mac-build` lets GitHub build it and play it on four Macs (`.github/workflows/mac.yml`, `tools/native/mac_try.py`); what they saw lands on the branch `mac-tests`. Delete both branches afterwards.
- Intel Macs from before about 2016 (every one whose last macOS is 12 and that has Intel HD 5000 or 6000 or Iris 5100 or 6100) cannot do sums across pixels, which Godot's good way of drawing needs. They get the plain way. The Intel half of Godot is made by `tools/native/mac_engine.sh` with three corrections (`mac_engine.patch`): it asks the card before it prepares anything, the plain way no longer stands still for ever (Godot's own later correction), and closing doesn't wait for ever. A Mac that falls over all the same gets the plain way from the next start on: `native/game/mac_start.gd`, remembered in `drawing.cfg` beside the saves. The first start takes a minute or two there, so `dev/boot_mac.png` says so. GitHub's Intel Mac behaves like such an old one.
- To release both: push the tag, then a throwaway branch `release-upload` with the Windows zip in pieces of 40 MB and a workflow that joins them, takes the tried disk image out of that run (`gh run download`) and makes the release (`gh release create`). Delete the branch afterwards. Then number and size in `site/index.html` and `README.md`, `npm run deploy`.

**Now:** demo 13 is released for both and posted in Discord. All fourteen points of `SPEC_4.md` are built as demo 14 (`builds/demo-14/NightShift.exe`, tag `demo-14` only here): new are `native/sim/delivery.gd` (van), `mess.gd` (who minds the floor), `warmth.gd` with `native/prep/warm.gd` (hot and cold), and the longer `lessons.gd`. Releasing it, the page and `main` need a new yes. If GitHub has no free Mac for a trial, a run counts as failed although the image is good: start that trial again with the same image before building anew.

**Careful:** a test run while a script does not parse once emptied the loose files of `native/` (the test kit's folder name was empty then). `tests/game/kit.gd` refuses that now; `git ls-files -d` shows whether anything is missing.

**To play:** `builds/demo-13/NightShift.exe` (tag `demo-13`). The owner asked on 2 January 2027 for eight things (`CHANGELOG.md`, demo 13) and said "When you're done upload it to github and update the discord with the patchnotes": that was the yes for demo 13, Windows and Mac, and for no later one. The woman is the man's body and clothes taken in by `native/view/guests/cut.gd`; whatever is made for him fits her. Who is on is asked by `native/ui/screens/start.gd`, only in a game begun on the title (`App.anew`). Demo 12 was released the same day. Demo 11 was demo 10 with a telephone that can be found, after a friend of the owner could not; demo 12 adds what a second friend said: good service makes the bus wait (`Night.EARNS`), calmer first four nights, Odete's notes with a clue for everything (`clue` in species.json and newcomers.json) that cost time to read, and a free first wrong guess. The owner chose each of these from four questions. Demo 10 was released the same day; demo 11 never was on its own. Demos 1 to 9 were deleted from `builds/` the same day, as the owner asked; the tags stay, and demo 9 can be downloaded from GitHub.

## Done from the second brief

| Section | State |
| --- | --- |
| 2 stockroom curtain, 3 preparation and punch clock, 4 walk-ins, 5 talk first, 7 less dirt | demo 5 |
| 6 first-shift tutorial | demo 6 |
| 8 coffee, tea, hot dog by hand | demo 6 |
| 8 sandwiches by hand, at a counter to buy from night 4 | demo 9 |
| 13, 14 conversations, memory, four people with a story, Morse | demo 6 |
| 9 counted stock, boxes, supplier's computer, van | demo 7 |
| 10 receipt with costs and news, day screen before the next night | demo 7 |
| 11 arranging, storing, undo, 22 small things, 7 new fittings | demo 7 |
| 12 clothes and looks for the clerk; the floor shows the chosen apron only | demo 7 |
| 17 title, line "Your clerk" | demo 7 |
| 18 notes: who wants what, who comes back, how it's made | demo 8 |
| 15, 16 movement: a box in both hands, eight strangers' habits, disappointments, Ditto copies the clerk, boots | demo 8 |
| 19 sound: real Morse knocks, voices of the four, making by hand, boxes, van, computer, punch clock | demo 8 |
| People talk about what hangs in the shop, what the clerk has on, and being mopped under | demo 8 |

The second brief is done, and so is the third (demo 10): lamps and losing a night, the Lodger and the inspector, money and change, house rules, breakdowns, six newcomers with habits, microwave, noodles, slush and waffles, hand basket, orders of several things, selling back and borrowing, convention and full moon, put-back and inspect keys. What is new, what was checked and what was not: `CHANGELOG.md`. Nobody is at work.

## Then

**Every release is posted in the owner's Discord channel** (asked for on 2 January 2027, "from now on", so no new yes for the post itself once a release is out): name its picture in `PICTURES` in `tools/native/announce.py`, look at what it would say with `python tools/native/announce.py`, save, then `git push -f origin native:announce` once, and delete that branch. It takes the part of the release's text that begins with "## New". Discord takes no files as large as the game, so the post links to them. Demo 12 was posted the same day. The round logo for it: `art/ui/logo/out/night_shift_round.png`.

What the owner and their friends say about demo 14. Releasing it, the page and `main` need a new yes. Parcels (somebody leaves one, somebody else fetches it) were explained to the owner and left out until they say so.

## Known, not yet put right

- People of the bus and the poster slide one or two pixels when they run; boots can show a speck at the hem when running.
- The Mac version has never run on macOS 12 itself, nor on a Mac somebody was sitting at; GitHub has neither. Its trackpad was never tried by hand.
- Nobody has listened to the sound. Exclusive full screen, a real controller and touch were never tried by hand.

## How to go on

- Helpers are woken with SendMessage to their id and remember everything: gameplay a89ec59052b98acb5, people a17fc184ed035c632, creatures a4a8f32fd8749005f, interface a4e189c2232b4b466, stage af08439eac0cfa9b7, fittings a7c3e196b99c7cda8, street ae85c98b2d46bec57, products a7070c5933c93bbb9, world a23b9f049037a4b79.
- `gd.py shot res://tests/view/run.gd done_for` plays every loss scene with the clerk in nine places; it needs a graphics card. `gd.py shot res://dev/doom_game.tscn` shows one in the game itself.
- `python tools/native/gd.py import | shot | headless | play`; `python tools/native/save.py "message" paths` commits only those paths; `python tools/native/demo.py <worktree>` builds from the last commit and tries it.
- Pictures of the interface's goods, clothes and people: `gd.py shot res://tests/game/studio.tscn --only look_ --sheet x.png`, then `gd.py import`.
- Scenes of the running game: `gd.py shot res://dev/play_try.tscn --what talk,coffee,sandwich,arrange,you,paper,notes --out x.png`.
- `demo.py` wants a worktree of its own: `git worktree add --detach <folder> native`. The old ones are cleared away.
