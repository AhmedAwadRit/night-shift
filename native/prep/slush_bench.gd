class_name SlushBench
extends PrepBench
## What one works with at the slush machine: two sizes of clear cup, domes and straws. The tanks, the paddles and the
## taps are the machine's own (view/room/machines.gd).

const Machines := preload("res://view/room/machines.gd")
const TOP := Machines.TOP
const FLOOR := TOP + 0.024
## Foot, rim, height of a cup that holds as much as the other, near enough.
const SIZES := {"small": [0.031, 0.042, 0.105], "large": [0.034, 0.049, 0.145]}
const HOME := {"small": Vector3(-0.35, TOP, 0.24), "large": Vector3(-0.24, TOP, 0.24)}
const LIDS := Vector3(0.1, TOP, 0.29)
const STRAWS := Vector3(0.3, TOP, 0.2)
const COLOURS := {"blue": Color(Machines.BLUE), "red": Color(Machines.RED)}

var _cups := {}
var _cup: Node3D
var _size := ""
## What went in, from the bottom: [colour, how much].
var _layers: Array = []
var _inside: Node3D
var _stream: Array[MeshInstance3D] = []
var _stream_ink: ShaderMaterial
var _pull := {"blue": 0.0, "red": 0.0}


func _init(p: Prep, fx_: WorldFx) -> void:
	super(p, fx_)
	for c: String in SIZES:
		for i in 3:
			var s: Array = SIZES[c]
			var n := Machines.clear_cup(s[0], s[1], s[2])
			n.position = HOME[c] + Vector3(0, i * 0.016, 0)
			add_child(n)
			if i == 2:
				_cups[c] = n
	for i in 3:
		var d := Machines.dome(0.05)
		d.position = LIDS + Vector3(i * 0.012, 0.008 + i * 0.012, -i * 0.006)
		add_child(d)
	var k := Kit.new()
	k.round_([[0.0, 0.034], [0.085, 0.036], [0.085, 0.031]], "#31444c", STRAWS, Vector3.ZERO, 12)
	add_child(k.done())
	for i in 7:
		var s := Machines.straw(["#e0344a", "#2f8fe0", "#e0a42e"][i % 3], 0.17)
		s.position = STRAWS + Vector3(0.012 * sin(i * 2.0), 0.01, 0.012 * cos(i * 2.0))
		s.rotation = Vector3(0.1 * sin(i * 1.7), 0, 0.12 * cos(i * 2.2))
		add_child(s)
	_stream_ink = HouseMaterial.plain(COLOURS.blue)
	for i in 5:
		var m := MeshInstance3D.new()
		var b := BoxMesh.new()
		b.size = Vector3(0.018, 0.016, 0.018)
		m.mesh = b
		m.material_override = _stream_ink
		m.visible = false
		add_child(m)
		_stream.append(m)
	_above(self)


func _exit_tree() -> void:
	super()
	for id: String in _pull:
		var t := Models.part(get_parent(), "tap_" + id)
		if t:
			t.rotation.x = 0.0


func _pose(on: Node3D) -> Dictionary:
	return {target = on.global_position + Vector3(0.0, 1.1, 0.1), yaw = 8.0, pitch = 24.0, view = 0.84}


func place(id: String) -> Vector3:
	match id:
		"small", "large":
			return to_global(HOME[id] + Vector3(0, 0.19, 0))
		"blue", "red":
			return to_global(Machines.TAPS[id] + Vector3(0, 0.13, 0.02))
		"lid":
			return to_global(LIDS + Vector3(0.01, 0.09, 0))
		"straw":
			return to_global(STRAWS + Vector3(0, 0.2, 0))
		"take":
			return to_global(Vector3(_cup.position.x if _cup else 0.0, FLOOR + 0.13, 0.15))
		"clear":
			return to_global(Vector3(_cup.position.x if _cup else 0.0, TOP, 0.24))
	return global_position


