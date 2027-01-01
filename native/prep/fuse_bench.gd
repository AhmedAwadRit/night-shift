class_name FuseBench
extends PrepBench
## The fuse box from close by: five in a row, one of them black, four spares under them and a switch. The box and its
## door hang on the wall already (view/room/night_things.gd); what is in it is this one's as long as somebody is at it.

const Works := preload("res://view/room/works.gd")
const SWITCH := Vector3(0.0, 0.07, Works.FACE)

var _box := Node3D.new()
var _fuses: Array[Node3D] = []
var _spares := {}
var _lever: Node3D
var _new: Node3D
var _flick := 0.0
var _hid: Array[Node3D] = []


func _init(p: Prep, fx_: WorldFx) -> void:
	super(p, fx_)
	var m := p as FuseMend
	# The place it is given is a little in front of the wall, on the floor.
	_box.position = Works.FOOT - Vector3(0.1, 0, 0)
	_box.rotation.y = PI / 2.0
	add_child(_box)
	_box.add_child(Works.plate(m.row))
	for i in m.row.size():
		var f := Works.fuse(m.row[i], i == m.dead)
		f.position = Works.at_row(i)
		_box.add_child(f)
		_fuses.append(f)
	for i in FuseMend.COLOURS.size():
		for j in 2:
			var f := Works.fuse(FuseMend.COLOURS[i])
			f.position = Works.at_spare(i) + Vector3(0, 0, -0.012 + j * 0.006)
			_box.add_child(f)
			_spares[FuseMend.COLOURS[i]] = f
	var k := Kit.new()
	k.box(Vector3(0.05, 0.085, 0.006), "#e9dcb9", SWITCH + Vector3(0, -0.042, -0.006))
	k.box(Vector3(0.02, 0.07, 0.003), "#0c1110", SWITCH + Vector3(0, -0.035, -0.001))
	k.box(Vector3(0.07, 0.02, 0.002), "#d9b36a", SWITCH + Vector3(-0.085, -0.01, -0.004))
	k.box(Vector3(0.07, 0.02, 0.002), "#d9b36a", SWITCH + Vector3(0.085, -0.01, -0.004))
	_box.add_child(k.done())
	_lever = Works.lever()
	_lever.position = SWITCH
	_box.add_child(_lever)
	_above(self)


func _enter_tree() -> void:
	super()
	for n in get_tree().get_nodes_in_group("fuse_works"):
		_hid.append(n)
		n.visible = false


func _exit_tree() -> void:
	super()
	for n in _hid:
		if is_instance_valid(n):
			n.visible = true


func _pose(on: Node3D) -> Dictionary:
	return {target = on.global_position + Vector3(0.0, 1.21, 0.0), yaw = 64.0, pitch = 17.0, view = 0.6}


func place(id: String) -> Vector3:
	if id.begins_with("fuse_"):
		return _box.to_global(Works.at_row(id.trim_prefix("fuse_").to_int()) + Vector3(0, 0.012, 0.03))
	match id:
		"cover":
			return _box.to_global(Vector3(0.12, 0.2, 0.05))
		"switch":
			return _box.to_global(SWITCH + Vector3(0, 0.02, 0.02))
	return _box.to_global(Works.at_spare(FuseMend.COLOURS.find(id)) + Vector3(0, 0.014, 0.03))


func _on(what: String, id: String) -> void:
	var m := prep as FuseMend
	match what:
		"cup":
			# Turned out of its thread, and dropped. A black one leaves some of itself behind.
			var f := _new if is_instance_valid(_new) else _fuses[m.dead]
			var burnt := f != _new
			if burnt:
				fx.puff(_box.to_global(f.position + Vector3(0, 0.02, 0.03)), "#2b2624", 0.02)
			var t := create_tween()
			t.tween_property(f, "rotation:z", -2.6, 0.18)
			t.parallel().tween_property(f, "position:z", Works.FACE + 0.05, 0.18)
			t.tween_property(f, "position", f.position + Vector3(0.04, -0.5, 0.16), 0.28).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
			t.tween_callback(f.queue_free)
			_new = null
		"drop":
			_new = Works.fuse(id)
			_box.add_child(_new)
			_above(_new)
			_new.position = Works.at_spare(FuseMend.COLOURS.find(id))
			_new.rotation.z = 2.6
			var to := Works.at_row(m.dead)
			var n := _new
			var t := create_tween()
			t.tween_method(func(q: float) -> void:
				if is_instance_valid(n):
					n.position = Works.at_spare(FuseMend.COLOURS.find(id)).lerp(to, q) + Vector3(0, 0, 0.06 * sin(q * PI) + 0.012 * q), 0.0, 1.0, 0.2)
			t.tween_property(n, "position", to, 0.16)
			t.parallel().tween_property(n, "rotation:z", 0.0, 0.16)
		"pop":
			_flick = 0.28
			for i in 2:
				fx.burst(_box.to_global(Works.at_row(m.dead) + Vector3(0, 0, 0.03)), {n = 14, colours = ["#fff4c2", "#ffd34d", "#9fd8ff"], speed = 1.3, up = 0.7, gravity = 4.0, life = 0.4, size = 0.012, spread = 0.02})
			fx.puff(_box.to_global(Works.at_row(m.dead) + Vector3(0, 0.03, 0.05)), "#5b5450", 0.03)
			if is_instance_valid(_new):
				var n := _new
				_new = null
				var t := create_tween()
				t.tween_property(n, "position", n.position + Vector3(0.05, 0.05, 0.14), 0.12)
				t.parallel().tween_property(n, "rotation", Vector3(2.0, 1.0, 1.0), 0.12)
				t.tween_property(n, "position", n.position + Vector3(0.1, -0.6, 0.24), 0.3).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
				t.tween_callback(n.queue_free)
		"take":
			_flick = 9.0
		"no":
			if id == "switch":
				_flick = 0.12


func _process(dt: float) -> void:
	super(dt)
	_flick = maxf(0.0, _flick - dt)
	_lever.rotation.x = lerpf(_lever.rotation.x, -0.75 if _flick > 0.0 else 0.75, 1.0 - exp(-24.0 * dt))
	# The black one smokes a little, as long as it is in there.
	var f := _fuses[(prep as FuseMend).dead]
	if not prep.made.out and is_instance_valid(f) and fmod(_t, 0.42) < dt:
		fx.puff(_box.to_global(f.position + Vector3(0, 0.025, 0.02)), "#3b3633", 0.009)
