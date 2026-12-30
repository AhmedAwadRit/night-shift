# True forms: how they are made

The Moth is finished first and sets the standard. Copy its three files and change them.

```
python art/creatures/show.py moth look.jpg floor            in the floor and in black, no Blender, seconds
python art/creatures/show.py moth look.jpg strip wait 13 counter+front      an action, frame by frame
python art/creatures/show.py moth look.jpg close head | sides | sheet
python tools/native/bl.py art/creatures/build.py moth review                the .glb, the .blend, Blender's pictures
```

| File | What is in it |
| --- | --- |
| `moth.py` | Shape, bones, paint. `moth_acts.py`: its nine actions |
| `flesh.py` | Shapes as arrays: `skin hose dome tuft pelt comb Wing hung membrane`. Half a creature is built, `other_side()` mirrors it, bones too |
| `coat.py` | Paints every texel by where it lies on the creature: along a lock, across a wing, in from an edge, how much air it gets |
| `motion.py` | Actions as formulas over time: `wave keys follow aim reach loose settle`. Limbs by where the hand is, soft parts on springs |
| `look.py` `show.py` | The preview: true pixel size, true play camera, seen from under the floor |
| `floor.gd` | The same sheet out of Godot: many headings, moments and wetnesses in the game's own light |

## The order that works
1. **Find the view that decides.** The rules turn everybody at the counter to −45° (`night.ts`, `-0.78`):
   you see its **left side, a little from the front, from below**. I posed everything for −90° first and had to do it again.
2. Black shape at 100 pixels, upside down, from four headings. Nothing else until it has a name.
3. Pose before detail. Two wings, or two antennae, held alike hide each other: hold them unlike.
4. Colour in big fields, then bone, then actions, then finish what is seen from below: chin, hands, feet.

## How the parts are done
- **Fur**: strips, 9 to 12 cm long, ridged and bent, in staggered rows, each up to a row's width out of
  place. The painter cuts their ends into locks 3 texels wide through the alpha. Tufts with *modelled*
  points looked like an artichoke; even rows looked like roof tiles. Skin under the fur is nearly as
  light as the fur: a dark one made every gap a hole and, from below, the whole coat brown.
- **Wings**: a fan of veins, each a curve; the skin between them. Two faces at the root, one at the edge.
  The last rows are a material of their own, half see-through and lit from inside. A tear is one cell
  that stops early. The pattern is measured from the worn edge and the nearest vein, so it follows any shape.
- **Eyes**: one dome, painted facets, one round light of 3 cm above and two small warm ones below, which
  only the floor sees. A big white light looked like sunglasses.
- **Own light**: `_emit` materials with a second sheet, 10 to 30 % of the colour, more on thin edges. It
  keeps the colour up when the shop is dark. The game can turn it down with `glow`.
- **Bones** (61): body chain, five to an antenna and to the tail, hinge, fold and tip to a wing, three
  to a limb, four in the collar. Only the first is told what to do; the rest come after it.
- **Actions**: everything starts and ends as frame 0 of `idle`. Something never stops. A spring near the
  speed of the walk rings like a bell: keep it well above or below.

## What is still open
Wings have no moving glint, because house materials know wet or dull and nothing between. Fur is solid
strips, so close up at title size its ends are square. Nobody has yet seen it in
motion at full speed: I looked at frames.

## The other seven
**Reservoir** (1.85, pace 1.7). A standing column of pond, wider at the foot, no legs: skirts of water
that fold where it walks. *Surprise:* Alan, a koi of 35 cm, who turns to face whoever is speaking and
waves one fin. *Moves:* late; the top stops, then the middle, then Alan. Everything sloshes once.
*Needs:* `skin` with four rings of bones on slow springs, `_glass_two` outside, a second smaller wall inside
painted dark at the bottom with light nets near the top; Alan is his own mesh, opaque, bright orange, with a
five-bone tail, never still. `spill` scales the rings to 3 % and out to 1.9.

**Beetroot** (1.75, pace 1.8). A heavy bulb on two thin forked roots, all weight in the hips; arms are roots
too. *Surprise:* it blinks, and it blushes: cut-beet rings show at the collar when it is upset. *Moves:*
knees together, small quick steps, leaves half a second late; leans to any lamp. *Needs:* one fat `Tube` with
painted rings and pale scars, `hose` for roots with fine hairs, six leaves made as `Wing` with magenta
veins, three bones each. `panic` is a run.

**Pigeons** (1.65, pace 2.0). Exactly seven: 2, 2, 2 and the one that talks; the fifth is white. *Surprise:*
one of the bottom two faces backwards and has not been told. *Moves:* the heap sways as one, heads hold still
in space and then snap, never two at once. *Needs:* one bird built once, seven copies with their own bones and
seven different timings; feathers as short wide tufts in rows, wings folded as a second mesh for
`scatter`; oil-green and violet throats. Count beaks in black at 100 pixels.

**Frost** (2.05, pace 1.5). A big bent back, long arms, small deep face with two yellow lights. It hides a
limp. *Surprise:* things are frozen into it: a fish finger, three peas, one mitten. *Moves:* slow heave,
stiff left knee, chips that settle after each step. *Needs:* the tufts of the Moth turned to icicles:
`_glass`, three-sided, pale blue ends over a dark blue inside, hanging straight down whatever the limb does;
hoar as white edges. Worst for reading in the floor: give it one dark hole, the face. `stamp`.

**Statue** (2.1 with its plinth, pace 1.15). Marble in a held pose, weight on one leg, one arm raised and
ending too soon. *Surprise:* it walks by rocking its own plinth from corner to corner, and looks at you only
between steps. *Moves:* never in between: hold, hold, new pose; dust, no breath. *Needs:* carved cloth
(`art/people` folds, one colour), veins and gold-mended cracks along the breaks, moss where rain would
sit, an empty nest. Stepped keys, no springs at all. `freeze` is 15 s of true stillness.

**Fossil** (1.8 tall, 2.1 long, pace 2.2). A small two-legged hunter, level back, tail out behind as a
balance. *Surprise:* museum wire and its little label still hang from a rib, and swing. *Moves:* bird steps,
head first, tail opposite; tiny hands always busy. *Needs:* real gaps: bones as `hose` and `skin`, ribs you
see through, orange light deep in the eyes and faint inside the skull; dark brown joints, so the floor does
not turn it into noise. Fourteen bones in the tail and neck chains. `roar`.

**Signal** (2.25, pace 1.8). A red and white mast on three thin legs, an old television for a face.
*Surprise:* the face is a test card that smiles by one line when you play its song. *Moves:* legs like a
tripod being carried, one at a time; the dish searches on its own, the picture tears when it is upset.
*Needs:* crossed `hose` struts, at least 3 cm thick or they vanish; `_emit` face on its own small sheet with
eight pictures in a row; a beacon the game can blink with `glow`. `crackle`.
