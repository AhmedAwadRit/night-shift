extends Node3D
## What goes on across the road while nobody chooses anything. A bus waits short of the shop with its engine running,
## drives on past it, and after a while another one comes. Somebody stands by the door; once the bus has gone by they
## are not there any more, and after the next one somebody else is.
##
## And, for whoever stays and looks, now and then something that is not explained. Never twice the same way running,
## never loud, and never a word about it:
##
##   turn    Whoever stands there does not move. In the road, they turn round, slowly, until they face us. They stay
##           like that until the bus has gone by.
##   walk    Somebody walks past the shop. Only in the road.
##   board   The bus does not know where it is going, for a moment.
##   tube    One of the shop's tubes goes out and has trouble coming back.
##
## With "Flickering lamps" off there is no board and no tube. Started with --title turn (or walk, board, tube, bus)
## that is what happens first.

const Street := preload("res://view/street/street.gd")
const Looks := preload("res://view/guests/looks.gd")

## Beside the door, by the suitcase, looking in: from RoofSign.POSE the road shows their head and shoulders here. Not on
## the inside: the glass is too misty for the road to show anybody behind it.
const STANDS := Vector3(5.02, 0, -0.8)
## Which way they look, and which way whoever looks at the title is.
const AWAY := 0.3
const AT_US := 2.71
## The way of whoever is only in the road: along the front, and out of the picture behind the board.
const WALK := [Vector3(-2.6, 0, -1.3), Vector3(12.5, 0, -1.3)]
const PACE := 1.15
## The bus hides whoever stands there while its middle is about here.
const HIDES := 6.6

## Seconds: how long a bus waits, how long the road is empty, and how long nobody may have touched anything before
## there is something to discover.
const WAITING := Vector2(38, 62)
const EMPTY := Vector2(16, 34)
const PATIENCE := 24.0
const TURNING := 11.0
const STARING := Vector2(4, 7)

var app: App

var _road: Street
var _rng := RandomNumberGenerator.new()
var _left := 0.0
var _untouched := 0.0
var _next_tube := 14.0
var _face := 0
## Whoever stands there, as they are and as the road shows them, or nothing.
var _who: Body
var _echo: Body
var _swapped := false
var _coming := false
## How long the turn has been going on, or -1. And what is to happen while this bus waits, and when.
var _turning := -1.0
var _plan := ""
var _at := 0.0
var _dark := 0.0
var _route: Array = []
var _walker: Body
var _along := 0.0
var _engine := 0
var _wipers := 0
var _seen: Array[String] = []


func _init(a: App) -> void:
	name = "TitleIdle"
	app = a
	_rng.randomize()
	_road = a.world.road()


func _ready() -> void:
	_face = _rng.randi() % Looks.strangers()
	_come_in()
	_route = _somewhere()
	_road.bus_waits.callv(_route)
	_hum(true)
	_wait(app.switches.show)
	if app.switches.show == "walk":
		_set_walking()


func _exit_tree() -> void:
	_hum(false)


func _somewhere() -> Array:
	var all := Data.ROUTES.values()
	var r: Data.Route = all[_rng.randi() % all.size()]
	return [r.no, r.name]


func tick(dt: float) -> void:
	_untouched = 0.0 if Input.is_anything_pressed() or Input.get_last_mouse_velocity() != Vector2.ZERO else _untouched + dt
	if app.switches.show:
		_untouched = PATIENCE
	_left -= dt
	if _coming and _road.bus_does() == "waits":
		_coming = false
		app.sound.play("bus_stop", _road.bus)
		_hum(true)
		_wait()
	match _road.bus_does():
		"waits":
			if _plan and _left < _at:
				_begin()
			if _left <= 0.0 and _turning < 0.0:
				_go()
		"goes":
			if not _swapped and _road.bus.position.x > HIDES:
				_swapped = true
				_swap()
		"":
			if _left <= 0.0:
				_route = _somewhere()
				_road.bus_comes.callv(_route)
				app.sound.play("bus_in", _road.bus)
				_coming = true
	_tubes(dt)
	_stand(dt)
	_walk(dt)
	if _dark > 0.0:
		_dark -= dt
		if _dark <= 0.0:
			_road.route.callv(_route)


## Somebody is crossing the road: nothing new until they are over.
func wait_for(secs: float) -> void:
	_plan = ""
	_left = maxf(_left, secs + 1.0)


# ------------------------------------------------------------- the bus

## A bus has stopped. What is there to see this time?
func _wait(what := "") -> void:
	_left = _rng.randf_range(WAITING.x, WAITING.y)
	_plan = what
	if not what:
		var may: Array[String] = ["", ""]
		if _who:
			may.append_array(["turn", "turn"])
		if not app.world.calm:
			may.append("board")
		may = may.filter(func(w: String) -> bool: return w == "" or w != (_seen.back() if _seen else ""))
		_plan = may[_rng.randi() % may.size()]
	_at = _left - 2.0 if what else _left * _rng.randf_range(0.25, 0.45)


