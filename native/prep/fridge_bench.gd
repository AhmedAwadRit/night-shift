class_name FridgeBench
extends PrepBench
## The foot of the fridge with its grille off: a coil with three lumps of ice on it, a plug in a box on the floor, and
## the side of the door, where one thumps it. Stands in the fridge's own space; its front is towards +z.

const FRONT := 0.425
const COIL := Vector3(-0.02, 0.06, FRONT)
const SOCKET := Vector3(0.3, 0.0, 0.66)
const REST := Vector3(-0.12, 0.004, 0.62)
const THUMP := Vector3(0.43, 0.86, 0.4)
const LUMPS := [Vector3(-0.24, 0.19, 0.03), Vector3(0.0, 0.13, 0.035), Vector3(0.22, 0.2, 0.03)]

var _ice: Array[Node3D] = []
var _plug: Node3D
var _cord: Array[MeshInstance3D] = []
var _scraper: Node3D
var _hand: Node3D
var _hit := 0.0
var _lamp: ShaderMaterial


func _init(p: Prep, fx_: WorldFx) -> void:
	super(p, fx_)
	var k := Kit.new()
	k.box(Vector3(0.76, 0.32, 0.012), "#101817", COIL + Vector3(0, -0.01, -0.006))
	k.box(Vector3(0.8, 0.02, 0.03), "#7f8f8c", COIL + Vector3(0, 0.31, 0.004))
	for s: float in [-1.0, 1.0]:
		k.box(Vector3(0.02, 0.34, 0.03), "#7f8f8c", COIL + Vector3(s * 0.39, -0.02, 0.004))
	# The coil, there and back four times, with fins on it.
	for i in 5:
		var y := 0.045 + i * 0.056
		k.round_([[-0.33, 0.009], [0.33, 0.009]], "#c98a55", COIL + Vector3(0, y, 0.018), Vector3(0, 0, PI / 2.0), 8)
		if i < 4:
			k.round_([[0.0, 0.009], [0.056, 0.009]], "#a86f40", COIL + Vector3(0.33 if i % 2 else -0.33, y, 0.018), Vector3.ZERO, 8)
	for i in 19:
		k.box(Vector3(0.003, 0.25, 0.02), "#8b999d", COIL + Vector3(-0.297 + i * 0.033, 0.032, 0.014))
	# The grille, leaning on the floor beside it.
	for i in 6:
		k.box(Vector3(0.34, 0.012, 0.012), "#59696a", Vector3(-0.64, 0.03 + i * 0.045, 0.46 - i * 0.016), Vector3(-0.35, 0, 0))
	for s: float in [-1.0, 1.0]:
		k.box(Vector3(0.014, 0.27, 0.014), "#59696a", Vector3(-0.64 + s * 0.17, 0.02, 0.463), Vector3(-0.35, 0, 0))
	# A box with a socket in it.
	k.box(Vector3(0.15, 0.05, 0.1), "#e9e2cf", SOCKET)
	k.round_([[0.0, 0.03], [0.002, 0.03]], "#c9c0a8", SOCKET + Vector3(-0.02, 0.05, 0), Vector3.ZERO, 14)
	for s: float in [-1.0, 1.0]:
		k.box(Vector3(0.007, 0.0015, 0.007), "#15110c", SOCKET + Vector3(-0.02 + s * 0.01, 0.0522, 0))
	add_child(k.done())
	_lamp = HouseMaterial.plain(Color("#ff5a3c"))
	_lamp.set_shader_parameter("emission", Color("#ff5a3c"))
	var l := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(0.016, 0.006, 0.016)
	l.mesh = b
	l.material_override = _lamp
	l.position = SOCKET + Vector3(0.05, 0.053, 0.02)
	add_child(l)
	_plug = Node3D.new()
	var g := Kit.new()
	g.round_([[0.0, 0.021], [0.03, 0.023], [0.042, 0.012]], "#23292b", Vector3.ZERO, Vector3.ZERO, 12)
	for s: float in [-1.0, 1.0]:
		g.round_([[-0.018, 0.003], [0.0, 0.003]], "#d5dadb", Vector3(s * 0.01, 0, 0), Vector3.ZERO, 6)
	_plug.add_child(g.done())
	_plug.position = SOCKET + Vector3(-0.02, 0.052, 0)
	add_child(_plug)
	for i in 14:
		var m := MeshInstance3D.new()
		var c := BoxMesh.new()
		c.size = Vector3(0.012, 0.012, 1.0)
		m.mesh = c
		m.material_override = HouseMaterial.plain(Color("#23292b"))
		add_child(m)
		_cord.append(m)
	for i in LUMPS.size():
		var n := _lump(i)
		n.position = COIL + LUMPS[i]
		add_child(n)
		_ice.append(n)
	_scraper = Node3D.new()
	var s_ := Kit.new()
	s_.box(Vector3(0.06, 0.004, 0.045), "#d5dadb", Vector3(0, 0, 0.0))
	s_.box(Vector3(0.022, 0.018, 0.1), "#d8a23a", Vector3(0, -0.006, 0.07))
	_scraper.add_child(s_.done())
	_scraper.position = REST
	add_child(_scraper)
	_above(self)


func _lump(i: int) -> Node3D:
	var k := Kit.new()
	for j in 11:
		var a := j * 2.4
		var r := 0.021 * sqrt(j)
		k.box(Vector3(0.06 - j * 0.0022, 0.05 - j * 0.0018, 0.05 - j * 0.002), ["#dff3f6", "#b9dfe8", "#f6fdff"][j % 3], Vector3(cos(a) * r * 1.25, sin(a) * r - 0.02, 0.0), Vector3(j, j * 0.7 + i, j * 1.3))
	# It hangs down where it dripped.
	for j in 3:
		k.box(Vector3(0.014, 0.06, 0.014), "#c9ebf2", Vector3(-0.04 + j * 0.04, -0.105 + 0.014 * (j % 2), 0.01), Vector3(0, j, 0.04 * (j - 1)))
	return k.done()


