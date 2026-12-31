# True forms: how they are made

The Moth is the first and sets the standard; Reservoir shows how water is done. Copy the two files of
the nearest one and change them. What each creature *is*, in facts:
[SUPERNATURAL_IDENTITIES.md](../../docs/native/SUPERNATURAL_IDENTITIES.md).

```
python art/creatures/show.py moth look.jpg floor                         in the floor, no Blender, a minute
python art/creatures/show.py moth look.jpg strip wait 13 counter+-90     an action, frame by frame
python art/creatures/show.py moth look.jpg close head | sides | sheet | looks wait 0
python tools/native/bl.py art/creatures/build.py moth review             the .glb, the other looks, the .blend
python tools/native/gd.py shot C:/.../art/creatures/floor.tscn --model native/assets/models/creatures/moth.glb \
       --anim wait --turn -45 --turn -90 --at 0 --wet 0 --wet 1 --look 2 --out look.png      the game's own light
```

`flesh.py` shapes · `coat.py` paint · `motion.py` movement · `look.py` the preview's camera and light ·
`<name>.py` one creature · `<name>_acts.py` how it moves.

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
  thin arms say nothing: use what is big. A step is as long as the rules' print (`grime.ts`, GAIT).

## What the game reads
Bones `hips chest neck head`, `leg_l_1..3`, `leg_r_1..3`, `hold`. Endings of the material names. On the node
`rig`, `actions`: seconds, loop, marks, stride, down. **Another of the same kind** (F-24) is the same model with
other sheets: `<name>_2.png` with `<name>_2_light.png`, and 3. `wear()` at the end of `floor.gd` is all it takes.

## The other seven
Each may carry what it will hand back, as a mesh of its own, so the game can take it away that night: the
Moth has a red thread round one hand (`wool`).

**Reservoir** (made). It stands as anybody stands who carries somebody: one hand in the small of its back, one
over the belly, because Alan lives there. A lily grows up through it for a spine; the leaf is its hat.
*Surprise:* in its foot is the drowned church, with one window lit. It walks like a full bowl, the top quite still.

**Pigeons.** 2, 2, 2, 1, the fifth white, fourteen pink feet. *Surprise:* the fourth is asleep. The heap sways as
one; heads hold still in space, then snap, never two at once. One bird built once, seven sets of bones and
timings; open wings as a second pair for `scatter`. Count them in black at 100 pixels.

**Signal.** A lattice mast on three legs with a television for a head. Seen from the side, so its picture
lights its own arms: that is the surprise. Moves like a tripod being carried, one leg at a time; the dish
searches by itself. Struts at least 3 cm thick or they vanish; a small sheet of eight pictures.

**Statue.** Plinth, folds, gold mends; nearest to us the left arm that ends at the wrist. *Surprise:* bare toes
over the edge of the plinth, curled. Never in between: a pose, held, then another; walks corner by corner.
`nets()` for the folds, moss where rain would sit, stepped keys and no springs.

**Fossil.** A small hunter, back level, tail out behind. *Surprise:* the museum's label swings on its wire and it
keeps reading it. Like a bird, head first, tail opposite, tiny hands always busy. Real gaps: ribs of `hose` you
see through, dark joints, embers deep in the skull, nine bones in the tail.

**Frost.** Bent back, long arms, one dark hollow with two yellow lights, all else pale. *Surprise:* what is
frozen in: a fish finger, four peas, deep in the chest green mittens. Slow heaves, one bad knee, chips settling
after each step. Reservoir's skins turned to ice, icicles straight down whatever the limb does.

**Beetroot.** A heavy bulb on two thin roots, the tap root dragging. *Surprise:* a spade once took a slice off its
left hip and the rings show: its eye spot. Knees together, leaves half a second late, leaning to any lamp.
One fat `nets()` body with painted scars, `hose` for roots, eight leaves made as `Wing` with pink veins.
