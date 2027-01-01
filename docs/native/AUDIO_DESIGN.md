# How Night Shift sounds

The shop is quiet. That is the whole idea, and everything below serves it.

- **Silence is an instrument.** When something is wrong, nothing is added. A machine that was running stops, and only then does one notice that it was on.
- **Dread is a familiar sound that changes or goes missing.** There are no stingers, no hits, no strings.
- **Nobody is given away by ear before the floor shows them.** A voice may hint, as it always did. What goes with somebody's step besides the shoe is not played at all until their reflection is plain (`PLAIN` in `native/audio/air.gd`).
- **Nothing is said twice the same way.** What is heard often has several takes, never the same one twice running, and each comes out a little higher, lower, louder or softer.
- **Everything works without sound.** What is heard is also shown or written. Taps knocks in Morse and the knocks stand on the slip as well.

What is written here was measured and read back by machine. As of 1 January 2027 no person has sat down and listened to all of it. That is still to be done, and it is the one test that counts.

## The desk

| Bus | Runs into | What is on it |
|---|---|---|
| Master | | The last limiter (up 3.9 dB, never over -1.5 dB) and the master slider |
| World | Master | Goes behind a wall (620 Hz, 0.6) while a sheet lies on top of the shop |
| Music, then Radio | World | The slider sits on Music. The little loudspeaker and all ducking sit on Radio |
| Ambience, then Air, Rain, Outside | World | Machines indoors, rain on the road, the rest of the night. Glass and door filter the last two |
| Effects, then Floor, Street | World | What happens in the shop, with the shop's echo, and what happens outdoors |
| Voices | World | Everybody who speaks, and Taps' knuckle |
| Interface | Master | Menus. Never muffled |

Sliders sit on the named buses and nothing else ever touches those, so ducking cannot lose anybody's settings. A slider at a half is a quarter of the pressure, as in the browser version.

**How loud.** Each sound says how loud its loudest tenth of a second should be before any slider (`Loud` in the tables, LUFS). The till bell is at -21, a knuckle on the counter at -27, a thing taken off a shelf around -31, a step at -38, a clock at -45, what is in somebody's step besides the shoe at -46, a neon sign at -51. Against the browser version the whole mix is within 1 to 3 dB in every octave. That was measured on the same night played by both.

**What gives way to what.** While anybody speaks the radio steps back. When the crowd is big, whatever matters least is not started at all, and 26 single sounds is the most there can be at once. Three people can talk at the same time. A fourth cuts off the one who has talked longest.

**Where.** Every sound stands where it is in the picture, and is a little louder the nearer it is to the clerk.

## The radio

A tune is a bank with up to seven recordings of exactly the same length, one for each player, all started together. Nothing is ever cross-faded between two versions: players come in and go out.

| State | What it does |
|---|---|
| A night | One tune a night out of six, in a fixed order, then on through the others |
| `hurry` | A shaker, in the last seconds of a bus with somebody still waiting |
| `warm` | A vibraphone, later a tambourine, while everybody gets what they need |
| `talk` | The radio steps back |
| `dip`, `drag`, `power` | Quiet for a moment, the tape sags, the mains goes |
| After the sixth night | Reception goes wrong: an organ, slow and flat, somebody whistling, a musical box |
| `own` | The clerk's own song, once the floor has shown who is listening |
| Title, day, dawn, ending | Their own pieces, through no loudspeaker or less of one |

The machines follow the same rule. Each cold case has a compressor that cuts in, runs and cuts out in its own time, and `Sound.hold()` stops them all.

## Voices

Nobody says a word. A line is read for its vowels, its stops and its question mark, and each syllable is taken from a bank of a hundred or so in that throat (`native/audio/throats.gd`, `audio/make/voices.py`). Every species has its own. So have the people with a story of their own, and theirs are made out of the ordinary person's (`audio/make/folk.py`), so that they belong to the same shop. They hint, as every species' voice did in the browser version, and say no more than that:

| Who | How they sound |
|---|---|
| Cardigan (`oldman`) | Large, slow and short of breath, with something in the chest |
| Anyone (`biscuit`) | Thin and dry, with a rattle at the edges |
| Ditto (`ditto`) | Says everything twice at the same time, not quite alike |
| Taps (`headland`) | None. Knocks |

**Taps' Morse** is real and in time: a beat is 0.11 s, a dot one, a dash three, one between signs, three between letters, seven between words. A dot is a knuckle. A dash is a knuckle that stays down and drags for three beats, so the two differ in length and in kind. Every knock is planned by the sound's own clock and not by the picture. The test listens to six lines, decodes them back into letters from the sound alone, and finds every knock within about a millisecond of its beat.

## Made by hand

`Sound.making(prep, at)` follows a coffee or a hot dog by itself. The stream climbs as the cup fills, sugar clicks in an empty cup and is swallowed by a full one, and a hot dog thrown away sounds different from a coffee poured out.

## Adding a sound

1. Write a function in one of the scripts in `audio/make` and register it there, with how loud, how often, which bus, when it plays and what it is made of. Outside recordings have to be CC0 and go into `audio/outside/sources.json`.
2. `python audio/build.py <name>` makes it, prints its figures and packs it. `--look picture.png` draws it. Look at the picture: a click at the end or a flat hiss shows there.
3. Play it. What belongs to an event of the rules goes into `native/audio/answers.gd`. What goes on by itself goes into `air.gd`. Anything else is `Sound.play("name", where)`.
4. `python tools/native/gd.py headless res://tests/audio/check.gd` knows every event and every name asked for anywhere, and says what is missing. An event with no sound needs a reason there. `behave.gd` in the same folder plays and measures, silently.
5. `python audio/doc.py` writes the tables below.

Masters are not in git (`audio/out`). Everything needed to make them again is, except the recordings themselves, which `audio/outside/fsd50k.py` gets.

## Every sound

<!-- sounds -->
256 sounds in 805 takes: 194 from recordings alone, 28 from the browser version's code alone, 14 from both, 20 computed. 172 outside recordings, every one CC0: titles, makers and checksums in `audio/outside/sources.json`. The numbers in the table lead to them.

### The till, money and paper

