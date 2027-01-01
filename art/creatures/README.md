# True forms: how they are made

All eight are made. To make another, copy the two files of the nearest one and change them: the Moth for
fur and wings, Reservoir for water, Frost for ice, Beetroot for one smooth body, Signal for tubes, Pigeons
for several in one, Statue for cloth and stone, Fossil for bones. What each creature *is*, in facts:
[SUPERNATURAL_IDENTITIES.md](../../docs/native/SUPERNATURAL_IDENTITIES.md).

```
python art/creatures/show.py moth look.jpg floor                         in the floor, no Blender, a minute
python art/creatures/show.py moth look.jpg strip wait 13 counter+-90     an action, frame by frame
python art/creatures/show.py moth look.jpg close head | sides | sheet | looks wait 0
python tools/native/bl.py art/creatures/build.py moth review             the .glb, the other looks, the .blend
python tools/native/gd.py shot C:/.../art/creatures/floor.tscn --model native/assets/models/creatures/moth.glb \
       --anim wait --turn -45 --turn -90 --at 0 --wet 0 --wet 1 --look 2 --out look.png      the game's own light
```

`flesh.py` shapes · `coat.py` paint · `motion.py` movement · `gait.py` feet, hands, hips and what dangles ·
`look.py` the preview's camera and light · `<name>.py` one creature · `<name>_acts.py` how it moves. Signal
is in `mast.py`: Python has a `signal` of its own.

## The order that works
1. **Find the view that decides.** At the counter they face anything from −45 to −90: you see the left
   side, from under the floor, upside down, 100 pixels tall. Whatever stands up between that eye and a
   thing hides it. I posed for one heading only and had to do it twice.
2. A black shape at 100 pixels from four headings. Nothing else until it has a name.
3. The pose. Two wings, two antennae, two arms held alike hide each other: hold them unlike.
4. Colour in big fields, the head another colour than what is round it. Then bones and actions. Then
   what only the floor sees: chin, palms, soles.
5. Into Godot before the details: light, mirror and puppet each had a surprise.

## The parts
- **Fur** (Moth): strips 11 to 14 cm, ridged and bent, in rows up to half a row out of place. The paint cuts
  their ends into locks three texels wide, each ending in ochre, which holds the outline against a pale
  reflection. *Did not work:* modelled points (an artichoke), even rows (roof tiles), dark skin beneath (the
  coat went brown).
- **Wings**: a fan of curved veins with skin between, two faces at the root, one at the edge, the last rows
  half see-through and lit from inside. A tear is one cell that stops early. The pattern is measured from
  the worn edge and the nearest vein. *Did not work:* `_wet` for glinting scales: a grey wing.
- **Water** (Reservoir): nothing is see-through. `nets()` turns a formula into a skin, `clothe(inside=True)`
  keeps only its *far* side, as you see the back of a bowl. Four skins inside each other: thin water shows the
  outer, bright ones, thick water the inner, dark ones. What swims in it is simply in front. On the near side
  there is only the light that sits on it, cut out. All of it is opaque, so it sorts, marks itself as somebody
  and holds in the mirror. *Does not work:* `_glass`. The floor marks people by negative colours, and
  blending those with what is behind them leaves dark holes. *Nor:* normals that look at the shopfront. Everything has a faint sheen that
  turns black and navy grey down there; what must stay dark looks up, or away.
- **Eyes**: one dull dome with painted lights, one above, a smaller one below the middle for the floor.
- **Own light**: a second sheet and an `_emit` tag, a tenth to two thirds of the colour. Fur answers warm at
  its tips and plum where little air gets in. Without it everything is khaki down there.
- **Bones**: five to an antenna or tail, three to a wing or limb. Only the first is told what to do, the rest
  follow on springs. Water has none that decide: rings that swell (`a.size`, only for bones that carry no
  others), a hem of eight that creeps over the floor, a fish set down along his own path (`a.put`).
