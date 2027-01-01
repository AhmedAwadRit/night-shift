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
- They are **shown** in steps, `Body.steps` a second, everybody a little out of time with
  everybody else. Positions in the world stay smooth, and a foot on the floor stays where it was
  put: the leg is bent to suit in every frame.
- **15 steps a second.** 12, 15, 18 and 24 were compared as strips of stills of the plain body,
  running at 4.2 and mopping; nobody has watched them side by side in motion. At 12 a running
  step gets 3.6 poses, at 15 it gets 4.5: landing, sinking, passing and rising each have one. 18
  and 24 only put more between them.
- How one particular customer stands and moves (stoop, lean, swing of the arms, how straight the
  legs are, waddle, pace, fidgets, the face when nothing is the matter) is not in the library. It
  is plain numbers in `native/view/bodies/manner.gd`.
- If there is no such action yet, the nearest there is gets played. The list is `INSTEAD` in
  `native/view/bodies/actions.gd`.

## The clerk

| Loops | One-shots |
| --- | --- |
| `idle` `idle_tired` `walk` `run` `mop` `mop_walk` | `take` `take_low` `take_high` `put` `give` `inspect` `scan` `till` `coin` `receipt` `fridge` `lift` `set_down` `tube` `salt` `look_down` `apron` `watch` `yawn` `look_round` `startle` `wave` `clock_in` `clock_out` `stock` `look_over` |

