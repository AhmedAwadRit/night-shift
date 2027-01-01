extends Node3D
## The Lodger, as far as anybody has seen it: only in the floor, and there only where the floor is clean.
## It hangs from its stain by the feet, turned to the clerk. The nearer it has come (rules: night.lodger.close)
## the further it has folded itself up towards the glass, and at last its hands come round the rim.
## World makes one and calls tick(). native/view/kills/lodger.gd uses the same figure.

const Limb := preload("res://view/kills/limb.gd")
const Carve := preload("res://view/kills/carve.gd")
## Above this it has hands.
const HANDS := 0.6

var world: World
## 0 hanging far down, 1 against the glass. Follows the rules' own, slowly.
var close := 0.0
var model: Node3D
## How far it leans out towards the clerk when it is all the way up. The scene wants it straight below.
var lean := 0.0

var _skeleton: Skeleton3D
var _far: Animation
var _near: Animation
var _tracks: Array = []
var _t := 0.0
var _pose := 0.0
var _here := 0.0
var _heading := 0.0
var _hands: Array[Limb] = []
var _out := 0.0
var _next := 1.0
var _dim := 1.0


func _init() -> void:
	name = "Lodger"
	visible = false
	model = Body.scene("res://assets/models/creatures/lodger.glb")
	add_child(model)
	_skeleton = model.find_children("*", "Skeleton3D", true, false)[0]
	var p: AnimationPlayer = model.find_children("*", "AnimationPlayer", true, false)[0]
	_far = p.get_animation("far")
	_near = p.get_animation("near")
	for i in _far.get_track_count():
		var bone := _skeleton.find_bone(_far.track_get_path(i).get_concatenated_subnames())
		var other := _near.find_track(_far.track_get_path(i), _far.track_get_type(i))
		if bone >= 0 and other >= 0:
			_tracks.append([i, other, bone, _far.track_get_type(i)])
	p.free()
	Stage.show_only(model, Stage.BELOW, true)


## For a scene: there it is, at once.
func stand(at: Vector3, heading: float, close_: float) -> void:
	position = at
	rotation.y = heading
	_heading = heading
	close = close_
	_here = 1.0
	visible = true
	_bend()


func still(dt: float) -> void:
	_t += dt
	_pose += dt
	if _pose >= 1.0 / 15.0:
		_pose = 0.0
		_bend()


func _bend() -> void:
	var k := smoothstep(0.15, 0.95, close)
	# Flat against the glass its own dirt would hide it: it leans out from under it, face first.
	model.position.z = lean * k
	var a := fmod(_t, _far.length)
	var b := fmod(_t, _near.length)
	for q: Array in _tracks:
		match q[3]:
			Animation.TYPE_POSITION_3D:
				_skeleton.set_bone_pose_position(q[2], _far.position_track_interpolate(q[0], a).lerp(_near.position_track_interpolate(q[1], b), k))
			Animation.TYPE_ROTATION_3D:
				_skeleton.set_bone_pose_rotation(q[2], _far.rotation_track_interpolate(q[0], a).slerp(_near.rotation_track_interpolate(q[1], b), k))


## Every frame, from World. l: night.lodger.
func tick(l: Lodger, clerk: Vector3, dt: float) -> void:
	var there := l != null and l.state != "away"
	lean = 0.62
	_here = move_toward(_here, 1.0 if there else 0.0, dt * (0.8 if there else 1.6))
	visible = _here > 0.0
	_dim = 1.0
	if not visible:
		for a in _hands:
			a.queue_free()
		_hands.clear()
		close = 0.0
		return
	if there:
		var p := Vector3(l.x, 0, l.z)
		if Vector2(position.x - p.x, position.z - p.z).length() > 0.05:
			# It moves while the lamps blink, and nobody sees how.
			position = p
			_out = 0.0
			_heading = atan2(clerk.x - p.x, clerk.z - p.z)
		close = move_toward(close, l.close, dt * 0.5)
		if Vector2(clerk.x - p.x, clerk.z - p.z).length() > 0.3:
			_heading = lerp_angle(_heading, atan2(clerk.x - p.x, clerk.z - p.z), 1.0 - exp(-dt * 1.5))
		rotation.y = _heading
		_lamp(l, dt)
	# It comes up from a long way down, and goes back there.
	position.y = 2.4 * pow(1.0 - _here, 2.0)
	still(dt)
	_rim(there and close > HANDS, dt)


## The lamp over it is not well. World asks for this with every tube.
func dim(i: int, l: Lodger) -> float:
	return _dim if l and l.lamp == i else 1.0


func _lamp(l: Lodger, dt: float) -> void:
	if world.calm:
		_dim = 0.78 + 0.12 * sin(_t * 1.1)
		return
	_dim = 0.85
	_next -= dt
	if _next <= 0.0:
		_next = randf_range(0.5, 3.4) * (1.0 - 0.6 * l.close)
		world.flicker(l.lamp, randf_range(0.3, 0.9))


## Its hands at the edge of the stain, when it is as good as here.
func _rim(on: bool, dt: float) -> void:
	_out = move_toward(_out, 1.0 if on else 0.0, dt * 0.9)
	if on and _hands.is_empty():
		for k in 2:
			var a := Limb.new("lodger_arm")
			a.size = 0.42
			Carve.dress(a)
			a.top_level = true
			add_child(a)
			a.global_transform = Transform3D()
			_hands.append(a)
	for k in _hands.size():
		var a := _hands[k]
		a.visible = _out > 0.02
		if not a.visible:
			continue
		var ahead := Vector3(sin(_heading), 0, cos(_heading))
		var side := Vector3(ahead.z, 0, -ahead.x) * (1.0 if k == 1 else -1.0)
		var at := Vector3(position.x, 0, position.z) + ahead * 0.20 + side * 0.24
		var d := (ahead + side * 0.25).normalized()
		a.way = Limb.through([at + Vector3(0, -1.4, 0), at + Vector3(0, -0.25, 0), at + Vector3(0, 0.10, 0) + d * 0.05, at + d * 0.16 + Vector3(0, 0.075, 0)], 0.35)
		a.begins = -9.0
		a.toward = Vector3.DOWN
		var feel := sin(_t * 1.3 + k * 2.0)
		a.out = lerpf(a.long() - 0.55, a.long() + 0.02 * feel, smoothstep(0.0, 1.0, _out))
		a.grip = lerpf(0.5, 0.06, _out)
		for i in Limb.FINGERS.size():
			a.fingers(Limb.FINGERS[i], a.grip + 0.14 * maxf(0.0, sin(_t * 5.0 - i * 0.7 + k) * smoothstep(0.5, 0.9, sin(_t * 0.9 + k * 2.4))))
		a.lay()
