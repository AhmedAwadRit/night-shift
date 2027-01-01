extends KillScene
# Measured already. Eight hands make short work of it.

const Things := preload("res://view/kills/things.gd")
const SILK := ["#f6f2e8", "#dcd6e0"]
const ARMS := ["arm_l", "arm_r", "brm_l", "brm_r", "crm_l", "crm_r"]
const ROOF := 2.72
const MID := 0.86                        ## of the clerk: what they turn about
const WRAP := 1.55
const HANG := 3.55
const STRAW := 5.35
const DRINK := 5.75

var _start := Vector3()
var _stand := Vector3()
var _silk: ShaderMaterial
var _rope: Node3D
var _lines: Array[Node3D] = []
var _label: Node3D
var _straw: Node3D
var _red: Node3D
var _spun := 0.0
var _gone := 0.0
var _gone_want := 0.0
var _tight := 1.0
var _hangs := Vector3()
var _yaw := 28.0


func _begin() -> void:
	secs = 9.6
	from_heading = face_to(from, at)
	heading = face_to(at, from)
	_start = from
	_stand = beside(1.0)
	_yaw = side_on(_stand, 34.0)
	body.look(from + Vector3(0, 1.6, 0), 2.0)
	look((at + from) * 0.5 + Vector3(0.1, 1.0, 0), 3.4, 0.8, 28.0, 30.0)
	beat(0.4, func() -> void:
		unmask()
		mark("split")
		body.mood("worried"))
	beat(0.85, func() -> void: mark("step"))
	beat(1.3, func() -> void:
		mark("land")
		limp("dread", 0.2)
		doll.face("wide", "o")
		look(at.lerp(_stand, 0.35) + Vector3(0.05, 1.02, 0), 3.0, 0.6, _yaw, 26.0, [at + Vector3(0, 1.0, 0), at + Vector3(0, 1.6, 0), _stand + Vector3(0, 1.2, 0)]))
	beat(WRAP, func() -> void:
		mark("wrap")
		doll.to({upperarm = [Vector3(14, 30, -64), Vector3(14, -30, 64)], lowerarm = [Vector3(50, 0, 0), Vector3(60, 0, 0)], head = Vector3(-6, 0, 0), thigh = Vector3.ZERO, calf = Vector3.ZERO, foot = Vector3(-14, 0, 0)}, 0.7)
		_silk = cover(body, "thread", 1.02, 1.9, {from = at, reach = 1.72, colour = Color(SILK[0]), second = Color("#8f879c"), grow = 0.030})
		for i in 4:
			var l := Things.rod(0.0045, SILK[0])
			add_child(l)
			_lines.append(l))
	beat(3.0, func() -> void: mark("wrap"))
	beat(HANG, _hoist)
	beat(4.55, _tie)
	beat(STRAW, _a_straw)
	for i in 5:
		beat(DRINK + 0.15 + 0.46 * i, func() -> void:
			mark("slurp")
			_gone_want = (i + 1) / 5.0)
	beat(8.35, func() -> void:
		mark("dregs")
		blood.stop(_drops) if _drops else null)
	beat(8.75, func() -> void:
		# It fitted. Then it is pulled tight.
		mark("tighten")
		knock(0.15)
		_tight = 0.5
		blood.spurt(_chest() + Vector3(0, -0.5, 0), Vector3.DOWN, 20, 1.0, 1.2))


var _drops: Array = []


func _hoist() -> void:
	mark("hoist")
	for l in _lines:
		l.queue_free()
	_lines.clear()
	_rope = Things.rod(0.010, SILK[0])
	add_child(_rope)
	look(at.lerp(_stand, 0.35) + Vector3(0.05, 1.42, 0), 3.15, 0.9, _yaw, 20.0, [at + Vector3(0, 1.2, 0), at + Vector3(0, 2.0, 0), _stand + Vector3(0, 1.2, 0)])


func _tie() -> void:
	mark("label")
	_label = Things.label("40 L")
	add_child(_label)
	say("Forty long.", joint("head") + Vector3(0, 0.45, 0))


func _a_straw() -> void:
	mark("straw")
	_straw = Things.rod(0.016, "#f4f0e6", Stage.ABOVE, 0.3)
	_red = Things.rod(0.0185, "#a01418", Stage.ABOVE, 0.6)
	add_child(_straw)
	add_child(_red)
	blood.spurt(_chest(), (_stand - at).normalized() + Vector3(0, 0.3, 0), 14, 1.2)
	_drops = blood.drip(func() -> Vector3: return _hangs + Vector3(0, -1.66, 0), 0.16, 0.03)
	blood.pool(Vector2(at.x, at.z), 0.5, 3.4, 0.9, 0.5)


## Where the straw goes in: their chest, or where that is now.
func _chest() -> Vector3:
	return body.global_transform * Vector3(0, 0.98, 0) + (_stand - at).normalized() * 0.13 * lerpf(1.0, 0.5, _gone)


