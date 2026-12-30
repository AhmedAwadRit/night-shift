class_name World
extends Node3D
## Everything you see in the shop and the street that is not the light, a model or the interface:
## the room, what stands in it, what is for sale, everybody, the bus and the small things that fly
## about. It owns the stage and shows any state of the rules. It never changes them.
##
##   var world := World.new()
##   add_child(world)                          world.stage is the picture and the camera
##   world.set_save(save)                      the shop as this save has it
##   world.start_night(night)
##
## Each frame of a night, with the rules stepping at a fixed length:
##
##   left += dt
##   while left >= STEP:
##       world.keep()                          remember where everybody is, to move smoothly from
##       night.update(STEP, input)
##       for e in night.events: world.hear(e); …sound, interface, camera…
##       night.events.clear()
##       left -= STEP
##   world.update(dt, real, left / STEP)       dt 0 while paused, slowed while time is slow
##
## A page on what does what: README.md beside this file.

## One of the tubes goes dark while locking up (lights_out). `i` counts from the west, north row first.
signal tube_out(i: int)
## A foot has come down where it can be heard: [species, place]. Only if somebody asks for them.
signal stepped(species: String, at: Vector3)

## The picture: camera, fades, shake, screen places. Use it directly for all of those.
var stage: Stage
## Things thrown about: burst(), fly(). See view/fx/fx.gd.
var fx: WorldFx
## The clerk, or null while nobody stands in the shop. See view/guests/clerk_view.gd.
var clerk: ClerkView
## The night being shown, or null.
var night: Night

## No lamp, tube, sign or street light flickers. (Setting: Flickering lamps off.)
var calm := false : set = _set_calm
## How much confetti: 1 all, 0 none. (Setting: less movement.)
var confetti := 1.0 : set = _set_confetti
## Show the shelves as they will be after tomorrow's delivery. start_day() turns it on.
var planned := false
## How light it is outside when no night is running to say so. start_day() sets it.
var daylight := 0.0
## 0 to 1: overrides the hour outside, for the endings. Less than 0: the hour decides.
var sky := -1.0
## 0 to 1: how far the floor gives itself over to being a mirror, for close-ups. Eases there.
var deep := 0.0


# ------------------------------------------------------------------ the shop

## Show this shop: room size, walls, floor, sign, counter, every fitting and all goods. Rebuilds
## only what is different from last time. Call it whenever anything in the save has changed.
func set_save(save: Save) -> void:
	pass


## A tidy shop between nights, the clerk behind the counter. `light` is how light it is outside.
func start_day(light := 0.24) -> void:
	pass


## Show this night from here on: its goods, its floor, its people as they come, its bus.
func start_night(n: Night) -> void:
	pass


## Everybody goes, the street is empty, nothing flies. start_night() and start_day() do it first.
func end_night() -> void:
	pass


## Locking up: the tubes go out one by one, the first after 0.9 s. `tube_out` says when.
func lights_out() -> void:
	pass


## The clerk again, in what the save has them wearing. For a new apron.
func redress() -> void:
	pass


## The street in front: roof, sign and the walls the play view leaves out. For the title and the
## leaving ending.
func front(on: bool) -> void:
	pass


## Hold the shop's doors open, for the title and the endings.
func hold_door(on: bool) -> void:
	pass


## The till on the counter shows this many euros. set_save() does it as well.
func till(money: float) -> void:
	pass


# ------------------------------------------------------------------ every frame

## Before every step of the rules: remembers where everybody is.
func keep() -> void:
	pass


## Once a frame. `dt` is how much time passed in the shop, 0 when it stands still. `shown` is how
## much passed for the picture, the usual if left out. `between` is how far the picture is from the
## step before the last towards the last one, 0 to 1.
func update(dt: float, shown := -1.0, between := 1.0) -> void:
	pass


## What an event of the rules looks like in the shop: counts, things flying, coins, the till drawer,
## the pickled things on the floor. Call it for every event, before asking for any place below.
## Sound, words and camera are not in here.
func hear(e: Dictionary) -> void:
	pass


# ------------------------------------------------------------------ people

## How a guest of the rules looks at present, or null if not on the scene (still on the bus).
func guest(g: Guest) -> GuestView:
	return null


# ------------------------------------------------------------------ goods

## Set out everything on every shelf again, from the save.
func stock() -> void:
	pass


## Put as many of this product on its shelves as the rules say there are.
func count(product: String) -> void:
	pass


# ------------------------------------------------------------------ light

## Make a tube flicker for a moment. Nothing if calm.
func flicker(i: int, how_much := 1.0) -> void:
	pass


# ------------------------------------------------------------------ pointing

## What stands under a point of the screen: {uid, index} for a product place, a uid of -1 for the
## shelves behind the till, or {uid, index = 0} for a fitting without places. Empty for nothing.
func at(screen: Vector2) -> Dictionary:
	return {}


## Brackets round the thing the button would act on, as the night has it. Null for none.
func mark(n: Night) -> void:
	pass


## Brackets round a piece of floor: {x, z, w, d} in tiles. Empty for none.
func outline(patch: Dictionary) -> void:
	pass


## The node of a fitting that stands in the shop.
func fixture(uid: int) -> Node3D:
	return null


## A fitting hops, as when it has just been put down. set_save() does it for new ones.
func pop_fixture(uid: int) -> void:
	pass


## A fitting that is not in the shop yet, for placing by hand. Move it with put(). Yours to free.
func ghost(kind: String) -> Node3D:
	return null


## Stand a fitting at a tile, turned by quarters.
func put(node: Node3D, kind: String, x: float, z: float, rot: int) -> void:
	pass


## While something is being placed: the tiles it covers, green if it fits and red if not, and
## which tiles have to stay free.
func plan(save: Save, kind: String, x: int, z: int, rot: int, fits: bool) -> void:
	pass


## Done placing.
func unplan() -> void:
	pass


# ------------------------------------------------------------------ places for the interface
# All of them in the world. on_screen() turns them into pixels of the viewport.

## Where a place in the world is on the screen, in pixels. Hand this to the interface.
func on_screen(place: Vector3) -> Vector2:
	return Vector2()


## Just over the head of a guest, coat or no coat, for a speech bubble.
func bubble_place(g: Guest) -> Vector3:
	return Vector3()


## How high a guest is from the floor, coat or no coat.
func tall(g: Guest) -> float:
	return 1.6


## Where what somebody paid or was paid should rise from.
func pay_place(g: Guest) -> Vector3:
	return Vector3()


## Where a product place's front thing stands. For prices, prompts and things that fly.
func slot_place(ref: SlotRef) -> Vector3:
	return Vector3()


## Where the prompt for whatever the button would act on belongs.
func prompt_place(target: Dictionary) -> Vector3:
	return Vector3()


## Between the clerk's hands.
func hands_place() -> Vector3:
	return Vector3()


## The till.
func till_place() -> Vector3:
	return Vector3()


## The middle of the best open stretch of floor for somebody to stand on and be seen in twice:
## {x, z, yaw}, for the staying ending.
func clearing() -> Dictionary:
	return {}


# ------------------------------------------------------------------ for the ears

## What it is like outside and at the door, for Sound.follow(): {dawn, door}, both 0 to 1.
func air() -> Dictionary:
	return {"dawn": 0.0, "door": 0.0}


func _set_calm(v: bool) -> void:
	calm = v


func _set_confetti(v: float) -> void:
	confetti = v
