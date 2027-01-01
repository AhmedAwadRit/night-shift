class_name PrepBench
extends Node3D
## What one works with at the coffee machine, standing on the real machine in the shop: cups, jug, sugar, lids. It shows a
## Prep and decides nothing. Everything is in the machine's own axes: x right, z towards whoever works there.

const Models := preload("res://view/room/models.gd")
const Kit := preload("res://view/room/kit.gd")
const TOP := 0.91
const TRAY := Vector3(0.0, 0.952, 0.205)
const SPOUT := 1.236
const KNOB := Vector3(-0.021, 1.268, 0.362)
const SIZE := {"small": Vector3(0.040, 0.051, 0.125), "large": Vector3(0.044, 0.060, 0.175)}   # foot, rim, height
const HOME := {
	"small": Vector3(-0.33, TOP, 0.27), "large": Vector3(-0.2, TOP, 0.33), "milk": Vector3(0.215, TOP, 0.33), "sugar": Vector3(0.34, TOP, 0.17),
	"lid": Vector3(-0.4, TOP + 0.14, 0.12), "salt": Vector3(0.09, TOP, 0.385), "plantfood": Vector3(0.09, TOP, 0.385), "can": Vector3(0.09, TOP, 0.385),
}
const COFFEE := Color("#2a130a")
const LATTE := Color("#b98a5c")
const PAPER := Color("#efe6d0")
const BAND := Color("#e2672f")

var prep: Prep
var fx: WorldFx
var _t := 0.0
var _cup: Node3D
var _liquid: MeshInstance3D
var _ink: ShaderMaterial
var _stream: MeshInstance3D
var _stream_ink: ShaderMaterial
var _jug := Node3D.new()
var _knob: Node3D
var _knob_k := 0.0
var _lid: Node3D
var _extra: Node3D
var _bits: Array[Node3D] = []
var _shown := 0.0
var _puff := 0.0
var _milk_k := 0.0


## How the camera stands for this, looking at `on`, the machine.
static func pose(on: Node3D) -> Dictionary:
	return {target = on.global_position + Vector3(0.02, 1.1, 0.2), yaw = 20.0, pitch = 27.0, view = 0.98}


func _init(p: Prep, fx_: WorldFx) -> void:
	name = "PrepBench"
	prep = p
	fx = fx_
	prep.happened.connect(_on)
	for id: String in ["small", "large"]:
		# A few of each, one in the other, mouths up.
		for i in 4:
			var c := _paper_cup(id)
			c.position = HOME[id] + Vector3(0, i * 0.022, 0)
			add_child(c)
	_jug.add_child(_pot())
	_jug.position = HOME.milk
	add_child(_jug)
	var s := Kit.new()
	s.round_([[0.0, 0.034], [0.055, 0.04], [0.06, 0.034]], "#e9e4d6", Vector3.ZERO, Vector3.ZERO, 10)
	s.round_([[0.058, 0.03], [0.064, 0.022]], "#ffffff", Vector3.ZERO, Vector3.ZERO, 8)
	var pot := s.done()
	pot.position = HOME.sugar + Vector3(-0.03, 0, 0.12)
	add_child(pot)
	var want: String = prep.order.get("extra", "")
	if want:
		_extra = _odd(want)
		_extra.position = HOME[want]
		add_child(_extra)
	var n := Kit.new()
	n.round_([[-0.016, 0.006], [-0.012, 0.017], [0.006, 0.02], [0.014, 0.012]], "#c8321f", Vector3.ZERO, Vector3.ZERO, 10)
	_knob = n.done()
	_knob.position = KNOB
	add_child(_knob)
	_ink = HouseMaterial.plain(COFFEE)
	_stream_ink = HouseMaterial.plain(COFFEE)
	var b := BoxMesh.new()
	b.size = Vector3(0.011, 1.0, 0.011)
	_stream = MeshInstance3D.new()
	_stream.mesh = b
	_stream.material_override = _stream_ink
	_stream.visible = false
	add_child(_stream)
	_above(self)


func _paper_cup(id: String) -> Node3D:
	var q: Vector3 = SIZE[id]
	var k := Kit.new()
	var ring := func(h: float, more := 0.0) -> Array:
		var r := lerpf(q.x, q.y, h) + more
		return range(16).map(func(i: int) -> Vector3: return Vector3(cos(TAU * i / 16.0) * r, h * q.z, sin(TAU * i / 16.0) * r))
	k.loft([ring.call(0.0), ring.call(0.24)], PAPER)
	k.loft([ring.call(0.24), ring.call(0.24, 0.0012), ring.call(0.74, 0.0012), ring.call(0.74)], BAND)
	k.loft([ring.call(0.74), ring.call(0.985), ring.call(0.985, 0.0025), ring.call(1.015, 0.0025), ring.call(1.015, -0.003)], PAPER)
	k.loft([ring.call(1.015, -0.003), ring.call(0.06, -0.003)], "#d8ccb0")
	k.round_([[0.0, 0.001], [q.z * 0.06, q.x - 0.002]], "#c9bb9c", Vector3.ZERO, Vector3.ZERO, 16)
	return k.done()


