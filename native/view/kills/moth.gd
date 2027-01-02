extends KillScene
# Every lamp goes out but one, and there you stand in it. What would you do, if you were a moth.

const Props := preload("res://view/kills/props.gd")
const NEAR := 0.52        ## from its feet to theirs while it drinks
const BIG := 1.22

var _flew := 0.0
var _start := Vector3()
var _to := Vector3()
var _fed := 99.0
var _dry := false
var _glow: ShaderMaterial


func _begin() -> void:
	secs = 8.6
	heading = face_to(at, from)
	from_heading = face_to(from, at)
	_start = from
	# It comes down between them and the counter, or wherever there is room, and not in front of the camera.
	_to = _landing()
	body.look(from + Vector3(0, 1.5, 0), 2.0)
	body.mood("worried")
	look(at + Vector3(0.35, 0.95, 0.0), 3.0, 1.1, 26.0, 36.0)
	beat(0.15, func() -> void:
		for i in _tubes.size():
			if i != lamp_near(at):
				lamp(i, 0.0, 26.0)
		mark("lamps")
		key(at, 2.1, "#ffe2b0", 30.0))
	beat(0.7, func() -> void:
		unmask()
		mark("split")
		view.truth.act("startle")
		body.face("wide", "o")
		body.act("startle")
		knock(0.15))
	beat(1.45, func() -> void:
		mark("wings")
		view.truth.act("flutter")
		_flew = t)
	beat(1.75, func() -> void:
		limp("dread", 0.3)
		body.face("wide", "o"))
	beat(2.3, func() -> void:
		view.truth.act("feed")
		_fed = t
		mark("land")
		look(at.lerp(_to, 0.4) + Vector3(0.0, 0.95, 0.0), 2.7, 1.0, 26.0, 40.0))
	beat(3.15, func() -> void:
		mark("fold")
		limp("grip", 0.2)
		doll.face("shut", "o")
		knock(0.15))
	beat(3.65, func() -> void:
		mark("bite")
		key(at, 1.3, "#ffb890", 26.0)
		_glow = cover(view.truth, "glow", 1.0, 2.2, {from = _belly(), reach = 0.50})
		_glow.set_shader_parameter("colour", Color("#ff3a1c"))
		_glow.set_shader_parameter("second", Color("#a01a10"))
		blood.spurt(_throat(), Vector3(_to.x - at.x, 0.7, _to.z - at.z), 26, 1.6, 0.8))
	for i in 4:
		beat(4.0 + 0.52 * i, func() -> void:
			mark("drink")
			_lamp_drinks(i)
			blood.spurt(_throat() - Vector3(0, 0.5, 0), Vector3(0, 0.3, 0), 7, 0.9, 1.0))
	beat(4.1, func() -> void: blood.pool(Vector2(at.x, at.z), 0.34, 2.2, 0.9))
	beat(6.28, _open)
	beat(7.5, func() -> void:
		view.truth.act("happy")
		mark("full"))


func _landing() -> Vector3:
	var g := Shop.build_grid(world._save)
	var w: int = Shop.dims(world._save).w
	var best := at
	var most := -INF
	for i in 16:
		var d := Vector3(sin(TAU * i / 16.0), 0, cos(TAU * i / 16.0))
		var p := at + d * NEAR
		var free := 1.0
		for q: float in [1.0, 1.7]:
			var c := at + d * NEAR * q
			if c.x < 0.25 or c.z < 0.25 or c.x >= w or c.z >= float(g.cells.size()) / w or g.cells[int(c.z) * w + int(c.x)] == 1:
				free -= 0.6
		var good := free + 0.25 * d.dot((from - at).normalized()) - 0.5 * absf(d.dot(Vector3(0.45, 0, 0.89)))
		if good > most:
			most = good
			best = p
	return best


func _throat() -> Vector3:
	return at + Vector3(0, 1.3, 0)


func _belly() -> Vector3:
	return from + Vector3(sin(from_heading + PI), 0, cos(from_heading + PI)) * 0.14 * BIG + Vector3(0, 0.66 * BIG, 0)


func _lamp_drinks(i: int) -> void:
	# What it drinks it shines with, and the lamp over them has the less.
	lamp(lamp_near(at), 0.8 - 0.16 * i, 20.0)


func _open() -> void:
	_dry = true
	mark("open")
	knock(0.2)
	clerk.visible = false
	lamp(lamp_near(at), 0.8, 8.0)
	key(at, 1.9, "#ffd8a8", 30.0)
	var away := (at - from).normalized()
	for n in Props.skeleton(at, heading):
		var h := n.position.y
		loose.drop(n, away * _rng.randf_range(0.0, 0.5) + Vector3(_rng.randf_range(-0.25, 0.25), 0.2, _rng.randf_range(-0.25, 0.25)), Vector3(_rng.randf_range(-3, 3), _rng.randf_range(-2, 2), _rng.randf_range(-3, 3)), 5.0, 0.12 + 0.18 * (1.5 - h))
	loose.landed.connect(func(_n: Node3D, hard: float) -> void:
		if hard > 1.2:
			mark("bone"))
	drop_apron(0.25)
	blood.pool(Vector2(at.x, at.z), 0.75, 1.6, 1.0)
	blood.spurt(at + Vector3(0, 0.9, 0), Vector3.UP, 40, 1.4, 1.3)
	look(at + Vector3(0.0, 0.55, 0.0), 2.6, 0.9, 12.0, 50.0, [at + Vector3(0, 0.05, 0), at + Vector3(0, 0.4, 0)])


func _frame(_dt: float) -> void:
	if _flew > 0.0 and t < 2.4:
		var k := span(_flew + 0.15, 2.3)
		var e := k * k * (3.0 - 2.0 * k)
		from = _start.lerp(_to, e)
		view.lift.y = sin(k * PI) * 0.9
		view.shape = Basis.from_scale(Vector3.ONE * lerpf(1.0, BIG, e))
		from_heading = lerp_angle(from_heading, face_to(_to, at), e)
		view.truth.turn_to(from_heading, true)
	elif _flew > 0.0:
		view.lift.y = 0.0
	if t > 2.4 and not _dry:
		heading = face_to(at, _to)
		if doll:
			# Lifted a little, and drawn to it. What is drunk out of somebody is missing afterwards.
			var up := 0.10 * soft(3.1, 3.4)
			var thin := 1.0 - 0.30 * soft(4.0, 6.2)
			body.global_transform = Transform3D(Basis(Vector3.UP, heading).scaled(Vector3(thin, 1.0, thin)), at + Vector3(0, up + 0.012 * sin(t * 24.0) * soft(3.6, 3.8), 0))
			doll.more = {foot = Vector3(-24.0 * soft(3.1, 3.4), 0, 0), calf = Vector3(10.0 * sin(t * 17.0) * soft(3.5, 3.7) * (1.0 - soft(4.6, 5.4)), 0, 0)}
			if t > 5.0:
				doll.face("half", "o")
	if _glow:
		_glow.set_shader_parameter("from", view.truth.global_transform.affine_inverse() * _belly())
