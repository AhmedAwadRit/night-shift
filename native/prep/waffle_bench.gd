class_name WaffleBench
extends PrepBench
## What one works with at the waffle iron: batter in a jug, three things for the top, paper. The iron itself opens, shuts
## and turns over (view/room/machines.gd).

const Machines := preload("res://view/room/machines.gd")
const TOP := Machines.TOP
const JUG := Vector3(-0.3, TOP, 0.03)
const TOPS := {"syrup": Vector3(0.28, TOP, -0.1), "cream": Vector3(0.37, TOP, 0.03), "berries": Vector3(0.3, TOP, 0.17)}
const PAPER := Vector3(-0.3, TOP, 0.26)
const PLATE := Vector3(0.0, TOP + 0.002, 0.3)
const WIDE := 0.215
const OPEN := 1.75

var _iron: Node3D
var _upper: Node3D
var _jug: Node3D
var _things := {}
var _batter: Node3D
var _batter_ink: ShaderMaterial
var _stream: MeshInstance3D
var _waffle: Node3D
var _lid := 1.0
var _turn := 0.0
var _tilt := 0.0
var _steam := 0.0


func _init(p: Prep, fx_: WorldFx) -> void:
	super(p, fx_)
	# A bottle of syrup, a can of cream, a bowl of berries.
	var k := Kit.new()
	k.round_([[0.0, 0.03], [0.075, 0.032], [0.1, 0.014], [0.125, 0.012]], "#8a3b10", Vector3.ZERO, Vector3.ZERO, 12)
	k.round_([[0.125, 0.015], [0.14, 0.015], [0.155, 0.006]], "#f0b43a", Vector3.ZERO, Vector3.ZERO, 10)
	k.round_([[0.02, 0.0325], [0.065, 0.0325]], "#f6e7c0", Vector3.ZERO, Vector3.ZERO, 12)
	_things["syrup"] = k.done()
	k = Kit.new()
	k.round_([[0.0, 0.028], [0.13, 0.028], [0.142, 0.018]], "#3d7fc2", Vector3.ZERO, Vector3.ZERO, 12)
	k.round_([[0.04, 0.0285], [0.1, 0.0285]], "#f4f4ee", Vector3.ZERO, Vector3.ZERO, 12)
	k.round_([[0.142, 0.009], [0.168, 0.006]], "#f4f4ee", Vector3.ZERO, Vector3.ZERO, 8)
	_things["cream"] = k.done()
	k = Kit.new()
	k.round_([[0.0, 0.03], [0.035, 0.056], [0.04, 0.057], [0.04, 0.051], [0.03, 0.046]], "#dfe6e4", Vector3.ZERO, Vector3.ZERO, 14)
	for i in 13:
		k.round_([[0.0, 0.008], [0.009, 0.0105], [0.017, 0.005]], "#b3203c" if i % 3 else "#3b2f78", Vector3(sin(i * 2.4) * 0.011 * sqrt(i), 0.03, cos(i * 2.4) * 0.011 * sqrt(i)), Vector3.ZERO, 7)
	_things["berries"] = k.done()
	for id: String in _things:
		_things[id].position = TOPS[id]
		add_child(_things[id])
	# Batter on the lower half, from a spoonful to all of it.
	_batter = Node3D.new()
	_batter_ink = HouseMaterial.plain(Color("#f0d48a"))
	_batter_ink.set_shader_parameter("shine", 0.35)
	var d := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.94
	c.bottom_radius = 1.0
	c.height = 0.009
	c.radial_segments = 11
	d.mesh = c
	d.material_override = _batter_ink
	_batter.add_child(d)
	_batter.visible = false
	_stream = MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(0.014, 1.0, 0.014)
	_stream.mesh = b
	_stream.material_override = _batter_ink
	_stream.visible = false
	add_child(_stream)
	_above(self)


func _enter_tree() -> void:
	super()
	_iron = Models.part(get_parent(), "iron")
	_upper = Models.part(get_parent(), "upper")
	_jug = Models.part(get_parent(), "jug")
	if _iron:
		_iron.add_child(_batter)
		_above(_batter)
	if _upper:
		_upper.rotation.x = -OPEN


func _exit_tree() -> void:
	super()
	for n: Node3D in [_batter, _waffle]:
		if is_instance_valid(n):
			n.queue_free()
	if is_instance_valid(_iron):
		_iron.rotation = Vector3.ZERO
	if is_instance_valid(_upper):
		_upper.rotation = Vector3.ZERO
	if is_instance_valid(_jug):
		_jug.position = JUG
		_jug.rotation = Vector3.ZERO


