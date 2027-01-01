# The third brief: who builds what, and the names everybody uses

The owner's words are in `SPEC_3.md`. What they chose when asked (2 January 2027):
- **Corners:** the Lodger, and an inspector.
- **Losing:** three lamps a night over the counter.
- **Kill scenes:** bloody. Frightening, and you see what they do to you. In this game's own style.
- **More to do:** house rules, breakdowns, and customers who pay with money so that you give exact change at the till. Parcels are not in.

Nothing here may need a Godot newer than 4.6. Saves from every earlier demo still open. Everything new hangs on a flag in `native/sim/rules.gd`, so recorded nights of the browser version still match.

## The rules (lead: `native/sim`)

Every name below is on `Night`. Events are dictionaries in `night.events`, as always.

**Lamps** `night.danger.lamps`: 3.0 down to 0.0 in halves.
- `lamp {lamps, was, g, why}`: one went dimmer, out, or came back. `why`: wrong, harm, change, walkout, rule, dirty, quirk, or streak (back again).
- `doom {by, g, why}`: the last one went out. `night.phase` is then `"doom"` and nobody moves any more. `by`: moth, reservoir, beetroot, pigeons, frost, statue, fossil, signal, wax, tailor, windup, person (any human, the inspector, a broken house rule) or lodger. `g` may be null.

**The Lodger** `night.lodger`, or null: `{state, x, z, r, lamp, close}`. It lives in a dark stain that is ordinary dirt in `night.grime`. `state`: away, here. `lamp`: which ceiling tube flickers. `close`: 0 far off, 1 under your feet. Only a clean floor beside the stain shows it.
- `lodger {what, x, z, lamp}`: comes, blink (all lights, and it is nearer), gone (mopped away), takes.

**The inspector** is a `Guest` with `duty == "inspector"`, state `inspecting` while going round.
- `inspect {g, x, z, ok, n, of}` at each corner, `inspected {g, bad, of, pay}` at the end.

**Money** `g.bill`: `{price, given, pieces, due}` while `g.state == "paying"`. `pieces`: what lies on the counter, each 0.5, 1, 2 (coins), 5, 10 or 20 (notes).
- `pays {g, price, given, due}`, then target `{kind: "till", guest}`, then `till {g}` when the button is pressed there. The screen hands back how much, `night.settle(g, back)` does the rest: `change {g, right, short, over}`.

**House rules** `night.house.tonight`: ids out of `Data.HOUSE` (`native/data/house.json`: `{card, broke, night}`).
- `rule {id}` broken, `phone {n}` one ring, `phone-stop`, `phone-answer {right}`, `glass {on}` something at the window, target `{kind: "phone"}`, target `{kind: "card"}` and then `card`.

**Breakdowns** `night.faults.now`: `{}` or `{kind, x, z, t, ref}`, kind: fuse, fridge, drain.
- `fault {kind, on, x, z}`, target `{kind: "fault"}`, then `repair {kind}`.

**The mop** on the first night: `night.mop_at` is `[x, z]` while it still leans in its corner, else empty. Target `{kind: "mop"}`, then `mop-taken`.

**New customers**, each with a quirk: `sleeper` (night 2, human), `wax` (9), `backwards` (10, human), `tailor` (11), `windup` (12).

**Unlocks** `Unlocks.of(save)`: `[{kind, id, name, blurb, sort}]`, never more than four a night. `sort`: food, shelf, shop or you.

## Kill scenes and bodies (creatures: `native/view/kills`, bodies, `native/view/guests`)

```
var k := KillScene.make(by, world, guest_or_null)   # world.add_child(k) comes with it
k.play()            # takes over world.clerk, the guest's view, the floor and the lights
k.shot() -> {target, yaw, pitch, view}              # where the camera wants to be now; the director follows it
signal over         # the picture may go dark
k.marked(name)      # signal, for the ears: splash, crack, bite, snap …
```

## Interface (interface: `native/ui`)

| Screen | In | Out |
| --- | --- | --- |
| `things` | save | `wear {part, id}`, back. Over the title; Esc is back to the title |
| `change` | bill, who (name), line | `done {back}`, back |
| `unlocked` | night, items (from `Unlocks.of`) | done |
| `house` | rules `[{id, text, new}]`, night | done |
| `doomed` | by, night, why, tip | `again`, `menu` |

On the screen during the night: the three lamps, small; what the prompt says for the new targets; a line in the news for the new events.
