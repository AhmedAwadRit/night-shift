class_name SandwichBench
extends PrepBench
## What one works with at the sandwich counter: two loaves, four tins, a knife and paper. The loaves, the tins and the
## paper are the counter's own; what lies on the board is made here.

const TOP := 0.918
const BOARD := Vector3(0.0, TOP, 0.235)
const WIDE := 0.145
const THICK := 0.017
## Where each thing is pointed at, and where it comes from.
const HOME := {
	"white": Vector3(-0.335, 1.0, 0.2), "brown": Vector3(-0.2, 1.0, 0.18),
	"cheese": Vector3(-0.315, 0.985, -0.245), "pickle": Vector3(-0.105, 0.975, -0.245), "salad": Vector3(0.105, 0.985, -0.245), "crisps": Vector3(0.315, 0.985, -0.245),
	"knife": Vector3(0.225, 0.93, 0.3), "wrap": Vector3(0.345, 0.925, 0.24),
}
const CRUST := {"white": "#b0742f", "brown": "#4f2d19"}
const CRUMB := {"white": "#f3e3bb", "brown": "#a97a4b"}
const HEAPS := {"cheese": 0.011, "pickle": 0.012, "salad": 0.016, "crisps": 0.018}

var _plate: Node3D
## How high the next thing goes on.
var _high := 0.0
var _crusts: Array[Node3D] = []
var _knife: Node3D
var _rest := Transform3D()
var _cutting := 0.0


func _init(p: Prep, fx_: WorldFx) -> void:
	super(p, fx_)


func _enter_tree() -> void:
	super()
	_knife = Models.part(get_parent(), "knife")
	if _knife:
		_rest = _knife.transform


func _exit_tree() -> void:
	super()
	if is_instance_valid(_knife):
		_knife.transform = _rest


func _pose(on: Node3D) -> Dictionary:
	return {target = on.global_position + Vector3(0.0, 0.99, 0.02), yaw = 12.0, pitch = 40.0, view = 0.92}


func place(id: String) -> Vector3:
	match id:
		"top":
			return to_global(HOME.get(prep.made.bread, HOME.white))
		"take":
			return to_global(BOARD + Vector3(0, 0.09, 0))
		"clear":
			return to_global(BOARD + Vector3(-0.02, 0.0, 0.14))
	return to_global(HOME.get(id, BOARD))


## One slice, lying down, with its crust as four strips of its own.
func _slice(kind: String) -> Node3D:
	var n := Node3D.new()
	var k := Kit.new()
	k.box(Vector3(WIDE - 0.014, THICK, WIDE - 0.014), CRUMB[kind], Vector3.ZERO)
	for i in 7:
		k.box(Vector3(0.006, 0.0006, 0.005), Color(CRUMB[kind]).darkened(0.1), Vector3(sin(i * 2.3) * 0.05, THICK, cos(i * 3.1) * 0.05))
	n.add_child(k.done())
	for i in 4:
		var c := Kit.new()
		c.box(Vector3(WIDE, THICK + 0.0015, 0.009), CRUST[kind], Vector3(0, -0.0005, WIDE / 2.0 - 0.0045))
		var side := c.done()
		side.rotation.y = i * PI / 2.0
		n.add_child(side)
		_crusts.append(side)
	return n


func _filling(id: String) -> MeshInstance3D:
	var k := Kit.new()
	match id:
		"cheese":
			k.box(Vector3(0.136, 0.006, 0.132), "#efbd45", Vector3.ZERO, Vector3(0, 0.12, 0))
			k.box(Vector3(0.128, 0.005, 0.13), "#f8d777", Vector3(0.003, 0.005, -0.003), Vector3(0, -0.1, 0))
		"pickle":
			for i in 7:
				var at := Vector3(0.042 * cos(i * TAU / 6.0), (i % 2) * 0.003, 0.042 * sin(i * TAU / 6.0)) if i < 6 else Vector3(0, 0.005, 0)
				k.round_([[0.0, 0.021], [0.006, 0.021]], "#6f9440" if i % 2 else "#86a94c", at, Vector3(0.05 * (i % 3 - 1), 0, 0.06), 9)
				k.round_([[0.0, 0.015], [0.0015, 0.015]], "#b9cf7d", at + Vector3(0, 0.0055, 0), Vector3(0.05 * (i % 3 - 1), 0, 0.06), 9)
		"salad":
			for i in 11:
				var a := i * 2.4
				k.box(Vector3(0.062, 0.003, 0.044), ["#3a8a3c", "#6bb552", "#a6d873"][i % 3], Vector3(cos(a) * 0.045, 0.002 + (i % 4) * 0.0028, sin(a) * 0.045), Vector3(sin(a) * 0.2, a, cos(a) * 0.2))
		"crisps":
			for i in 12:
				var a := i * 2.4
				var out := 0.018 + 0.03 * sqrt(i / 11.0)
				k.round_([[0.0, 0.025], [0.003, 0.026]], ["#edba55", "#fadb8e", "#d99a35"][i % 3], Vector3(cos(a) * out, 0.006 + (i % 4) * 0.0032, sin(a) * out), Vector3(sin(a * 2.0) * 0.16, a, cos(a) * 0.16), 8)
	return k.done()