func _pose(on: Node3D) -> Dictionary:
	return {target = on.global_position + Vector3(0.01, 1.05, 0.09), yaw = 9.0, pitch = 38.0, view = 0.8}


func place(id: String) -> Vector3:
	match id:
		"batter":
			return to_global(JUG + Vector3(0, 0.17, 0))
		"shut":
			return to_global(Machines.IRON + Vector3(0.0, 0.24, -0.14))
		"turn":
			return to_global(Machines.IRON + Vector3(-0.17, 0.07, 0.03))
		"open":
			return to_global(Machines.IRON + Vector3(0.0, 0.05, 0.2))
		"wrap":
			return to_global(PAPER + Vector3(0, 0.05, 0))
		"take":
			return to_global(PLATE + Vector3(0, 0.1, 0))
		"clear":
			return to_global(Vector3(0.14, TOP, 0.37))
	return to_global(TOPS[id] + Vector3(0, 0.19 if id != "berries" else 0.08, 0)) if TOPS.has(id) else global_position


static func _baked(v: float) -> Color:
	var steps := [[0.0, Color("#f0d48a")], [0.4, Color("#eebf66")], [0.58, Color("#d98f34")], [0.8, Color("#8f4f1c")], [1.0, Color("#241812")]]
	for i in steps.size() - 1:
		if v <= steps[i + 1][0]:
			return (steps[i][1] as Color).lerp(steps[i + 1][1], (v - steps[i][0]) / (steps[i + 1][0] - steps[i][0]))
	return steps.back()[1]


func _on(what: String, id: String) -> void:
	match what:
		"lid":
			if id == "wrap":
				var k := Kit.new()
				k.box(Vector3(WIDE + 0.03, 0.003, 0.12), "#f6ecd2", Vector3(0, 0.0, 0.066))
				k.box(Vector3(WIDE + 0.03, 0.05, 0.004), "#f6ecd2", Vector3(0, 0.0, 0.124), Vector3(-0.2, 0, 0))
				k.box(Vector3(WIDE + 0.032, 0.014, 0.005), "#d9442c", Vector3(0, 0.024, 0.1245), Vector3(-0.2, 0, 0))
				var paper := k.done()
				_waffle.add_child(paper)
				_above(paper)
				paper.position = PAPER - _waffle.position + Vector3(0, 0.05, 0)
				_hop(paper, Vector3.ZERO, 0.26, 0.05)
				return
			_lid = 0.0
		"drip":
			for i in 3:
				fx.burst(to_global(Machines.IRON + Vector3(-0.1 + i * 0.1, -0.01, 0.13)), {n = 5, colours = ["#f0d48a", "#e2bd62"], speed = 0.25, up = 0.1, gravity = 3.0, life = 0.7, size = 0.016, spread = 0.1})
		"turn":
			_turn += PI
		"open":
			_lid = 1.0
			_out()
		"drop":
			_top(id)
		"take":
			create_tween().tween_property(_waffle, "position", _waffle.position + Vector3(0.02, 0.12, 0.34), 0.3).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		"clear":
			_lid = 1.0
			if is_instance_valid(_waffle):
				var n := _waffle
				_waffle = null
				var t := create_tween()
				t.tween_property(n, "position", Vector3(0.1, TOP - 0.4, 0.6), 0.25).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
				t.tween_callback(n.queue_free)
		"no":
			_steam = 0.0


## The iron opens, and it lies on the paper in front, with the side up that had the heat last.
func _out() -> void:
	_waffle = Node3D.new()
	var up := Machines.waffle(WIDE, _baked(prep.made.b))
	var down := Machines.waffle(WIDE * 0.995, _baked(prep.made.a))
	down.scale.y = 0.6
	up.position.y = 0.008
	up.scale.y = 0.7
	_waffle.add_child(down)
	_waffle.add_child(up)
	if prep.made.batter > 1.05:
		var k := Kit.new()
		k.box(Vector3(WIDE + 0.05, 0.004, WIDE + 0.04), _baked(prep.made.b * 1.15), Vector3(0, 0.004, 0))
		_waffle.add_child(k.done())
	add_child(_waffle)
	_above(_waffle)
	_waffle.position = Machines.IRON + Vector3(0, 0.02, 0.0)
	_hop(_waffle, PLATE, 0.42, 0.12)
	_steam = -1.2


