extends KillScene
# It does not move while anybody can see it. Nobody can see it while the lamps blink.

const Props := preload("res://view/kills/props.gd")
const HIGH := 0.38                      ## of the plinth

var _stand := Vector3()
var _start := Vector3()
var _turn := 0.0
var _shaking := false
var _dark := 0.16
var _marble: ShaderMaterial
var _last := 99.0
var _broke := 99.0
var _turned := 0.0


func _begin() -> void:
	from_heading = face_to(from, at)
	heading = face_to(at, from)
	hold = false
	_start = from
	_stand = perch(0.56)
	body.look(from + Vector3(0, 1.6, 0), 9.0)
	look((at + from) * 0.5 + Vector3(0.1, 0.95, 0), 3.4, 0.8, 28.0, 31.0)
	# What happens in which blink, and when.
	var blinks := [[0.6, _here], [1.45, _nearer], [2.25, _above], [3.0, _nowhere], [3.95, _behind], [4.5, _neck_], [5.05, _crack], [6.35, _up]]
	if calm:
		# Without quick changes: fewer of them, and each one goes down and comes up like a breath.
		_dark = 0.55
		blinks = [[0.5, _here], [1.7, _nearer], [2.9, _above], [4.3, _neck_], [5.6, _crack], [7.0, _up]]
	var last: Array = blinks[-1]
	secs = last[0] + 2.7
	_last = last[0] + _dark
	_broke = blinks[-2][0] + _dark
	for i in blinks.size():
		var when: float = blinks[i][0]
		beat(when, func() -> void:
			lamp(-1, 0.0, 60.0)
			if _key_want > 0.0:
				key(at, 0.0)
			mark("blink"))
		beat(when + _dark, blinks[i][1])
		beat(when + _dark + (0.3 if calm else 0.04), func() -> void:
			lamp(-1, 1.0 if i < 2 else 0.72, 60.0)
			if i > 1:
				key(at, 1.2, "#e8f0ff", 32.0))


# What has happened while it was dark, one after the other.

## The coat lies on the floor already.
func _here() -> void:
	unmask(0.4)
	hold = true
	body.mood("worried")


func _nearer() -> void:
	mark("scrape")
	_by(0.34, 0.0)
	bends = {head = Vector3(6, 0, 0), chest = Vector3(4, 0, 0)}
	reach("arm_l", from + _to() * 0.45 + _side() * 0.18 + Vector3(0, 1.15, 0), Vector3(1, 0.1, 0))
	limp("dread", 0.5)


func _above() -> void:
	mark("scrape")
	_stand = perch(0.72)
	_by(1.0, 1.0)
	var h := _stand.y
	bends = {hips = Vector3(4 + 7 * h, 0, 0), chest = Vector3(6 + 12 * h, 0, 0), head = Vector3(8 + 16 * h, 0, 0)}
	for q: Array in [["arm_l", 1.0], ["arm_r", -1.0]]:
		reach(q[0], from + Vector3(0, h + 1.0, 0) + _to() * 0.42 + _side() * q[1] * 0.3, Vector3(1.0, 0.25, 0.1))
	doll.face("wide", "o")
	look(at.lerp(_stand, 0.35) + Vector3(0.1, 1.0 + h * 0.45, 0), 2.9 + 0.5 * h, 0.7, 30.0, 27.0)


## Nowhere. They look round for it.
func _nowhere() -> void:
	view.visible = false
	_turn = t
	look(at + Vector3(0.1, 1.05, 0), 2.8, 0.8, 30.0, 26.0)


func _behind() -> void:
	mark("scrape")
	_at_their_back(0.20, 0.13)


func _neck_() -> void:
	mark("neck")
	_at_their_back(0.0, 0.0)
	doll.to("brace", 0.25)
	doll.face("wide", "shut")
	_shaking = true
	look(at + Vector3(0.05, 1.15, 0), 2.5, 0.9, 30.0, 24.0)


func _crack() -> void:
	mark("crack")
	knock(0.3)
	_shaking = false
	_turned = 1.0
	_at_their_back(0.0, 0.0)
	doll.to("hang", 0.01)
	doll.face("half", "o")
	blood.spurt(_neck(), Vector3(0.2, 1.0, 0.3), 40, 1.8, 0.8)
	cover(body, "blood", 1.1, 0.2, {from = _neck() + Vector3(0, -0.04, 0), reach = 0.7})