Upper-body poses laid over walking and standing: `hold` (one thing, on both palms), `hold_two`
(one on each), `crate` (a box against the belly), `basket` (from the left hand). `Body` picks one
by itself from what is in the hands. `carved` is the statue's arms while there is something to give or to take:
the left dead straight, the right held out, palm up. `carved_low` is how they are otherwise: both straight down.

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
| `give` | 0.95 |  | `release` 0.37 | 0, 1.01, 0.88 |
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
| `idle_tired` | 8 | loop |  |  |
| `browse` | 6.6 | loop |  |  |
| `tap` | 4.8 | loop |  |  |
| `worry` | 4.4 | loop |  |  |
| `sit` | 7 | loop |  |  |
| `watch` | 2.5 |  | `look` 0.42 |  |
| `look_bus` | 2.7 |  | `look` 0.5 |  |
| `adjust` | 2.1 |  |  |  |
| `startle` | 1.9 |  | `up` 0.09 |  |
| `yawn` | 3.2 |  |  |  |
| `look_round` | 2.9 |  | `look` 0.42 |  |
| `pick` | 1.3 |  | `touch` 0.2 `held` 0.46 | -0.045, 0.665, 0.74 |
| `reject` | 1.8 |  |  |  |
| `bye` | 1.7 |  |  |  |
| `alight` | 1.5 |  | `step_l` 0.43 |  |
| `board` | 1.3 |  | `step_r` 0.44 |  |
| `inspect` | 2.4 |  | `look` 0.42 |  |
| `coin` | 1.5 |  | `touch` 0.3 `held` 0.7 `drawer` 1 | -0.1, 1.035, 0.6 |
| `receipt` | 1.4 |  | `touch` 0.24 `release` 0.96 | 0.09, 1.19, 0.49 |
| `fridge` | 1.5 |  | `open` 0.22 `touch` 0.56 `held` 1.1 | -0.045, 0.995, 0.775 |
| `lift` | 1.5 |  | `touch` 0.42 `held` 1.1 | 0, 0.235, 0.42 |
| `set_down` | 1.6 |  | `release` 0.46 | 0, 0.235, 0.42 |
| `tube` | 1.5 |  | `touch` 0.44 0.78 | -0.1, 1.7, 0.26 |
| `salt` | 1.7 |  | `release` 0.38 1.06 |  |
| `apron` | 1.9 |  |  |  |
| `wave` | 2.4 |  | `up` 0.42 |  |
| `clock_in` | 1.8 |  | `touch` 0.54 `key` 0.86 | -0.06, 1.22, 0.52 |
| `clock_out` | 2.1 |  | `touch` 0.54 `key` 0.84 | -0.06, 1.22, 0.52 |
| `label` | 2.8 |  | `touch` 0.5 `held` 1.95 | -0.05, 0.98, 0.62 |
| `turn_over` | 2.9 |  | `touch` 0.4 `held` 2.1 | -0.06, 1, 0.62 |
| `price` | 2.6 |  |  |  |
| `look_bus_r` | 2.7 |  | `look` 0.5 |  |
| `sigh` | 2.3 |  | `sigh` 0.8 |  |
| `hail` | 2.1 |  | `up` 0.4 |  |
| `bell` | 2.4 |  | `touch` 0.6 `held` 1.4 | 0.42, 1.08, 0.46 |
| `knock` | 1.8 |  | `touch` 0.42 `held` 0.82 | -0.08, 1.08, 0.52 |
| `stand_light` | 5.6 | loop |  |  |
| `stand_full` | 6.8 | loop |  |  |
| `stand_small` | 4.2 | loop |  |  |
| `stand_perch` | 7.6 | loop |  |  |
| `stand_wide` | 7 | loop |  |  |
| `stand_still` | 10 | loop |  |  |
| `stand_kept` | 5.2 | loop |  |  |
| `stand_beat` | 4 | loop |  |  |
| `hair` | 3.2 |  |  |  |
| `belly` | 3.4 |  |  |  |
| `bask` | 3.6 |  |  |  |
| `ruffle` | 2.4 |  |  |  |
| `side` | 3.3 |  |  |  |
| `profile` | 4.2 |  |  |  |
| `card` | 3.6 |  |  |  |
| `tune` | 3.6 |  |  |  |
| `stock` | 1.02 |  | `touch` 0.14 `held` 0.9 | -0.06, 0.9, 0.62 |
| `look_over` | 3 |  |  |  |
| `knuckle` | 1.1 |  | `touch` 0.4 `held` 0.62 | -0.07, 1.08, 0.52 |
| `carved_low` | 0.4 | upper body |  |  |
| `shrug` | 1.9 |  |  |  |
| `huff` | 2.7 |  |  |  |
| `deflate` | 2.6 |  |  |  |
| `back` | 2.9 |  |  |  |
| `pockets` | 2.7 |  |  |  |
| `warm` | 2.9 |  |  |  |
| `rock` | 3 |  |  |  |
| `nails` | 3.1 |  |  |  |
| `hitch` | 2.3 |  |  |  |
| `neck` | 3.2 |  |  |  |
| `coins` | 3.2 |  |  |  |
| `cough` | 3.3 |  |  |  |
| `sweep` | 4.4 |  |  |  |
| `smooth` | 3 |  |  |  |
<!-- /actions -->

Every name in the tables is made. Who asks for them: the World on events, `guest_view.gd` on what the
rules say a guest is doing, `clerk_view.gd` for the clerk's till, crate and clock, and for everything
nobody asked for `native/view/bodies/habits.gd`:

- At a shelf `label` `turn_over` `price`, a look at the till or the bus, from the guest's own list
  (`shelf` in `manner.gd`). A hand never stays behind when they walk on.
- At the counter and while stuck, their `fidgets`. The longer it takes, the more of `tap` `watch`
  `look_bus` `sigh`; sooner for whoever nobody has spoken to yet. `hail` is the raised hand. Then they ring:
  `bell` if the bell is within 1.12 of them, to their left, and else `knock`. Where it stands now (0.88 to the
  side and 0.85 ahead of the last place) nobody reaches it, so everybody knocks.
- Refused once: `reject`. After that, and whenever it is not to be had or has taken too long, their own
  `let_down` from `manner.gd`, out of `upset` `sigh` `shrug` `huff` `deflate`. The floor does its `upset`. When it gets too much for somebody, everybody near jumps,
  each in their own time.
