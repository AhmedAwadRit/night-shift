# Event map

What the browser version shows, plays, says and does with the camera for every event the rules
send and every change of mode. `native/sim/night.gd` sends the same events under the same names,
so this is the list `game/director.gd` has to answer. What the words and boxes look like natively
is settled in `UI_DESIGN_SYSTEM.md`; this says which words, when, and for how long.

1. [How to read it](#1-how-to-read-it)
2. [One frame, in order](#2-one-frame-in-order)
3. [The events](#3-the-events)
4. [The scenes trouble makes](#4-the-scenes-trouble-makes)
5. [What is always on screen](#5-what-is-always-on-screen)
6. [The first night's teaching](#6-the-first-nights-teaching)
7. [Changes of mode](#7-changes-of-mode)
8. [The camera](#8-the-camera)
9. [What each sound is](#9-what-each-sound-is)
10. [Music, air, feet and voices](#10-music-air-feet-and-voices)
11. [Between nights: what each action answers with](#11-between-nights-what-each-action-answers-with)
12. [Changes that send no event](#12-changes-that-send-no-event)
13. [Where a press goes](#13-where-a-press-goes)

## 1. How to read it

Times are seconds. Places and sizes are tiles. **u** is one interface unit: 3 px at 1920×1080.
File references are under `src/`. Colours are as in the source. A person or thing **faces** along
+z when its heading is 0; the street is at z < 0, the back of the shop at large z, the wall behind
the till at x = 0.

| Word | Means | Source |
| --- | --- | --- |
| **slip** | The white till-roll slip, bottom middle, 40u from the bottom edge, at most 250u wide. One at a time; a new one replaces the old. Fades and rises 6u in 0.18 s. | `ui/hud.ts:154` |
| **tip** | A slip that is shown once in the life of a save (its id goes into `save.taught`) and takes itself down after the time given. Only while the first night's teaching is out of the way (section 6), except `late`. | `coach.ts:40` |
| **news** | A small dark green box, top left under the board, orange for bad news. 4.2 s unless another time is given, then fades in 0.26 s. Drops in from 8u above in 0.18 s. Never more than three; the oldest goes. | `ui/hud.ts:166` |
| **price** | An amount that floats up: 26u in 1.25 s, slowing as it rises, fading over the last 30 %. Money in is `€4`, large and yellow; money out is `−€7.50`, small and pink. What a customer pays hangs to the left of its point, everything else is centred on it. | `ui/hud.ts:177` |
| **bubble** | Speech over somebody's head. Pops from 40 % to full size in 0.16 s (four steps); an upset one is orange and shakes for 0.3 s. | `ui/hud.ts:389-457` |
| **label** | The yellow shelf-edge label with the key on it, wherever the button would do something. | `ui/hud.ts:319-383` |
| **count** | The number of goods drawn on the shelf is set to what the rules say. | `view/world.ts:212` |
| **flies** | The thing itself travels from one point to another in the time given, along an arc of the height given, turning as it goes. | `view/fx.ts:81` |
| **burst** | A handful of small cubes thrown out of one point. | `view/fx.ts:65` |
| **at the place** | The sound is panned to where that place is on the screen: `clamp(x · 2 − 1, −0.8, 0.8) × 0.7`, x being 0 at the left edge and 1 at the right, taken one tile above the floor. | `game.ts:672` |

Sounds without "at the place" have a fixed one: the till is a little left (−0.25), the door chime a
little right (+0.15), buses right (+0.4 to +0.7), the power left (−0.4), all others in the middle.

A price is written `€4` or `€4.50` (two decimals only when needed). The till and the money sticker
always show two.

## 2. One frame, in order

`game.ts:884-922`. `real` is the time since the last frame, never more than 0.1 s.

1. Read keys, mouse, touch and pad. Outside the night, or with a sheet open, the stick works as arrow keys (`game.ts:659`).
2. Move the fade (section 7).
3. If the picture is in slow motion, `dt = real × 0.3`, else `dt = real`. Slow motion reaches the rules, the coach, bodies and effects. The camera, the on-screen things and all sound keep real time.
4. Count down the camera's close-up.
5. Night, and nothing open on top: rules in steps of at most 0.034 s. A press counts in the first step only. **Events are answered after every step**, in the order they were sent.
6. Then the coach once, then whether the skip label should show.
7. Ending: its own clock (section 7).
8. Camera wish, then the picture, the on-screen things, title, story lines, day panel, sound. Draw.

While a sheet is open at night, `dt` for the shop is 0: the rules, the coach and everybody in the
shop stand still. The camera still finishes its move, the board's lamps still glow and fade, and
the floor still deepens. Radio, voices and air go behind a wall: low-pass at 620 Hz, 0.6 of the level
(`audio/sound.ts:166-172`). Other sounds do not.

While somebody is handing back a keepsake (`night.frozen`) the rules, the coach and the label stop
but bodies keep breathing, and every key is swallowed.

## 3. The events

The first column gives the event, its fields, where it is answered and where it is sent.

### 3.1 Buses

| Event | When | Seen | Heard | Read | Camera |
| --- | --- | --- | --- | --- | --- |
| **`bus-coming`** `i`<br>`game.ts:690`<br>`sim/night.ts:275` | The quiet time is over: 26 s into night 1, 22 s into later nights; then `max(13, 20 − 0.6 × night)` s after the last bus is out of sight. Skipping cuts what is left to 1.2 s. | The bus takes its number and name (front and side), starts out of sight at x = −28 and slides along the kerb to x = 4.1 in 3.4 s, slowing all the way: `1 − (1 − k)^2.6`. Headlamps on. Brake lights from 45 % of the way. A nod of ±0.012 rad in the last tenth. `view/world.ts:442-460` | `bus-in` | The board has shown `N12 LAMP WORKS` and `DUE m:ss` since the last one left, counting to the moment the doors open. | – |
| **`bus-stop`**<br>`game.ts:693`<br>`sim/night.ts:285` | 3.4 s after `bus-coming`. Also for the last bus (`sim/night.ts:264`). | Doors fold open (most of the way in 0.3 s), the bus kneels by 0.05, brake lights stay on. People step off one at a time, see `alight`. | `bus-stop` | Board: `LEAVES m:ss` and a bar that empties. Green over half, amber under, red under 10 s. | – |
| **`bus-honk`**<br>`game.ts:696`<br>`sim/night.ts:303` | Once per bus: under 10 s left and somebody off it neither served nor being thanked. | Nothing extra. The board is red by now, and its frame and digits swap between red and amber twice a second. | `honk` | Tip `late`, 6 s: *The driver won’t wait. Anyone who isn’t served in time misses the bus.* This one is allowed during the first night's teaching. | – |
| **`bus-shut`**<br>`game.ts:700`<br>`sim/night.ts:342` | Everybody off this bus is seen to and gone and it has stood for over 1 s; or time is up and nobody is running for it. It waits up to 14 s past zero for anyone being thanked or on their way out. | Doors fold shut (most of the way in 0.25 s). | `bus-shut` | Board: `LEAVING`, no bar. | – |
| **`bus-gone`**<br>`game.ts:703`<br>`sim/night.ts:317` | 1 s after `bus-shut`. Anybody still in the middle of a scene will go home on foot. | Pulls away: x = 4.1 + 34k², k over 3.2 s, leaning back 0.01 rad for the first quarter. Then gone. | `bus-out` | When it is out of sight the board turns to the next bus. | – |
| **`alight`** `g`<br>`game.ts:706`<br>`sim/night.ts:367` | 0.7 s after the doors open for the first, 1.05 s later for each one after. | They appear in the bus's middle door (4.4, −3.15), walk to the shop door (x between 3.9 and 4.25) and in. The shop's doors slide open for anyone within 1.2 of them. | `chime` at 0.8 of its level, as they step off, not when they reach the door | – | – |

### 3.2 People

| Event | When | Seen | Heard | Read | Camera |
| --- | --- | --- | --- | --- | --- |
| **`ask`** `g`<br>`game.ts:709`<br>`sim/night.ts:498` | They reach their place at the counter. **Sent again** when somebody comes back to the counter after a scene. | They turn to the counter (heading −0.78 rad, which from the camera is a side view, facing left) and talk for 1.3 s: a nod of 0.06 at 11 rad/s. After that their head follows the clerk whenever the clerk is behind the counter within 1.4 of them. | Their voice, plain, at the place | Bubble, tone `ask`, white: a small picture of the kind of need (if *Pictures in speech* is on) and their line. Stays until something changes. The second time it is their hint, tone `hint`, yellow, no picture. | – |
| **`talk`** `g`<br>`game.ts:712`<br>`sim/night.ts:885` | The button, with empty hands, at somebody waiting or left behind. No label or brackets show for this, but it works. | Talks again for 1.3 s. | Their voice, plain, at the place: whatever they last said | The same bubble pops again. | – |

### 3.3 Shelves and hands

| Event | When | Seen | Heard | Read | Camera |
| --- | --- | --- | --- | --- | --- |
| **`take`** `id, ref`<br>`game.ts:716`<br>`sim/night.ts:1220` | One thing off a shelf or machine. Coffee and hot dogs cost the shop their cost price now, never taking the till below €0. | Count. Flies shelf → hand, 0.16 s, arc 0.2. It is in the hand from the first moment too. | `take` at the shelf | Bottom left: its picture in the tray and its name. | – |
| **`putback`** `id, ref`<br>`game.ts:721`<br>`sim/night.ts:1226` | Put back where it belongs. `ref` is null when it has no shelf any more. Swapping is a `putback` then a `take` in one press. Fetching a crate with full hands puts back each thing in turn, then `crate`. | Count. Flies hand → shelf, 0.24 s, arc 0.5, if it has a shelf. | `putback` | – | – |
| **`empty`** `ref`<br>`game.ts:726`<br>`sim/night.ts:1204`, `:1211` | The button at a shelf with nothing on it, or a machine that is not ready. | – | `no` | Tip `empty`, 8 s. At a machine: *It needs a moment. The light goes green when it’s ready.* At a shelf: *That shelf is empty. Fetch a crate from the stockroom door at the end of the counter, and carry it over.* Whichever comes first uses up the tip. | – |
| **`full`**<br>`game.ts:730` | **Never sent.** The browser version has an answer for it all the same. | – | `no` | – | – |
| **`broke`**<br>`game.ts:733`<br>`sim/night.ts:749` | Filling a shelf without enough money for one of what it holds. | – | `no` | News, orange, 2.5 s: *No money for stock* | – |
| **`crate`** `on`<br>`game.ts:737`<br>`sim/night.ts:1143`, `:1156`, `:1187`, `:1192` | On: fetched at the stockroom door. Off: put back there, used up (straight after the `restock`), folded because this shelf needs nothing, or dropped to talk to a customer. | A wooden crate of coloured goods in both arms, at y 0.78 and 0.36 in front, bobbing 0.02. | On: `crate`. Off: `drop` | On, tip `crate`, 7 s: *Carry it to a shelf that’s running low and press the same button. You pay for what goes on.* Bottom left: `Stock crate`, under it `Fills one shelf`, or `Fills 2 shelves` with the trolley. | – |
| **`restock`** `ref, cost`<br>`game.ts:741`<br>`sim/night.ts:753` | A shelf filled, by the clerk or by a helper. | Count. One of the thing flies from the clerk's hands → shelf, 0.2 s, arc 0.4. (Even when a helper did it. Natively it should leave the helper's hands.) | `restock` | Price `−€cost` at the shelf, y 1.3. | – |
| **`ready`** `ref`<br>`game.ts:749`<br>`sim/night.ts:235` | A machine finishes one: coffee 4.2 s (2.8 with the twin brewer), hot dog 7 s, slower as the power fades. | Count. Its lamp goes from blinking amber to green. | `ready` at the machine | – | – |

### 3.4 Handing over, and money

| Event | When | Seen | Heard | Read | Camera |
| --- | --- | --- | --- | --- | --- |
| **`serve`** `g, id, price, tip, streak, perfect`<br>`game.ts:758`<br>`sim/night.ts:926` | The right thing into the right hands. | It flies from the clerk's hand to theirs, 0.2 s, arc 0.45, and they hold it from then on. Burst over the counter (1.7, 1.15, their z): 14 cubes if `perfect`, else 6; `#ffe14a #fff6c8 #ffb21e`, speed 1.1, up 2.6, 0.6 s, size 0.045. Their face goes happy and they bounce (0.06 at 9 rad/s) for the 1.15 s until they leave. Every fifth right one in a row the clerk smiles and bounces for 0.6 s (0.06 at 9 rad/s; the same `cheer` in all three places). | `till`, pitch 1 + 0.04 × min(8, streak). If `perfect` also `perfect`, one bar higher each time, up to the twelfth. Every fifth in a row also `streak`. Their voice, happy, 0.18 s later, at the place | Price: `€4`, and small and green beside it `+€2 tip` or `+€1.50 tip` (tips are whole or half euros; nothing if there is none). Hangs left of (1.7, 1.25, their z); of somebody left behind, of where they are. Bubble, tone `thanks`, green: their thanks, at most 2.2 s. The money sticker stamps up. | – |
| **`refuse`** `g, id`<br>`game.ts:753`<br>`sim/night.ts:904` | The wrong thing, but harmless. It stays in the hand. A streak of 3 or more is lost first (`streak-lost`). | They talk for 1.3 s. Their face does not change. | `refuse`, and their voice, upset, at the place | Bubble, tone `hint`, yellow: their hint for what they need. On the first wrong try, if they have something to say about that thing, that comes first: *What would I do with bread? Is it wool? It has to be wool.* Tip `wrong`, 7 s: *Wrong thing, but listen: what they say next is a clue.* | – |
| **`impulse`** `g, id, ref, price`<br>`game.ts:772`<br>`sim/night.ts:545` | Somebody helps themselves on the way past. | Count. | `coin` at the shelf | Price at the shelf, y 1.2. | – |
| **`coin`** `g, x, z, amount`<br>`game.ts:777`<br>`sim/night.ts:553` | Somebody puts money in the gumball machine (€1), claw machine (€2) or photo booth (€3.50) on the way past. | – | `coin` at the machine | Price at the machine, y 1.5. | – |
| **`streak-lost`** `was`<br>`game.ts:814`<br>`sim/night.ts:605`, `:763`, `:900` | A run of 3 or more ends. Sent just **before** the `strand`, `harm` or `refuse` that ended it. | The yellow run sticker goes. | `streak-lost`; the radio's tape sags for 0.7 s | – | – |

Order in one step when everything happens at once: `serve`, `met`, `learned`, `trust`, `keepsake`.

### 3.5 Trouble

| Event | When | Seen | Heard | Read | Camera |
| --- | --- | --- | --- | --- | --- |
| **`harm`** `g, id`<br>`game.ts:781`<br>`sim/night.ts:767` | The wrong thing, and it hurts. Always followed by `incident`. The thing stays in the hand. Beetroot and Statue also start this by themselves when they catch sight of pickles on a shelf (within 1.4 walking, 2.5 waiting); then `id` is `pickles`. | – | `harm`, and their voice, upset, at the place; the tape drags for 1.6 s | Bubble, tone `upset`, orange, shaking: their cry, at most 3.4 s. | – |
| **`incident`** `g, species, x, z`<br>`game.ts:785`, `:862`<br>`sim/night.ts:787` | Straight after `harm`. Also after the `walkout` of a regular; then nothing is said. | The coat comes off in a burst of cloth and the scene of section 4 plays. | `incident-<species>` at the place; the tape drags for 2.4 s | Frost only, tip `ice`, 7 s: *It’s frozen the floor. You’ll slide on it. Road salt melts it.* | Shakes, unless switched off: person 0, moth 0.2, reservoir 0.55, beetroot 0.25, pigeons 0.6, frost 0.4, statue 0.5, fossil 0.9, signal 0.45. |
| **`tube`** `i, on`<br>`game.ts:788`<br>`sim/night.ts:803` off, `:1161` on | Off: the moth reaches a tube. On: the clerk fits a bulb while standing under it. | The tube flickers for 0.4 s (unless flicker is off), then its light fades out or in. | `tube-off` / `tube-on` | Off, tip `tube`, 9 s: *That light is out, and an unlit floor shows nothing. Bring a light bulb and stand under it.* | – |
| **`knock`** `id, ref`<br>`game.ts:793`<br>`sim/night.ts:874` | Pigeons (4) and Fossil (3) knock things off shelves. | Count. It flies shelf → floor, within 0.7 to either side and 0.6 in front, 0.5 s, arc 0.5, and is gone; a patch of mess is left. | `drop` at 0.6 of its level | – | – |
| **`power`** `on`<br>`game.ts:798`<br>`sim/night.ts:846` off, `:186` on | Off: 0.4 s into Signal's scene. On: 9 s later, as the light passes half way back. | The strip lights, and the light the shop throws on the pavement, fade in about 0.2 s and come back in about 0.6 s. Indoors a dull red-grey is left (`0.16, 0.075, 0.06`). Machines stop, the fridge falls silent, the rain sounds a third louder. Street lamps and the bus stay lit whatever the words say, and so do the fridges' headers in the floor. | `power-off` / `power-on`; the radio winds down and up again over 1.25 s | Off, tip `power`, 7 s: *The whole street is dark. It comes back by itself, but nothing reflects until it does.* | – |
| **`salted`**<br>`game.ts:839`<br>`sim/night.ts:1166` | Road salt on ice. | The ice is gone at once. The salt leaves the hand. | `salt` | – | – |

### 3.6 Missed buses and help

| Event | When | Seen | Heard | Read | Camera |
| --- | --- | --- | --- | --- | --- |
| **`strand`** `g`<br>`game.ts:802`<br>`sim/night.ts:621` | Time is up and they were not served. | Upset from here on: leaning in 0.12, head down 0.22, worried face. They leave the counter for a free seat on a bench, or for the first free one of six places to stand (by the window, by the back wall). Sitting halves how fast they lose patience. | `strand`; the tape drags for 1.2 s. No voice | News, orange: *Somebody missed their bus*. Tip `strand`, 9 s: *They’ll wait a while. Bring them what they need and they’ll lend a hand until morning.* Their bubble keeps what they last said and gains an orange bar along the bottom that empties over 48 s of patience. | – |
| **`help`** `g`<br>`game.ts:807`<br>`sim/night.ts:636` | 1.15 s after thanking, if their bus has gone. | They start mopping or filling shelves until morning. | `help`. No voice | Bubble, tone `note`, dark green, 4.5 s: what they say about it. | – |
| **`walkout`** `g`<br>`game.ts:810`<br>`sim/night.ts:410` | Their patience ran out. One point of trust lost. | A person leaves on foot, along the pavement to either side. A regular first plays its whole scene, mess and all. | `no` | News, orange: *Somebody gave up waiting*. A person says *Forget it. I'll walk.*; a regular says *I'll walk.* after its scene. Both tone `note`. | From the `incident` that follows. |

### 3.7 Getting to know them

| Event | When | Seen | Heard | Read | Camera |
| --- | --- | --- | --- | --- | --- |
| **`met`** `species`<br>`game.ts:817`<br>`sim/night.ts:929` | First time this kind of customer is served. | Nothing yet. Remembered for the `learned` that always follows. | – | – | – |
| **`learned`** `species, need`<br>`game.ts:820`<br>`sim/night.ts:934` | First time this need of theirs is met. | – | `learned` | News. Just met, 3.6 s: portrait, picture of the thing, *New in your notes*. Else, 2.6 s: picture of the thing, *Added to your notes*. | – |
| **`trust`** `species, level, g`<br>`game.ts:827`<br>`sim/night.ts:946` | Trust passes 2 (level 1), 4 (level 2), 7 (level 3). | – | Levels 1 and 2: `trust` | News, 4 s, with portrait. Level 1: *The moth remembers you*. Level 2: *The moth likes it here*. Pigeons are many: *The pigeons remember you*, *The pigeons like it here*. Level 3 says nothing: the keepsake follows. | – |
| **`keepsake`** `species, g`<br>`game.ts:835`, `:458`<br>`sim/night.ts:951` | Level 3, the first time. | See *Somebody hands something back* in section 7. | `keepsake` | The card, 1.3 s later. **Their thanks for this sale are never shown or spoken** (`says` is already empty). | Goes to them: (x + 0.4, z + 0.7), view 4.3, until the card is closed. |

### 3.8 The end of the night

| Event | When | Seen | Heard | Read | Camera |
| --- | --- | --- | --- | --- | --- |
| **`dawn`**<br>`game.ts:842`<br>`sim/night.ts:328` | The last bus on the board is out of sight. 16 s to go. | It has been getting light since 04:35 by the wall clock. Helpers and anybody left behind go home on foot. | `dawn`, and the music changes to dawn | Board: `LAST BUS GONE`, `CLOSING`, a bar that empties over 16 s. Helpers: *It's getting light. I'll walk from here.* Others: *I'll walk.* The skip label says *Close up now*. | – |
| **`last-bus`**<br>`game.ts:846`<br>`sim/night.ts:351` | Instead of `over`, on a night after all eight keepsakes are back and Odete's last note has been read, until an ending is chosen. | The sky goes back to the light of about 05:10 (0.45). A bus with `NOT IN SERVICE` on it comes in as any other. The clerk may walk out of the door. | `bus-in`. The radio stops | Slip, until something is chosen: *There’s one more bus. Walk out to it, or stay behind the counter.* Board: `NOT IN SERVICE`, full bar. Labels: *Get on* at either bus door, *Stay* behind the counter. | Outside (z < 0) it goes to the pavement: (5, −0.6), view 7.4. |
| **`board`**<br>`game.ts:850`<br>`sim/night.ts:1171` | The button at a door of the last bus. | The leaving ending, section 7. | | | |
| **`stay`**<br>`game.ts:853`<br>`sim/night.ts:1176` | The button behind the counter while it stands there. | The staying ending, section 7. | | | |
| **`over`**<br>`game.ts:856`<br>`sim/night.ts:255` | 16 s after `dawn`, or when skipped. | Closing up, section 7. | | | |

## 4. The scenes trouble makes

`sim/night.ts:771-865` for what happens, `view/cast.ts:129-283` for what is seen. The bus does not
wait for any of it.

**Every scene begins and ends the same way.** The coat vanishes in one frame, in a burst at y 0.9:
26 cubes in the coat's own colour, one a fifth lighter, one a fifth darker, and white (speed 1.8,
up 2.4, 0.6 s, size 0.07). The true body is now seen above the floor as well as in it. When the
time is up the coat is back with the same burst, they walk to their place at the counter and say
their hint (`ask` again). If their bus's time ran out meanwhile they are left behind
(`strand`); if it has driven off, or this was a walkout, they say *I'll walk.* and go. While it
lasts they look worried, except the moth, who is delighted.

| Who | Lasts | What happens to the shop | What is seen |
| --- | --- | --- | --- |
| Moth | 3.6 s | 1.2 s: the nearest tube that still works goes out (`tube`), and dust falls under it (radius 0.6). | Flies to that tube in 1.2 s, slowly at first (`k^1.6`), 1.05 up, trembling (±0.12 at 17 and 13 rad/s, ±0.06 at 24). Circles it. Scales `#f7dca2 #f0b96a` fall every 0.05 s. Comes down in the last fifth. |
| Reservoir | 4.6 s | 0.5 s: the floor within 2.3 is washed (dirt −0.9) and wet, the best mirror in the game, and a puddle lies there for 15 s (radius 1.7, slows the clerk to 0.8, slippery). | Collapses in 0.5 s to 3 % of its height and 1.9 times its width. Water `#8fe0ff #4fb8e8 #e6fbff` thrown 12 at a time every 0.04 s for 0.7 s, speed 3.4. Rises again in the last 28 %. |
| Beetroot | 5.2 s | Runs about the shop at 4.4 tiles a second between random free spots, its boots as muddy as when it came in, dropping soil (radius 0.42) about seven times a second. | Worried brows. Nothing thrown. |
| Pigeons | 6.4 s | 0.1 s: four things are knocked off racks, stands and freezers (`knock`), nine patches of mess (radius 0.35) appear anywhere. | The heap breaks up in about 0.45 s, seven birds circle the shop up to about 3 across, back together in the last 0.6 s. A feather `#9aa8c0 #eef0f2 #6d7b98` every 0.09 s, falling slowly. |
| Frost | 3.2 s | 0.6 s: ice, radius 1.7, 34 s, centred 0.4 right and 0.3 nearer than where it stands; the floor under it is half cleaned and wet. | Stamps: hops of 0.14 at 9 rad/s, dying away, shaking ±0.05 rad. Chips `#ffffff #cfefff #8fd4f5` six at a time every 0.07 s. |
| Statue | 15 s | Nothing at all, except that it will not move. | Dust `#e9e6da #cfcabb #b7b2a4`, 16 at a time, for 0.35 s. Then it is completely still: no breath, no blink. Fifteen seconds of the bus's time. |
| Fossil | 2.6 s | 0.5 s: three things are knocked down; the driver heard it, so the bus leaves 8 s sooner if it had over 14 s; everybody else who is waiting looks worried from now on. | Rears back 0.32 rad and swells by 16 % and down again, over 1.4 s, jaw going. |
| Signal | 3 s | 0.4 s: the power goes for 9 s (`power`). | Shakes ±0.06 rad, dying away. Sparks `#ffffff #ff4fa0 #4dffb8 #ffe04a` three at a time every 0.06 s. |
| Person | 1 s | – | Cannot happen: nothing harms a person, and a person who gives up just leaves. Its sound and time exist all the same. |

Ice is a pale disc, `#bfeaff` at 30 %, that shrinks over its last 3 s. A puddle is only the wet
floor itself.

## 5. What is always on screen

`ui/hud.ts`. Everything fades with the scene (0.16 s) and as a whole in 0.25 s.

**Board**, top middle: 160 × 13 lamps, amber on black. Lamps come on fast (14 a second) and die away
slower (9 a second). Text starts at lamp 2, the right-hand text ends at 158, the bar is 156 × 2 at
the bottom.

| Phase | Left | Right | Bar |
| --- | --- | --- | --- |
| Between buses, and as one comes in | `N12 LAMP WORKS` | `DUE 0:22` | none |
| Standing at the stop | `N12 LAMP WORKS` | `LEAVES 1:24` | what is left of its time: green `#6dff8f` over half, amber `#ffb21e` under, red `#ff4a2a` under 10 s; then board frame and digits swap with amber twice a second |
| Time up, doors shut, driving off | `N12 LAMP WORKS` | `LEAVING` | none |
| Dawn | `LAST BUS GONE` | `CLOSING` | what is left of 16 s, amber |
| The last bus | `NOT IN SERVICE` | – | full, amber |
| Over | `NO SERVICE` | – | none |

With Pigeons' hat, between buses and as one comes in: a face of 7 × 7 lamps for each person on it,
in order, 8 apart, in their own colour (`ui/hud.ts:20-30`): person `#ffd9a0`, moth `#ff9a4a`,
reservoir `#5fd0ff`, beetroot `#ff5fa8`, pigeons `#b9c6e6`, frost `#e6fbff`, statue `#e9e6da`,
fossil `#9be06a`, signal `#ff6fd0`.

**Money**, top right: an orange price sticker with two decimals. Going up it stamps (from 118 % and
−3°, 0.22 s in four steps), going down it dips 2u (0.25 s). The till on the counter shows the same
sum in green dots. Under it, from the second right thing in a row: `3 right first time  +€1`, the
sum being what the next tip gains: `min(6, streak − 1) × €0.50`.

**In your hands**, bottom left: a tray with a picture of each thing, the one on top bright and the
others dimmed to 62 %; beside it the name of the top one, and under that `Q  next item` if there is
more than one. With a crate: `Stock crate`, `Fills one shelf` or `Fills 2 shelves`.

**Keys**, bottom right: `Space Mop`, `Tab Who wants what`, `Esc Pause`. In front of them, only when it
would do something, `R` and *Next bus, please* (no bus, over 3 s to wait, nobody about but helpers
and leavers, and the first night's teaching finished), or *Close up now* (dawn). With touch: `Mop`,
`Notes`, `Pause` as buttons, orange while mopping is on.

**Label** for whatever the button would act on: yellow, key cap `E` in front, at the thing. Grey if
it would not work. `ui/hud.ts:319-357`

| At | Says | Works |
| --- | --- | --- |
| A customer, something in hand | *Give cheese sandwich* | yes |
| A customer, empty hands | nothing | (talks) |
| A shelf, room in hand | *Cheese sandwich* `4 left` (machines without the number) | yes |
| A shelf, hands full | *Swap for cheese sandwich*; if the thing on top belongs there *Put cheese sandwich back* | yes |
| A shelf, nothing on it | *Cheese sandwich, sold out* | no |
| A machine, not ready | *Coffee, 40%* | no |
| A shelf, crate in arms | *Fill up cheese sandwich* `−€7.50` (what it will really cost with the money there is) | yes |
| The same without money | *No money for stock* | no |
| A place with no product, crate in arms | *Nothing is kept here* | no |
| Stockroom door | *Fetch a stock crate*, or *Put the crate back* | yes |
| Under a dead tube with a bulb | *Fit the new bulb* | yes |
| Ice, with salt | *Salt the ice* | yes |
| Last bus's doors / behind the counter | *Get on* / *Stay* | yes |

**Brackets**, orange `#ffb02e`, four corners on the floor round the same thing: shelf 1.04 across,
customer 0.72, tube 1.3; they breathe ±3.5 % at 6 rad/s. None for till shelves, stockroom, ice or the
last bus. `view/world.ts:522`

**Bubbles**: 17u left of a point 2 % above the head, tail down. The nearest to the camera sits
lowest; any that would cover another moves up over it, 3u apart. Time each stays: `ask` and `hint`
until something changes, `thanks` 2.2 s, `note` 4.5 s, `upset` 3.4 s and only while the scene runs.
During a close-up the news is hidden. While a sheet is open slip, bubbles, prices, news and label are
hidden.

## 6. The first night's teaching

`coach.ts:45-103`. Only on night 1 of a save that has never finished it (`basics` not in `taught`).
While it runs, no tip but `late` is shown, and a tip that was skipped is not used up. Words:
`native/data/coach.json`.

| Step | Slip | Goes on when |
| --- | --- | --- |
| `mop` | *The day shift left the floor like this. Hold* `Space` *and walk to mop it.* Touch: *… Tap* **Mop***, then drag to clean it.* | Enough mopped (1.4), then for 6 s *Clean floor shines. The part in front of the counter matters most.*; or somebody is at the counter. |
| `wait` | – | Somebody is at the counter. |
| `take` | *They want feeding. Walk up to a shelf and press* `E` *to take something.* Touch: *They want feeding. Tap a shelf to fetch something from it.* | Something is in hand. If nobody waits any more, straight to `free`. |
| `give` | *Go round behind the counter and press* `E` *to hand it over.* Touch: *Now tap the customer to hand over the cheese sandwich.* | Somebody is served, then for 4 s *That was an easy one.* If the hand is empty again, back to `take`. |
| `free` | tips work | The first moth is waiting at the counter (once per save). |
| `moth` | *Look down. You can’t see them properly in that floor. Mop where they’re standing.* | It can be seen well enough: `night.sight(moth) > 0.24`, that is clean × lit. Then the slip goes, and the **reveal** happens (section 7). 2.6 s later, slowed: *Same words. Different customer. What would* **that** *eat?* |
| back to `free` | If four or more are served, once: *What you work out gets kept in your notes. Press* `Tab` *to see them.* 8 s. Touch: *What you work out gets kept in your* **notes***.* This is also what makes *Next bus, please* appear, for good. | – |

Two faults worth not copying, both seen by playing night 1 with a bot
(`FEATURE_PARITY.md`, last section): if fewer than four are served when the first moth leaves the
counter, `basics` is never learned in that save, so the notebook tip and the *Next bus, please*
label never come; and slips without a time stay up if their step ends another way.

## 7. Changes of mode

`game.ts:220-516`. Every change goes through a **cut**: what is on the screen fades in 0.16 s while
the picture goes to black in 0.28 s; in the dark the new scene is set up and the camera is placed
without a move; then the picture comes back in 0.45 s. No key counts meanwhile. A second cut asked
for during a cut is ignored.

### Starting the game → title

`game.ts:246`. The picture comes up out of black. The save is read. The shop is seen from across the
road, in the dark, with the player's own floor, sign and fittings, the clerk alone behind the counter,
rain falling. Camera FRONT. Music `title`. The board across the top is dark for half a second, then **NIGHT SHIFT** runs in
from the right like a destination, 58 lamps a second, and stays. (With camera shake and flicker both
off it is simply there.) Bottom left: *Start the first night*, or *Continue to night 7*; below it
*Settings*.

### Title → play

`game.ts:263`. Sound `start`, cut. With a save: the day screen before that night. Without: night 1
begins, with Odete's first note on top (*You must be nights…*) and the button *Pick up the mop*. The
shop stands still until it is closed.

### Into a night

`game.ts:276`. From the day screen: *Open up*, sound `open-up`, cut; in the dark tonight's delivery is
paid for and put on the shelves and the game is saved. The clerk stands out on the shop floor
(3.1, depth − 1.5), or on the nearest tile with room, turned 0.5 rad. Board, money and keys come up. Music `night`. The clock says 22:00. A night
starts with the day's dirt, thickest in front of shelves, counter and door: at full strength on night 1,
62 % later, 50 % once the umbrella is back.

### Pause, notebook, notes: sheets

`ui/stack.ts`, `game.ts:432-456`. The room behind goes dark green (66 %, 0.12 s) and the sheet rises
10u into place (0.16 s). Sounds `open`, `shut`, and `move` for each step between buttons. At night
the music goes behind a wall and the shop stands still. Pause and notebook open with their key in night and day.
Esc or a click beside them closes pause, notebook and Odete's notes; the receipt and the keepsake card
need their button. The game pauses itself when its window is hidden during a
night, and all sound stops while it is hidden (`game.ts:185-188`).

*Leave for the title screen. Tonight starts again next time*: cut to the title; the night is not
saved. *Start over from night 1* is on the title only, asks once more by changing to *This clears the
shop you have. Press again to do it*, then wipes and cuts to the title.

### The floor first gives somebody away

`game.ts:509`. Once in a save. Slow motion at 0.3 for 2.4 s. The camera goes to (x + 0.5, y 0.4, z + 1.0),
view 4.4, faster than usual (rate 5), stays 2.4 s and goes home. The floor's mirror deepens
(`uDeep` → 1, rate 3) while it is there. Sound `reveal`; the radio drops to 12 % for 4 s. News hidden,
board and money stay.

### Somebody hands something back

`game.ts:458`. The shop stands still, keys are dead. Their coat comes off for good in its burst of
cloth. The camera goes to (x + 0.4, z + 0.7), view 4.3, mirror deepened. Sound `keepsake`, radio down
for 3.2 s. After 1.3 s the card: left, a picture of them as they are; right, what they say, the thing's
name in large yellow, what it does and a full stop, and *Take it*. The badge has instead *The badge
has a name on it. You can read it now.*, a field (`Your name`, at most 12 letters, not empty) and
*That’s me*. On closing: the name is kept (on disk only when the night closes, like all the rest), the thing is on the clerk's reflection from that moment, the
clerk smiles and bounces (0.6 s), the camera goes home, the shop moves again. If two were earned at
once the second follows at once.

### Closing up → receipt

`game.ts:297`. Event `over`. Goals are paid, the night is counted up by one, a till under €12 is made
up to €20, the game is saved. Board and keys fade. Music `dawn`. The camera stays. The tubes go out
one after another, the first after 0.9 s, then every 0.34 s, each with a `tube-off` (0.7 of its level,
3 % higher each time). Over that, at once, the receipt prints, 62 ms a line, 150 ms after each rule,
each with `print`. The first press finishes the printing, the next closes it: *Lock up*. If a float was
given the till shows €0.00. Then a cut to the day.

### Day

`game.ts:314`. Late afternoon light (0.24), half the rain, wall clock at 21:45. The clerk stands idle
behind the counter (0.55, 3.2). The camera looks at the whole floor from higher up. Music `day`. The
panel is there as the picture comes up, always on its first tab. Then the post, `game.ts:344-367`, one pink
note at a time with *There’s another one* while there are more and *Got it* on the last, in this order:

1. The morning after an ending: *You'll be the new nights…* or *You stayed…*, once.
2. The float: *Till was empty, so I've left you a float…*, whenever one was given.
3. Odete's note for this night (one night late, see `FEATURE_PARITY.md`; skipped on the morning after an ending).
4. One for each thing handed back that she has not yet written about.
5. With seven back, once: what the box under the counter is.
6. With all eight back and no ending yet, once: the one more bus. `{name}` is the name on the badge.

The game is saved before the first is shown.

### The last bus leaves: two endings

`game.ts:371-428`. Board and brackets go, the night is counted and saved, the sky is at 0.45, music
`ending`. The camera stays where it was.

| | Got on | Stayed |
| --- | --- | --- |
| Clerk | gone from the shop at once | stays where they are |
| Doors shut (`bus-shut`) | 1.2 s | 2.6 s |
| Drives off (`bus-out`) | 2.3 s | 3.7 s |
| Out of sight | 5.5 s | 6.9 s |
| Then | Cut to the front of the shop from across the road: FRONT with view 7, at half brightness. | The picture fades to half brightness where it is. |
| First line | 1 s after the cut | 0.6 s later |
| While the lines run | The camera draws back, view + 0.32 a second. | Third line: straight cut to the cleanest-looking open floor, the clerk standing on it with empty hands, a patch of radius 3 mopped and wet in front of them, brightness 0.8, mirror deepened, camera 0.8 ahead of them at floor height, turned with them, pitch 40, view 4.1. In the floor is a whole person now, with everything on that was handed back. Fifth line: that person waves by themselves, and smiles. |
| After | Cut to the title. | Cut to the title. |

Each line fades in over 0.6 s in the lower middle and stays 2.8 s plus 0.05 s for each letter; a press
moves on once it has been there 0.35 s. The lines are `ENDING_GO` and `ENDING_STAY` in
`native/data/story.json`. The next morning the shop goes on as before, with the matching note.

## 8. The camera

`game.ts:29`, `:516-567`, `view/stage.ts:81-116`. It looks at a point on or above the floor from a
heading (`yaw`, 0 = from straight behind, positive = from the right) and a height angle (`pitch`),
with a 24° lens. `view` is the height of the picture in tiles at that point; on windows narrower than
1.28 : 1 it draws back by `lerp(1, 1.28 / aspect, 0.8)`. Every value glides to what is wanted at the
rate given (`1 − e^(−rate × t)`), in real time.

| When | Looks at | Yaw | Pitch | View | Rate |
| --- | --- | --- | --- | --- | --- |
| Title, leaving ending | (4.4, 2.15, 0) | 192 | 5 | 7.6 (ending from 7, growing 0.32 a second) | 3 |
| Night | x = w/2 − 0.25, then 12 % of how far the clerk is from it; z = depth/2 − 0.55, then 14 % of the same (not beyond the kerb); y 0.6 | 28 | 35 | 8.3 × (0.35 + 0.65 × max(w/9, depth/8)): 8.3 in 9 × 8, 9.5 in 11 × 8, 9.65 in 11 × 10 | 3 |
| Night, upright window | the same with 42 % sideways, and moved so the shop sits lower | 28 | 35 | same | 3 |
| Night, window under 460 px high | 40 % along instead of 14 % | 28 | 35 | same | 3 |
| Clerk outside (last bus) | (5, 0.6, −0.6) | 28 | 35 | 7.4 | 3 |
| First moth | (x + 0.5, 0.4, z + 1.0) for 2.4 s | 28 | 35 | 4.4 | 5 |
| Keepsake | (x + 0.4, 0.4, z + 0.7) until the card is closed | 28 | 35 | 4.3 | 5 |
| Day | the middle of what the panel leaves free, y 0.7 | 28 | 47 | whole floor, plus 1.7 across and 2.2 along | 3 |
| Staying ending | 0.8 in front of the clerk, y 0 | their heading | 40 | 4.1, cut | – |

Shake: a strength from 0 to 1 that runs out at 1.7 a second; the picture moves by its square × 0.12
tiles, at 71 and 83 rad/s. Off if *Camera shake* is off; off to begin with where the system asks for
less motion. Nothing but the scenes shakes the camera.

## 9. What each sound is

`audio/sfx.ts:41-225`. All are made from tones and noise; the native ones are new recordings and
renders, but each should say the same thing in about the same time.

| Name | Line | Is | Used for |
| --- | --- | --- | --- |
| `move` | 43 | one tiny high blip | stepping between buttons |
| `tab` | 44 | a paper tick | tabs, choosing a fitting |
| `open` / `shut` | 45, 46 | a sheet of paper swishing up / down | sheets |
| `start` | 47 | a thud and four struck bars climbing A E A B | leaving the title |
| `no` | 51 | two low buzzes, falling a little | nothing there, no money, no room |
| `print` | 52 | 34 ms of printer | each line of the receipt |
| `take` | 58 | a rustle and a rising blip | off the shelf |
| `putback` | 59 | a falling blip and a tap | back on it, cancelling |
| `crate` | 60 | a thud and three clinks | crate picked up |
| `drop` | 61 | two thuds and clinks | crate down, things knocked over |
| `restock` | 62 | four clinks in 0.19 s | shelf filled |
| `ready` | 63 | two high pings 0.16 s apart | machine done |
| `salt` | 64 | grains, then a fizz of 0.4 s | ice melted |
| `till` | 70 | click, drawer, bell of 0.42 s | a sale |
| `perfect` | 75 | one struck bar, higher each time: 0 2 4 7 9 12 14 16 19 21 24 26 28 half-tones over G4 | right first time |
| `streak` | 76 | five quick bars, C E G C E | every fifth in a row |
| `streak-lost` | 77 | three soft notes sinking, G E C | a run of 3 or more gone |
| `coin` | 78 | two bright coins | impulse, coin machines |
| `refuse` | 79 | two dull notes, E flat, B flat | wrong but harmless |
| `harm` | 80 | a deep thud and a sour chord, 0.6 s | wrong and it hurts |
| `learned` | 84 | four strokes of a pencil, then E B | notebook |
| `trust` | 89 | two soft four-note chords, at 0.35 and 0.77 s | they like you better |
| `keepsake` | 90 | nine rising bars over strings that swell, 3.2 s | something handed back |
| `help` | 94 | E A C sharp | a helper starts |
| `strand` | 95 | a bus chord sinking away to the right, then D A | missed the bus |
| `chime` | 102 | the door's ding-dong, E C | somebody comes |
| `open-up` | 103 | fifteen slats of a shutter in 0.6 s, a thud | the day ends |
| `tube-on` / `tube-off` | 112, 116 | three pings and a hum / one plink | tubes |
| `power-off` / `power-on` | 117, 122 | thud, crack, 1.1 s winding down / thud, winding up, five pings from left to right | power |
| `dawn` | 127 | six rising bars with slow strings, 3 s | dawn |
| `reveal` | 131 | half a second of indrawn breath, a boom, five glassy notes ringing 2.6 s | first moth |
| `bus-in` | 140 | engine falling for 3.2 s, brakes squealing faintly from 1.9 s | |
| `bus-stop` | 147 | air, doors, a bell at 0.62 s | |
| `bus-shut` | 153 | doors, a thud, air | |
| `bus-out` | 154 | engine climbing for 2.7 s, away to the right | |
| `honk` | 159 | two blasts of two notes, short then long | under 10 s |
| `tick` | 160 | a blip, 1½ half-tones higher each second | each of the last 5 s, while anybody off this bus is unserved. Sent by the sound desk itself (`audio/sound.ts:273`) |
| `slip` | 224 | a whistle going up, 0.24 s | the clerk starts to slide (`audio/ambience.ts:300`) |
| `incident-moth` | 164 | a flutter of 1.6 s, three taps on glass | |
| `incident-reservoir` | 169 | a great splash, then a dozen drips | |
| `incident-beetroot` | 177 | three wails, each a little lower | |
| `incident-pigeons` | 185 | sixteen wing claps, three coos | |
| `incident-frost` | 189 | cracks running out, a chord of glass, wind | |
| `incident-statue` | 194 | stone grinding for a second, then a heavy thud | |
| `incident-fossil` | 200 | a roar, two stamps at 0.9 and 1.25 s | |
| `incident-signal` | 205 | static, five beeps, a whine falling | |
| `incident-person` | 163 | two tuts | never heard |
| `buy` / `sell` | 212, 213 | till and a thud / a swish and three falling coins | day screen |
| `lift` / `place` / `nudge` / `turn` | 214-217 | up / down with a thud and clinks / one scrape / three ratchets | moving fittings |
| `paint` | 218 | two strokes of a brush | looks |
| `step`, `splat`, `squeak` | 221-223 | – | never used |

Three of them quieten the radio to 12 %: `reveal` 4 s, `keepsake` 3.2 s, `dawn` 2 s. Four make its
tape sag: any `incident-` (all the way, 2.4 s), `harm` (0.8, 1.6 s), `strand` (0.5, 1.2 s),
`streak-lost` (0.4, 0.7 s) (`audio/sound.ts:24-26`).

## 10. Music, air, feet and voices

**Music by scene**, `audio/sound.ts:190-219`. Six tunes: Bay Four, Lamp Works, The Reservoir,
Allotments, Twenty-two, Cold Stores. A new scene's music starts 1.5 s after the old has faded.

| Scene | Plays |
| --- | --- |
| Title | Bay Four, very slow (0.6), celesta over vibraphone, no drums |
| Night | A different tune each night, `(night − 1) mod 6` in the order above, then on through the others. A small tinny radio (0.92). |
| Night with the jukebox | The Reservoir, Cold Stores, Lamp Works, fuller and louder |
| Night, reception going odd, from night 7 | By `(night × 3) mod 5`: 0 nothing wrong; 1 organ takes the tune; 2 slower and two half-tones flat; 3 somebody whistles it; 4 celesta, slower, thin drums. So 7 organ, 8 celesta, 9 flat, 10 normal, 11 whistle, and round again. |
| Dawn and receipt | Allotments, slow, nylon guitar alone |
| Day | Allotments, Lamp Works, Twenty-two, starting at `night mod 3`, quieter, less drums |
| Last bus coming | Silence |
| Endings | Bay Four, slow, vibraphone and keys, close and clear |

**The radio listens** (`audio/sound.ts:250-276`): in the last 9 s of a bus, while somebody off it is unserved, an
extra shaker builds; from a run of 3 a vibraphone joins an octave up and later a tambourine, full at 10;
in a power cut it winds down, and up again after, 1.25 s each.

**Air** (`audio/ambience.ts`): strip lights hum for as many tubes as are lit; the fridge hums if there is one and
there is power; rain on glass, brighter while the doors are open and a third louder in a power cut, gone by
morning; a diesel ticks over while the bus stands; a car goes by every 22 to 62 s; drips off the awning; birds
from dawn on and all day: a robin, a blackbird, sparrows.

**Feet**: everybody's shoes give them away before the floor does, `audio/ambience.ts:242-281`; see
`CHARACTER_ROSTER.md`. A step sounds for each print left on the floor. Outside at 0.3, in the doorway
at 0.7. The clerk at half, 0.72 with a crate, none while mopping: the mop swishes and now and then squeaks, the
buffer whirrs.

**Voices** (`audio/voices.ts`): no words. Every line is spoken from its own vowels, one syllable for each
run of vowels, up to 6 to 13 of them, in a throat that belongs to the kind of customer: also a clue. A
question rises at the end, a statement sinks. Happy is 2½ half-tones higher and quicker; upset 1½ higher,
quicker still, louder, and all over the place. Spoken when: `ask`, `talk`, `refuse` (upset), `harm`
(upset), `serve` (happy, 0.18 s later). Never for tone `note` and never by the clerk.

## 11. Between nights: what each action answers with

`ui/day.ts`. A **puff** is 12 cubes `#ffffff #dcefe4 #ffe14a`, speed 1.5, up 1.6, 0.5 s, size 0.05.

| Action | Heard | Seen | Read | Line |
| --- | --- | --- | --- | --- |
| Another tab, a shelf or fitting clicked, back | `tab` | the panel changes; brackets round the fitting | | 178, 308 |
| Stepping with arrows | `move` | | | 729 |
| Anything there is no money for | `no` | the money sticker turns dark red and shakes | | 233 |
| *Open up* with something needed missing | `no` | | *People will ask for wool socks you haven’t put out. Press again to open anyway.* (or *3 things*) | 202 |
| *Open up* | `open-up` | cut to the night | | `game.ts:329` |
| *Put out* something needed | `restock` | puff at the shelf | | 284 |
| *Buy one* (shelf and thing at once) | `buy` | puff | | 284 |
| The same, no floor left | `no` | | *No room left on the floor for another one. Move something first.* | 288 |
| Choose what a place holds | `restock` | puff at y 0.6; the goods appear, shown full | | 367 |
| Click what is there already | `putback` | the place is empty | | 368 |
| *Turn* | `turn` | it stands turned; tries all three other ways and one tile to each side | | 382 |
| *Turn*, impossible | `no` | | *No room to turn it there. Move it somewhere clearer.* | 393 |
| *Sell for €34* | `sell` | gone at once, puff at y 0.4. Nothing asks first. | | 397 |
| Buy a fitting | `lift` | a see-through copy where it would fit, following pointer or arrows | *Put it here for €34*, *Turn*, *Never mind* | 426 |
| Buy a fitting, nowhere to put it | `no` | | *There’s no room for one of those. Sell or move something first.* | 429 |
| Pick up a fitting (*Move*, or drag 9 px) | `lift` | the thing itself comes along | *Move it with the mouse or the arrow keys.* | 535 |
| One tile along | `nudge` | tiles under it green, or red with the reason; tiles that must stay free are amber | the reason | 558 |
| Turned while held | `turn` | | | 573 |
| Put down | `place`, new `buy` | three puffs along its front; a new shelf opens straight at *What goes here* | | 587 |
| Put down where it can't stand | `no` | a dragged one goes back where it was | | 589, 655 |
| *Never mind*, Esc | `putback` | back where it was | | 615 |
| Buy an improvement | `buy` | new floor or room: six puffs about the floor | | 454 |
| Floor, walls, counter, sign | `paint` | at once in the picture | | 472 |
| Apron | `paint` | the clerk has it on, smiles and bounces for 0.6 s | | 476 |
| A floor that needs better flooring | `no` | the money sticker shakes | *Needs ceramic tile*, *Needs terrazzo*, *Needs marble* | 487 |
| Sign text (12 letters, capitals) | nothing | the sign outside changes when the field is left, by Enter, Esc or a click; empty becomes BAY 4 | | 501 |

Reasons a fitting can't stand somewhere (`ui/day.ts:25`): *That’s through the wall. Something is there
already. The doorway has to stay clear. That’s where people stand to be served. Nobody could get past
that. You couldn’t reach the shelf behind it.*

Colours on the floor (`view/planner.ts:31-71`): can stand `#4dff9a` at 34 %, can't `#ff3d1f` at 46 %,
grid `#0d2b24` at 45 %, must stay free `#ffb21e` at 22 %.

## 12. Changes that send no event

The rules do these silently. The picture and the sound have to watch for them every frame.

| Watch | Shows as | Source |
| --- | --- | --- |
| Somebody within 1.2 of the door (or the clerk outside) | The sliding doors open (rate 11) and close (rate 5); the rain gets louder by as much | `view/world.ts:342-349` |
| `guest.state`, `path`, `speed`, `dist`, `heading`, `look` | Walking, looking about while browsing, turning the head to the clerk | `view/cast.ts:108` |
| `guest.seat` with an empty path | Sits | `view/cast.ts:120` |
| `guest.got` | Holds what they were given until they are gone | `view/cast.ts:91` |
| `guest.open` | No coat | `view/cast.ts:133` |
| `guest.chore` | A helper mops, or walks to the stockroom and shelves. No mop is drawn in the browser version. | `view/cast.ts:120` |
| `clerk.mopping`, `hands`, `crate`, `slide` | Mop out and swinging at 9 rad/s; things in hand; crate; wobbling ±0.14 rad while sliding | `view/cast.ts:415-457` |
| `guest.stepAt`, `clerk.stepAt` | A footprint has landed: one step is heard | `audio/ambience.ts:283` |
| `grime.changed` | The floor's dirt and water are drawn again | `view/world.ts:373` |
| `zones` | Ice disc; puddles are only wet floor | `view/world.ts:416` |
| `brewing(slot)`, `state.qty` | Machine lamps and progress | `view/world.ts:410` |
| `power`, `tubes[i]` | Light | `view/world.ts:351-372` |
| `clock` | Wall clock; from 04:35 the morning comes up over 85 minutes of it | `view/world.ts:337`, `:475` |
| Signal walking within 2.6 of a lit tube | It flickers, about twice a second | `view/cast.ts:198` |
| `streak` | Yellow run sticker; the band warms up | `ui/hud.ts:284` |
| `bus.left` | Board; ticks in the last 5 s; the shaker | `audio/sound.ts:269-275` |
| `save.money` | Sticker and till | `ui/hud.ts:273` |
| Any tube, any fitting | See *Fittings that live* in `FEATURE_PARITY.md` | `view/fittings.ts` |

## 13. Where a press goes

`game.ts:480-505`, `core/input.ts`. The first that applies takes it.

1. During a cut: nowhere.
2. A sheet is open: the sheet. Its own keys, then Esc, Tab, arrows, and `E` Enter Space on what is picked out.
3. Story lines are running: `E` Enter Space Esc or a click: next line.
4. Title: arrows and Tab between the two buttons, `E` Enter Space press.
5. Day: the panel (`R` turn, `M` move, `Q` next tab, arrows, Tab, `E` Enter Space, Esc back). What it doesn't want: Esc pause, `N` notebook.
6. Night, somebody handing something back: nowhere.
7. Night: Esc or `P` pause, Tab or `N` notebook. The rest goes to the clerk: `WASD` or arrows walk; `E` or Enter use; Space, Shift or the right mouse button mop; `Q` next thing in hand; `R` next bus.

Mouse and finger, night: a short press (under 0.35 s and 14 px) walks there, or walks to the thing
and uses it; held, the clerk follows the pointer (full speed from 0.63 tiles away). A click on the label
uses it; a click on a thing in the tray brings it to the top. Touch: `Mop` stays on until pressed
again.

Gamepad, night: stick or d-pad walk, A use, Y next thing, X or right shoulder or right trigger mop,
left shoulder or pressing the left stick next bus, Start pause, Select notebook. In menus: stick or d-pad as arrows (repeating every
0.2 s), A Enter, B Esc, X `R`, Y `M`, shoulders next and previous tab.
