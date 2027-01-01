extends KillScene
# They were asked in. They take what there is, no more, and they keep count.

const Things := preload("res://view/kills/things.gd")
const COUNT := ["One.", "Two.", "Three.", "Four.", "Five.", "Six.", "Seven.", "Eight. Thank you."]
const FIRST := 2.55
const EACH := 0.53
const LAST := FIRST + EACH * 8

var _stand := Vector3()
var _to := Vector3(0, 0, -1)
var _wrist := Vector3()
var _pale: ShaderMaterial
var _red: ShaderMaterial
var _had := 0.0
var _had_want := 0.0
var _cloth: MeshInstance3D
var _drip: Array = []


func _begin() -> void:
	secs = 9.4
	from_heading = face_to(from, at)
	heading = face_to(at, from)
	_stand = beside(0.84)
	_to = (_stand - at).normalized()
	_wrist = at + _to * 0.37 + Vector3(0, 1.16, 0)
	body.look(from + Vector3(0, 1.6, 0), 2.0)
	look((at + from) * 0.5 + Vector3(0.1, 1.0, 0), 3.2, 0.9, 28.0, 29.0)
	beat(0.4, func() -> void:
		view.truth.say(1.0)
		say("You did ask me in.", view.anchor()))
	# One look away, and they are on this side.
	beat(1.35, func() -> void:
		mark("blink")
		lamp(-1, 0.0, 60.0))
	beat(1.9 if calm else 1.55, _here)


func _here() -> void:
	mark("hand")
	from = _stand
	from_heading = face_to(_stand, at)
	heading = face_to(at, _stand)
	lamp(-1, 0.5, 20.0)
	key(at.lerp(_stand, 0.4), 1.5, "#ffeedd", 30.0)
	limp({upperarm = [Vector3(20, 0, -20), Vector3(40, 0, 20)], lowerarm = Vector3(30, 0, 0), head = Vector3(-8, 0, 0), neck_01 = Vector3(-10, 0, 0), spine_01 = Vector3(-6, 0, 0), thigh = [Vector3(8, 0, 2), Vector3(-12, 0, -3)], calf = [Vector3(8, 0, 0), Vector3(14, 0, 0)], foot = Vector3(-2, 0, 0), fingers = Vector3(10, 0, 0)}, 0.25)
	doll.face("wide", "o")
	# From the side, or as near to it as can be.
	var yaw := side_on(_stand)
	look(at.lerp(_stand, 0.42) + Vector3(0, 1.02, 0), 2.6, 0.7, yaw, 24.0, [at + Vector3(0, 1.4, 0), _wrist, _stand + Vector3(0, 1.3, 0)])
	beat(FIRST - 0.1, func() -> void:
		mark("bite")
		_pale = cover(body, "pale", 0.0, 0.5, {from = _wrist, reach = 1.5, colour = Color("#dfe2e0"), second = Color("#8f979c"), grow = 0.003})
		blood.spurt(_wrist, Vector3(0, 1.0, 0) - _to * 0.5, 34, 2.1, 0.9)
		_drip = blood.drip(_wrist + Vector3(0, -0.03, 0), 0.05, 0.034)
		blood.pool(Vector2(_wrist.x, _wrist.z), 0.36, 4.0, 0.9, 0.3)
		_red = cover(view.truth, "blood", 1.25, 1.6, {from = joint("head") + _mouth() * 0.16 + Vector3(0, -0.02, 0), reach = 0.34})
		doll.face("wide", "shut"))
	for i in 8:
		beat(FIRST + EACH * i, func() -> void:
			mark("sip")
			if i in [2, 4, 6]:
				blood.spurt(joint("head") + _mouth() * 0.16, Vector3(0, 0.3, 0) - _to, 10, 0.9, 1.0)
			_had_want = (i + 1) / 8.0)
		beat(FIRST + EACH * (i + 0.62), func() -> void:
			say(COUNT[i], joint("head") + Vector3(0, 0.45, 0)))
	beat(FIRST + EACH * 4, func() -> void: doll.face("half", "o"))
	beat(FIRST + EACH * 7, func() -> void: doll.face("shut", "o"))
	beat(LAST + 0.1, func() -> void:
		blood.stop(_drip)
		_gives.clear()
		doll.to({upperarm = [Vector3(2, 0, -26), Vector3(8, 0, 26)], lowerarm = Vector3(6, 0, 0), head = Vector3(-30, 24, 0), neck_01 = Vector3(-16, 0, 0), thigh = [Vector3(4, 0, 3), Vector3(-2, 0, -5)], calf = Vector3(4, 0, 0), foot = Vector3(-36, 0, 0), fingers = Vector3(16, 0, 0)}, 0.35)
		mark("let_go"))
	beat(LAST + 0.95, func() -> void: mark("sheet"))
	beat(LAST + 1.1, func() -> void:
		var hand := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = Vector3(0.11, 0.085, 0.018)
		hand.mesh = box
		hand.material_override = HouseMaterial.plain(Color("#f4f1ea"))
		hand.layers = Stage.ABOVE
		add_child(hand)
		_cloth = hand
		mark("dab")
		var lie := at - _to * 0.75
		look(at.lerp(_stand, 0.15) + Vector3(0.1, 0.55, 0), 3.5, 1.1, 30.0, 46.0, [lie + Vector3(0, 0.06, 0), at - _to * 0.3 + Vector3(0, 0.06, 0), _stand + Vector3(0, 1.4, 0)]))
	beat(LAST + 1.35, func() -> void: cover(_cloth, "blood", 1.0, 0.2, {from = _cloth.global_position, reach = 0.09, along = true}))


