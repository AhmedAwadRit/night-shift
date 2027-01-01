extends KillScene
# He has always had more than he needs. He gives you some. Then he gives you a light.

const Things := preload("res://view/kills/things.gd")
const WaxPool := preload("res://view/guests/wax_pool.gd")
const WAX := ["#f2e0b0", "#fcf2d4", "#e2c688"]
const FIRE := ["#ffdc70", "#ffac34", "#fff6c0"]
const LIT := 4.75
const TALL := 1.70                       ## the clerk, and what they come to as a candle

var _start := Vector3()
var _stand := Vector3()
var _wax: ShaderMaterial
var _streams: Array[Node3D] = []
var _wick: Node3D
var _fire: Node3D
var _pool: MeshInstance3D
var _burn := 0.0
var _next := 0.0


func _begin() -> void:
	secs = 9.6
	from_heading = face_to(from, at)
	heading = face_to(at, from)
	_start = from
	_stand = perch(0.60)
	body.look(from + Vector3(0, 1.6, 0), 2.0)
	look((at + from) * 0.5 + Vector3(0.1, 1.0, 0), 3.4, 0.8, 28.0, 30.0)
	beat(0.4, func() -> void:
		view.truth.say(0.9)
		say("It is so dark in here.", view.anchor()))
	beat(0.75, func() -> void:
		unmask()
		mark("split")
		body.mood("worried"))
	beat(1.1, func() -> void: mark("step"))
	beat(1.55, func() -> void:
		mark("land")
		limp("dread", 0.25)
		doll.face("wide", "o")
		look(at.lerp(_stand, 0.3) + Vector3(0.05, 1.48, 0), 3.9, 0.7, 30.0, 24.0, [at + Vector3(0, 1.0, 0), at + Vector3(0, 1.7, 0), _stand + Vector3(0, 1.6, 0)]))
	beat(2.05, _pour)
	beat(3.1, func() -> void:
		mark("set")
		doll.to("stiff", 0.5))
	beat(3.9, func() -> void:
		for s in _streams:
			s.visible = false)
	beat(4.0, _a_wick)
	beat(LIT, _light_it)
	beat(5.9, func() -> void:
		blood.pool(Vector2(at.x, at.z), 0.80, 3.2, 1.0)
		mark("bleed")
		look(at.lerp(_start, 0.22) + Vector3(0.1, 0.80, 0), 3.4, 1.6, 24.0, 37.0, [at + Vector3(0, 0.15, 0), at + Vector3(0, 0.6, 0), at + Vector3(0, 1.2, 0)]))
	beat(5.95, func() -> void: mark("land"))
	beat(8.2, func() -> void:
		view.truth.say(1.0)
		say("There. That's better.", joint("head") + Vector3(0, 0.55, 0)))
	beat(9.1, func() -> void: mark("gutter"))


func _pour() -> void:
	mark("pour")
	_wax = cover(body, "wax", 1.25, 1.7, {from = at, reach = TALL + 0.02, colour = Color(WAX[1]), second = Color("#c49a54"), grow = 0.024})
	for i in 4:
		var s := Things.rod([0.034, 0.026, 0.020, 0.030][i], WAX[i % 2], Stage.ABOVE, 0.7)
		add_child(s)
		_streams.append(s)
	_pool = WaxPool.new(at + Vector3(0, 0.010, 0), 0.7)
	add_child(_pool)


func _top() -> Vector3:
	return at + Vector3(0, (TALL - 0.02) * _high(), 0)


func _high() -> float:
	return lerpf(1.0, 0.17, _burn)


func _a_wick() -> void:
	mark("wick")
	_wick = Things.rod(0.010, "#2a1c14")
	add_child(_wick)


func _light_it() -> void:
	mark("light")
	_fire = Things.flame(0.95)
	add_child(_fire)
	world.fx.burst(_top() + Vector3(0, 0.1, 0), {n = 16, colours = FIRE, speed = 0.7, up = 1.2, gravity = -0.3, life = 0.6, size = 0.03, glows = true})
	lamp(-1, 0.18, 5.0)
	key(at, 2.6, "#ffb860", 40.0)