func _at_their_back(off: float, wide: float) -> void:
	view.visible = true
	_stand = beside(0.50)
	from = _stand
	view.lift.y = 0.0
	from_heading = face_to(from, at)
	heading = from_heading
	bends = {hips = Vector3(5, 0, 0), chest = Vector3(6, 0, 0), head = Vector3(14, 0, -10)}
	_hands(off, wide)


func _to() -> Vector3:
	return Vector3(sin(from_heading), 0, cos(from_heading))


func _side() -> Vector3:
	return Vector3(cos(from_heading), 0, -sin(from_heading))


func _neck() -> Vector3:
	return at + Vector3(0, 1.43, 0)


func _by(k: float, up: float) -> void:
	from = Vector3(lerpf(_start.x, _stand.x, k), 0, lerpf(_start.z, _stand.z, k))
	view.lift.y = _stand.y * up
	from_heading = face_to(from, at)


## Both hands so far from their neck, and so far apart.
func _hands(off: float, wide: float) -> void:
	for q: Array in [["arm_l", 1.0], ["arm_r", -1.0]]:
		reach(q[0], _neck() - _to() * (off - 0.03) + _side() * q[1] * (0.125 + wide) + Vector3(0, -0.01, 0), Vector3(0.8, -0.9, -0.3))


## Something for the hall.
func _up() -> void:
	mark("plinth")
	var p := Props.part("plinth", Stage.BOTH, false)
	p.position = at
	for m: MeshInstance3D in p.get_children():
		m.position = Vector3(-2, 0, 0)
	add_child(p)
	let_arm("arm_l")
	let_arm("arm_r")
	bends = {}
	from = _start
	view.lift = Vector3()
	from_heading = face_to(from, at)
	heading = lerp_angle(from_heading + PI, atan2(0.47, 0.88), 0.3)
	# It has put itself back where it was, as it was made, and looks up at its work.
	bends = {hips = Vector3(), chest = Vector3(), head = Vector3(-14, 0, 8)}
	for b: String in ["arm_l_1", "arm_l_2", "arm_l_3", "arm_r_1", "arm_r_2", "arm_r_3"]:
		bends[b] = Vector3()
	p.rotation.y = heading
	doll.to("plinth", 0.01)
	doll.face("wide", "shut")
	for g: Node in body.model.find_children("*", "GeometryInstance3D", true, false):
		(g as GeometryInstance3D).material_overlay = null
	_covers.clear()
	_marble = cover(body, "marble", 1.0, 0.01, {from = at + Vector3(0, HIGH + 1.43, 0), reach = 1.5, colour = Color("#eee8da"), second = Color("#a8a396")})
	blood.pool(Vector2(at.x, at.z), 0.62, 2.0, 0.9, 0.3)
	blood.drip(at + Vector3(sin(heading) * 0.35, HIGH, cos(heading) * 0.35), 0.16)
	look(at + Vector3(0.05, 1.05, 0), 2.9, 0.8, 24.0, 26.0, [at + Vector3(0, 0.3, 0), at + Vector3(0, 1.3, 0), at + Vector3(0, 2.0, 0)])


func _frame(_dt: float) -> void:
	if not doll:
		return
	if _turn > 0.0 and t < _turn + 1.0:
		heading = lerp_angle(face_to(at, _start), face_to(beside(0.5), at), smoothstep(0.15, 0.75, t - _turn))
		doll.more = {head = Vector3(0, 22.0 * sin((t - _turn) * 6.0), 0)}
	elif _shaking:
		doll.more = {calf = Vector3(8 * sin(t * 22.0), 0, 0), head = Vector3(3 * sin(t * 25.0), 0, 0)}
	elif _turned > 0.0:
		# The head the wrong way round. That is all it takes.
		doll.more = {neck_01 = Vector3(0, 78, 0), head = Vector3(6, 92, 0)}
	var up := HIGH if t >= _last else 0.0
	var sag := -0.06 * soft(_broke, _broke + 0.5) if t < _last else 0.0
	body.global_transform = Transform3D(Basis(Vector3.UP, heading), at + Vector3(0, up + sag, 0))
	if _marble:
		_marble.set_shader_parameter("red", soft(_last + 0.1, _last + 2.2))