| Name | Plays | Made of | From | Files | Loud |
|---|---|---|---|---|---|
| `buy` | something bought from the catalogue | Till, bell and a rubber stamp. [181257](https://freesound.org/s/181257/) [378272](https://freesound.org/s/378272/) [387992](https://freesound.org/s/387992/) | recordings | 2 × 0.8 s | -22 |
| `card_ok` | the terminal agrees | Two notes through a very small loudspeaker | computed | 0.4 s | -29 |
| `card_tap` | a card touches the terminal | Plastic on plastic: struck modes and a key press. [181257](https://freesound.org/s/181257/) | recordings | 3 × 0.2 s | -31 |
| `coin` | money you did not expect: under the grime, or something bought on the way out | The browser version's two notes, on top of a real coin. [423331](https://freesound.org/s/423331/) [423333](https://freesound.org/s/423333/) [423337](https://freesound.org/s/423337/) | both | 3 × 0.6 s | -24 |
| `coin_counter` | a coin is put down on the counter | Coins dropped on a wooden desk, one take each. [423331](https://freesound.org/s/423331/) [423332](https://freesound.org/s/423332/) [423333](https://freesound.org/s/423333/) [423334](https://freesound.org/s/423334/) [423336](https://freesound.org/s/423336/) [423337](https://freesound.org/s/423337/) [423339](https://freesound.org/s/423339/) [423344](https://freesound.org/s/423344/) | recordings | 8 × 0.8 s | -27 |
| `coin_hand` | somebody finds the change in a pocket | Coins turned over inside cloth. [336572](https://freesound.org/s/336572/) [336575](https://freesound.org/s/336575/) [336577](https://freesound.org/s/336577/) | recordings | 3 × 0.5 s | -34 |
| `coins_in` | coins go into the tray | Coins landing on coins. [349277](https://freesound.org/s/349277/) [400112](https://freesound.org/s/400112/) [400113](https://freesound.org/s/400113/) | recordings | 3 × 0.4 s | -28 |
| `print_line` | one line of the shift receipt | Single lines from the same till printer. [345053](https://freesound.org/s/345053/) [345054](https://freesound.org/s/345054/) | recordings | 6 × 0.1 s | -34 |
| `receipt_print` | a receipt comes out: printing, feed, cut | A real till printer, its lines and its blade put closer together. [345053](https://freesound.org/s/345053/) [345054](https://freesound.org/s/345054/) [345055](https://freesound.org/s/345055/) [345056](https://freesound.org/s/345056/) [345057](https://freesound.org/s/345057/) | recordings | 4 × 1.7 s | -31 |
| `receipt_tear` | the receipt is torn off | Four sheets of paper torn against an edge. [397449](https://freesound.org/s/397449/) [397450](https://freesound.org/s/397450/) [397451](https://freesound.org/s/397451/) [406399](https://freesound.org/s/406399/) | recordings | 4 × 0.5 s | -29 |
| `scan` | the scanner reads a barcode | A square tone through a coin-sized loudspeaker in a plastic case | computed | 0.3 s | -28 |
| `sell` | something sold back | Three coins, each lower than the last. [423332](https://freesound.org/s/423332/) [423333](https://freesound.org/s/423333/) [423336](https://freesound.org/s/423336/) [423337](https://freesound.org/s/423337/) [423339](https://freesound.org/s/423339/) | recordings | 2 × 0.7 s | -24 |
| `till` | a sale: key, latch and drawer in one | Calculator key, then the same drawers cut short. [181257](https://freesound.org/s/181257/) [378272](https://freesound.org/s/378272/) [387992](https://freesound.org/s/387992/) [403542](https://freesound.org/s/403542/) | recordings | 3 × 0.5 s | -24 |
| `till_bell` | with every sale; climbs as the streak grows | A brass bell worked out from its modes, on the notes of the browser version | computed | 2 × 1.0 s | -21 |
| `till_key` | a key of the till goes down | Single presses on an old desk calculator, recorded close. [181257](https://freesound.org/s/181257/) | recordings | 8 × 0.2 s | -30 |
| `till_open` | the drawer springs open | Three real cash drawers opening, the noise behind them taken out, coins shivering in the tray. [181257](https://freesound.org/s/181257/) [336572](https://freesound.org/s/336572/) [336575](https://freesound.org/s/336575/) [336577](https://freesound.org/s/336577/) [378272](https://freesound.org/s/378272/) [387992](https://freesound.org/s/387992/) [403542](https://freesound.org/s/403542/) | recordings | 3 × 0.7 s | -22 |
| `till_shut` | the drawer goes home | Three real cash drawers closing. [32903](https://freesound.org/s/32903/) [336572](https://freesound.org/s/336572/) [336575](https://freesound.org/s/336575/) [336577](https://freesound.org/s/336577/) [378269](https://freesound.org/s/378269/) [403542](https://freesound.org/s/403542/) | recordings | 3 × 0.5 s | -24 |

### Goods in the hand

| Name | Plays | Made of | From | Files | Loud |
|---|---|---|---|---|---|
| `give_bottle` | something in bottle packaging changes hands | Water in thin plastic: handling recorded, weight from struck modes. [235625](https://freesound.org/s/235625/) [390171](https://freesound.org/s/390171/) [390175](https://freesound.org/s/390175/) [391500](https://freesound.org/s/391500/) [406275](https://freesound.org/s/406275/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.5 s | -32 |
| `give_box` | something in box packaging changes hands | A small card box: handling recorded, weight from struck modes. [334214](https://freesound.org/s/334214/) [364734](https://freesound.org/s/364734/) [398894](https://freesound.org/s/398894/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.3 s | -32 |
| `give_can` | something in can packaging changes hands | A full aluminium can: handling recorded, weight from struck modes. [235625](https://freesound.org/s/235625/) [398981](https://freesound.org/s/398981/) [398984](https://freesound.org/s/398984/) [405646](https://freesound.org/s/405646/) [406275](https://freesound.org/s/406275/) [406277](https://freesound.org/s/406277/) [406278](https://freesound.org/s/406278/) | recordings | 3 × 0.4 s | -32 |
| `give_cup` | something in cup packaging changes hands | A full paper cup: handling recorded, weight from struck modes. [235625](https://freesound.org/s/235625/) [272022](https://freesound.org/s/272022/) [332112](https://freesound.org/s/332112/) [422649](https://freesound.org/s/422649/) [429508](https://freesound.org/s/429508/) [429509](https://freesound.org/s/429509/) | recordings | 3 × 0.4 s | -32 |
| `give_foil` | something in foil packaging changes hands | A roll of foil in its box: handling recorded, weight from struck modes. [337520](https://freesound.org/s/337520/) [337521](https://freesound.org/s/337521/) [337523](https://freesound.org/s/337523/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.3 s | -32 |
| `give_ice` | something in ice packaging changes hands | Ice cubes in a bag: handling recorded, weight from struck modes. [389548](https://freesound.org/s/389548/) [389667](https://freesound.org/s/389667/) [406248](https://freesound.org/s/406248/) [406250](https://freesound.org/s/406250/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.4 s | -32 |
| `give_jar` | something in jar packaging changes hands | Onions in glass, metal lid: handling recorded, weight from struck modes. [32912](https://freesound.org/s/32912/) [235625](https://freesound.org/s/235625/) [272022](https://freesound.org/s/272022/) [353105](https://freesound.org/s/353105/) [416285](https://freesound.org/s/416285/) [419471](https://freesound.org/s/419471/) | recordings | 3 × 0.4 s | -32 |
| `give_packet` | something in packet packaging changes hands | A crisp packet: handling recorded, weight from struck modes. [388572](https://freesound.org/s/388572/) [391128](https://freesound.org/s/391128/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.3 s | -32 |
| `give_paper` | something in paper packaging changes hands | A folded newspaper: handling recorded, weight from struck modes. [332112](https://freesound.org/s/332112/) [422649](https://freesound.org/s/422649/) [429508](https://freesound.org/s/429508/) [429509](https://freesound.org/s/429509/) | recordings | 3 × 0.4 s | -32 |
| `give_peas` | something in peas packaging changes hands | Frozen peas in a bag: handling recorded, weight from struck modes. [389548](https://freesound.org/s/389548/) [389667](https://freesound.org/s/389667/) [406248](https://freesound.org/s/406248/) [406250](https://freesound.org/s/406250/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.4 s | -32 |
| `give_pills` | something in pills packaging changes hands | A box with tablets in it: handling recorded, weight from struck modes. [236294](https://freesound.org/s/236294/) [334214](https://freesound.org/s/334214/) [364734](https://freesound.org/s/364734/) [394784](https://freesound.org/s/394784/) [398894](https://freesound.org/s/398894/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.3 s | -32 |
| `give_salt` | something in salt packaging changes hands | A card drum of salt: handling recorded, weight from struck modes. [235561](https://freesound.org/s/235561/) [334214](https://freesound.org/s/334214/) [364734](https://freesound.org/s/364734/) [398894](https://freesound.org/s/398894/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.3 s | -32 |
| `give_seeds` | something in seeds packaging changes hands | Seed shifting in a bag: handling recorded, weight from struck modes. [235561](https://freesound.org/s/235561/) [389548](https://freesound.org/s/389548/) [389667](https://freesound.org/s/389667/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.6 s | -32 |
| `give_small` | something in small packaging changes hands | Something light on a card: handling recorded, weight from struck modes. [334214](https://freesound.org/s/334214/) [391500](https://freesound.org/s/391500/) [406271](https://freesound.org/s/406271/) [406272](https://freesound.org/s/406272/) [406278](https://freesound.org/s/406278/) | recordings | 3 × 0.3 s | -32 |
| `give_soft` | something in soft packaging changes hands | Wool in a paper band: handling recorded, weight from struck modes. [332112](https://freesound.org/s/332112/) [422649](https://freesound.org/s/422649/) [429508](https://freesound.org/s/429508/) [429509](https://freesound.org/s/429509/) | recordings | 3 × 0.4 s | -32 |
| `give_wrap` | something in wrap packaging changes hands | A wedge of thin moulded plastic: handling recorded, weight from struck modes. [390171](https://freesound.org/s/390171/) [390175](https://freesound.org/s/390175/) [391128](https://freesound.org/s/391128/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.3 s | -32 |
| `pick_bottle` | something in bottle packaging is taken | Water in thin plastic: handling recorded, weight from struck modes. [235625](https://freesound.org/s/235625/) [390171](https://freesound.org/s/390171/) [390175](https://freesound.org/s/390175/) [391500](https://freesound.org/s/391500/) [406273](https://freesound.org/s/406273/) [406275](https://freesound.org/s/406275/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.5 s | -31 |
| `pick_box` | something in box packaging is taken | A small card box: handling recorded, weight from struck modes. [334214](https://freesound.org/s/334214/) [364734](https://freesound.org/s/364734/) [398894](https://freesound.org/s/398894/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.2 s | -31 |
| `pick_can` | something in can packaging is taken | A full aluminium can: handling recorded, weight from struck modes. [235625](https://freesound.org/s/235625/) [398981](https://freesound.org/s/398981/) [398984](https://freesound.org/s/398984/) [405646](https://freesound.org/s/405646/) [406275](https://freesound.org/s/406275/) [406277](https://freesound.org/s/406277/) [406278](https://freesound.org/s/406278/) | recordings | 3 × 0.4 s | -31 |
| `pick_cup` | something in cup packaging is taken | A full paper cup: handling recorded, weight from struck modes. [235625](https://freesound.org/s/235625/) [272022](https://freesound.org/s/272022/) [332112](https://freesound.org/s/332112/) [422649](https://freesound.org/s/422649/) [429508](https://freesound.org/s/429508/) [429509](https://freesound.org/s/429509/) | recordings | 3 × 0.4 s | -31 |
| `pick_foil` | something in foil packaging is taken | A roll of foil in its box: handling recorded, weight from struck modes. [337520](https://freesound.org/s/337520/) [337521](https://freesound.org/s/337521/) [337523](https://freesound.org/s/337523/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.2 s | -31 |
| `pick_ice` | something in ice packaging is taken | Ice cubes in a bag: handling recorded, weight from struck modes. [389548](https://freesound.org/s/389548/) [389667](https://freesound.org/s/389667/) [406248](https://freesound.org/s/406248/) [406250](https://freesound.org/s/406250/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.4 s | -31 |
| `pick_jar` | something in jar packaging is taken | Onions in glass, metal lid: handling recorded, weight from struck modes. [32912](https://freesound.org/s/32912/) [235625](https://freesound.org/s/235625/) [272022](https://freesound.org/s/272022/) [353105](https://freesound.org/s/353105/) [416285](https://freesound.org/s/416285/) [419471](https://freesound.org/s/419471/) | recordings | 3 × 0.4 s | -31 |
| `pick_packet` | something in packet packaging is taken | A crisp packet: handling recorded, weight from struck modes. [388572](https://freesound.org/s/388572/) [391128](https://freesound.org/s/391128/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.2 s | -31 |
| `pick_paper` | something in paper packaging is taken | A folded newspaper: handling recorded, weight from struck modes. [332112](https://freesound.org/s/332112/) [422649](https://freesound.org/s/422649/) [429508](https://freesound.org/s/429508/) [429509](https://freesound.org/s/429509/) | recordings | 3 × 0.3 s | -31 |
| `pick_peas` | something in peas packaging is taken | Frozen peas in a bag: handling recorded, weight from struck modes. [389548](https://freesound.org/s/389548/) [389667](https://freesound.org/s/389667/) [406248](https://freesound.org/s/406248/) [406250](https://freesound.org/s/406250/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.2 s | -31 |
| `pick_pills` | something in pills packaging is taken | A box with tablets in it: handling recorded, weight from struck modes. [236294](https://freesound.org/s/236294/) [334214](https://freesound.org/s/334214/) [364734](https://freesound.org/s/364734/) [394784](https://freesound.org/s/394784/) [398894](https://freesound.org/s/398894/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.2 s | -31 |
| `pick_salt` | something in salt packaging is taken | A card drum of salt: handling recorded, weight from struck modes. [235561](https://freesound.org/s/235561/) [334214](https://freesound.org/s/334214/) [364734](https://freesound.org/s/364734/) [398894](https://freesound.org/s/398894/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.3 s | -31 |
| `pick_seeds` | something in seeds packaging is taken | Seed shifting in a bag: handling recorded, weight from struck modes. [235561](https://freesound.org/s/235561/) [389548](https://freesound.org/s/389548/) [389667](https://freesound.org/s/389667/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.6 s | -31 |
| `pick_small` | something in small packaging is taken | Something light on a card: handling recorded, weight from struck modes. [334214](https://freesound.org/s/334214/) [391500](https://freesound.org/s/391500/) [406271](https://freesound.org/s/406271/) [406277](https://freesound.org/s/406277/) [406278](https://freesound.org/s/406278/) | recordings | 3 × 0.1 s | -31 |
| `pick_soft` | something in soft packaging is taken | Wool in a paper band: handling recorded, weight from struck modes. [332112](https://freesound.org/s/332112/) [422649](https://freesound.org/s/422649/) [429508](https://freesound.org/s/429508/) [429509](https://freesound.org/s/429509/) | recordings | 3 × 0.3 s | -31 |
| `pick_wrap` | something in wrap packaging is taken | A wedge of thin moulded plastic: handling recorded, weight from struck modes. [390171](https://freesound.org/s/390171/) [390175](https://freesound.org/s/390175/) [391128](https://freesound.org/s/391128/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.2 s | -31 |
| `put_bottle` | something in bottle packaging is put down | Water in thin plastic: handling recorded, weight from struck modes. [235625](https://freesound.org/s/235625/) [390171](https://freesound.org/s/390171/) [390175](https://freesound.org/s/390175/) [391500](https://freesound.org/s/391500/) [406271](https://freesound.org/s/406271/) [406272](https://freesound.org/s/406272/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.5 s | -30 |
| `put_box` | something in box packaging is put down | A small card box: handling recorded, weight from struck modes. [334214](https://freesound.org/s/334214/) [364734](https://freesound.org/s/364734/) [398894](https://freesound.org/s/398894/) [406278](https://freesound.org/s/406278/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.3 s | -30 |
| `put_can` | something in can packaging is put down | A full aluminium can: handling recorded, weight from struck modes. [235625](https://freesound.org/s/235625/) [398981](https://freesound.org/s/398981/) [398984](https://freesound.org/s/398984/) [405646](https://freesound.org/s/405646/) [406275](https://freesound.org/s/406275/) [406277](https://freesound.org/s/406277/) [406278](https://freesound.org/s/406278/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.4 s | -30 |
| `put_cup` | something in cup packaging is put down | A full paper cup: handling recorded, weight from struck modes. [235625](https://freesound.org/s/235625/) [272022](https://freesound.org/s/272022/) [332112](https://freesound.org/s/332112/) [422649](https://freesound.org/s/422649/) [429508](https://freesound.org/s/429508/) [429509](https://freesound.org/s/429509/) | recordings | 3 × 0.4 s | -30 |
| `put_foil` | something in foil packaging is put down | A roll of foil in its box: handling recorded, weight from struck modes. [337520](https://freesound.org/s/337520/) [337521](https://freesound.org/s/337521/) [337523](https://freesound.org/s/337523/) [406278](https://freesound.org/s/406278/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.3 s | -30 |
| `put_ice` | something in ice packaging is put down | Ice cubes in a bag: handling recorded, weight from struck modes. [389548](https://freesound.org/s/389548/) [389667](https://freesound.org/s/389667/) [406248](https://freesound.org/s/406248/) [406250](https://freesound.org/s/406250/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.4 s | -30 |
| `put_jar` | something in jar packaging is put down | Onions in glass, metal lid: handling recorded, weight from struck modes. [32912](https://freesound.org/s/32912/) [235625](https://freesound.org/s/235625/) [272022](https://freesound.org/s/272022/) [353105](https://freesound.org/s/353105/) [416285](https://freesound.org/s/416285/) [419471](https://freesound.org/s/419471/) | recordings | 3 × 0.4 s | -30 |
| `put_packet` | something in packet packaging is put down | A crisp packet: handling recorded, weight from struck modes. [388572](https://freesound.org/s/388572/) [391128](https://freesound.org/s/391128/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.3 s | -30 |
| `put_paper` | something in paper packaging is put down | A folded newspaper: handling recorded, weight from struck modes. [332112](https://freesound.org/s/332112/) [422649](https://freesound.org/s/422649/) [429508](https://freesound.org/s/429508/) [429509](https://freesound.org/s/429509/) | recordings | 3 × 0.3 s | -30 |
| `put_peas` | something in peas packaging is put down | Frozen peas in a bag: handling recorded, weight from struck modes. [389548](https://freesound.org/s/389548/) [389667](https://freesound.org/s/389667/) [406248](https://freesound.org/s/406248/) [406250](https://freesound.org/s/406250/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.3 s | -30 |
| `put_pills` | something in pills packaging is put down | A box with tablets in it: handling recorded, weight from struck modes. [236294](https://freesound.org/s/236294/) [334214](https://freesound.org/s/334214/) [364734](https://freesound.org/s/364734/) [394784](https://freesound.org/s/394784/) [398894](https://freesound.org/s/398894/) [406278](https://freesound.org/s/406278/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.3 s | -30 |
| `put_salt` | something in salt packaging is put down | A card drum of salt: handling recorded, weight from struck modes. [235561](https://freesound.org/s/235561/) [334214](https://freesound.org/s/334214/) [364734](https://freesound.org/s/364734/) [398894](https://freesound.org/s/398894/) [406278](https://freesound.org/s/406278/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.3 s | -30 |
| `put_seeds` | something in seeds packaging is put down | Seed shifting in a bag: handling recorded, weight from struck modes. [235561](https://freesound.org/s/235561/) [389548](https://freesound.org/s/389548/) [389667](https://freesound.org/s/389667/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.6 s | -30 |
| `put_small` | something in small packaging is put down | Something light on a card: handling recorded, weight from struck modes. [334214](https://freesound.org/s/334214/) [391500](https://freesound.org/s/391500/) [406271](https://freesound.org/s/406271/) [406272](https://freesound.org/s/406272/) [406273](https://freesound.org/s/406273/) [406275](https://freesound.org/s/406275/) [406276](https://freesound.org/s/406276/) | recordings | 3 × 0.3 s | -30 |
| `put_soft` | something in soft packaging is put down | Wool in a paper band: handling recorded, weight from struck modes. [332112](https://freesound.org/s/332112/) [422649](https://freesound.org/s/422649/) [429508](https://freesound.org/s/429508/) [429509](https://freesound.org/s/429509/) | recordings | 3 × 0.4 s | -30 |
| `put_wrap` | something in wrap packaging is put down | A wedge of thin moulded plastic: handling recorded, weight from struck modes. [390171](https://freesound.org/s/390171/) [390175](https://freesound.org/s/390175/) [391128](https://freesound.org/s/391128/) [406278](https://freesound.org/s/406278/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.3 s | -30 |

### Made by hand

| Name | Plays | Made of | From | Files | Loud |
|---|---|---|---|---|---|
| `prep_bag` | a tea bag is hung in the cup | A paper tag on a thread, and a bag landing in a cup. [332112](https://freesound.org/s/332112/) | recordings | 3 × 0.3 s | -37 |
| `prep_bin` | a hot dog that went wrong goes into the bin | Paper crumpled, and something soft at the bottom of a bin. [332112](https://freesound.org/s/332112/) [390171](https://freesound.org/s/390171/) [390175](https://freesound.org/s/390175/) | recordings | 2 × 0.7 s | -34 |
| `prep_bun` | a bun is laid open on its paper | Greaseproof paper, and something soft landing on it. [332112](https://freesound.org/s/332112/) [390171](https://freesound.org/s/390171/) [390175](https://freesound.org/s/390175/) [391500](https://freesound.org/s/391500/) [429508](https://freesound.org/s/429508/) | recordings | 3 × 0.4 s | -34 |
| `prep_clear` | it is tipped away to start again | A cup emptied through a grille and dropped into the bin. [390171](https://freesound.org/s/390171/) [390175](https://freesound.org/s/390175/) [391500](https://freesound.org/s/391500/) | recordings | 3 × 1.1 s | -32 |
| `prep_crisps` | crisps go into a sandwich | A handful of thin dry plates landing on each other. [390171](https://freesound.org/s/390171/) [390175](https://freesound.org/s/390175/) [391500](https://freesound.org/s/391500/) | recordings | 3 × 0.4 s | -35 |
| `prep_cup` | a paper cup comes off the stack and is stood under the tap | Paper sliding out of paper, a hollow cup on steel bars. [332112](https://freesound.org/s/332112/) | recordings | 4 × 0.5 s | -31 |
| `prep_cut` | the crusts come off a sandwich, one side after the other | A bread knife through four edges, and the board under it | computed | 3 × 0.7 s | -35 |
| `prep_drop` | sugar goes into the coffee | One bubble closing over a small thing, and what it threw up coming down. [389693](https://freesound.org/s/389693/) [433887](https://freesound.org/s/433887/) | recordings | 5 × 0.2 s | -34 |
| `prep_drop_dry` | sugar goes into a cup with nothing in it | A lump of sugar on paper, twice | computed | 3 × 0.2 s | -36 |
| `prep_glug` | something goes in out of a can or a bottle that was not meant for it | A metal can tipped: two gulps of air going in | computed | 3 × 0.6 s | -33 |
| `prep_let_go` | the sauce bottle is let go and takes its breath | Air going back into a soft bottle | computed | 3 × 0.2 s | -38 |
| `prep_lid` | the lid is pressed on, all the way round | Thin plastic snapping over a rim, a hollow cup under it. [390171](https://freesound.org/s/390171/) [390175](https://freesound.org/s/390175/) [391500](https://freesound.org/s/391500/) | recordings | 4 × 0.4 s | -32 |
| `prep_onions` | a spoon of fried onions goes on | Small dry crumbs | computed | 3 × 0.5 s | -37 |
| `prep_pinch` | salt goes in, for those who ask | A pinch of salt, recorded. [235561](https://freesound.org/s/235561/) | recordings | 3 × 0.3 s | -38 |
| `prep_pour` | while a tap is open. It climbs as the cup fills | Coffee poured into a cup, recorded, with the cup's own air and some hundreds of bubbles worked out under it. [432775](https://freesound.org/s/432775/) | recordings | 4.0 s (goes round) | -37 |
| `prep_sausage` | the tongs take one off the rollers | Steel tongs, a little hot fat, and a sausage finding its bun. [332112](https://freesound.org/s/332112/) [417995](https://freesound.org/s/417995/) [429508](https://freesound.org/s/429508/) | recordings | 3 × 0.6 s | -33 |
| `prep_spill` | it has run over the edge | Liquid over a rim, down the outside and into the tray, and the hot plate having its say. [153290](https://freesound.org/s/153290/) [269009](https://freesound.org/s/269009/) | recordings | 3 × 1.3 s | -29 |
| `prep_squeeze` | while sauce comes out of the bottle | A wet thread with air in it, out of a soft bottle | computed | 2.4 s (goes round) | -41 |
| `prep_stop` | the tap shuts, and lets go of its last drops | A small valve, then two or three drops, recorded, with the note of the cup. [389693](https://freesound.org/s/389693/) [433887](https://freesound.org/s/433887/) | recordings | 4 × 0.6 s | -35 |
| `prep_take` | the full cup is lifted off the machine | A cup leaving steel bars, and what is in it catching up. [235625](https://freesound.org/s/235625/) [332112](https://freesound.org/s/332112/) | recordings | 3 × 0.4 s | -33 |
| `prep_wrap` | the paper is folded over a hot dog | Greaseproof paper, folded twice and pressed. [332112](https://freesound.org/s/332112/) [390171](https://freesound.org/s/390171/) [390175](https://freesound.org/s/390175/) [391500](https://freesound.org/s/391500/) [429508](https://freesound.org/s/429508/) | recordings | 3 × 0.6 s | -33 |

### Machines and fittings

| Name | Plays | Made of | From | Files | Loud |
|---|---|---|---|---|---|
| `box_open` | behind the curtain: a new box is opened | Parcel tape coming off in one pull, then the flaps. [334214](https://freesound.org/s/334214/) [364734](https://freesound.org/s/364734/) [405586](https://freesound.org/s/405586/) | recordings | 3 × 0.7 s | -30 |
| `cardboard` | cardboard is handled | Card, handled. [334214](https://freesound.org/s/334214/) [364734](https://freesound.org/s/364734/) | recordings | 4 × 0.3 s | -32 |
| `cat_purr` | near the shop cat | A cat, recorded. [401825](https://freesound.org/s/401825/) | recordings | 12.4 s (goes round) | -47 |
| `claw` | somebody has a go on the claw machine | A small motor up and down, and the claw letting go. [78967](https://freesound.org/s/78967/) [406271](https://freesound.org/s/406271/) [406272](https://freesound.org/s/406272/) [422649](https://freesound.org/s/422649/) | recordings | 2 × 2.1 s | -34 |
| `coffee_brew` | while a cup is being made | Three coffee makers bubbling away, recorded. [244797](https://freesound.org/s/244797/) | recordings | 12.0 s (goes round) | -41 |
| `coffee_pour` | the last of it running into the cup | Coffee poured into a cup, and the machine letting off a little steam. [153290](https://freesound.org/s/153290/) [432775](https://freesound.org/s/432775/) | recordings | 2 × 1.9 s | -33 |
| `coffee_start` | the coffee machine is set going | A switch and a small pump taking hold. [249931](https://freesound.org/s/249931/) [333450](https://freesound.org/s/333450/) | recordings | 1.0 s | -31 |
| `crate_fold` | the crate is empty and folds up | Four thin plastic sides going down one on the other. [188204](https://freesound.org/s/188204/) | recordings | 3 × 0.5 s | -29 |
| `crate_lift` | the clerk picks up the crate | Fingers under a box, its weight coming off the floor, and what is in it. [188204](https://freesound.org/s/188204/) [215472](https://freesound.org/s/215472/) [215473](https://freesound.org/s/215473/) [398981](https://freesound.org/s/398981/) [398984](https://freesound.org/s/398984/) [405646](https://freesound.org/s/405646/) [405647](https://freesound.org/s/405647/) [406271](https://freesound.org/s/406271/) [406277](https://freesound.org/s/406277/) [406278](https://freesound.org/s/406278/) [416285](https://freesound.org/s/416285/) [416288](https://freesound.org/s/416288/) [419471](https://freesound.org/s/419471/) | recordings | 3 × 0.5 s | -24 |
| `crate_set` | the crate is put down | Heavy boxes landing, and everything inside landing after them. [215472](https://freesound.org/s/215472/) [215473](https://freesound.org/s/215473/) [398981](https://freesound.org/s/398981/) [398984](https://freesound.org/s/398984/) [405646](https://freesound.org/s/405646/) [405647](https://freesound.org/s/405647/) [406271](https://freesound.org/s/406271/) [406277](https://freesound.org/s/406277/) [406278](https://freesound.org/s/406278/) [416285](https://freesound.org/s/416285/) [416288](https://freesound.org/s/416288/) [419471](https://freesound.org/s/419471/) | recordings | 3 × 0.5 s | -20 |
| `curtain` | somebody goes through the curtain of the stockroom | Seven heavy plastic strips, parted, and each finding its neighbour again | computed | 5 × 1.0 s | -33 |
| `drying_fan` | near the drying fan | A desk fan, recorded. [330265](https://freesound.org/s/330265/) | recordings | 12.0 s (goes round) | -43 |
| `freezer_open` | the lid of the chest freezer slides back | A sliding glass door, quicker, and its stop. [378866](https://freesound.org/s/378866/) [422649](https://freesound.org/s/422649/) | recordings | 2 × 0.8 s | -29 |
| `freezer_run` | while a chest freezer is on | An old freezer, recorded from inside it. [200978](https://freesound.org/s/200978/) | recordings | 12.0 s (goes round) | -41 |
| `freezer_shut` | and back again | A sliding glass door, quicker, and a soft meeting of rubber. [378866](https://freesound.org/s/378866/) [426363](https://freesound.org/s/426363/) | recordings | 2 × 1.3 s | -28 |
| `fridge_open` | a glass fridge is opened | Fridge doors recorded, the rubber seal letting go, bottles shivering. [265024](https://freesound.org/s/265024/) [344364](https://freesound.org/s/344364/) [416285](https://freesound.org/s/416285/) [416288](https://freesound.org/s/416288/) [419471](https://freesound.org/s/419471/) [427089](https://freesound.org/s/427089/) | recordings | 3 × 0.8 s | -27 |
| `fridge_run` | while a fridge is cooling | Two old fridges recorded: one for the hum, one for the air. [413566](https://freesound.org/s/413566/) [433998](https://freesound.org/s/433998/) | recordings | 12.0 s (goes round) | -38.5 |
| `fridge_shut` | the fridge swings shut by itself | Fridge doors recorded, the seal, bottles settling. [11582](https://freesound.org/s/11582/) [416285](https://freesound.org/s/416285/) [416288](https://freesound.org/s/416288/) [419471](https://freesound.org/s/419471/) [426363](https://freesound.org/s/426363/) [427089](https://freesound.org/s/427089/) | recordings | 3 × 0.6 s | -25 |
| `fridge_start` | the compressor cuts in | A relay, then the same motor brought up to speed, shuddering. [413566](https://freesound.org/s/413566/) [416285](https://freesound.org/s/416285/) [416288](https://freesound.org/s/416288/) [419471](https://freesound.org/s/419471/) [433998](https://freesound.org/s/433998/) | recordings | 2 × 3.0 s | -38 |
| `fridge_stop` | the compressor cuts out, and the shop is quieter than you thought | The same motor running down, knocking on its springs. [413566](https://freesound.org/s/413566/) [416285](https://freesound.org/s/416285/) [416288](https://freesound.org/s/416288/) [419471](https://freesound.org/s/419471/) [433998](https://freesound.org/s/433998/) | recordings | 2 × 1.7 s | -37 |
| `grill_sizzle` | while there are hot dogs on the grill | Food frying, recorded. [417995](https://freesound.org/s/417995/) | recordings | 12.0 s (goes round) | -45 |
| `gumball` | somebody turns the handle of the gumball machine | A ratchet, then a ball finding its way down and hitting the flap. [181257](https://freesound.org/s/181257/) [406271](https://freesound.org/s/406271/) [406272](https://freesound.org/s/406272/) [406273](https://freesound.org/s/406273/) [406275](https://freesound.org/s/406275/) [406276](https://freesound.org/s/406276/) [406277](https://freesound.org/s/406277/) [406278](https://freesound.org/s/406278/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 1.2 s | -32 |
| `lift` | a fitting is picked up | Feet of a chair leaving the floor, and things on it shifting. [78967](https://freesound.org/s/78967/) [188204](https://freesound.org/s/188204/) [215472](https://freesound.org/s/215472/) [215473](https://freesound.org/s/215473/) [215476](https://freesound.org/s/215476/) | recordings | 3 × 0.5 s | -28 |
| `nudge` | a fitting is moved by one place | Furniture feet on a floor. [188204](https://freesound.org/s/188204/) [422649](https://freesound.org/s/422649/) | recordings | 5 × 0.3 s | -34 |
| `paint` | a new colour goes on | A brush on canvas and bristles on a wall, there and back. [209657](https://freesound.org/s/209657/) [409608](https://freesound.org/s/409608/) | recordings | 3 × 0.4 s | -34 |
| `photo_flash` | the photo booth takes a picture | A camera shutter, a flash going off, and its whine as it fills again. [403069](https://freesound.org/s/403069/) | recordings | 1.7 s | -30 |
| `place` | a fitting is put down | Something heavy meeting the floor, one side and then the other. [78967](https://freesound.org/s/78967/) [215472](https://freesound.org/s/215472/) [215473](https://freesound.org/s/215473/) [215476](https://freesound.org/s/215476/) [416285](https://freesound.org/s/416285/) [416288](https://freesound.org/s/416288/) [419471](https://freesound.org/s/419471/) | recordings | 3 × 0.6 s | -18 |
| `record_change` | the jukebox fetches the next record | A small motor, a record dropping, the needle finding the edge. [272022](https://freesound.org/s/272022/) [422649](https://freesound.org/s/422649/) | recordings | 2 × 2.1 s | -36 |
| `restock` | a shelf is filled from the crate | Tins, boxes and jars set down on wire, one after another. [32912](https://freesound.org/s/32912/) [78967](https://freesound.org/s/78967/) [272022](https://freesound.org/s/272022/) [353105](https://freesound.org/s/353105/) [398981](https://freesound.org/s/398981/) [398984](https://freesound.org/s/398984/) [405646](https://freesound.org/s/405646/) [405647](https://freesound.org/s/405647/) [406271](https://freesound.org/s/406271/) [406272](https://freesound.org/s/406272/) [406275](https://freesound.org/s/406275/) [406277](https://freesound.org/s/406277/) [406278](https://freesound.org/s/406278/) [416285](https://freesound.org/s/416285/) [416288](https://freesound.org/s/416288/) [419471](https://freesound.org/s/419471/) [422649](https://freesound.org/s/422649/) | recordings | 5 × 0.5 s | -26 |
| `shelf_wire` | a wire rack is touched | A wire basket, knocked. [78967](https://freesound.org/s/78967/) | recordings | 4 × 0.2 s | -34 |
| `tank_bubbles` | next to the fish tank | Bubbles in water, and its little pump. [420869](https://freesound.org/s/420869/) | recordings | 14.0 s (goes round) | -46 |
| `turn` | a fitting is turned round | Furniture feet on a floor, walked round. [188204](https://freesound.org/s/188204/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.5 s | -31 |

### The floor and feet

| Name | Plays | Made of | From | Files | Loud |
|---|---|---|---|---|---|
| `bucket` | the bucket is put down or knocked | Water sloshing in a bucket, and its foot on the floor. [215472](https://freesound.org/s/215472/) [215473](https://freesound.org/s/215473/) [215476](https://freesound.org/s/215476/) [388014](https://freesound.org/s/388014/) [406275](https://freesound.org/s/406275/) [406276](https://freesound.org/s/406276/) [406277](https://freesound.org/s/406277/) | recordings | 3 × 0.8 s | -31 |
| `buffer_run` | while the floor buffer is on | A small motor recorded, over its brush. [433874](https://freesound.org/s/433874/) | recordings | 8.0 s (goes round) | -34 |
| `buffer_start` | the floor buffer is switched on | The same motor coming up to speed. [249931](https://freesound.org/s/249931/) [433874](https://freesound.org/s/433874/) | recordings | 1.6 s | -34 |
| `buffer_stop` | the floor buffer is switched off | The same motor running down. [249931](https://freesound.org/s/249931/) [433874](https://freesound.org/s/433874/) | recordings | 2.4 s | -34 |
| `fall` | something is knocked off a shelf | Something light hitting the floor, turning over and lying still. [208689](https://freesound.org/s/208689/) [398984](https://freesound.org/s/398984/) [405647](https://freesound.org/s/405647/) [406271](https://freesound.org/s/406271/) [406272](https://freesound.org/s/406272/) [406273](https://freesound.org/s/406273/) [406275](https://freesound.org/s/406275/) [406276](https://freesound.org/s/406276/) [406277](https://freesound.org/s/406277/) [406278](https://freesound.org/s/406278/) [416285](https://freesound.org/s/416285/) [416288](https://freesound.org/s/416288/) [422649](https://freesound.org/s/422649/) | recordings | 4 × 0.6 s | -24 |
| `mop_down` | the mop lands on the floor | A wet slap and the knock of the handle. [79390](https://freesound.org/s/79390/) [269009](https://freesound.org/s/269009/) [406271](https://freesound.org/s/406271/) [406277](https://freesound.org/s/406277/) [406278](https://freesound.org/s/406278/) | recordings | 3 × 0.3 s | -32 |
| `mop_dry` | the mop is moving over a dry floor | Hundreds of small wipes: heavy cloth rubbed on itself. [208689](https://freesound.org/s/208689/) | recordings | 8.0 s (goes round) | -35 |
| `mop_squeak` | now and then while mopping | Wet rubber catching on a smooth surface. [128316](https://freesound.org/s/128316/) [128326](https://freesound.org/s/128326/) [128331](https://freesound.org/s/128331/) | recordings | 5 × 0.2 s | -41 |
| `mop_wet` | the mop is moving over a wet floor | Hundreds of small wipes: a sponge squeezed, water in a sink and a bucket. [50755](https://freesound.org/s/50755/) [79390](https://freesound.org/s/79390/) [388014](https://freesound.org/s/388014/) | recordings | 8.0 s (goes round) | -33 |
| `mop_wring` | the mop is wrung out | A sponge squeezed out over a sink. [79390](https://freesound.org/s/79390/) [388507](https://freesound.org/s/388507/) | recordings | 2 × 2.9 s | -34 |
| `salt` | salt goes down on the ice | Salt poured, and ice giving way under it. [235561](https://freesound.org/s/235561/) [344553](https://freesound.org/s/344553/) [405632](https://freesound.org/s/405632/) [405633](https://freesound.org/s/405633/) | recordings | 3 × 1.1 s | -28 |
| `slip` | somebody loses their footing | A rubber sole letting go, a coat, and very quietly the browser version's whistle. [128316](https://freesound.org/s/128316/) [128326](https://freesound.org/s/128326/) [128331](https://freesound.org/s/128331/) [208689](https://freesound.org/s/208689/) | both | 3 × 1.0 s | -28 |
| `splash` | water hits the floor | Small splashes recorded. [269009](https://freesound.org/s/269009/) [388014](https://freesound.org/s/388014/) [391948](https://freesound.org/s/391948/) | recordings | 4 × 0.4 s | -31 |
| `splat` | a wet foot comes down | Small splashes, darkened. [388014](https://freesound.org/s/388014/) [391948](https://freesound.org/s/391948/) | recordings | 6 × 0.1 s | -39 |
| `step_ice` | under a step, when that bit of floor is frozen | Ice, trodden on. [405632](https://freesound.org/s/405632/) [405633](https://freesound.org/s/405633/) [405634](https://freesound.org/s/405634/) | recordings | 5 × 0.2 s | -37 |
| `step_lino` | a shoe on old lino | Light shoes on linoleum, single steps. [272548](https://freesound.org/s/272548/) [272549](https://freesound.org/s/272549/) | recordings | 12 × 0.2 s | -38 |
| `step_street` | a shoe on the pavement outside | Shoes on paving, with rain under them. [273109](https://freesound.org/s/273109/) [273110](https://freesound.org/s/273110/) [404472](https://freesound.org/s/404472/) | recordings | 10 × 0.2 s | -40 |
| `step_tile` | a shoe on tile, terrazzo or marble | Shoes on hard tiles, single steps, and the same steps brighter. [50725](https://freesound.org/s/50725/) [272548](https://freesound.org/s/272548/) | recordings | 12 × 0.2 s | -38 |
| `step_wet` | under a step, when that bit of floor is wet | Steps on a wet road, and water let go of by a sole. [50755](https://freesound.org/s/50755/) [391948](https://freesound.org/s/391948/) [404472](https://freesound.org/s/404472/) | recordings | 8 × 0.2 s | -41 |
| `tread_beetroot` | a step by one of the beetroot kind | The browser version's own step, eight of them | browser code | 8 × 0.1 s | -35.2 |
| `tread_fossil` | a step by one of the fossil kind | The browser version's own step, eight of them | browser code | 8 × 0.2 s | -22.8 |
| `tread_frost` | a step by one of the frost kind | The browser version's own step, eight of them | browser code | 8 × 0.1 s | -38.1 |
| `tread_moth` | a step by one of the moth kind | The browser version's own step, eight of them | browser code | 8 × 0.1 s | -40.3 |
| `tread_person` | a step by an ordinary person | The browser version's own step, eight of them | browser code | 8 × 0.1 s | -37.1 |
| `tread_pigeons` | a step by one of the pigeons kind | The browser version's own step, eight of them | browser code | 8 × 0.1 s | -37 |
| `tread_reservoir` | a step by one of the reservoir kind | The browser version's own step, eight of them | browser code | 8 × 0.1 s | -39.1 |
| `tread_signal` | a step by one of the signal kind | The browser version's own step, eight of them | browser code | 8 × 0.1 s | -44.6 |
| `tread_statue` | a step by one of the statue kind | The browser version's own step, eight of them | browser code | 8 × 0.1 s | -26.8 |

### Doors, lights and power

| Name | Plays | Made of | From | Files | Loud |
|---|---|---|---|---|---|
| `chime` | somebody comes off the bus, and the shop is told | The browser version's two notes, unchanged | browser code | 2.6 s | -26 |
| `door_open` | the doors slide apart | A sliding glass door and a lift's door motor, both quicker than recorded. [257908](https://freesound.org/s/257908/) [378866](https://freesound.org/s/378866/) [406277](https://freesound.org/s/406277/) [406278](https://freesound.org/s/406278/) [422649](https://freesound.org/s/422649/) | recordings | 2 × 1.3 s | -32 |
| `door_shut` | the doors slide together | The same, and the rubber edges meeting. [215472](https://freesound.org/s/215472/) [215473](https://freesound.org/s/215473/) [257908](https://freesound.org/s/257908/) [378866](https://freesound.org/s/378866/) | recordings | 2 × 1.4 s | -32 |
| `power_off` | the mains goes, and every machine in the shop runs down together | A breaker, then a building's ventilation being switched off, faster. [262510](https://freesound.org/s/262510/) [395881](https://freesound.org/s/395881/) [433998](https://freesound.org/s/433998/) | recordings | 4.2 s | -19 |
| `power_on` | the mains comes back | The breaker again, and every machine finding its note. [262510](https://freesound.org/s/262510/) [433998](https://freesound.org/s/433998/) | recordings | 2.9 s | -22 |
| `punch_clock` | the card goes in and the shift begins: the card, the lever, the hammer, and one stroke of the bell | Card in a slot, a ratchet, heavy iron coming down, a spring, and a bell lower than the till's. [215472](https://freesound.org/s/215472/) [215473](https://freesound.org/s/215473/) [334214](https://freesound.org/s/334214/) [422649](https://freesound.org/s/422649/) | recordings | 2 × 1.9 s | -22 |
| `shutter_down` | the shop is shut for the day | The same slats running out by their own weight, the bar at the bottom meeting the floor, and the curtain shaking after it. [78967](https://freesound.org/s/78967/) [104364](https://freesound.org/s/104364/) [215472](https://freesound.org/s/215472/) [215476](https://freesound.org/s/215476/) | recordings | 1.4 s | -22 |
| `shutter_up` | the shop is opened up for the night | Sheet metal struck slat by slat, a drum turning, and the browser version's own shutter underneath. [78967](https://freesound.org/s/78967/) [104364](https://freesound.org/s/104364/) [215473](https://freesound.org/s/215473/) | both | 1.9 s | -22 |
| `switch` | a switch on the wall or on a machine | A light switch. [249931](https://freesound.org/s/249931/) | recordings | 2 × 0.2 s | -30 |
| `tube_flicker` | a lamp cannot make up its mind | The same glass and the same hum, broken into pieces | computed | 5 × 0.6 s | -38 |
| `tube_hum` | under every lit strip light | Mains hum worked out note by note, with an old fridge's electrics behind it. [434344](https://freesound.org/s/434344/) | recordings | 9.0 s (goes round) | -43 |
| `tube_off` | a strip light goes out | A relay, and the glass cooling. [249931](https://freesound.org/s/249931/) | recordings | 3 × 0.6 s | -31 |
| `tube_on` | a strip light catches | Glass ticking two or three times, then the ballast taking up its note | computed | 3 × 1.4 s | -31 |
| `unlock` | the shop is open: the bolt of the front door is drawn | A steel bolt in two turns, and the glass it holds. [188204](https://freesound.org/s/188204/) | recordings | 2 × 0.9 s | -30 |

### The bus and the road

| Name | Plays | Made of | From | Files | Loud |
|---|---|---|---|---|---|
| `bus_honk` | the driver will not wait much longer | A horn recorded, taken down to the size of a bus, twice. [371833](https://freesound.org/s/371833/) | recordings | 1.6 s | -23 |
| `bus_idle` | while a bus stands at the stop | A bus standing with its engine running, recorded. [54909](https://freesound.org/s/54909/) [107273](https://freesound.org/s/107273/) | recordings | 9.0 s (goes round) | -22 |
| `bus_in` | a bus turns in and slows down. It stops 3.4 seconds later | A bus engine slowing, wet tyres, and brakes with a note in them. [54909](https://freesound.org/s/54909/) [396489](https://freesound.org/s/396489/) | recordings | 4.2 s | -22 |
| `bus_out` | the bus pulls away | The same engine taking the weight, changing up once, and going off in the wet. [54909](https://freesound.org/s/54909/) [396489](https://freesound.org/s/396489/) | recordings | 5.4 s | -22 |
| `bus_shut` | the doors of the bus close | The same doors going the other way, and the brakes coming off. [133050](https://freesound.org/s/133050/) [215472](https://freesound.org/s/215472/) [263116](https://freesound.org/s/263116/) [379368](https://freesound.org/s/379368/) [379372](https://freesound.org/s/379372/) [393663](https://freesound.org/s/393663/) | recordings | 2 × 1.3 s | -24 |
| `bus_stop` | the bus has stopped: brakes, then doors | Air brakes and a bus's doors, recorded; the little bell is the browser version's. [215472](https://freesound.org/s/215472/) [263116](https://freesound.org/s/263116/) [379368](https://freesound.org/s/379368/) [379372](https://freesound.org/s/379372/) [393663](https://freesound.org/s/393663/) | recordings | 2 × 2.3 s | -20 |
| `bus_wipers` | on a standing bus while it rains | Windscreen wipers, recorded. [349188](https://freesound.org/s/349188/) | recordings | 8.8 s (goes round) | -41 |
| `car_pass` | a car goes by in the rain, every so often | Cars passing, recorded, with wet tyres laid over them. [344573](https://freesound.org/s/344573/) [387991](https://freesound.org/s/387991/) [396489](https://freesound.org/s/396489/) | recordings | 5 × 6.4 s | -41 |
| `van_door` | the side of the van slides open | A steel door on a rail, and its stop. [215472](https://freesound.org/s/215472/) [215473](https://freesound.org/s/215473/) [378866](https://freesound.org/s/378866/) | recordings | 2 × 1.4 s | -31 |
| `van_in` | the supplier's van draws up outside, five seconds before the boxes are in | A diesel engine, smaller, slowing in the wet; brakes; the engine shaken off. [54909](https://freesound.org/s/54909/) [396489](https://freesound.org/s/396489/) [406271](https://freesound.org/s/406271/) [406272](https://freesound.org/s/406272/) [406273](https://freesound.org/s/406273/) [406275](https://freesound.org/s/406275/) [406276](https://freesound.org/s/406276/) | recordings | 2 × 4.6 s | -31 |
| `van_out` | and drives off | The same engine, started and sent away. [54909](https://freesound.org/s/54909/) [396489](https://freesound.org/s/396489/) | recordings | 2 × 5.0 s | -32 |

### Weather, street and building

| Name | Plays | Made of | From | Files | Loud |
|---|---|---|---|---|---|
| `announcement` | every few minutes, from the far end of the terminus | The browser version's own voices reading out nothing, through tin loudspeakers that do not agree about the time | browser code | 4 × 9.0 s | -47 |
| `ceiling_fan` | always: the ceiling fan, turning slowly | A desk fan recorded, chopped into slow blades, with a bearing that is not quite round. [330265](https://freesound.org/s/330265/) | recordings | 12.8 s (goes round) | -44 |
| `clock_tick` | the wall clock, every other second | A wall clock, recorded in a silent room. [210571](https://freesound.org/s/210571/) | recordings | 5 × 0.2 s | -45 |
| `clock_tock` | the wall clock, the seconds between | The same clock, the other half of its swing. [210571](https://freesound.org/s/210571/) | recordings | 5 × 0.2 s | -47 |
| `dawn_birds` | when it starts to get light | The browser version's own birds, with real ones further off. [427085](https://freesound.org/s/427085/) | both | 23.0 s (goes round) | -43 |
| `drip` | off the awning and the gutter, when the door is open or the clerk is outside | Dripping taps and pipes, single drops. [386440](https://freesound.org/s/386440/) [388507](https://freesound.org/s/388507/) [389693](https://freesound.org/s/389693/) [433887](https://freesound.org/s/433887/) | recordings | 10 × 0.2 s | -49 |
| `flip_leaf` | the flip clock, if it hangs there: a leaf for every minute of the night, and no ticking | A small sheet of plastic falling on the next | computed | 7 × 0.1 s | -46 |
| `gust` | now and then, when the door opens on a bad night | The same wind, once. [422864](https://freesound.org/s/422864/) | recordings | 3 × 5.8 s | -41 |
| `loft_bird` | the pigeon loft clock, on the hour. They take turns | A little wooden door, two breaths through a wooden pipe, the door again | computed | 3 × 1.3 s | -42 |
| `neon_buzz` | close to a neon sign in the window | Mains hum worked out note by note, thinner than a tube's, and never quite steady | computed | 8.0 s (goes round) | -51 |
| `pipe_tick` | for a while after the heating changes its mind | A tin tapped, slowed until it is a pipe, with the pipe's own ring added. [398981](https://freesound.org/s/398981/) [398984](https://freesound.org/s/398984/) [405646](https://freesound.org/s/405646/) [405647](https://freesound.org/s/405647/) | recordings | 6 × 0.3 s | -48 |
| `radio_hello` | the small radio on the counter, seldom, and only to whoever stands at it. It gets one station | Two syllables of the browser version's ordinary voice, with the dial on either side of them, out of a loudspeaker the size of a coin | computed | 4 × 1.5 s | -43 |
| `rain_glass` | always: drops on the shop window, from inside | Rain against a window pane, recorded indoors. [202636](https://freesound.org/s/202636/) [402549](https://freesound.org/s/402549/) | recordings | 22.0 s (goes round) | -42 |
| `rain_gutter` | always: the gutter at the corner of the shop | A gutter in the rain, from outside and through the metal. [394792](https://freesound.org/s/394792/) [432468](https://freesound.org/s/432468/) | recordings | 18.0 s (goes round) | -45 |
| `rain_roof` | always: rain on the flat roof overhead | Rain on a tin roof, recorded from under it, with felt laid over the tin and the low drumming a wide flat roof adds. [415236](https://freesound.org/s/415236/) | recordings | 20.0 s (goes round) | -37 |
| `rain_street` | always: rain on the road outside. The game takes the top off it when the door is shut | Rain on concrete and rain on wet ground, recorded. [392980](https://freesound.org/s/392980/) [398737](https://freesound.org/s/398737/) [398738](https://freesound.org/s/398738/) | recordings | 24.0 s (goes round) | -18.7 |
| `settle` | every so often, when it is quiet: the building getting comfortable | A floorboard, a radiator and a door, slowed down and heard through a wall. [104370](https://freesound.org/s/104370/) [164494](https://freesound.org/s/164494/) [398746](https://freesound.org/s/398746/) | recordings | 7 × 1.2 s | -46 |
| `thunder` | seldom, and never near | Distant thunder, recorded. [434352](https://freesound.org/s/434352/) | recordings | 2 × 8.5 s | -38 |
| `town` | when it starts to get light: a town getting up | City streets at a distance, recorded. [235541](https://freesound.org/s/235541/) [344573](https://freesound.org/s/344573/) | recordings | 24.0 s (goes round) | -38 |
| `traffic` | always: the ring road, a long way off | A motorway in the distance, recorded. [235541](https://freesound.org/s/235541/) [337635](https://freesound.org/s/337635/) | recordings | 26.0 s (goes round) | -46 |
| `vent` | always: air through the grille over the door | Ventilation in a basement, recorded. [362431](https://freesound.org/s/362431/) | recordings | 20.0 s (goes round) | -47 |
| `wind` | always: wind across the forecourt | Noise with a slow gust drawn through it, over a letterbox in the wind. [361414](https://freesound.org/s/361414/) | recordings | 27.5 s (goes round) | -43 |

### People standing about

| Name | Plays | Made of | From | Files | Loud |
|---|---|---|---|---|---|
| `cloth` | somebody moves in their coat | A winter coat, handled. [208689](https://freesound.org/s/208689/) | recordings | 8 × 0.5 s | -43 |
| `knock` | Taps, a dot: one knuckle on the counter | A knock on wood, recorded, on a counter worked out from how it rings. [406271](https://freesound.org/s/406271/) [406272](https://freesound.org/s/406272/) [406273](https://freesound.org/s/406273/) [406275](https://freesound.org/s/406275/) [406276](https://freesound.org/s/406276/) [406277](https://freesound.org/s/406277/) | recordings | 6 × 0.2 s | -27 |
| `knock_long` | Taps, a dash: the knuckle set down and drawn over the wood, three times as long | The same knock, and wood drawn over wood. [188204](https://freesound.org/s/188204/) [406273](https://freesound.org/s/406273/) [406275](https://freesound.org/s/406275/) [406276](https://freesound.org/s/406276/) [406277](https://freesound.org/s/406277/) [406278](https://freesound.org/s/406278/) | recordings | 5 × 0.5 s | -27 |
| `pocket` | somebody goes through their pockets | Keys and change inside cloth. [208689](https://freesound.org/s/208689/) [336572](https://freesound.org/s/336572/) [336575](https://freesound.org/s/336575/) [336577](https://freesound.org/s/336577/) [405698](https://freesound.org/s/405698/) | recordings | 4 × 0.5 s | -42 |
| `sip` | somebody starts on their coffee without waiting | A cup lifted and put down. [272022](https://freesound.org/s/272022/) | recordings | 2 × 0.7 s | -42 |
| `sniff` | somebody has come in out of the rain | A sniff, recorded. [412854](https://freesound.org/s/412854/) | recordings | 2 × 0.5 s | -43 |
| `throat` | somebody would like to be served | A throat being cleared, recorded. [432095](https://freesound.org/s/432095/) | recordings | 2 × 0.5 s | -42 |
| `under_beetroot` | a beetroot waits, and the floor is clean enough to show it | Grit and dry leaves, turned over slowly. [422743](https://freesound.org/s/422743/) [422747](https://freesound.org/s/422747/) [429508](https://freesound.org/s/429508/) | recordings | 4 × 0.8 s | -46 |
| `under_biscuit` | Anyone waits, and the floor is clean enough to show them | The corner of a sheet of paper in the wind. [382654](https://freesound.org/s/382654/) | recordings | 3 × 1.4 s | -46 |
| `under_ditto` | Ditto waits, and the floor is clean enough to show them | A coat, handled: first backwards, then the right way round. [208689](https://freesound.org/s/208689/) | recordings | 3 × 1.1 s | -46 |
| `under_fossil` | a fossil waits, and the floor is clean enough to show it | Small bones slowed until they are big ones. [215472](https://freesound.org/s/215472/) [215473](https://freesound.org/s/215473/) [249811](https://freesound.org/s/249811/) | recordings | 4 × 1.4 s | -46 |
| `under_frost` | a frost waits, and the floor is clean enough to show it | Ice, trodden on a long way off. [405632](https://freesound.org/s/405632/) [405633](https://freesound.org/s/405633/) [405634](https://freesound.org/s/405634/) | recordings | 4 × 1.7 s | -46 |
| `under_headland` | Taps waits, and the floor is clean enough to show where they stand | One wave on a great many stones | computed | 3 × 3.0 s | -46 |
| `under_moth` | a moth waits, and the floor is clean enough to show it | A pigeon's wings, much faster and much smaller. [129355](https://freesound.org/s/129355/) | recordings | 4 × 0.4 s | -46 |
| `under_oldman` | Cardigan waits, and the floor is clean enough to show what he was | A bus that will not turn over, a long way down. [54909](https://freesound.org/s/54909/) | recordings | 3 × 2.6 s | -46 |
| `under_pigeons` | pigeons wait, and the floor is clean enough to show them | Doves in a coop, from the other side of a coat. [271038](https://freesound.org/s/271038/) | recordings | 4 × 1.7 s | -46 |
| `under_reservoir` | a reservoir waits, and the floor is clean enough to show it | Water moving in a closed vessel, slowed. [411761](https://freesound.org/s/411761/) | recordings | 5 × 1.6 s | -46 |
| `under_signal` | a signal waits, and the floor is clean enough to show it | Tape hiss, and a few seconds of one of the shop's own tunes coming in from somewhere else | browser code | 4 × 2.6 s | -46 |
| `under_statue` | a statue waits, and the floor is clean enough to show it | Marble moved a very little: grit, and a tick as it cools. [390858](https://freesound.org/s/390858/) | recordings | 4 × 1.3 s | -46 |

### What the game tells you

| Name | Plays | Made of | From | Files | Loud |
|---|---|---|---|---|---|
| `dawn` | the sky starts to change | The browser version's own, unchanged | browser code | 4.7 s | -23 |
| `harm` | somebody has been given the one thing they must not have | A tray dropped into sawdust: a dull weight and glass that does not break, over the browser version's own chord, quieter. [215472](https://freesound.org/s/215472/) [215473](https://freesound.org/s/215473/) [416285](https://freesound.org/s/416285/) [416288](https://freesound.org/s/416288/) [419471](https://freesound.org/s/419471/) | both | 2 × 1.0 s | -21 |
| `help` | somebody who missed the bus starts lending a hand | The browser version's own, unchanged | browser code | 1.3 s | -20 |
| `incident_beetroot` | a beetroot wails | The browser version's own | browser code | 2 × 1.5 s | -22 |
| `incident_fossil` | a fossil remembers how to stamp | The browser version's own roar, with real weight and loose bone under the two steps. [215472](https://freesound.org/s/215472/) [215473](https://freesound.org/s/215473/) [249811](https://freesound.org/s/249811/) [416285](https://freesound.org/s/416285/) [416288](https://freesound.org/s/416288/) [419471](https://freesound.org/s/419471/) | both | 2 × 3.0 s | -22 |
| `incident_frost` | the floor freezes | Ice cracking, spreading outwards; the browser version's glints over it. [405632](https://freesound.org/s/405632/) [405633](https://freesound.org/s/405633/) [405634](https://freesound.org/s/405634/) | both | 2 × 3.2 s | -24 |
| `incident_moth` | a moth goes for the light | Wings recorded, many at once, and glass; the browser version's flutter among them. [129355](https://freesound.org/s/129355/) [138029](https://freesound.org/s/138029/) [153277](https://freesound.org/s/153277/) [414671](https://freesound.org/s/414671/) [416285](https://freesound.org/s/416285/) [416288](https://freesound.org/s/416288/) | both | 2 × 2.4 s | -22 |
| `incident_person` | an ordinary person is upset: they tut | The browser version's own, and a coat. [208689](https://freesound.org/s/208689/) | both | 2 × 1.0 s | -31 |
| `incident_pigeons` | the coat turns out to be mostly pigeons | Pigeons taking off, recorded in a square and in a bar; the browser version's among them. [129355](https://freesound.org/s/129355/) [138029](https://freesound.org/s/138029/) [153277](https://freesound.org/s/153277/) [271038](https://freesound.org/s/271038/) [414671](https://freesound.org/s/414671/) | both | 2 × 2.4 s | -22 |
| `incident_reservoir` | a reservoir lets go of it all | A bucket emptied on a hard floor, and what bubbles up after; the browser version's drops among them. [215472](https://freesound.org/s/215472/) [215473](https://freesound.org/s/215473/) [411761](https://freesound.org/s/411761/) [417752](https://freesound.org/s/417752/) | both | 2 × 3.2 s | -20 |
| `incident_signal` | a signal gets into everything electrical | The browser version's own, and every strip light in the shop answering | browser code | 2 × 2.4 s | -24 |
| `incident_statue` | a statue sits down on something | Marble dragged over marble, slowed, and a great weight arriving; the browser version's under it. [215472](https://freesound.org/s/215472/) [215473](https://freesound.org/s/215473/) [390858](https://freesound.org/s/390858/) [416285](https://freesound.org/s/416285/) [416288](https://freesound.org/s/416288/) [419471](https://freesound.org/s/419471/) | both | 2 × 2.6 s | -22 |
| `keepsake` | somebody leaves you something to remember them by | The browser version's own, unchanged | browser code | 4.0 s | -17 |
| `learned` | you work out what a kind of customer needs, and write it down | A pencil on paper, then the browser version's two notes. [428338](https://freesound.org/s/428338/) | both | 1.8 s | -22 |
| `no` | that cannot be done: empty shelf, full hands, no money | The browser version's own, unchanged | browser code | 0.4 s | -24 |
| `perfect` | a perfect sale; one rung higher for each in a row | The browser version's own, one file for each of its thirteen rungs | browser code | 13 × 1.4 s | -21 |
| `ready` | the coffee or the hot dog is done | The browser version's own, unchanged | browser code | 1.1 s | -23 |
| `refuse` | somebody turns down what they were offered | The browser version's own, unchanged | browser code | 0.5 s | -26 |
| `reveal` | you see what somebody really is for the first time | The browser version's own: a held breath, and the floor answering | browser code | 3.6 s | -16 |
| `start` | a shift begins | The browser version's own, unchanged | browser code | 2.2 s | -15 |
| `strand` | the bus goes without them | The browser version's own, unchanged | browser code | 2.6 s | -25 |
| `streak` | every fifth perfect sale in a row | The browser version's own, unchanged | browser code | 1.6 s | -18 |
| `streak_lost` | a run of perfect sales ends | The browser version's own, unchanged | browser code | 0.6 s | -28 |
| `tick` | each of the last five seconds before the bus leaves | The browser version's own, unchanged | browser code | 0.2 s | -36 |
| `trust` | a kind of customer trusts you a little more | The browser version's own, unchanged | browser code | 2.2 s | -19 |

### Tickets, paper and buttons

| Name | Plays | Made of | From | Files | Loud |
|---|---|---|---|---|---|
| `computer_key` | a key of the old computer | Keys on rubber over a hollow case, worked out | computed | 8 × 0.1 s | -35 |
| `computer_off` | and off | The switch back, and the picture falling in on itself. [249931](https://freesound.org/s/249931/) | recordings | 2 × 0.5 s | -35 |
| `computer_on` | the old computer is switched on | A rocker switch, the glass pulling itself together, a disk that looks for something, one beep. [249931](https://freesound.org/s/249931/) | recordings | 2 × 0.9 s | -33 |
| `computer_page` | another page on the old computer | A long key, and the disk fetching it | computed | 4 × 0.3 s | -35 |
| `computer_send` | the order goes off down the telephone | The big key, then two machines agreeing on a tone | computed | 2 × 1.4 s | -32 |
| `ui_back` | one step back | The same keys, lower, coming up. [181257](https://freesound.org/s/181257/) | recordings | 4 × 0.2 s | -34 |
| `ui_clock_in` | the time card goes into the clock | Card into a slot, a small motor, and a hammer coming down. [215472](https://freesound.org/s/215472/) [334214](https://freesound.org/s/334214/) [406271](https://freesound.org/s/406271/) | recordings | 1.1 s | -28 |
| `ui_move` | the choice moves | The top of a calculator key, not pressed all the way. [181257](https://freesound.org/s/181257/) | recordings | 6 × 0.0 s | -39 |
| `ui_no` | the machine says no | The browser version's two low notes, out of the back of a till. [181257](https://freesound.org/s/181257/) | both | 0.2 s | -26 |
| `ui_off` | a setting is switched off | The same switch, the other way. [249931](https://freesound.org/s/249931/) | recordings | 2 × 0.1 s | -35 |
| `ui_on` | a setting is switched on | A light switch. [249931](https://freesound.org/s/249931/) | recordings | 2 × 0.1 s | -34 |
| `ui_open` | a panel or a paper comes up | A line of till roll, and the paper lifted. [345054](https://freesound.org/s/345054/) [382654](https://freesound.org/s/382654/) | recordings | 3 × 0.3 s | -31 |
| `ui_page` | a page of the notebook turns | Pages turned. [332112](https://freesound.org/s/332112/) [382654](https://freesound.org/s/382654/) | recordings | 5 × 0.4 s | -31 |
| `ui_pencil` | something is written in the notebook | A pencil on paper. [428338](https://freesound.org/s/428338/) | recordings | 5 × 0.2 s | -36 |
| `ui_press` | something is chosen | A calculator key, all the way down. [181257](https://freesound.org/s/181257/) | recordings | 6 × 0.1 s | -32 |
| `ui_shut` | it goes away again | Paper laid down. [332112](https://freesound.org/s/332112/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.2 s | -33 |
| `ui_slider` | a slider passes a notch | The click of a calculator key letting go. [181257](https://freesound.org/s/181257/) | recordings | 5 × 0.0 s | -42 |
| `ui_stamp` | something is settled | A rubber stamp: wood, rubber, paper. [332112](https://freesound.org/s/332112/) [382654](https://freesound.org/s/382654/) [406271](https://freesound.org/s/406271/) [406277](https://freesound.org/s/406277/) [406278](https://freesound.org/s/406278/) [422649](https://freesound.org/s/422649/) | recordings | 3 × 0.3 s | -27 |
| `ui_tab` | another page of the same thing | An index card flicked past. [181257](https://freesound.org/s/181257/) [332112](https://freesound.org/s/332112/) [382654](https://freesound.org/s/382654/) | recordings | 4 × 0.1 s | -33 |
<!-- /sounds -->
