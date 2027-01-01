extends KillScene
# It did say it was only passing through the cold department. One breath, and then one finger.

const WHITE := ["#ffffff", "#dff4ff", "#a8dcf5"]

var _stand := Vector3()
var _start := Vector3()
var _ice: ShaderMaterial
var _next := 0.0
var _bits: Array[Node3D] = []


func _begin() -> void:
	secs = 8.6
	from_heading = face_to(from, at)
	heading = face_to(at, from)
	_start = from
	_stand = beside(0.92)
	body.look(from + Vector3(0, 1.6, 0), 2.0)
	look((at + from) * 0.5 + Vector3(0.1, 0.9, 0), 3.4, 0.8, 28.0, 32.0)
	beat(0.5, func() -> void:
		unmask()
		mark("split")
		body.mood("worried"))
	beat(1.0, func() -> void: mark("step"))
	beat(1.5, func() -> void:
		mark("land")
		knock(0.3)
		heading = face_to(at, _stand)
		world.fx.burst(_stand + Vector3(0, 0.05, 0), {n = 24, colours = WHITE, speed = 1.6, up = 1.4, life = 0.7, size = 0.045, spread = 0.3})
		limp("dread", 0.25)
		doll.face("wide", "shut")
		look(at.lerp(_stand, 0.4) + Vector3(0.1, 1.05, 0), 2.9, 0.7, 34.0, 27.0, [at + Vector3(0, 0.9, 0), at + Vector3(0, 1.5, 0), _stand + Vector3(0, 1.7, 0)]))
	beat(2.05, func() -> void:
		mark("breath")
		view.truth.say(1.2)
		key(at, 1.3, "#cfeaff", 30.0)
		_ice = cover(body, "frost", 1.15, 1.5, {from = at + Vector3(0, 1.45, 0) + (_stand - at).normalized() * 0.2, reach = 1.9})
		doll.face("wide", "o"))
	beat(3.5, func() -> void: mark("frozen"))
	beat(4.75, func() -> void:
		mark("tap")
		world.fx.burst(at + Vector3(0, 1.28, 0) + (_stand - at).normalized() * 0.14, {n = 5, colours = WHITE, speed = 0.7, up = 0.6, life = 0.4, size = 0.02}))
	beat(5.2, _break)
	beat(5.5, func() -> void:
		look(at + Vector3(0.2, 0.35, 0.2), 2.9, 0.9, 16.0, 44.0, [at + Vector3(0, 0.1, 0), at + Vector3(0, 0.6, 0)]))


func _break() -> void:
	mark("shatter")
	knock(0.35)
	var ice := Carve.bake(body)
	clerk.visible = false
	blood.spurt(at + Vector3(0, 1.0, 0), Vector3.UP, 60, 2.6, 1.3)
	splash(at + Vector3(0, 0.9, 0), 1.3, 0.75)
	var b := Basis(Vector3.UP, heading)
	for s in Carve.shards(ice, 21, 5):
		var out := b * s.position
		s.transform = Transform3D(b, at + out)
		add_child(s)
		Carve.say(s, "below", Vector4(0, 1, 0, 80.0))
		Carve.say(s, "inside", Color("#8c1014"))
		cover(s, "frost", 0.85, 0.01, {from = s.position + Vector3(0, 0.1, 0), reach = 0.9, along = true})
		out.y = 0.0
		var far := _rng.randf_range(0.6, 1.9) * (1.15 - 0.45 * s.position.y / 1.7)
		var d := (out.normalized() * 0.8 + Vector3(_rng.randf_range(-1, 1), 0, _rng.randf_range(-1, 1)) * 0.7).normalized()
		loose.drop(s, d * far + Vector3(0, _rng.randf_range(0.0, 1.0), 0), Vector3(_rng.randf_range(-5, 5), _rng.randf_range(-4, 4), _rng.randf_range(-5, 5)), 1.1)
		_bits.append(s)
	loose.landed.connect(func(n: Node3D, hard: float) -> void:
		if hard > 1.0:
			mark("piece")
			blood.splat(Vector2(n.position.x, n.position.z), Vector2(), 0.07))
	world.fx.burst(at + Vector3(0, 1.0, 0), {n = 46, colours = WHITE, speed = 2.4, up = 1.8, life = 0.9, size = 0.035, spread = 0.3})
	drop_apron(0.0, at, 0.4)
	blood.pool(Vector2(at.x, at.z), 0.5, 2.4, 0.9, 0.3)


