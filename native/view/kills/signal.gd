extends KillScene
# There is something wrong with the picture. It is not a bad one of the clerk, otherwise.

const MANY := 11
const OUT := [0.5, -0.8, 0.15, 1.0, -0.35, -1.0, 0.6, -0.1, 0.9, -0.65, 0.3]      ## how far each line goes
const SPARKS := ["#ffffff", "#ff4fa0", "#4dffb8", "#ffe04a"]

var _cuts := PackedFloat32Array()
var _slices: Array[Node3D] = []
var _off: Array[Vector3] = []
var _snow: Array[ShaderMaterial] = []
var _next := 0.0
var _fell := false
var _line := MeshInstance3D.new()


func _begin() -> void:
	secs = 8.0
	from_heading = face_to(from, at)
	heading = face_to(at, from)
	body.look(from + Vector3(0, 1.5, 0), 2.0)
	look((at + from) * 0.5 + Vector3(0.1, 0.9, 0), 3.4, 0.8, 28.0, 30.0)
	beat(0.5, func() -> void:
		unmask()
		mark("split")
		body.mood("worried"))
	beat(1.0, func() -> void:
		mark("static")
		view.truth.act("crackle")
		lamp(lamp_near(at), 0.45, 30.0))
	beat(1.5, func() -> void:
		limp("dread", 0.3)
		doll.face("wide", "o")
		_snow.append(cover(body, "snow", 1.0, 1.0, {colour = Color("#ff4fa0"), second = Color("#4dffb8")}))
		look(at + Vector3(0.1, 0.95, 0), 2.5, 0.9, 30.0, 30.0, [at + Vector3(0, 0.2, 0), at + Vector3(0, 0.9, 0), at + Vector3(0, 1.6, 0)]))
	beat(2.3, _cut)
	for i in 4:
		beat(2.6 + 0.48 * i, func() -> void: mark("slip"))
	beat(4.55, func() -> void:
		mark("hold")
		lamp(lamp_near(at), 1.0, 30.0)
		for m in _snow:
			m.set_shader_parameter("amount", 0.0)
		_covers.clear()
		_bleed())
	beat(5.35, _fall_apart)
	beat(5.7, func() -> void:
		look(at + Vector3(0.05, 0.4, 0.1), 2.5, 0.9, 14.0, 44.0, [at + Vector3(0, 0.1, 0), at + Vector3(0, 0.5, 0)]))
	beat(7.0, func() -> void:
		mark("off")
		view.truth.act("happy"))


func _cut() -> void:
	mark("cut")
	knock(0.2)
	var all := Carve.bake(body)
	_cuts.append(-0.1)
	var y := 0.0
	for i in MANY - 1:
		y += 1.66 / MANY * _rng.randf_range(0.72, 1.28)
		_cuts.append(y)
	_cuts.append(2.2)
	var into := Transform3D(Basis(Vector3.UP, heading), at).affine_inverse()
	var knots := {}
	for s: String in ["thigh_l", "thigh_r", "calf_l", "calf_r", "foot_l", "foot_r", "pelvis", "spine_03", "neck_01", "head"]:
		knots[s] = into * doll.at(s)
	for i in MANY:
		var n := Node3D.new()
		var c := Carve.copy(all)
		var low := _cuts[i]
		var high := _cuts[i + 1]
		var mid := (maxf(low, 0.0) + minf(high, 1.74)) * 0.5
		c.position = Vector3(0, -mid, 0)
		n.add_child(c)
		add_child(n)
		n.position = at + Vector3(0, mid, 0)
		n.rotation.y = heading
		n.set_meta("mid", mid)
		n.set_meta("tall", minf(high, 1.74) - maxf(low, 0.0))
		# The bones where it is cut: in the legs two, above them one.
		var b := []
		var h := high
		if h < knots.pelvis.y - 0.05:
			for s: String in ["_l", "_r"]:
				var a: Vector3 = knots["calf" + s] if h > knots["calf" + s].y else knots["foot" + s]
				var z: Vector3 = knots["thigh" + s] if h > knots["calf" + s].y else knots["calf" + s]
				var q := a.lerp(z, clampf((h - a.y) / maxf(0.01, z.y - a.y), 0.0, 1.0))
				b.append(Vector4(q.x, h, q.z, 0.030))
		else:
			b.append(Vector4(0, h, lerpf(knots.pelvis.z, knots.head.z, clampf((h - 0.9) / 0.7, 0.0, 1.0)) - 0.05, 0.045))
		Carve.between(c, low, high, b)
		Carve.say(c, "jag", 0.0)
		_slices.append(n)
		_off.append(Vector3())
		_snow.append(cover(c, "snow", 0.5, 0.01, {colour = Color("#ff4fa0"), second = Color("#4dffb8")}))
	clerk.visible = false