func _on(what: String, id: String) -> void:
	match what:
		"cup":
			_size = id
			_cup = Node3D.new()
			var s: Array = SIZES[id]
			_inside = Node3D.new()
			_cup.add_child(_inside)
			_cup.add_child(Machines.clear_cup(s[0], s[1], s[2]))
			_cup.position = HOME[id] + Vector3(0, 0.05, 0)
			add_child(_cup)
			_above(_cup)
			_hop(_cup, Vector3(0.0, FLOOR, 0.11), 0.28, 0.08)
			(_cups[id] as Node3D).visible = false
		"pour":
			if _cup:
				create_tween().tween_property(_cup, "position", Vector3(Machines.TAPS[id].x, FLOOR, 0.115), 0.12)
			_layers.append([id, 0.0])
		"stop":
			pass
		"spill":
			fx.burst(to_global(_cup.position + Vector3(0, 0.12, 0)), {n = 22, colours = [COLOURS[_layers.back()[0]].to_html() if _layers else Machines.BLUE], speed = 0.5, up = 0.5, gravity = 4.0, life = 0.7, size = 0.016, spread = 0.1})
			_throw()
		"lid":
			var s: Array = SIZES[_size]
			var d := Machines.dome(s[1] + 0.001)
			_cup.add_child(d)
			_above(d)
			d.position = LIDS - _cup.position + Vector3(0, 0.05, 0)
			_hop(d, Vector3(0, s[2] + 0.004, 0), 0.24, 0.08)
			create_tween().tween_property(_cup, "position", Vector3(_cup.position.x, FLOOR, 0.15), 0.2)
		"drop":
			var s: Array = SIZES[_size]
			var t := Machines.straw("#e0a42e", 0.15)
			_cup.add_child(t)
			_above(t)
			t.position = STRAWS - _cup.position + Vector3(0, 0.1, 0)
			t.rotation.z = -0.14
			_hop(t, Vector3(0.004, s[2] - 0.045, 0), 0.3, 0.12)
		"take":
			create_tween().tween_property(_cup, "position", _cup.position + Vector3(0.02, 0.1, 0.34), 0.3).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		"clear":
			_throw()
		"no":
			if _pull.has(id):
				_pull[id] = 0.3


func _throw() -> void:
	_layers.clear()
	for c: String in _cups:
		_cups[c].visible = true
	_inside = null
	if _cup:
		var n := _cup
		_cup = null
		var t := create_tween()
		t.tween_property(n, "position", Vector3(0.1, TOP - 0.4, 0.55), 0.25).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		t.tween_callback(n.queue_free)


## The cup's insides drawn anew: a slice of each colour, and a rough heap on top.
func _fill() -> void:
	if not is_instance_valid(_inside):
		return
	for c in _inside.get_children():
		c.queue_free()
	if not _layers:
		return
	var s: Array = SIZES[_size]
	var k := Kit.new()
	var y := 0.0
	var wide := func(v: float) -> float: return lerpf(s[0], s[1], v) - 0.0015
	for l: Array in _layers:
		if l[1] < 0.01:
			continue
		var to := minf(1.02, y + l[1])
		var c: Color = COLOURS[l[0]]
		k.round_([[y * s[2] * 0.96 + 0.004, wide.call(y)], [to * s[2] * 0.96 + 0.004, wide.call(to)]], c, Vector3.ZERO, Vector3.ZERO, 18)
		for i in 5:
			var v := lerpf(y, to, (i + 0.5) / 5.0)
			k.box(Vector3.ONE * 0.007, c.lightened(0.45), Vector3(cos(i * 2.4 + y * 9.0) * wide.call(v) * 0.97, v * s[2] * 0.96, sin(i * 2.4 + y * 9.0) * wide.call(v) * 0.97), Vector3(i, i, i))
		y = to
	var top: Color = COLOURS[_layers.back()[0]]
	var r: float = wide.call(y)
	k.round_([[y * s[2] * 0.96 + 0.004, r * 0.95], [y * s[2] * 0.96 + 0.012, r * 0.7], [y * s[2] * 0.96 + 0.017, r * 0.3]], top.lightened(0.18), Vector3.ZERO, Vector3.ZERO, 9)
	var m := k.done()
	_inside.add_child(m)
	_above(m)


func _process(dt: float) -> void:
	super(dt)
	var h := prep.held
	for id: String in _pull:
		var tap := Models.part(get_parent(), "tap_" + id)
		_pull[id] = move_toward(_pull[id], 1.0 if h == id else 0.0, dt * 7.0)
		if tap:
			tap.rotation.x = _pull[id] * 0.75
		var auger := Models.part(get_parent(), "auger_" + id)
		if auger:
			auger.rotation.z += dt * (5.0 if h == id else 1.1)
	var on := h != "" and _cup != null
	if on and _layers:
		var had := 0.0
		for i in _layers.size() - 1:
			had += _layers[i][1]
		_layers.back()[1] = maxf(0.0, prep.made.blue + prep.made.red - had)
		_fill()
	var s: Array = SIZES.get(_size, SIZES.small)
	var full: float = clampf(prep.made.blue + prep.made.red, 0.0, 1.0)
	var rate: float = (prep as SlushPrep).rate() if on else 0.0
	for i in _stream.size():
		var m := _stream[i]
		m.visible = on and i < 1 + int(rate * 3.0)
		if not m.visible:
			continue
		var top: float = Machines.TAPS[h].y - 0.03
		var foot: float = FLOOR + full * s[2]
		var q := fposmod(_t * 2.6 + i / 5.0, 1.0)
		m.position = Vector3(Machines.TAPS[h].x, lerpf(top, foot, q * q), 0.115)
		m.scale = Vector3.ONE * (0.7 + rate * 0.5)
		m.rotation = Vector3(_t * 3.0 + i, i * 2.0, _t * 2.0)
		_stream_ink.set_shader_parameter("albedo", (COLOURS[h] as Color).lightened(0.12))
	if on and _cup:
		_cup.position.y = FLOOR + sin(_t * 50.0) * 0.0008 * rate
