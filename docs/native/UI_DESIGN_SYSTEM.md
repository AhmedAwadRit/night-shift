# The interface

Part one is the design, on one page. Part two is for whoever wires the game to it.

# Part one: the design

## The idea

**The bottom edge of the screen is your side of the counter.** You stand where the clerk
stands. The till is at your right hand and what you are carrying is at your left. Out
there is the shop. The one thing not on your side is the bus board, which hangs where the
passengers can read it too.

Everything on your side is made of three materials, and each one means one thing.

| Material | It means | So these are made of it |
| --- | --- | --- |
| **Lamps** behind dark glass | what is true right now | the bus board, the till's display |
| **Till roll**, thin white paper, torn at the end | what was said, and what has happened | speech, news, the receipt, who wants what, the credits |
| **Price tickets in a shelf rail** | what you can do | every button, tab, slider, choice, price and key prompt; what is in your hands |

Whole screens (the day, settings) are one bay of shop shelving: a petrol back panel
between two slotted uprights, with rails across it. Things to choose stand on the shelf
with their ticket in the rail below, the way they do in the shop.

One thing is made of nothing else in the game: **Odete's pink notes.** They are the only
handwriting, because she is the only one who writes to you. The hints for new players are
hers too, stuck to the till.

## Four things only this game would do

- **The floor line.** Wherever a customer is drawn, they are drawn as the floor shows
  them: the coat standing up, a line, and what they are upside down beneath it. Until you
  have seen it, the lower half is a dirty floor.
- **The blank name.** Receipts say who served you. Yours leaves the space empty, and so
  does your time card, until the badge turns up. Nobody mentions it.
- **Outside, you read the board like everybody else.** The title menu is the bus board:
  Continue is the N5, because it is night 5. Once you clock on, you get the clerk's side.
- **At the ending there is no interface.** The rail, the till and the board are gone. Only
  the words are left.

## Three voices, three kinds of lettering