func _frame(dt: float) -> void:
	if t > 0.85 and t <= 1.3:
		leap(_start, _stand, span(0.85, 1.3), 1.25 if at.x < 1.3 else 0.5)
	elif t > 1.3:
		from = _stand
		view.lift.y = 0.0
	from_heading = face_to(from, at) if t > 1.0 else face_to(_start, at)
	var d := (_stand - at)
	d.y = 0.0
	d = d.normalized()
	var side := Vector3(cos(from_heading), 0, -sin(from_heading))
	# Round and round: the clerk turns, the hands go up and down.
	var w := soft(WRAP, WRAP + 0.25) * (1.0 - soft(HANG - 0.15, HANG + 0.2))
	_spun = TAU * 3.5 * smoothstep(WRAP - 0.1, HANG, t)
	if t > 1.3 and doll:
		heading = face_to(at, _start)
	bends["hips"] = Vector3(10.0 * soft(1.3, 1.7), 0, 0)
	bends["chest"] = Vector3(8.0 * soft(1.3, 1.7) - 10.0 * soft(HANG, HANG + 0.6), 0, 0)
	if w > 0.0:
		for i in ARMS.size():
			var k := 1.0 if i % 2 == 0 else -1.0
			var a := t * (7.0 if calm else 11.0) + i * 2.1
			var p := at + Vector3(0, 1.0 + 0.42 * sin(a * 0.7 + i), 0) + side * k * (0.20 + 0.10 * cos(a)) + d * (0.16 + 0.12 * sin(a))
			reach(ARMS[i], p, Vector3(0.9, 0.5, -0.2), w)
			if i < _lines.size():
				Things.lay(_lines[i], joint(ARMS[i] + "_3"), at + Vector3(0, clampf(1.72 * span(WRAP, WRAP + 1.9) + 0.08 * (i - 1.5), 0.05, 1.6), 0) + side * k * 0.14)
	elif t < STRAW:
		for i in range(2, 6):
			let_arm(ARMS[i])
	# Up by the ankles.
	var up := soft(HANG, HANG + 0.75)
	var feet := 2.52
	if doll:
		var mid := at + Vector3(0, lerpf(MID, feet - MID, up), 0)
		if up > 0.0:
			var swing := 0.16 * sin((t - HANG) * 3.1) * exp(-(t - HANG) * 0.55) * up
			if t > STRAW:
				swing += 0.05 * sin((t - STRAW) * 7.0) * exp(-(t - STRAW) * 2.0)
			var b := Basis(d.cross(Vector3.UP), swing)
			var hook := Vector3(at.x, ROOF, at.z)
			mid = hook + b * (mid - hook)
			var turn := b * Basis(Vector3(cos(heading), 0, -sin(heading)), PI * up) * Basis(Vector3.UP, heading + _spun)
			_body_at(turn, mid)
			_hangs = body.global_transform * Vector3(0, 0.02, 0)
			Things.lay(_rope, _hangs, hook)
		else:
			_body_at(Basis(Vector3.UP, heading + _spun), mid)
	# One holds the label, two the straw. The rest have nothing to do, and fold themselves.
	if _label:
		var us := Vector3(sin(deg_to_rad(_yaw)), 0, cos(deg_to_rad(_yaw)))
		var on := body.global_transform * Vector3(0.0, 0.52, 0.0) + us * lerpf(0.32, 0.20, _gone) + d * 0.05
		var hand := on + Vector3(0, -0.05, 0) + d * 0.06
		_label.global_transform = Transform3D(Basis(Vector3.UP, deg_to_rad(_yaw) + 0.20 * sin(t * 4.0) * exp(-(t - 4.55))).scaled_local(Vector3.ONE * 1.5), on)
		var k := soft(4.35, 4.6) * (1.0 - soft(5.0, 5.3))
		reach("arm_r", hand, Vector3(0.9, -0.3, -0.2), k)
		reach("arm_l", hand + side * 0.08, Vector3(0.9, -0.3, -0.2), k)
	if _straw:
		_gone = move_toward(_gone, _gone_want, dt * 0.9)
		var mouth := joint("head") + Vector3(sin(from_heading), 0, cos(from_heading)) * 0.17 + Vector3(0, 0.02, 0)
		var hole := _chest()
		var far := mouth - (hole - mouth) * 0.06
		var go := soft(STRAW, STRAW + 0.35)
		Things.lay(_straw, far, far.lerp(hole, lerpf(0.5, 1.0, go)))
		var in_ := clampf((t - DRINK) * 2.2, 0.0, 1.0) * (1.0 - soft(8.25, 8.5))
		_red.visible = in_ > 0.03
		Things.lay(_red, hole, hole.lerp(far, in_ * 0.97))
		for q: Array in [["brm_l", 0.45, 0.03], ["brm_r", 0.62, -0.03]]:
			reach(q[0], far.lerp(hole, q[1]) + side * float(q[2]), Vector3(0.9, -0.6, 0.0), go)
		if _silk:
			_silk.set_shader_parameter("red", soft(STRAW, 7.6) * 0.62)
		sizes["abdomen"] = 1.0 + 0.5 * _gone


## Thinner every time. Their middle is where it says.
func _body_at(turn: Basis, mid: Vector3) -> void:
	_squeeze = lerpf(_squeeze, _tight, 0.25)
	var pull := 1.0 + 0.10 * (sin(_gone * PI * 10.0) if _gone < 1.0 else 0.0)
	var wide := lerpf(1.0, 0.44, _gone) * pull * lerpf(0.72, 1.0, _squeeze) * (1.0 - 0.1 * soft(WRAP, HANG))
	var b := turn * Basis.from_scale(Vector3(wide, 1.0, wide))
	body.global_transform = Transform3D(b, mid - b * Vector3(0, MID, 0))


var _squeeze := 1.0