func _frame(dt: float) -> void:
	# He has burned down while he waited. For this he has as much of himself as it takes.
	view.squash = view.squash.lerp(Vector3.ONE, 1.0 - exp(-dt * 4.0))
	var tall := clampf((2.25 - _stand.y) / 1.45, 1.0, 1.55)
	view.shape = Basis.from_scale(Vector3(1.0 - 0.18 * (tall - 1.0) / 0.55 * soft(1.1, 1.7), lerpf(1.0, tall, soft(1.1, 1.9) * (1.0 - soft(5.2, 5.9))), 1.0))
	if t > 1.1 and t <= 1.55:
		leap(_start, _stand, span(1.1, 1.55), 0.45)
	elif t > 5.45:
		# Back to his own side, to see what it looks like from there.
		leap(_stand, _start, span(5.45, 5.95), 0.3)
	elif t > 1.55:
		from = _stand
		view.lift.y = _stand.y
	from_heading = face_to(_start, at)
	if t > 1.3 and t < LIT:
		heading = lerp_angle(face_to(at, _start), atan2(0.47, 0.88), 0.35 * soft(1.3, 1.8))
	# Over them, like a jug.
	var tip := soft(1.7, 2.15) * (1.0 - soft(3.75, 4.15))
	var nod := soft(4.25, LIT) * (1.0 - soft(LIT + 0.25, LIT + 0.9))
	bends["hips"] = Vector3(26.0 * tip + 20.0 * nod, 0, 0)
	bends["chest"] = Vector3(30.0 * tip + 22.0 * nod, 0, 0)
	bends["head"] = Vector3(34.0 * tip + 30.0 * nod + 14.0 * soft(6.2, 7.0), 0, 0)
	for a: Array in [["arm_l", 1.0], ["arm_r", -1.0]]:
		var side := Vector3(cos(from_heading), 0, -sin(from_heading)) * float(a[1])
		var to := at + side * 0.24 + Vector3(0, 1.36, 0) + (_stand - at).normalized() * 0.05
		if tip > 0.01:
			reach(a[0], to, Vector3(0.9, -0.3, -0.3), tip)
		else:
			let_arm(a[0])
	if t > 2.05 and t < 3.95 and _streams:
		var lip := joint("head") + (at - _stand).normalized() * 0.13
		for i in _streams.size():
			var a := TAU * i / 4.0 + 0.6
			var wide := minf(1.0, 0.35 + (t - 2.05) * 0.9)
			var down := Vector3(at.x + sin(a) * 0.13 * wide, TALL - 0.06 - 0.08 * (i % 2), at.z + cos(a) * 0.13 * wide)
			var from_ := lip + Vector3(sin(a) * 0.05, 0.0, cos(a) * 0.05)
			var go := minf(1.0, (t - 2.05 - 0.05 * i) * 7.0)
			var stop := clampf((t - 3.55 - 0.06 * i) * 5.0, 0.0, 0.98)
			_streams[i].visible = go > 0.05 and stop < 0.95
			Things.lay(_streams[i], from_.lerp(down, stop), from_.lerp(down, maxf(go, 0.05)) + Vector3(0.006 * sin(t * 21.0 + i), 0, 0))
		_next -= dt
		if _next <= 0.0:
			_next = 0.05
			world.fx.burst(at + Vector3(0, TALL, 0), {n = 2, colours = WAX, speed = 0.7, up = 0.5, gravity = 7.0, life = 0.6, size = 0.035, spread = 0.12})
	if doll and t < 3.1:
		doll.more = {head = Vector3(4.0 * sin(t * 19.0), 5.0 * sin(t * 13.0), 0), lowerarm = Vector3(7.0 * sin(t * 17.0), 0, 0)}
	elif doll:
		doll.more = {}
	# And down it goes.
	_burn = ease(span(LIT + 0.55, 8.9), 1.25)
	if _pool:
		var r := 0.14 + 0.26 * soft(2.4, 4.2) + 0.24 * _burn
		_pool.scale = Vector3(r, 1.0, r)
	if doll:
		var wide := 1.0 + 0.55 * _burn
		var lean := Basis(Vector3.FORWARD, 0.10 * _burn)
		body.global_transform = Transform3D(Basis(Vector3.UP, heading) * lean * Basis.from_scale(Vector3(wide, _high(), wide * 1.1)), at)
	if _wax:
		_wax.set_shader_parameter("red", soft(5.6, 7.6) * 0.9)
	if _wick:
		Things.lay(_wick, _top() - Vector3(0, 0.03, 0), _top() + Vector3(0.01, 0.075 * soft(4.0, 4.3) + 0.06 * _burn, 0))
	if _fire:
		var k := minf(1.0, (t - LIT) * 4.0) * (1.0 - 0.3 * soft(8.9, 9.5))
		var q := 1.0 if calm else 1.0 + 0.09 * sin(t * 17.0) + 0.06 * sin(t * 29.0)
		_fire.transform = Transform3D(Basis.from_scale(Vector3(k, k * q, k)), _top() + Vector3(0.01, 0.045 + 0.06 * _burn, 0))
		_key.position = Vector3(at.x, _top().y + 1.9, at.z)
		_next -= dt
		if _next <= 0.0 and _burn > 0.0 and _burn < 0.97:
			_next = 0.09
			var a := _rng.randf() * TAU
			world.fx.burst(at + Vector3(sin(a) * 0.2, _top().y * _rng.randf_range(0.5, 1.0), cos(a) * 0.2), {n = 1, colours = WAX, speed = 0.05, up = 0.0, gravity = 3.0, life = 0.6, size = 0.035})