func _top(id: String) -> void:
	var b: Node3D = _things[id]
	var t := create_tween()
	var home: Vector3 = TOPS[id]
	t.tween_property(b, "position", PLATE + Vector3(0.07, 0.17, 0.0), 0.16)
	t.parallel().tween_property(b, "rotation:z", 2.2 if id != "berries" else 1.0, 0.16)
	t.tween_interval(0.34)
	t.tween_property(b, "position", home, 0.18)
	t.parallel().tween_property(b, "rotation:z", 0.0, 0.18)
	var n: int = {"syrup": 16, "cream": 7, "berries": 9}[id]
	for i in n:
		var k := Kit.new()
		var at := Vector3.ZERO
		match id:
			"syrup":
				var q := i / 15.0
				at = Vector3(-0.08 + q * 0.16, 0.0225, sin(q * 15.0) * 0.06)
				k.box(Vector3(0.022, 0.003, 0.017), "#7a2f0c" if i % 2 else "#9a4414", Vector3.ZERO)
			"cream":
				var q := i * 1.05
				at = Vector3(cos(q) * 0.017 * (1.0 - i / 9.0), 0.022 + i * 0.006, sin(q) * 0.017 * (1.0 - i / 9.0))
				k.round_([[0.0, 0.026 - i * 0.0028], [0.009, 0.028 - i * 0.003], [0.014, 0.012]], "#fffaf0", Vector3.ZERO, Vector3.ZERO, 9)
			"berries":
				at = Vector3(sin(i * 2.4) * 0.024 * sqrt(i + 1.0), 0.022 + (0.022 if i < 2 and prep.made.cream else 0.0), cos(i * 2.4) * 0.024 * sqrt(i + 1.0))
				k.round_([[0.0, 0.007], [0.008, 0.009], [0.015, 0.004]], "#b3203c" if i % 3 else "#3b2f78", Vector3.ZERO, Vector3.ZERO, 7)
		var m := k.done()
		m.visible = false
		_waffle.add_child(m)
		_above(m)
		m.position = at + Vector3(0.02, 0.12, 0)
		m.rotation.y = i * 0.8
		var f := create_tween()
		f.tween_interval(0.17 + i * 0.3 / n)
		f.tween_callback(m.show)
		f.tween_property(m, "position", at, 0.1).set_ease(Tween.EASE_IN)


func _process(dt: float) -> void:
	super(dt)
	if is_instance_valid(_upper):
		_upper.rotation.x = lerp_angle(_upper.rotation.x, -OPEN * _lid, 1.0 - exp(-14.0 * dt))
	if is_instance_valid(_iron):
		_iron.rotation.z = lerpf(_iron.rotation.z, _turn, 1.0 - exp(-10.0 * dt))
		if prep.made.open and absf(_iron.rotation.z - _turn) < 0.05 and _turn > 0.0:
			_turn = 0.0
			_iron.rotation.z = 0.0
	var h := prep.held == "batter"
	_tilt = move_toward(_tilt, 1.0 if h else 0.0, dt * 6.0)
	if is_instance_valid(_jug):
		var k := smoothstep(0.0, 1.0, _tilt)
		_jug.position = JUG.lerp(Machines.IRON + Vector3(-0.13, 0.11, 0.0), k)
		_jug.rotation.z = -1.05 * k
	var v: float = clampf(prep.made.batter, 0.0, 1.12)
	_batter.visible = v > 0.01 and not prep.made.open
	# Round until it meets the edge, and then it has to be square.
	var r := 0.03 + 0.105 * sqrt(v)
	_batter.scale = Vector3(r, 1.0 + v * 0.4, r)
	_batter.position = Vector3(0, 0.006, 0)
	_batter_ink.set_shader_parameter("albedo", _baked(maxf(prep.made.a, prep.made.b) * 0.9 if prep.made.shut else 0.0))
	_stream.visible = h and _tilt > 0.75
	if _stream.visible:
		var top := Machines.IRON.y + 0.1
		var foot := Machines.IRON.y + 0.01
		_stream.scale = Vector3(1.0 + sin(_t * 30.0) * 0.15, top - foot, 1.0)
		_stream.position = Vector3(Machines.IRON.x - 0.015, (top + foot) / 2.0, Machines.IRON.z)
	# It steams as long as there is water in it, a lot when it is nearly done, and then it smokes.
	_steam += dt
	var bakes: float = prep.made.b if prep.made.turned else prep.made.a
	var every := 0.3 if bakes < 0.4 else 0.09 if bakes < 0.72 else 0.12
	if (prep.made.shut and not prep.made.open or _steam < 0.0) and fmod(_t, every) < dt:
		var at := Machines.IRON + Vector3(randf_range(-0.13, 0.13), 0.03, 0.12) if _steam >= 0.0 else PLATE + Vector3(randf_range(-0.08, 0.08), 0.04, randf_range(-0.08, 0.08))
		fx.puff(to_global(at), "#d5ddd6" if bakes < 0.78 else "#3b3633", 0.014 if bakes < 0.4 else 0.02)
