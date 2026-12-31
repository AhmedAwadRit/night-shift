# The world

Everything you see that is not light, not a model and not the interface: the shop, what
stands in it and is for sale, everybody, the street, the bus and the small things that fly.
One file is spoken to from outside: `world.gd`. The game drives it; the rules are never
changed from here.

## Driving it

```gdscript
var world := World.new()
add_child(world)
world.set_save(save)          # the shop. Again whenever the save has changed
world.start_night(night)      # or start_day(), or front(true) for the title
```

Every frame, with the rules stepping at a fixed length:

```gdscript
left += dt
while left >= STEP:
	world.keep()              # where everybody is, to move smoothly from
	night.update(STEP, input)
	for e in night.events:
		world.hear(e)         # what it looks like in the shop
		…                     # sound, interface, camera: yours
	night.events.clear()
	left -= STEP
world.update(dt, real, left / STEP)
```

- `dt` is time in the shop: 0 while a sheet is open, `real * 0.3` in slow motion. `real` is
  time for the picture, which goes on. `left / STEP` is how far the picture is between the last
  two steps, so that nobody moves in jerks.
- **`hear(e)` first**, before the director asks for places: a sale takes the thing out of the
  hand and off the shelf, so `slot_place()` and `pay_place()` are right afterwards.
- Pausing: `world.update(0.0, real)`. Bodies hold still, lamps glow on, the camera finishes its move.

## What belongs to whom

| | World | Director |
| --- | --- | --- |
| A sale | the clerk puts the thing on the counter, they take it up from there; coins to the till, the drawer opens | the bell, the price, the camera |
| A wrong thing | they shake their head | the voice, the bubble, the tip |
| A scene | the coat comes off, the scene plays | the shake, the sound |
| The camera | nothing | `stage.go()`, `stage.follow()`, `stage.shake()`, `stage.cover()` |
| The mirror for a close-up | `world.deep = 1` eases it there | says when |

`world.stage` is the picture; use it directly for the camera, fades and places under the pointer.

## Places for the interface

All in the world: `bubble_place(g)`, `pay_place(g)`, `slot_place(ref)`, `prompt_place(target)`,
`hands_place()`, `till_place()`. `on_screen(place)` turns any of them into pixels. For
`UiNightHud.open()`: `project = world.on_screen`, `tall = world.tall`.

## What it tells

| | |
| --- | --- |
| `tube_out(i)` | a lamp has gone out, one after another, when the shop is locked up |
| `stepped(species, at)` | a foot is on the floor |
| `marked(mark, who)` | a movement has reached a marked moment, by the names in the movement library |
| `car_coming(car, in_front)` | a car is about to pass |

`tally()` counts who and what is on show, for tests.

`later(secs, what, whose, instead)` does something a moment from now, in the shop's time. `whose` lists everybody
and everything it needs: when one of them has gone by then it is dropped, and `instead` is done, if there is one.
People leave whenever they like, and a machine that can't keep up lets seconds pass at once: never hold on to
somebody without it. What the shelves show must be put right even so; that is what `instead` is for.

## Inside

| | |
| --- | --- |
| `room/` | shell, floor, walls, tubes, doors, fittings, goods, what is being placed |
| `guests/` | a guest (coat above, truth below), the clerk, who looks like what |
| `street/` | bus, passing cars, lamps |
| `fx/` | bits, coins, things in the air, marks on the floor |

In `guests/`: `looks.gd` who wears what, `cloth.gd` coats that come off, `scenes.gd` the eight disasters, `tells.gd`
what gives somebody away in the floor, `keepsakes.gd` what the clerk has been handed back, `hang_down.gd`.

Names that artists can fill at any time, all taken up by themselves:

| | |
| --- | --- |
| `products/<id>_b` | a second copy of a thing on a shelf, every third one |
| `people/keepsake_<species>` | what was handed back, worn by the clerk |
| `shop/shell_<size>`, `shop/front_<size>` | the building, inside and from the road, for 9x8, 11x8 and 11x10. Parts: top of `room/shell.gd` |
| `shop/wall_<style>_<size>`, `shop/back_<style>_<size>` | metro, azulejo and panel, instead of the parts `wall` and `back_wall` |

Parts of fittings that move are listed in `room/doings.gd`, those of the bus and the stop in `street/street.gd`.

## Proving it

```
python tools/native/gd.py headless res://tests/view/run.gd [part of a name]   # about five minutes, no picture
python tools/native/gd.py shot res://dev/world.tscn --fittings --out x.png     # and --walls, --perf, --wrong …
python tools/native/gd.py shot res://dev/world_watch.tscn --fresh --bot decent --fast 14 --nights 8
```

The first plays nights by three bots and two by somebody who does everything wrong. The last is the program itself,
saying every few seconds what it is waiting for.

Models come from `assets/models/<group>/<id>.glb`, else from `stand_in/<group>/<id>.glb`, else a
plain box and one line in the log.
