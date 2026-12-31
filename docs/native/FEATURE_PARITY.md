# Feature parity

Everything a player can meet in the browser version (tag `browser-1.0`), one row each, so that
nothing is lost on the way to the native game. The browser version is right, also where
`docs/DESIGN.md` says something else. Where it is itself wrong, and what not to copy, is the
[last section](#29-where-the-code-and-designmd-differ-and-faults-worth-not-copying).

**Source** is a file and line under `src/`. **Check** says how to see it for yourself:

| Word | Do this |
| --- | --- |
| Replay | `python tools/native/gd.py headless res://tests/sim/parity.gd` says *the same* for every run. It plays 54 recorded runs of the browser version again on the native rules, whole campaigns, last buses, clumsy play and daytime shopping, and compares every number at every step and every event. A row marked Replay needs no other proof that the *rule* is right. It still has to be seen, heard and felt; `EVENT_MAP.md` says how. Run `idle` means: put `idle` behind the command, to play only that. |
| Test `shop` | `python tools/native/gd.py headless res://tests/sim/run.gd shop`. Parts: `sums words shop night saves replays campaign`. |
| Night 6, Day 6 | The real program, started at that night or at the day before it: `--night 6`, `--day 6`, with `--seed 4`, `--bot good`, `--fast`, `--shot <file> --after <seconds>` as wanted (`NATIVE_MIGRATION.md`, *Testing without a player*). |
| Picture `dawn` | Next to `docs/native/baseline/dawn.jpg`. How each was taken is in `baseline/README.md`. |
| Map 4 | What it should look and sound like is in `EVENT_MAP.md`, section 4. |

**Native** is for whoever checks: *yes*, *no*, or *changed*, with what and why. Empty means nobody
has looked. A row is only *yes* when somebody has seen or heard it in the native program.

Filled in on 31 December by the game engineer. *yes* alone: seen in the real program, most of it in
`python tools/native/gd.py shot res://tests/game/scenes.tscn --out x.png` (every moment of the
baseline and every slip of the coach) and `by_hand.tscn` (two nights and a day with real keys, mouse
and pad). *by Replay*: the rule is the same, and there is nothing or little to see. *(test ...)*: a
test of the running program says so. Where nobody has looked or listened, it says that.

Units: tiles, seconds, radians. `u` is one interface unit, 3 px at 1920×1080. A chance such as 40 %
is rolled by the rules' own random numbers, so Replay covers it.

1. [The night and its buses](#1-the-night-and-its-buses)
2. [Customers](#2-customers)
3. [Requests](#3-requests)
4. [When it goes wrong](#4-when-it-goes-wrong)
5. [Missing the bus, and helping](#5-missing-the-bus-and-helping)
6. [Mop, dirt and water](#6-mop-dirt-and-water)
7. [What the floor shows](#7-what-the-floor-shows)
8. [Light and power](#8-light-and-power)
9. [The clerk: walking, reaching, carrying](#9-the-clerk-walking-reaching-carrying)
10. [Stock, crates and machines](#10-stock-crates-and-machines)
11. [Money](#11-money)
12. [Trust and what comes back](#12-trust-and-what-comes-back)
13. [Notebook](#13-notebook)
14. [Odete's notes](#14-odetes-notes)
15. [The coach's hints](#15-the-coachs-hints)
16. [On screen at night](#16-on-screen-at-night)
17. [Camera](#17-camera)
18. [The day screen](#18-the-day-screen)
19. [Improvements, fittings and looks](#19-improvements-fittings-and-looks)
20. [Dawn, receipt, endings](#20-dawn-receipt-endings)
21. [Title, pause, settings, saving](#21-title-pause-settings-saving)
22. [Controls](#22-controls)
23. [Picture and automatic quality](#23-picture-and-automatic-quality)
24. [Making it easier to play](#24-making-it-easier-to-play)
25. [Music, radio, sound](#25-music-radio-sound)
26. [Street, shop and small life](#26-street-shop-and-small-life)
27. [Secrets](#27-secrets)
28. [Everything anybody says or writes](#28-everything-anybody-says-or-writes)
29. [Where the code and DESIGN.md differ, and faults worth not copying](#29-where-the-code-and-designmd-differ-and-faults-worth-not-copying)

## 1. The night and its buses

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| NGT-01 | A night runs from 22:00 to 06:00 by the clock on the wall. The clock follows how far the night's buses are, not real time: it never goes back, and runs at 1.2 minutes a second or 3.6 times what it is behind, whichever is more. | `sim/night.ts:212`, `view/shell.ts:332` | Replay. Night 1: watch the wall clock. | yes; the hands of the clock on the wall not compared |
| NGT-02 | Which buses, in what order, with how many people: the table under this one. The same night of the same game always brings the same buses and people (seed = game × 31 + night × 977), so what the day screen promises is what comes. | `sim/data/routes.ts:47`, `sim/day.ts:14` | Replay. Day 6, then Night 6: the same buses. | yes, by Replay |
| NGT-03 | A bus takes 3.4 s to come in. Its doors stay open `24 − 0.6n + people × (15.5 − 0.45n)` seconds, rounded, n being the night, at most 14. | `sim/data/routes.ts:86`, `sim/night.ts:17` | Replay. Board on night 1: *LEAVES 0:38*. | yes |
| NGT-04 | Quiet before the first bus: 26 s on night 1, else 22 s. Between buses `20 − 0.6 × night`, never under 13 s. | `sim/data/routes.ts:162` | Replay | yes |
| NGT-05 | People get off at the middle door, the first 0.7 s after the doors open, then one every 1.05 s. They get on at the front door. | `sim/night.ts:289`, `:580` | Replay. Picture `bus-open`. | yes, by Replay |
| NGT-06 | The bus leaves early: as soon as everybody off it is served and back on, helping, or left behind, but not in its first second. | `sim/night.ts:299` | Replay | yes, by Replay |
| NGT-07 | With under 10 s left and somebody not served it hoots, once. | `sim/night.ts:301` | Night 1, do nothing. | the rule yes; the hooting plays, nobody has listened to it |
| NGT-08 | At 0 s whoever is not served is left behind. The driver waits up to 14 s more for anybody being thanked or on their way out. | `sim/night.ts:306-309` | Replay | yes, by Replay |
| NGT-09 | Doors shut for 1 s, then 3.2 s to drive out of sight. Only then is the next one awaited. | `sim/night.ts:313-333` | Replay | yes, by Replay |
| NGT-10 | *Next bus, please*: cuts the quiet time to 1.2 s. At dawn the same key closes up at once. | `sim/night.ts:271`, `:250`, `game.ts:925` | Test `night`. Night 5, `R` when the shop is empty. | yes |
| NGT-11 | Who is on a bus depends on its route (second table). Other people's regulars stray onto it: 30 % of people on the N1 on night 2, 35 % on the N1 on nights 3 and 4, 28 % on every bus from night 5. A route always brings at least one of the people it is known for. | `sim/data/routes.ts:140-148` | Replay | yes, by Replay |
| NGT-12 | From night 9 the routes are drawn: the first bus is an N1 half the time; the rest never the same twice running, and more often the routes whose regulars trust the clerk least (`0.35 + 3 − trust`). | `sim/data/routes.ts:122-132` | Replay | yes, by Replay |
| NGT-13 | Needs and lines are dealt like cards, from a shuffled pile for each kind of customer and each need, so nothing comes three times running. | `sim/data/routes.ts:92-108` | Replay | yes, by Replay |
| NGT-14 | Night 1 is written by hand. Bus 1: a person, *I could eat.* Bus 2: two persons, *Bit cold tonight.*, *Something for the journey?* Bus 3: a moth, *I could eat.*, the same words. Bus 4: a person, *I'm parched.*, a moth, *Long ride ahead.*, a person, *Two hours on that bus.* | `sim/data/routes.ts:110`, `:138` | Night 1. Pictures `night1-first-customer`, `night1-same-words`. | yes |
| NGT-15 | Nobody asks for something the supplier does not sell yet. | `sim/data/routes.ts:79` | Test `words` | yes, by Replay |
| NGT-16 | Something new nearly every night of the first week and some way past it: third table. | `sim/data/routes.ts:16`, `sim/data/products.ts:32`, `sim/data/fixtures.ts:32`, `sim/data/upgrades.ts:21` | Test `words`. Day 2 to Day 12. | yes, by Replay |
| NGT-17 | It never ends. After night 9 a bus gains a person here and there up to night 23 (34 people), then it stays so. | `sim/data/routes.ts:71` | Replay, run `endless` | yes, by Replay |

| Night | Buses, in order (people on each) | People | Doors open, seconds | Quiet before the first, then between |
| --- | --- | --- | --- | --- |
| 1 | N1 (1), N1 (2), N1 (1), N1 (3) | 7 | 38, 54, 38, 69 | 26 s, 19.4 s |
| 2 | N1 (2), N12 (2), N1 (3), N12 (3) | 10 | 52, 52, 67, 67 | 22 s, 18.8 s |
| 3 | N12 (2), N4 (2), N1 (3), N4 (3), N12 (3) | 13 | 51, 51, 65, 65, 65 | 22 s, 18.2 s |
| 4 | N4 (2), N7 (3), N12 (3), N7 (3), N1 (3) | 14 | 49, 63, 63, 63, 63 | 22 s, 17.6 s |
| 5 | N7 (3), N22 (3), N4 (3), N22 (3), N12 (4) | 16 | 61, 61, 61, 61, 74 | 22 s, 17 s |
| 6 | N22 (3), N9 (3), N7 (4), N9 (3), N4 (4) | 17 | 59, 59, 72, 59, 72 | 22 s, 16.4 s |
| 7 | N9 (3), N15 (4), N12 (3), N15 (4), N22 (4) | 18 | 57, 69, 57, 69, 69 | 22 s, 15.8 s |
| 8 | N15 (3), N20 (3), N4 (4), N20 (4), N9 (4), N7 (4) | 22 | 55, 55, 67, 67, 67, 67 | 22 s, 15.2 s |
| 9 | 3, 4, 4, 4, 4, 4 people; routes drawn each night | 23 | 53, 64, 64, 64, 64, 64 | 22 s, 14.6 s |
| 10 | 3, 4, 4, 4, 4, 4 people; routes drawn each night | 23 | 51, 62, 62, 62, 62, 62 | 22 s, 14 s |
| 11 | 3, 4, 4, 4, 4, 4 people; routes drawn each night | 23 | 49, 60, 60, 60, 60, 60 | 22 s, 13.4 s |
| 12 | 3, 4, 4, 4, 4, 4 people; routes drawn each night | 23 | 47, 57, 57, 57, 57, 57 | 22 s, 13 s |
| 13 | 3, 4, 4, 5, 4, 4 people; routes drawn each night | 24 | 45, 55, 55, 64, 55, 55 | 22 s, 13 s |
| 14 | 3, 4, 4, 5, 5, 4 people; routes drawn each night | 25 | 43, 52, 52, 62, 62, 52 | 22 s, 13 s |
| 15 | 3, 4, 4, 5, 5, 5 people; routes drawn each night | 26 | 43, 52, 52, 62, 62, 62 | 22 s, 13 s |
| 16 | 4, 4, 4, 5, 5, 5 people; routes drawn each night | 27 | 52, 52, 52, 62, 62, 62 | 22 s, 13 s |
| 17 | 4, 5, 4, 5, 5, 5 people; routes drawn each night | 28 | 52, 62, 52, 62, 62, 62 | 22 s, 13 s |
| 18 | 4, 5, 5, 5, 5, 5 people; routes drawn each night | 29 | 52, 62, 62, 62, 62, 62 | 22 s, 13 s |
| 19 | 4, 5, 5, 6, 5, 5 people; routes drawn each night | 30 | 52, 62, 62, 71, 62, 62 | 22 s, 13 s |
| 20 | 4, 5, 5, 6, 6, 5 people; routes drawn each night | 31 | 52, 62, 62, 71, 71, 62 | 22 s, 13 s |
| 21 | 4, 5, 5, 6, 6, 6 people; routes drawn each night | 32 | 52, 62, 62, 71, 71, 71 | 22 s, 13 s |
| 22 | 5, 5, 5, 6, 6, 6 people; routes drawn each night | 33 | 62, 62, 62, 71, 71, 71 | 22 s, 13 s |
| 23 | 5, 6, 5, 6, 6, 6 people; routes drawn each night | 34 | 62, 71, 62, 71, 71, 71 | 22 s, 13 s |
| 24 | 5, 6, 5, 6, 6, 6 people; routes drawn each night | 34 | 62, 71, 62, 71, 71, 71 | 22 s, 13 s |

| No. | Name on the board | From night | Who tends to be on it |
| --- | --- | --- | --- |
| N1 | TOWN CENTRE | 1 | Person 100% |
| N12 | LAMP WORKS | 2 | Moth 75%, Person 25% |
| N4 | RESERVOIR | 3 | Reservoir 75%, Person 25% |
| N7 | ALLOTMENTS | 4 | Beetroot 75%, Person 25% |
| N22 | BUS DEPOT | 5 | Pigeons 75%, Person 25% |
| N9 | COLD STORES | 6 | Frost 75%, Person 25% |
| N15 | MUSEUM | 7 | Statue 45%, Fossil 45%, Person 10% |
| N20 | RADIO MAST | 8 | Signal 80%, Person 20% |

What is new before each night:

| Before night | New bus | New customer | New goods | New fittings | New improvements | Regulars’ new wishes |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | N1 TOWN CENTRE | Person, Moth | Cheese sandwich, Bottled water, Newspaper, Painkillers, Wool socks, Light bulb, Coffee | Wire rack, Crate stand, Glass fridge, Coffee machine, Rubber plant | – | – |
| 2 | N12 LAMP WORKS | – | Crisps, Candles | Cactus, Waiting bench, Standing lamp | Ceramic tile, Wide mop, Shopping basket, Doormat, Shelf behind the till | Moth cold: candles |
| 3 | N4 RESERVOIR | Reservoir | Fizzy drink, Fish flakes, Table salt | Umbrella stand, Gumball machine | Second till shelf, Deeper shelves, Counter flap, Twin brewer | – |
| 4 | N7 ALLOTMENTS | Beetroot | Plant food, Pickled onions | Drying fan, Fish tank | Terrazzo, Long doormat, Stock trolley, Knock through | – |
| 5 | N22 BUS DEPOT | Pigeons | Bird seed, Biscuits | Shop cat | Floor buffer, Bigger basket, Third till shelf | – |
| 6 | N9 COLD STORES | Frost | Bag of ice, Frozen peas, Chocolate | Chest freezer, Jukebox | – | – |
| 7 | N15 MUSEUM | Statue, Fossil | Superglue, Hot dog | Hot dog grill, Claw machine | Marble, Build out the back | – |
| 8 | N20 RADIO MAST | Signal | Milk, Batteries, Tin foil | – | – | Fossil thirsty: milk; Fossil sore: milk |
| 9 | – | – | Ice lolly | Photo booth | – | Frost hungry: ice lolly |
| 10 | – | – | – | – | – | Moth thirsty: fizzy drink |
| 11 | – | – | – | – | – | Frost thirsty: milk |
| 12 | – | – | – | – | – | Beetroot long ride: light bulb |

## 2. Customers

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| GST-01 | A customer is always in one of ten states: riding, entering, browsing, waiting, thanking, leaving, stranded, helping, acting, gone. | `sim/night.ts:356-424` | Replay | yes, by Replay |
| GST-02 | Three places at the counter, at z 1.8, 3.3, 4.8; four in the deepest shop, at 1.8, 3.47, 5.13, 6.8. 55 % try the middle first, then the door end, then the far end (of four: second, third, first, fourth); the others in any order. | `sim/shop.ts:110`, `sim/night.ts:467` | Replay. Picture `line-up`. | yes with three; the fourth place not looked at |
| GST-03 | First come, first served: whoever got off first gets the next free place. | `sim/night.ts:474` | Night 8, serve slowly. | yes, by Replay |
| GST-04 | With no place free they browse: walk at 0.8 of their pace to some shelf nobody else is at, face it, and after 5.5 s to another. | `sim/night.ts:379-386`, `:501` | Night 8. Picture `late-night-busy`. | yes |
| GST-05 | At the counter they stand side-on to the camera and look a little away. When the clerk is behind the counter within 1.4 of them their head turns to the clerk. | `sim/night.ts:387-393` | Night 1: walk past behind the counter. | yes |
| GST-06 | Served, they smile, bounce and say thanks for 1.15 s, then walk out and get on: 1.15 times their pace, 1.7 times when the bus has under 6 s. | `sim/night.ts:396-402` | Replay | yes, by Replay |
| GST-07 | They hold what they were given until they are gone. | `view/cast.ts:91` | Night 1 | not looked at |
| GST-08 | Everybody has a pace, a gait and prints of their own. | `sim/data/species.ts:67`, `view/people.ts:345` | `CHARACTER_ROSTER.md` | paces by Replay, prints yes (`evidence/stage/footprints.jpg`); gaits not compared |
| GST-09 | Two people walking into each other slide apart instead of through (closer than 0.5). | `sim/night.ts:957` | Night 8 | yes, by Replay |
| GST-10 | Regulars who trust the clerk come without the coat 65 % of the time. | `sim/data/routes.ts:159` | Night 14. Picture `late-night-busy`. | the rule yes; not looked at |
| GST-11 | Moods: worried while they make a scene and, for all who wait, after the fossil roars; happy when served; upset when left behind. A wrong offer does not change the face. | `sim/night.ts:602`, `:785`, `:840`, `:922` | Map 3 | the rule yes; faces not looked at |
| GST-12 | Every stranger is somebody else: coat, hat, hair, skin, scarf, glasses, bag, beard, height and width by seed. | `view/people.ts:394` | Picture `strangers`; `CHARACTER_ROSTER.md` | changed: one of sixteen modelled people by seed, no longer put together from parts |
| GST-13 | Small tells above the floor for those who look: drips, breath, feathers, a lamp that flickers. | `view/cast.ts:159-206` | `CHARACTER_ROSTER.md`. Pictures `regular-*`. | not looked at |
| GST-14 | Going home on foot: out of the door and along the pavement, left or right at random. | `sim/night.ts:583` | Replay | yes, by Replay |

## 3. Requests

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| REQ-01 | Five needs: hungry, thirsty, cold, sore, long ride. The lines for a need are the same for everybody. **Only the floor, and small tells, say who is asking.** | `sim/data/species.ts:9` | Test `words`. Table in section 28. | yes (test `words`) |
| REQ-02 | What each of the nine wants for each need, and from which night. | `sim/data/species.ts:67-190` | Replay. Table in section 28. | yes, by Replay |
| REQ-03 | Right thing: they pay, thank in their own words, and go. | `sim/night.ts:907-926` | Test `night` | yes |
| REQ-04 | Wrong but harmless: it stays in the hand and they say what they really mean. On the first wrong try some say something about the thing first. | `sim/night.ts:897-905` | Test `night`. Night 1: cheese sandwich to the moth: *What would I do with bread? Is it wool? It has to be wool.* | yes |
| REQ-05 | Wrong and harmful: a scene (section 4). Goes by the tags of the goods. What somebody asked for never harms them: a moth who wants a light bulb gets one, a moth who is hungry must not see one. | `sim/night.ts:891-896` | Test `night` | yes |
| REQ-06 | What is offered is the thing on top of the hand. | `sim/night.ts:883` | Replay | yes, by Replay |
| REQ-07 | People at the counter are served from behind it only. People left behind from any side. | `sim/night.ts:1116` | Test `night` | yes, by Replay |
| REQ-08 | The button with empty hands: they say it again. | `sim/night.ts:884` | Night 1 | yes, by Replay |
| REQ-09 | A small picture of the kind of need in front of the line (can be switched off). Not in front of hints. | `ui/hud.ts:420` | Setting *Pictures in speech* | yes; switched off not looked at |
| REQ-10 | The tests hold that no line is over 75 letters or names a customer or an article. | `sim/data/species.ts:9` | Test `words` | yes (test `words`) |

## 4. When it goes wrong

What each scene looks like: Map 4. Pictures `incident-*`.

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| INC-01 | A scene starts when somebody is handed what harms them; when Beetroot or Statue sees pickled onions on a shelf (within 1.4 passing by, 2.5 at the counter; once each visit; not in the clerk's hand); when a regular left behind runs out of patience. | `sim/night.ts:759`, `:558`, `:412` | Replay, runs `pickles`, `cruel` | yes, by Replay |
| INC-02 | It costs: the run of right ones, half a point of trust if it was handed over, one of the allowed mistakes, and time. They come back to the same place and say what they wanted. | `sim/night.ts:759-769`, `:853-864` | Test `night` | yes, by Replay |
| INC-03 | **Moth**, 3.6 s. At 1.2 s breaks the nearest tube that works. | `sim/night.ts:799` | Night 1: a light bulb to the first moth. | yes |
| INC-04 | **Reservoir**, 4.6 s. At 0.5 s washes and floods the floor within 2.3; puddle of 1.7 for 15 s. The best mirror in the game. | `sim/night.ts:806` | Night 3: fizzy drink. | yes |
| INC-05 | **Beetroot**, 5.2 s. Runs about at 4.4 tiles a second, dropping soil seven times a second. | `sim/night.ts:813` | Night 4: table salt. | yes |
| INC-06 | **Pigeons**, 6.4 s. At 0.1 s knock four things down and leave nine patches of mess. | `sim/night.ts:823` | Night 5: fizzy drink. | yes |
| INC-07 | **Frost**, 3.2 s. At 0.6 s ice of 1.7 for 34 s; the floor under it comes up half cleaner. | `sim/night.ts:829` | Night 6: coffee. | yes |
| INC-08 | **Statue**, 15 s. Stands stock-still. Nothing else. The bus does not wait. | `sim/night.ts:772` | Night 7: pickled onions. | yes |
| INC-09 | **Fossil**, 2.6 s. At 0.5 s knocks three things down, the bus leaves 8 s sooner if it had over 14, everybody waiting looks worried. | `sim/night.ts:835` | Night 7: superglue. | yes |
| INC-10 | **Signal**, 3 s. At 0.4 s puts the power out for 9 s. | `sim/night.ts:843` | Night 8: bottled water. Picture `power-cut`. | yes |
| INC-11 | Knocking down takes from racks, stands and freezers. Fridges, machines and till shelves are safe. What falls is lost. | `sim/night.ts:867` | Replay | yes, by Replay |
| INC-12 | If the bus's time ran out meanwhile they are left behind; if it has driven off, *I'll walk.* In the one second between doors shut and driving off they go back to the counter and wait there without limit. | `sim/night.ts:854-864` | Replay | yes, by Replay |
| INC-13 | The coat comes off by itself for as long as it lasts. This is the only time a true form is seen above the floor before it is trusted. | `view/cast.ts:129-145` | Map 4 | yes |

| Who | Harmed by | Which goods that is | Shouts | Written in the notebook afterwards |
| --- | --- | --- | --- | --- |
| Moth | bright | Light bulb (unless it is what they asked for), Candles (unless it is what they asked for) | Is that... is that a LIGHT? | Do not wave a light about unless they asked for one. They go for the ceiling. |
| Reservoir | salty, fizzy | Fizzy drink, Table salt (unless it is what they asked for) | Not in the WATER. There's a FISH in here! | Freshwater. No salt unless they are going solid, and nothing fizzy. |
| Beetroot | sour, salty | Table salt, Pickled onions | Is that VINEGAR? Is this a JAR? Am I going in a JAR? | No vinegar. No salt. No jars. Don't even leave a jar on the counter. |
| Pigeons | fizzy | Fizzy drink | PSSHT! BANG! EVERYBODY OUT! | Never open anything fizzy near them. Seven pigeons is a lot of pigeons. |
| Frost | hot | Coffee, Candles, Hot dog | HOT hot hot hot. It's DRIPPING. I'M dripping. | Nothing hot. Nothing that was recently hot. They take it out on the floor. |
| Statue | sour | Pickled onions | ACID. That is what they said about the RAIN. | Keep vinegar away. Marble remembers acid rain. |
| Fossil | sticky | Superglue | TAR! IT'S TAR! EVERYONE GET OUT OF THE TAR! | Nothing sticky. It has history with sticky. |
| Signal | wet | Bottled water, Fizzy drink | Not near the EQUI- the equi- kssshhhh | Keep liquids away from it. Takes the whole street's power with it. |

## 5. Missing the bus, and helping

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| STR-01 | Left behind, they sit down on a waiting bench if there is one (two seats each), or stand at the first free of six places by the window and the back wall. | `sim/night.ts:597-621` | Night 3 with a bench. Picture `stranded`. | yes on the bench; standing not looked at |
| STR-02 | They wait 48 s, twice as long on a seat, counted from when they have reached their place. The bar under their speech shows it. | `sim/night.ts:603`, `:406`, `ui/hud.ts:431` | Replay | yes |
| STR-03 | They can still be served: full price, no tip. First try neither adds to the run nor breaks it. | `sim/night.ts:908-915` | Test `night` | yes, by Replay |
| STR-04 | Then they stay and help until morning: Person, Reservoir, Frost and Statue mop, Moth, Beetroot, Pigeons, Fossil and Signal fill shelves. Each says so in its own way. | `sim/night.ts:626`, `sim/data/species.ts:67` | Test `night`. Pictures `helper-mop`, `helper-stock`. | changed: mops with a mop (F-06) |
| STR-05 | Shelves: fetches from the stockroom for the emptiest place under 65 % and fills it, with the shop's money. Not the machines. If all are fuller, mops instead. | `sim/night.ts:639-699` | Replay | yes, by Replay |
| STR-06 | Mopping: looks at 22 spots, half of them in front of the counter where the clerk needs to see, goes to the dirtiest, mops it for 2.4 s (radius 0.46). | `sim/night.ts:654-679`, `:701` | Replay | yes, by Replay |
| STR-07 | Helpers walk 1.1 times their pace. | `sim/night.ts:642` | Replay | yes, by Replay |
| STR-08 | Out of patience: a point of trust gone. A person says *Forget it. I'll walk.* A regular makes its scene first, mess and all, then *I'll walk.* | `sim/night.ts:407-413` | Replay, run `hopeless` | yes, by Replay |
| STR-09 | Dawn: helpers *It's getting light. I'll walk from here.*, others *I'll walk.* | `sim/night.ts:329` | Map 3.8 | yes, by Replay |
| STR-10 | Being left behind breaks a run, and loses the bonus for *Nobody missed the bus* even if they are served later. | `sim/night.ts:604-606`, `:1292` | Replay | yes, by Replay |

## 6. Mop, dirt and water

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| MOP-01 | Held, not toggled: the mop is down for as long as the key is. Walking slows to 0.62 (string mop), 0.66 (wide), 0.82 (floor buffer). | `sim/night.ts:1011-1014`, `sim/data/upgrades.ts:89` | Replay. Night 1, Space. | changed: can also be switched on and off (setting `mop`, which has no row in the settings yet) |
| MOP-02 | Cleans a round patch 0.42 in front, swinging 0.22 to either side at 9 rad/s. Radius 0.52, 0.76, 0.86. Dirt goes at 11 a second: nine tenths in 0.2 s. | `sim/night.ts:1026-1030`, `sim/grime.ts:107` | Test `night` | yes, by Replay |
| MOP-03 | Leaves the floor wet, which shines. Dries in 15 s, 16 s, 32 s. | `sim/data/upgrades.ts:89`, `sim/grime.ts:139` | Pictures `floor-2-clean-dry`, `floor-3-clean-wet` | yes |
| MOP-04 | Not with a crate in the arms, not out of doors. Things in the hand are no hindrance. | `sim/night.ts:1011` | Replay | yes, by Replay |
| MOP-05 | Mopping dries up a puddle six times as fast and wears ice down three times as fast. | `sim/night.ts:1031` | Night 6 | yes, by Replay |
| MOP-06 | Mop, wide mop and buffer look and sound different: swish and now and then a squeak; the buffer whirrs. In the browser version only the **sound** changes, the mop in the hand is always the string mop. | `audio/ambience.ts:158`, `view/people.ts:469` | Day 5, buy the buffer | not looked at, not listened to |
| GRM-01 | The floor is a fine grid, 16 × 16 cells to a tile, each with dirt and water. | `sim/grime.ts:6` | Replay | yes, by Replay |
| GRM-02 | A night starts with the day's dirt, thickest in front of shelves, counter and door: full on night 1, 0.62 later, a fifth less with the umbrella. | `sim/night.ts:118`, `sim/grime.ts:195` | Picture `night1-start` | yes |
| GRM-03 | Everybody leaves prints of their own shape, a left and a right. Shapes and stride below. | `sim/grime.ts:9-32` | Night 8, dirty floor | yes (`evidence/stage/footprints.jpg`) |
| GRM-04 | People come in with muddy feet. Each step leaves 3.8 % less; dirt on the floor sticks to them again. | `sim/night.ts:452-465` | Replay | yes, by Replay |
| GRM-05 | Reservoir and Frost rinse the floor as they walk: each print takes 60 % of the dirt away and shines wet. | `sim/grime.ts:95` | Night 3 | yes, by Replay |
| GRM-06 | Mud at the door: 0.55 with a doormat, 0.28 with the long one; an umbrella stand within 3 of the door 0.75; Reservoir's umbrella 0.65. They multiply. | `sim/night.ts:106`, `:444` | Replay | yes, by Replay |
| GRM-07 | The clerk's shoes pick up dirt and carry it about: a print every 0.5 once they are dirty. Not while mopping. | `sim/night.ts:1034-1041` | Night 1, walk through the dirt | yes, by Replay |
| GRM-08 | A drying fan slowly fades dirt within 1.9 of it, and ice and puddles within 2.4 go three times as fast. | `sim/night.ts:190`, `:194` | Replay | yes, by Replay |
| GRM-09 | *Clean* is under 18 % dirt, counted over all floor the clerk can walk on. | `sim/grime.ts:181`, `sim/night.ts:1298` | Replay | yes, by Replay |
| GRM-10 | Trouble makes dirt: soil, crumbs, broken glass, things knocked down (section 4). | `sim/night.ts:790-875` | Map 4 | yes, by Replay |
| ICE-01 | On ice the clerk slides: takes hold at 2.2 instead of 34. In a puddle 5, and 0.8 of the speed. Over 2 tiles a second a body wobbles and a whistle sounds. | `sim/night.ts:1012-1017`, `view/cast.ts:427`, `audio/ambience.ts:300` | Night 6. Picture `incident-frost`. | yes; the sliding itself by Replay |
| ICE-02 | With Beetroot's boots there is no sliding at all. | `sim/night.ts:1013` | Replay | yes, by Replay |
| ICE-03 | Table salt from the shelf melts ice at once: in hand, within its edge + 0.4. | `sim/night.ts:1127`, `:1163` | Night 6 | yes, by Replay |
| ICE-04 | Ice shrinks over its last 3 s. Customers never slip. | `view/world.ts:435` | Night 6 | yes, by Replay |

Prints, one letter a cell (16 cells = 1 tile), toes at the top:

```text
shoe        dust        wet         soil        birds
.##.        #..#        .###.       #...#       #.#.#
####        ....        #####       .#.#.       .###.
####        #..#        #####       ..#..       ..#..
####        ....        #####       .###.       ..#..
.##.        #..#        .###.       ..#..
....                    .....       ..#.#
.##.                    .###.       #....
.##.                    ..#..

frost       plinth      claw        pads
#.#.#.#     #########   #...#...#   .##...##.
#######     #########   #...#...#   .##...##.
#######     ##.....##   .#..#..#.   .........
.#####.     ##.....##   .##.#.##.   .........
.#####.     ##.....##   ..#####..   ...###...
..###..     ##.....##   ...###...   ...###...
..###..     #########   ...###...
            #########   ....#....
                        ....#....
```

| Print | Whose | From one step to the next | To each side |
| --- | --- | --- | --- |
| `shoe` | Person, clerk | 0.44 | 0.11 |
| `dust` | Moth | 0.34 | 0.05 |
| `wet` | Reservoir | 0.42 | 0.12 |
| `soil` | Beetroot | 0.4 | 0.13 |
| `birds` | Pigeons (two at a time) | 0.24 | 0.2 |
| `frost` | Frost | 0.56 | 0.2 |
| `plinth` | Statue | 0.62 | 0.05 |
| `claw` | Fossil | 0.52 | 0.14 |
| `pads` | Signal | 0.42 | 0.1 |

## 7. What the floor shows

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| MIR-01 | The floor shows who is really there. Above it, only the coat. The coat is never in the floor and the true form never above it, except as in INC-13 and TRU-06. | `view/cast.ts:73-77`, `view/lighting.ts:195` | Pictures `regular-*` | yes |
| MIR-02 | Dirt hides it: whole up to 4 % dirt, gone at 42 %. | `view/floor.ts:114`, `sim/grime.ts:176` | Pictures `floor-1-dirty`, `floor-2-clean-dry` | yes |
| MIR-03 | Wet is best: whatever the flooring, a wet clean floor mirrors at 0.93 and is sharp. | `view/floor.ts:115-117` | Picture `floor-3-clean-wet` | yes |
| MIR-04 | Better flooring mirrors more, and sharper, when dry: 0.70, 0.81, 0.90, 0.97; blur 0.0052, 0.003, 0.0015, 0.0005 of the picture. | `sim/data/upgrades.ts:87` | Pictures `floor-tier-0-lino` to `floor-tier-3-marble` | yes |
| MIR-05 | Where somebody is reflected the floor's own pattern steps back, so they can be read on a busy tile. | `view/floor.ts:131` | Picture `floor-tier-1-tile` | not looked at |
| MIR-06 | A person reflects as the same person. That is how to know. | `view/cast.ts:62-67` | Picture `night1-first-customer` | seen small, not compared |
| MIR-07 | The clerk's reflection is an apron and nobody in it, plus what has been handed back. Mop, crate and goods move in the floor by themselves. | `view/cast.ts:372-390` | Pictures `clerk`, `keepsakes`, `badge-night` | yes |
| MIR-08 | The room is in the floor too, with a dark ceiling and burning tubes that are never seen above. | `view/shell.ts:245` | Picture `floor-3-clean-wet` | yes |
| MIR-09 | Rain, the glare on the glass and the ice are not in the floor. | `view/street.ts:108`, `view/shell.ts:103`, `view/world.ts:430` | Picture `floor-3-clean-wet` | not looked at |
| MIR-10 | **The wet street mirrors as well**, strongest in the puddles, with rings of rain. Who gets off the bus is already themselves in the pavement. | `view/floor.ts:145-206` | Picture `bus-open` | changed: only damp on night 1 until the first moth has been seen inside (F-11); not looked at |
| MIR-11 | When a face-to-face matters (first moth, something handed back, the staying ending) the floor turns into nearly all mirror while the camera is close. | `view/world.ts:378`, `game.ts:563` | Picture `night1-first-moth` | yes |
| MIR-12 | How well somebody can be seen is one number, clean × flooring × light, taken 0.5 to 1.7 in front of them towards the camera. The game asks it once only: for the first moth (over 0.24). | `sim/night.ts:162` | Test `night` | yes (test `night`), and without light the picture now agrees with it (W-03) |

## 8. Light and power

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| LGT-01 | Four strip lights, six in the wider shop, in two rows. Each lights the floor within 4.4. | `sim/shop.ts:347`, `sim/night.ts:150` | Picture `night1-start` | four yes; six not looked at |
| LGT-02 | A tube a moth has broken stays out until a light bulb from the shelf is fitted: in hand, within 1.5 of standing under it. Next night all work again. | `sim/night.ts:799`, `:1126`, `:1158`, `:101` | Test `night`. Picture `tube-out`. | yes |
| LGT-03 | Power cut: dark within 0.2 s, 9 s long, light again within about 0.6 s. | `sim/night.ts:185`, `:845` | Test `night`. Picture `power-cut`. | yes |
| LGT-04 | Without power coffee and hot dogs stop, the fridge falls silent, the radio winds down, the drying fan stands, jukebox and standing lamp go dark. (Fridge headers, fish tank, claw machine and photo booth shine on; an oversight.) | `sim/night.ts:231`, `audio/ambience.ts:145`, `view/fittings.ts:144` | Night 8 | the rule yes; machines go dark, the silence nobody has listened to |
| LGT-05 | Street lamps and the bus stay lit. | `view/street.ts:125` | Picture `power-cut` | changed: the street goes dark as well, the bus and the light over the stockroom door stay (F-17) |
| LGT-06 | A tube buzzes for 0.4 s when it breaks and when it is new, and, less, when Signal walks under it. Never without cause. Can be switched off. | `game.ts:789`, `view/cast.ts:198`, `view/world.ts:363-372` | Night 8 | not looked at |
| LGT-07 | The shop throws its light on the pavement, less as tubes die. | `view/lighting.ts:85` | Picture `tube-out` | not looked at |
| LGT-08 | From 04:35 by the wall clock the morning comes up, full at 06:00; the low sun throws the window frames across the floor, and the rain thins out. | `view/world.ts:337-341`, `view/lighting.ts:51` | Picture `dawn` | yes |

## 9. The clerk: walking, reaching, carrying

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| CLK-01 | Walks at 4.2 tiles a second, 4.8 with Beetroot's boots, starting and stopping within a few hundredths of a second. Turns at 15 rad/s. | `sim/night.ts:142`, `:1013-1024` | Replay | yes, by Replay |
| CLK-02 | Up is away from the camera, not along the shop: directions are turned by the camera's 28°. | `core/input.ts:148` | Night 1 | yes |
| CLK-03 | Bumping the end of a shelf slides the clerk round it. | `sim/night.ts:1067` | Night 1, brush a shelf's corner | yes, by Replay |
| CLK-04 | Cannot leave by the door, until the last bus. | `sim/night.ts:1047-1053` | Test `night` | yes, by Replay |
| CLK-05 | The counter is a wall. The way round is at the far end; with the flap also at the door end. | `sim/shop.ts:160-164` | Day 3, buy the flap | yes, by Replay |
| CLK-06 | Breathes, blinks every 1.6 to 5 s, rolls the head a little. Walking has a bob of 0.035 and a lean of 0.05. | `view/people.ts:345-379` | Picture `clerk` | not compared |
| CLK-07 | A small bounce and a smile for 0.6 s: every fifth right one in a row, something handed back, a new apron. | `view/cast.ts:411`, `game.ts:758` | Night 5, `--bot good` | asked for at the right moments; not looked at |
| CLK-08 | Between nights stands behind the counter, breathing. | `view/world.ts:273` | Picture `day-shelves` | yes |
| HND-01 | Carries one thing; two and three with the baskets; one more with Frost's mittens. | `sim/night.ts:137` | Replay | yes, by Replay |
| HND-02 | The last thing taken is on top: it is offered first, and drawn highest and in front. `Q` brings up the next; a click on a picture in the tray brings that one up. | `sim/night.ts:202`, `view/cast.ts:442`, `game.ts:164` | Night 5 with a basket | yes; the click on a picture not tried |
| HND-03 | Hands full, another shelf: what is on top goes back to where it lives and the new thing is taken, in one press. At its own shelf it is put back. | `sim/night.ts:1196-1209` | Replay. Label *Swap for …*, *Put … back*. | yes, by Replay |
| HND-04 | Put back goes to the emptiest place that keeps it. If all are full, or none keeps it, it is gone. | `sim/night.ts:1223` | Replay | yes, by Replay |
| HND-05 | Reach from the middle of the clerk: shelf 1.28, till shelf 0.95, stockroom 1.05, tube 1.5, ice its edge + 0.4, customer 1.25 across the counter, left behind 1.3, last bus 1.9. | `sim/night.ts:1099-1134` | Replay | yes, by Replay |
| HND-06 | Of several things in reach: what is ahead before what is behind; with something in hand a customer first, with empty hands a shelf first; a dead tube with a bulb and ice with salt before all. | `sim/night.ts:1106-1127` | Replay | yes, by Replay |
| HND-07 | Things fly from shelf to hand, hand to counter, hand to shelf. | `view/fx.ts:81` | Map 3.3 | not looked at |
| HND-08 | What is in hand when the night ends goes back on the shelf. | `sim/night.ts:1308` | Replay | yes, by Replay |

## 10. Stock, crates and machines

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| STK-01 | A place holds five; eight with deeper shelves. Crate stands and till shelves then hold six. Coffee machine one cup (two with the twin brewer), hot dog grill three. | `sim/shop.ts:228` | Test `shop` | yes (test `shop`) |
| STK-02 | Stockroom door: a crate in both arms; what was in hand goes back first. It fills one place to the top, two with the trolley, and what goes on is paid for at cost there and then. | `sim/night.ts:1150-1156`, `:739`, `:1183-1189` | Replay. Night 1. | yes |
| STK-03 | With a crate at a full place or a machine: the crate folds up and one is taken instead. Back at the stockroom door: put away. | `sim/night.ts:1190` | Replay | yes, by Replay |
| STK-04 | Not enough money: as many as it buys. None at all: refused, *No money for stock*. | `sim/night.ts:743-751` | Map 3.3 | the rule yes; the words not looked at |
| STK-05 | With a crate the clerk walks at 0.86 and cannot mop or serve. | `sim/night.ts:1014`, `:1115` | Replay | yes, by Replay |
| STK-06 | Between nights the delivery fills everything as far as the money goes: one of everything before two of anything. | `sim/shop.ts:251` | Test `shop` | yes (test `shop`) |
| STK-07 | Changing what a place holds gives back at cost what was on it. | `sim/shop.ts:268` | Test `shop` | yes (test `shop`) |
| STK-08 | Shelves show exactly as many as there are, first taken from the front. By day they are shown full, as they will be. | `view/world.ts:212` | Pictures `goods`, `day-shelves` | yes |
| MCH-01 | Coffee: 4.2 s a cup, 2.8 s with the twin brewer. Hot dog: 7 s each up to three. Both full at ten in the evening. | `sim/night.ts:225`, `sim/shop.ts:254` | Replay | yes, by Replay |
| MCH-02 | A lamp on the machine: red empty, blinking amber at work, green ready, dark without power. Coffee has a bar that fills, and steam. The grill's rollers turn and its element glows. | `view/fittings.ts:117-184` | Picture `fittings`. Night 1. | green seen; the other colours and the bar not looked at |
| MCH-03 | Ready: two pings. | `sim/night.ts:235` | Map 3.3 | plays; nobody has listened |
| MCH-04 | They keep going while nobody looks, one after another until full. Cost is paid when taken, €0.50 and €1. | `sim/night.ts:1215` | Replay | yes, by Replay |

## 11. Money

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| MNY-01 | €40 in the till to begin with. | `sim/shop.ts:75` | Test `shop` | yes |
| MNY-02 | Goods sell at a fixed price; table below. | `sim/data/products.ts:32` | Replay | yes, by Replay |
| MNY-03 | Tip = `(price × 0.32 × share of the bus's time left + €0.60 if right first time + €1 for a moth if there is a standing lamp) × charm and scarf`, plus €0.50 for each one right in a row before this, at most €3; all rounded to half euros. People left behind tip nothing. | `sim/night.ts:911-915` | Test `night` | yes, by Replay |
| MNY-04 | Charm: each point from decorations adds 1.2 % to tips, 70 points at most. A second one of a kind counts half, a third a third. | `sim/night.ts:103`, `sim/shop.ts:275` | Replay | yes, by Replay |
| MNY-05 | Right first time, in a row, is a run. A wrong thing, harm, or somebody left behind ends it. Its loss is heard from three. | `sim/night.ts:912`, `:899-901`, `:604` | Replay | yes |
| MNY-06 | Taken on the way past: crisps, fizzy drink, chocolate and pickled onions sell themselves to anybody passing within 1.55: 40 % each place, once a visit, two each at most, full price, never what harms them. 62 % with Fossil's coat. Coming in, browsing and leaving. | `sim/night.ts:524-546` | Replay. Night 5 with crisps by the door. | yes, by Replay |
| MNY-07 | Coin machines, once a visit to anybody passing within 1.9: gumball 30 % €1, claw machine 26 % €2, photo booth 22 % €3.50. | `sim/night.ts:112`, `:547` | Replay | yes, by Replay |
| MNY-08 | Three bonuses each night, each `€8 + €1.50 × night`, €30 at most: nobody missed the bus and all were served; at most 12 % wrong or harmful (never fewer than one allowed) with at least half served; 75 % of the floor clean at dawn. | `sim/night.ts:1283-1321` | Test `night` | yes |
| MNY-09 | A till under €12 when the night closes is made up to €20, with a note about it. | `sim/day.ts:136` | Test `shop` | yes (tests `shop`, `post`) |
| MNY-10 | Fittings are bought back for all they cost, and what is on them at cost. | `sim/day.ts:64` | Test `shop` | yes (test `shop`) |

| Id | Name | Kept in | Shop pays | Sells for | From night | Tags | Printed in the supplier’s book |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `sandwich` | Cheese sandwich | fridge | €1.50 | €4 | 1 | – | Made this morning. Some morning. |
| `water` | Bottled water | fridge | €0.50 | €2 | 1 | wet | Still. Very still. |
| `newspaper` | Newspaper | shelf | €0.50 | €2 | 1 | – | Tomorrow's, on the late buses. |
| `painkillers` | Painkillers | shelf | €1 | €3.50 | 1 | – | For heads, backs and night work. |
| `socks` | Wool socks | shelf | €2 | €6 | 1 | – | Pure wool. Warm. Said to be delicious. |
| `bulb` | Light bulb | shelf | €1 | €3.50 | 1 | bright | Also fits the shop's own lamps. |
| `coffee` | Coffee | coffee | €0.50 | €3 | 1 | hot | Hot. Takes a moment. |
| `crisps` | Crisps | shelf | €0.50 | €2 | 2 | – | Nobody needs these. Everybody buys them. |
| `candles` | Candles | shelf | €1.50 | €4.50 | 2 | bright, hot | Slow burning. A little company. |
| `fizz` | Fizzy drink | fridge | €0.50 | €2.50 | 3 | wet, fizzy | Sells itself near the door. Loud when opened. |
| `fishflakes` | Fish flakes | shelf | €1.50 | €5 | 3 | – | One pinch, twice a day. |
| `salt` | Table salt | shelf | €0.50 | €2.50 | 3 | salty | Keeps water from freezing. Ask any road. |
| `plantfood` | Plant food | shelf | €2 | €5.50 | 4 | – | Feed little and often. |
| `pickles` | Pickled onions | shelf | €1 | €4 | 4 | sour | Strong vinegar. Mind who sees them. |
| `birdseed` | Bird seed | shelf | €1 | €4 | 5 | – | Mixed. No fighting. |
| `biscuits` | Biscuits | shelf | €1 | €3 | 5 | – | Good ones. Shed a lot of crumbs. |
| `ice` | Bag of ice | freezer | €0.50 | €3 | 6 | cold | Two kilos of cold. |
| `peas` | Frozen peas | freezer | €1 | €3.50 | 6 | cold | Mostly bought for knees. |
| `lolly` | Ice lolly | freezer | €0.50 | €2.50 | 9 | cold | In this weather. Honestly. |
| `chocolate` | Chocolate | shelf | €1 | €3.50 | 6 | – | Put it where people have to wait. |
| `glue` | Superglue | shelf | €1.50 | €5 | 7 | sticky | Mends stone, china and most mornings. |
| `milk` | Milk | fridge | €1 | €3 | 8 | – | For bones. |
| `hotdog` | Hot dog | grill | €1 | €4.50 | 7 | hot | Turns all night. Meat, mainly. |
| `batteries` | Batteries | shelf | €2 | €6 | 8 | electric | Pack of four. Filling. |
| `foil` | Tin foil | shelf | €1 | €4 | 8 | – | Keeps things in. Keeps things out. |

Taken on the way past (impulse): crisps, fizzy drink, chocolate, pickled onions.

## 12. Trust and what comes back

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| TRU-01 | Each of the eight regulars trusts the clerk by points: right first time 1, right at last or after missing the bus ½, handed harm −½, gave up waiting −1. Never under 0. Persons do not count. | `sim/night.ts:766`, `:409`, `:936-945` | Test `night` | yes, by Replay |
| TRU-02 | 2 points: *remembers you*. 4: *likes it here*. 7: trusts you, and hands something back. | `sim/shop.ts:292` | Replay | yes, by Replay |
| TRU-03 | Each level opens one more note in the notebook; from the first they have a name of the clerk's own for them. | `ui/notes.ts:36-42` | Picture `notebook` | yes, by Replay |
| TRU-04 | At 7 points: the shop stops, the coat comes off for good, the camera goes to them, 1.3 s later they give back something of the clerk's. | `sim/night.ts:947`, `game.ts:458` | Map 7. Picture `keepsake`. | yes |
| TRU-05 | It stays given. Trust may fall again, the thing remains. | `sim/night.ts:947-951` | Replay | yes, by Replay |
| TRU-06 | From then on they mostly come without the coat. | `sim/data/routes.ts:159` | See GST-10 | yes, by Replay |
| TRU-07 | Points stay hidden: only the levels show, as three pips. | `ui/notes.ts:40` | Picture `notebook` | yes |
| KEP-01 | **Moth, wool scarf**: tips × 1.3. | `sim/night.ts:103` | Replay | yes, by Replay |
| KEP-02 | **Reservoir, umbrella**: mud coming in × 0.65, dirt at the start of a night × 0.8. | `sim/night.ts:106`, `:120` | Replay | yes, by Replay |
| KEP-03 | **Beetroot, boots**: walking × 1.14, never slips. | `sim/night.ts:142`, `:1013` | Replay | yes, by Replay |
| KEP-04 | **Pigeons, hat**: the board shows a small face for everybody on the next bus, while it is awaited. | `ui/hud.ts:243` | Night 14 | yes |
| KEP-05 | **Frost, mittens**: carries one more. | `sim/night.ts:138` | Replay | yes, by Replay |
| KEP-06 | **Statue, pocket watch**: every bus waits 12 s longer. | `sim/night.ts:282` | Replay | yes, by Replay |
| KEP-07 | **Fossil, trench coat**: 62 % instead of 40 % take something in passing. | `sim/night.ts:539` | Replay | yes, by Replay |
| KEP-08 | **Signal, name badge**: the clerk writes a name on it (1 to 12 letters). No other use, and the greatest: the clerk is there in the floor from now on. | `ui/sheets.ts:86-104`, `view/cast.ts:372` | Pictures `keepsake-badge`, `badge-night` | yes |
| KEP-09 | Each is worn by the clerk in the floor, and only there. Which, where and in what order: `SUPERNATURAL_IDENTITIES.md`, section 4. | `view/cast.ts:293` | Pictures `keepsakes`, `keepsakes-busy` | yes with seven and with eight; one after another not looked at |

| Who | Hands over | Says | What it does |
| --- | --- | --- | --- |
| Moth | A wool scarf | I found this on the N12. I didn't eat it. I want you to know how hard that was. | Bigger tips from everyone |
| Reservoir | An umbrella | Left on the N4. No use to me. I thought you might mind the rain more than I do. | Less mud comes in with everyone |
| Beetroot | A pair of boots | Somebody planted these at the back of the N7. Nothing came up. They look like your size. | You walk faster and never slip |
| Pigeons | A hat | This was on the back seat for a month. We took turns in it. It was always yours, we think. | You can see who is on the next bus |
| Frost | Mittens | They were in the lost box at the cold store. I can't wear them. I've been told about it. | You can carry one more thing |
| Statue | A pocket watch | It stopped on the N15. I kept it because I understood it. It is ticking again. I think it wants you. | Buses wait longer |
| Fossil | A trench coat | I've been wearing this one. It was on the N15, on a hook, and I needed it. I don't think I do now. It was yours, wasn't it. | People buy more on their way past |
| Signal | A name badge | I read out lost property at four every morning. Nobody listens at four. There's one I've been reading for years. I think it's you. | Your name |

## 13. Notebook

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| BOK-01 | *Who wants what*: a plan of a shelf, a row for each kind of customer whose night has come, five columns for the needs. | `ui/notes.ts:14-63` | Picture `notebook`. Tab or `N`, night and day. | yes |
| BOK-02 | A cell is blank if they never ask for that, `?` if they do and it is not found out, else a picture and the name of the thing. | `ui/notes.ts:52-57` | Night 5 | yes |
| BOK-03 | Beside it whoever is picked: portrait, name, the clerk's own name for them from the first level (*Moth, or “Socks”*), the tell, what never to give them once that is known, trust, one note for each level, what they handed back and what it does. | `ui/notes.ts:20-44` | Picture `notebook` | yes |
| BOK-04 | Not served yet: an outline, *Not served yet*, *Somebody new is on the buses. Look down when they come in.* | `ui/notes.ts:25` | Night 2 | not looked at |
| BOK-05 | Until something has gone wrong: *Something sets them off. You haven’t found out what.* | `ui/notes.ts:33` | Night 2 | yes |
| BOK-06 | Trust in words: *Hardly knows you*, *Remembers you*, *Likes it here*, *Trusts you*. | `ui/notes.ts:40` | Night 5 | yes |
| BOK-07 | Opens on the last one met. Rows follow mouse, arrows and focus. Closes with Tab, `N`, Esc, *Close* or a click beside it. | `ui/notes.ts:18`, `:59-74` | Night 5 | yes |
| BOK-08 | Persons have one note only, no trust. The other two written for them are never shown. | `ui/notes.ts:42` | Night 5 | not looked at |

| Who | Clerk’s name for them | Notes, one per level of trust | Tell |
| --- | --- | --- | --- |
| Person | Somebody | 1. Looks like a person. Is one, as far as I can tell.<br>2. Says what they mean, more or less.<br>3. Rarer than you would think, on this route. | Nothing to notice. That is how you know. |
| Moth | Socks | 1. Eats wool. Not the sheep, just the wool.<br>2. Reads by lamplight. Doesn't read. Just the lamplight.<br>3. Has stopped bothering with the coat. | Fluffy collar. Keeps looking up at the lamps. |
| Reservoir | Drip | 1. A body of water. The fish is a separate customer, legally.<br>2. The fish is called Alan.<br>3. Doesn't hide the fish any more. Alan waves. | Drips. The footprints are wet, not muddy. |
| Beetroot | Soil | 1. A beetroot. Nervous. Has seen what happens to beetroots.<br>2. Has a sister in a jar. We don't bring it up.<br>3. Sits by the window now, no coat, getting the strip light. | Soil in the footprints. Sometimes a leaf. |
| Pigeons | Nod | 1. Seven pigeons in one coat. Refers to itself as "I" with effort.<br>2. They vote on everything. The one on top does the talking.<br>3. Comes in as separate pigeons now. Still pays with one purse. | Head bobs when they walk. Loses feathers. |
| Frost | Shorts | 1. Weather, wearing shorts.<br>2. Used to be a much bigger winter. Doesn't like to talk about it.<br>3. Stands by the freezer with the lid open. We've agreed five minutes. | T-shirt in December. You can see the breath. |
| Statue | Plinth | 1. Marble. On loan from the museum, in the sense that it left.<br>2. Poses when it thinks nobody is looking. Holds it for hours.<br>3. Has asked for a spotlight. I said I'd see. | Heavy, slow. Rocks from side to side. The prints are square. |
| Fossil | Trenchcoat | 1. Small theropod. Under the impression the coat is working.<br>2. Keeps asking what happened. I said weather. It went quiet.<br>3. No coat. Turns out the arms are about what you'd expect. | Wide hat, long coat, something under the back of it. Three toes. |
| Signal | Crackle | 1. Something broadcasting. Not sure it knows it's doing it.<br>2. Does the weather. Is usually right, which is worse.<br>3. Plays your song when you're mopping. You didn't know you had one. | Headphones. The lamps flicker as it goes under them. |

## 14. Odete's notes

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| ODE-01 | Pink notes from the day shift, before the shop opens, several one after another. *Odete, days*. | `game.ts:344`, `ui/sheets.ts:18` | Picture `note-first`. Map 7, *Day*. | yes |
| ODE-02 | One for each of nights 1 to 11 and 13. | `sim/data/story.ts:10` | Test `words` | changed: read before the night it speaks of (F-01) |
| ODE-03 | One about each thing that comes back, but the badge. | `sim/data/story.ts:26` | Test `words` | yes (tests `post`, `flow`) |
| ODE-04 | One with the float. | `sim/data/story.ts:54` | Empty the till | yes (tests `post`, `flow`) |
| ODE-05 | With seven back: what the clerk is. Once. | `game.ts:356`, `sim/data/story.ts:37` | Day after the seventh | changed: only when the seven it names are back (F-26); test `post` |
| ODE-06 | With all eight back: about one more bus, with the clerk's name in it. Once. | `game.ts:360`, `sim/data/story.ts:41` | Day after the badge | changed: a day after ODE-05 (F-27); test `post` |
| ODE-07 | The morning after an ending, one of two. Once. | `sim/data/story.ts:45`, `:49` | After each ending | yes (tests `post`, `flow`) |
| ODE-08 | Words are remembered as read as soon as the day opens, so closing the game does not bring them back. | `game.ts:347`, `:361` | Quit with a note open | yes (tests `post`, `flow`) |

All her words are in section 28.

## 15. The coach's hints

Words and times in full: Map 3 and Map 6, and `native/data/coach.json`.

| Id | When | Source | Check | Native |
| --- | --- | --- | --- | --- |
| TIP-01 | First night only, step by step: mop, take, give, look down. Goes on by itself as things are done, also in another order. | `coach.ts:45-103` | Night 1 of a new game. Map 6. | yes |
| TIP-02 | `look`: *Look down. You can’t see them properly in that floor. Mop where they’re standing.* First moth, until it can be seen. | `coach.ts:99` | Picture `night1-look-down` | yes |
| TIP-03 | The first moth seen: slow motion, close-up, *Same words. Different customer. What would* **that** *eat?* | `coach.ts:90-98`, `game.ts:509` | Pictures `night1-first-moth`, `night1-same-words` | yes |
| TIP-04 | `basics`: *What you work out gets kept in your notes. Press Tab to see them.* | `coach.ts:87` | Map 6 | changed: always at the end of the first night (F-02) |
| TIP-05 | `late`, first hooting: *The driver won’t wait. Anyone who isn’t served in time misses the bus.* 6 s. The only one allowed on top of the lesson. | `game.ts:698` | Night 1, wait | yes |
| TIP-06 | `empty`, 8 s, two wordings. At a shelf: *That shelf is empty. Fetch a crate from the stockroom door at the end of the counter, and carry it over.* At a machine: *It needs a moment. The light goes green when it’s ready.* | `game.ts:728` | Night 2 | yes |
| TIP-07 | `crate`, 7 s: *Carry it to a shelf that’s running low and press the same button. You pay for what goes on.* | `game.ts:739` | Night 2 | yes |
| TIP-08 | `wrong`, 7 s: *Wrong thing, but listen: what they say next is a clue.* | `game.ts:756` | Night 2 | yes |
| TIP-09 | `tube`, 9 s: *That light is out, and an unlit floor shows nothing. Bring a light bulb and stand under it.* | `game.ts:791` | Night 2 | yes |
| TIP-10 | `power`, 7 s: *The whole street is dark. It comes back by itself, but nothing reflects until it does.* | `game.ts:800` | Night 8 | yes |
| TIP-11 | `strand`, 9 s: *They’ll wait a while. Bring them what they need and they’ll lend a hand until morning.* | `game.ts:805` | Night 2 | yes |
| TIP-12 | `ice`, 7 s: *It’s frozen the floor. You’ll slide on it. Road salt melts it.* | `game.ts:866` | Night 6 | yes |
| TIP-13 | Each comes once in the life of a save. One refused because the lesson is running is not used up. | `coach.ts:27`, `:40` | Replay cannot see this; play Night 1 | yes (test `coach`) |
| TIP-14 | With touch the words speak of tapping, not keys. | `coach.ts:23`, `:60-75` | Touch screen | not tried |
| TIP-15 | By day on nights 1 to 3: *Drag anything to move it. Click a shelf to change what’s on it.* | `ui/day.ts:162` | Picture `day-shelves` | yes |
| TIP-16 | Last bus: *There’s one more bus. Walk out to it, or stay behind the counter.* Until it is decided. | `game.ts:848` | Picture `last-bus` | yes |

## 16. On screen at night

All of it, with every wording: Map 5.

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| HUD-01 | The bus board: route, *DUE*, *LEAVES*, *LEAVING*, a bar that empties green, amber, red. Under 10 s it swaps red and amber twice a second. | `ui/hud.ts:216` | Picture `bus-coming` | yes |
| HUD-02 | The till as a price sticker, stamping up and dipping down. The till on the counter shows the same in green dots. | `ui/hud.ts:273`, `view/shell.ts:316` | Night 1 | changed: a display on the till, bottom right, that also names what was sold |
| HUD-03 | *3 right first time +€1*: the run and what it is worth, from two. | `ui/hud.ts:284` | Night 5 | yes |
| HUD-04 | What is in hand: pictures, the name of the top one, *Q next item*. Or the crate and how many shelves it fills. | `ui/hud.ts:292` | Night 5 | yes |
| HUD-05 | A label at whatever the button would act on says what would happen, grey if it can't. | `ui/hud.ts:319` | Map 5 | yes |
| HUD-06 | Orange corner brackets on the floor round the same thing, breathing. | `view/world.ts:522` | Picture `night1-first-customer` | yes |
| HUD-07 | Speech bubbles, one a head, coloured by tone, never over each other, never off the screen. | `ui/hud.ts:397` | Picture `late-night-busy` | yes |
| HUD-08 | An amber bar in the bubble of whoever was left behind: how long they will wait. | `ui/hud.ts:426` | Picture `stranded` | yes |
| HUD-09 | Money floats up from where it was earned or spent. | `ui/hud.ts:177` | Night 1 | yes; it can cover the first words of the thanks |
| HUD-10 | News top left, three at most. | `ui/hud.ts:166` | Map 1 | changed: slips above the till, bottom right |
| HUD-11 | Key reminders bottom right; *Next bus, please* or *Close up now* only when it would do something. | `ui/hud.ts:466`, `game.ts:925` | Night 5 | yes |
| HUD-12 | During a close-up the news steps aside. During a cut, the receipt and the endings board, till and keys are gone. | `game.ts:220-244`, `:297`, `:374` | Map 7 | the endings yes; the slips stepping aside not looked at |

## 17. Camera

Numbers: Map 8.

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| CAM-01 | Looks from behind the open side, 28° round, 35° down, a narrow 24° lens. Follows the clerk by an eighth, so the shop drifts slightly. | `game.ts:542-557` | Night 1 | yes |
| CAM-02 | Stands further back as the shop grows. | `game.ts:542` | Night 14 | by reading; the larger rooms not looked at |
| CAM-03 | First moth: glides in close, lower, in slow motion, for 2.4 s, and home. | `game.ts:509`, `:538` | Picture `night1-first-moth` | yes |
| CAM-04 | Something handed back: glides to them and stays until the card is closed. | `game.ts:458`, `:538` | Picture `keepsake` | yes |
| CAM-05 | By day higher (47°), the whole floor beside the panel. | `game.ts:521` | Picture `day-shelves` | yes |
| CAM-06 | Last bus: goes out on the pavement with the clerk. | `game.ts:541` | Picture `last-bus-outside` | yes |
| CAM-07 | Title and leaving ending: from across the road at eye height; in the ending drawing slowly back. | `game.ts:29`, `:427` | Pictures `title-new`, `ending-left` | changed: the title is seen from further off, so that the name stands on the roof and in the wet road; the leaving ending yes |
| CAM-08 | Staying ending: straight down on the clerk's reflection, turned to whichever of four headings is clearest. | `game.ts:570` | Picture `ending-stayed-3` | yes, a little less steep |
| CAM-09 | Shakes when somebody makes a scene, most for the fossil. Can be switched off. | `game.ts:862`, `view/stage.ts:81` | Map 3.5 | asked for with the setting; not looked at |
| CAM-10 | Narrow and upright windows step back so that the shop still fits. | `view/stage.ts:90`, `game.ts:542` | Resize the window | not looked at |

## 18. The day screen

What each action answers with: Map 11.

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| DAY-01 | Between nights the shop from above and a panel with four tabs: *Shelves*, *Fittings*, *Improvements*, *Look*. *Before night 6*, the money, *Notes*, *Menu*. Opens on *Shelves*. | `ui/day.ts:23`, `:89`, `:146` | Pictures `day-*` | yes |
| DAY-02 | What is coming: *5 buses, 17 people. N22, N9, N7, N4.* and a face for each kind with how many. Kinds not met are an outline and *Somebody new*. | `ui/day.ts:246-255` | Picture `day-shelves` | yes |
| DAY-03 | *Bonus of €17 each if nobody misses the bus, you hand over at most 2 wrong things, and the floor is 75% clean at dawn.* | `ui/day.ts:256` | Day 6 | yes |
| DAY-04 | *Needed tonight, not out yet*: what will be asked for and stands nowhere. *Put out* if there is a free place, else *Needs a crate stand to go on.*, *Buy one* and the price: buys, places and fills it in one press. | `ui/day.ts:259-272`, `sim/day.ts:123` | Day 4 | yes |
| DAY-05 | *On the shelves*: every place with what it holds; empty ones *Empty wire rack*, *Empty till shelf*. | `ui/day.ts:273` | Picture `day-shelves` | yes |
| DAY-06 | A place opened, from the list or by clicking it in the shop: the fitting, *Move*, *Turn*, *Sell for €34*, its other places, and *What goes here*: everything on sale by now that can be kept there. What is needed comes first. Marks: *Needed tonight*, *Sells itself*, *Already out*, *Here now*. | `ui/day.ts:317-380` | Picture `day-inspect` | yes |
| DAY-07 | Looking at an article: *Costs €2, sells for €6. Holds 5.* and a line about it. Nothing there yet: *Pick something. It arrives with tonight’s delivery.* | `ui/day.ts:360`, `:378` | Picture `day-inspect` | yes |
| DAY-08 | Pressing what is there already clears the place. | `ui/day.ts:368` | Day 4 | yes (tests `day` of the game and of the interface) |
| DAY-09 | Till shelf: *Shelf behind the till*, *An arm’s length from the counter. The best place for whatever sells most.* It cannot be moved or sold. | `ui/day.ts:328` | Day 3 | not looked at |
| DAY-10 | The foot says what the delivery will cost: *Tonight’s delivery comes to €21*, *Shelves are full*, or *A full delivery is €48. You’ll get what €30 buys.* | `ui/day.ts:187-200` | Picture `day-refused` | the sum yes; the other two sentences not looked at |
| DAY-11 | *Open up* asks once if something needed is not out: *People will ask for candles you haven’t put out. Press again to open anyway.* | `ui/day.ts:202` | Day 2 | yes (tests `day` of the game and of the interface) |
| DAY-12 | Too dear: refused, the money sticker shakes. The price is shown in a different colour beforehand. | `ui/day.ts:218-238` | Picture `day-refused` | yes (tests `day` of the game and of the interface) |
| DAY-13 | *Fittings*: *To put things on*, and *To make it nicer*, *Better tips, and a few of them do something*. *You have 2.* Not yet: *Night 6* instead of a price. | `ui/day.ts:411` | Pictures `day-fittings`, `day-fittings-2` | yes |
| DAY-14 | *Improvements*: *The floor*, *Tools*, *The building*, the next step of each. *As good as it gets.*, *Yours*. | `ui/day.ts:441` | Picture `day-kit` | yes |
| DAY-15 | Everything is saved as it is done. | `ui/day.ts:134`, `game.ts:85` | Quit by day, start again | yes (test `flow`) |
| DAY-16 | Every article, fitting, improvement, floor and customer in a list is a photograph of the model itself, taken in the shop's light. | `view/photo.ts:1` | Pictures `day-*` | changed: photographed from the models beforehand (`tests/game/studio.tscn`), to be taken again when a model changes |
| PLC-01 | Drag a fitting with the mouse, or *Move* and arrows. It moves by whole tiles and lands where it is let go. | `ui/day.ts:634`, `:558` | Picture `day-place` | yes |
| PLC-02 | A new one is bought by putting it down: a copy stands where it would fit; *Put it here for €34*, *Turn*, *Never mind*. | `ui/day.ts:426`, `:519` | Picture `day-place` | yes |
| PLC-03 | Tiles under it green or red, a grid, and amber tiles that must stay free. | `view/planner.ts:31` | Picture `day-place` | yes |
| PLC-04 | Refused with the reason: *That’s through the wall*; *Something is there already*; *The doorway has to stay clear*; *That’s where people stand to be served*; *Nobody could get past that*; *You couldn’t reach the shelf behind it*. | `ui/day.ts:25`, `sim/shop.ts:176` | Test `shop` | yes |
| PLC-05 | It is never possible to wall in the counter, the clerk's side, the stockroom or any shelf. | `sim/shop.ts:193-203` | Test `shop` | yes (test `shop`) |
| PLC-06 | A dragged one let go on a bad place goes back where it came from. | `ui/day.ts:654` | Day 2 | yes (test `day`) |
| PLC-07 | Turning tries all other headings and shifts by a tile if it must; else *No room to turn it there. Move it somewhere clearer.* | `ui/day.ts:382` | Day 2 | yes (test `day`) |
| PLC-08 | No room at all: *There’s no room for one of those. Sell or move something first.*; from the needed list *No room left on the floor for another one. Move something first.* | `ui/day.ts:430`, `:288` | Fill the shop | yes (test `shop`) |
| PLC-09 | Selling is at once and gives everything back. | `ui/day.ts:397` | Test `shop` | yes (test `shop`) |
| PLC-10 | A new shelf opens straight at *What goes here*. | `ui/day.ts:610` | Day 2 | yes (test `day`) |
| PLC-11 | When walls move or the flap opens, whatever stands in the way moves to the nearest place that will do, or is sold back. | `sim/day.ts:83` | Test `shop` | yes (test `shop`) |
| PLC-12 | Fittings hop into place. | `view/world.ts:355` | Day 2 | new: it was written and never happened (F-05); asked for, not looked at |

## 19. Improvements, fittings and looks

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| UPG-01 | **Flooring**, three steps: mirrors more (MIR-04) and opens more patterns. Laid at once, in the first pattern of its kind. | `sim/day.ts:105` | Pictures `floor-tier-*` | yes, all four steps |
| UPG-02 | **Mop**, two steps: MOP-01 to MOP-03. | `sim/data/upgrades.ts:89` | Replay | yes, by Replay |
| UPG-03 | **Basket**, two steps: HND-01. | `sim/night.ts:138` | Replay | yes, by Replay |
| UPG-04 | **Doormat**, two steps: GRM-06. Not seen in the shop. | `sim/night.ts:106` | Replay | yes, by Replay |
| UPG-05 | **Shelf behind the till**, three: one place each, on the wall within arm's reach of the counter. Posters hang where one could still go. | `sim/day.ts:104`, `view/shell.ts:187` | Picture `regular-moth` | yes |
| UPG-06 | **Deeper shelves**: STK-01. | `sim/shop.ts:232` | Test `shop` | yes (test `shop`) |
| UPG-07 | **Counter flap**: a second way through at the door end; it stands open. | `sim/shop.ts:164`, `view/shell.ts:137` | Day 3 | yes (`evidence/fixtures/flap.jpg`) |
| UPG-08 | **Twin brewer**: two cups, 2.8 s each. | `sim/night.ts:226` | Replay | yes, by Replay |
| UPG-09 | **Stock trolley**: one crate fills two places. | `sim/night.ts:1154` | Replay | yes, by Replay |
| UPG-10 | **Room**: 9 × 8, then 11 × 8, then 11 × 10 with a longer counter and a fourth place at it, and six tubes instead of four. | `sim/shop.ts:102`, `:347` | Day 4, Day 7 | 9 × 8 yes; the larger rooms by rule, their new walls are being made |
| FIT-01 | **Rubber plant** sways. **Cactus** does nothing. | `view/fittings.ts:186`, `:200` | Picture `fittings` | not looked at in motion |
| FIT-02 | **Waiting bench**: two seats for whoever is left behind. | `sim/night.ts:111` | Night 3 | yes |
| FIT-03 | **Standing lamp**: a moth's tip is €1 more, before charm. | `sim/night.ts:914` | Replay | changed: it lights the floor around it as well (W-02); not looked at |
| FIT-04 | **Umbrella stand**: GRM-06, only within 3 of the door. | `sim/night.ts:105` | Replay | yes, by Replay |
| FIT-05 | **Drying fan**: GRM-08. It spins, and stops with the power. | `view/fittings.ts:255` | Night 5 | the rule yes; the spinning not looked at |
| FIT-06 | **Fish tank**: five fish going round. | `view/fittings.ts:263` | Picture `fittings` | not looked at in motion |
| FIT-07 | **Shop cat** on a cushion: breathes, tilts its head. Its reflection is a cat. | `view/fittings.ts:280` | Picture `fittings` | not looked at in motion |
| FIT-08 | **Jukebox**: its tunes instead of the radio's (MUS-04). Its arch goes round the rainbow in 20 s, the record turns. | `view/fittings.ts:291` | Night 7 | the rule yes; not looked at in motion |
| FIT-09 | **Gumball machine**, **claw machine**, **photo booth**: MNY-07. The claw wanders by itself. The booth has four small prints on its side. | `view/fittings.ts:242`, `:301`, `:313` | Picture `fittings` | the rule yes; not looked at in motion |
| FIT-10 | **Fridge**, **freezer**, **racks**: goods behind glass, price labels along the edges. Tall ones hide who stands behind. | `view/fittings.ts:37-115` | Picture `goods` | yes |


**Fittings that live.** What moves or glows in each by itself, day and night. *Power* is 0 to 1, see LGT-03.

| Fitting | What it does | Source |
| --- | --- | --- |
| Coffee machine | Lamp on the lid: red `#d8402a` with nothing in it, `#ffb02e` and `#5a3a10` by turns 2.2 times a second while brewing, green `#3dff7a` with a cup ready, near black without power. Amber bar beside it fills with the cup. From 30 % on and while a cup stands there: three puffs of steam, rising 0.4 in 1.7 s, swelling and fading. | `view/fittings.ts:117-156` |
| Hot dog grill | The same lamp. Six rollers turn at 1.4 rad/s × power, with the sausages lying still on them. The heater above glows `#ff9a4a`, trembling 5 % at 5 rad/s, out without power. | `view/fittings.ts:159-183` |
| Glass fridge | Lit from under its red lid, always. | `view/fittings.ts:86-99` |
| Rubber plant | The leaves lean 0.015 to and fro at 0.8 rad/s. | `view/fittings.ts:186-198` |
| Standing lamp | Shade glows, down to 15 % without power. Lights nothing (section 29). | `view/fittings.ts:222-226` |
| Drying fan | Four blades at 22 rad/s × power. | `view/fittings.ts:255-260` |
| Fish tank | Five fish, orange, yellow, pink, white, orange, each on its own round at 0.35, 0.42, 0.49, 0.56, 0.63 rad/s, 0.68 to either side, bobbing 0.03; they turn at the ends. | `view/fittings.ts:263-277` |
| Shop cat | Ginger, striped tail round itself, on a red cushion, asleep. Breathes 3 % at 1.4 rad/s, tilts its head 0.06 at 0.3 rad/s. | `view/fittings.ts:280-288` |
| Jukebox | The arch goes through all colours in 20 s, its light × power. The record turns at 3 rad/s × power. | `view/fittings.ts:291-298` |
| Claw machine | The claw wanders 0.24 left and right at 0.4 rad/s and 0.2 back and forth at 0.31 rad/s, over sixteen toys. | `view/fittings.ts:301-310` |
| Gumball machine, cactus, bench, umbrella stand, racks, crate stand, freezer, photo booth | Nothing moves. | |

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| LOK-01 | Eight floors, 25 colour sets; four walls, 13 sets. A floor needs the flooring it belongs to: *Needs ceramic tile*, *Needs terrazzo*, *Needs marble*. Free. | `sim/data/style.ts:15`, `ui/day.ts:468` | Pictures `day-look`, `day-look-2` | yes in the lists, the rosette and azulejo in the shop |
| LOK-02 | Eight colours of counter and of apron; six of sign. The clerk has a new apron on at once, and bounces. | `ui/day.ts:495-497` | Picture `day-look-2` | counter and sign yes; the bounce not looked at |
| LOK-03 | The sign outside: any 12 letters, in capitals. Empty: *BAY 4*. It is seen on the title, on the receipt and in the leaving ending. | `ui/day.ts:501`, `view/shell.ts:261`, `ui/sheets.ts:31` | Pictures `title-continue`, `receipt` | yes on the title and the receipt |
| LOK-04 | The apron's colour is also the one in the floor, and everything the empty apron does there. | `view/cast.ts:375` | Picture `clerk` | yes in orange; no other colour looked at |

| Id | Name | Tiles | Holds | Price | From night | Charm | Height | Printed about it |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `rack` | Wire rack | 2 × 1 | 2 × 8 (shelf) | €34 | 1 | – | 1.05 | Two products. Low enough to see over. |
| `stand` | Crate stand | 1 × 1 | 1 × 6 (shelf) | €15 | 1 | – | 0.75 | One product. Fits in a corner. |
| `fridge` | Glass fridge | 1 × 1 | 1 × 8 (fridge) | €42 | 1 | – | 1.75 | One cold product. Tall, so mind the view. |
| `freezer` | Chest freezer | 2 × 1 | 2 × 8 (freezer) | €68 | 6 | – | 0.85 | Two frozen products. Nice and low. |
| `coffee` | Coffee machine | 1 × 1 | 1 × 1 (coffee) | €85 | 1 | – | 1.5 | One cup at a time. |
| `grill` | Hot dog grill | 1 × 1 | 1 × 3 (grill) | €78 | 7 | – | 1.4 | Three at a time. Keeps them warm for a while. |
| `plant` | Rubber plant | 1 × 1 | – | €35 | 1 | 2 | 1.3 | Thrives on strip light and neglect. |
| `cactus` | Cactus | 1 × 1 | – | €30 | 2 | 2 | 1 | Nobody has ever knocked it over twice. |
| `bench` | Waiting bench | 2 × 1 | – | €50 | 2 | 2 | 0.6 | For anyone who misses the bus. |
| `lamp` | Standing lamp | 1 × 1 | – | €70 | 2 | 3 | 1.6 | Brightens the floor around it. Moths approve. |
| `umbrellas` | Umbrella stand | 1 × 1 | – | €60 | 3 | 1 | 0.8 | Put it near the door. Fewer muddy prints. |
| `gumball` | Gumball machine | 1 × 1 | – | €90 | 3 | 3 | 1.2 | Takes one coin from most people going past. |
| `heater` | Drying fan | 1 × 1 | – | €110 | 4 | – | 0.7 | Footprints near it fade by themselves. |
| `aquarium` | Fish tank | 2 × 1 | – | €180 | 4 | 6 | 1.3 | Not for sale. Please do not greet it. |
| `cat` | Shop cat | 1 × 1 | – | €150 | 5 | 7 | 0.5 | Comes with a cushion. Reflection matches. We checked. |
| `jukebox` | Jukebox | 1 × 1 | – | €260 | 6 | 8 | 1.5 | Three records. All of them slow. |
| `claw` | Claw machine | 1 × 1 | – | €320 | 7 | 9 | 1.9 | Keeps people busy, and their coins. |
| `photobooth` | Photo booth | 2 × 1 | – | €480 | 9 | 12 | 2 | Prints what it sees. |

| Id | You start with | Step | Price | From night | Printed about it |
| --- | --- | --- | --- | --- | --- |
| `floor` 1 | Old lino | Ceramic tile | €90 | 2 | Shines when it's clean. You will see faces in it. |
| `floor` 2 |  | Terrazzo | €240 | 4 | Polished stone. Shows up things you can only guess at now. |
| `floor` 3 |  | Marble | €520 | 7 | As good as a mirror. The statue will want to talk about it. |
| `mop` 1 | String mop | Wide mop | €55 | 2 | Half as wide again. Covers the counter front in two passes. |
| `mop` 2 |  | Floor buffer | €190 | 5 | Electric. Leaves a shine that lasts twice as long. |
| `basket` 1 | Bare hands | Shopping basket | €65 | 2 | Carry two things. Serve two people per trip. |
| `basket` 2 |  | Bigger basket | €210 | 5 | Carry three things. |
| `mat` 1 | No doormat | Doormat | €40 | 2 | About half the mud stays by the door. |
| `mat` 2 |  | Long doormat | €140 | 4 | Most of the mud stays by the door. |
| `backbar` 1 | Bare wall behind the till | Shelf behind the till | €70 | 2 | One product, an arm's length from the counter. |
| `backbar` 2 |  | Second till shelf | €110 | 3 | One more product within reach. |
| `backbar` 3 |  | Third till shelf | €160 | 5 | Goes where the posters are. |
| `deep` 1 | Shelves hold five | Deeper shelves | €80 | 3 | Every place holds eight. Fewer trips to the stockroom. |
| `flap` 1 | One way round the counter | Counter flap | €120 | 3 | A second way through, at the door end. Much shorter. |
| `brew` 1 | One cup at a time | Twin brewer | €85 | 3 | Coffee machines make two cups, and make them faster. |
| `trolley` 1 | One crate, one shelf | Stock trolley | €75 | 4 | A trip to the stockroom fills two places. |
| `room` 1 | 9 by 8 tiles | Knock through | €320 | 4 | Two tiles wider. The dry cleaner's has given up. |
| `room` 2 |  | Build out the back | €620 | 7 | Two tiles deeper, with a longer counter and a fourth place at it. |

| Floor | Flooring needed | Colour sets |
| --- | --- | --- |
| Lino | Old lino | #b7b594 #a4a98b #6f745f · #a9b3ad #97a49f #5f6d69 · #bfa58f #ae937d #75604f |
| Checker | Ceramic tile | #dfe3d2 #3f7a68 #a9b5a2 · #e8e4d6 #2b2f36 #a7a69c · #f0dcc4 #b5452f #c99a7d · #dbe6ea #2f5f86 #8fa9b8 |
| Octagon | Ceramic tile | #e6e6da #2c5f52 #9fb0a2 · #efe2cf #7a3b2c #c0a58c · #dfe7ea #27384a #93a5b0 |
| Cross and star | Ceramic tile | #e2e5d6 #2f8a78 #e0a638 · #f1e3cf #c8553d #3f6f8a · #dfe2e4 #4a5568 #c98a4b |
| Terrazzo | Terrazzo | #dfe2d8 #4f8a78 #c8713f · #3b4a48 #a7d0c0 #e0a15a · #efe0d8 #b56a5a #54706e |
| Rosette | Terrazzo | #ecebdc #1f6f86 #e8b52e · #efe6da #2f6f5e #d2603a · #e9e9ee #3a3f5c #b98a4a |
| Wave | Terrazzo | #e9e8df #22282c #8e928e · #e6ece6 #2b6a5c #8fb0a3 · #f0e4d2 #8a4a34 #c3a184 |
| Marble | Marble | #eef0ea #cdd6d0 #7f918a · #26302f #3b4a48 #b9a06a · #efe2da #dcc6ba #a06f5c |

| Walls | Colour sets |
| --- | --- |
| Half tile | #cfdccb #8fb8a4 #2f6f5e · #e8dcc0 #c98a5b #7a3b2c · #d5dfe6 #86a5bd #2f5f86 · #e6d3cf #c4837b #6e3a3f |
| Metro tile | #e8ece2 #dfe6dc #3f7a68 · #e9e3d2 #e0d6bd #a8542f · #38484a #445758 #d9a441 |
| Painted tile | #eef0e6 #1f6f86 #e8b52e · #f1ead8 #2f7a5e #d2603a · #eceef0 #3a4f8a #8fb3d9 |
| Wood panel | #d9c9a8 #9a6a3f #5b3a24 · #cdd6c8 #5f7a62 #2b4a3a · #d6cfc8 #6e5a50 #3a2f2c |

| Also | Colours |
| --- | --- |
| Counter | #c8553d #2f7a66 #2f5f86 #d9a441 #7a4a8a #5b6266 #a86f38 #d47a92 |
| Apron | #e4572e #2f7a66 #2f6fc0 #e0a638 #b0477a #3a4048 #f0eee4 #7a5a3a |
| Sign | #e4572e #1f7a63 #1f5fa8 #a8327a #22282c #b5780f |

## 20. Dawn, receipt, endings

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| DWN-01 | The last bus gone, 16 s to finish the floor in the morning light. *Close up now* ends it. | `sim/night.ts:248`, `:327` | Picture `dawn` | yes |
| DWN-02 | Birds, and Allotments on a guitar. | `audio/ambience.ts:204`, `audio/sound.ts:201` | Listen, Night 1 to the end | plays; nobody has listened |
| DWN-03 | Closing: the tubes go out one after another, 0.34 s apart, and leave the shop to the morning. | `view/world.ts:260`, `:363` | Picture `lights-out` | the dark shop behind the receipt yes; one after another not looked at |
| REC-01 | The receipt prints itself, a line every 62 ms: sign, *Night 3, closed at 06:00*, *Served 12 of 13*, *Tips*, *Grabbed in passing*, *Coin machines*, *Stock used*, the three bonuses, *Made tonight*, *In the till*, *Right first time*, *Best run*, *Stayed to help*. What is nothing is left out, but for *Tips*. | `ui/sheets.ts:25` | Picture `receipt` | changed: out of the till, bottom right, and it leaves a line to sign |
| REC-02 | A bonus missed says by how much: *1 did*, *2 left*, *3 wrong*, *5 served*, *61%*. | `sim/night.ts:1283-1295` | Night 5 | yes |
| REC-03 | First press: all at once. Second: *Lock up*. | `ui/sheets.ts:70` | Night 1 | yes |
| END-01 | When all eight are back and Odete has said so, one more bus comes after that night's dawn: *NOT IN SERVICE*. The door is open to the clerk. | `sim/night.ts:252`, `:345` | Test `night`. Picture `last-bus`. | yes |
| END-02 | It waits as long as it takes. Nothing else happens. | `sim/night.ts:260` | Test `night` | yes |
| END-03 | **Get on**, at either door: five lines, the shop from across the road getting smaller. Title. | `game.ts:402`, `sim/data/story.ts:56` | Pictures `ending-left`, `ending-left-name`. Map 7. | yes |
| END-04 | **Stay**, behind the counter: five lines; at the third the camera looks down and somebody looks back up; at the fifth that one waves by itself. Title. | `game.ts:409`, `sim/data/story.ts:64`, `view/cast.ts:400` | Pictures `ending-stayed-1`, `-2`, `-3` | yes |
| END-05 | After leaving: a new clerk, nobody in the apron again, all that was handed back gone from the floor. Everything it *does* stays. | `view/world.ts:250` | Continue after leaving | the rule yes (test `flow`); the clerk afterwards not looked at |
| END-06 | After staying: the same clerk, as they are in the floor. | `view/world.ts:250` | Continue after staying | the rule yes (test `flow`); the clerk afterwards not looked at |
| END-07 | After either the nights go on, and that bus never comes again. | `sim/night.ts:252` | Test `night` | yes |

## 21. Title, pause, settings, saving

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| TTL-01 | The shop at night from across the road, the player's own, the clerk behind the counter, rain. The name runs in on lamps from the right like a destination and stays. | `game.ts:246`, `ui/title.ts:48` | Pictures `title-new`, `title-continue` | changed: NIGHT in lit letters on the roof, SHIFT in the road |
| TTL-02 | *Start the first night* or *Continue to night 7*; *Settings*. Enter starts at once. | `ui/title.ts:33` | Start | changed: a board with six or seven lines, three games side by side, records, credits, quit |
| TTL-03 | A new game goes straight into night 1, with Odete's note and *Pick up the mop*. | `game.ts:263` | Picture `note-first` | yes |
| PAU-01 | Pausing stops shop and clerk, not the picture: rain falls, lamps burn, the music goes behind a wall. | `game.ts:884`, `audio/sound.ts:166` | Picture `pause` | yes; the muffled music nobody has listened to |
| PAU-02 | Pauses by itself when the window is hidden in a night. All sound stops then. | `game.ts:185` | Night 1, minimise | changed: also when another window comes in front, not only when hidden (test `window`) |
| PAU-03 | *Leave for the title screen. Tonight starts again next time*: a night broken off is not saved. | `ui/sheets.ts:156` | Night 2 | yes |
| SET-01 | Volumes: *Everything* 0.8, *Music* 0.7, *Sounds* 0.9, *Voices* 0.8, *Rain and hum* 0.7, in steps of 0.05, heard at once. Loudness is the square. | `ui/sheets.ts:173`, `core/settings.ts:27`, `audio/sound.ts:156` | Picture `settings` | changed: the interface has a slider of its own; test `window` |
| SET-02 | *Picture*: *Chunky* 300, *Normal* 400, *Fine* 540 lines. | `ui/sheets.ts:161` | Picture `settings` | yes in the list; Chunky and Fine not looked at in the game |
| SET-03 | *Patient drivers*, *Pictures in speech*, *Bigger lettering*, *Flickering lamps*, *Camera shake*: section 24. | `ui/sheets.ts:175` | Picture `settings` | yes in the list |
| SET-04 | *Start over from night 1*, on the title only, asks once more: *This clears the shop you have. Press again to do it*. | `ui/sheets.ts:145` | Title with a save | changed: *Tear it up* on a card of the rack |
| SET-05 | Settings are kept apart from the game and outlive a new one. | `core/settings.ts:23` | Start over, look again | yes (test `settings`) |
| SET-06 | The keys are written at the foot: *WASD walk, E use, Space mop, Q next item, Tab notes*. | `ui/sheets.ts:181` | Picture `pause` | yes |
| SAV-01 | One game, saved by itself: when the day opens, at every change by day, when the shop opens for the night (delivery already paid and on the shelves), when it closes, at an ending. **Never during a night.** A new game is first written when night 1 closes. | `game.ts:85`, `:214`, `:306`, `:334`, `:361`, `:377` | Quit in the middle of night 3: *Continue to night 3*, shelves full, nothing earned. `SAVES.md`. | changed: three games instead of one (test `flow`) |
| SAV-02 | A save from an earlier version gets what it lacks. One that can't be read is not used. | `sim/shop.ts:316` | Test `saves` | yes; a damaged one is told of, and its copy from before is used (tests `saves`, `window`) |
| SAV-03 | If nothing can be stored the game plays on. | `sim/shop.ts:329` | Test `saves` | yes, told of once (test `window`) |
| SAV-04 | Everything about the shop is in it, also who has been met, what has been found out, every hint shown and note read, every night's result, the name on the badge and how it ended. | `sim/shop.ts:47-73` | Test `saves` | yes (tests `saves`, `flow`) |
| SAV-05 | A browser save can be carried over. New: native only. | – | Test `saves`; `SAVES.md` | yes: the file dropped on the title (test `flow`) |

## 22. Controls

Who gets a press: Map 13.

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| INP-01 | Keys: `WASD` or arrows, `E` or Enter use, Space or either Shift mop, `Q` next in hand, `R` next bus, Tab or `N` notebook, Esc or `P` pause. | `core/input.ts:6`, `:41-65`, `game.ts:480` | Night 1 | yes |
| INP-02 | Mouse: a click walks there; on a thing or somebody, walks there and uses it. Held down, the clerk follows the pointer, slower when near. Right button mops. | `core/input.ts:71-97`, `game.ts:631`, `:643` | Night 1 with the mouse alone | yes |
| INP-03 | A click near a small thing counts: within 15u, people and jobs before shelves. | `game.ts:596` | Night 5 | yes (tests `input`, `day`) |
| INP-04 | A click on the label uses it, on the tray picks from it, on *Mop*, *Notes*, *Pause* presses them. | `game.ts:160-184` | Night 1 | yes (tests `input`, `day`) |
| INP-05 | The pointer becomes a hand over what can be used; by day a grabbing hand over what can be moved. | `game.ts:148`, `ui/day.ts:122` | Night 1, Day 2 | changed: a pointer of its own; not looked at |
| INP-06 | Gamepad at night: stick or cross walks, A use, Y next in hand, X or right shoulder or right trigger mop, left shoulder or left stick next bus, Start pause, Select notebook. | `core/input.ts:126-145` | Gamepad | yes, with a controller's events; no real controller tried |
| INP-07 | Gamepad elsewhere: stick or cross steps between buttons, five a second, A yes, B back, X turn, Y move, shoulders for tabs. | `game.ts:141`, `:659` | Gamepad, Day 2 | yes, with a controller's events; no real controller tried |
| INP-08 | The whole game can be played with keys alone, by day too: arrows go to the nearest button that way, Tab goes round. | `ui/focus.ts:22` | Day 2, no mouse | yes |
| INP-09 | Touch: tap and hold as with the mouse; `Mop` stays down until pressed again; buttons grow; key caps go. Changes over by itself with whatever was used last. | `core/input.ts:102`, `game.ts:133`, `:168` | Touch screen | not tried on a touch screen |
| INP-10 | A key held when a sheet opens, or when the window loses focus, does not go on walking. | `core/input.ts:108`, `game.ts:152` | Night 1, hold `D`, press Esc | yes (tests `input`, `day`) |
| INP-11 | Keys act by their place on the board, not by their letter, so they fit any keyboard. | `core/input.ts:61` | Another layout | yes: by place (`physical_keycode`); no other keyboard tried |
| INP-12 | Changing keys: not in the browser version. The owner asks for it natively. | – | `UI_DESIGN_SYSTEM.md` | yes: every key and button, two each |

## 23. Picture and automatic quality

The native picture is described in `ART_DIRECTION.md`. These are the browser version's own numbers.

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| PIC-01 | Drawn small and enlarged by whole numbers, so every pixel is the same size: 360 lines at 1080p (setting *Normal*), 270 *Chunky*, 540 *Fine*. | `view/pipeline.ts:132-151` | Picture `night1-first-customer`, magnified | yes |
| PIC-02 | A dark line one pixel wide wherever something stands in front of something else. | `view/pipeline.ts:36` | the same | yes |
| PIC-03 | 15-bit colour with a 4 × 4 dither, colours 12 % stronger, blacks leaning to bottle green, corners a little darker. | `view/pipeline.ts:45-62` | the same | not compared |
| PIC-04 | Lettering keeps its own pixel grid, the same as the picture's, never under a readable size. | `game.ts:197-204` | Small window | not compared |
| PAC-01 | If frames take over 22 ms on average for 2.5 s the picture gets plainer by a step: 1 the mirror borrows the shop's shadows, 2 shadows every other frame and a smaller mirror, 3 fewer pixels. Never back up, so it does not come and go. | `core/pace.ts:25`, `view/pipeline.ts:80` | Slow machine | changed: three levels, the picture's size stays; not seen to happen |
| PAC-02 | Not judged for 3 s after the start, 1.5 s after each cut, or while the window is away. | `core/pace.ts:20-35`, `game.ts:241`, `:877` | – | yes, by reading; not seen to happen |
| PAC-03 | Rules never step more than 0.034 s at once, whatever the frames do. | `game.ts:900` | Test `night` | changed: steps of one sixtieth, however long the picture took |
| PAC-04 | A message in plain words if the picture cannot be started. | `main.ts:9-16` | – (natively: no Vulkan) | not tried |

## 24. Making it easier to play

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| ACC-01 | *Patient drivers*: every bus stands half as long again. Counts from the next night on. No penalty, no mark. | `sim/night.ts:97`, `game.ts:281` | Replay, runs `patient-*` | yes, by Replay |
| ACC-02 | *Pictures in speech*: REQ-09. On at first. | `ui/hud.ts:420` | Settings | the setting is there; not looked at |
| ACC-03 | *Bigger lettering*: a quarter larger, and never under 1.9 px a dot. | `game.ts:197` | Settings | yes (tests of the interface, at every size of window) |
| ACC-04 | *Flickering lamps* off: no buzzing tubes. The street lamp's stutter stays (it should not). | `game.ts:913`, `view/street.ts:127` | Settings, Night 8 | the setting is there; not looked at |
| ACC-05 | *Camera shake* off. | `game.ts:864` | Settings, Night 7 | the setting is there; not looked at |
| ACC-06 | Both off at first if the system asks for less motion; then stamps, pops, shakes and sheets do not move either. | `core/settings.ts:25`, `ui/ui.css:163`, `:323`, `:450` | Windows setting | asks Windows on the first start; not tried |
| ACC-07 | Nothing is said by colour alone: tones differ in words, the board in words and bar, tiles in red come with the reason. | `ui/hud.ts:216`, `ui/day.ts:25` | – | yes |
| ACC-08 | No timer where one reads: sheets stop the shop. | `game.ts:897` | Night 1, Tab | yes |
| ACC-09 | Sounds say most things twice: hooting, ticks, footsteps, pings. | Map 9 | – | plays; nobody has listened |
| ACC-10 | Labels and live texts for screen readers. | `ui/title.ts:22`, `:81`, `ui/stack.ts:40` | Browser only; natively Godot's AccessKit | names for everything one can get to (test of the interface); no screen reader tried |

## 25. Music, radio, sound

Tunes, instruments and every sound: Map 9 and Map 10.

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| MUS-01 | Six tunes written for the game, played by the program itself: Bay Four (bossa, 126), Lamp Works (waltz, 138), The Reservoir (slow, 84), Allotments (shuffle, 116), Twenty-two (cha-cha, 118), Cold Stores (very slow, 78). | `audio/music.ts:24-91` | Test `words`: in time and in tune | plays (tests `audio`); nobody has listened |
| MUS-02 | At night they come out of a small radio, a different one first each night, then all in turn, with 2.4 s between. | `audio/sound.ts:190` | Night 1, Night 2 | plays (tests `audio`); nobody has listened |
| MUS-03 | From night 7 reception goes odd four nights in five: organ (7), celesta (8), flat and slow (9), nothing wrong (10), whistling (11), and round again. | `audio/sound.ts:190-219` | Night 7 to Night 11 | plays (tests `audio`); nobody has listened |
| MUS-04 | With a jukebox: The Reservoir, Cold Stores, Lamp Works, fuller. | `audio/sound.ts:190-219` | Night 7 | plays (tests `audio`); nobody has listened |
| MUS-05 | Follows the shop: a shaker in a bus's last 9 s while somebody is unserved; a run warms it up with a vibraphone and a tambourine; in a power cut it winds down and up again. | `audio/sound.ts:250`, `audio/music.ts:275`, `:407` | Night 8 | plays (tests `audio`); nobody has listened |
| MUS-06 | Its tape sags when things go wrong. | `audio/sound.ts:24` | Night 2, wrong thing thrice in a row | plays (tests `audio`); nobody has listened |
| MUS-07 | Ducks for the three great moments: first moth, something handed back, dawn. | `audio/sound.ts:26`, `:235` | Night 1 | plays (tests `audio`); nobody has listened |
| MUS-08 | Title, dawn, day and endings have arrangements of their own. | `audio/sound.ts:190-219` | Map 10 | plays (tests `audio`); nobody has listened |
| MUS-09 | Silent while the last bus stands. | `game.ts:846` | Last bus | plays (tests `audio`); nobody has listened |
| SFX-01 | A sound of its own for every event and every action. | `audio/sfx.ts:41-225` | Map 9 | plays (tests `audio`); nobody has listened |
| SFX-02 | Right first time climbs a scale with the run, so one hears how it goes. | `audio/sfx.ts:75` | Night 5, `--bot good` | plays (tests `audio`); nobody has listened |
| SFX-03 | Last 5 s of a bus: a tick a second, rising, while anybody off it is unserved. | `audio/sound.ts:273` | Night 1, wait | plays (tests `audio`); nobody has listened |
| SFX-04 | From left to right where they happen. | `game.ts:672` | Headphones | plays (tests `audio`); nobody has listened |
| AMB-01 | Rain, louder at the open door; strip lights hum by how many burn; the fridge by how many there are; the bus's diesel; a car now and then; drips; the town; birds in the morning. | `audio/ambience.ts:135-238` | Map 10 | plays (tests `audio`); nobody has listened |
| AMB-02 | Nine kinds of footsteps. | `audio/ambience.ts:242` | `CHARACTER_ROSTER.md` | plays (tests `audio`); nobody has listened |
| AMB-03 | The mop swishes with speed and now and then squeaks. The buffer whirrs. | `audio/ambience.ts:158` | Night 1, Night 6 | plays (tests `audio`); nobody has listened |
| VOX-01 | Nine kinds of voice without words, each line spoken from its own vowels. A clue for those who listen. | `audio/voices.ts:23` | `CHARACTER_ROSTER.md` | plays (tests `audio`); nobody has listened |
| VOX-02 | Questions rise, statements sink; happy and upset sound so. Two of a kind differ a little. | `audio/voices.ts:79-146` | Night 5 | plays (tests `audio`); nobody has listened |

## 26. Street, shop and small life

| Id | What it does | Source | Check | Native |
| --- | --- | --- | --- | --- |
| STT-01 | The bus: ten tiles long, orange with a cream stripe, lit windows with heads in about half the seats, number and name in amber dots in front and on the side, brake lights, shivering engine. It nods as it stops and kneels at the kerb. | `view/street.ts:137-292`, `view/world.ts:442-474` | Pictures `bus-coming`, `bus-open` | yes |
| STT-02 | *NOT IN SERVICE*: the same bus. | `view/world.ts:448` | Picture `last-bus` | yes |
| STT-03 | Shelter with a bench, stop with a 4, bin, railings across the road. | `view/street.ts:39` | Picture `bus-coming` | yes |
| STT-04 | Three sodium lamps. The first stutters now and then. They go out as it gets light. | `view/street.ts:125` | Night 1 | yes; the stutter not looked at |
| STT-05 | Paving in waves, double yellow road lines, puddles with rings of rain. | `view/floor.ts:145-206` | Picture `bus-open` | yes |
| STT-06 | Rain outside only, half by day, gone in the morning. | `view/world.ts:341` | Picture `dawn` | yes |
| SHP-01 | Sliding doors open for anybody within 1.2, and let the rain in louder. | `view/world.ts:342` | Night 1 | not looked at |
| SHP-02 | On the counter: a till with the takings in green, a brass bell, a tip jar, scratch cards. Behind it a bin. | `view/shell.ts:131-181` | Picture `night1-start` | yes |
| SHP-03 | On the wall: clock, stockroom with plastic strips and a *STOCK* sign, notice board with five papers, fire extinguisher, posters where till shelves could go. | `view/shell.ts:183-242` | Picture `night1-start` | yes |
| SHP-04 | Outside, on the title only: the lit sign, tiles under the windows, gas bottles in a cage. | `view/shell.ts:261-314` | Picture `title-new` | yes, but the gas bottles were not looked for |
| SHP-05 | Goods are models, each its own; the first of a place stands in front. | `view/goods.ts:16-118` | Picture `goods` | yes |
| FX-01 | Small cubes for coins, cloth, drops, feathers, dust, sparks; 700 at most. | `view/fx.ts:65` | Map 4 | yes; how many at most not counted |
| FX-02 | Steam over coffee, breath of Frost, drops of Reservoir, feathers of Pigeons. | `view/fittings.ts:148`, `view/cast.ts:159` | Night 6 | Frost's yes; the others not looked at |

## 27. Secrets

Never explained anywhere in the game. Keep them, and keep quiet about them.

| Id | What it is | Source | Check | Native |
| --- | --- | --- | --- | --- |
| SEC-01 | The clerk has no reflection: an apron, and a mop that moves by itself. Odete asks on night 9: *When you mop behind the till, do you ever look at yourself?* | `view/cast.ts:375`, `sim/data/story.ts:19` | Night 1, mop where the clerk stands | yes |
| SEC-02 | Each thing handed back appears on that nobody, one after another, until it is nearly somebody. | `view/cast.ts:293` | Picture `keepsakes` | with seven and with eight yes; one after another not looked at |
| SEC-03 | With the name on the badge the rest is there: the same face, above and below. | `view/cast.ts:372` | Picture `badge-night` | yes |
| SEC-04 | If the clerk leaves, the next one is nobody again. | `view/world.ts:250` | Continue after leaving | the rule yes; not looked at |
| SEC-05 | The wet pavement gives people away before they are in the door. | `view/floor.ts:186-205` | Picture `bus-open` | see MIR-10 |
| SEC-06 | Footprints, footsteps, voices and tells give everybody away without looking down. | GRM-03, AMB-02, VOX-01, GST-13 | – | see GST-08, GST-13, AMB-02, VOX-01 |
| SEC-07 | A person has nothing to notice, and *That is how you know.* | `sim/data/species.ts:67` | Notebook | not looked at |
| SEC-08 | Signal's lamps flicker as it goes under them; the radio in the back said Odete's name. | `view/cast.ts:198`, `sim/data/story.ts:18` | Night 8 | the rule yes; not looked at |
| SEC-09 | Trouble can be used: a reservoir's flood is the best floor of the night, Frost's ice comes up cleaner, and both walk the floor clean. | `sim/night.ts:808`, `:832`, `sim/grime.ts:95` | Night 3 | yes, by Replay |
| SEC-10 | The cat's reflection is a cat. *Reflection matches. We checked.* | `sim/data/fixtures.ts:47` | Picture `fittings` | the words yes; not looked at |
| SEC-11 | The two fish: *Not for sale. Please do not greet it.* (the tank), and Alan, who waves in the notebook. | `sim/data/fixtures.ts:46`, `sim/data/species.ts:107` | – | the words yes; not looked at |
| SEC-12 | *Prints what it sees*: the photo booth's four prints. Nothing comes of it in the browser version. | `sim/data/fixtures.ts:50` | Picture `fittings` | not looked at |
| SEC-13 | *The N12 is due in four minutes. They'll be wanting socks.*: the last words are the first lesson. | `sim/data/story.ts:64` | Picture `ending-stayed-3` | yes |
| SEC-14 | Those who left are signed for: *On Monday someone comes to the lost property office…* with the clerk's name. | `sim/data/story.ts:56` | Picture `ending-left-name` | yes |
| SEC-15 | A little ice on the N1 board: newspapers are *Tomorrow's, on the late buses.*; the sandwich is *Made this morning. Some morning.* Every article has a line. | `sim/data/products.ts:32` | Day 1 list | not looked at |

## 28. Everything anybody says or writes

Exactly as in the source. The native game takes them from `native/data/*.json`, which must stay the
same letter for letter; Test `words`.

**What people ask with.** The same for everybody.

| Need | Notebook heading | Lines, shared by everybody |
| --- | --- | --- |
| `hungry` | Hungry | “I could eat.” · “Haven't had a bite all day.” · “Something to eat, please.” · “My stomach's talking.” · “What's good to eat here?” |
| `thirsty` | Thirsty | “Something to drink, please.” · “I'm parched.” · “Dry throat. Long ride.” · “What have you got to drink?” |
| `freezing` | Cold | “It's freezing out there.” · “Bit cold tonight.” · “Can't feel my feet.” · “Cold one, isn't it?” |
| `sore` | Sore | “Everything aches.” · “I'm sore all over.” · “Something hurts.” · “Rough day. It hurts here.” |
| `bored` | Long ride | “Long ride ahead.” · “Two hours on that bus.” · “Something for the journey?” · “I'll need something for the ride.” |

**What each wants**, what they say when it is wrong, and their thanks.

| Who | Need | Wants | From night | Said when offered the wrong thing | Said when served |
| --- | --- | --- | --- | --- | --- |
| Person | Hungry | Cheese sandwich | 1 | I meant food. Something with bread. | Lovely. Is that cheese? |
| Person | Thirsty | Bottled water | 1 | Just water, if you have any. | Better. Thanks. |
| Person | Cold | Coffee | 1 | Something hot, I meant. | Oh, that's hot. Good. |
| Person | Sore | Painkillers | 1 | For the pain, I meant. | You're a lifesaver. |
| Person | Long ride | Newspaper | 1 | Something to read, I meant. | That'll last me to the ring road. |
| Moth | Hungry | Wool socks | 1 | Is it wool? It has to be wool. | Mm. Merino. |
| Moth | Cold | Candles | 2 | Something with a small flame on it. | I'll only look at one at a time. |
| Moth | Long ride | Light bulb | 1 | Something bright. To look at. | Oh. Oh, that's beautiful. |
| Moth | Thirsty | Fizzy drink | 10 | Something sweet. I've brought a straw. | The straw's built in. |
| Reservoir | Hungry | Fish flakes | 3 | It isn't for me. It's for him. | He says thank you. |
| Reservoir | Thirsty | Bottled water | 3 | Just a top-up. Nothing in it. | Up two centimetres already. |
| Reservoir | Cold | Table salt | 3 | I'm starting to set. What do they put on the roads? | There. Still liquid. |
| Beetroot | Hungry | Plant food | 4 | Something for the roots, please. | Oh, that's going straight to my leaves. |
| Beetroot | Thirsty | Bottled water | 4 | Only water. Poured slowly. | Lovely. Right down to the ends. |
| Beetroot | Cold | Wool socks | 4 | It gets you in the roots. Both of them. | Warm toes. I call them toes. |
| Beetroot | Long ride | Light bulb | 12 | I'd like something to lean towards. | Oh, I can feel myself turning. |
| Pigeons | Hungry | Bird seed | 5 | Is there seed? We like seed. I. I like seed. | We are very happy. I am. Happy. |
| Pigeons | Cold | Newspaper | 5 | Paper is warm. You put it in the coat. | Good. The bottom ones were cold. |
| Pigeons | Long ride | Biscuits | 5 | Something with a lot of crumbs. | Crumbs! For later! For now! |
| Frost | Hungry | Ice lolly | 9 | Something on a stick, that won't drip on me. Or will. | Refreshing. Finally. |
| Frost | Cold | Bag of ice | 6 | I know! Isn't it lovely? Can I take some of it with me? | For the bus. They keep it so warm. |
| Frost | Sore | Frozen peas | 6 | It's the knee. Something small and frozen, to hold on it. | Ahh. Right on the knee. |
| Frost | Thirsty | Milk | 11 | Something I could turn into ice cream. | Give it a minute. There. Vanilla. |
| Statue | Cold | Wool socks | 7 | It is my feet. They have been bare since 1781. | Two hundred years. Nobody thought of socks. |
| Statue | Sore | Superglue | 7 | It has come off again. The arm. I would like it back on. | Hold still, they said. I am very good at that. |
| Statue | Long ride | Bird seed | 7 | I miss having birds on me. It gets quiet. | They will come. They always came. |
| Fossil | Hungry | Hot dog | 7 | Meat. Easy to hold, please. Look at these arms. | Sixty-six million years and they finally put it in bread. |
| Fossil | Thirsty | Milk | 8 | The white stuff. Good for bones. | Strong bones. It's all I've got. |
| Fossil | Sore | Milk | 8 | It's my bones. It's all bones, really. | I can feel it working. I can feel everything. |
| Fossil | Long ride | Newspaper | 7 | I'd like to know what I've missed. Since the start. | Anything about us? No? Fine. |
| Signal | Hungry | Batteries | 8 | Running low. Four of anything round. | And we're back, after that short break. |
| Signal | Sore | Tin foil | 8 | It's the interference. I need something round my head. | Oh, that's clear. I can hear myself. |
| Signal | Long ride | Newspaper | 8 | I've run out of things to say. I need something to read out. | Here is the news. Thank you. |

**What some say first**, on the first wrong try, about the thing itself.

| Who | Offered | Says first, then their hint |
| --- | --- | --- |
| Moth | Cheese sandwich | What would I do with bread? |
| Moth | Coffee | It's brown. It doesn't even glow. |
| Moth | Newspaper | Is there a picture of a lamp in it? |
| Reservoir | Cheese sandwich | It would go soggy. In me. |
| Reservoir | Coffee | You'd see it. I'm see-through. |
| Reservoir | Wool socks | They'd just float. |
| Beetroot | Cheese sandwich | Is there salad in that? Don't tell me. |
| Beetroot | Coffee | Hot. Black. No. |
| Beetroot | Newspaper | You wrap chips in that. And other things. |
| Pigeons | Cheese sandwich | The crusts, maybe. Only the crusts. |
| Pigeons | Wool socks | There are fourteen of us. Feet. Fourteen feet. |
| Pigeons | Coffee | We tried it. We don't talk about it. |
| Frost | Wool socks | I'm boiling as it is. |
| Frost | Painkillers | It's not that sort of knee. |
| Frost | Cheese sandwich | It's room temperature. Awful. |
| Statue | Painkillers | I have no head for tablets. It is solid. |
| Statue | Cheese sandwich | I have never swallowed. |
| Statue | Coffee | It would stain. |
| Fossil | Cheese sandwich | Cheese. We didn't have cheese. |
| Fossil | Bottled water | I've been dry this long. |
| Fossil | Wool socks | Two toes too many. |
| Signal | Cheese sandwich | I don't have a mouth. This is a speaker. |
| Signal | Painkillers | That's for people. Loud people. |
| Signal | Coffee | Near the electrics? Really? |

**When they stay to help.**

| Who | Job | Says |
| --- | --- | --- |
| Person | mops the floor | I'll do the floor. I'm awake anyway. |
| Moth | fills the shelves | I missed it. I was looking at the lamp. Can I tidy the shelves? |
| Reservoir | mops the floor | It left without me. I'll go over the floor. I'm most of the way there. |
| Beetroot | fills the shelves | I don't like the dark bus anyway. Can I put things on shelves? I know about rows. |
| Pigeons | fills the shelves | We could not agree on the bus. We will do shelves. Some of us will do shelves. |
| Frost | mops the floor | I'll wait. I like it by the door. Shall I do the floor? It goes nice and hard. |
| Statue | mops the floor | I did not hurry. I have never hurried. Give me the mop. I will be thorough. |
| Fossil | fills the shelves | Couldn't reach the bell. I'll do your low shelves. Not the top ones. Obviously. |
| Signal | fills the shelves | And that was the last bus. Coming up next: shelves. |

**Going home**: *It's getting light. I'll walk from here.*, *I'll walk.*, *Forget it. I'll walk.* (`sim/night.ts:329`, `:411`, `:855`)

**Odete, before a night.** Each comes a night late in the browser version, but the first and the last (section 29).

| When it is due | Note | Smaller, underneath |
| --- | --- | --- |
| night 1 | You must be nights. Mop's in the corner. Keep the floor clean. Not for me, for you. You'll see. | They pay in coins mostly. Don't ask where they keep them. |
| night 2 | So you looked down. Good. The N12 starts tonight. They like wool, and anything with a small flame on it. | I don't ask. I just order more socks. |
| night 3 | N4 tonight, out past the reservoir. If somebody leaves wet footprints, don't offer them a towel. I did once. It took it personally. | – |
| night 4 | The N7 comes from the allotments. I've ordered pickled onions because people buy them, but keep them well away from the counter. | You'll know why when it starts crying. |
| night 5 | There's a coat that has stood at the stop all week and never got on anything. Tonight it might come in. Count the feet. | – |
| night 6 | N9 comes from the cold stores. Get a freezer in. And turn the coffee machine to face the wall, if you can. It upsets them. | – |
| night 7 | The museum shuts late on a full moon, so there's an N15. One of them hardly moves. The other one will apologise for its arms. | – |
| night 8 | The radio in the back room said my name this morning, and then the weather. I think that's the N20. | It said yours too, but it broke up. |
| night 9 | That's all the routes. You're better at this than I was. When you mop behind the till, do you ever look at yourself? | – |
| night 10 | The regulars are asking for other things now. Don't be hurt. It means they've stopped being polite. | – |
| night 11 | I started on nights. Did I say? I did them for eleven years. Then someone gave me back a pair of glasses and I remembered where I lived. | – |
| night 13 | You've moved things around. It's better. I walked into the counter, but it's better. | – |

**Odete, about what came back.**

| After handing back | Note |
| --- | --- |
| Moth | I saw the scarf on the hook. I put that in the box myself. Eleven winters ago, off the N12. |
| Reservoir | The umbrella was in the box too. Blue handle. You'd drawn a face on it. Somebody had. |
| Beetroot | Those boots. I used to wonder about the feet that went with them. |
| Pigeons | The hat's back, then. I tried to throw it away twice. |
| Frost | Mittens. On a string, through the sleeves. Somebody was looked after once. |
| Statue | I wound that watch every Sunday. It never went. I heard it from the pavement this morning. |
| Fossil | I never knew what happened to the coat. It was the biggest thing in the box. It was nearly the whole of it. |
| Signal | (none) |

**Odete, with seven back.**

> I should just say it. There's a box under the counter. Lost property, off the night buses. Scarf, umbrella, mittens, boots, hat, watch, coat. Nobody ever came for it, and I needed someone for nights. So I hung the apron on it. And you started mopping.

**Odete, with all eight back.** `{name}` is the name on the badge.

> {name}. It suits you. After the last bus tonight there's one more that isn't on the board. It says NOT IN SERVICE and it has one seat left. I'll understand. If you stay, I'll understand that too. Milk's in the fridge.

**Odete, when the till was empty.**

> Till was empty, so I've left you a float. Everybody has a night like that. Mine was a Tuesday.

**Leaving.**

1. You hang up the apron.
2. The seat is warm, as if somebody has been keeping it.
3. Behind you the shop gets smaller, and stays lit.
4. On Monday someone comes to the lost property office and asks for a scarf, an umbrella, some mittens, and a coat.
5. They sign for them with your name.

**Odete, to the next one.**

> You'll be the new nights. The last one went home. There was another box under the counter, so I hung the apron on it. Everything on the hooks is for you, they said you'd want it.
>
> *Keep the floor clean. You'll see.*

**Staying.**

1. The bus waits longer than it has to.
2. Then the doors close, and it goes, with one seat empty.
3. You put the mop in the bucket. You look down.
4. Somebody in an apron looks back up. They have your face. It suits you.
5. The N12 is due in four minutes. They'll be wanting socks.

**Odete, the morning after.**

> You stayed. I came in at six and the floor was shining and there you were in it, waving. I waved back. I've put your name on the rota.

## 29. Where the code and DESIGN.md differ, and faults worth not copying

The code is right. *Looked at* means seen in the running game or in a picture; *by reading* means
nobody has watched it happen.

### What DESIGN.md says, and what the game does

| | DESIGN.md | The code | Source |
| --- | --- | --- | --- |
| D-01 | Night 1: people, then one moth. | Two moths, on the third and the fourth bus. | `sim/data/routes.ts:110`, `:138` |
| D-02 | At the third level a regular drops the disguise for good. | For the rest of that visit; after that they come without the coat 65 % of the time. | `sim/data/routes.ts:159` |
| D-03 | Four in ten customers pick up something they did not come for. | 40 % for **each** place with such goods they pass, two things each at most. | `sim/night.ts:524-546` |
| D-04 | Only beetroots mind a jar in sight. | Statues as well: anybody harmed by sour goods. | `sim/night.ts:558-566` |
| D-05 | After night 6 the reception gets odd. | From night 7, but not on every fifth night (10, 15, 20…). | `audio/sound.ts:205` |
| D-06 | A signal is harmed by wet goods. | By water and fizzy drink. Milk and coffee carry no `wet` tag and are merely wrong. | `sim/data/products.ts:32-60` |
| D-07 | A night takes 5 to 7 minutes. | The tests allow 1.5 to 9. | `tests/campaign.test.ts:43` |
| D-08 | The table of who wants what gives no nights for most of it. | Several come later than their customer: moth's candles night 2, frost's ice lolly 9, fossil's milk 8. | `sim/data/species.ts:67-190` |

And between the game's own words and what it does:

| | Says | Does | Source |
| --- | --- | --- | --- |
| W-01 | Deeper shelves: *Every place holds eight.* | Racks, fridges and freezers eight; crate stands and till shelves six. | `sim/shop.ts:228-236` |
| W-02 | Standing lamp: *Brightens the floor around it.* | No light, neither in the rules nor in the picture. A moth tips €1 more. | `sim/night.ts:914`, `view/fittings.ts:222` |
| W-03 | Power cut: *nothing reflects until it does.* Dead tube: *an unlit floor shows nothing.* | The floor goes on mirroring, only darker; Reservoir, who glows, as bright as ever. The rule's own number is 0. Looked at: `power-cut.jpg`, `tube-out.jpg`. | `sim/night.ts:162`, `view/floor.ts:104-134` |
| W-04 | *The whole street is dark.* | Street lamps and the bus stay lit. Looked at. | `view/street.ts:125` |
| W-05 | Jukebox: *Three records. All of them slow.* | One of the three is Lamp Works, a waltz at 138. | `audio/sound.ts:190-219` |
| W-06 | Signal in the notebook: *Plays your song when you're mopping.* | Nothing of the kind. | `sim/data/species.ts:188` |
| W-07 | Photo booth: *Prints what it sees.* | It takes €3.50. | `sim/night.ts:547` |
| W-08 | *Road salt melts it.* | The article is called *Table salt*. It works. | `game.ts:866`, `sim/data/products.ts:32-60` |

### Faults. Decide each one on purpose

*Suggested* is a suggestion of mine, not a ruling.

| | What happens in the browser version | Suggested |
| --- | --- | --- |
| F-01 | **Odete's notes come a night late.** Night 1's note is shown when a new game starts but not marked as read, so the next day shows it again, and each day the one for the night before: *The N12 starts tonight* is read when the N12 has been. The one for night 13 is on time, there being none for 12. Looked at. `game.ts:271`, `:353` | Fix: mark it when shown. Every note then says what comes tonight. |
| F-02 | **`basics` can be missed for good.** The tip about the notebook, and with it the label *Next bus, please*, come only when the first moth leaves the counter with at least four served. Fewer, and that save never gets either. The key `R` still works. Proven by playing. `coach.ts:85-88`, `game.ts:928` | Fix: teach it at the end of the first night's lesson whatever happened. |
| F-03 | **Some slips never go away.** Those set without a time stay when their moment passes in another way: with the first customer missed, *They want feeding…* hung for 90 s; with the first moth missed, *Same words. Different customer…* for 116 s. Proven by playing. `coach.ts:45-103` | Fix: a slip goes when the one it speaks of is gone. |
| F-04 | **After the badge the clerk wears everything above the floor too**, scarf, hat and coat, for the rest of that night; the same in the staying ending. The next night it is right. Looked at: `badge-night.jpg`, `ending-stayed-2.jpg`. `view/cast.ts:390`, `:400` | For that night: no. In the ending it reads as meant: you are all there. Keep it there. |
| F-05 | A new thing never hops into place: the hop is written and nobody calls it. `view/world.ts:355` | Do it (PLC-12). |
| F-06 | A helper on the floor goes through the motions of mopping with empty hands. Looked at: `helper-mop.jpg`. `view/cast.ts:120` | Give it a mop. |
| F-07 | What a helper puts on a shelf flies out of the **clerk's** hand. `game.ts:744` | From the helper's. |
| F-08 | The orange brackets stay on the floor during the receipt. Looked at: `lights-out.jpg`. `game.ts:297` | Clear them. |
| F-09 | The close-up of the first moth is so near that its bubble goes behind the bus board. Looked at: `night1-first-moth.jpg`. `game.ts:512` | Keep the bubble in the picture. |
| F-10 | Kinds not met yet are outlines, but outlines of what they **are**, by day and in the notebook: a moth's wings, before anybody has looked down. `ui/day.ts:246-255`, `ui/notes.ts:25` | An outline of the coat, or a question mark. The brief says nothing may tell before the floor does. |
| F-11 | The wet pavement mirrors too, so everybody is already themselves in the puddles as they get off. By reading; `view/floor.ts:145-206`. | Not a fault. A gift for the attentive (SEC-05). On night 1 it would spoil the first moth: let the camera, or drier paving that night, take care of it. |
| F-12 | Whoever hands something back gives no thanks for what they were just sold: the words are taken away for the scene. By reading; `sim/night.ts:950`. | Keep. The thing says it. |
| F-13 | *The bus waits longer than it has to.* appears when the bus has gone; it stands 2.6 s instead of 1.2 s. `game.ts:409` | Let the words come while it stands. |
| F-14 | Put back a thing and a place can hold more than it should, up to eight; with nowhere to go it vanishes without a word. By reading; `sim/night.ts:1223`, `:1323`. | Harmless. Same rules, so Replay stays true. |
| F-15 | The slip about the last bus can be wiped away early by the timer of an older one. By reading; `game.ts:848`, `coach.ts:48-51`. | The native coach already guards against it. |
| F-16 | Between doors shut and driving off (1 s) somebody coming out of a scene goes back to the counter and waits there for good, or until served. By reading; `sim/night.ts:864`. | Rare. Same rules. |
| F-17 | Fridge, fish tank, claw machine and photo booth shine through a power cut. Looked at: `power-cut.jpg`. `view/fittings.ts:86` | Out with the rest. Night 8 gets darker, which it needs. |
| F-18 | The street lamp stutters even with *Flickering lamps* off. By reading; `view/street.ts:127`. | Stop it. |
| F-19 | The dark patch behind each reflection has soft straight edges one can see on a patterned floor. Looked at: `floor-tier-1-tile.jpg`. `view/floor.ts:131` | Follow the figure, not a box. |
| F-20 | Reservoir's fish: its tail pokes out through the water. The clerk's leg goes through the apron while walking and mopping. With the badge, the shirt pokes through the coat and the visor through the hat. The umbrella is fixed to the arm: while the clerk holds or carries something it sticks out in front, through the crate. Looked at: `regular-reservoir.jpg`, `clerk.jpg`, `badge-night.jpg`, `keepsakes-busy.jpg`. | New models, checked in motion. |
| F-21 | Straight apostrophes in what people say, curly ones in the interface. | One kind, in the font only; leave the texts as they are. |
| F-22 | Leftovers without effect: event `full`, `hud.shout`, `world.holdDoor`, `street.titleMode`, sounds `step`, `splat`, `squeak`, the person's scene, two of the person's notes. | Do not carry over. |
| F-23 | **The fossil still wears the coat it gave back.** *It was yours, wasn't it.*, and then it comes in it on every third visit, as before. By reading; `view/cast.ts:34`, `sim/data/routes.ts:159`. | After that night always without, or in something else. |
| F-24 | **Doubles.** From night 5 on, three buses in four bring two or more of the same regular (counted with the game's own planner over 87,666 buses). In the browser version each has another face, hair and height, so nobody notices. `sim/data/routes.ts:138-148`, `view/cast.ts:19`. | Not a fault, but it becomes one if a regular gets a single model: see `CHARACTER_ROSTER.md`, section 2. |
| F-25 | How far a waiting moth turns its head from side to side depends on the frame rate: about 0.12 at 30 pictures a second, 0.22 at 60, 0.5 at 144. Worked out from the code; `view/cast.ts:167`. | 0.2 at any speed. |
| F-26 | **The great confession can name a thing nobody has brought yet.** *I should just say it…* comes when any seven are back, but its list (*Scarf, umbrella, mittens, boots, hat, watch, coat*) is right only if the missing one is the badge. The game's own bots played 18 campaigns: the badge was last in 4, and in 4 others the text spoke of a watch or a coat that came on a later night. `game.ts:356`, `sim/data/story.ts:37`. | Say it when those seven are back, whether or not the badge is. |
| F-27 | **The two greatest notes often come on one morning.** In 12 of the same 18 campaigns the seventh and the eighth thing were handed back on the same night, so *I hung the apron on it. And you started mopping.* is followed at once by *It suits you.*, and the last bus comes that very night. `game.ts:355-360`. | Let the last note wait a day after the confession. The last bus waits for that note (`sim/night.ts:252`), so it comes a night later by itself. |

### Added natively, because the owner asks for it

Not in the browser version, so not in the rows above: five save slots, windowed, borderless and full
screen, resolution, graphics and audio settings of its own, changeable keys, leaving the program,
controller pictures, the idle life of shop and street described in `SPEC.md` 16 and 17. Their homes are
`SAVES.md`, `UI_DESIGN_SYSTEM.md`, `NATIVE_MIGRATION.md`, `ANIMATION_LIBRARY.md`.
