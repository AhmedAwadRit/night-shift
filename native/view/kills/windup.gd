extends KillScene
# It was made by somebody who thought of everything. It assumes that you were too.

const Things := preload("res://view/kills/things.gd")
const NECK := 1.46
const FOUND := 2.75
const WIND := 3.45
const EACH := 0.44
const TURNS := 6
const SNAP := WIND + EACH * TURNS + 0.25
const FALL_ := SNAP + 1.75
## Each time a little further than anybody can.
const TENSE := {upperarm = [Vector3(4, 0, -16), Vector3(4, 0, 16)], lowerarm = Vector3(84, 0, 0), hand = Vector3(-34, 0, 0), clavicle = Vector3(0, 0, 0), head = Vector3(-15, 0, 0), neck_01 = Vector3(-10, 0, 0), spine_01 = Vector3(-5, 0, 0), spine_02 = Vector3(-6, 0, 0), spine_03 = Vector3(-7, 0, 0), thigh = Vector3(-4, 0, 0), calf = Vector3(3, 0, 0), foot = Vector3(-38, 0, 0), fingers = Vector3(-14, 0, 0)}

var _start := Vector3()
var _stand := Vector3()
var _yaw := 28.0
var _brass: Node3D
var _turn := 0.0
var _tight := 0.0
var _head: Node3D
var _trunk: Node3D
var _spring: Node3D
var _hook := Transform3D()
var _fell := false
var _next := 0.0


func _begin() -> void:
	secs = 9.6
	from_heading = face_to(from, at)
	heading = face_to(at, from)
	_start = from
	_stand = beside(0.66)
	_yaw = side_on(_stand, 42.0)
	body.look(from + Vector3(0, 1.5, 0), 2.0)
	look((at + from) * 0.5 + Vector3(0.1, 0.95, 0), 3.3, 0.8, 28.0, 30.0)
	beat(0.45, func() -> void:
		unmask()
		mark("split")
		body.mood("worried"))
	for i in 4:
		beat(0.95 + 0.25 * i, func() -> void: mark("tick"))
	beat(1.9, func() -> void:
		mark("land")
		look(at.lerp(_stand, 0.35) + Vector3(0.05, 1.05, 0), 2.7, 0.7, _yaw, 25.0, [at + Vector3(0, 1.0, 0), at + Vector3(0, 1.5, 0), _stand + Vector3(0, 1.3, 0)])
		limp({upperarm = [Vector3(34, 0, -24), Vector3(26, 0, 26)], lowerarm = Vector3(60, 0, 0), head = Vector3(-4, 34, 0), neck_01 = Vector3(0, 26, 0), spine_02 = Vector3(0, 10, 0), thigh = [Vector3(6, 0, 2), Vector3(-6, 0, -3)], calf = Vector3(8, 0, 0), fingers = Vector3(10, 0, 0)}, 0.4)
		doll.face("wide", "o"))
	beat(FOUND, func() -> void:
		mark("found")
		_brass = Things.key(1.0)
		add_child(_brass)
		blood.spurt(_back() * Vector3(0, 0, 0.02), _back().basis.z, 9, 1.0, 0.8)
		say("Oh! You have one too.", joint("head") + Vector3(0, 0.55, 0))
		doll.to("brace", 0.2))
	for i in TURNS:
		beat(WIND + EACH * i, _wind.bind(i))
	beat(WIND + EACH * (TURNS - 1), func() -> void: say("And one more.", joint("head") + Vector3(0, 0.55, 0)))
	beat(SNAP, _snap)
	beat(FALL_, _topple)
	beat(FALL_ + 0.95, func() -> void:
		mark("again")
		say("Again?", joint("head") + Vector3(0, 0.55, 0)))


## Where a key would be, if somebody had one: between the shoulders, its handle behind them.
func _back() -> Transform3D:
	var b := body.global_transform
	var p := doll.at("spine_03") if doll else b * Vector3(0, 1.25, 0)
	return Transform3D(Basis(Vector3.UP, heading + PI), p - b.basis.z.normalized() * 0.115 + Vector3(0, 0.05, 0))


func _wind(i: int) -> void:
	mark("wind")
	_tight = (i + 1.0) / TURNS
	var p := {}
	for b: String in TENSE:
		var v: Variant = TENSE[b]
		p[b] = [v[0] * _tight, v[1] * _tight] if v is Array else v * _tight
	doll.to(p, 0.16)
	doll.face("wide", "shut" if i < 3 else "o")
	blood.spurt(_back().origin, _back().basis.z + Vector3(0, -0.4, 0), 3 + 3 * i, 0.5 + 0.2 * i, 1.0)
	if i == 2:
		cover(body, "blood", 1.0, 1.4, {from = _back().origin, reach = 0.75})


