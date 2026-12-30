extends Node
# Everything that is making a noise right now, and where it is.
#
# The camera stands twenty steps away behind a long lens, so the engine's own idea of distance
# would put the whole shop in the middle and far off. Instead every sound is placed by where it
# is in the picture, exactly as the browser version did it, and is a little louder the nearer it
# is to the clerk. To do that the players live in a small world of their own: the listener sits
# in the middle of it and each player on a circle round them, at the angle that gives the right
# balance. Nothing in the game's world can get in the way.

const Shelf := preload("res://audio/shelf.gd")

## Most one-shots at once. Loops are not counted.
const MOST := 26
## From here on whatever matters least is not started at all.
const CROWDED := 15
## One speaker is quieter than two by this much; see _level.
const HALF := 3.0103
## About how far from the clerk things usually happen.
const USUAL := 4.5


class Voice:
	var id: int
	var kind: Shelf.Kind
	var flat: AudioStreamPlayer
	var ring: AudioStreamPlayer3D
	## Where: a point, or a thing that knows where it is.
	var at: Vector3
	var on: WeakRef
	var on_node := false
	var tag := ""
	var gain := 1.0
	var bend := 1.0
	var sway := 0.0
	var fade := 1.0
	var fade_to := 1.0
	var fade_in := 0.0
	var started := 0.0
	var ending := false
	## A balance somebody asked for, instead of the place's own.
	var fixed: Variant = null

	func player() -> Node:
		return flat if flat else ring as Node

	func here() -> Vector3:
		if on:
			var o: Object = on.get_ref()
			if o:
				at = (o as Node3D).global_position if on_node else Vector3(o.get("x"), 1.0, o.get("z"))
		return at


## Where in the picture a place is, -1 left to 1 right; or its pixel on the screen, as
## Stage.to_screen gives it. Without one, the ordinary view of a nine by eight shop.
var where := Callable()
## Where the one listening stands.
var ear := Vector3(4.3, 1.5, 4.5)
## Everything started, in case somebody wants to know (the tests do).
var log_to: Array = []
var logging := false

var _world := SubViewport.new()
var _on: Array[Voice] = []
var _by_id := {}
var _flat: Array[AudioStreamPlayer] = []
var _ring: Array[AudioStreamPlayer3D] = []
var _next := 1
var _now := 0.0


func _init() -> void:
	name = "Players"
	_world.name = "Ring"
	_world.own_world_3d = true
	_world.size = Vector2i(2, 2)
	_world.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_world.audio_listener_enable_3d = true
	_world.gui_disable_input = true
	var eye := Camera3D.new()
	_world.add_child(eye)
	var head := AudioListener3D.new()
	_world.add_child(head)
	add_child(_world)


func _ready() -> void:
	(_world.get_child(0) as Camera3D).make_current()
	(_world.get_child(1) as AudioListener3D).make_current()


## Put anything that plays sound into the little world, at the right place on the circle.
func adopt(p: AudioStreamPlayer3D) -> void:
	p.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED
	p.attenuation_filter_cutoff_hz = 20500.0
	p.panning_strength = 1.0 / float(ProjectSettings.get_setting("audio/general/3d_panning_strength", 0.5))
	p.max_db = 6.0
	p.position = Vector3.FORWARD
	_world.add_child(p)


static func place(p: AudioStreamPlayer3D, pan: float) -> void:
	p.position = Vector3(sin(pan * PI / 2.0), 0.0, -cos(pan * PI / 2.0))


## The balance for a place: what is at the edge of the picture is never all the way over.
func pan(p: Vector3) -> float:
	var x := 0.0
	if where.is_valid():
		var v: Variant = where.call(p + Vector3.UP * (1.0 - p.y))
		if v is Vector2:
			x = (v as Vector2).x / maxf(1.0, get_window().size.x) * 2.0 - 1.0
		else:
			x = v
	else:
		x = ((p.x - 4.25) * 0.883 - (p.z - 3.45) * 0.469) / 7.4
	return clampf(x, -0.8, 0.8) * 0.7


## A little louder close by. Machines that hum fall away faster than things that happen.
func reach(p: Vector3, hum: bool) -> float:
	if p.z < -0.1:
		return 0.0
	var d := maxf(1.0, Vector2(p.x - ear.x, p.z - ear.z).length())
	var v := -linear_to_db(d / USUAL)
	return clampf(v * 0.8, -7.0, 4.0) if hum else clampf(v * 0.35, -3.0, 1.8)


## How many of one kind are going on.
func count(k: Shelf.Kind) -> int:
	var n := 0
	for v in _on:
		if v.kind == k and not v.ending:
			n += 1
	return n


