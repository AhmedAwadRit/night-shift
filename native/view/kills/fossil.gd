extends KillScene
# It would love to shake hands. It is sorry. It has always been a little better with the other end.

const Props := preload("res://view/kills/props.gd")
const CUT := 1.04                       ## how high up they are bitten off

var _start := Vector3()
var _near := Vector3()
var _legs: Node3D
var _piece: Node3D
var _bitten := false
var _next := 0.0
var _fell := false
var _way := Vector3(0, 0, 1)
var _pivot: Node3D


func _begin() -> void:
	secs = 9.0
	from_heading = face_to(from, at)
	heading = face_to(at, from)
	_start = from
	# As near as the counter lets it.
	var d := (from - at)
	d.y = 0.0
	_near = at + d.normalized() * minf(d.length(), 1.45)
	body.look(from + Vector3(0, 1.5, 0), 2.0)
	look((at + from) * 0.5 + Vector3(0.1, 0.9, 0), 3.4, 0.8, 28.0, 30.0)
	beat(0.5, func() -> void:
		unmask()
		mark("split")
		body.mood("worried"))
	beat(1.05, func() -> void:
		view.truth.say(1.2)
		say("Sorry. It's the arms.", view.anchor()))
	beat(1.5, func() -> void: mark("arms"))
	beat(2.3, func() -> void: mark("arms"))
	beat(2.75, func() -> void:
		mark("roar")
		limp("dread", 0.25)
		doll.face("wide", "o")
		knock(0.15)
		look(at.lerp(from, 0.3) + Vector3(0.05, 1.05, 0), 2.9, 0.7, 30.0, 27.0))
	beat(3.5, _bite)
	beat(4.0, func() -> void:
		mark("crunch")
		knock(0.25)
		blood.spurt(joint("jaw"), Vector3(0, -0.3, 0), 30, 1.6, 1.2))
	beat(4.55, func() -> void:
		mark("gulp")
		look(at.lerp(from, 0.25) + Vector3(0.05, 0.85, 0), 3.2, 0.7, 28.0, 32.0))
	beat(4.95, func() -> void:
		if _piece:
			_piece.visible = false)
	for i in 5:
		beat(5.1 + 0.19 * i, func() -> void: _through(i))
	beat(5.75, _topple)
	beat(7.3, func() -> void:
		view.truth.say(0.9)
		view.truth.act("happy")
		say("Mm. Sorry.", view.anchor()))


func _bite() -> void:
	_bitten = true
	mark("bite")
	knock(0.45)
	var all := Carve.bake(body)
	var knots := []
	for s: String in ["thigh_l", "thigh_r"]:
		var q := body.skeleton.global_transform * body.skeleton.get_bone_global_pose(body.skeleton.find_bone(s)).origin
		q = Transform3D(Basis(Vector3.UP, heading), at).affine_inverse() * q
		knots.append(Vector4(q.x * 0.4, CUT, q.z, 0.055))
	_legs = all
	_pivot = Node3D.new()
	add_child(_pivot)
	_pivot.position = at
	_pivot.rotation.y = heading
	_pivot.add_child(_legs)
	Carve.between(_legs, -1.0, CUT, knots)
	Carve.say(_legs, "jag", 0.05)
	_piece = Carve.copy(all)
	add_child(_piece)
	Carve.between(_piece, CUT, 9.0, knots)
	Carve.say(_piece, "jag", 0.05)
	cover(_piece, "blood", 1.0, 0.1, {from = Vector3(0, CUT + 0.1, 0), reach = 0.6})
	cover(_legs, "blood", 1.05, 0.5, {from = Vector3(0, CUT, 0), reach = 1.0})
	clerk.visible = false
	blood.spurt(at + Vector3(0, CUT + 0.05, 0), Vector3.UP, 110, 3.2, 0.9)
	splash(at + Vector3(0, CUT, 0), 1.5)
	blood.pool(Vector2(at.x, at.z), 0.62, 3.2, 1.0, 0.2)


## There is nothing behind its ribs to keep anything in.
func _through(i: int) -> void:
	var n := Props.part(["arm_l", "fore_r", "ribs", "arm_r", "fore_l"][i])
	n.position = joint("ribs") + Vector3(_rng.randf_range(-0.08, 0.08), -0.1, _rng.randf_range(-0.08, 0.08))
	n.scale = Vector3.ONE * (0.8 if i != 2 else 0.6)
	add_child(n)
	cover(n, "blood", 1.0, 0.01, {from = n.position, reach = 0.6, along = true})
	loose.drop(n, Vector3(_rng.randf_range(-0.5, 0.5), 0.2, _rng.randf_range(-0.5, 0.5)), Vector3(_rng.randf_range(-5, 5), 0, _rng.randf_range(-5, 5)), 4.0)
	blood.spurt(n.position, Vector3.DOWN, 9, 0.8, 1.2)
	mark("rattle")