## Which way their mouth looks.
func _mouth() -> Vector3:
	var s := view.truth.skeleton
	var i := s.find_bone("head")
	return ((s.global_transform * s.get_bone_global_pose(i) * s.get_bone_global_rest(i).affine_inverse()).basis * Vector3.BACK).normalized()


func _frame(dt: float) -> void:
	if not doll:
		return
	_had = move_toward(_had, _had_want, dt * 0.45)
	if _red:
		_red.set_shader_parameter("from", view.truth.global_transform.affine_inverse() * (joint("head") + _mouth() * 0.14 + Vector3(0, -0.03, 0)))
	if _pale:
		_pale.set_shader_parameter("amount", _had * 1.15)
		for c: Array in _covers:
			if c[1] == _pale:
				c[2] = _had * 1.15
				c[3] = c[2]
	# They bow over the hand, as one used to. Each time a little deeper, and up again to say how many.
	var bow := soft(1.75, 2.4) * (1.0 - soft(LAST + 0.1, LAST + 0.7))
	var u := fposmod(t - FIRST, EACH) / EACH if t > FIRST and t < LAST else 1.0
	var sip := 1.0 - smoothstep(0.35, 0.6, u) + smoothstep(0.85, 1.0, u) if t > FIRST - 0.2 and t < LAST else 0.0
	bends["hips"] = Vector3(36.0 * bow, 0, 0)
	bends["chest"] = Vector3(20.0 * bow + 4.0 * sip, 0, 0)
	bends["neck"] = Vector3(-4.0 * bow + 6.0 * sip, 0, 0)
	bends["head"] = Vector3(-10.0 * bow + 14.0 * sip + 5.0 * soft(LAST + 0.5, LAST + 1.0), 0, 0)
	var side := Vector3(cos(heading), 0, -sin(heading))
	var wrist := _wrist + Vector3(0, -0.10 * _had, 0)
	if t < LAST + 0.1:
		give("arm_r", wrist, Vector3(0.6, -0.8, 0), soft(1.6, 2.1))
		reach("arm_r", wrist + _to * 0.05 + side * 0.06 + Vector3(0, -0.07, 0), Vector3(0.9, -0.5, -0.2), soft(1.7, 2.2))
		reach("arm_l", wrist - _to * 0.10 - side * 0.06 + Vector3(0, -0.06, 0), Vector3(0.9, -0.5, -0.2), soft(1.7, 2.2))
	else:
		let_arm("arm_l")
		var k := soft(LAST + 0.7, LAST + 1.2)
		if k > 0.0:
			var mouth := joint("head") + Vector3(sin(from_heading), 0, cos(from_heading)) * 0.17 + Vector3(0, 0.03 + 0.012 * sin(t * 16.0), 0)
			reach("arm_r", mouth + side * 0.02 + Vector3(0, -0.07, 0), Vector3(1.0, -0.5, 0.1), k)
			if _cloth:
				_cloth.global_transform = Transform3D(Basis(Vector3.UP, from_heading), mouth)
		else:
			let_arm("arm_r")
	# What is left of them has no weight. It goes over like a sheet of paper.
	var f := span(LAST + 0.15, LAST + 1.0)
	f = f * f * (3.0 - 2.0 * f)
	var thin := lerpf(1.0, 0.80, _had)
	var sway := sin(f * PI * 3.0) * (1.0 - f) * f
	var lie := Basis(Vector3.UP, heading + sway * 0.5) * Basis(Vector3.RIGHT, -f * PI / 2.0 + sway * 0.25)
	body.global_transform = Transform3D(lie * Basis.from_scale(Vector3(thin, 1.0, lerpf(thin, 0.16, f))), at + Vector3(0, 0.035 * f - 0.05 * _had * (1.0 - f), 0) + _to * 0.25 * f)