func _pot() -> Node3D:
	var k := Kit.new()
	k.round_([[0.0, 0.042], [0.06, 0.047], [0.1, 0.036], [0.13, 0.042], [0.13, 0.038], [0.1, 0.031]], "#b7c1c0", Vector3.ZERO, Vector3.ZERO, 12)
	k.box(Vector3(0.030, 0.012, 0.014), "#56605f", Vector3(0.050, 0.102, 0))
	k.box(Vector3(0.012, 0.070, 0.014), "#56605f", Vector3(0.066, 0.036, 0))
	k.box(Vector3(0.026, 0.012, 0.014), "#56605f", Vector3(0.056, 0.030, 0))
	k.box(Vector3(0.022, 0.012, 0.022), "#c7d0cf", Vector3(-0.046, 0.12, 0))
	k.round_([[0.108, 0.034], [0.11, 0.03]], "#fbf7ea", Vector3.ZERO, Vector3.ZERO, 12)
	return k.done()


## Nothing of this is seen in the floor.
static func _above(n: Node) -> void:
	Stage.show_only(n, Stage.ABOVE)


## The things only some people ask for.
func _odd(id: String) -> Node3D:
	if id != "can":
		var m := Models.get_one("products", id)
		m.scale = Vector3.ONE * 0.62
		return m
	var k := Kit.new()
	k.box(Vector3(0.1, 0.105, 0.05), "#b3261a", Vector3.ZERO)
	k.box(Vector3(0.06, 0.05, 0.054), "#8e1c13", Vector3(0, 0.026, 0))
	k.box(Vector3(0.05, 0.012, 0.014), "#7c1710", Vector3(0.012, 0.122, 0))
	k.box(Vector3(0.012, 0.02, 0.014), "#7c1710", Vector3(-0.008, 0.104, 0))
	k.box(Vector3(0.012, 0.02, 0.014), "#7c1710", Vector3(0.032, 0.104, 0))
	k.round_([[0.0, 0.013], [0.026, 0.011]], "#1c1a18", Vector3(-0.034, 0.104, 0), Vector3(0, 0, 0.35), 8)
	return k.done()


## Where a thing is, in the world: for the pointer and its label.
func place(id: String) -> Vector3:
	var at: Vector3 = HOME.get(id, TRAY)
	match id:
		"black":
			at = KNOB + Vector3(0, 0.02, 0)
		"small", "large":
			at += Vector3(0, SIZE[id].z * 0.75 + 0.05, 0)
		"milk", "salt", "plantfood", "can":
			at += Vector3(0, 0.07, 0)
		"sugar":
			at += Vector3(-0.03, 0.04, 0.12)
		"take":
			at = TRAY + Vector3(0, 0.13, 0)
		"clear":
			at = TRAY + Vector3(0.0, 0.02, 0.09)
	return to_global(at)


func _on(what: String, id: String) -> void:
	match what:
		"cup":
			_shown = 0.0
			_cup = _paper_cup(id)
			_cup.position = HOME[id] + Vector3(0, 0.1, 0)
			add_child(_cup)
			_liquid = MeshInstance3D.new()
			var d := CylinderMesh.new()
			d.top_radius = 1.0
			d.bottom_radius = 1.0
			d.height = 0.002
			d.radial_segments = 14
			_liquid.mesh = d
			_liquid.material_override = _ink
			_liquid.visible = false
			_cup.add_child(_liquid)
			_above(_cup)
			_hop(_cup, TRAY, 0.24, 0.05)
		"drop":
			var from := place(id)
			for i in 1 if id == "sugar" else 4:
				var k := Kit.new()
				var c: String = {"sugar": "#ffffff", "salt": "#f4f7f7", "plantfood": "#5fb545"}.get(id, "#e08a2c")
				k.box(Vector3.ONE * (0.016 if id == "sugar" else 0.008), c, Vector3.ZERO)
				var b := k.done()
				_above(b)
				add_child(b)
				b.global_position = from
				_bits.append(b)
				var t := create_tween()
				t.tween_interval(i * 0.05)
				t.tween_property(b, "position", TRAY + Vector3(randf_range(-0.012, 0.012), 0.3, 0), 0.14).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
				t.tween_property(b, "position:y", TRAY.y + 0.05, 0.16).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
				t.tween_callback(b.queue_free)
			if id != "sugar" and _extra:
				var t := create_tween()
				t.tween_property(_extra, "rotation:z", 0.9, 0.12)
				t.tween_interval(0.25)
				t.tween_property(_extra, "rotation:z", 0.0, 0.2)
		"lid":
			var q: Vector3 = SIZE[prep.made.cup]
			var k := Kit.new()
			k.round_([[-0.006, q.y + 0.004], [0.006, q.y + 0.004], [0.008, q.y - 0.002], [0.02, q.y - 0.008], [0.02, q.y - 0.013], [0.016, q.y - 0.016]], "#2b211d", Vector3.ZERO, Vector3.ZERO, 14)
			k.box(Vector3(0.014, 0.003, 0.006), "#0d0908", Vector3(0, 0.018, q.y - 0.02))
			_lid = k.done()
			_above(_lid)
			_lid.position = HOME.lid - TRAY + Vector3(0, 0.05, 0)
			_cup.add_child(_lid)
			var t := _hop(_lid, Vector3(0, q.z, 0), 0.26, 0.12)
			t.tween_property(_cup, "scale:y", 0.94, 0.05)
			t.tween_property(_cup, "scale:y", 1.0, 0.09)
		"take":
			var t := create_tween()
			t.tween_property(_cup, "position", TRAY + Vector3(0.02, 0.12, 0.3), 0.3).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		"clear":
			if _cup:
				var c := _cup
				_cup = null
				_liquid = null
				var t := create_tween()
				t.tween_property(c, "position", TRAY + Vector3(0.12, -0.5, 0.35), 0.3).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
				t.parallel().tween_property(c, "rotation:z", -1.4, 0.3)
				t.tween_callback(c.queue_free)
		"spill":
			for i in 3:
				fx.burst(to_global(TRAY + Vector3(0, SIZE[prep.made.cup].z, 0.03)), {n = 7, colours = [COFFEE.to_html(), "#5a3018"], speed = 0.35, up = 0.25, gravity = 3.0, life = 0.7, size = 0.02, spread = 0.2})
		"no":
			if _cup:
				var t := create_tween()
				for x: float in [0.008, -0.008, 0.005, 0.0]:
					t.tween_property(_cup, "position:x", TRAY.x + x, 0.04)


