extends KillScene
# Seven of them, always. They were only ever being polite together.

const Actor := preload("res://view/kills/actor.gd")
const Props := preload("res://view/kills/props.gd")
const LOOKS := [1, 2, 1, 1, 3, 2, 1]
const FEATHERS := ["#9aa8c0", "#eef0f2", "#6d7b98", "#7c1414", "#8b9ab5"]
const THIEF := 4                        ## the white one

var birds: Array[Actor] = []
var bones: Array[Node3D] = []
var eye: Node3D
var _p: Array[Vector3] = []
var _v: Array[Vector3] = []
var _seat: Array[Vector3] = []
var _next := 0.0
var _down := [false, false, false, false, false, false, false]


func _begin() -> void:
	secs = 8.2
	from_heading = face_to(from, at)
	heading = face_to(at, from)
	body.look(from + Vector3(0, 1.3, 0), 2.0)
	look((at + from) * 0.5 + Vector3(0.1, 0.9, 0), 3.3, 0.8, 28.0, 32.0)
	_seats()
	beat(0.5, func() -> void:
		unmask()
		mark("split")
		body.mood("worried"))
	beat(1.05, _rise)
	beat(1.5, func() -> void: limp("dread", 0.3))
	beat(1.9, func() -> void:
		mark("cloud")
		doll.face("wide", "o")
		key(at, 1.1, "#ffe6c8", 32.0)
		look(at + Vector3(0.1, 0.95, 0), 2.7, 0.9, 20.0, 34.0)
		cover(body, "blood", 1.25, 2.6, {from = at + Vector3(0, 1.3, 0), reach = 1.3}))
	beat(2.5, func() -> void: doll.to("grip", 0.3))
	for i in 7:
		beat(2.3 + 0.32 * i, func() -> void:
			mark("peck")
			knock(0.08)
			blood.spurt(at + Vector3(0, _rng.randf_range(0.7, 1.5), 0), Vector3(_rng.randf_range(-1, 1), 0.7, _rng.randf_range(-1, 1)), 22, 2.2, 0.7))
	beat(2.8, func() -> void: blood.pool(Vector2(at.x, at.z), 0.62, 3.0, 0.95))
	beat(3.4, func() -> void: splash(at + Vector3(0, 1.0, 0), 1.3, 0.7))
	beat(4.55, _bare)
	beat(4.95, func() -> void:
		mark("off")
		look(at + Vector3(0.05, 0.8, 0), 2.7, 0.8, 16.0, 36.0, [at + Vector3(0, 0.15, 0), at + Vector3(0, 0.8, 0), at + Vector3(0, 1.4, 0)]))
	beat(6.1, _clatter)


## Where five of them sit down when they have finished: along the counter if there is one.
func _seats() -> void:
	var g := Shop.build_grid(world._save)
	var dm := Shop.dims(world._save)
	var desk := at.x < 1.3
	for i in 7:
		var p: Vector3
		if desk:
			p = Vector3(1.28 + 0.34 * (i % 2), 0.0, clampf(at.z + [-0.9, -0.45, 0.62, 1.05, 0.2, 1.5, -1.3][i], 1.2, dm.d - 0.4))
			p.y = top(p)
		else:
			var a := TAU * i / 7.0 + 0.3
			p = at + Vector3(sin(a), 0, cos(a)) * (0.95 + 0.2 * (i % 2))
			p.x = clampf(p.x, 0.3, dm.w - 0.3)
			p.z = clampf(p.z, 0.3, dm.d - 0.3)
			if g.cells[int(p.z) * dm.w + int(p.x)] == 1:
				p = at + (p - at) * 0.6
		_seat.append(p)


func _rise() -> void:
	mark("rise")
	knock(0.15)
	body.act("startle")
	for i in 7:
		var b := Actor.new("bird", LOOKS[i])
		add_child(b)
		b.play("flap", 2.6 + 0.2 * (i % 3), 0.08 * i)
		birds.append(b)
		_p.append(joint("bird_%d" % i) - Vector3(0, 0.15, 0))
		var a := TAU * i / 7.0
		_v.append(Vector3(sin(a) * 1.6, 2.8 + 0.3 * (i % 4), cos(a) * 1.6))
		sizes["bird_%d" % i] = 0.0
	world.fx.burst(from + Vector3(0, 0.8, 0), {n = 26, colours = FEATHERS, speed = 1.6, up = 1.6, gravity = 0.9, life = 1.7, size = 0.06, flat = true, spread = 0.4})


func _bare() -> void:
	mark("bare")
	clerk.visible = false
	blood.spurt(at + Vector3(0, 1.0, 0), Vector3.UP, 70, 2.6, 1.3)
	world.fx.burst(at + Vector3(0, 1.0, 0), {n = 40, colours = FEATHERS, speed = 2.0, up = 1.2, gravity = 0.8, life = 2.0, size = 0.065, flat = true, spread = 0.35})
	bones = Props.skeleton(at, heading)
	for n in bones:
		add_child(n)
		cover(n, "blood", 0.72, 0.01, {from = at + Vector3(0, 0.95, 0), reach = 1.25, along = true})
	drop_apron(0.0, at + Vector3(sin(heading), 0, cos(heading)) * 0.12, 0.55)
	eye = Props.part("eye")
	eye.position = Vector3(0, 0.34, 0.30)
	birds[THIEF].add_child(eye)