- **Actions**: formulas over time. A loop closes by itself, a one-off starts and ends as frame 0 of `idle`,
  something never stops. Keep springs well above or below the rate of the steps, or they ring. At 100 pixels
  thin arms say nothing: use what is big. A step is as long as the rules' print (`grime.ts`, GAIT). Half of every
  look comes from the hips. A bone that grows evenly (`own_size`) may lean; one that grows more one way may not.
- **What hides what**: seen from 35 degrees, a thing one hand nearer to the eye stands most of a hand higher in the
  picture. Two legs side by side become one: put one foot before the other.

## What the game reads
Bones `hips chest neck head`, `leg_l_1..3`, `leg_r_1..3`, `hold`. Endings of the material names. On the node
`rig`, `actions`: seconds, loop, marks, stride, down. **Another of the same kind** (F-24) is the same model with
other sheets: `<name>_2.png` with `<name>_2_light.png`, and 3. `wear()` at the end of `floor.gd` is all it takes. In
the code a kind is a line of colours (`DEEPS`, `REDS` ...), for the Pigeons another order of the seven.
Each may carry what it will hand back as a mesh of its own, so the game can take it away that night: `wool`
(Moth), `mittens` (Frost), `purse` (Pigeons), `watch` (Statue).

## The other seven, and what each taught
**Reservoir.** It stands as anybody stands who carries somebody: one hand in the small of its back, one over the
belly, because Alan lives there. *Surprise:* in its foot is the drowned church, one window lit. It walks like a
full bowl, the top quite still.

**Frost.** Bent back, long arms, one dark hollow with two yellow lights. *Surprise:* a fish finger, four peas and
green mittens frozen in. The two sides must not mirror (`Two`), or ice looks cast in a mould. Icicles hang straight
down whatever the limb does: their bones are turned back upright in every frame.

**Beetroot.** A heavy bulb on two thin roots. *Surprise:* a spade once took a slice off its left hip and the rings
show. Everything that touches the body melts into it, so limbs may only melt near their root, or the paint streaks.
Leaves half a second late, leaning to any lamp.

**Signal.** A lattice mast on three legs, a television for a head: seen from the side its picture lights its own
arms. Struts thinner than 3 cm vanish. Nine pictures on one small sheet; each is a face of its own on a bone that
is either full size or nothing.

**Pigeons.** 2, 2, 2, 1, the fifth white, fourteen pink feet. *Surprise:* the fourth is asleep. One bird built once,
seven sets of bones and timings; heads hold still in space, then snap, never two at once. Open wings are a second
pair that is nothing until `scatter`, and then they really fly.

**Statue.** An empty box of a plinth, folds, gold mends, and the left arm ends at the wrist. *Surprise:* bare toes
over the edge. Sixteen poses in a table, held, then the next: no curve anywhere, only the watch still swings.
Folds are a formula round the body (`nets()`), deep enough to be seen at 100 pixels: half a hand.

**Fossil.** A small hunter, back level, tail out behind. *Surprise:* it keeps reading the museum's card. Every bone
is laid by hand and belongs to one joint, so nothing bends that is bone; joints are painted two shades darker than
the shafts, or it all runs together. Springs in the tail only at half strength: at full strength it curls like a cat's.

## The four who want to talk (one of each)
**The N2** (`oldbus`). Stands on its back wheels, roof for a back, seats lit inside. Blinds and lamps are parts; a lamp
that is shown burns. Lettering on a 35 degree slant needs strokes of 3 texels, or four words look like one.

**The lighthouse.** All but still: the lamp turns inside the head, the iron arm does the talking. `beam` is the light and
its two blades; under it the lens is dark, so hiding it is enough. `knock` is one knock, for real Morse.

**The notice** (`poster`). The picture from the wall (`cat()` in `art/shop/signs.py`), six times as large: change one,
change both. Flat things vanish from the side, so it stands turned towards the counter and walks edge first.

**Ditto.** The clerk's apron from memory: strings that rise, a hem some squares short, the floor for a lining.

Parts that are off until the game wants them stand in `NOTES['hidden']` of the module and arrive as `hidden` on `rig`.
New in `flesh.py`: `grid` (rows of points), `both` (paper, cloth), `ring`/`sides` (boxes); in `coat.py`: `stamp` (print).
