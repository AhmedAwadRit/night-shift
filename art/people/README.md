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

## Files

| File | What |
| --- | --- |
| `flesh.py` | The skeleton, and MakeHuman bodies carried over to it bone by bone. Plain numpy |
| `builds/*.npz` | Those bodies: `plain slight heavy broad old`. Made by `get_builds.py`, the only thing here that needs the add-on |
| `rig.py` | The skeleton in Blender, skin weights, test poses, pose sheets |
| `heads.py` | Heads with eyes and mouth sealed, ready to be painted on |
| `quick.py` | A look at a shape in a second, without Blender |
| `base.py` | Makes the two base files |