## From where it is to there, in an arc.
func _hop(n: Node3D, to: Vector3, secs: float, high: float) -> Tween:
	var from := n.position
	var t := create_tween()
	t.tween_method(func(k: float) -> void: n.position = from.lerp(to, k) + Vector3(0, sin(k * PI) * high, 0), 0.0, 1.0, secs).set_ease(Tween.EASE_IN_OUT).set_trans(Tween.TRANS_SINE)
	return t


func _process(dt: float) -> void:
	_t += dt
	var milk := prep.held == "milk"
	var pours := prep.held != "" and _cup != null
	_milk_k = move_toward(_milk_k, 1.0 if milk else 0.0, dt * 7.0)
	var k := smoothstep(0.0, 1.0, _milk_k)
	_jug.position = (HOME.milk as Vector3).lerp(Vector3(0.115, 1.19, 0.205), k)
	_jug.rotation.z = k * 1.05
	_knob_k = lerpf(_knob_k, 1.0 if prep.held == "black" else 0.0, 1.0 - exp(-26.0 * dt))
	_knob.position = KNOB + Vector3(0, -0.02, 0.004) * _knob_k
	_stream.visible = pours and (not milk or _milk_k > 0.7)
	if not _cup:
		return
	var q: Vector3 = SIZE[prep.made.cup] if prep.made.cup else SIZE.small
	var have: float = prep.made.black + prep.made.milk
	_shown = lerpf(_shown, have, 1.0 - exp(-14.0 * dt))
	var y := lerpf(0.012, q.z - 0.004, clampf(_shown, 0.0, 1.0))
	if _liquid:
		_liquid.visible = _shown > 0.01
		var r := lerpf(q.x, q.y, y / q.z) - 0.0045
		_liquid.scale = Vector3(r, 1.0, r)
		_liquid.position.y = y + (sin(_t * 31.0) * 0.0012 if pours else 0.0)
		var white: float = prep.made.milk / maxf(0.01, have)
		_ink.set_shader_parameter("albedo", COFFEE.lerp(LATTE, clampf(white * 2.2, 0.0, 1.0)))
	if pours:
		var top := 1.225 if milk else SPOUT
		var foot := _cup.position.y + y
		_stream.scale = Vector3(1.0 + sin(_t * 40.0) * 0.15, maxf(0.001, top - foot), 1.0)
		_stream.position = Vector3(0.0 if not milk else 0.022, (top + foot) / 2.0, TRAY.z)
		_stream_ink.set_shader_parameter("albedo", Color("#f7f2e4") if milk else COFFEE.lightened(0.08))
		if not milk:
			# The old machine shakes while it works.
			_cup.position.x = TRAY.x + sin(_t * 70.0) * 0.0016
	_puff -= dt
	if _puff < 0.0 and _shown > 0.15 and not prep.made.lid:
		_puff = 0.12 if pours else 0.34
		fx.puff(to_global(TRAY + Vector3(randf_range(-0.02, 0.02), q.z + 0.012, randf_range(-0.015, 0.015))), "#b9c4bd", 0.011)
