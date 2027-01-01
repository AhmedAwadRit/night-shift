extends KillScene
# It opens its mouth, and there was a great deal behind that. Alan gets to stretch for once.

const Actor := preload("res://view/kills/actor.gd")
const WATER := preload("res://view/kills/water.gdshader")
const BLUE := ["#8fe0ff", "#4fb8e8", "#e6fbff"]
const TOP := 2.42

var water := MeshInstance3D.new()
var look_of := ShaderMaterial.new()
var alan: Actor
var _level := 0.0
var _dm := Vector2()
var _shoes: Node3D
var _float_from := 0.0
var _bit := false
var _next := 0.0
var _bite_at := Vector3()


func _begin() -> void:
	secs = 8.9
	var dm := Shop.dims(world._save)
	_dm = Vector2(dm.w, dm.d)
	from_heading = face_to(from, at)
	heading = face_to(at, from)
	body.look(from + Vector3(0, 1.5, 0), 2.0)
	_shoes = Carve.bake(body)
	Carve.between(_shoes, -1.0, 0.125)
	_shoes.visible = false
	add_child(_shoes)
	look_of.shader = WATER
	look_of.render_priority = 4
	water.mesh = BoxMesh.new()
	water.material_override = look_of
	water.layers = Stage.ABOVE
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	water.visible = false
	add_child(water)
	look((at + from) * 0.5 + Vector3(0.1, 0.9, 0), 3.3, 0.8, 28.0, 30.0)
	beat(0.5, func() -> void:
		unmask()
		mark("split")
		body.mood("worried"))
	beat(0.95, func() -> void:
		mark("open")
		view.truth.act("startle")
		look(Vector3(minf(at.x + 1.3, dm.w * 0.5), 1.0, clampf(at.z, 2.0, dm.d - 2.0)), 4.6, 1.3, 30.0, 27.0))
	beat(1.15, func() -> void:
		mark("flood")
		body.face("wide", "o")
		body.act("startle")
		water.visible = true
		knock(0.25))
	beat(2.0, func() -> void:
		limp("float", 0.5)
		doll.face("wide", "shut")
		mark("under"))
	beat(2.5, func() -> void:
		alan = Actor.new("alan", 1, Stage.BOTH)
		add_child(alan)
		alan.play("swim", 2.2)
		sizes["alan_1"] = 0.0
		mark("alan")
		look(at + Vector3(0.35, 1.05, 0.0), 3.4, 1.2, 30.0, 26.0))
	beat(4.55, func() -> void: doll.face("wide", "o"))
	beat(4.82, func() -> void:
		_bit = true
		_bite_at = at + Vector3(0, 1.3, 0)
		clerk.visible = false
		mark("bite")
		knock(0.45)
		look_of.set_shader_parameter("blood_at", _bite_at))
	beat(5.5, func() -> void:
		look(at + Vector3(0.45, 0.8, 0.2), 3.3, 1.6, 24.0, 40.0))
	beat(6.0, func() -> void: mark("drain"))
	beat(7.2, func() -> void: sizes["alan_1"] = 1.0)
	beat(6.9, func() -> void:
		key(at, 0.9, "#ffe2c0", 46.0)
		look(at + Vector3(0.05, 0.15, 0.25), 2.3, 1.1, 8.0, 50.0, [at + Vector3(0, 0.1, 0), at + Vector3(0, 0.1, 0.5)]))
	beat(7.2, func() -> void:
		mark("shoes")
		_shoes.visible = true
		_shoes.position = at
		_shoes.rotation.y = heading)
	beat(6.9, func() -> void:
		drop_apron(0.15, at + Vector3(0.05, 0, 0.42).rotated(Vector3.UP, 0.0), 0.6)
		var to := free_way(2.3)
		blood.pool(Vector2(at.x, at.z), 0.55, 0.8, 0.9)
		blood.drag(Vector2(at.x, at.z), to, 0.62, 1.3, 0.95)
		blood.drag(Vector2(at.x, at.z + 0.1), to + Vector2(0.15, 0.3), 0.3, 1.5, 0.8)
		blood.spray(Vector2(at.x, at.z), to - Vector2(at.x, at.z), 26, 1.8, 0.9, 0.03))


