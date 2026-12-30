# Supernatural identities

**This page gives everything away.** It says what each of the eight regulars really is, what the clerk
is, and which of it must stay hidden until when. What they wear above the floor, how they walk, sound
and talk is in [CHARACTER_ROSTER.md](CHARACTER_ROSTER.md). How the floor shows them natively is in
[REFLECTION_SYSTEM.md](REFLECTION_SYSTEM.md).

**In a hurry?** [Rules for all eight](#2-what-holds-for-all-eight), then your creature, then
[what must not be shown early](#5-what-must-not-be-shown-early). For the clerk:
[section 4](#4-the-clerk-in-the-floor).

## 1. How to read this

- References are to `src/`. Lengths are in floor tiles, about a metre; times in seconds; angles in
  radians, 0.1 is about 6°. Heights are above the floor.
- Left and right are the creature's own. Everybody faces `+z` and has their left at `+x`.
- "Now" is the browser version. Its models are simple and are not the target. Shape, colours, counts and
  habits are what has to be recognised again.
- *Italics* are the game's own words, exactly, or a remark in its source where a line is given.
  Quotation marks are for other documents.
- Pictures: `sheet-` shows coat and truth from four sides, `regular-` what the player sees at the
  counter, `incident-` the scene. All in [baseline/](baseline/README.md).

## 2. What holds for all eight

**What they are.** "These are not monsters. They are tired customers" (`ART_DIRECTION.md`). They come
for socks and a glass of water. They never attack anybody; the worst they do is make a mess.

**Coat and truth are two bodies in one place** (`view/cast.ts:61-83`, `view/cast.ts:108-121`).

| | |
| --- | --- |
| Same for both | place, heading, speed, distance walked, mood, whether they are speaking, where the head should look, the thing in their hands |
| Coat | seen above the floor, never in it |
| Truth | seen in the floor, never above it |
| They change over | in one frame, in a burst of cloth: when a scene begins, when it ends, and when the regular hands something back. From then on about two visits in three are without the coat from the door on. The truth is then above the floor and in it, and the coat is nowhere (`view/cast.ts:129-145`, `sim/night.ts:949`, `sim/data/routes.ts:159`) |
| In between | nothing. No coat ever opens. Above the floor there are only the tells (roster, section 7) |
| Shadow | above the floor the coat's, in the floor its own. At lower quality settings the true forms get none (`view/pipeline.ts:180-200`) |
| Speech | the bubble stands over whichever of the two is seen (`view/cast.ts:86`) |
| Goods | the truth holds them too, at 0.85 high and 0.42 in front (`view/creatures.ts:15`, `view/cast.ts:91-106`) |

**What the player sees of them.** At the counter they stand with their left side to the camera, and in
the floor they hang head down from the feet of their coat. So the **left side, upside down, feet first**
is the view that has to work: plinth before marble, puddle before lily pad. Faces show while they walk
in. At the counter the television's screen, the beetroot's face and the museum's sign can hardly be
seen, and nobody misses them, because the outline does the work.

**Colour is truth.** Coats are rain, putty and slate; the floor is where the colours are
(`docs/DESIGN.md`). None of the eight shares its main colour with another: orange and cream, cyan, beet
pink, grey with green and violet, ice blue, white with gold, amber, red and white.

**What none of them does now:** sit (they stand through the bench while the coat sits) or mop (they
stand while the coat scrubs). Five of the eight never turn the head to the clerk, and six move nothing
while they speak. These are gaps, not choices.

### Sizes

Measured, width × height × depth ([measured.json](baseline/measured.json)). "In the code" is the height
speech bubbles go by. **No truth fits into its coat.** That is the joke: do not shrink it.

| | True form | In the code | Its coat |
| --- | --- | --- | --- |
| Moth | 1.78 × 1.98 × 0.69, wings half open | 1.90 | 0.68 × 1.50–1.71 × 0.48 |
| Reservoir | 0.95 × 1.92 × 0.74 | 1.85 | 0.68 × 1.50–1.71 × 0.57 |
| Beetroot | 1.36 × 1.96 × 1.55, with tail and leaves | 1.75 | 0.66 × 1.47 × 0.46 |
| Pigeons | 1.32 × 1.67 × 1.05 | 1.65 | 0.70 × 1.50–1.71 × 0.50 |
| Frost | 1.40 × 2.10 × 1.05 | 2.05 | 0.82 × 1.73 × 0.49 |
| Statue | 0.93 × 1.94 × 0.72 | 2.10 | 0.70 × 1.68 × 0.50 |
| Fossil | 0.48 × 1.68 × 2.08 | 1.80 | 0.60 × 1.44 × 0.62 |
| Signal | 1.25 × 2.16 × 0.71 | 2.25 | 0.71 × 1.70 × 0.42 |

### Steps

Each true form has its own stride, and it is neither its coat's nor its prints'. In the floor the two
pairs of feet touch, so it shows. One print per step would be right for all three
(CHARACTER_ROSTER.md, section 9).

| One step every … tiles | Moth | Reservoir | Beetroot | Pigeons | Frost | Statue | Fossil | Signal |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| True form | 0.52 | glides | 0.48 | 0.45 | 0.68 | 0.71 | 0.63 | 0.34, three legs in turn |
| Its coat | 0.58 | 0.58 | 0.58 | 0.58 | 0.58 | 0.58, rocks every 0.62 | 0.58 | 0.58 |
| Its prints | 0.34 | 0.42 | 0.40 | 0.24 | 0.56 | 0.62 | 0.52 | 0.42 |

## 3. The eight

What a scene does to the shop, second by second, is in [EVENT_MAP.md](EVENT_MAP.md), section 4.

### Moth

[sheet](baseline/sheet-moth.jpg) · [in the floor](baseline/regular-moth.jpg) ·
[first time](baseline/night1-first-moth.jpg) · [scene](baseline/incident-moth.jpg)

**What it is.** A moth as big as a person, standing upright on two legs, with four arms, wings half open
behind it and a great cream ruff. `view/creatures.ts:19-144`.

| Part | Now | Colours |
| --- | --- | --- |
| Abdomen | nine rings, 0.38 to 0.98 high, at most 0.37 across | `#7b3018` and `#f0b05c` in turn |
| Thorax | woolly, 0.94 to 1.32, 0.43 across | `#e9c186` `#f7deac` `#fdf0cd` |
| Ruff | 1.24 to 1.47, 0.58 across, ragged edge | `#fff6df` |
| Arms | four, thin, elbows out, hands in front at 0.86 and 0.72 | `#8a3a1e` |
| Legs | two, from 0.56 | `#8a3a1e`, feet `#3d1710` |
| Head | small, at 1.5 | `#e2a765` |
| Eyes | two, huge, bulging sideways, 0.18 across | `#5a0f2a`, glint `#ffd9e4` |
| Drinking tube | short, curled under the face | `#4a1c14` |
| Antennae | two combs, reaching 0.42 out and 0.34 up | `#ffb24a` |
| Wings | one a side, 0.84 wide, 1.24 high, hard edge, scalloped below | ground `#d1552b`, stripes `#f0b96a`, border `#f7dca2` with an inner line `#7a2c1a`, rim `#3d1710` |
| Eyespots | one on each wing, a little beyond the middle, 0.3 across, five rings | from the inside: `#ffffff` `#2b57c9` `#15101f` `#ffd34d` `#4a1c14` |

| When | How it moves (`view/creatures.ts:127-143`) |
| --- | --- |
| Walking | Legs ±0.6; bobs 0.05 |
| Standing | Wings swept back 0.5 and trembling ±0.03 at 14 rad/s. Every 7 s they whirr for about a second, up to ±0.2. Each antenna stirs ±0.09 to its own time. Head raised 0.12 ± 0.05. Rises and sinks 0.012 |
| Looking | The head turns to the clerk |
| Happy | Wings beat ±0.38 |
| Upset | Wings spread nearly flat to the sides, trembling |
| Speaking, holding | Nothing |
| Its scene, 3.6 s | Flies up to a tube and round it, trembling, dropping scales `#f7dca2` `#f0b96a`, and is delighted |

**Beside its coat.** Ruff and ruff: the same pale ring round the neck, above and below. Both look up.

**What the words say.** *The straw's built in*: it has a drinking tube and is proud of it. *They go for
the ceiling*: it can fly. It *Eats wool. Not the sheep, just the wool.* It promises to look at candles
*one at a time.* It carries goods to shelves, so its arms work.

**At the counter you see** the left wing with its blue eye, the striped body, the ruff, one antenna.

### Reservoir

[sheet](baseline/sheet-reservoir.jpg) · [in the floor](baseline/regular-reservoir.jpg) ·
[scene](baseline/incident-reservoir.jpg)

**What it is.** A body of water standing up in the shape of a person, clear as glass, with a fish living
in its chest and a water lily on its head. `view/creatures.ts:146-239`.

| Part | Now | Colours |
| --- | --- | --- |
| Water | A pool at the foot, 0.8 across; no legs; waist 0.36, chest 0.54, neck 0.22, head 0.36 across; no face; two arms coming forward, no hands. See-through: half solid in the middle, nearly solid at the edges. Bands of light run through it | (0, 0.30, 0.46) in the middle to (0.45, 0.98, 1.0) at the edges, as written in the shader (`view/creatures.ts:171`) |
| Alan | a koi, 0.57 long with its tail, at chest height | `#fff4e6` with patches `#ff4d12`, tail `#ff7a3a`, fins `#ffd2b0`, eyes `#111111` |
| Weed | three strands from the foot, up to 0.52, 0.59 and 0.66 | `#2f9e3c` `#7fd13a` `#2f9e3c` |
| Bubbles | five, rising from 0.2 to 1.6 without end, glowing | `#eaffff` |
| Lily pad | on top of the head at 1.79, 0.48 across, one notch | `#2c8a35`, upper side `#59c043` |
| Flower | on the pad, off centre, six petals | `#ffd0e6` `#ff9ccb`, heart `#ffd34d` |

| When | How it moves (`view/creatures.ts:223-238`) |
| --- | --- |
| Walking | Glides, leaning 0.07 forward, sides swelling 3 % |
| Standing | Ripples run down it (0.018). Swells 2 % at 2.3 rad/s. The pad rocks ±0.07 and turns once a minute. Alan goes round once in 5 s, up and down by 0.24 in 10 s, tail beating |
| Happy | Alan goes round three times as fast |
| Upset | Alan goes round 2.2 times as fast |
| Speaking, holding, looking | Nothing |
| Its scene, 4.6 s | Collapses in half a second into a pool nearly twice as wide, stands up again in the last 1.3 s |

It keeps about a third of its brightness where there is no light (`view/creatures.ts:172`), so in a power
cut it is the one you still see.

**Beside its coat.** Hood and lily pad sit in the same place. The hem of the raincoat widens where the
pool spreads.

**What the words say.** *I'm see-through*: whatever it swallows would show. *There's a FISH in here!*
*The fish is a separate customer, legally.* *The fish is called Alan*, and he is a he: *It's for him*,
*He says thank you.* At the third level *Alan waves.* Water raises its level: *Up two centimetres
already.* Cold makes it stiff, *I'm starting to set*, and salt keeps it *Still liquid.* Things put into
it would *just float.* There is one fish, never two, and it is always the same one.

**At the counter you see** the pool, a glowing column with an orange tail in it, the pad at the bottom.

### Beetroot

[sheet](baseline/sheet-beetroot.jpg) · [in the floor](baseline/regular-beetroot.jpg) ·
[scene](baseline/incident-beetroot.jpg)

**What it is.** A beetroot, walking on two of its roots, with the long one trailing behind, thin arms,
eight leaves and a worried face. `view/creatures.ts:241-336`.

| Part | Now | Colours |
| --- | --- | --- |
| Root | Round, 0.36 to 1.19 high, 0.86 across at 0.78 | from below `#7a1040` `#8d1449` `#a51a55` `#c22464` `#cf2f70` `#b91f5e`, a pale shoulder `#e77aa4`, neck `#8d1449` |
| Tap root | a tail, reaching 0.6 behind it, thin as a thread at the end | `#8d1449` `#a51a55` `#b73a6c` `#c96a90` `#e0a0ba` |
| Legs | two roots, half a tile long, each ending in **one** pointed toe | `#a51a55` `#b73a6c` `#d98ca8` `#f3cbd8` |
| Arms | two thin roots, three root hairs each for fingers | `#b91f5e` `#c96a90` `#e8b3c6`, hairs `#f3cbd8` |
| Eyes | wide apart, whites 0.12 across | `#fff4ea`, `#1d0d1c`, lids `#c22464` |
| Brows | inner ends raised: worried whatever happens | `#6b0d38` |
| Mouth, cheeks | a short straight line; two blushes | `#5a0a2f`; `#e65a92` |
| Leaves | eight, 0.44, 0.54 or 0.64 long, on stalks of 0.24, every second one leaning further out | `#2f9a40` `#23833a`, tips `#5fc24c`, stalk and midrib `#e02a6e` |

| When | How it moves (`view/creatures.ts:320-335`) |
| --- | --- |
| Walking | Legs ±0.65, arms ±0.4; waddles ±0.09; bobs 0.05; the leaves open 0.1 further |
| Standing | Sways ±0.015. Leaves stir ±0.06, each on its own |
| Blinks | 0.13 s every 3.7 s |
| Happy | Leaves wave ±0.2 |
| Upset | Leaves fall 0.75 outwards and hardly move |
| Holding | Arms 0.8 forward |
| Speaking, looking | Nothing |
| Its scene, 5.2 s | Runs about the shop at 4.4 tiles a second, dropping soil. The body does nothing it does not do while walking |

**Beside its coat.** The leaf that sticks through the crown of the hat is one of its own. Both are
round and low.

**What the words say.** Roots for feet, *Both of them*: two. *Warm toes. I call them toes*: so toes
there should be. Water goes *Right down to the ends*, plant food *straight to my leaves.* It leans and
turns to light: *I can feel myself turning.* It is *Nervous.* It *Has a sister in a jar. We don't bring
it up.* So no jar beside it for fun.

**At the counter you see** legs, the round body, an arm, the leaves, the tail behind; the eyes just at
the edge.

### Pigeons

[sheet](baseline/sheet-pigeons.jpg) · [in the floor](baseline/regular-pigeons.jpg) ·
[scene](baseline/incident-pigeons.jpg)

**What it is.** Seven pigeons standing on one another's backs, two, two, two and one.
`view/creatures.ts:338-434`.

| Bird | Stands (`view/creatures.ts:380-385`) | Feet at | Faces | Colour (`view/creatures.ts:341`) |
| --- | --- | --- | --- | --- |
| 1 | left | 0 | a little outwards | `#8b9ab5` |
| 2 | right | 0 | a little outwards | `#7a89a6` |
| 3 | left | 0.33 | inwards | `#97a4ba` |
| 4 | right | 0.33 | inwards | `#6d7b98` |
| 5 | left | 0.68 | sideways out | **white** `#eef0f2`, neck `#e6eaf2`, bars `#c9cfd8`, head `#ffffff` |
| 6 | right | 0.68 | sideways out | `#7a89a6` |
| 7 | on top | 1.02 | forward | `#97a4ba`, a fifth bigger than the rest |

| Part of the grey ones | Now | Colours |
| --- | --- | --- |
| Bars on the wings, tail | two bars a side | `#2b3244` |
| Breast | paler | about `#98a4b8` |
| Neck | shines two ways: green and violet | `#22a878` `#28a878`, `#7c4ec0` `#8a5cc4` |
| Head | | `#5e6c88` |
| Eyes, all seven | | `#ff8a1e`, pupil `#140a05` |
| Beak, all seven | white at the root | `#2a2a30` |
| Legs, feet, all seven | both of every bird's can be seen | `#ff5d74` |
| Wings | only drawn in flight | `#9aa8c0`, the white bird's `#f4f6fa` |

| When | How it moves (`view/creatures.ts:403-433`) |
| --- | --- |
| Walking | Only the bottom two step, lifting 0.05 in turn. Every head thrusts, once every 0.45 tile, not together |
| Standing | Each turns ±0.18 and tips ±0.05 to its own time. Now and then one hops |
| Heads | *Heads snap rather than glide. That is the whole pigeon* (`view/creatures.ts:412`): five positions, up to 0.9 either way |
| Happy | All bounce 0.06, not together |
| Upset, speaking, holding, looking | Nothing |
| Its scene, 6.4 s | They fly up and round the shop, 1.1 to 3 out, wings four beats a second, and settle again |

**Beside its coat.** The coat's head thrusts and jerks as theirs do. The top bird is where the head is.

**What the words say.** **Exactly seven.** *Seven pigeons is a lot of pigeons.* *Fourteen feet*, so
fourteen feet can be counted. *The one on top does the talking.* *They vote on everything.* *The bottom
ones were cold.* It *Still pays with one purse.* At the third level it *Comes in as separate pigeons
now*; the browser version only takes the coat away and leaves the heap.

**At the counter you see** a heap of grey with pink feet, and the white one, fifth, looking straight at
you.

### Frost

[sheet](baseline/sheet-frost.jpg) · [in the floor](baseline/regular-frost.jpg) ·
[scene](baseline/incident-frost.jpg)

**What it is.** A small winter: a big shaggy lump of frozen snow with a face far back in a hollow,
crystals along its shoulders, and things from a freezer frozen into it. `view/creatures.ts:436-495`.

| Part | Now | Colours |
| --- | --- | --- |
| Body | pear-shaped, 0.2 to 1.8 high, a tile across, shaggy | from the hem up `#3a8fd6` `#56aee8` `#7cc8f4` `#a6e0fb` `#c9effe` `#e6f9ff` `#ffffff` |
| Face | a dark hollow at 1.47, 0.39 wide | `#12305e`, eyes `#fff27a`, a short mouth `#7cc8f4` |
| Crystals | five, fanned across shoulders and back, 0.4 to 0.6 long | `#2f86d8`, `#5fd0ff`, tips `#e8fdff` |
| Icicles | eleven round the hem, three under each arm | `#8fe3ff`, tips `#ffffff` |
| Arms, hands | thick, hands hanging at 0.46 | from the shoulder `#ffffff` `#d8f5ff` `#a6e0fb` `#7cc8f4`; `#2f6fc4` |
| Legs, feet | very short, no knees | `#3a8fd6`; `#2f6fc4` |
| Frozen in | *Whatever was in the freezer with it* (`view/creatures.ts:460`): left in front an orange stick like a fish finger, right in front four peas | `#e58b2c`; `#37b53c` |

| When | How it moves (`view/creatures.ts:484-494`) |
| --- | --- |
| Walking | Legs ±0.5, arms ±0.4; rolls ±0.07; bobs 0.04 |
| Standing | Breathes 1.2 % at 1.5 rad/s, slow and deep. Does not blink |
| Happy | Hops 0.08 at 8 rad/s |
| Holding | Arms 0.7 forward |
| Upset, speaking, looking | Nothing |
| Its scene, 3.2 s | Stamps, shaking, chips of ice flying |

**Beside its coat.** Both are the biggest thing at the counter, pale and broad. Breath above, cold
below.

**What the words say.** *Weather, wearing shorts.* It has a knee that hurts, *It's the knee*, so it
should have one. *Used to be a much bigger winter*: what is left of something larger. Warmth is what
hurts it: *It's DRIPPING. I'M dripping.* It *can't wear* mittens. It likes doors and freezers and takes
ice along *For the bus.* It turns milk into ice cream by holding it.

**At the counter you see** blue feet, a big blue-white body, an arm, the fish finger, crystals behind.

### Statue

[sheet](baseline/sheet-statue.jpg) · [in the floor](baseline/regular-statue.jpg) ·
[scene](baseline/incident-statue.jpg)

**What it is.** A marble figure in a long robe, one arm raised and ending at the wrist, still standing on
its wooden plinth. *It never got off it* (`view/creatures.ts:521`). `view/creatures.ts:497-561`.

| Part | Now | Colours |
| --- | --- | --- |
| Plinth | wood, three steps, 0.72 wide, 0.36 high | from below `#8d6a4e` `#a9815c` `#c39a6c` |
| Plaque | on its front, three dark lines, nothing to read | gold `#ffbe2e`, lines `#7a5410` |
| Robe | down to the plinth, nine deep folds round it | marble `#f1ece1`, veins `#cfcbd8`, depth of the folds `#a9a6c4` |
| Sash | right shoulder to left hip | `#dcd6cc` |
| **Left arm** | raised, bent at the elbow, **ends at the wrist** at 1.78, the break to be seen | break `#c9b28f` |
| Right arm | bent, the hand holds the robe at the waist | marble |
| Head | short curls, a nose, blank eyes, small level mouth | curls `#d8d2c6`, eyes and mouth `#8f8ba8` |
| Repairs | four cracks filled with gold: left side of the face, chest, robe, raised arm | `#ffbe2e` |
| Moss | three cushions at the right front of the hem | `#6fae3c` |
| Feet | none to be seen | – |

| When | How it moves (`view/creatures.ts:551-560`) |
| --- | --- |
| Walking | *the way you walk a fridge: corner, corner, corner*: tips ±0.15 and stays there a moment, swings ±0.2, lifts 0.05 |
| Standing | Nothing at all. No breath, no blink |
| Happy | Trembles ±0.05 at 12 rad/s |
| Upset, speaking, holding, looking | Nothing. What it holds hangs in the air before it |
| Its scene, 15 s | Marble dust for a third of a second, then nothing. That is the scene |

**Beside its coat.** The coat rocks as the plinth does. The coat's left arm hangs dead straight: that is
the one which ends at the wrist. Its right is held out in front, where the marble hand holds the robe.

**What the words say.** *They have been bare since 1781*: it has feet, bare ones, and thinks about them.
The browser model hides them; toes at the edge of the plinth would do. *It has come off again. The arm.*
The arm is **missing**, always, and always the same one. *I have no head for tablets. It is solid.* *I
have never swallowed.* *It would stain.* *Marble remembers acid rain*: worn where rain falls. *I miss
having birds on me.* *Poses when it thinks nobody is looking. Holds it for hours*: now it has one pose
only. *On loan from the museum, in the sense that it left.* It *Has asked for a spotlight.* The gold is
how somebody once mended it, with care.

**At the counter you see** the plinth first, then folds, gold cracks, and at the very bottom the arm
without a hand, nearest to you.

### Fossil

[sheet](baseline/sheet-fossil.jpg) · [in the floor](baseline/regular-fossil.jpg) ·
[scene](baseline/incident-fossil.jpg)

**What it is.** *Small theropod*: the bones of a two-legged dinosaur, tail and all, amber, still hung with
the museum's wire and sign. `view/creatures.ts:563-664`.

| Part | Now | Colours |
| --- | --- | --- |
| Spine, hips, ribs | an S from the hips at 0.92 to the skull at 1.5; six pairs of ribs | bone `#f0b95c`, knobs `#b06f2c`, every second rib `#dfa348` |
| Skull | long, pale snout, five teeth a side above and below, a jaw that opens | `#f0b95c`, snout `#ffd483`, teeth `#fffaf0` |
| Eyes | deep sockets, an ember in each | `#2a1408`, `#ff7a2e` |
| **Arms** | tiny, 0.3 long, two claws each, held in front of the chest | `#f0b95c`, claws `#fff1cf` |
| Legs | like a bird's, heel in the air, **three toes** a foot | `#f0b95c`, shins `#dfa348` |
| Tail | nine joints, a tile long, carried clear of the floor | `#f0b95c` `#b06f2c` |
| Wire and sign | round the neck; a card 0.24 × 0.14 on the chest, a red bar on top, three grey lines, nothing to read | wire `#c8c8c8`, card `#ffffff`, `#e02d1f`, `#33383e` |

| When | How it moves (`view/creatures.ts:649-663`) |
| --- | --- |
| Walking | Legs ±0.6; bobs 0.05, rolls ±0.05; the head nods with every step |
| Standing | A slow wave runs down the tail. Head low by 0.12 ± 0.06, looking about ±0.15 |
| Looking | The head turns to the clerk |
| Happy | The whole tail wags, ±0.3 a joint at 9 rad/s, mouth open |
| Speaking | **The jaw goes**, four times a second |
| Upset, holding | Nothing |
| Its scene, 2.6 s | Rears back by 0.32, swells by a sixth, roars |

**Beside its coat.** The hump at the back of the waist is where the tail begins. The coat hides none of
the rest: the tail lies a tile behind it in the floor.

**What the words say.** *Look at these arms*: they are the point. It *Couldn't reach the bell*, does the
*low shelves. Not the top ones. Obviously.*, and wants its food *Easy to hold*. *Two toes too many* on a
sock: three. *It's all bones, really.* *It's all I've got.* *Sixty-six million years.* *I've been dry this
long.* *It has history with sticky.* It asks after its own kind in the paper: *Anything about us? No?
Fine.* It is *Under the impression the coat is working.*

**At the counter you see** clawed feet, a leg like a bird's, ribs, the skull to the left, the long tail
to the right: the plainest outline of the eight.

### Signal

[sheet](baseline/sheet-signal.jpg) · [in the floor](baseline/regular-signal.jpg) ·
[scene](baseline/incident-signal.jpg)

**What it is.** *Something broadcasting*: a radio mast on three legs, with aerials for arms and an old
orange television for a head. `view/creatures.ts:666-813`.

| Part | Now | Colours |
| --- | --- | --- |
| Mast | square lattice, 0.62 to 1.98 high, 0.34 wide below, 0.14 above, bands 0.19 high | `#ff3524`, `#ffffff` |
| Legs | three lattice legs, one in front, two behind | the same; feet `#2b3036` |
| Arms | two aerials held out and forward, six rods each | booms `#c7ced6`, rods `#dfe6ee` and `#ffd21f` in turn |
| Head | television, 0.50 × 0.42 × 0.30, its foot at 1.36, two knobs, rabbit ears | `#e8862e`, back `#8f4a16`, frame `#1b1e23`, knobs `#f0f0f0`, ears `#e6edf4` |
| Screen | 32 × 24 pixels, ten pictures a second. A test card of eight bars, and *Someone left a face on the test card* (`view/creatures.ts:799`) | `#e8e8e8` `#e8e31b` `#19dfe6` `#1fd63a` `#e01fd2` `#e52020` `#1f2be8` `#101010`; face `#0a0a0c` |
| Beacon | red ball on the very top, 2.06 | `#ff2a1a` |
| Dish | on the right near the top, 1.86 | `#ffffff` `#eef3f7`, tip `#ff3524` |
| Box | in the mast at 0.72, three small lamps | `#4a525c`; `#2ee05a` `#ffd21f` `#ff3524` |
| Cables | hanging behind, one on each side | left `#1a1d22`, right `#1f5fd0` |

| When | How it moves (`view/creatures.ts:767-812`) |
| --- | --- |
| Walking | The three legs one after another, ±0.28, lifting 0.05; leans ±0.05 |
| Standing | The dish sweeps ±1.1 at 0.5 rad/s. The beacon is on for 0.9 s and off for 0.7. The head turns ±0.1 |
| Screen | Blinks for 0.2 s every 4 s. A pale line runs down it. Snow for 0.3 s every 4.7 s |
| Looking | The head turns four fifths of the way to the clerk |
| Happy | The face smiles |
| Upset | Snow behind the face all the time |
| Speaking | **The mouth on the screen** opens and shuts five times a second |
| Holding | Nothing |
| Its scene, 3 s | Shakes, sparks |

**Beside its coat.** Orange cups on the ears above, an orange television below.

**What the words say.** *I don't have a mouth. This is a speaker.* A speaker, then: something to be seen
speaking that is not a mouth. *Running low. Four of anything round*: it runs on four round batteries.
*It's the interference. I need something round my head.* Liquids are its end: *Not near the EQUI-*. It
*Does the weather*, reads out *lost property at four every morning*, and is *Not sure it knows it's doing
it.*

**At the counter you see** two of the three legs, red and white lattice, an aerial, the orange side of
the television with its back, the beacon at the bottom.

## 4. The clerk in the floor

"The clerk's reflection is an apron with nobody in it. It is never explained by the art"
(`ART_DIRECTION.md`). Pictures, all the right way up: [clerk](baseline/clerk.jpg), lower row;
[keepsakes](baseline/keepsakes.jpg), one thing more each time, from the front and from behind;
[keepsakes-busy](baseline/keepsakes-busy.jpg), walking, holding, carrying and mopping.

### Nobody

Above the floor stands the whole clerk. In the floor hangs the apron alone, in whatever colour the
player chose (`view/cast.ts:375-380`, `view/people.ts:437-461`): from 0.34 to 1.06 high, bib in front,
ties round the waist with a bow at the back, the neck loop standing up to 1.20 round no neck, a pocket,
and on the right of the chest the white badge with nothing on it. It keeps the shape of a body and moves
as that body's trunk does: sways, leans, breathes, bends to mop. It is open behind, so from there one
sees into it.

What the clerk holds is in the floor too, held by nobody: goods, stock crate, mop
(`view/cast.ts:382-387`). Shoe prints appear under it when the soles are dirty, without shoes. Whoever
mops where they stand on night 1 can see all this before the first moth. Nobody says a word about it
until Odete's note for night 9: *When you mop behind the till, do you ever look at yourself?*

### What comes back

Each regular, once it trusts the shop, hands back one thing. The card shows the giver as it is, what it
says, the thing's name and what it is good for. From the moment the card is closed the clerk's reflection
wears it, and only the reflection (`view/cast.ts:293-346`, `view/cast.ts:390`). **The game never says
so**, and the camera is on its way home by then.

| | From | Thing | Where the reflection wears it now | Moves with | Colours |
| --- | --- | --- | --- | --- | --- |
| 1 | Moth | wool scarf | A thick ring where the neck would be, 1.12 to 1.25 high; one end hangs in front, left of the middle, down to 0.84 | trunk | `#d23f34`, end striped with `#f5e9cf` |
| 2 | Reservoir | umbrella | Closed, hooked on the left forearm, hanging from 0.67 to 0.11 | left arm | `#2f7fd0`, handle `#1b4f96` |
| 3 | Beetroot | boots | Two wellingtons, 0.36 high, with nothing above the rim | legs | `#e8b21f`, rim `#b98512` |
| 4 | Pigeons | hat | Round crown, brim 0.56 across, floating from 1.47 to 1.68 over nothing | the missing head: turns, nods | `#3f5078`, brim `#33415e`, band `#e9c04a` |
| 5 | Frost | mittens | At the ends of both missing arms, with thumbs and cuffs | both arms | `#3fae6a`, cuffs `#f5e9cf` |
| 6 | Statue | pocket watch | On the front of the apron at 0.62, left of the middle, its chain up to the waist | trunk; does not swing | `#f2c230`, face `#fffbe8` |
| 7 | Fossil | trench coat | Under the apron, from the neck to 0.2 above the floor, with lapels and sleeves. Now there is somebody's shape, with no head | trunk, arms; the hem is stiff | `#b58f57`, hem a fifth darker, lapels lighter |
| 8 | Signal | name badge | Nothing new to wear. **The rest of the clerk is there**: face, hair, visor, shirt, hands, legs, exactly as above the floor (`view/cast.ts:372-374`, `view/cast.ts:392`) | – | as the clerk |

From the inside out: body, coat, apron, watch; the scarf over all at the neck, mittens over the sleeves.

**Odete, the next morning** (`sim/data/story.ts:26-34`). They are the best description of the things:

| Thing | Her note |
| --- | --- |
| Scarf | *I saw the scarf on the hook. I put that in the box myself. Eleven winters ago, off the N12.* |
| Umbrella | *The umbrella was in the box too. Blue handle. You'd drawn a face on it. Somebody had.* |
| Boots | *Those boots. I used to wonder about the feet that went with them.* |
| Hat | *The hat's back, then. I tried to throw it away twice.* |
| Mittens | *Mittens. On a string, through the sleeves. Somebody was looked after once.* |
| Watch | *I wound that watch every Sunday. It never went. I heard it from the pavement this morning.* |
| Coat | *I never knew what happened to the coat. It was the biggest thing in the box. It was nearly the whole of it.* |
| Badge | No note of its own |

### In what order

**The player decides:** whoever trusts first comes first (`save.found`). The table above is the order in
which the regulars first arrive. The game's own bots, three skills and six games each, found this:

| Thing | Handed back on night |
| --- | --- |
| Scarf | 2 to 4, always the first |
| Umbrella, boots | 4 to 8 |
| Hat, mittens | 6 to 10 |
| Watch, badge | 8 to 11 |
| Coat | 8 to 12 |
| All eight | 9 to 12 |

**The badge was the last in only 4 of 18 games.** So usually a whole person already stands in the floor
when the last things are put on. Every piece has to look right alone, with any others, **over the empty
apron and over the whole clerk**: hat over visor, boots over shoes, mittens over hands, coat over shirt.

With any seven back, Odete says it (`sim/data/story.ts:37`, `game.ts:356`). In 4 of the 18 games her list
named a thing not handed back yet (FEATURE_PARITY.md, F-26). In 12 it came on the same morning as the last
note (F-27).

### What goes wrong now

Looked at in the two pictures. For the new models:

- The umbrella is fixed to the arm. While the clerk holds or carries something it sticks out in front like
  a lance, and through the crate. It should hang from the elbow.
- A walking boot comes through apron and coat.
- With the badge, the visor shows through the hat and the shirt through the coat (F-20).

### Afterwards

| | In the floor | Source |
| --- | --- | --- |
| The rest of the badge's night | The whole clerk with everything on. Also **above** the floor, by mistake ([picture](baseline/badge-night.jpg), F-04) | `view/cast.ts:390-393` |
| Every night after | The whole clerk wearing all of it in the floor; the plain clerk above | `view/world.ts:250-256` |
| Staying, the last picture | The two part company: the one in the floor smiles and waves by itself while the clerk stands still. Here the clerk above wears everything too, and that is right: they are all there ([picture](baseline/ending-stayed-3.jpg)) | `view/cast.ts:400-408`, `view/cast.ts:428-433` |
| After staying | As every night | `view/world.ts:253` |
| After leaving | A new clerk, who looks the same above the floor, and an empty apron again. What the things do stays: *Everything on the hooks is for you* | `view/world.ts:249-254`, `sim/data/story.ts:46` |

## 5. What must not be shown early

Before the floor shows it, no text, picture, sound, file name on screen, achievement, title screen, credits
line or store picture may give it away.

| Secret | The floor shows it | The words say it | Leaks in the browser version |
| --- | --- | --- | --- |
| The floor shows who people really are | Night 1, third bus: slow motion, and the camera goes to the moth | The coach, right after | None. Three people come first, on purpose: one, then two, with ordinary reflections (`sim/data/routes.ts:138`) |
| What each regular is | Whenever its floor is clean, wet and lit enough | The notebook, once it has been served | Outlines of the true form for kinds not met yet, by day and in the notebook (F-10). Reflections in the wet street before they come in (F-11) |
| Alan's name | – | Notebook, second note. Until then he is *him* | – |
| Seven pigeons | As soon as they reflect: they can be counted | Odete's note for night 5: *Count the feet.* Then the notebook, first note | – |
| The clerk has no reflection | Night 1, all the time | Asked about in the note for night 9 | – |
| The things handed back were the clerk's own | On the apron, one by one | Bit by bit, by those who bring them: *It was always yours, we think.* *I think it wants you.* *It was yours, wasn't it.* | – |
| The clerk is a box of lost property with an apron hung on it | Never | Odete's note, with seven of eight back | It can name one thing too early (F-26) |
| Odete was once in the same place | Never | Hinted at in the note for night 11: *Then someone gave me back a pair of glasses and I remembered where I lived.* | – |
| The clerk's face, in the floor | With the badge | *They have your face.*, in the staying ending | – |
| One more bus, *NOT IN SERVICE* | After dawn, on the night after the last note has been read (`sim/night.ts:252`) | Odete's last note | – |
| There are two endings | At that bus | The same note: *If you stay, I'll understand that too.* | – |

In the browser version every one of Odete's dated notes up to night 11 is read a day after its night
(F-01).

**Nobody points at the clerk's reflection.** No hint, no camera, no brighter patch, no achievement for
looking down. The player finds the empty apron alone or is asked about it. The camera goes there once: in
the staying ending. When a thing is handed back it goes to the giver, not to the clerk.

**The art never explains.** The box under the counter may stand there from night 1. It has to look like
any other box.

**The title** shows the shop from across the road with nobody reflected in its puddles
([picture](baseline/title-continue.jpg)). Keep it so.

## 6. What the words promise and the browser version never shows

Openings for the new models. All of them are the game's own words; none is in the browser version. Each is
small, and none may come before its secret is out.

1. **A face on the umbrella.** *You'd drawn a face on it.* A child's drawing, on the closed cloth.
2. **A string between the mittens.** *On a string, through the sleeves.* Without the coat it runs through
   the air where the sleeves would be.
3. **A watch that ticks.** *It is ticking again.* Hands that move, at the shop's own time.
4. **Hooks.** The scarf is *on the hook*, and the next clerk is told *Everything on the hooks is for you*.
   So the things also hang somewhere above the floor: a row of hooks by the stockroom, empty on night 1,
   filling one by one.
5. **The box under the counter.** *Lost property, off the night buses.*
6. **One coat, seen twice.** The fossil's coat (`#9a7f55`) is the clerk's (`#b58f57`). Same cut, same
   buttons, so that whoever remembers it knows it again. And the fossil should not go on wearing it (F-23).
7. **Bare feet** on the plinth. **A knee** on the frost. **Toes** on the beetroot. **A speaker** on the
   signal. **A purse** among the pigeons.
8. **Poses.** *Poses when it thinks nobody is looking*: another pose whenever the clerk's back is turned.
9. **Places they like, once they trust the shop.** The beetroot *Sits by the window now*, the frost *Stands
   by the freezer with the lid open*, the pigeons come *as separate pigeons*, *Alan waves.*
10. **A song.** *Plays your song when you're mopping.* The signal's lamps flicker already; the song is
    missing.

## 7. Things to decide

What the browser version leaves open. The suggestions are mine.

1. **Feet.** Coat, truth and prints each keep their own step (section 2). One step for all three.
2. **Sitting and mopping.** On a bench the truth stands while its coat sits; it stands still while its coat
   scrubs. Give it something of its own to do: water settles into a pool, pigeons perch, a statue stands.
3. **Speaking.** Only the fossil's jaw and the signal's screen move. The top pigeon should do the talking.
   The statue should not move at all.
4. **Being looked at.** Reservoir, beetroot, pigeons, frost and statue never look at the clerk. The first
   four could.
5. **Two of a kind.** From night 5 on three buses in four bring two or more of the same regular (F-24). In
   the floor they are identical already. Small differences would help: another order of pigeons, another
   pattern on the fish. The words, though, know one Alan only.
6. **The left side.** Screen, faces, plaque and sign are on the front, which can hardly be seen at the
   counter. Put the telling detail on the left.
