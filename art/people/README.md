# People

One skeleton for everybody. The flesh, the clothes and the size differ; the bones do not.

## For the animator

Open `art/people/base.blend`: an armature named `rig` and a plain body called `body`. The same
thing for Godot is `native/assets/models/people/base.glb`. Customers' own files carry the same
bones and no actions.

- **Rest pose:** standing, arms 42° out from the sides, elbows a little bent, palms to the
  thighs, feet flat on `z = 0`. Faces `-Y`. The figure's left is `+x`, bones end `_l`.
- **Names:** MPFB's `game_engine` set, all 53. `Root` (never moves), `pelvis`, `spine_01`
  `spine_02` `spine_03`, `neck_01`, `head`, then for each side `clavicle` `upperarm` `lowerarm`
  `hand`, `thumb_01..03` `index_01..03` `middle` `ring` `pinky`, `thigh` `calf` `foot` `ball`.
- **Three more that carry no flesh:** `grip_l` and `grip_r`, in the middle of the closed fist: Y runs
  up out of the fist past the thumb, Z points away along the fingers. `crown`, on top of the
  head: Y up, Z forward.
- **Rotation mode** is XYZ on every bone, and one rule covers every joint:

| Turn about its own | does this |
| --- | --- |
| **+X** | **bends the joint the way it bends**: spine and head forward, arm and leg forward, elbow, knee, fingers and thumb closed, wrist towards the palm, toes up, shoulder up |
| +Z | left arm or leg out sideways (right: −Z). Spine and head tip to the figure's right |
| +Y | left arm or leg turns inwards (right: −Y). Spine and head turn to the figure's left |

So a pose copies from left to right by keeping X and changing the sign of Y and Z. Blender's own
*paste flipped* does the same.

| Joint | Height | | Length | |
| --- | --- | --- | --- | --- |
| Top of the head | 1.595 | | Upper arm | 0.218 |
| Eyes, mouth, chin | 1.452, 1.345, 1.283 | | Forearm | 0.190 |
| Head turns at | 1.332 | | Hand, wrist to fingertip | 0.19 |
| Shoulder joint (0.18 from the middle) | 1.178 | | Thigh | 0.340 |
| Hip joint (0.09 from the middle) | 0.765 | | Shin | 0.338 |
| Knee, ankle, ball of the foot | 0.425, 0.088, 0.028 | | Foot, heel to toe | 0.27 |

The ankle allows for a sole about 0.02 thick, so shoes touch the floor at 0. Taller and shorter
people are the same skeleton scaled as a whole; scale stride and hip movement with it.

`rig.py` has test poses (`R.POSES`) and `R.reach()`, which closes a hand round something at a
given place and angle. `R.grip_pole()` uses it to put both hands on a mop. Borrow either.

## Making somebody

All of it is plain Python with numpy and scipy, about 25 seconds a person, straight into
`native/assets/models/people/`. Blender is needed for the two base files only. Afterwards run
`python tools/native/gd.py import`.

| Who | How |
| --- | --- |
| The clerk, with the apron as an object of its own | `python art/people/clerk.py` |
| The Moth, three faces | `python art/people/moth.py` |
| The other seven regulars, three faces each | `python art/people/cast.py reservoir frost:2 all` |
| The four who come back to talk, and the lorry driver | `python art/people/folk.py` |
| Strangers, by number | `python art/people/strangers.py 1-16`. Any number more works, and the game takes as many as there are |
| What the regulars hand back | `python art/people/keepsakes.py`, after the clerk |
| Everything the player can choose to wear, and `native/data/looks.json` with its names and prices | `python art/people/wardrobe.py`, after the clerk (`… wardrobe.py data`: only the list) |