func _snap() -> void:
	mark("snap")
	knock(0.45)
	var all := Carve.bake(body)
	var into := Transform3D(Basis(Vector3.UP, heading), at).affine_inverse()
	var knot := into * doll.at("neck_01")
	var cut: float = knot.y + 0.045
	var bone := [Vector4(knot.x, cut, knot.z, 0.05)]
	_trunk = Node3D.new()
	add_child(_trunk)
	_trunk.transform = Transform3D(Basis(Vector3.UP, heading), body.global_position)
	_trunk.add_child(all)
	Carve.between(all, -9.0, cut, bone)
	Carve.say(all, "jag", 0.03)
	for m: MeshInstance3D in all.get_children():
		# The floor goes on showing what it always showed of them.
		if String(m.name).begins_with("apron") or String(m.name).begins_with("badge"):
			m.layers = Stage.BOTH
	var top := Carve.copy(all)
	Carve.between(top, cut, 9.0, bone)
	Carve.say(top, "jag", 0.03)
	top.position = -Vector3(knot.x, cut, knot.z)
	_head = Node3D.new()
	_head.add_child(top)
	add_child(_head)
	_hook = Transform3D(Basis(), Vector3(knot.x, cut, knot.z))
	_spring = Things.spring()
	add_child(_spring)
	cover(all, "blood", 1.1, 0.3, {from = _hook.origin, reach = 0.95})
	cover(top, "blood", 1.0, 0.2, {from = _hook.origin, reach = 0.24})
	clerk.visible = false
	var neck := _trunk.transform * _hook.origin
	blood.spurt(neck, Vector3.UP, 110, 3.4, 0.55)
	splash(neck, 1.5)
	blood.pool(Vector2(at.x, at.z), 0.62, 3.0, 1.0, 0.25)
	world.fx.burst(neck, {n = 10, colours = ["#cf9a2c", "#93a2aa", "#fff0ac"], speed = 2.2, up = 2.6, life = 1.0, size = 0.03})
	look(at.lerp(_stand, 0.30) + Vector3(0.05, 1.22, 0), 3.5, 0.5, _yaw, 27.0, [neck, neck + Vector3(0, 0.6, 0), at + Vector3(0, 0.9, 0)])


func _topple() -> void:
	_fell = true
	mark("topple")
	knock(0.2)
	var w := free_way(1.3)
	var way := Vector3(w.x - at.x, 0, w.y - at.z).normalized()
	_brass.reparent(_trunk)
	var o := loose.drop(_trunk, way * 0.5, Vector3.UP.cross(way) * 2.6, 4.0)
	o.box = AABB(Vector3(-0.22, 0.0, -0.13), Vector3(0.44, 1.42, 0.26))
	_spring.reparent(_head)
	var h := loose.drop(_head, way * 1.3 + Vector3(0, 0.4, 0), Vector3(3.0, 1.0, 4.0), 1.6)
	h.box = AABB(Vector3(-0.11, 0.0, -0.11), Vector3(0.22, 0.27, 0.22))
	loose.landed.connect(func(n: Node3D, hard: float) -> void:
		if hard > 0.9:
			mark("thud")
			blood.spray(Vector2(n.position.x, n.position.z), Vector2(way.x, way.z), 14, 0.6, 1.5, 0.04))
	look(at + way * 0.35 + Vector3(0.05, 0.6, 0), 3.3, 1.1, lerpf(_yaw, 28.0, 0.6), 42.0, [at + way * 0.8 + Vector3(0, 0.1, 0), at + Vector3(0, 0.3, 0), _stand + Vector3(0, 1.2, 0)])