## They stood so well.
func _clatter() -> void:
	mark("clatter")
	loose.landed.connect(func(_n: Node3D, hard: float) -> void:
		if hard > 1.2:
			mark("bone"))
	for n in bones:
		var h := n.position.y
		loose.drop(n, Vector3(_rng.randf_range(-0.4, 0.4), 0.1, _rng.randf_range(-0.3, 0.45)), Vector3(_rng.randf_range(-3, 3), _rng.randf_range(-2, 2), _rng.randf_range(-3, 3)), 5.0, 0.05 * (1.5 - h))


func _frame(dt: float) -> void:
	_next -= dt
	if _next <= 0.0 and t > 1.2 and t < 4.9:
		_next = 0.07
		world.fx.burst((at if t > 1.9 else (at + from) * 0.5) + Vector3(0, _rng.randf_range(0.6, 1.9), 0), {n = 2, colours = FEATHERS, speed = 1.3, up = 0.7, gravity = 0.8, life = 1.5, size = 0.055, flat = true, spread = 0.5})
	if doll and clerk.visible:
		var k := soft(2.2, 3.0)
		body.global_transform = Transform3D(Basis(Vector3.UP, heading + 0.5 * sin(t * 3.1) * k), at + Vector3(0.05 * sin(t * 15.0), 0, 0.05 * sin(t * 12.0)) * k)
		doll.more = {upperarm = [Vector3(30 * sin(t * 13.0) * k, 0, 25 * k), Vector3(30 * sin(t * 11.0 + 2.0) * k, 0, -25 * k)], spine_02 = Vector3(18 * sin(t * 7.0) * k, 0, 12 * sin(t * 9.0) * k)}
	if bones and t < 6.1:
		# A breath of wind, and nothing to hold it.
		for i in bones.size():
			bones[i].rotation.z = 0.03 * sin(t * 6.0) * soft(5.2, 6.0)
	for i in birds.size():
		_fly(i, dt)


func _fly(i: int, dt: float) -> void:
	var b := birds[i]
	var want: Vector3
	var stiff := 7.0
	var fast := 4.6
	if t < 1.9:
		var a := TAU * i / 7.0 + t * 4.4
		want = (at + from) * 0.5 + Vector3(sin(a) * 0.85, 1.75 + 0.12 * (i % 3), cos(a) * 0.85)
	elif t < 4.95:
		var way := 1.0 if i % 2 else -1.0
		var a := TAU * i / 7.0 + way * t * (6.4 + 0.5 * (i % 3))
		var r := 0.44 + 0.16 * sin(t * 5.0 + i * 1.7)
		want = at + Vector3(sin(a) * r, 0.45 + 1.25 * fposmod(i * 0.37 + 0.13 * sin(t * 2.3 + i), 1.0), cos(a) * r)
		stiff = 14.0
		fast = 6.0
	elif i == THIEF:
		# Off with it, right past us.
		want = at + to_us() * 9.0 + Vector3(0.9, 0.3, 0)
		stiff = 3.0
		fast = 2.2 + 2.0 * soft(5.4, 6.6)
	else:
		want = _seat[i] + Vector3(0, 0.3 * clampf(_p[i].distance_to(_seat[i]) - 0.15, 0.0, 1.0), 0)
		stiff = 6.0
		fast = 3.2
		if _p[i].distance_to(_seat[i]) < 0.1 or _down[i]:
			if not _down[i]:
				_down[i] = true
				b.play("peck" if i % 2 else "stand", 1.0, 0.2 * i)
			_p[i] = _p[i].lerp(_seat[i], minf(1.0, dt * 12.0))
			b.position = _p[i]
			b.rotation = Vector3(0, lerp_angle(b.rotation.y, face_to(_seat[i], at) + 0.5 * sin(i * 2.0), minf(1.0, dt * 5.0)), 0)
			b.tick(dt)
			return
	var d := want - _p[i]
	_v[i] = _v[i].lerp(d.limit_length(0.5) / 0.5 * fast, minf(1.0, dt * stiff))
	_p[i] += _v[i] * dt
	_p[i].y = maxf(0.02, _p[i].y)
	b.position = _p[i]
	var flat := Vector2(_v[i].x, _v[i].z)
	if flat.length() > 0.2:
		b.rotation.y = lerp_angle(b.rotation.y, atan2(flat.x, flat.y), minf(1.0, dt * 12.0))
		b.rotation.x = lerpf(b.rotation.x, clampf(-_v[i].y * 0.18, -0.5, 0.4), minf(1.0, dt * 8.0))
	b.tick(dt)