Everything printed is in pixels: prices, labels, buttons, receipts, and since January 2027
what people say as well (the owner's wish). One family, Galmuri, in four cuts, and each only
ever at its own size: anything else makes letters with crooked pixels. Larger lettering is
the next cut, not the same one enlarged. *Plain letters* in the settings is the way out for
whoever cannot read pixels: that is Atkinson Hyperlegible. Odete writes by hand, and what she
stresses she underlines with the pen; print makes it heavier instead. The lamps are lamps,
not a font.

**Every colour has a name.** What can be painted or dyed says "Bottle green" or "Brick",
never "Colour 4", under the sample and to a screen reader.

## Rules

1. **Never cover** a customer's reflection, a speaker, the counter top, or the door. Speech
   finds its own place on the wall or the glass, with a thread back to whoever said it.
2. **Orange means your turn**: the ticket under your hand, the key to press, the last ten
   seconds. Nothing else is orange.
3. Colour never says anything alone. In the last ten seconds the board's figures also turn
   inside out; a thing you can't do is struck through as well as dim, and says why.
4. Movement is mechanical and short: a ticket is pushed in (3 steps), paper comes out a
   line at a time, lamps change column by column. All of it lands on whole pixels, and all
   of it can be interrupted. With reduced motion things are simply there.
5. A name of a customer's kind is only ever shown once the game says it is known. Whoever
   has not been seen in the floor yet is the flat outline of their **coat**, never of what
   they are. On a convention night this matters twice: what somebody looks like means
   nothing then, and nothing of mine says otherwise.
6. **Yellow means they will want it tonight** (`need`). Nothing else is that yellow.
7. **Never a picture of what somebody came in for.** Small pictures of the plain things they
   want besides are there so that nobody has to remember them; what they came for is a
   question mark, because working that out is the game.
8. **Nobody gets stuck.** Whatever is missing for tonight stands first on the day's panel with
   what it costs, one button that gets all of it, and a way to the money: a loan, or a box
   that goes back.

## Every piece

| Piece | What it is | Where | Comes and goes | Sound |
| --- | --- | --- | --- | --- |
| Title menu | The bus board at the stop, on its own two posts. Each line is a departure | Left; the shop and its sign stand free beside it | Lamps change column by column | `ui_move`, `ui_press` |
| Next bus | Lamp board: route, place, big minutes, time left as a row of lamps | Top left, over the dark corner | Lamps change column by column | `tick` in the last ten seconds |
| Money | The till's display; the last sale shows above the total, then rolls into it | Bottom right | Digits roll | the till's own, with the sale |
| News | Till roll coming up out of the till | On the till | Feeds up, torn off after 4 s | `print_line`, `receipt_tear` |
| Right first time | A ticket punched once for each | In the rail, left of the till | Pushed in at two; torn when it ends | `streak`, `streak_lost`, from the night |
| Speech | A passenger's bus ticket: what they need on the stub, what they say beside it | Beside the speaker, over wall or glass | Printed in two steps, dropped | the voices, not mine |
| In your hands | Their price tickets, taken from the shelf with them. The front one is offered next | In the rail, left | Pushed in, pulled out | the goods' own, from the night |
| What the button does | A price ticket with the key on it | At the thing itself, never on a reflection | Pushed in | none |
| Keys | Tickets lying in the rail | In the rail, middle | Each goes once you have used it a few times | none |
| Hints | Small pink note | Stuck to the top of the till, under the news | Slapped on, peeled off | `ui_page` |
| Odete's note | Large pink note | Middle, over a dark shop | The same | the same |
| Receipt | The till prints the whole night | Up from the till, the full height | A line at a time; any key hurries it. `Lock up` rises out of the rail once the last line is out | `print_line`, `coin`, `receipt_tear` |
| Who wants what | One strip of till roll for each customer, hung on a rail: photo, then five lines | Whole screen | Rail slides down | `ui_open` |
| A keepsake | A lost-property tag on a string. Afterwards the thing hangs on a nail under whoever brought it | Middle | Dropped in | `keepsake` |
| The day | One bay of shelving | Right, the shop stays visible on the left | Rolls in | `ui_tab`; what comes of it is the game's |
| Three lamps | Full, on its last legs, or out | Right of the bus board | Flickers with a ring round it before it changes | the night's |
| Giving change | The drawer, a rubber tray, the till's display. What they are owed stands nowhere | Lower half | The drawer comes out; coins fly to the tray | `coin`, `note`, the till's |
| The card by the clock | Odete's rules, old ones in brown ink, the new one still being written | Middle | Any key finishes the line, the next goes on | `ui_page`, her pen |
| Tonight is special | A pink sheet with letters larger than the rules, on the left of the card. Without room for both it comes first, by itself. By day a small one over `To the shop` | Middle | With the card | with the card |
| A night that did not end | The time card, punched in and never out, and something dried on it | Middle | Simply there | none |
| You've unlocked | Up to four tags on a rail with their backs to you | Middle | Turned over one after another | `ui_page` |
| A shelf, by day | "On this shelf now", how much is left, and under each thing its own `Replace` | In the day's bay | Opens the list of what could stand there instead | `ui_tab` |
| The first day | Odete shows the panel round: one pink note at a time and an arrow on the thing itself. Doing it goes on, `X` puts it away | Beside the panel | Slapped on | `ui_page` |
| The hand basket | How full it is, then what stands in it as tickets. Something hot that has gone cold is blue, with a flake, and says so | In the rail, left | Pushed in | the goods' own |
| Made by hand | The slip with the order, a tag on what is under your hand, a measure in a case with a bracket where it is right. At the microwave: what is printed on the box, and under it what the oven shows | Over the real machine | | the machine's |
| Settings, pause | A bay. A slider is a ticket pushed along its rail, a switch is a ticket that flips | Left | Rolls in | `ui_slider`, `ui_on`, `ui_off` |
| Saves, records | Time cards in the rack by the door. One stamped row a night | Middle | Card lifts, is stamped | `ui_clock_in` |
| Between day and night | The shop's own shutter. `Open up` raises it, `Lock up` brings it down | Everything | Slat by slat | `shutter_down`, `shutter_up` |
| Credits | A "no sale": nothing is rung up and the roll keeps coming | Right, out of the till | Feeds up by itself; up and down by hand | `ui_open` |
| Licences | The same paper, one sheet for each | Middle | A page at a time | `ui_page` |

## Tested against the owner's words, and against other games

- *Departure boards, shop signage, printed receipts, old registers, employee documents,
  pixel lettering, retro retail equipment*: all here, and each is the thing that would
  really say it. No prop appears for its own sake; a vending machine, a cassette or a
  polaroid was left out for that reason.
- *No generic dashboard, rounded cards, gradients, oversized buttons*: there are no cards.
  There is a shelf.
- *Could it belong to another game?* A till and tickets could sit in any shop game. A till
  that has no name to print, a menu that is a night bus, and customers filed upside down
  could not.

## The logo

NIGHT stands in lit letters on the shop's roof. In the wet road under it, where its reflection should be, stands SHIFT.
Both words have five letters and both end in T: every letter is somebody else in the floor except the last one. That is
what the game is about, and it says nothing about who. Nobody is told: it is simply there, upside down, on the first
picture anybody sees.

- **Lettering** drawn for this game (`art/ui/logo/letters.py`), no font: square letters of one stroke, cut on a grid, with
  feet where a sign maker would need them to stand. Three cuts, for large, half and tiny.
- **Colours:** warm cream with an orange rim above; the green of the shop's tubes below.
- **Eight ideas were drawn black**, large and small, and two taken into colour (`evidence/logo/`). The second best was
  *the stop*, one tall T shared by both words that is also the bus shelter: a good sign, but for any bus game. The others
  fell apart small (tubes), read as something else (the corner: a cross) or could stand over any shop (ticket, shutter).
- **On the roof:** `res://ui/logo/roof_sign.gd` (`RoofSign`). `RoofSign.POSE` is the only place to see it from: there the
  whole of SHIFT falls into one puddle and no lamp post stands before a letter. The G goes out now and then; what stands
  under it burns on. With `calm` (setting "Flickering lamps" off) nothing flickers. `failed(on)` is for the sound.
- **Without a floor to lie in** (a page, a box, a document): `art/ui/logo/out/`: 320, 160 and 80 pixels wide, on night and
  clear, in one colour, and upright in one line.
- **The program's icon:** `assets/ui/icon.ico` (16, 24, 32, 48, 64, 128, 256; the small ones are drawn, not shrunk) and
  `icon.png`: the first letter of each word, N over the orange edge of the roof, S under it.
- **Everything again:** `python art/ui/logo/logo.py`. **The title from any place, without the game:**
  `python tools/native/gd.py shot res://dev/title_try.tscn --out <file.png> --night 5 --pose x,y,z,yaw,pitch,view`.

## What goes on behind the title

`native/game/modes/title_idle.gd`. A bus waits short of the shop with its engine running and its wipers going, drives on
past it, and half a minute later another one comes. Somebody stands at the door; once a bus has gone by they are not there
any more. Cars pass, a tube by the windows flickers. That much is always so. And, only when nobody has touched anything for
24 seconds, and not with every bus, one thing that nobody explains:

- **turn** Whoever stands at the door does not move, not even to breathe. In the road they turn round, in eleven seconds,
  until they face us, and stay so until the bus hides them.
- **walk** Somebody walks past the shop. Only in the road. (Between two buses, when nobody stands at the door.)
- **board** The bus does not know where it is going, for three seconds.

It is always the same plain person above and below: the title gives nothing away. No sound goes with any of it. With
"Flickering lamps" off no tube fails and no board goes dark. To see one at once: `--title turn` (walk, board, tube, bus),
with `--strip 8x2` for eight pictures two seconds apart.

**The way in** (`App.walk_in`): the camera crosses the road, passes whoever stands there, goes in at the open door and looks
down at the wet floor; from the same floor it comes up to where the game looks from. In full (3.4 seconds) only for somebody
who has no game yet; later a few steps of it (a good second). Any key, button or finger ends it at once, and does nothing
else: Odete's note is still there. With "Moving paper" off, or with a car where one would cross, it is dark for a moment
instead.

# Part two: for whoever wires the game to it

Everything is under `native/ui/`. Nothing in there knows about the 3D shop, changes the
save, plays a sound or reads a file. It is handed data, and says what the player did.

## In ten lines

```gdscript
var ui := UiRoot.new()
add_child(ui)
UiSettings.apply(settings)               # lettering, reduced motion, colours: before anything is drawn
UiKeys.restore(settings.get("bound", {}))
Ui.bus.cue.connect(Sound.play)           # every sound the interface asks for, by name
Sound.volumes(settings)                  # it takes the settings as they are, "sfx" and all
ui.covered.connect(func(yes: bool) -> void:   # a sheet is open: the shop stands still
	still = yes
	Sound.pause(yes))
ui.action_pressed.connect(func(screen: String, name: String, data: Dictionary) -> void: ...)

ui.hud.open({"night": night, "project": eye.see})
ui.hud.visible = true
for e in night.events: ui.hud.hear(e)    # every frame
```

`dev/ui_keeper.gd` is the game's side of a whole day, written out and tested. Copy from it.

**Keep `eye` alive.** A Callable does not keep the object it belongs to. If `project` belongs
to a RefCounted that nobody else holds, the interface is left with nothing to call.

## The night: `ui.hud`

| Call | What it wants |
| --- | --- |
| `open({night, project, tall, settings})` | `night`: the `Night`. `project`: a place in the shop (x east, y up, z south, one unit a tile) to a pixel of the viewport. `tall` (optional): how high somebody's coat reaches, from a `Guest`. `settings`: `need_icons`, `hints`, `keys` |
| `hear(event)` | Each of `night.events`, unchanged |
| `hint(text)` | The coach's `say`. `{act}`, `{mop}` and the like become the right key. Empty takes the note away |
| `tell(text, pictures, warn, seconds)` | Anything else worth a line on the till roll |
| `looking = true` | The camera is looking at somebody. The news steps aside |
| `visible` | Off during a cut, the receipt and the endings. The shutter covers it meanwhile |

It reads the rest from the `Night` by itself, every frame. While a sheet is open on top it puts
everything away but the edge of the counter, and brings it back afterwards; nothing to do for
that. **Out**, as screen `"night"`:
`use` (the prompt was clicked), `hand {i}` (that one to the front), `mop {on}`, `notes`,
`pause`, `skip`. `mop`, and `use` too, only come from a finger; keys and pads are the
game's to read, with `UiKeys.meaning(event, ["act", "mop", ...])`, so that changed keys count.

## The screens: `ui.open(name, data)`

Whatever has "itself" in the last column is closed by the time you hear of it. The others
wait for you, because you will want the dark first: `ui.close(name)`.

| Name | In | Out | Closes |
| --- | --- | --- | --- |
| `title` | `night` (to continue to, 0 for nothing to continue), `money`, `saves` (how many cards are taken), `records` (are there any), `version` | `continue` `new` `load` `records` `settings` `credits` `quit` | you |
| `saves` | `cards`: `SaveIo.list()`; `mode`: `"load"` or `"new"`; `now`: the card being played | `take {slot, state}` `erase {slot}`. **Nothing has been asked yet**: for `erase`, and for `take` with mode `"new"` on a card that is not `"empty"`, open `ask` with `red` first | you; `back` itself |
| `records` | `save` | `back` | itself |
| `credits` | `lines`, or nothing for `credits.json` | `back`, `licences` | itself |
| `licences` | nothing. Every font, Godot and all it is made of, word for word. `UiRoot` opens it from the credits by itself | `back` | itself |
| `settings` | `values`, `where`: `"night"` `"day"` `"title"`, `sizes`, `without`, `start_over`. See below | `set {what, value}` `keys {bound}` `notes` `leave` `start_over` | `back` itself |
| `ask` | `text`, `yes`, `no` (`""` for a notice with one ticket: back is `yes` then), `red` (cannot be undone). A no-break space keeps words together: `"It starts again at night\u00a05."` | `yes` `no` | itself |
| `day` | `save`. See below | see below | you |
| `who` | `save`, `start`: a species to open at, `page`: `"who"` `"new"` `"back"` `"made"`. `"new"` is the six of `Data.NEWCOMERS`: no nail, nothing brought back. What was found out about anybody (`quirk-<species>` in `save.taught`) stands on their sheet with a tick | `back` | itself |
| `things` | `save` | `wear {part, id}` | `back` itself |
| `unlocked` | `night`, `items`: `Unlocks.of` | `done` | itself |
| `house` | `rules`: `House.card()`; `night`; `inspector`: a line, or `""`; `special`: `Data.SPECIALS[night.special]`, or nothing | `done` | itself |
| `change` | `bill {price, given, pieces, due}`, `who`: what to call them, or `""`; `line`; `first` | `done {back}` `back` | itself |
| `doomed` | `by`, `night`, `why`, `tip` | `again` `menu` | you |
| `stockroom` | `save`, `size` | `take {id}` `back` | you |
| `supplier` | `save`, `night`, `coming` | `order {cart}` `send_back {id}` (by day) `cancel` `back` | you |
| `manual` | `save` | `back` | itself |
| `note` | `text`, `ps`, `first` (the very first one, before the shop opens), `more` (another lies under it) | `done` | itself |
| `keepsake` | `species`, `name` (the save's, for the badge) | `taken {name}` | itself |
| `receipt` | `result`: the `Night.Result`; `save`; `met`: species first seen tonight; `poor`: `Daytime.top_up` had to help; `paid_back`, `owed`: two lines about Odete's loan, only when they are not 0 | `lock_up` | you |
| `lines` | `lines`: `Data.ENDING_GO` or `ENDING_STAY`; `wait`: seconds before the first | `line {i}` for each, `done` | you |

`await ui.shutter.down("Night 5")`, change everything behind it, `await ui.shutter.up()`.

`Night.finish()` has already added the bonus and moved the save on a night. The receipt
knows that; hand both over as they are.

### The day

`ui.open("day", {"save": save})`, and after every change `ui.screen("day").refresh({})`.

| Out | What it asks for |
| --- | --- |
| `open_up` | Deliver, save, start the night. Something missing has already been asked about |
| `notes`, `menu` | `who`, or `settings` with `where: "day"` |
| `select {uid, index}` | This place is open now: light it up in the shop. `uid` -1 is the shelf behind the till, -2 nothing |
| `put_right {ids}` | `Errands.run(save, ids)`: somewhere to stand and a box for each, as far as the money goes, never one without the other. One step to undo |
| `send_back {id}`, `borrow` | `Stockroom.send_back`, `Daytime.borrow` |
| `toured` | She has shown the panel round: put `"shop-tour"` into `save.taught`. `tour: false` in the data keeps her from it |
| `tab {tab}`, `undo` | Another page is open; take the last change back (`undo` in the data: how many there are) |
| `hang {hook, id}`, `wear {part, id}`, `dye {part, colour}`, `fetch {kind}`, `store {uid}` | Small things, the clerk, and the stockroom |
| `put_out {id}` | `Daytime.put_out`. Nothing back means no room: `refresh({"say": "full"})` |
| `assign {uid, index, id}` | `Shop.assign`. An empty `id` takes away what is there |
| `buy {kind}`, `move {uid}` | Pick it up. While it is in the air: `refresh({"moving": {kind, uid, why}})`, `uid` -1 for something not paid for, `why` from `Shop.place_problem` |
| `step {x, z}`, `spin`, `place`, `cancel` | Only while something is in the air. Afterwards `refresh({"moving": null})` |
| `turn {uid}`, `sell {uid}`, `upgrade {id}` | The same as in `Daytime`. No room to turn: `refresh({"say": "no_turn"})` |
| `style {what: value, ...}`, `sign {text}` | Into `save.style` |

Too dear, or not sold until a later night, never leaves the screen. When something in the
shop is clicked: `pick(uid, index)`, and `unpick()` for the bare floor. `takes()` says how
many pixels are covered on the right and along the bottom; fit the shop into the rest.

### Settings

`UiSettings.USUAL` has every one of them with what it is until somebody changes it; store
only `values`. The interface's own (`text_size` 0-2, `plain_hand`, `colours`: `""` or `"blue"`,
`motion`, `flicker`) work at once. The rest is yours to act on: `master` `music` `sfx` `voices`
`ambience` `interface` (0-1), `detail` (300, 400 or 540 lines), `window` (`window`
`borderless` `full`), `size`, `vsync`, `relaxed`, `need_icons`, `hints`, `keys`, `shake`, and
`smaller` (pass it to `ui.layer.smaller`). `sizes` is `[["1600x900", "1600 × 900"], ...]`;
`without: ["window", "size"]` leaves rows out.

Keys: `UiKeys.bound` is what counts, `UiKeys.dump()` what to store, `UiKeys.restore()` what
to call with it. Whatever the player does to them, arrows, Enter, Esc, the stick, A and B
always work in a menu.

## Pictures it would like: `UiPhotos.put(name, texture)`

Taken once by the game from its own models, on nothing. Until then a drawn shape stands in.
**Exactly at these sizes**: they are enlarged with everything else, a pixel of the picture for a
pixel of the interface. Anything larger is squeezed and loses pixels here and there.

| Name | Size | Of |
| --- | --- | --- |
| `coat_moth`, `truth_moth` | 44 x 60 | The whole figure, feet on the lower edge: as they stand, and what the floor shows, **the right way up** |
| `coatface_moth`, `face_moth` | 30 x 30 | Head and shoulders of the same two |
| `fixture_rack` | 40 x 36 | Every `Data.FIXTURES`. Without one, `UiPhotos.fixture(kind)` shows what comes out of it |
| `upgrade_mop_1` | 36 x 36 | Every step of every `Data.UPGRADES`, counted from 1; `upgrade_backbar_1` is also the shelf behind the till |
| `floor_checker_0`, `wall_dado_0` | 128 x 128, 64 x 86 | Every kind in every set of colours |

The vampire has no `truth_` and no `face_` that is ever drawn: where the floor shows nothing there is an empty, mopped
tile (`UiFigure.NOTHING`).

Put in the two coat pictures for **everybody**, met or not: from them comes the outline of
somebody nobody has seen in the floor yet. The other two are only ever drawn once they are known.

The interface sets itself to nearest-pixel drawing. If it is ever drawn inside a `SubViewport`, give
that `canvas_item_default_texture_filter = NEAREST` as well: it does not take the project's setting.

## The pointer, and being read aloud

`UiRoot` puts up a pointer of its own, as large as everything else, and an open hand over whatever
can be pressed. Over things in the shop the game says so itself:
`Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND)`, `CURSOR_DRAG` while something is in the
air, `CURSOR_ARROW` afterwards. Tickets, sliders, switches, customers' strips and save cards carry a
name for screen readers (`Ui.say`); Godot reads it out, nothing to do for that.

## Sounds

`Ui.bus.cue(name)`, in the names of `audio/data/sounds.json`. **What you touch** is mine:
`ui_move` `ui_press` `ui_tab` `ui_slider` `ui_on` `ui_off` `ui_open` `ui_shut` `ui_page` `ui_pencil`
`ui_stamp` `ui_clock_in` `ui_no`, the receipt's `print_line` `coin` `receipt_tear`, `keepsake`, and
the shutter's two. **What comes of it** is yours: `buy`, `sell`, `restock`, `putback`, `lift`,
`nudge`, `turn`, `place`, `paint`, and everything of the night.

## The credits

`python -X utf8 art/ui/credits.py` writes who made the recordings from `audio/outside/sources.json`
into `ui/screens/credits.json`: run it again when recordings change. Lettering, figures and tools are
written there by hand. Who made the game is not in it; that is the owner's to say. If a recording from
the CMU motion library is ever used, its line has to go in word for word.

## Sizes

Everything is laid out on 640 by 360 and enlarged by a whole number: 2 at 1280x720, 3 at
1920x1080, 4 at 2560x1440, 6 at 3840x2160. Other windows get more room round the edges, never
half pixels; below 1280x720 it shrinks. Lettering has its own scale of three; the day, the receipt
and the notes become wider with it, so ask the day's `takes()` again when it has changed.

On a save card stands how many of everybody you know, newcomers as well, and a box for each of the eight regulars, full
once they have given something back.

## Keys of its own

Every action has its keys in `core/keys.gd`, and each can be changed. New ones: **sorry** ("We don't have it", F, pad B, at
night) and **aside** ("Put a note away", X, left trigger, by day). Those at night and those by day may share a key.

## Looking and checking

```
python tools/native/gd.py shot res://dev/ui_try.tscn --what short,convention,first,sendback --out <file.png>
        the running game itself, worked with keys, a pad and a mouse, and photographed on the way
python tools/native/gd.py shot res://dev/ui_gallery.tscn --pages day,receipt --sizes 1280x720,3840x2160 --dir <folder>
        --text 2 --device xbox --calm 0 --colours blue        every page: --pages all
        --pages day:2,hud::touch,badge:1:playstation          a page with its own lettering and pad
python tools/native/gd.py headless res://tests/ui/run.gd      everything reachable, Back, sizes, speech, a day by keys, UiRoot itself
        root   speech:pictures   every                        one file; one test of a file; all of it at every size of window
                                                              and lettering, which takes ten minutes and more (NS_LIMIT=1500)
python native/tests/ui/words.py                                  every word of the browser version is still here
```

## What is not as in the browser version, and why

- *Served by* on the receipt, empty until there is a name. The night and the hour stand on
  the till.
- What a thing is for is told when it is under your hand, not under every ticket.
- *Open up* has a key of its own (O, right trigger). Enter does whatever is under your hand,
  so it could not also open the shop.
- Lettering has three sizes. Speech, notes and hints grow with it as well as buttons.
- New words, because there was nothing there before: *It costs €34. There is €12.50 in the
  till.*; the settings Window, Window size, V-sync, Moving paper, Everything on the screen,
  Odete's hints, Keys on the counter, Plain letters, Red and green apart, Tickets and paper;
  the page for keys; saves, records and credits.
- Odete's notes can be read again, from the pause.