func _frame(dt: float) -> void:
	# It comes in hops, as it is made to, and stops with a click.
	if t > 0.95 and t <= 1.9:
		var k := span(0.95, 1.9) * 4.0
		var i := minf(floorf(k), 3.0)
		var f := smoothstep(0.0, 0.7, k - i)
		var over := 1.35 if at.x < 1.3 and i == 1.0 else 0.10
		var q := (i + f) / 4.0
		if at.x < 1.3:
			# Up to the counter, over it, and two more.
			q = [0.0, 0.14, 0.80, 0.9, 1.0][int(i)] + ([0.14, 0.66, 0.10, 0.10][int(i)] as float) * f
		from = _start.lerp(_stand, q)
		view.lift.y = over * sin(PI * clampf((k - i) / 0.7, 0.0, 1.0))
	elif t > 1.9:
		from = _stand
		view.lift.y = 0.0
	from_heading = lerp_angle(face_to(_start, at), face_to(_stand, at), soft(1.3, 1.9))
	# They turn away from it, half, and that is how it comes to see their back.
	if t > 1.5 and not _head:
		var us := deg_to_rad(_yaw)
		heading = lerp_angle(face_to(at, _start), lerp_angle(face_to(_stand, at), us, 0.34), soft(1.5, 2.3))
	var lean_ := soft(2.2, FOUND - 0.1) * (1.0 - soft(SNAP, SNAP + 0.25))
	bends["hips"] = Vector3(8.0 * lean_ - 10.0 * soft(SNAP, SNAP + 0.15) * (1.0 - soft(FALL_, FALL_ + 0.5)), 0, 0)
	bends["head"] = Vector3(12.0 * lean_, 0, _tick(16.0 * soft(2.25, 2.5) * (1.0 - soft(WIND - 0.2, WIND)) - 22.0 * soft(FALL_ + 0.6, FALL_ + 0.8)))
	if _brass:
		var i := clampf((t - WIND) / EACH, -1.0, float(TURNS))
		var n := floorf(maxf(i, 0.0))
		var at_ := (n + smoothstep(0.0, 0.55, i - n)) * PI if i >= 0.0 else 0.0
		if t < SNAP:
			_turn = minf(at_, TURNS * PI)
		elif not _fell:
			# All of it at once, the other way.
			_turn -= dt * 46.0 * exp(-(t - SNAP) * 1.1) * (0.35 if calm else 1.0)
		if not _fell:
			var b := _back() if not _trunk else Transform3D(_key_rest.basis, _key_rest.origin)
			if not _trunk:
				_key_rest = b
			_brass.global_transform = b * Transform3D(Basis(Vector3.BACK, _turn).scaled_local(Vector3.ONE * minf(1.25, (t - FOUND) * 9.0)), Vector3(0, 0, -0.10 * (1.0 - soft(FOUND, FOUND + 0.2))))
		# Both of its hands on it, one each side, and round.
		var hold_ := soft(WIND - 0.35, WIND - 0.05) * (1.0 - soft(SNAP, SNAP + 0.12))
		if hold_ > 0.01:
			var g := _brass.global_transform
			for a: Array in [["arm_l", 1.0], ["arm_r", -1.0]]:
				var turn := fposmod(_turn, PI)
				var reach_ := Vector3(0.085 * float(a[1]), 0, 0).rotated(Vector3.BACK, turn if turn < PI * 0.5 else turn - PI)
				reach(a[0], _key_rest * (reach_ + Vector3(0, 0, 0.24)), Vector3(1.0, -0.3, -0.2), hold_)
		else:
			let_arm("arm_l")
			let_arm("arm_r")
	if t > FOUND - 0.5 and t < FOUND + 0.3:
		# One finger first, to make sure.
		reach("arm_r", _back().origin + _back().basis.z * (0.10 + 0.10 * (1.0 - soft(FOUND - 0.4, FOUND))), Vector3(1.0, -0.3, -0.2), soft(FOUND - 0.5, FOUND - 0.1))
	if doll and not _head:
		var shake := 2.0 + 6.0 * _tight
		doll.more = {head = Vector3(shake * 0.4 * sin(t * 39.0), 0, shake * 0.4 * sin(t * 33.0)), lowerarm = Vector3(shake * sin(t * 41.0), 0, 0), hand = Vector3(0, 0, shake * sin(t * 37.0))}
		# On their toes, and then not even that.
		body.global_transform = Transform3D(Basis(Vector3.UP, heading + 0.03 * _tight * sin(t * 43.0)), at + Vector3(0, 0.085 * _tight, 0))
	if _head and not _fell:
		var s := t - SNAP
		var out_ := 0.52 * (1.0 - exp(-s * 9.0)) * (1.0 + 0.45 * sin(s * 13.0) * exp(-s * 1.6))
		var b := Basis(Vector3.UP, heading)
		var tip := Basis(Vector3.RIGHT, 0.34 * sin(s * 7.0) * exp(-s * 0.9)) * Basis(Vector3.BACK, 0.38 * sin(s * 5.3 + 1.0) * exp(-s * 0.8))
		var neck := _trunk.transform * _hook.origin
		_spring.transform = Transform3D(b * tip * Basis.from_scale(Vector3(1, maxf(0.02, out_), 1)), neck)
		_head.transform = Transform3D(b * tip * tip, neck + b * tip * Vector3(0, out_, 0))
		_next -= dt
		if _next <= 0.0:
			_next = 0.05
			blood.spurt(neck, Vector3.UP, 4, 2.2 * exp(-s * 0.9), 0.6)


var _key_rest := Transform3D()


## In clicks, as everything it does.
static func _tick(deg: float) -> float:
	return snappedf(deg, 5.5)
