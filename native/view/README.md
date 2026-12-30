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
| A sale | the thing flies to their hand, coins to the till, the drawer opens | the bell, the price, the camera |
| A wrong thing | they shake their head | the voice, the bubble, the tip |
| A scene | the coat comes off, the scene plays | the shake, the sound |
| The camera | nothing | `stage.go()`, `stage.follow()`, `stage.shake()`, `stage.cover()` |
| The mirror for a close-up | `world.deep = 1` eases it there | says when |

`world.stage` is the picture; use it directly for the camera, fades and places under the pointer.

## Places for the interface

All in the world: `bubble_place(g)`, `pay_place(g)`, `slot_place(ref)`, `prompt_place(target)`,
`hands_place()`, `till_place()`. `on_screen(place)` turns any of them into pixels. For
`UiNightHud.open()`: `project = world.on_screen`, `tall = world.tall`.

## Inside

| | |
| --- | --- |
| `room/` | shell, floor, walls, tubes, doors, fittings, goods, what is being placed |
| `guests/` | a guest (coat above, truth below), the clerk, who looks like what |
| `street/` | bus, passing cars, lamps |
| `fx/` | bits, coins, things in the air, marks on the floor |

Models come from `assets/models/<group>/<id>.glb`, else from `stand_in/<group>/<id>.glb`, else a
plain box and one line in the log.
