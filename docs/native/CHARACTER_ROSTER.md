# Character roster

Everybody who walks about in the shop, as the browser version has them: the clerk, the strangers it
makes up, and the eight regulars with their coats on. What the regulars are under the coat is in
[SUPERNATURAL_IDENTITIES.md](SUPERNATURAL_IDENTITIES.md). Every line they speak is in section 28 of
[FEATURE_PARITY.md](FEATURE_PARITY.md); what each event shows is in [EVENT_MAP.md](EVENT_MAP.md).

**In a hurry?** Read [section 2](#2-how-they-are-seen), the table of [what only a regular
wears](#what-only-a-regular-wears), then your character, then
[section 9](#9-things-to-decide-before-modelling).

## 1. How to read this

- References are to `src/`: `view/cast.ts:22` is line 22 of `src/view/cast.ts`. A bare `:36` after
  one means the same file.
- Lengths are in floor tiles, about a metre. Times in seconds. Angles in radians: 0.1 is about 6°.
- *Left* and *right* are the person's own. Models face `+z` and their left is `+x`.
- Heights of parts are for somebody of size 1, who is 1.6 tall. Everything grows with the person.
- *A fifth darker* means every colour channel times 0.8. *A tenth lighter* means a tenth of the way
  to white (`view/textures.ts:56`).
- Pictures are in [baseline/](baseline/README.md). Each `sheet-` picture has the coat in the top row
  and the true form in the bottom row, from the front, three-quarter, side and back.
- *Always* lists what every visit has in common. That is the character. *Changes* is rolled anew at
  every visit.

The browser models are simple on purpose and are not the target. What has to survive is under
*Always*, *What gives it away*, the pace, the prints, the sound and the words.

## 2. How they are seen

**At the counter you see their left side.** Customers stand at x 2.55 and turn 45° towards the
counter (heading −0.78, `sim/night.ts:389`). The camera stands 28° east of south, so it looks at
their left side, turned about 17° towards us. The head is in profile (0.25 to their right) until the
clerk is on the staff side within 1.4 of them along the counter. Then the head turns to follow the
clerk, at most 0.9 right and 0.2 left (`sim/night.ts:390-392`). So left arm, left ear, the edge of the
face and the shape of the back are what the player looks at for most of the game, and the reflection
shows the same side of the true form. All eight, exactly as the player sees them:
[moth](baseline/regular-moth.jpg), [reservoir](baseline/regular-reservoir.jpg),
[beetroot](baseline/regular-beetroot.jpg), [pigeons](baseline/regular-pigeons.jpg),
[frost](baseline/regular-frost.jpg), [statue](baseline/regular-statue.jpg),
[fossil](baseline/regular-fossil.jpg), [signal](baseline/regular-signal.jpg).

**Coming in** they walk from the door towards the camera, three-quarter from the front, left side
nearer. **Going out** you see their backs. **On the bench** they face whichever way the bench was
turned.

**On screen** a person is about 100 pixels tall and the face about 16 wide (`TEAM_BRIEF.md`).

**One regular is not one person.** The game calls the eight *regulars* and the clerk has one nickname
for each, but every passenger gets a new disguise: skin, hair, glasses, height and most colours are
rolled again (`sim/data/routes.ts:158`, `view/cast.ts:19`). And they come in numbers. Counted with the
game's own planner over 87,666 buses:

| Nights | Buses with two or more of the same regular | three or more | four or more | Strangers among all passengers |
| --- | --- | --- | --- | --- |
| 2 to 4 | 54 % | 18 % | – | 41 % |
| 5 to 8 | 73 % | 30 % | 5 % | 19 % |
| 9 to 14 | 74 % | 37 % | 10 % | 22 % |
| 15 to 30 | 85 % | 62 % | 32 % | 23 % |

If a regular gets one fixed model, most buses will bring identical twins to the counter. Keep the
garments under *Always* and vary what is under *Changes*.

### What only a regular wears

No stranger can have any of these. They are how a player learns to guess before looking down, so they
must read at 100 pixels, from the left and from behind.

| Regular | Only they have | Source |
| --- | --- | --- |
| Moth | a fur ruff as wide as the shoulders, and shaggy cloth | `view/people.ts:239`, `:219` |
| Reservoir | nothing worn: a stranger can have a raincoat and a hood too. Only they drip | `view/cast.ts:170` |
| Beetroot | a cardigan, very wide and short, pink skin, a leaf on the hat | `view/cast.ts:26`, `:72` |
| Pigeons | blue-grey hair, a head that thrusts, a feather | `view/cast.ts:28`, `:176` |
| Frost | T-shirt and shorts, skin and hair nearly white | `view/cast.ts:30` |
| Statue | grey skin, a bald head the colour of the coat, one arm held out | `view/cast.ts:32`, `:195` |
| Fossil | a wide-brimmed hat, a hump at the small of the back | `view/cast.ts:34` |
| Signal | headphones | `view/cast.ts:36` |

## 3. The body they all share

Clerk, strangers and all eight disguises are one figure (`view/people.ts:282-339`).

| Part | Size 1 |
| --- | --- |
| Hips | 0.70 high, legs 0.095 to each side |
| Shoulders | 1.09 high, arms 0.232 to each side × width |
| Head | begins at 1.20, crown at 1.575; 0.35 wide, 0.34 deep. A quarter of the whole height |
| Hands | round, 0.05, hanging at 0.61 |
| Shoes | 0.23 long, 0.12 wide |
| Something held | 0.12 above the hips, 0.40 in front of them |

*Width* (`wide`) spreads the trunk and the arms only. *Height* (`tall`) scales the whole person.

**The face** is 28 × 20 pixels on the front of the head (`view/people.ts:62-115`):

| | Neutral | Blink | Happy | Worried |
| --- | --- | --- | --- | --- |
| Eyes | two upright strokes, 2 × 5, `#1c1a20`, one white pixel of glint | a line, 4 wide | an arch, 4 wide | as neutral |
| Brows | level | level | one pixel higher | inner ends one pixel up |
| Mouth | a line, 4 wide | the same | corners up, 6 wide | open, 4 × 2, `#5b2a2a` |

Brows are the hair colour a tenth darker, or on a bald head the skin two fifths darker. Cheeks are the
skin a sixth darker, the shade under the nose a quarter, lips nearly half. Eyes sit 10 or 12 pixels
apart, the only difference in features between two people. A beard fills the lower face in the hair
colour. Glasses are two square frames and a bridge, `#26303a`.

### How everybody moves

`view/people.ts:345-379`, and `sim/night.ts:428-450` for the walking.

| When | What |
| --- | --- |
| Always | Breathes: the trunk grows 0.8 % at 2.1 rad/s, one breath in 3 s. Head rolls ±0.03 at 0.7 rad/s. Blinks for 0.12 s every 1.6 to 5 s. |
| Walking | Legs ±0.62, arms opposite and four fifths of that. One step every 0.58 tile. Hips bob by 0.035, twice per stride. Leans 0.05 forward, rolls ±0.03. All of it times speed ÷ 1.6, never more than 1. |
| Starting, stopping, turning | Gains 9 tiles/s each second, loses 12. Turns at 11 rad/s walking, 6 at a shelf, 5 at the counter and on a seat. |
| Speaking | Nods ±0.06 at 11 rad/s for the first 1.3 s. Not for asides (tone `note`). |
| Looking | The head follows quickly (9 per second); the body does not. |
| Holding, carrying | Both arms forward by 1.18, hands turned in by 0.3. |
| Mopping | Leans 0.26 forward, twists ±0.16 at 9 rad/s, left arm forward 1.0, right 0.72, both ±0.14. |
| Sitting | Hips 0.36 lower, legs 1.42 forward. |
| Happy | Hops 0.06, one hop every 0.35 s, smiling. |
| Worried | The worried face, nothing else. |
| Upset | Leans 0.12 forward, head down 0.22, worried face. |

### One visit, and what the body does in it

| State in the code | How long | What is seen |
| --- | --- | --- |
| `riding` | 0.7 s after the doors open, then one more person each 1.05 s | still on the bus |
| `entering` | – | walks in at its own pace, straight to a free place at the counter |
| `browsing` | until a place is free | goes to something on sale at 0.8 of its pace, faces it, moves on after 5.5 s |
| `waiting` | until served or left behind | stands, says its line, looks about as described above |
| `thanking` | 1.15 s | holds the thing in both hands, happy, hopping |
| `leaving` | – | 1.15 times its pace; 1.7 times when the bus has under 6 s left |
| `stranded` | 48 s, twice that on a seat | upset; sits if there is a bench, else stands at the window or the back wall |
| `helping` | until dawn | see [helping](#helping) |
| `acting` | 2.6 to 15 s | its scene, without the coat |

Who is waiting when a fossil roars gets the worried face and keeps it (`sim/night.ts:840`).

### Helping

Somebody served after their bus has gone stays until morning (`sim/night.ts:626-688`). They say their
line, stand for 1.6 s, then work at 1.1 times their pace.

- **Fillers** (moth, beetroot, pigeons, fossil, signal) walk to the stockroom door, carry one of the
  goods in front of them to the emptiest place under 65 %, stand 0.5 s and it is full. When nothing is
  that empty, they mop.
- **Moppers** (person, reservoir, frost, statue) go to the dirtiest place they can see and mop it for
  2.4 s, over and over.
- They keep the coat on, unless they came without it. At dawn they say *It's getting light. I'll walk
  from here.* and walk off along the pavement.

## 4. The wardrobe

### Coats

`view/people.ts:202-250`. Colour from the coat list. The lower edge, the button strip and two pocket
flaps are a fifth darker (22 %); buttons are the trim colour and sit a little left of the middle; the
collar is a tenth lighter. Cuffs are a fifth darker. Everything darkens towards the hem.

| Coat | Hem above the floor | Hem stands out by | Buttons | Of its own |
| --- | --- | --- | --- | --- |
| Overcoat | 0.26, mid-shin | 0.055 | 4 | two broad lapels, a tenth lighter |
| Raincoat | 0.34, below the knee | 0.10, a bell | 4 | a hood hanging behind, unless it is worn |
| Parka | 0.50, above the knee | 0.02 | 4 | fur collar in the trim colour |
| Jacket | 0.64, just below the hip | 0.02 | 3 | – |
| Cardigan | 0.58, top of the thigh | 0.02 | 3 | beetroot only |
| T-shirt | 0.64 | 0.02 | none | sleeves to above the elbow. Frost and the clerk only |

### Hats

`view/people.ts:152-200`. A hat takes a colour from the coat list; a hood is the colour of the coat.

| Hat | Shape |
| --- | --- |
| Beanie | turn-up 14 % lighter, small bobble a fifth lighter |
| Bucket hat | brim 0.53 across, 8 % darker |
| Flat cap | small stiff peak, 15 % darker |
| Headscarf | round the face, knotted under the chin |
| Hood | open at the face; can go with any coat |
| Cap | round crown, peak 12 % darker |
| Wide hat | brim 0.66 across, black band `#1e1c1c`. Fossil only |
| Visor | a band and a peak, hair showing on top. The clerk only |

### Hair

`view/people.ts:119-150`. Lighter towards the crown. A fringe is cut across the forehead, its parting
different from head to head. Hats press it flat.

| Hair | Shape |
| --- | --- |
| Short | to the ears |
| Bob | to the jaw, wider at the ends |
| Long | past the shoulders |
| Curly | twice as thick, lumpy outline |
| Bun | short, with a ball 0.17 across high at the back |
| Bald | none |

### The rest

| Thing | Shape | Source |
| --- | --- | --- |
| Scarf | a ring at the neck, one end 0.26 long hanging left in front, a tenth darker | `view/people.ts:240` |
| Glasses | drawn on the face | `view/people.ts:108` |
| Bag | 0.09 × 0.20 × 0.22 on the left hip, strap from the right shoulder, a third darker | `view/people.ts:245` |
| Beard | drawn on the face | `view/people.ts:97` |
| Headphones | band `#2b2f36` over the head, cups `#c8462f`, 0.13 across. Signal only | `view/people.ts:331` |
| Hump | ball 0.27 wide, 0.31 high at the back of the waist, 5 % darker. Fossil only | `view/people.ts:244` |

### Colours

`view/people.ts:385-391`. The rule beside the coats: *Rain, putty, slate, bus-seat. Nothing here is
allowed to be a bright colour.* The clerk is the bright thing in the shop.

| List | Colours |
| --- | --- |
| Coat, hat, scarf, bag | `#3b4757` slate blue, `#8f8674` putty, `#646b6e` grey, `#565b45` olive, `#5b4a3f` brown, `#573c40` dull wine, `#44565b` petrol, `#343a40` near black, `#77705f` khaki, `#4d5a4c` grey green |
| Trim (buttons, fur) | `#cbbf9f` `#2a2b2e` `#a89870` `#90979a` |
| Trousers | `#2c313a` `#3b3733` `#454b4f` `#33302f` `#51493d` |
| Shoes | `#231f1e` `#3a2a20` `#2d3034` `#4c4440` |
| Skin | `#f0cba4` `#e3b088` `#c98f63` `#a96f47` `#7d4e32` `#5b3826` `#f4d8bd` `#d39e74` |
| Hair | `#2a211d` `#4a3326` `#6e4a2c` `#9a7146` `#8f8b88` `#d8d4cd` `#1d1c22` `#7a3d25` |

## 5. Strangers

Picture: [strangers](baseline/strangers.jpg), sixteen of them. On the first night's buses, then about
one passenger in five from the fifth night on.

Each property is rolled by itself from the passenger's number (`view/people.ts:394-418`). Nothing
depends on anything else, except that a hood is the colour of its coat.

| Property | Odds |
| --- | --- |
| Coat | overcoat 1 in 3, raincoat 1 in 3, parka 1 in 6, jacket 1 in 6 |
| Hat | none 4 in 10; beanie, bucket hat, flat cap, headscarf, hood, cap 1 in 10 each |
| Hair | short 1 in 4, bob 1 in 4; bun, curly, long, bald 1 in 8 each |
| Skin, hair colour | 1 in 8 each |
| Coat, hat, scarf, bag colour | 1 in 10 each |
| Trim | 1 in 4 each |
| Trousers | 1 in 5 each |
| Shoes | 1 in 4 each |
| Scarf | 26 % |
| Glasses | 24 % |
| Bag | 38 % |
| Beard | 16 %, whatever the hair |
| Height | 1.50 to 1.71 (0.94 to 1.07 of 1.6), evenly |
| Width | 0.94 to 1.10, evenly |
| Eyes | four kinds: two distances, four partings |

- **Reflection:** the same person, coat and all. That is how the player knows (`view/cast.ts:62-67`).
- **Pace** 1.9, prints `shoe`, one every 0.44, 0.11 to each side.
- **Foot:** a soft brush and a low knock, 430 and 96 Hz (`audio/ambience.ts:245`).
- **Voice:** a buzz through a mouth, around 150 Hz; two strangers can be up to nine semitones apart
  (`audio/voices.ts:24`, `:104`).
- **Scene:** none. Nothing harms a person. One who has waited too long says *Forget it. I'll walk.*
- **Helps:** mops. *I'll do the floor. I'm awake anyway.*
- **The notebook:** *Looks like a person. Is one, as far as I can tell.* · *Says what they mean, more or
  less.* · *Rarer than you would think, on this route.* Tell: *Nothing to notice. That is how you
  know.*

**Who they are.** People on a night bus in the rain. They say *Everything aches*, *Long ride ahead*,
*I'm awake anyway*, and they mean it: hungry is a sandwich, thirsty is water. They are the plain ones
in the picture so that the others can hide among them. Dress them for weather and work, well worn,
nothing bright, nothing odd. A stranger who looks odd is a false clue.

## 6. The clerk

Pictures: [clerk](baseline/clerk.jpg), [line-up](baseline/line-up.jpg). What the floor shows of the
clerk, and the eight things that come back, is in
[SUPERNATURAL_IDENTITIES.md](SUPERNATURAL_IDENTITIES.md).

| | |
| --- | --- |
| Outline | Medium height, slim, big head. An orange peak in front, an orange bib down to the knee, bare forearms. The only bright figure in the shop |
| Size | 1.60 tall, width 0.98 (`view/people.ts:420-434`) |
| Skin, hair | `#d9a47a`; `#33261f`, short. No beard, no glasses |
| T-shirt | `#e6ebe0`, sleeves to above the elbow |
| Trousers, shoes | `#2d3b44`, `#e9e6da`: the only pale shoes in the game |
| Visor | `#e4572e`, whatever the apron is |
| Apron | Bib from the chest to 0.34 above the floor, open behind. Waist ties with a bow at the back, a loop round the neck, a pocket in front, all a fifth darker. A white card `#fffbe8` on the right side of the chest: a name badge with nothing written on it (`view/people.ts:437-461`) |
| Apron colours | The player's choice of eight: `#e4572e` (at first) `#2f7a66` `#2f6fc0` `#e0a638` `#b0477a` `#3a4048` `#f0eee4` `#7a5a3a` (`sim/data/style.ts:40`) |
| Pace | 4.2 tiles a second, nearly twice the quickest customer; 4.8 with the boots. Slower with a crate (0.86), with the mop (by the mop) and in a puddle (0.8). Turns at 15 rad/s (`sim/night.ts:1014`, `:1024`) |
| Walk | As everybody, at that speed: seven steps a second. Shoe prints every 0.5, only with dirt on the soles |
| Foot | As a person, half as loud; louder with a crate (0.72); silent while mopping (`audio/ambience.ts:298`) |
| Voice | None. The clerk never speaks. The notebook is in the clerk's words |
| Slipping | On ice or in a puddle, without the boots and faster than 2 tiles a second: sways ±0.14 at 14 rad/s (`view/cast.ts:427`, `sim/night.ts:1017`) |
| Pleased | Smiles and hops for 0.6 s (`view/cast.ts:411`) |

**In the hands.** One thing is held in front with both hands. Two or three stand side by side, 0.24
apart, the one that would be handed over in front and full size, the others 0.84 of theirs
(`view/cast.ts:442-457`). **Stock crate:** `#c98a4b` slats, `#b97a3e` ends, `#a86f38` bottom, 0.52 ×
0.23 × 0.39, six bright packets in it, carried at 0.78 (`view/cast.ts:349`). **Mop:** stick `#c79a5b` 1.35 long,
head `#3f6f8e`, nine strands `#eef0e6` and `#cfd6cc`; it swings 0.24 to each side in front, tipped
0.36, at 9 rad/s, the same beat as the arms (`view/people.ts:469`, `view/cast.ts:434`).

**Who the clerk is.** Somebody on nights, alone. The game never says a name, an age or *he* or *she*;
the player types the name at the very end. What it does show is the notebook: short, dry, kind entries
by somebody who notices things and does not make a fuss. *The fish is a separate customer, legally.*
*We don't bring it up.* *We've agreed five minutes.* *I said I'd see.* The uniform is the shop's, the
same as anybody would be given. Keep the face plain and friendly and give nothing away: no past, no
jewellery, nothing in the pockets. There is a reason, and it is a secret
(`SUPERNATURAL_IDENTITIES.md`).

**Odete** works days and is never seen or heard. She is only handwriting on notes on the till
(`sim/data/story.ts:1`). Do not model her.

## 7. The eight regulars

How the tables work: *Always* and *Changes* are from `view/cast.ts:18-40`; whatever is under *Changes*
is rolled as for strangers. *What gives it away* is all that shows above the floor, before anybody
looks down (`view/cast.ts:159-206`). The game calls every one of them *it* or *they*. Only the
reservoir's fish is *he*.

### Moth

Clerk's name: *Socks*. Pictures: [sheet](baseline/sheet-moth.jpg),
[at the counter](baseline/regular-moth.jpg), [scene](baseline/incident-moth.jpg),
[helping](baseline/helper-stock.jpg).

| | |
| --- | --- |
| Comes | Night 1, on the third bus: the first one the player ever sees through. From night 2 with the N12, LAMP WORKS |
| Outline | Ordinary height, bare head, and the head sits in a pale fur ruff as wide as the shoulders |
| Always | Parka to above the knee, shaggy all over. Fur collar and over it a second, bigger ruff, 0.52 across, both `#e6d9b8`; the buttons too. No hat, no scarf, no bag. Never bald: a bald one gets curls (`view/cast.ts:22`) |
| Changes | Coat colour, skin, hair colour and cut, trousers, shoes, glasses, beard, height, width |
| What gives it away | The ruff. While it waits its head is tipped back towards the lamps, 0.34 ± 0.12 at 0.9 rad/s, and turns slowly from side to side at 0.6 rad/s, by about 0.2 at 60 pictures a second (`view/cast.ts:164-168`; the code adds up, so a faster screen turns it further). Its prints are three pairs of specks: six feet |
| Walk | 2.1 tiles a second, light. Prints close together, one every 0.34, almost in one line (0.05 to each side) |
| Idle | Looks up. Goes on looking up while it speaks |
| Moods | As everybody. In its scene it is delighted, not frightened |
| Foot | No knock at all: a dry flutter, 2100 Hz trembling 44 times a second (`audio/ambience.ts:249`) |
| Voice | Soft, around 392 Hz, spoken through wings: trembles 31 times a second, with a rustle under it (`audio/voices.ts:107`) |
| When it goes wrong | A light it did not ask for. *Is that... is that a LIGHT?* The coat bursts off, it flies up to the nearest working tube in 1.2 s and breaks it, circles, comes down. 3.6 s in all (`view/cast.ts:218`) |
| Helps | Fills shelves. *I missed it. I was looking at the lamp. Can I tidy the shelves?* |
| Once it trusts the shop | *Has stopped bothering with the coat.* Two visits in three without it |

**Who it is.** Gentle, dreamy, easily led off by anything that shines. It eats wool, *Not the sheep,
just the wool*, and yet it brings back a scarf it found: *I didn't eat it. I want you to know how hard
that was.* It *reads by lamplight. Doesn't read. Just the lamplight.* It misses buses for a lamp. It
would like *something bright. To look at*, or candles, *one at a time*. The clerk calls it Socks,
because that is what it buys. Dress it warm, soft and a little shabby, pale at the neck, with nothing
on its head to come between it and the light.

### Reservoir

Clerk's name: *Drip*. Pictures: [sheet](baseline/sheet-reservoir.jpg),
[at the counter](baseline/regular-reservoir.jpg), [scene](baseline/incident-reservoir.jpg),
[left behind](baseline/stranded.jpg), [helping](baseline/helper-mop.jpg).

| | |
| --- | --- |
| Comes | Night 3, with the N4, RESERVOIR |
| Outline | A bell: hood up, no neck to be seen, a raincoat that widens down to below the knee |
| Always | Raincoat and hood, both `#3d5560`. Long hair, near a third darker than its colour, as if wet. No scarf (`view/cast.ts:24`) |
| Changes | Skin, hair colour, buttons, trousers, shoes, glasses, bag, beard, height, width |
| What gives it away | A drop falls from it every 0.16 s, `#8fe0ff` or `#c4f2ff`, from between hip and chest height, waiting or walking (`view/cast.ts:170-175`). Its prints are wet, not muddy: they rinse the floor where it treads (`sim/grime.ts:95-97`) |
| Walk | 1.7 tiles a second. One print every 0.42, 0.12 to each side |
| Idle, moods | As everybody |
| Foot | A squelch falling from 1250 to 520 Hz, and a bubble rising after it (`audio/ambience.ts:252`) |
| Voice | Bubbles, two to a syllable, each rising, around 300 Hz (`audio/voices.ts:112`) |
| When it goes wrong | Salt it did not ask for, or anything fizzy. *Not in the WATER. There's a FISH in here!* The coat bursts off and it falls apart into a puddle in 0.5 s, water flying. The floor there is spotless afterwards. 4.6 s (`view/cast.ts:235`) |
| Helps | Mops. *It left without me. I'll go over the floor. I'm most of the way there.* |
| Once it trusts the shop | *Doesn't hide the fish any more. Alan waves.* |

**Who it is.** Calm, courteous, literal. A body of water that looks after somebody: the food *isn't for
me. It's for him.* A glass of water is *just a top-up*. It gives back an umbrella because *I thought
you might mind the rain more than I do.* It can be hurt: Odete once offered it a towel and *It took it
personally.* In frost it starts to set. It wears full rain clothes with the hood up, and it is the only
customer the rain means nothing to. Dress it closed, dark, heavy and wet through, dripping from
hems and cuffs.

### Beetroot

Clerk's name: *Soil*. Pictures: [sheet](baseline/sheet-beetroot.jpg),
[at the counter](baseline/regular-beetroot.jpg), [scene](baseline/incident-beetroot.jpg).

| | |
| --- | --- |
| Comes | Night 4, with the N7, ALLOTMENTS |
| Outline | Short and round: the widest coat but one on the second shortest person, under a bucket hat pulled down |
| Always | Cardigan `#6b4a3c`, hat `#77705f`, skin `#d9959a`, a raw pink. Height 1.47, width 1.16. No scarf. Three small leaves, `#3f9a44` `#5fbf52` `#2f7a3a`, up to 0.24 long, stick up through the crown of the hat (`view/cast.ts:26`, `:42-44`) |
| Changes | Hair colour and cut, buttons, trousers, shoes, glasses, bag, beard |
| What gives it away | The leaf. The pink. Earth in its prints, even when its shoes should be clean, and the prints are like a root with side roots |
| Walk | 1.8 tiles a second. One print every 0.4, 0.13 to each side |
| Idle, moods | As everybody. It also sees jars: pickled onions within 1.4 of its way in, or 2.5 of its place at the counter, set it off without anybody offering them (`sim/night.ts:529`, `:393`) |
| Foot | Wellingtons: a rubber squeak, 690 to 1010 Hz, on a low knock (`audio/ambience.ts:256`) |
| Voice | Small and high, around 440 Hz, always trembling; when upset more than twice as much (`audio/voices.ts:116`) |
| When it goes wrong | Vinegar or salt. *Is that VINEGAR? Is this a JAR? Am I going in a JAR?* The coat bursts off and it runs about the shop at 4.4 tiles a second for 5.2 s, dropping earth (`sim/night.ts:813`) |
| Helps | Fills shelves. *I don't like the dark bus anyway. Can I put things on shelves? I know about rows.* |
| Once it trusts the shop | *Sits by the window now, no coat, getting the strip light.* |

**Who it is.** *A beetroot. Nervous. Has seen what happens to beetroots.* It has a sister in a jar;
*We don't bring it up.* It asks for little and says it softly: water, *poured slowly*, socks for *Warm
toes. I call them toes.*, a lamp *to lean towards*. It knows about rows. It found boots somebody had
planted: *Nothing came up.* It is afraid of jars, salad, chip paper and the dark bus. Dress it as
somebody straight from the allotments: a knitted cardigan, a hat pulled down hard over whatever is
growing there, earth on everything below the knee, wellingtons.

### Pigeons

Clerk's name: *Nod*. Pictures: [sheet](baseline/sheet-pigeons.jpg),
[at the counter](baseline/regular-pigeons.jpg), [scene](baseline/incident-pigeons.jpg).

| | |
| --- | --- |
| Comes | Night 5, with the N22, BUS DEPOT |
| Outline | A long plain overcoat, a little too broad, with a small smooth grey head on it |
| Always | Overcoat `#62666f`. Short hair `#5a6076`, the blue grey of a pigeon's back. Width 1.1. No hat, no scarf, no bag (`view/cast.ts:28`) |
| Changes | Skin, buttons, trousers, shoes, glasses, beard, height |
| What gives it away | Walking, the head thrusts 0.11 forward and draws back once every 0.38 tile, quick out, slow back. The head turns only in jerks of 0.24, up to 0.48 either way, and never follows the clerk. A feather, `#9aa8c0` or `#eef0f2`, drops every 1.3 to 2.7 s (`view/cast.ts:176-184`). Its prints are bird's feet, two at a time |
| Walk | 2.0 tiles a second. Two prints every 0.24, scattered up to 0.45 to the side (`sim/night.ts:461`) |
| Idle | The jerks of the head go on all the time |
| Moods | As everybody |
| Foot | Three quick clicks of claws, 3300 Hz, not from one place (`audio/ambience.ts:261`) |
| Voice | Three coos at once, not quite together, around 310 Hz, slow (`audio/voices.ts:119`) |
| When it goes wrong | Fizzy drink. *PSSHT! BANG! EVERYBODY OUT!* The coat bursts off and seven birds go round the shop for 6.4 s. Four things fall off the shelves (`view/cast.ts:244`) |
| Helps | Fills shelves. *We could not agree on the bus. We will do shelves. Some of us will do shelves.* |
| Once it trusts the shop | *Comes in as separate pigeons now. Still pays with one purse.* |

**Who it is.** *Seven pigeons in one coat. Refers to itself as "I" with effort.* They *vote on
everything. The one on top does the talking.* Earnest, crowded, pleased by crumbs: *For later! For
now!* They stood at the stop all week and *never got on anything.* The coat is stuffed: *Paper is warm.
You put it in the coat.*, and it is not warm enough: *The bottom ones were cold.* They kept a hat for a
month and *took turns in it.* Dress them in one decent, long, grey city coat that does not hang the way
it would on a person: too full low down, paper showing at an edge, a feather caught in the wool.

### Frost

Clerk's name: *Shorts*. Pictures: [sheet](baseline/sheet-frost.jpg),
[at the counter](baseline/regular-frost.jpg), [scene](baseline/incident-frost.jpg).

| | |
| --- | --- |
| Comes | Night 6, with the N9, COLD STORES |
| Outline | The biggest of them: tall, very broad, bare arms, bare legs |
| Always | T-shirt `#8f9ba6`, shorts `#6b7360` to 0.46 above the floor. Skin `#dfe6ec` and hair `#e3e8ec`, both nearly white. Height 1.73, width 1.2. No hat, no scarf (`view/cast.ts:30`) |
| Changes | Hair cut, shoes, glasses, bag, beard |
| What gives it away | The clothes. Breath: seven white puffs in front of the mouth every 1.5 s, drifting up (`view/cast.ts:186-192`), when nobody else's breath shows. Prints of a broad foot with four toes, wet like the reservoir's |
| Walk | 1.5 tiles a second, unhurried. One print every 0.56, wide apart (0.2 to each side) |
| Idle, moods | As everybody |
| Foot | A clink of glass, 2350 Hz, and a crunch, with an echo (`audio/ambience.ts:264`) |
| Voice | Glass bells, around 990 Hz, the highest of all, each ringing on (`audio/voices.ts:123`) |
| When it goes wrong | Anything hot. *HOT hot hot hot. It's DRIPPING. I'M dripping.* The coat bursts off, it stamps, ice spreads round it and lies there for 34 s. 3.2 s (`view/cast.ts:251`) |
| Helps | Mops. *I'll wait. I like it by the door. Shall I do the floor? It goes nice and hard.* |
| Once it trusts the shop | *Stands by the freezer with the lid open. We've agreed five minutes.* |

**Who it is.** *Weather, wearing shorts.* Hearty and cheerful about everything others complain of: *I
know! Isn't it lovely?* Buses are kept *so warm*, sandwiches are *room temperature. Awful.* It has a bad
knee, *not that sort of knee*, and holds frozen peas on it. There is something sad behind it: *Used to
be a much bigger winter. Doesn't like to talk about it.* It found mittens and *can't wear them. I've
been told about it.* Dress it for a hot day: thin old summer things on a very big, very pale person
who favours one knee.

### Statue

Clerk's name: *Plinth*. Pictures: [sheet](baseline/sheet-statue.jpg),
[at the counter](baseline/regular-statue.jpg), [scene](baseline/incident-statue.jpg).

| | |
| --- | --- |
| Comes | Night 7, with the N15, MUSEUM |
| Outline | Tall and straight, a long coat like a column, a smooth bare head, one arm held out in front |
| Always | Overcoat `#7d807c`. Bald, skin `#cfcfc6`: a grey person in grey. Height 1.68. No hat, scarf, bag, beard or glasses (`view/cast.ts:32`) |
| Changes | Buttons, trousers, shoes, width |
| What gives it away | How it moves. Walking, the whole figure rocks ±0.1 from side to side, one rock per print. The left arm hangs dead straight. The right is held 0.5 forward and never moves (`view/cast.ts:193-197`). Square prints, hollow in the middle |
| Walk | 1.15 tiles a second, the slowest. One print every 0.62, almost in one line. Legs swing ±0.45 where others do ±0.62 |
| Idle | As everybody, but the arms stay as they are, also when it mops or holds something |
| Foot | A heavy knock falling from 128 to 82 Hz, and stone grinding on it (`audio/ambience.ts:268`) |
| Voice | Very low, around 82 Hz, and slow, six syllables at most, with a scrape in it (`audio/voices.ts:127`) |
| When it goes wrong | Vinegar, which it also cannot bear to see (as the beetroot). *ACID. That is what they said about the RAIN.* The coat bursts off in dust and it stands on its plinth without moving for 15 s of the bus's time (`view/cast.ts:259`) |
| Helps | Mops. *I did not hurry. I have never hurried. Give me the mop. I will be thorough.* |
| Once it trusts the shop | *Has asked for a spotlight. I said I'd see.* |

**Who it is.** *Marble. On loan from the museum, in the sense that it left.* Dignified, exact, patient.
In its own words it never says *I'm* or *don't*: *I have never swallowed.* It *poses when
it thinks nobody is looking. Holds it for hours.* It is lonely: *I miss having birds on me. It gets
quiet.* Its feet *have been bare since 1781* and an arm *has come off again*. It fears acid rain. It kept
a stopped watch *because I understood it.* Dress it as somebody who thinks about how cloth falls: one
long, plain, stone-coloured coat with few deep folds, buttoned, the hand held out as it was carved.

### Fossil

Clerk's name: *Trenchcoat*. Pictures: [sheet](baseline/sheet-fossil.jpg),
[at the counter](baseline/regular-fossil.jpg), [scene](baseline/incident-fossil.jpg).

| | |
| --- | --- |
| Comes | Night 7, with the N15, MUSEUM |
| Outline | The smallest of them, all coat and hat: brim as wide as the shoulders, coat to the shins, a lump behind |
| Always | Trench coat `#9a7f55`, wide hat `#6b5639` with a black band, scarf `#5b4a3f`, glasses. Bald under the hat. Hump under the back of the coat at the waist. Height 1.44, width 1.05 (`view/cast.ts:34`) |
| Changes | Skin, buttons, trousers, shoes, bag, beard |
| What gives it away | The hump, and too much disguise at once. Three-toed prints |
| Walk | 2.2 tiles a second, the quickest of the customers. One print every 0.52, 0.14 to each side |
| Idle, moods | As everybody |
| Foot | Far too heavy for its size: a boom falling from 74 to 41 Hz (`audio/ambience.ts:272`) |
| Voice | The lowest of all, around 62 Hz, with an octave below it, slow, six syllables at most (`audio/voices.ts:131`) |
| When it goes wrong | Glue. *TAR! IT'S TAR! EVERYONE GET OUT OF THE TAR!* The coat bursts off, it rears up and roars. Three things fall, the driver takes fright. 2.6 s (`view/cast.ts:265`) |
| Helps | Fills shelves. *Couldn't reach the bell. I'll do your low shelves. Not the top ones. Obviously.* |
| Once it trusts the shop | *No coat. Turns out the arms are about what you'd expect.* |

**Who it is.** *Small theropod. Under the impression the coat is working.* Dry, touchy, out of its time.
*Look at these arms.* *Anything about us? No? Fine.* It *keeps asking what happened. I said weather. It
went quiet.* The coat is not its own: *It was on the N15, on a hook, and I needed it.* It puts on
everything a person might wear to be left alone, hat, scarf, glasses and coat, all at the same time.
Dress it as a small body in a big person's trench coat: sleeves far too long, belt done up tight,
collar up, the back hanging wrong over something.

### Signal

Clerk's name: *Crackle*. Pictures: [sheet](baseline/sheet-signal.jpg),
[at the counter](baseline/regular-signal.jpg), [scene](baseline/incident-signal.jpg).

| | |
| --- | --- |
| Comes | Night 8, with the N20, RADIO MAST |
| Outline | Tall and narrow, a short jacket on long legs, two orange cups on the ears |
| Always | Jacket, headphones with an orange-red cup `#c8462f` on each side and a dark band, short hair. Height 1.70. No hat, no scarf (`view/cast.ts:36`) |
| Changes | Jacket colour, skin, hair colour, buttons, trousers, shoes, glasses, bag, beard, width |
| What gives it away | The headphones. Lamps within 2.6 of it stutter, each about twice a second, unless the player has turned flickering off (`view/cast.ts:198-202`, `view/world.ts:328`). Prints in groups of three round pads |
| Walk | 1.8 tiles a second. One print every 0.42, 0.1 to each side |
| Idle, moods | As everybody |
| Foot | A soft step and a tiny beep, 1175 or 1568 Hz (`audio/ambience.ts:276`) |
| Voice | Steps from note to note instead of gliding, around 233 Hz, static between the words and after them (`audio/voices.ts:135`) |
| When it goes wrong | Water or fizzy drink. *Not near the EQUI- the equi- kssshhhh* The coat bursts off, it shakes and sparks, and after 0.4 s the power goes for 9 s. 3 s (`view/cast.ts:270`) |
| Helps | Fills shelves. *And that was the last bus. Coming up next: shelves.* |
| Once it trusts the shop | *Plays your song when you're mopping. You didn't know you had one.* |

**Who it is.** *Something broadcasting. Not sure it knows it's doing it.* It talks like a presenter in the
small hours: *And we're back, after that short break.* It *does the weather. Is usually right, which is
worse.* It reads out lost property at four every morning, and *Nobody listens at four.* The interference
gives it headaches; it would like *something round my head.* Friendly, tireless, a little absent. Dress
it as the person on the bus you would never speak to because they are listening to something: a plain
jacket, a cable going into a pocket, and the headphones, the one bold thing it wears.

## 8. Side by side

Pace in tiles a second. *Leg steps* is how often a foot of the browser model comes forward, *prints* how
often one lands and is heard. Sizes are from [measured.json](baseline/measured.json): width × height ×
depth of the coat.

| | Night | Tall | Coat measures | Pace | Print | Apart | Prints a second | Leg steps a second | Voice | A syllable | Helps |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Clerk | – | 1.60 | 0.66 × 1.58 × 0.47 | 4.2 | shoe | 0.50 | 8.4 | 7.2 | – | – | – |
| Person | 1 | 1.50–1.71 | 0.68 × 1.60 × 0.57 | 1.9 | shoe | 0.44 | 4.3 | 3.3 | 150 Hz | 0.105 s | mops |
| Moth | 1 | 1.50–1.71 | 0.68 × 1.59 × 0.48 | 2.1 | dust | 0.34 | 6.2 | 3.6 | 392 Hz | 0.09 s | fills |
| Reservoir | 3 | 1.50–1.71 | 0.68 × 1.60 × 0.57 | 1.7 | wet | 0.42 | 4.0 | 2.9 | 300 Hz | 0.105 s | mops |
| Beetroot | 4 | 1.47 | 0.66 × 1.49 × 0.46 | 1.8 | soil | 0.40 | 4.5 | 3.1 | 440 Hz | 0.085 s | fills |
| Pigeons | 5 | 1.50–1.71 | 0.70 × 1.59 × 0.50 | 2.0 | birds, twice | 0.24 | 8.3 | 3.4 | 310 Hz | 0.15 s | fills |
| Frost | 6 | 1.73 | 0.82 × 1.71 × 0.49 | 1.5 | frost | 0.56 | 2.7 | 2.6 | 990 Hz | 0.13 s | mops |
| Statue | 7 | 1.68 | 0.70 × 1.65 × 0.50 | 1.15 | plinth | 0.62 | 1.9 | 2.0 | 82 Hz | 0.19 s | mops |
| Fossil | 7 | 1.44 | 0.60 × 1.48 × 0.62 | 2.2 | claw | 0.52 | 4.2 | 3.8 | 62 Hz | 0.21 s | fills |
| Signal | 8 | 1.70 | 0.71 × 1.75 × 0.42 | 1.8 | pads | 0.42 | 4.3 | 3.1 | 233 Hz | 0.095 s | fills |

Sources: `sim/data/species.ts:67-190`, `sim/grime.ts:22`, `audio/voices.ts:23-33`. The shapes of the
prints, pixel by pixel, are in section 6 of [FEATURE_PARITY.md](FEATURE_PARITY.md).

Voices in a good mood are 2.5 semitones higher and an eighth quicker; upset, 1.5 higher, a fifth
quicker, a third louder and jumping about. Questions rise at the end, everything else sinks
(`audio/voices.ts:89-97`). Every footstep differs by up to 7 % in pitch. Steps are heard at 0.3 outside
and 0.7 in the doorway (`audio/ambience.ts:295`).

## 9. Things to decide before modelling

What the browser version leaves open or gets wrong. The suggestions are mine.

1. **Twins.** See [section 2](#2-how-they-are-seen). Each regular needs several faces, or most buses
   bring doubles.
2. **Feet and prints do not match.** Prints and the sound of steps come at the distances in the table,
   legs swing once every 0.58 for everybody, and in that time a foot sweeps back 0.81, so it slides. The distances of the prints belong to the rules and are checked by the replays, so let the walk
   cycle follow them: one foot down per print. The moth would then trip along, pigeons would scurry,
   the statue already fits.
3. **The words say wellingtons.** The beetroot's step is the squeak of wellingtons
   (`audio/ambience.ts:257`), the model wears ordinary shoes. Give it wellingtons, but not yellow ones:
   yellow boots are what it hands back.
4. **Count the feet.** Odete says so about the pigeons on night 5 (`sim/data/story.ts:15`), and only the
   prints reward it: under the coat are two ordinary legs. More than two bird's feet glimpsed under the
   hem would answer the note. It must not be plain before anybody has looked down.
5. **Shoes.** The notebook says *Three toes* of the fossil and *The prints are square* of the statue,
   and both wear ordinary shoes. Leave it to the prints, or shape the shoes to suit.
6. **The coat it gave back.** The fossil hands over its trench coat, *It was yours, wasn't it.*, and
   still comes in wearing it on one visit in three. After that night it should come without, or in
   something else.
7. **Helpers mop with empty hands** (F-06 in FEATURE_PARITY). Give them a mop. The statue's stiff arms
   will need a pose of their own.
8. **The coat goes in one frame,** in a burst of 26 cubes in its own colours, and comes back the same
   way (`view/cast.ts:134-145`). With real cloth it can be thrown off; keep it as sudden.
9. **They pay in coins mostly.** *Don't ask where they keep them* (night 1). Nobody is seen paying.
10. **Nothing may tell by name.** A badge, a print on a shirt or a label that says moth, water or museum
    would give away what only the floor should. Tells are things to notice, not to read.
