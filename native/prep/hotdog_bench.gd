class_name HotdogBench
extends PrepBench
## What one works with at the grill: buns, the sausages on the rollers, two bottles, a bowl of onions and paper.

const TOP := 0.91
const TRAY := Vector3(0.0, 0.925, 0.32)
const LONG := 0.15
const HOME := {
	"bun": Vector3(-0.3, TOP, 0.325), "mustard": Vector3(0.424, TOP, 0.33), "ketchup": Vector3(0.424, TOP, 0.24), "onions": Vector3(0.24, TOP, 0.33),
	"wrap": Vector3(-0.155, TOP, 0.34),
}
const SAUCE := {"mustard": "#e0a71e", "ketchup": "#b3211a"}
const PALE := Color("#d99a86")
const GOLD := Color("#a8451f")
const BLACK := Color("#3a1710")
const BUN := Color("#d99b52")

var _links: Array[MeshInstance3D] = []
var _inks: Array[ShaderMaterial] = []
var _plate: Node3D
var _mine: MeshInstance3D
var _bottles := {}
var _rest := {}
var _lines := {}
var _smoke := 0.0


func _init(p: Prep, fx_: WorldFx) -> void:
	super(p, fx_)
	for i in 3:
		var b := _bun()
		b.position = HOME.bun + Vector3((i % 2) * 0.075, 0.05 if i == 2 else 0.0, 0) - (Vector3(0.0375, 0, 0) if i == 2 else Vector3.ZERO) * -1.0
		b.rotation.y = PI / 2.0
		add_child(b)
	for i in prep.rollers.size():
		var m := _sausage()
		var ink := HouseMaterial.plain(PALE)
		m.material_override = ink
		m.position = _roller(i)
		_links.append(m)
		_inks.append(ink)
		add_child(m)
	var k := Kit.new()
	k.round_([[0.0, 0.03], [0.03, 0.045], [0.034, 0.045], [0.026, 0.04]], "#b7c1c0", Vector3.ZERO, Vector3.ZERO, 12)
	for i in 14:
		var a := i * 2.4
		k.box(Vector3(0.016, 0.006, 0.006), ["#e9c98a", "#c98f45", "#f0dcae"][i % 3], Vector3(cos(a) * 0.026 * sqrt(i / 14.0), 0.027 + (i % 3) * 0.003, sin(a) * 0.026 * sqrt(i / 14.0)), Vector3(0, a, 0))
	var bowl := k.done()
	bowl.position = HOME.onions
	add_child(bowl)
	k = Kit.new()
	for i in 5:
		k.box(Vector3(0.085, 0.003, 0.1), "#f3ecd9" if i % 2 else "#e0d6bc", Vector3(0, i * 0.003, 0), Vector3(0, i * 0.03, 0))
	k.box(Vector3(0.03, 0.001, 0.03), "#e2672f", Vector3(0, 0.0155, 0))
	var paper := k.done()
	paper.position = HOME.wrap
	add_child(paper)
	_above(self)


## The bottles are the cart's own.
func _enter_tree() -> void:
	super()
	for s: String in SAUCE:
		var b := Models.part(get_parent(), s)
		if b:
			_bottles[s] = b
			_rest[s] = b.transform


func _exit_tree() -> void:
	super()
	for s: String in _bottles:
		if is_instance_valid(_bottles[s]):
			_bottles[s].transform = _rest[s]


func _pose(on: Node3D) -> Dictionary:
	return {target = on.global_position + Vector3(0.0, 1.0, 0.2), yaw = 14.0, pitch = 33.0, view = 0.86}


static func _roller(i: int) -> Vector3:
	return Vector3(-0.16 + (i % 2) * 0.3, 1.065, 0.095 - (i / 2) * 0.18)


static func _sausage() -> MeshInstance3D:
	var c := CapsuleMesh.new()
	c.radius = 0.019
	c.height = LONG + 0.03
	c.radial_segments = 10
	c.rings = 3
	var m := MeshInstance3D.new()
	m.mesh = c
	m.rotation.z = PI / 2.0
	return m


## Two halves with a gap to lie in, lengthways along x.
static func _bun() -> MeshInstance3D:
	var k := Kit.new()
	for side: float in [-1.0, 1.0]:
		k.round_([[-LONG / 2.0, 0.008], [-LONG / 2.0 + 0.012, 0.022], [LONG / 2.0 - 0.012, 0.022], [LONG / 2.0, 0.008]], BUN if side < 0.0 else BUN.darkened(0.1), Vector3(0, 0.022, side * 0.023), Vector3(0, 0, -PI / 2.0), 10)
	k.box(Vector3(LONG - 0.02, 0.012, 0.036), "#f4dfae", Vector3(0, 0.008, 0))
	return k.done()


func place(id: String) -> Vector3:
	if id.begins_with("sausage_"):
		return to_global(_roller(id.trim_prefix("sausage_").to_int()) + Vector3(0, 0.02, 0.01))
	var at: Vector3 = HOME.get(id, TRAY)
	match id:
		"bun":
			at += Vector3(0.0375, 0.1, 0)
		"mustard", "ketchup":
			at += Vector3(0, 0.2, 0)
		"onions":
			at += Vector3(0, 0.04, 0)
		"wrap":
			at += Vector3(0, 0.02, 0)
		"take":
			at += Vector3(0, 0.07, 0)
		"clear":
			at += Vector3(0.04, 0.0, 0.08)
	return to_global(at)


