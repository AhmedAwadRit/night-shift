class_name MealBench
extends PrepBench
## What one works with at the microwave: five boxes with their time and heat printed on them, a fork for the film, and
## the oven's own door, plate, clock and buttons (view/room/machines.gd says what they are called).

const Machines := preload("res://view/room/machines.gd")
const TOP := Machines.TOP
const TRAY := Vector3(-0.1, TOP, 0.24)
const INSIDE := Machines.PLATE - Vector3(0, 0.006, 0)
const SIDE := Vector3(0.34, TOP, 0.24)
const COLOURS := {"lasagne": "#c2402a", "soup": "#e0a42e", "pie": "#3c7fa0", "porridge": "#cdb98c", "pudding": "#8c5aa0"}
const FOOD := {"lasagne": "#d8652a", "soup": "#d98a1c", "pie": "#e6c77a", "porridge": "#d9c9a4", "pudding": "#f3e9cf"}

var _boxes := {}
var _tray: Node3D
var _film: Node3D
var _fork: Node3D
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
	var i := 0
	for id: String in MealPrep.DISHES:
		var b := _box(id)
		b.position = _home(i)
		b.rotation = Vector3(-0.16, 0.1 - i * 0.05, 0)
		add_child(b)
		_boxes[id] = b
		i += 1
	_above(self)


func _enter_tree() -> void:
	super()
	var m := get_parent()
	_door = Models.part(m, "door")
	_plate = Models.part(m, "plate")
	_glow = Models.part(m, "glow")
	_clock = Models.part(m, "clock") as MeshInstance3D
	_fork = Models.part(m, "forks")


func _exit_tree() -> void:
	super()
	if is_instance_valid(_door):
		_door.rotation.y = 0.0
	if is_instance_valid(_glow):
		_glow.visible = false
	if is_instance_valid(_clock):
		Machines.write_clock(_clock, "0:00", "")


func _home(i: int) -> Vector3:
	return Vector3(-0.345 + i * 0.158, TOP, 0.3 - 0.012 * (i % 2))


func _pose(on: Node3D) -> Dictionary:
	return {target = on.global_position + Vector3(0.02, 1.06, 0.1), yaw = 10.0, pitch = 24.0, view = 0.8}


## A box of it: what it is called by its colour, what it says by its words.
func _box(id: String) -> Node3D:
	var n := Node3D.new()
	var k := Kit.new()
	var c := Color(COLOURS[id])
	k.box(Vector3(0.136, 0.165, 0.034), c, Vector3.ZERO)
	k.box(Vector3(0.136, 0.012, 0.0345), c.lightened(0.3), Vector3(0, 0.153, 0))
	k.round_([[0.0, 0.032], [0.003, 0.032]], "#f5efe0", Vector3(0, 0.116, 0.0172), Vector3(PI / 2.0, 0, 0), 14)
	k.round_([[0.0, 0.023], [0.0045, 0.02]], FOOD[id], Vector3(0, 0.116, 0.0172), Vector3(PI / 2.0, 0, 0), 12)
	n.add_child(k.done())
	var w := MealPrep.label(id).split(" ")
	var s := Machines.sign_([w[0], {"MEDIUM": "MED"}.get(w[1], w[1])], "#1b1d1c", "#f7efd8", 0.0039)
	s.position = Vector3(0, 0.008, 0.0178)
	n.add_child(s)
	return n


func place(id: String) -> Vector3:
	if _boxes.has(id):
		return to_global(_home(_boxes.keys().find(id)) + Vector3(0, 0.2, 0.0))
	match id:
		"fork":
			return to_global(TRAY + Vector3(0.0, 0.1, 0.0))
		"in":
			return to_global(Machines.PLATE + Vector3(0, 0.13, 0.14))
		"again":
			return to_global(SIDE + Vector3(0, 0.2, 0))
		"take", "open":
			return to_global(Vector3(-0.17, TOP + 0.19, 0.02))
	var i := Machines.BUTTONS.find(id)
	return to_global(Machines.button(i) + Vector3(0.0, 0.012, 0.01)) if i >= 0 else global_position


func _ease_in(n: Node3D, to: Vector3, secs: float) -> void:
	var t := create_tween()
	t.tween_property(n, "position", to, secs).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	t.tween_callback(n.hide)