- Each guest has a start, a pace and an order of their own, from their own number.
- Each stranger has a habit of their own too (`own`): `back` `pockets` `warm` `rock` `nails` `hitch` `neck` `coins`,
  by the number of their face. So have those who come back to talk: Cardigan `cough`, Taps `sweep`, Anyone `smooth`.
  Ditto has the clerk's (`echo`): what the clerk does, Ditto does half a second to a second later.
- Listened to, they `talk` for as long as what they say takes to read, nod at what does them good, and are let down by
  what does not (`guest_view.gd`, `_converse`).
- Taps: `knuckle`, one knock a sign. `Body.stay` holds it up at 0.27 and down at 0.41 for as long as the sign is, with
  `world.hear({e: "tap", down})`, which is also when it is heard; the lighthouse does the same with its `knock`.
- Each of the eight regulars has a loop to stand in (`stand_…`) and one gesture that is only theirs. The
  reflection stands its own way and does its `own` at the same moment.

| | Stands | Gesture |
| --- | --- | --- |
| moth | `stand_light` | `hair` |
| reservoir | `stand_full` | `belly` |
| beetroot | `stand_small` | `bask` |
| pigeons | `stand_perch` | `ruffle` |
| frost | `stand_wide` | `side` |
| statue | `stand_still` | `profile` |
| fossil | `stand_kept` | `card` |
| signal | `stand_beat` | `tune` |

`sit` is for a bench 0.46 high, with the figure's own place in the middle of the seat.

**The place it is made for** is where the thing stands (the middle of its base), or for `till` and
`pay` where the finger or the money comes down: metres to the figure's left, up, and ahead of
it. `act("take", place)` bends the figure to the real place, so nobody has to stand exactly
right: about 0.3 either way, and down to the floor. `take` and `pick` choose `take_low` under 0.45
and `take_high` over 1.08 by themselves.

Over a counter nobody gets further than 0.94, because it comes up to their chests. A thing given to
a place beyond that is let go of there; let it slide or fly the rest of the way.

Shelves are met at 0.235 (`take_low`), 0.665 (`take`, `put`) and 1.45 (`take_high`); the counter's
top at 1.005 by a customer standing half turned, with the place 0.42 to their right and 0.56
ahead.

## Things in the hands

`hold(node)` and the rest happens by itself. One thing lies on both palms; two on one each; a third
between them. They stand on the middle of their base, wherever their origin is, and face away from
whoever has them. The last one is the one that goes next: it is shown full size and the others at
0.84, as in the browser version. `act("give", place, node)` or `release(world, node)` for a
particular one. The scale a thing came with is given back to it when it is let go.

A box (`hold(box, "crate")`) has a handle for each hand, and only `lift` and `set_down` take it along (`both` in their
notes). Anything else done meanwhile is done with the right hand, the box on the left arm: `stock` fills a shelf out of it.

**From hand to hand over the counter.** Looked at in the game's picture with the clerk and Moth, as
far as `held`; `pay` after it only on the plain body:

| Seconds | |
| --- | --- |
| 0 | `clerk.act("give", place)` and `customer.act("accept", place)`, both at once |
| 0.37 | the clerk's `release`: the thing slides on over the counter, or flies |
| 0.50 | the customer's `touch`: `customer.hold(thing)` |
| 0.92 | their `held`: it is theirs, on both palms |
| from 1.8 | `pay`, with the hand on the counter 1.06 later; then `happy` |

`till` is for a clerk who stands at the till: from the first serving place, turned towards it.

## Stride

<!-- stride -->
| Walk | One stride | in | so by nature | Each foot is on the floor |
| --- | --- | --- | --- | --- |
| `mop_walk` | 1.76 | 0.7 s | 2.51 a second | 56 % of the time |
| `walk` | 1.4 | 0.8 s | 1.75 a second | 61 % of the time |
| `run` | 2.46 | 0.6 s | 4.10 a second | 37 % of the time |
<!-- /stride -->