func _topple() -> void:
	_fell = true
	mark("topple")
	var w := free_way(1.2)
	_way = Vector3(w.x - at.x, 0, w.y - at.z).normalized()
	look(at + _way * 0.45 + Vector3(0, 0.3, 0), 2.5, 0.9, 14.0, 46.0, [at + Vector3(0, 0.1, 0), at + _way * 0.9 + Vector3(0, 0.1, 0)])
	drop_apron(0.05, at + Vector3(sin(heading), 0, cos(heading)) * 0.2, 0.5)


func _frame(dt: float) -> void:
	from_heading = face_to(from, at)
	# Two short arms, doing their best.
	var ask := soft(1.2, 1.6) * (1.0 - soft(2.55, 2.8))
	var stretch := 0.12 * absf(sin((t - 1.2) * 4.0))
	if ask > 0.0:
		var f := Vector3(sin(from_heading), 0, cos(from_heading))
		var s := Vector3(f.z, 0, -f.x)
		for q: Array in [["arm_l", 1.0], ["arm_r", -1.0]]:
			reach(q[0], joint("chest") + f * (0.55 + stretch) + s * q[1] * 0.14 + Vector3(0, 0.02, 0), Vector3(1, -0.5, 0), ask)
	else:
		let_arm("arm_l")
		let_arm("arm_r")
	from = _start.lerp(_near, soft(1.1, 1.6) * 0.5 + 0.5 * soft(2.8, 3.1))
	# Head back, mouth open as far as it goes, and then all of it at once.
	var back := soft(2.8, 3.2) * (1.0 - soft(3.34, 3.5))
	var in_ := pow(span(3.3, 3.5), 2.0) * (1.0 - soft(3.75, 4.45))
	var gape := 58.0 * soft(2.85, 3.25) * (1.0 - soft(3.45, 3.52)) + (9.0 * absf(sin(t * 9.0)) if t > 3.6 and t < 4.5 else 0.0) + 26.0 * soft(4.6, 4.75) * (1.0 - soft(5.0, 5.2))
	var up := soft(4.3, 4.6) * (1.0 - soft(5.2, 5.6))
	bends["neck"] = Vector3(-22.0 * back + 20.0 * in_ - 20.0 * up, 0, 0)
	bends["chest"] = Vector3(-10.0 * back + 6.0 * in_ - 8.0 * up, 0, 0)
	bends["head"] = Vector3(-24.0 * back + 22.0 * in_ - 46.0 * up + 8.0 * sin(t * 1.7) * soft(1.0, 1.3) * (1.0 - soft(2.7, 2.9)), 9.0 * sin(t * 15.0) * soft(3.6, 3.7) * (1.0 - soft(4.1, 4.3)), 0)
	bends["jaw"] = Vector3(gape, 0, 0)
	if in_ > 0.0 or view.lift != Vector3():
		lunge("jaw", at + Vector3(0, CUT + 0.18, 0) - Vector3(sin(from_heading), 0, cos(from_heading)) * 0.16, in_)
		# Over the counter, not through it.
		if at.x < 1.3:
			view.lift.y = maxf(view.lift.y, 0.16 * in_)
	if _piece and _piece.visible:
		# What is in its mouth goes where the mouth goes, and then down.
		var h := joint("jaw") + Vector3(sin(from_heading), 0, cos(from_heading)) * 0.2
		var down := soft(4.6, 4.95)
		var b := Basis(Vector3.UP, heading) * Basis(Vector3.BACK, 1.1 * soft(3.55, 4.0) + 0.12 * sin(t * 15.0)) * Basis(Vector3.RIGHT, -0.7 * soft(4.2, 4.6))
		var mid := Vector3(0, CUT + 0.12, 0)
		_piece.transform = Transform3D(b.scaled(Vector3.ONE * (1.0 - 0.55 * down)), h - b * mid * (1.0 - 0.55 * down) + Vector3(0, -0.25 * down, 0))
	_next -= dt
	if _bitten and _next <= 0.0:
		_next = 0.06
		if t < 4.9:
			blood.spurt(joint("jaw") + Vector3(sin(from_heading), 0, cos(from_heading)) * 0.25, Vector3.DOWN, 2, 0.5, 0.8)
		if not _fell:
			# The heart does not know yet. It is not there.
			var beat_ := 0.5 + 0.5 * sin(t * 9.0)
			blood.spurt(at + Vector3(0, CUT, 0), Vector3.UP, int(1 + 7 * beat_), 1.0 + 1.3 * beat_, 0.35)
	if _pivot:
		var wob := 0.05 * sin(t * 5.0) * soft(4.4, 5.6)
		var k := span(5.75, 6.3)
		_pivot.basis = Basis(Vector3.UP.cross(_way), 1.5 * k * k) * Basis(Vector3.UP, heading) * Basis(Vector3.RIGHT, -wob)
		if k >= 1.0 and not _pivot.has_meta("down"):
			_pivot.set_meta("down", true)
			mark("legs")
			knock(0.15)
			blood.spurt(at + _pivot.basis * Vector3(0, CUT, 0), _pivot.basis.y, 30, 1.6, 0.5)
		_pivot.position = at + Vector3(0, 0.11 * k, 0)