A new person is a page of code like those in `cast.py`: say what they wear from the inside out
(`tailor.py`), then give the colours (`colour.py`).

    p = tailor.Somebody('plain')            # slight heavy broad old, and lumps for what is folded away
    p.shoes('laced'); p.trousers(hidden=.40)
    p.top('coat', hem=.26, ...); p.inside(); p.fold_collar(); p.buttons((3, 6, 9))
    p.head('round'); p.hair('bob'); p.hands()
    colour.paint(p, dict(coat='#4d5a4c', trousers='#2c313a', shoes='#33241a', skin='#d39e74', hair='#2a211d'), 'person_17')

## How clothes are made, and why

Three ways were tried on one coat. A jacket of MakeHuman's own, made longer and wider, still looked
like a slim suit blown up. The bare pattern set round the body looked like what the owner had
complained about: a tube. What stayed is what a tailor does: a flat pattern a little bigger than the
body (`cut.py`), hung on the body as it stands by a small cloth solver (`cloth.py`, the inner loop in
`hang.mjs` for speed), then reduced to a coarse mesh that keeps the big folds; the small ones are
measured from the fine cloth and painted. Everything sewn on (collars, cuffs, pockets, linings, `sew.py`)
finds its place on the cloth by row and column.

- **Little pokes through in motion**, because coat and trousers are carried by the same bones: `cloth.tails`
  gives each half of a coat to the leg on its side. `ride.py` counts where a leg still comes through, in
  every one of the animator's actions; deep crouches still show a point or two.
- **Whatever hides something is cut over it**, so each garment is right with whatever is underneath.
- **A coat hangs down further than it was cut.** `hem` is where it ends; the pattern is made shorter by itself.

## Rules the game relies on

- Front `-Y`, origin on the floor, the armature `rig` with the bones above.
- `eyes_cut` and `mouth_cut` are sheets of small cells, the same for everybody (`faces.py`); the game
  changes a face by moving the picture by whole cells.
- A material whose name ends in `_wet` shines.
- The apron's cloth is grey on `tint_apron`; its colour is `albedo` on that material.
- `people/frost_2.glb` is Frost's second face, `people/fossil_shirt_2.glb` the second Fossil after its coat went back.
  A stranger is `people/person_N.glb`.
- `people/keepsake_<species>.glb`: what has weights bends with the clerk, `hung_<bone>` hangs straight down.
- What only one regular wears, and what no stranger ever does, is in `docs/native/CHARACTER_ROSTER.md`.
  Nobody's clothes may say more than that.

## Looking

    python art/people/peek.py moth out.png                    six sides in false colours, one second, no Godot
    python tools/native/gd.py shot res://dev/viewer.tscn --model native/assets/models/people/frost.glb --view turn --anim wait --out x.png
    python tools/native/gd.py shot res://dev/anim.tscn --scene walk --who frost --n 6 --out x.png
    python tools/native/gd.py shot res://dev/world.tscn --keepsakes --turn 180 --out x.png

Judge at the size of play: a person is about 100 dots high and a face 16 wide, seen from above, from
their left and from behind. Shoulders, hem and hat first.

## Files

| File | What |
| --- | --- |
| `flesh.py`, `builds/*.npz` | The skeleton, and MakeHuman bodies carried over to it. `get_builds.py` made them, the only thing here that needs the add-on |
| `rig.py`, `base.py`, `lay.py` | The skeleton in Blender, test poses, and the two base files |
| `cut.py`, `cloth.py`, `hang.mjs`, `sew.py` | Patterns, hanging, everything sewn on |
| `tailor.py`, `colour.py` | Whole garments in one call each, and their paint |
| `heads.py`, `faces.py`, `hair.py`, `hats.py`, `shoes.py` | What the names say |
| `dress.py` | Lays out, measures and paints one picture for a person; writes the .glb |
| `cast.py`, `folk.py`, `clerk.py`, `moth.py`, `strangers.py`, `keepsakes.py` | Who there is |
| `wardrobe_cut.py`, `wardrobe.py` | The clerk's wardrobe: cutting it, and painting, pricing and writing it. The game puts it on in `native/view/guests/wardrobe.gd` |
| `peek.py`, `moves.py`, `ride.py` | Looking, posing in the animator's actions, counting what comes through |