func _pose(on: Node3D) -> Dictionary:
	var turn := rad_to_deg(on.global_rotation.y)
	return {target = on.to_global(Vector3(0.0, 0.37, 0.45)), yaw = turn + 14.0, pitch = 26.0, view = 1.24}


func place(id: String) -> Vector3:
	match id:
		"plug":
			return to_global(SOCKET + (Vector3(-0.02, 0.13, 0) if prep.made.plug else Vector3(-0.14, 0.09, 0.1)))
		"thump":
			return to_global(THUMP)
	return to_global(COIL + LUMPS[id.trim_prefix("ice_").to_int()] + Vector3(0, 0.0, 0.05))


func _on(what: String, id: String) -> void:
	match what:
		"cup":
			_hop(_plug, SOCKET + Vector3(-0.16, 0.012, 0.1), 0.26, 0.14)
			fx.burst(to_global(SOCKET + Vector3(0, 0.07, 0)), {n = 5, colours = ["#fff4c2", "#9fd8ff"], speed = 0.5, up = 0.4, gravity = 3.0, life = 0.25, size = 0.01, spread = 0.02})
		"lid":
			_hop(_plug, SOCKET + Vector3(-0.02, 0.052, 0), 0.26, 0.12)
		"drop":
			var i := id.trim_prefix("ice_").to_int()
			fx.burst(to_global(_ice[i].position), {n = 16, colours = ["#dff3f6", "#b9dfe8", "#f6fdff"], speed = 0.6, up = 0.3, gravity = 5.0, life = 0.6, size = 0.022, spread = 0.07})
			_ice[i].visible = false
		"thump":
			_hit = 1.0
			if not is_instance_valid(_hand):
				_hand = Node3D.new()
				var k := Kit.new()
				# A rubber mallet. It has hung on the back of this fridge since before Odete.
				k.round_([[-0.05, 0.034], [0.05, 0.034]], "#2c2f31", Vector3.ZERO, Vector3(PI / 2.0, 0, 0), 12)
				k.round_([[0.02, 0.011], [0.24, 0.011]], "#c98f4e", Vector3.ZERO, Vector3(0, 0, -PI / 2.0), 8)
				_hand.add_child(k.done())
				add_child(_hand)
				_above(_hand)
			fx.burst(to_global(THUMP), {n = 7, colours = ["#c9d8d2", "#8fa39c"], speed = 0.5, up = 0.3, gravity = 3.0, life = 0.4, size = 0.014, spread = 0.06})
		"no":
			pass


func _process(dt: float) -> void:
	super(dt)
	var m := prep as FridgeMend
	var h := prep.held
	for i in _ice.size():
		var v: float = m.ice[i]
		_ice[i].scale = Vector3.ONE * (0.35 + 0.65 * v)
		_ice[i].position = COIL + LUMPS[i] + (Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * 0.002 if h == "ice_%d" % i else Vector3.ZERO)
	var to := REST
	var turn := Vector3.ZERO
	if h.begins_with("ice_"):
		var i := h.trim_prefix("ice_").to_int()
		var v: float = m.ice[i]
		to = COIL + LUMPS[i] + Vector3(sin(_t * 17.0) * 0.045, 0.05 - 0.09 * (1.0 - v), 0.055)
		turn = Vector3(0.5, 0.0, 0.0)
		if fmod(_t, 0.07) < dt:
			fx.burst(to_global(COIL + LUMPS[i] + Vector3(0, 0, 0.05)), {n = 3, colours = ["#dff3f6", "#f6fdff"], speed = 0.4, up = 0.2, gravity = 5.0, life = 0.5, size = 0.011, spread = 0.05})
	_scraper.position = _scraper.position.lerp(to, 1.0 - exp(-16.0 * dt))
	_scraper.rotation = _scraper.rotation.lerp(turn, 1.0 - exp(-16.0 * dt))
	_hit = maxf(0.0, _hit - dt * 3.6)
	if is_instance_valid(_hand):
		_hand.visible = _hit > 0.0
		_hand.position = THUMP + Vector3(0.0, 0.0, 0.06 + 0.22 * (1.0 - sin(minf(1.0, (1.0 - _hit) * 2.2) * PI / 2.0)) if _hit > 0.5 else 0.06 + 0.3 * (0.5 - _hit))
	_lamp.set_shader_parameter("emission_energy", 1.0 if prep.made.plug else 0.0)
	_lamp.set_shader_parameter("albedo", Color("#ff5a3c") if prep.made.plug else Color("#4a1c14"))
	# The cord, from behind the fridge to wherever the plug is, lying on the floor in between.
	var a := Vector3(0.4, 0.03, 0.4)
	var b := _plug.position + Vector3(0, 0.045, 0)
	var mid := Vector3((a.x + b.x) / 2.0 + 0.1, -0.05, (a.z + b.z) / 2.0)
	var last := a
	for i in _cord.size():
		var q := (i + 1.0) / _cord.size()
		var p := a.lerp(mid, q).lerp(mid.lerp(b, q), q)
		p.y = maxf(0.007, p.y)
		var c := _cord[i]
		c.position = (last + p) / 2.0
		if last.distance_to(p) > 0.001:
			c.look_at_from_position(to_global((last + p) / 2.0), to_global(p), Vector3.UP if absf((p - last).normalized().y) < 0.95 else Vector3.RIGHT)
		c.scale = Vector3(1, 1, last.distance_to(p) * 1.1)
		last = p
