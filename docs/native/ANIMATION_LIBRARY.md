# Animation library

What every action is called, what is in it, and how anybody is shown and moved.

## How it works

- The game moves everybody through one thing: **`Body`** (`native/view/bodies/body.gd`). How to
  use it is written at its top. Nothing else plays actions, places feet or moves faces.
- **People** share one skeleton and one library, `native/assets/anim/human.glb`: an armature
  named `rig` with one action per name below. Nobody else's `.glb` carries human actions.
- **Creatures** each have their own skeleton and carry their own actions in their own file.
- Actions are made at 30 frames a second, in place (the root never travels). Loops end exactly
  where they began. One-shots begin and end near `idle`, or in `hold` if they leave something in
  the hands or start with something there.
- They are **shown** in steps, `Body.steps` a second (15), everybody a little out of time with
  everybody else. Positions in the world stay smooth, and a foot on the floor stays where it was
  put: the leg is bent to suit in every frame.
- How one particular customer stands and moves (stoop, sway, pace, fidgets, the face when
  nothing is the matter) is not in the library. It is plain numbers in
  `native/view/bodies/manner.gd`.
- If there is no such action yet, the nearest there is gets played. The list is `INSTEAD` in
  `native/view/bodies/actions.gd`.

## The clerk

| Loops | One-shots |
| --- | --- |
| `idle` `idle_tired` `walk` `run` `mop` `mop_walk` | `take` `take_low` `take_high` `put` `give` `inspect` `scan` `till` `coin` `receipt` `fridge` `lift` `set_down` `tube` `salt` `look_down` `apron` `watch` `yawn` `look_round` `startle` `wave` `clock_in` `clock_out` |

Upper-body poses laid over walking and standing: `hold` (one thing, on both palms), `hold_two`
(one on each), `crate` (a box against the belly), `basket` (from the left hand).

## Customers in their coats

| Loops | One-shots |
| --- | --- |
| `idle` `walk` `wait` `browse` `talk` `tap` `worry` `sit` | `ask` `accept` `reject` `pay` `pick` `happy` `upset` `watch` `look_bus` `look_down` `adjust` `startle` `alight` `board` `bye` |

## Creatures

Needed by all: `idle` `walk` `wait` `accept` `happy` `upset` `startle`, and `own`: a few
seconds of the life it has whether or not anybody is looking. Then whatever its scene in
the shop needs, named after what it does (`flutter`, `spill`, `scatter`, `freeze`…).

`Body` finds its way about a creature by the names of its bones, so please keep to these: `hips`,
`chest`, `neck`, `head`; legs `leg_l_1` (thigh) `leg_l_2` (shin) `leg_l_3` (foot), and the same
with `r`; `hold`, where something it carries sits. With them it gets planted feet, looking about
and carrying for nothing. Without them it still plays its actions.

## What exists

<!-- actions -->
| Action | Seconds | | Marks | The place it is made for |
| --- | --- | --- | --- | --- |
| `idle` | 7.2 | loop |  |  |
| `wait` | 6.4 | loop |  |  |
| `mop` | 1.4 | loop |  |  |
| `mop_walk` | 0.7 | loop | `step_l` 0 `step_r` 0.35 |  |
| `walk` | 0.8 | loop | `step_l` 0 `step_r` 0.4 |  |
| `run` | 0.6 | loop | `step_l` 0 `step_r` 0.3 |  |
| `hold` | 2.4 | upper body |  |  |
| `hold_two` | 2.4 | upper body |  |  |
| `crate` | 2 | upper body |  |  |
| `carved` | 0.4 | upper body |  |  |
| `basket` | 3 | upper body |  |  |
| `take` | 0.72 |  | `touch` 0.2 `held` 0.46 | -0.045, 0.665, 0.74 |
| `give` | 0.95 |  | `release` 0.37 | 0, 1.03, 0.765 |
| `put` | 0.8 |  | `release` 0.2 | -0.045, 0.665, 0.74 |
| `take_low` | 0.92 |  | `touch` 0.24 `held` 0.56 | -0.05, 0.235, 0.695 |
| `take_high` | 1.05 |  | `touch` 0.26 `held` 0.56 | -0.04, 1.45, 0.698 |
| `scan` | 0.95 |  | `beep` 0.36 | -0.07, 1.064, 0.591 |
| `till` | 1.45 |  | `key` 0.22 0.34 0.6 `drawer` 0.63 `shut` 1.02 | 0.17, 1.12, 0.6 |
| `look_down` | 2.6 |  | `look` 0.42 |  |
| `talk` | 2.6 | loop |  |  |
| `ask` | 1.9 |  | `point` 0.46 |  |
| `accept` | 1.7 |  | `touch` 0.5 `held` 0.92 | -0.44, 1.005, 0.635 |
| `pay` | 1.85 |  | `pocket` 0.26 `touch` 1.06 | -0.42, 1.062, 0.56 |
| `happy` | 2.2 |  | `up` 0.4 0.76 |  |
| `upset` | 2.7 |  | `sigh` 0.52 |  |
<!-- /actions -->

