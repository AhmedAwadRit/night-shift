class_name WarmBench
extends PrepBench
## The microwave on the counter with its door, plate, clock and buttons (view/room/machines.gd), and what goes into it:
## food on a saucer, drinks in a mug.

const Machines := preload("res://view/room/machines.gd")
const TOP := Machines.TOP
const FRONT := Vector3(-0.12, TOP, 0.17)
const INSIDE := Machines.PLATE - Vector3(0, 0.006, 0)
const DRINKS := {"water": "#a9cfd6", "milk": "#f4f1e6"}

var _food: Node3D
var _door: Node3D
var _plate: Node3D
var _glow: Node3D
var _clock: MeshInstance3D
var _said := ""
var _swing := 0.0
var _open := 0.0
var _steam := 0.0
var _pressed := {}


func _init(p: Prep, fx_: WorldFx) -> void:
	super(p, fx_)
	_food = Node3D.new()
	_food.add_child(_dish(p.order.id))
	_food.position = FRONT
	add_child(_food)
	_above(self)


func _dish(id: String) -> Node3D:
	var k := Kit.new()
	if DRINKS.has(id):
		k.round_([[0.0, 0.03], [0.004, 0.036], [0.082, 0.038], [0.084, 0.035], [0.02, 0.032]], "#d9634a", Vector3.ZERO, Vector3.ZERO, 14)
		k.round_([[0.07, 0.034], [0.071, 0.002]], DRINKS[id], Vector3.ZERO, Vector3.ZERO, 14)
		k.box(Vector3(0.012, 0.045, 0.008), "#d9634a", Vector3(0.056, 0.02, 0))
		for y: float in [0.018, 0.06]:
			k.box(Vector3(0.022, 0.009, 0.008), "#d9634a", Vector3(0.047, y, 0))
		return k.done()
	var n := Node3D.new()
	k.round_([[0.0, 0.045], [0.004, 0.05], [0.012, 0.088], [0.014, 0.088], [0.008, 0.05]], "#eef0ea", Vector3.ZERO, Vector3.ZERO, 18)
	n.add_child(k.done())
	var m := Models.get_one("products", id)
	if m:
		m.scale = Vector3.ONE * 0.36
		m.position.y = 0.01
		m.rotation.y = 0.5
		n.add_child(m)
	return n


func _enter_tree() -> void:
	super()
	var m := get_parent()
	_door = Models.part(m, "door")
	_plate = Models.part(m, "plate")
	_glow = Models.part(m, "glow")
	_clock = Models.part(m, "clock") as MeshInstance3D


func _exit_tree() -> void:
	super()
	if is_instance_valid(_door):
		_door.rotation.y = 0.0
	if is_instance_valid(_glow):
		_glow.visible = false
	if is_instance_valid(_clock):
		Machines.write_clock(_clock, "12:00", "")


func _pose(on: Node3D) -> Dictionary:
	return {target = on.global_position + Vector3(0.0, 1.07, 0.04), yaw = 8.0, pitch = 24.0, view = 0.66}


func place(id: String) -> Vector3:
	match id:
		"in":
			return to_global(FRONT + Vector3(0, 0.12, 0.0))
		"take", "open":
			return to_global(Vector3(-0.17, TOP + 0.19, 0.02))
	var i := Machines.BUTTONS.find(id)
	return to_global(Machines.button(i) + Vector3(0.0, 0.012, 0.01)) if i >= 0 else global_position


func _on(what: String, id: String) -> void:
	match what:
		"shut":
			_swing = 1.0
			var t := create_tween()
			t.tween_interval(0.16)
			t.tween_property(_food, "position", Vector3(INSIDE.x, INSIDE.y + 0.05, 0.1), 0.16)
			t.tween_property(_food, "position", INSIDE, 0.16)
			t.tween_callback(func() -> void: _swing = 0.0)
		"beep", "hum", "stop":
			_pressed[id if what != "hum" else "start"] = 0.16
			if what == "stop":
				_swing = 0.16
		"ring":
			_swing = 0.2
			_steam = 1.6
		"take":
			_swing = 1.0
			_steam = 2.0
			var t := create_tween()
			t.tween_interval(0.1)
			t.tween_property(_food, "position", INSIDE + Vector3(0, 0.03, 0.26), 0.14)
			t.tween_property(_food, "position", FRONT + Vector3(0.03, 0.1, 0.24), 0.2).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		"no":
			_pressed[id] = 0.1


func _process(dt: float) -> void:
	super(dt)
	var on: bool = prep.made.on
	if is_instance_valid(_door):
		_open = lerpf(_open, _swing, 1.0 - exp(-16.0 * dt))
		_door.rotation.y = -_open * 1.9
	if is_instance_valid(_glow):
		_glow.visible = on or _open > 0.08 and prep.made.in
	if is_instance_valid(_plate) and on:
		_plate.rotation.y += dt * 2.4
		_food.rotation.y += dt * 2.4
		_food.position.y = INSIDE.y + sin(_t * 60.0) * 0.0006
	for id: String in _pressed.keys():
		var b: Node3D = Models.part(get_parent(), "b_" + id)
		_pressed[id] -= dt
		if b:
			b.position.z = Machines.OVEN.z + (0.002 if _pressed[id] > 0.0 else 0.008)
		if _pressed[id] <= 0.0:
			_pressed.erase(id)
	if is_instance_valid(_clock):
		var words := (prep as WarmPrep).screen()
		if words != _said:
			_said = words
			Machines.write_clock(_clock, words, "")
	if _steam > 0.0:
		_steam -= dt
		if fmod(_t, 0.11) < dt:
			fx.puff(to_global((_food.position if prep.finished else Vector3(-0.2 + randf_range(-0.08, 0.08), TOP + 0.3, 0.0)) + Vector3(0, 0.05, 0)), "#c9d2cc", 0.012)