func _on(what: String, id: String) -> void:
	match what:
		"cup":
			_plate = Node3D.new()
			_plate.add_child(_bun())
			_plate.position = HOME.bun + Vector3(0.04, 0.08, 0)
			_plate.rotation.y = PI / 2.0
			add_child(_plate)
			_above(_plate)
			_hop(_plate, TRAY, 0.24, 0.05)
			create_tween().tween_property(_plate, "rotation:y", 0.0, 0.24)
		"sausage":
			var i := id.trim_prefix("sausage_").to_int()
			_mine = _sausage()
			_mine.material_override = HouseMaterial.plain(_brown(prep.made.brown))
			_mine.position = _roller(i) - TRAY
			_plate.add_child(_mine)
			_above(_mine)
			_hop(_mine, Vector3(0, 0.035, 0), 0.28, 0.09)
			for s in 5:
				fx.puff(to_global(_roller(i)), "#b9c4bd", 0.01)
		"pour":
			if not _lines.has(id):
				var m := MeshInstance3D.new()
				m.material_override = HouseMaterial.plain(Color(SAUCE[id]))
				_lines[id] = m
				_plate.add_child(m)
				_above(m)
		"drop":
			for i in 11:
				var k := Kit.new()
				k.box(Vector3(0.018, 0.005, 0.005), ["#e9c98a", "#c98f45", "#f0dcae"][i % 3], Vector3.ZERO, Vector3(0, i * 1.9, 0.2))
				var b := k.done()
				b.position = Vector3(-LONG / 2.0 + 0.016 + i * 0.012, 0.16 + (i % 3) * 0.02, (i % 3 - 1) * 0.009)
				_plate.add_child(b)
				_above(b)
				var t := create_tween()
				t.tween_interval(i * 0.02)
				t.tween_property(b, "position:y", 0.058 + (i % 2) * 0.003, 0.15).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		"lid":
			var k := Kit.new()
			k.box(Vector3(LONG * 0.72, 0.004, 0.1), "#f3ecd9", Vector3(0.0, -0.002, 0))
			for side: float in [-1.0, 1.0]:
				k.box(Vector3(LONG * 0.72, 0.056, 0.004), "#f3ecd9" if side < 0.0 else "#e7ddc4", Vector3(0, 0, side * 0.045), Vector3(side * -0.18, 0, 0))
				k.box(Vector3(0.03, 0.026, 0.0045), "#e2672f", Vector3(0, 0.014, side * 0.0452), Vector3(side * -0.18, 0, 0))
			var w := k.done()
			w.scale = Vector3(1, 0.02, 1)
			_plate.add_child(w)
			_above(w)
			create_tween().tween_property(w, "scale:y", 1.0, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		"take":
			create_tween().tween_property(_plate, "position", TRAY + Vector3(0.02, 0.12, 0.3), 0.3).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		"clear":
			var p := _plate
			_plate = null
			_mine = null
			_lines.clear()
			if p:
				var t := create_tween()
				t.tween_property(p, "position", TRAY + Vector3(0.12, -0.5, 0.35), 0.3).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
				t.parallel().tween_property(p, "rotation:z", -1.4, 0.3)
				t.tween_callback(p.queue_free)
		"no":
			if _plate:
				var t := create_tween()
				for x: float in [0.008, -0.008, 0.005, 0.0]:
					t.tween_property(_plate, "position:x", TRAY.x + x, 0.04)


static func _brown(b: float) -> Color:
	return PALE.lerp(GOLD, smoothstep(0.1, 0.5, b)) if b < 0.5 else GOLD.lerp(BLACK, smoothstep(0.55, 1.0, b))


## A wavy line of sauce as far as it has come, from left to right, and once more on top if there is too much.
func _line(id: String) -> void:
	var k := Kit.new()
	var n := ceili(clampf(prep.made[id], 0.0, 1.5) * 20.0)
	var side := 0.005 if id == "mustard" else -0.005
	for i in n:
		var x := (i % 20) / 19.0
		k.box(Vector3(0.0085, 0.006, 0.007), SAUCE[id], Vector3(lerpf(-LONG, LONG, x) * 0.47, 0.0535 + (0.005 if i >= 20 else 0.0), side + sin(i * 1.15) * 0.007))
	(_lines[id] as MeshInstance3D).mesh = k.mesh()
	(_lines[id] as MeshInstance3D).material_override = Kit.paint()


func _process(dt: float) -> void:
	super(dt)
	for i in _links.size():
		_links[i].visible = prep.rollers[i] >= 0.0
		_links[i].rotation.x = _t * 1.4 + i
		_inks[i].set_shader_parameter("albedo", _brown(prep.rollers[i]))
	for s: String in _bottles:
		var b: Node3D = _bottles[s]
		var on: bool = prep.held == s and _plate != null
		var x := lerpf(-LONG, LONG, fmod(minf(prep.made[s], 1.499), 1.0)) * 0.47
		# The cart's own axes are ours: both hang under the same fitting, turned the same way.
		var to := Transform3D(Basis(Vector3.RIGHT, PI), TRAY + Vector3(x, 0.275, 0.0)) if on else _rest[s] as Transform3D
		b.transform = b.transform.interpolate_with(to, 1.0 - exp(-20.0 * dt))
		if on:
			_line(s)
	_smoke -= dt
	if _smoke < 0.0:
		_smoke = 0.3
		fx.puff(to_global(_roller(randi() % 4) + Vector3(0, 0.02, 0)), "#a9b4ad", 0.009)
