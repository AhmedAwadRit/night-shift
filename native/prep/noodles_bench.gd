class_name NoodlesBench
extends PrepBench
## What one works with at the noodle bar: dry nests, the basket in the boiling pot, a bowl, two pans of soup, three tins,
## and a lid. The pot, the basket and the pans are the bar's own (view/room/machines.gd).

const Machines := preload("res://view/room/machines.gd")
const TOP := Machines.TOP
const BOWL := Vector3(0.02, TOP, 0.23)
const NESTS := Vector3(-0.33, TOP, 0.27)
const LIDS := Vector3(0.33, TOP, 0.3)
const WET := Machines.POT + Vector3(0.0, 0.215, 0.0)
const SOUPS := {"clear": Color("#e6c46a"), "red": Color("#c2331f")}
const DEEP := 0.056

var _nests: Array[Node3D] = []
var _bowl: Node3D
var _in: Node3D
var _basket: Node3D
var _water: Node3D
var _pans := {}
var _surface: MeshInstance3D
var _ink: ShaderMaterial
var _stream: MeshInstance3D
var _stream_ink: ShaderMaterial
var _up := 0.0
var _shown := 0.0
var _tilt := {"clear": 0.0, "red": 0.0}
var _steam := 0.0
var _tops := 0


func _init(p: Prep, fx_: WorldFx) -> void:
	super(p, fx_)
	var k := Kit.new()
	k.box(Vector3(0.2, 0.012, 0.15), "#a9743f", Vector3.ZERO)
	var board := k.done()
	board.position = NESTS
	add_child(board)
	for i in 4:
		var n := Machines.nest(false, 0.042)
		n.position = NESTS + Vector3(-0.045 + 0.09 * (i % 2), 0.012, -0.034 + 0.068 * (i / 2))
		n.rotation.y = i * 1.3
		add_child(n)
		_nests.append(n)
	for i in 3:
		var l := _lid()
		l.position = LIDS + Vector3(0, i * 0.012, 0)
		add_child(l)
	_bowl = Machines.bowl()
	_bowl.position = BOWL
	add_child(_bowl)
	_ink = HouseMaterial.plain(SOUPS.clear)
	_ink.set_shader_parameter("shine", 0.5)
	_surface = MeshInstance3D.new()
	var d := CylinderMesh.new()
	d.top_radius = 1.0
	d.bottom_radius = 1.0
	d.height = 0.002
	d.radial_segments = 18
	_surface.mesh = d
	_surface.material_override = _ink
	_surface.visible = false
	_bowl.add_child(_surface)
	_stream_ink = HouseMaterial.plain(SOUPS.clear)
	_stream = MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(0.011, 1.0, 0.011)
	_stream.mesh = b
	_stream.material_override = _stream_ink
	_stream.visible = false
	add_child(_stream)
	_above(self)


func _enter_tree() -> void:
	super()
	_basket = Models.part(get_parent(), "basket")
	_water = Models.part(get_parent(), "water")
	for id: String in SOUPS:
		_pans[id] = Models.part(get_parent(), "pot_" + id)


func _exit_tree() -> void:
	super()
	if is_instance_valid(_basket):
		_basket.position = WET
		_basket.rotation = Vector3.ZERO
		for c in _basket.get_children():
			c.queue_free()
	for id: String in _pans:
		if is_instance_valid(_pans[id]):
			_pans[id].position = Machines.SOUP[id]
			_pans[id].rotation = Vector3(0, -0.5, 0)


func _lid() -> Node3D:
	var k := Kit.new()
	k.round_([[0.0, 0.073], [0.008, 0.073], [0.012, 0.066], [0.013, 0.02]], "#f2e5c4", Vector3.ZERO, Vector3.ZERO, 18)
	k.round_([[0.012, 0.022], [0.0145, 0.022]], "#d9442c", Vector3.ZERO, Vector3.ZERO, 12)
	return k.done()


func _pose(on: Node3D) -> Dictionary:
	return {target = on.global_position + Vector3(0.0, 1.03, 0.07), yaw = 12.0, pitch = 36.0, view = 0.82}