## The picture is clear again, and they are still like that.
func _bleed() -> void:
	for i in MANY:
		var n := _slices[i]
		if i > 0:
			blood.spurt(n.position, Vector3(_off[i].x, 0.1, _off[i].z), 12, 0.9, 1.4)
		cover(n, "blood", 0.8, 0.8, {from = n.position, reach = 0.5, along = true})
	blood.pool(Vector2(at.x, at.z), 0.72, 2.6, 1.0, 0.1)


func _fall_apart() -> void:
	_fell = true
	mark("apart")
	knock(0.25)
	splash(at + Vector3(0, 0.8, 0), 1.3, 0.8)
	loose.landed.connect(func(n: Node3D, hard: float) -> void:
		if hard > 0.9:
			mark("slab")
			blood.spray(Vector2(n.position.x, n.position.z), Vector2(), 7, 0.5, 3.0, 0.035))
	for i in MANY:
		var n := _slices[i]
		var o := loose.drop(n, _off[i] * 2.2 + Vector3(_rng.randf_range(-0.5, 0.5), 0.0, _rng.randf_range(-0.4, 0.6)) * (0.4 + 0.08 * i), Vector3(_rng.randf_range(-2.5, 2.5), _rng.randf_range(-2, 2), _rng.randf_range(-2.5, 2.5)) * (0.3 + 0.1 * i), 3.5, 0.03 * i)
		var tall: float = n.get_meta("tall")
		var wide := 0.17 if i < 6 else 0.21
		o.box = AABB(Vector3(-wide, -tall / 2, -0.11), Vector3(wide * 2, tall, 0.22))
	drop_apron(0.1, at + Vector3(sin(heading), 0, cos(heading)) * 0.25, 0.5)


func _frame(dt: float) -> void:
	_next -= dt
	var go := _next <= 0.0
	if go:
		_next = 0.34 if calm else 1.0 / 12.0
	for m in _snow:
		m.set_shader_parameter("now", t * (0.12 if calm else 1.0))
	if go and t > 1.0 and t < 4.5:
		world.fx.burst(at.lerp(from, _rng.randf()) + Vector3(0, _rng.randf_range(0.6, 1.6), 0), {n = 1, colours = SPARKS, speed = 0.8, up = 0.3, gravity = 0.0, life = 0.25, size = 0.03, glows = true})
		if not calm:
			lamp(lamp_near(at), _rng.randf_range(0.35, 0.75), 60.0)
	if not _slices or _fell:
		return
	# Sideways is sideways in the picture.
	var side := to_us().cross(Vector3.UP).normalized() * -1.0
	# Each line further out, in jumps; and now and then the whole of it catches itself for a moment.
	var far := 0.08 + 0.26 * soft(2.4, 4.3)
	if go and t < 4.5:
		var catch_ := _rng.randf() < 0.16
		for i in MANY:
			var w := float(OUT[(i + int(t * 3.0)) % MANY]) * _rng.randf_range(0.7, 1.1)
			_off[i] = Vector3() if catch_ and t < 4.1 else side * w * far * (0.45 + 0.55 * i / MANY)
	for i in MANY:
		var n := _slices[i]
		var mid: float = n.get_meta("mid")
		var to := at + Vector3(0, mid, 0) + _off[i]
		n.position = n.position.lerp(to, minf(1.0, dt * 2.5)) if calm else to