func _frame(dt: float) -> void:
	_level = TOP * pow(span(1.15, 3.1), 0.8) * (1.0 - smoothstep(0.0, 1.0, span(6.0, 7.45)))
	var slosh := 0.03 * sin(t * 3.1) * minf(1.0, _level)
	water.visible = _level > 0.01
	if water.visible:
		water.scale = Vector3(_dm.x - 0.02, maxf(0.01, _level + slosh), _dm.y - 0.02)
		water.position = Vector3(_dm.x / 2.0, (_level + slosh) / 2.0, _dm.y / 2.0)
	look_of.set_shader_parameter("now", t)
	look_of.set_shader_parameter("top", _level + slosh)
	look_of.set_shader_parameter("blood_r", 0.0 if not _bit else 0.35 + 3.6 * pow(span(4.82, 6.6), 0.55))
	bends["head"] = Vector3(-34.0 * soft(0.8, 1.1) * (1.0 - soft(6.2, 7.0)), 0, 0)
	_next -= dt
	if _next <= 0.0 and t > 1.0 and t < 2.6:
		_next = 0.05
		var mouth := joint("head") + Vector3(sin(from_heading), 0.1, cos(from_heading)) * 0.2
		world.fx.burst(mouth, {n = 7, colours = BLUE, speed = 2.6, up = 1.0, life = 0.7, size = 0.06, spread = 0.12})
	elif _next <= 0.0 and t > 2.0 and t < 6.2:
		_next = 0.12
		var p := (at + Vector3(0, body.position.y + 1.3, 0)) if t < 4.8 else _bite_at + Vector3(_rng.randf_range(-0.5, 0.5), 0, _rng.randf_range(-0.5, 0.5))
		world.fx.burst(p, {n = 1, colours = ["#dff8ff", "#9fdcec"], speed = 0.25, up = 0.5, gravity = -2.2, life = 0.55, size = 0.045, spread = 0.12})
	if doll and not _bit:
		# They come off the floor with it, and turn slowly.
		var up := 0.55 * soft(2.0, 3.2) + 0.05 * sin(t * 2.0)
		body.global_transform = Transform3D(Basis(Vector3.UP, heading + 0.35 * soft(2.2, 4.4)) * Basis(Vector3.RIGHT, -0.28 * soft(2.1, 3.2) + 0.05 * sin(t * 1.7)), at + Vector3(0.06 * sin(t), up, 0))
		var k := sin(t * 5.2)
		doll.more = {thigh = [Vector3(20 * k, 0, 0), Vector3(-20 * k, 0, 0)], calf = [Vector3(14 - 12 * k, 0, 0), Vector3(14 + 12 * k, 0, 0)], upperarm = [Vector3(0, 0, 14 * sin(t * 4.1)), Vector3(0, 0, -14 * sin(t * 4.1 + 0.6))]}
	if alan:
		_swim(dt)


func _swim(dt: float) -> void:
	var c := at + Vector3(0, 1.28, 0)
	var size := lerpf(0.3, 1.45, soft(2.5, 3.3))
	var p: Vector3
	var d: Vector3
	var jaw := 4.0
	if t < 4.45:
		# Out of its belly, once round whoever it is, looking.
		var k := span(2.5, 4.45)
		var start := from + Vector3(0, 1.05, 0)
		var a0 := atan2(start.x - c.x, start.z - c.z)
		var at_ := func(q: float) -> Vector3:
			var a := a0 - q * TAU * 0.92
			var ring := c + Vector3(sin(a) * 1.0, 0.16 * sin(q * 9.0), cos(a) * 1.0)
			return start.lerp(ring, smoothstep(0.0, 0.22, q))
		p = at_.call(k)
		d = (at_.call(minf(1.0, k + 0.02)) - at_.call(maxf(0.0, k - 0.02))).normalized()
	elif t < 4.82:
		var a1 := atan2(from.x - c.x, from.z - c.z) - TAU * 0.92
		var ring := c + Vector3(sin(a1), 0.1, cos(a1))
		var k := span(4.45, 4.82)
		# Back a little first.
		var far := lerpf(1.0, 1.28, sin(minf(1.0, k * 2.2) * PI * 0.5)) if k < 0.45 else lerpf(1.28, 0.05, pow((k - 0.45) / 0.55, 1.6))
		p = c + (ring - c) * far
		d = (c - ring).normalized()
		jaw = 52.0 * smoothstep(0.35, 0.8, k)
		alan.play("swim", 4.0)
	else:
		var k := span(4.82, 7.0)
		jaw = 30.0 * maxf(0.0, sin(t * 11.0)) * (1.0 - k)
		var a := t * 1.9
		p = Vector3(at.x + 0.5 + 0.9 * sin(a), minf(1.2, maxf(0.15, _level - 0.25)), at.z + 0.9 * cos(a))
		d = Vector3(cos(a), 0, -sin(a))
		if t > 6.5:
			p = p.lerp(from + Vector3(0, 1.0, 0), soft(6.5, 7.2))
			size = lerpf(1.45, 0.3, soft(6.4, 7.2))
		alan.visible = t < 7.2
	alan.bend("jaw", Vector3(jaw, 0, 0))
	alan.bend("head", Vector3(-jaw * 0.45, 0, 0))
	alan.transform = Transform3D(Basis.looking_at(-d, Vector3.UP).scaled_local(Vector3(size, size, size)), p)
	alan.tick(dt)