func place(id: String) -> Vector3:
	match id:
		"nest":
			return to_global(NESTS + Vector3(0, 0.07, 0))
		"lift":
			return to_global(WET + Vector3(0, 0.1, 0.1))
		"clear", "red":
			return to_global(Machines.SOUP[id] + Vector3(0, 0.14, 0))
		"egg", "greens", "chilli":
			return to_global(Machines.TINS[id] + Vector3(0, 0.11, 0))
		"lid":
			return to_global(LIDS + Vector3(0, 0.06, 0))
		"take":
			return to_global(BOWL + Vector3(0, 0.11, 0))
		"again":
			return to_global(BOWL + Vector3(0.0, 0.0, 0.12))
	return to_global(BOWL)


func _on(what: String, id: String) -> void:
	match what:
		"drop":
			if id == "nest":
				if not _nests:
					return
				var n: Node3D = _nests.pop_back()
				_in = n
				var t := _hop(n, WET - Vector3(0, 0.02, 0), 0.3, 0.2)
				t.tween_callback(func() -> void:
					fx.burst(to_global(WET), {n = 8, colours = ["#e6efe0", "#b9c9bd"], speed = 0.4, up = 0.6, gravity = 4.0, life = 0.4, size = 0.012, spread = 0.1}))
				return
			_sprinkle(id)
		"cup":
			# Up, a shake, over the bowl, out.
			_up = 1.0
			if not _in:
				return
			var wet := _in
			var t := create_tween()
			t.tween_interval(0.42)
			t.tween_callback(func() -> void:
				if is_instance_valid(wet):
					wet.queue_free()
				_in = Machines.nest(true, 0.046 if prep.made.cook < NoodlesPrep.SOFT[1] else 0.055)
				_bowl.add_child(_in)
				_above(_in)
				_in.position = Vector3(0, 0.11, 0)
				create_tween().tween_property(_in, "position:y", 0.018, 0.14).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD))
			t.tween_interval(0.25)
			t.tween_callback(func() -> void: _up = 0.0)
		"drip":
			for i in 3:
				fx.burst(to_global(BOWL + Vector3(0, 0.07, 0.05)), {n = 6, colours = [(SOUPS[id] as Color).to_html()], speed = 0.3, up = 0.2, gravity = 3.0, life = 0.6, size = 0.016, spread = 0.2})
		"lid":
			var l := _lid()
			_bowl.add_child(l)
			_above(l)
			l.position = LIDS - BOWL + Vector3(0, 0.05, 0)
			_hop(l, Vector3(0, 0.066, 0), 0.24, 0.1)
		"take":
			create_tween().tween_property(_bowl, "position", BOWL + Vector3(0.02, 0.14, 0.34), 0.3).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		"clear":
			_up = 0.0
			_tops = 0
			_shown = 0.0
			if is_instance_valid(_in):
				_in.queue_free()
			_in = null
			for c in _bowl.get_children():
				if c != _surface and c.has_meta("top") or c is Node3D and c != _surface and c.position.y > 0.0:
					c.queue_free()
			if _nests.is_empty():
				var n := Machines.nest(false, 0.042)
				n.position = NESTS + Vector3(0, 0.012, 0)
				add_child(n)
				_above(n)
				_nests.append(n)
			var t := create_tween()
			t.tween_property(_bowl, "rotation:z", 0.5, 0.1)
			t.tween_property(_bowl, "rotation:z", 0.0, 0.16)
		"no":
			var t := create_tween()
			for x: float in [0.008, -0.008, 0.005, 0.0]:
				t.tween_property(_bowl, "position:x", BOWL.x + x, 0.04)


func _sprinkle(id: String) -> void:
	var from: Vector3 = Machines.TINS[id] + Vector3(0, 0.1, 0) - BOWL
	_tops += 1
	var n := 1 if id == "egg" else 9
	for i in n:
		var k := Kit.new()
		match id:
			"egg":
				k.round_([[0.0, 0.016], [0.007, 0.02], [0.01, 0.016]], "#f6efdf", Vector3.ZERO, Vector3.ZERO, 12)
				k.round_([[0.01, 0.01], [0.013, 0.007]], "#f0a526", Vector3.ZERO, Vector3.ZERO, 10)
			"greens":
				k.box(Vector3(0.011, 0.005, 0.011), ["#5fae4b", "#a5dc7e", "#3f8a3c"][i % 3], Vector3.ZERO)
			"chilli":
				k.box(Vector3(0.014, 0.004, 0.005), ["#d2271c", "#f04a2c"][i % 2], Vector3.ZERO)
		var b := k.done()
		b.set_meta("top", id)
		_bowl.add_child(b)
		_above(b)
		b.position = from
		var at := {"egg": Vector3(0.022, 0, 0.014), "greens": Vector3(-0.018, 0, 0.018), "chilli": Vector3(-0.004, 0, -0.024)}[id] as Vector3
		var t := create_tween()
		t.tween_interval(i * 0.022)
		t.tween_callback(func() -> void: pass)
		var to := at + (Vector3.ZERO if n == 1 else Vector3(sin(i * 2.4), 0, cos(i * 2.4)) * 0.005 * sqrt(i * 3.0)) + Vector3(0, 0.022 + DEEP * 0.7 * clampf(_shown, 0.3, 1.0), 0)
		t.tween_method(func(q: float) -> void: b.position = from.lerp(to, q) + Vector3(0, sin(q * PI) * 0.1, 0), 0.0, 1.0, 0.26)
		b.rotation.y = i * 1.1


