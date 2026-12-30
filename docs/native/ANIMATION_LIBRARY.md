# Animation library

What every action is called, so that people, creatures and the game agree.

## How it works

- **People** share one skeleton and one library, `native/assets/anim/human.glb`: an
  armature named `rig` with one action per name below. Nobody else's `.glb` carries human
  actions.
- **Creatures** each have their own skeleton and carry their own actions in their own file.
- Actions are made at 30 frames a second, in place (the root never travels), and are
  **shown** in steps of about 15 a second. Positions in the world stay smooth.
- Loops end exactly where they began. One-shots begin and end near `idle`.
- `walk` covers a known distance in one loop, written in the table under *Stride*, so
  that feet do not slide at any pace.
- Contacts are markers in the action: `step_l`, `step_r`, `touch` (hand meets the thing),
  `release` (hand lets go), `sound:<name>`. Exported as a table, see *Markers*.
- If somebody has no action for a moment, the game takes the next in the chain.

## The clerk

| Loops | One-shots |
| --- | --- |
| `idle` `idle_tired` `walk` `run` `mop` `mop_walk` | `take` `take_low` `take_high` `put` `give` `inspect` `scan` `till` `coin` `receipt` `fridge` `lift` `set_down` `tube` `salt` `look_down` `apron` `watch` `yawn` `look_round` `startle` `wave` `clock_in` `clock_out` |

Upper-body poses laid over walking and standing: `hold` (one thing, right hand), `hold_two`
(both arms), `crate` (a box against the chest), `basket` (on the left forearm).

## Customers in their coats

| Loops | One-shots |
| --- | --- |
| `idle` `walk` `wait` `browse` `talk` `tap` `worry` `sit` | `ask` `accept` `reject` `pay` `pick` `happy` `upset` `watch` `look_bus` `look_down` `adjust` `startle` `alight` `board` `bye` |

How a particular customer stands and moves on top of these (stoop, sway, pace, how often
they fidget) belongs to the customer, not the library.

## Creatures

Needed by all: `idle` `walk` `wait` `accept` `happy` `upset` `startle`, and `own`: a few
seconds of the life it has whether or not anybody is looking. Then whatever its scene in
the shop needs, named after what it does (`flutter`, `spill`, `scatter`, `freeze`…).

## What stands in for what

`pay` → `give` → `accept` → `idle` · `ask` → `talk` → `wait` · `reject` → `upset` → `wait` ·
`pick` → `take` → `accept` · `tap`, `worry`, `watch`, `look_bus`, `adjust` → `own` → `wait` ·
`wait`, `browse`, `talk`, `sit` → `idle` · `look_down`, `bye`, `happy` → `accept` → `idle` ·
`alight`, `board` → `walk`