func _on(what: String, id: String) -> void:
	match what:
		"cup":
			# The others go back under the counter. This one stays where its words can be read.
			for other: String in _boxes:
				var b: Node3D = _boxes[other]
				if other != id:
					_ease_in(b, b.position + Vector3(0, -0.32, 0.12), 0.22)
			var t := _hop(_boxes[id], SIDE, 0.3, 0.1)
			t.parallel().tween_property(_boxes[id], "rotation", Vector3(-0.1, -0.25, 0), 0.3)
			_tray = Node3D.new()
			_tray.add_child(Machines.meal_tray(1.15, FOOD[id]))
			_film = Node3D.new()
			var k := Kit.new()
			k.box(Vector3(0.158, 0.002, 0.108), "#ffffff", Vector3(0, 0.04, 0))
			var f := k.done(false)
			f.material_override = Machines.glass(Color(0.86, 0.95, 1.0, 0.42))
			_film.add_child(f)
			_tray.add_child(_film)
			_tray.position = _home(_boxes.keys().find(id)) + Vector3(0, 0.06, 0)
			add_child(_tray)
			_above(_tray)
			_hop(_tray, TRAY, 0.3, 0.12)
		"drop":
			# The fork, four times.
			if not _fork:
				return
			var f := Kit.new()
			f.box(Vector3(0.016, 0.11, 0.005), "#dfe5e3", Vector3(0, 0.03, 0))
			for i in 3:
				f.box(Vector3(0.0035, 0.034, 0.004), "#dfe5e3", Vector3((i - 1) * 0.0062, 0, 0))
			var fork := f.done()
			add_child(fork)
			_above(fork)
			fork.position = Vector3(0.34, TOP + 0.12, 0.02)
			var t := create_tween()
			for i in 4:
				var at := TRAY + Vector3(-0.045 + i * 0.03, 0.048, 0.014 * (1 - 2 * (i % 2)))
				t.tween_property(fork, "position", at + Vector3(0, 0.05, 0), 0.09 if i else 0.16)
				t.tween_property(fork, "position", at - Vector3(0, 0.008, 0), 0.05)
				t.tween_callback(_hole.bind(at))
			t.tween_property(fork, "position", Vector3(0.34, TOP + 0.1, 0.02), 0.2)
			t.tween_callback(fork.queue_free)
		"shut":
			_swing = 1.0
			var n := _tray
			var t := create_tween()
			t.tween_interval(0.16)
			t.tween_property(n, "position", Vector3(INSIDE.x, INSIDE.y + 0.05, 0.1), 0.16)
			t.tween_property(n, "position", INSIDE, 0.16)
			t.tween_callback(func() -> void: _swing = 0.0)
		"beep", "hum", "stop":
			_pressed[id if what != "hum" else "start"] = 0.16
			if what == "stop":
				_swing = 0.16
		"spill":
			for i in 9:
				var k := Kit.new()
				k.box(Vector3(0.012 + 0.014 * (i % 3), 0.01 + 0.012 * (i % 2), 0.002), Color(FOOD[prep.made.dish]).darkened(0.1), Vector3.ZERO)
				var s := k.done()
				s.position = Vector3(-0.3 + fmod(i * 0.137, 0.33), TOP + 0.07 + fmod(i * 0.083, 0.2), -0.004)
				s.set_meta("mess", true)
				add_child(s)
				_above(s)
			fx.burst(to_global(Vector3(-0.13, TOP + 0.16, -0.1)), {n = 12, colours = [FOOD[prep.made.dish]], speed = 0.5, up = 0.5, gravity = 3.0, life = 0.5, size = 0.014, spread = 0.1})
		"ring":
			_swing = 0.2
			_steam = 1.4
		"take":
			_swing = 1.0
			_steam = 2.0
			var t := create_tween()
			t.tween_interval(0.1)
			t.tween_property(_tray, "position", INSIDE + Vector3(0, 0.03, 0.26), 0.14)
			t.tween_property(_tray, "position", TRAY + Vector3(0.03, 0.12, 0.26), 0.2).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		"clear":
			for n in get_children():
				if n.has_meta("mess"):
					n.queue_free()
			if _tray:
				var n := _tray
				_tray = null
				var t := create_tween()
				t.tween_property(n, "position", Vector3(0.1, TOP - 0.4, 0.55), 0.25).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
				t.tween_callback(n.queue_free)
			var i := 0
			for id_: String in _boxes:
				var b: Node3D = _boxes[id_]
				b.visible = true
				var t := _hop(b, _home(i), 0.28, 0.04)
				t.parallel().tween_property(b, "rotation", Vector3(-0.16, 0.1 - i * 0.05, 0), 0.28)
				i += 1
		"no":
			_pressed[id] = 0.1


func _hole(at: Vector3) -> void:
	if not is_instance_valid(_film):
		return
	var k := Kit.new()
	for i in 3:
		k.box(Vector3(0.005, 0.0015, 0.006), "#3a1d10", Vector3((i - 1) * 0.0075, 0.0422, 0))
	var h := k.done()
	h.position = Vector3(at.x - TRAY.x, 0, at.z - TRAY.z)
	_film.add_child(h)
	_above(h)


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
		if _tray:
			_tray.rotation.y += dt * 2.4
			_tray.position.y = INSIDE.y + sin(_t * 60.0) * 0.0006
	for id: String in _pressed.keys():
		var b: Node3D = Models.part(get_parent(), "b_" + id)
		_pressed[id] -= dt
		if b:
			b.position.z = Machines.OVEN.z + (0.002 if _pressed[id] > 0.0 else 0.008)
		if _pressed[id] <= 0.0:
			_pressed.erase(id)
	if is_instance_valid(_clock):
		var words: String = (prep as MealPrep).screen()
		var under: String = {"low": "LOW", "mid": "MED", "high": "HIGH"}[prep.made.power] if not prep.made.rang else ""
		if words + under != _said:
			_said = words + under
			Machines.write_clock(_clock, words, under)
	if _steam > 0.0 or on and prep.made.ran > 40.0 and fmod(_t, 0.5) < dt:
		_steam -= dt
		if fmod(_t, 0.11) < dt:
			fx.puff(to_global((_tray.position if _tray and prep.finished else Vector3(-0.2 + randf_range(-0.08, 0.08), TOP + 0.3, 0.0)) + Vector3(0, 0.05, 0)), "#c9d2cc", 0.012)