func _begin() -> void:
	if _untouched < PATIENCE or app.ui.stack.depth() > 1:
		return    # Somebody is busy with the board. It keeps, or the bus goes without it.
	var what := _plan
	_plan = ""
	_seen.append(what)
	match what:
		"turn":
			if _who:
				_turning = 0.0
		"board":
			_road.bus_board(false)
			_dark = _rng.randf_range(2.5, 4.0)
		"tube":
			_next_tube = 0.0
		"bus":
			_left = 0.0


func _go() -> void:
	_road.bus_goes()
	_swapped = false
	_hum(false)
	app.sound.play("bus_out", _road.bus)
	_left = _rng.randf_range(EMPTY.x, EMPTY.y)


func _hum(on: bool) -> void:
	for id: int in [_engine, _wipers]:
		if id:
			app.sound.stop(id, 1.2)
	_engine = app.sound.loop("bus_idle", _road.bus, {"gain": 0.55}) if on else 0
	_wipers = app.sound.loop("bus_wipers", _road.bus, {"gain": 0.6}) if on else 0


# ------------------------------------------------------------- somebody by the door

func _swap() -> void:
	if _who:
		for b: Body in [_who, _echo]:
			b.get_parent().queue_free()
		_who = null
		_echo = null
		_turning = -1.0
		if _untouched > PATIENCE and not "walk" in _seen.slice(-2) and _rng.randf() < 0.5:
			_set_walking()
	else:
		_face = (_face + 1) % Looks.strangers()
		_come_in()


func _come_in() -> void:
	_who = _somebody(_face, Stage.ABOVE)
	_echo = _somebody(_face, Stage.BELOW)
	# One person: the same habits at the same moment.
	_echo.manner = _who.manner.duplicate()
	_echo._beat = _who._beat
	_echo._time = _who._time
	_echo._rng.seed = _who._rng.seed
	for b: Body in [_who, _echo]:
		(b.get_parent() as Node3D).position = STANDS
		(b.get_parent() as Node3D).rotation.y = AWAY
		b.loop("wait")


## They hang in a node of their own: turned with it, they turn without lifting a foot.
func _somebody(face: int, layer: int) -> Body:
	var holder := Node3D.new()
	add_child(holder)
	var b := Body.make("person_%d" % (face + 1))
	holder.add_child(b)
	b.set_process(false)    # only once it is in the tree: before that Godot does not listen
	b.turn_to(0.0, true)
	Stage.show_only(b, layer, true)
	return b


func _stand(dt: float) -> void:
	if not _who:
		return
	if _turning < 0.0:
		_who.advance(dt)
		_echo.advance(dt)
		return
	# Neither of them breathes from here on.
	var was := _turning
	_turning += dt
	var k := clampf((_turning - 1.5) / TURNING, 0.0, 1.0)
	(_echo.get_parent() as Node3D).rotation.y = lerpf(AWAY, AT_US, k * k * (3.0 - 2.0 * k))
	var until := 1.5 + TURNING + STARING.x
	if was < until and _turning >= until:
		_left = _rng.randf_range(0.0, STARING.y - STARING.x)
	if _turning >= until and _left <= 0.0:
		_go()


# ------------------------------------------------------------- somebody who is only in the road

func _set_walking() -> void:
	_seen.append("walk")
	_walker = _somebody((_face + 2) % Looks.strangers(), Stage.BELOW)
	_along = -3.0


func _walk(dt: float) -> void:
	if not _walker:
		return
	var from: Vector3 = WALK[0]
	var to: Vector3 = WALK[1]
	_along += dt * PACE
	_walker.visible = _along > 0.0
	_walker.position = from.move_toward(to, maxf(0.0, _along))
	_walker.turn_to(atan2(to.x - from.x, to.z - from.z), true)
	_walker.move(PACE)
	_walker.advance(dt)
	if _walker.position == to:
		_walker.get_parent().queue_free()
		_walker = null


# ------------------------------------------------------------- the tubes

func _tubes(dt: float) -> void:
	_next_tube -= dt
	if _next_tube > 0.0 or app.world.calm:
		return
	_next_tube = _rng.randf_range(13.0, 40.0)
	# The first half of them hangs by the windows. One at the back would go out and nobody would see it from here.
	var n := Stage.tube_spots(Shop.dims(app.save).w, Shop.dims(app.save).d).size() / 2
	var i := _rng.randi() % n
	if app.switches.show == "tube" or _rng.randf() < 0.3:
		app.world.fail(i, _rng.randf_range(1.2, 2.8))
	else:
		app.world.flicker(i)
	app.sound.play("tube_flicker", null, {"gain": 0.5})