## Onto the heap, from wherever it was.
func _put(n: Node3D, from: Vector3, rise: float, turn: float) -> void:
	_plate.add_child(n)
	_above(n)
	n.position = from - BOARD
	_hop(n, Vector3(0, _high, 0), 0.24, 0.1)
	create_tween().tween_property(n, "rotation:y", turn, 0.24)
	_high += rise


func _on(what: String, id: String) -> void:
	match what:
		"cup":
			_plate = Node3D.new()
			_plate.position = BOARD
			add_child(_plate)
			_high = 0.0
			_crusts.clear()
			_put(_slice(id), HOME[id], THICK, 0.05)
		"drop":
			_put(_filling(id), HOME[id], HEAPS[id], 0.0)
			if id == "crisps":
				fx.puff(to_global(BOARD + Vector3(0, 0.06, 0)), "#edba55", 0.006)
		"top":
			_put(_slice(id), HOME[id], THICK, -0.04)
		"cut":
			_cutting = 0.62
			var all := _crusts.duplicate()
			_crusts.clear()
			for i in all.size():
				var c: Node3D = all[i]
				var out := Vector3(sin(c.rotation.y), 0, cos(c.rotation.y))
				var t := create_tween()
				t.tween_interval(0.06 + (i % 4) * 0.13)
				t.tween_property(c, "position", out * (0.05 + 0.02 * (i / 4)) - Vector3(0, c.get_parent().position.y * 0.9, 0), 0.14).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
				t.tween_interval(0.35)
				t.tween_property(c, "scale", Vector3.ONE * 0.01, 0.12)
				t.tween_callback(c.hide)
		"lid":
			# Two flaps come over, and a sticker holds them.
			var tall := _high + 0.008
			for side: float in [-1.0, 1.0]:
				var k := Kit.new()
				k.box(Vector3(WIDE / 2.0 + 0.012, tall, WIDE + 0.02), "#f3ecd9" if side < 0.0 else "#e9dfc6", Vector3(side * (WIDE / 4.0 + 0.004), -0.002, 0))
				var w := k.done()
				w.scale = Vector3(1, 0.03, 1)
				w.position.x = side * 0.11
				_plate.add_child(w)
				_above(w)
				var t := create_tween()
				t.tween_property(w, "position:x", 0.0, 0.15).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
				t.parallel().tween_property(w, "scale:y", 1.0, 0.15)
			var s := Kit.new()
			s.box(Vector3(0.05, 0.0015, 0.032), "#e2672f", Vector3.ZERO)
			s.box(Vector3(0.036, 0.0005, 0.004), "#f7e9c6", Vector3(0, 0.0015, 0.004))
			s.box(Vector3(0.024, 0.0005, 0.004), "#f7e9c6", Vector3(0, 0.0015, -0.005))
			var seal := s.done()
			seal.position = Vector3(0, tall + 0.06, 0)
			seal.visible = false
			_plate.add_child(seal)
			_above(seal)
			var u := create_tween()
			u.tween_interval(0.15)
			u.tween_callback(seal.show)
			u.tween_property(seal, "position:y", tall - 0.001, 0.09).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		"take":
			create_tween().tween_property(_plate, "position", BOARD + Vector3(0.02, 0.14, 0.34), 0.3).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		"clear":
			var p := _plate
			_plate = null
			_crusts.clear()
			if p:
				var t := create_tween()
				t.tween_property(p, "position", BOARD + Vector3(-0.1, -0.5, 0.4), 0.3).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
				t.parallel().tween_property(p, "rotation:z", 1.4, 0.3)
				t.tween_callback(p.queue_free)
		"no":
			if _plate:
				var t := create_tween()
				for x: float in [0.008, -0.008, 0.005, 0.0]:
					t.tween_property(_plate, "position:x", BOARD.x + x, 0.04)


func _process(dt: float) -> void:
	super(dt)
	if not is_instance_valid(_knife):
		return
	var to := _rest
	if _cutting > 0.0:
		_cutting -= dt
		# Down one side after the other.
		var i := clampi(int((0.62 - _cutting) / 0.14), 0, 3)
		var a := i * PI / 2.0
		var saw := sin(_t * 46.0) * 0.012
		var out := Vector3(sin(a), 0, cos(a)) * (WIDE / 2.0 - 0.006)
		var along := Vector3(cos(a), 0, -sin(a))
		to = Transform3D(Basis(Vector3.UP, a) * Basis(Vector3.RIGHT, PI / 2.0), BOARD + out + along * (0.05 + saw) + Vector3(0, _high + 0.006, 0))
	_knife.transform = _knife.transform.interpolate_with(to, 1.0 - exp(-24.0 * dt))