**The place it is made for** is where the thing stands (the middle of its base), or for `till` and
`pay` where the finger or the money comes down: metres to the figure's left, up, and ahead of
it. `act("take", place)` bends the figure to the real place, so nobody has to stand exactly
right: about 0.3 either way, and down to the floor. `take` picks `take_low` under 0.45 and
`take_high` over 1.08 by itself.

Shelves are met at 0.235 (`take_low`), 0.665 (`take`, `put`) and 1.45 (`take_high`); the counter's
top at 1.005 by a customer standing half turned, with the place 0.42 to their right and 0.56
ahead.

## Stride

<!-- stride -->
| Walk | One stride | in | so by nature | Each foot is on the floor |
| --- | --- | --- | --- | --- |
| `mop_walk` | 1.76 | 0.7 s | 2.51 a second | 56 % of the time |
| `walk` | 1.4 | 0.8 s | 1.75 a second | 61 % of the time |
| `run` | 2.46 | 0.6 s | 4.10 a second | 37 % of the time |
<!-- /stride -->

`Body.move(speed)` chooses the walk and its rate. Faster is partly longer steps and partly more
of them. A bigger or smaller person has a stride to match.

## The mop

A separate object, `Body.hold(mop, "mop")`. Its origin is the middle of the head, on the floor; the
pole goes up its +Y and is about 1.35 long. The right fist has the pole 1.16 from the head
(`grip_r`, thumb up the pole: the pole's Y is the grip's Y), the left slides on it at 0.82 to
0.89. In the game the pole goes through both fists and the head is put where that line meets
the floor, so it never lifts and never sinks. `Body.mop_head()` is that place in the world: the
wet trail follows it.

The head draws a figure of eight 0.69 wide, 0.60 ahead of the feet, once in 1.4 s standing (`mop`)
and once a stride walking (`mop_walk`). The rules wet a patch 0.42 ahead that swings 0.22 to
each side in 0.70 s; at the picture's scale the head is inside it.

## Marks

Moments inside an action that sounds, things and prints hang on. `Body.mark` is a signal with
the name.

| Mark | |
| --- | --- |
| `step_l` `step_r` | that foot lands |
| `shuffle` | a foot moved while turning on the spot (from `Body`, not from an action) |
| `touch` | the hand has reached the thing: give it to the hand now, `hold(node)` |
| `held` | it is on both palms |
| `release` | the hands let go of it: `release(world)` |
| `beep` | the code is over the glass |
| `key` `drawer` `shut` | the till: three keys, the drawer out, the drawer home |
| `pocket` `point` `look` `sigh` `up` | what it says |

They come when the pose that shows them comes, so that a foot is heard when it is seen.

### In the file

The armature `rig` has one custom property, `actions`, a piece of JSON. Creatures' files carry the
same, so there is one way to read both:

```
{"walk": {"seconds": 0.8, "loop": true, "marks": {"step_l": 0, "step_r": 0.4}, "stride": 1.4,
          "down": {"l": [0, 0.48], "r": [0.4, 0.08]}},
 "take": {"seconds": 0.72, "loop": false, "marks": {"touch": 0.2, "held": 0.46}, "at": [-0.045, 0.665, 0.74], "thing": [...]}}
```

`marks` may be one second or a list. `stride` is how far one round of a walk goes, `down` from when
to when each foot is on the floor (left out, `Body` works it out). `layer` says it is for the upper
body, `mop` that a mop belongs in the hands. `at` is the place it is made for. `thing` is where a
carried thing is, a row a frame: across, up and ahead of the point between the grips, and the
right hand's share of it (1 only the right, 0.5 both); `tilt` how far it is tipped, in degrees.

## Making them

```
python art/anim/strip.py walk mop       film strips, no Blender needed: side, front, the game's camera, play size
python art/anim/check.py                slipping feet, seams, hands, the mop's head, in numbers
python tools/native/bl.py --blend art/people/base.blend art/anim/build.py      all of them into human.blend and human.glb
python art/anim/check.py file           is what is in the .glb what was made?
python art/anim/check.py table          write the tables above anew
python tools/native/gd.py shot res://dev/anim.tscn --scene mop --who clerk --out mop.jpg        in the game, moving
python tools/native/gd.py headless res://dev/anim_check.gd base moth                            the puppet, in numbers
```

`art/anim/acts.py` is the performance: each action is a few curves for hips, chest, head, hands and
feet. `kit.py` turns them into bones: feet are planted and hands are put on what they touch, and
the joints follow. `gait.py` is what feet do in any walk.