func _frame(dt: float) -> void:
	if t > 1.0 and t <= 1.5:
		leap(_start, _stand, span(1.0, 1.5), 1.25 if at.x < 1.3 else 0.5)
	elif t > 1.5:
		from = _stand
		view.lift.y = 0.0
	from_heading = lerp_angle(face_to(_start, at), face_to(_stand, at), soft(1.0, 1.4))
	if t > 1.3:
		# Half to it, half to us.
		heading = lerp_angle(face_to(at, _start), lerp_angle(face_to(at, _stand), atan2(0.47, 0.88), 0.42), soft(1.3, 1.7))
	view.lift.y -= crouch(0.5 * soft(1.35, 1.5) * (1.0 - soft(1.55, 1.9)))
	var down := soft(1.6, 2.0)
	var say_ := soft(2.0, 2.2) * (1.0 - soft(3.3, 3.6))
	bends["hips"] = Vector3(9.0 * down - 4.0 * say_, 0, 0)
	bends["chest"] = Vector3(7.0 * down - 12.0 * soft(1.7, 2.05) * (1.0 - soft(2.05, 2.3)), 0, 0)
	bends["head"] = Vector3(12.0 * down + 16.0 * soft(5.3, 5.8), 0, 0)
	# One hand on the counter, as if it were going to order something.
	var s := Vector3(cos(from_heading), 0, -sin(from_heading))
	for q: Array in [["arm_l", 1.0], ["arm_r", -1.0]]:
		var board: Vector3 = _stand + s * 0.52 * float(q[1]) + (at - _stand) * 0.25
		if top(board) == DESK:
			reach(q[0], board + Vector3(0, DESK + 0.06, 0), Vector3(0.6, 0.7, -0.4), soft(1.6, 2.1))
	_next -= dt
	if t > 2.05 and t < 3.3 and _next <= 0.0:
		_next = 0.03
		var mouth := joint("head") + Vector3(sin(from_heading), 0, cos(from_heading)) * 0.3
		var to := at + Vector3(0, 1.35, 0)
		for i in 3:
			var q := _rng.randf()
			world.fx.burst(mouth.lerp(to, q * 1.1), {n = 2, colours = WHITE, speed = 0.25, up = 0.1, gravity = 0.25, life = 0.6, size = 0.03 + 0.03 * q, spread = 0.06 + 0.30 * q, flat = true})
	if t > 2.9 and t < 5.2 and doll:
		# No longer any give in them.
		doll.more = {}
	# One finger. It takes its time, and it is careful.
	var k := soft(3.9, 4.6)
	if k > 0.0:
		var breast := at + Vector3(0, 1.28, 0)
		var d := (_stand - at)
		d.y = 0.0
		d = d.normalized()
		var back := 0.34 - 0.14 * soft(4.3, 4.6) + 0.10 * sin(span(4.6, 4.75) * PI) - 0.0
		if t > 4.75:
			back = 0.20 + 0.25 * soft(4.8, 5.3)
		var hand := breast + d * back
		# Afterwards it looks at the finger.
		hand = hand.lerp(joint("head") + Vector3(sin(from_heading), -0.25, cos(from_heading)) * 0.42, soft(5.9, 6.5))
		reach("arm_r", hand, Vector3(1.0, -0.4, 0), k)