## Start one. `at` is nothing, a point, a Node3D, or anything with an x and a z. Gives back a
## number to stop it by, or 0 if it was not started.
func start(k: Shelf.Kind, s: AudioStream, at: Variant = null, o := {}) -> int:
	if s == null:
		return 0
	var hum := k.loop
	if not hum:
		if _now - k.played < k.gap and not o.has("step"):
			return 0
		var loud := 0
		var weakest: Voice = null
		var oldest: Voice = null
		var same := 0
		for v in _on:
			if v.ending or v.kind.loop:
				continue
			loud += 1
			if v.kind == k:
				same += 1
				if oldest == null or v.started < oldest.started:
					oldest = v
			if v.kind.weight <= k.weight and (weakest == null or v.kind.weight < weakest.kind.weight or (v.kind.weight == weakest.kind.weight and v.started < weakest.started)):
				weakest = v
		if same >= k.limit:
			if k.weight == 0:
				return 0
			_end(oldest, 0.03)
		elif loud >= CROWDED and k.weight == 0:
			return 0
		elif loud >= MOST:
			if weakest == null:
				return 0
			_end(weakest, 0.03)
	k.played = _now

	var v := Voice.new()
	v.id = _next
	_next += 1
	v.kind = k
	v.gain = o.get("gain", 1.0)
	v.bend = o.get("pitch", 1.0) * pow(2.0, randf_range(-k.bend, k.bend) / 12.0)
	v.sway = randf_range(-k.sway, k.sway)
	v.started = _now
	v.tag = o.get("tag", "")
	var placed := at != null and not k.near
	if at is Vector3:
		v.at = at
	elif at is Vector2:
		v.at = Vector3(at.x, 1.0, at.y)
	elif at is Object:
		v.on = weakref(at)
		v.on_node = at is Node3D
		v.here()
	v.fixed = o.get("pan")
	placed = placed or v.fixed != null

	var bus: String = o.get("bus", _bus(k, v.at, placed and v.fixed == null))
	if placed:
		v.ring = _ring.pop_back() if _ring else _new_ring()
		v.ring.stream = s
		v.ring.bus = bus
		place(v.ring, v.fixed if v.fixed != null else pan(v.at))
	else:
		v.flat = _flat.pop_back() if _flat else _new_flat()
		v.flat.stream = s
		v.flat.bus = bus
	var ease_in: float = o.get("fade", 0.0)
	if ease_in > 0.0:
		v.fade = 0.0
		v.fade_in = ease_in
	var p := v.player()
	p.set("volume_db", _level(v))
	p.set("pitch_scale", v.bend)
	# Two of the same machine must not run in step.
	var from: float = o.get("from", randf() * k.secs if hum else 0.0)
	p.call("play", from)
	_on.append(v)
	_by_id[v.id] = v
	if logging:
		log_to.append([_now, k.name, v.at if placed else null, p.get("volume_db"), bus])
	return v.id


func _bus(k: Shelf.Kind, at: Vector3, placed: bool) -> String:
	match k.bus:
		"interface":
			return "Interface"
		"voices":
			return "Voices"
		"ambience":
			if k.name == "rain_street":
				return "Rain"
			return "Outside" if k.outdoors else "Air"
	if k.near or not placed:
		return "Effects"
	return "Street" if at.z < -0.1 else "Floor"


## Files were measured the way the browser played them: one channel shared between two ears.
## The engine gives one channel to both ears in full, and two channels only by halves.
func _level(v: Voice) -> float:
	var g := v.gain * v.fade
	if g <= 0.0001:
		return -80.0
	var d := v.kind.db + v.sway + linear_to_db(g)
	if v.ring:
		if v.kind.wide:
			d += HALF
		if v.fixed == null:
			d += reach(v.at, v.kind.loop)
	elif not v.kind.wide:
		d -= HALF
	return d


func is_on(id: int) -> bool:
	return _by_id.has(id) and not (_by_id[id] as Voice).ending


## Change one that is going on. Only what is given.
func turn(id: int, gain := -1.0, pitch := -1.0) -> void:
	var v: Voice = _by_id.get(id)
	if v == null:
		return
	if gain >= 0.0:
		v.gain = gain
	if pitch > 0.0:
		v.bend = pitch


func stop(id: int, secs := 0.08) -> void:
	var v: Voice = _by_id.get(id)
	if v:
		_end(v, secs)


## Everything of one name, or everything that hangs on one thing.
func stop_these(which: Variant, secs := 0.08) -> void:
	for v in _on:
		if (which is String and v.kind.name == which) or (which is Object and v.on and v.on.get_ref() == which):
			_end(v, secs)


## Hold everything where it is, and let it go on again.
func freeze(on: bool) -> void:
	for v in _on:
		v.player().set("stream_paused", on)


func stop_all(secs := 0.3, loops := true) -> void:
	for v in _on:
		if loops or not v.kind.loop:
			_end(v, secs)


func _end(v: Voice, secs: float) -> void:
	v.ending = true
	v.fade_to = 0.0
	v.fade_in = maxf(0.02, secs)


func tick(now: float, dt: float) -> void:
	_now = now
	for i in range(_on.size() - 1, -1, -1):
		var v := _on[i]
		var p := v.player()
		if v.on and v.on.get_ref() == null or v.on_node and v.on and not (v.on.get_ref() as Node3D).is_inside_tree():
			# Whatever it belonged to is gone.
			if v.kind.loop and not v.ending:
				_end(v, 0.15)
			v.on = null
		if v.fade != v.fade_to:
			v.fade = move_toward(v.fade, v.fade_to, dt / maxf(0.001, v.fade_in))
		if not p.get("playing") or (v.ending and v.fade <= 0.0):
			_on.remove_at(i)
			_by_id.erase(v.id)
			p.call("stop")
			p.set("stream", null)
			if v.flat:
				_flat.append(v.flat)
			else:
				_ring.append(v.ring)
			continue
		if v.ring and v.fixed == null:
			place(v.ring, pan(v.here()))
		p.set("volume_db", _level(v))
		if p.get("pitch_scale") != v.bend:
			p.set("pitch_scale", v.bend)


func busy() -> int:
	return _on.size()


func _new_flat() -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	add_child(p)
	return p


func _new_ring() -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	adopt(p)
	return p