func _process(dt: float) -> void:
	super(dt)
	var boils := 1.0
	if is_instance_valid(_water):
		_water.rotation.y += dt * 0.7
		_water.position.y = Machines.POT.y + 0.195 + sin(_t * 9.0) * 0.0015 * boils
	if is_instance_valid(_basket):
		var out := BOWL + Vector3(0, 0.15, -0.03)
		var k := smoothstep(0.0, 1.0, clampf(_up, 0.0, 1.0))
		_basket.position = _basket.position.lerp(WET if k < 0.5 else out, 1.0 - exp(-9.0 * dt))
		_basket.rotation.z = lerpf(_basket.rotation.z, 0.0 if k < 0.5 else 1.1, 1.0 - exp(-8.0 * dt))
		if is_instance_valid(_in) and _in.get_parent() == self and prep.made.out:
			_in.position = _basket.position - Vector3(0, 0.03, 0)
		elif is_instance_valid(_in) and _in.get_parent() == self and prep.made.in and prep.made.cook > 0.04:
			_in.position = WET + Vector3(0, -0.012 + sin(_t * 7.0) * 0.004, 0)
			_in.rotation.y += dt * 0.8
			# It gives in as it cooks.
			_in.scale.y = lerpf(1.0, 0.45, clampf(prep.made.cook / 0.7, 0.0, 1.0))
	var pours := prep.held
	for id: String in _pans:
		var pan: Node3D = _pans[id]
		if not is_instance_valid(pan):
			continue
		_tilt[id] = move_toward(_tilt[id], 1.0 if pours == id else 0.0, dt * 6.0)
		var k := smoothstep(0.0, 1.0, _tilt[id])
		pan.position = (Machines.SOUP[id] as Vector3).lerp(BOWL + Vector3(0.1, 0.17, 0.0), k)
		pan.rotation = Vector3(0, lerpf(-0.5, 0.0, k), k * 0.95)
	var have: float = prep.made.clear + prep.made.red
	_shown = lerpf(_shown, have, 1.0 - exp(-12.0 * dt))
	_surface.visible = _shown > 0.02
	var y := 0.01 + DEEP * clampf(_shown, 0.0, 1.0)
	var r := lerpf(0.043, 0.0655, clampf((y - 0.012) / 0.05, 0.0, 1.0)) - 0.002
	_surface.position.y = y + (sin(_t * 30.0) * 0.001 if pours else 0.0)
	_surface.scale = Vector3(r, 1, r)
	var red: float = prep.made.red / maxf(0.01, have)
	_ink.set_shader_parameter("albedo", (SOUPS.clear as Color).lerp(SOUPS.red, clampf(red * 1.3, 0.0, 1.0)))
	_stream.visible = pours != "" and _tilt.get(pours, 0.0) > 0.75
	if _stream.visible:
		var top := BOWL.y + 0.215
		var foot := BOWL.y + y
		_stream.scale = Vector3(1.0 + sin(_t * 40.0) * 0.15, maxf(0.001, top - foot), 1.0)
		_stream.position = Vector3(BOWL.x + 0.004, (top + foot) / 2.0, BOWL.z)
		_stream_ink.set_shader_parameter("albedo", SOUPS[pours])
	_steam -= dt
	if _steam < 0.0:
		_steam = 0.14
		fx.puff(to_global(Machines.POT + Vector3(randf_range(-0.08, 0.08), 0.25, randf_range(-0.07, 0.07))), "#c9d2c4", 0.014)
		if _shown > 0.2 and not prep.made.lid and randf() < 0.5:
			fx.puff(to_global(BOWL + Vector3(randf_range(-0.03, 0.03), 0.09, 0)), "#c9d2c4", 0.01)
