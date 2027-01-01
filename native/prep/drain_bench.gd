class_name DrainBench
extends PrepBench
## The drain in the floor from close by. Nobody can cut a hole into the shop's floor, so the shaft is painted: three
## frames, each darker and lower on the picture than the one around it, and the water between them comes up and goes down.

const Works := preload("res://view/room/works.gd")
const UP := 0.02
const SIDE := Vector3(-0.3, 0.012, 0.03)
const STAND := Vector3(0.27, 0.0, -0.05)

var _grate: Node3D
var _plunger: Node3D
var _water: MeshInstance3D
var _ink: ShaderMaterial
var _scum: Node3D
var _thing: Node3D
var _hid: Array[Node3D] = []
var _push := 0.0
var _gone := 0.0


func _init(p: Prep, fx_: WorldFx) -> void:
	super(p, fx_)
	var k := Kit.new()
	k.box(Vector3(0.36, 0.014, 0.36), "#6d7b75", Vector3(0, 0.0, 0))
	k.box(Vector3(0.275, 0.002, 0.275), "#3a4540", Vector3(0, 0.0135, 0))
	k.box(Vector3(0.245, 0.002, 0.245), "#18201d", Vector3(0, 0.0145, 0))
	k.box(Vector3(0.2, 0.002, 0.2), "#070b0a", Vector3(0, 0.0155, 0))
	add_child(k.done())
	_ink = HouseMaterial.plain(Color("#4f5d3c"))
	_ink.set_shader_parameter("shine", 0.8)
	_water = MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(1, 0.004, 1)
	_water.mesh = b
	_water.material_override = _ink
	# What floats on it goes round.
	_scum = Node3D.new()
	var sc := Kit.new()
	for i in 9:
		sc.box(Vector3(0.05 + 0.03 * (i % 3), 0.5, 0.05), ["#8f9e66", "#39452a", "#a7b47c"][i % 3], Vector3(sin(i * 2.4) * 0.11 * sqrt(i), 0.0, cos(i * 2.4) * 0.11 * sqrt(i)), Vector3(0, i, 0))
	_scum.add_child(sc.done())
	_water.add_child(_scum)
	add_child(_water)
	_grate = Works.grate()
	_grate.position.y = UP
	add_child(_grate)
	_plunger = Works.plunger()
	_plunger.position = STAND
	add_child(_plunger)
	_thing = Works.finding((p as DrainMend).what)
	_thing.visible = false
	add_child(_thing)
	_above(self)


func _enter_tree() -> void:
	super()
	for n in get_tree().get_nodes_in_group("drain_works"):
		_hid.append(n)
		n.visible = false


func _exit_tree() -> void:
	super()
	for n in _hid:
		if is_instance_valid(n):
			n.visible = true


func _pose(on: Node3D) -> Dictionary:
	return {target = on.global_position + Vector3(0.0, 0.14, 0.0), yaw = 24.0, pitch = 44.0, view = 0.82}


func place(id: String) -> Vector3:
	match id:
		"grate":
			return to_global((SIDE if prep.made.grate else Vector3(0, UP, 0)) + Vector3(0, 0.04, 0))
		"plunger":
			return to_global(Vector3(0.0, 0.2, 0.0))
	return to_global(Vector3(0, 0.1, 0))


func _on(what: String, id: String) -> void:
	match what:
		"open":
			if id == "grate":
				var t := _hop(_grate, SIDE, 0.34, 0.14)
				t.parallel().tween_property(_grate, "rotation", Vector3(0, 0.3, 0), 0.34)
				t.tween_property(_plunger, "position", Vector3(0, 0.07, 0), 0.2)
			elif id == "find":
				_thing.visible = true
				_thing.position = Vector3(0, -0.04, 0)
				_thing.rotation.y = 0.4
				_hop(_thing, Vector3(0, 0.022, 0), 0.34, 0.14)
				_hop(_plunger, STAND, 0.3, 0.12)
				_splash(18, 1.3)
		"thump":
			_push = 1.0
			_splash(9, 0.9)
		"drip":
			_push = 0.6
			fx.burst(to_global(Vector3(0, 0.06, 0)), {n = 5, colours = ["#7c8a5c"], speed = 0.3, up = 0.5, gravity = 4.0, life = 0.4, size = 0.014, spread = 0.08})
		"cup":
			var t := create_tween()
			t.tween_property(_thing, "position", Vector3(0.02, 0.2, 0.06), 0.16)
			t.tween_interval(0.5)
			t.tween_property(_thing, "position", Vector3(0.14, 0.2, 0.5), 0.22).set_ease(Tween.EASE_IN)
			t.tween_callback(_thing.hide)
			_gone = 0.001
		"take":
			var t := _hop(_grate, Vector3(0, UP, 0), 0.28, 0.1)
			t.parallel().tween_property(_grate, "rotation", Vector3.ZERO, 0.28)


func _splash(n: int, hard: float) -> void:
	fx.burst(to_global(Vector3(0, 0.05, 0)), {n = n, colours = ["#5d6b4a", "#8c9a6c", "#46513a"], speed = hard * 0.7, up = hard, gravity = 5.0, life = 0.6, size = 0.018, spread = 0.1})


func _process(dt: float) -> void:
	super(dt)
	var w: float = (prep as DrainMend).water
	if _gone > 0.0:
		_gone = minf(1.0, _gone + dt * 1.6)
	var high := 0.85 if prep.made.up else w
	high *= 1.0 - _gone
	# Low down it is small and dark; full, it stands over the edge.
	var wide := lerpf(0.13, 0.262, high)
	_water.visible = _gone < 1.0
	_water.scale = Vector3(wide, 1.0 + 3.0 * maxf(0.0, high - 0.6), wide)
	_water.position = Vector3(0, 0.017 + 0.008 * high, 0)
	_ink.set_shader_parameter("albedo", Color("#1a2017").lerp(Color("#71824f"), high))
	_scum.rotation.y += dt * (0.5 + 2.0 * absf(w - 0.5))
	_scum.scale.y = 0.016
	_push = maxf(0.0, _push - dt * 4.5)
	if prep.made.grate and not prep.made.up:
		var down := sin(_push * PI)
		_plunger.position.y = lerpf(_plunger.position.y, 0.035 + 0.05 * w - 0.055 * down, 1.0 - exp(-22.0 * dt))
		_plunger.scale = Vector3(1.0 + 0.12 * down, 1.0 - 0.08 * down, 1.0 + 0.12 * down)
	else:
		_plunger.scale = Vector3.ONE