`Body.move(speed)` chooses the walk and its rate. Faster is partly longer steps and partly more
of them. A bigger or smaller person has a stride to match. In a bend the steps get shorter, and a
foot turns on the spot where it stands before the leg would be twisted off it.

**How well the feet hold.** `anim_night.gd` lets the bot play a real night and watches every sole
near the floor (12 thousandths of a unit or lower), whatever the puppet itself believes. A drawn
pixel is 16 thousandths. Night 6, seed 3, the first 200 s:

| | soles put down | slid over a pixel | over three | usual | worst |
| --- | --- | --- | --- | --- | --- |
| before | 2,225 | 800 | 719 | | 1,432 |
| now | 2,289 | 39 | 13 | under 4 | 168 |

What is left is nearly all in sharp turns at a run. Another night (9, seed 5) has 66 of 3,611, and
with everybody made to help with the mop 1 of about 1,200 soles on a mopping spot. The coats and people
are watched, not what the floor shows of them: Frost's ice and Moth's reflection step less exactly.
How it is done: a foot that comes down during a held pose is down for all of it; one in the air is
never lower than its action has it; whoever leans takes the hips along and not the feet; and a foot
in the wrong place is picked up and put down, never pulled.

## The mop

A separate object, `Body.hold(mop, "mop")`. Its origin is the middle of the head, on the floor; the
pole goes up its +Y and is about 1.35 long. The right fist has the pole 1.06 from the head
(`grip_r`, thumb up the pole: the pole's Y is the grip's Y), the left slides on it at 0.79 to
0.94. In the game the pole goes through both fists and the head is put where that line meets
the floor, so it never lifts and never sinks. `Body.mop_head()` is that place in the world: the
wet trail follows it.

The head draws a figure of eight 0.69 wide, 0.60 ahead of the feet, once in 1.4 s standing (`mop`)
and once a stride walking (`mop_walk`). The rules wet a patch 0.42 ahead that swings 0.22 to
each side in 0.70 s; at the picture's scale the head is inside it.

## On and off the bus

The rules know a point beside the bus and straight lines to the shop's door. `native/view/bodies/bus_step.gd`
says where somebody is drawn meanwhile: down the middle between the open leaves, over the bus's two
real steps (less what it kneels), and 0.57 further in than the rules have them by the time these let
the doors shut. It changes no guest and no timing. `guest_view.gd` asks it whenever somebody is
between the shop's door and the bus, and tells the body with `Body.lead()`, which also lets each foot
find its own step. The reflection goes the same way, whether or not there is a coat on it.

`anim_night.gd --bus` plays a night and measures the skin of everybody near the doors against the
leaves where they are, the posts and the steps. The leaves leave 0.44 to each side. The coats fit; the
creatures below the floor do not (up to 0.88 from the middle, with their arms), so out there a sleeve of Frost's
or a wing of Moth's still goes through the reflected door.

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
| `open` | the fridge's door gives |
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
python tools/native/gd.py headless res://dev/anim_night.gd --night 6 --seed 3                  whose feet slide in a real night, and doing what
python tools/native/gd.py headless res://dev/anim_night.gd --bus --night 9 --seed 5            who touches the doors of the bus
```

The quick way to look at the puppet, half a minute and no turn at the graphics card: write down
every pose, then draw them from any side. `--plain` puts everybody on the plain body with their
own manner, for as long as they have no model.

```
python tools/native/gd.py headless res://dev/anim_dump.gd --dump --plain --scene parade --out DIR/{scene}.json
python art/anim/watch.py DIR/parade.json out.jpg who=all view=0,0
```

Elbows are the weakest part of the bodies: keep them over 60 degrees (180 is straight) where it can
be done. `alight`, `look_bus`, `salt`,
`mop_walk` and `mop` go down to between 43 and 50 for a moment.

`art/anim/acts.py` and `more.py` are the performance: each action is a few curves for hips, chest, head, hands and
feet. `kit.py` turns them into bones: feet are planted and hands are put on what they touch, and
the joints follow. `gait.py` is what feet do in any walk.
