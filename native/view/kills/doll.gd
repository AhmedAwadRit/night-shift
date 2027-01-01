extends RefCounted
# Somebody who no longer moves by themselves: poses for a person's bones, one melting into the next,
# and limbs that swing after whatever carries them. Takes the place of Body.advance() for good.
#
#   var doll := Doll.new(body)
#   doll.to("dread", 0.3)                     a pose by name (POSES), from whatever it was in
#   doll.more = {head = Vector3(0, 30, 0)}    degrees on top of it, set every frame
#   doll.tick(dt)
#
# A pose is {bone: degrees about its own axes}; what a turn about each axis does to a joint is in
# art/people/README.md: +X bends it, +Z lifts a left arm or leg sideways (right: -Z), +Y turns it
# inwards (right: -Y). A name with no side counts for both. "root" turns them as a whole.

const STEPS := 15.0
const POSES := {
	"hang": {upperarm = [Vector3(6, 0, -30), Vector3(4, 0, 32)], lowerarm = Vector3(14, 0, 0), head = Vector3(22, 6, 8), neck_01 = Vector3(16, 0, 4), spine_02 = Vector3(8, 0, 0), thigh = [Vector3(6, 0, 1), Vector3(-2, 0, -2)], calf = [Vector3(8, 0, 0), Vector3(14, 0, 0)], foot = Vector3(-34, 0, 0), fingers = Vector3(18, 0, 0)},
	"dread": {upperarm = [Vector3(52, 20, -6), Vector3(60, -20, 2)], lowerarm = [Vector3(96, 0, 0), Vector3(104, 0, 0)], hand = Vector3(-46, 0, 0), head = Vector3(-10, 0, 0), neck_01 = Vector3(-8, 0, 0), spine_01 = Vector3(-7, 0, 0), spine_02 = Vector3(-6, 0, 0), clavicle = Vector3(16, 0, 0), thigh = [Vector3(16, 0, 2), Vector3(-16, 0, -4)], calf = [Vector3(20, 0, 0), Vector3(22, 0, 0)], foot = [Vector3(-2, 0, 0), Vector3(-10, 0, 0)], fingers = Vector3(6, 0, 0)},
	"grip": {upperarm = [Vector3(38, 34, -22), Vector3(44, -34, 20)], lowerarm = [Vector3(74, 0, 0), Vector3(66, 0, 0)], hand = Vector3(10, 0, 0), head = Vector3(-34, 14, 0), neck_01 = Vector3(-20, 0, 0), spine_01 = Vector3(-8, 0, 0), spine_03 = Vector3(-12, 0, 0), thigh = [Vector3(24, 0, 4), Vector3(-8, 0, -6)], calf = [Vector3(46, 0, 0), Vector3(30, 0, 0)], foot = Vector3(-24, 0, 0), fingers = Vector3(52, 0, 0)},
	"reach": {upperarm = [Vector3(164, 10, 4), Vector3(150, -10, -6)], lowerarm = [Vector3(18, 0, 0), Vector3(34, 0, 0)], hand = Vector3(-26, 0, 0), head = Vector3(-46, 0, 0), neck_01 = Vector3(-24, 0, 0), spine_01 = Vector3(-10, 0, 0), spine_02 = Vector3(-10, 0, 0), spine_03 = Vector3(-8, 0, 0), thigh = Vector3(-6, 0, 0), calf = Vector3(10, 0, 0), foot = Vector3(-40, 0, 0), fingers = Vector3(30, 0, 0)},
	"down": {upperarm = [Vector3(172, 0, -34), Vector3(166, 0, 30)], lowerarm = [Vector3(10, 0, 0), Vector3(22, 0, 0)], hand = Vector3(14, 0, 0), head = Vector3(-16, 10, 10), neck_01 = Vector3(-10, 0, 0), thigh = Vector3(-2, 0, 0), calf = [Vector3(6, 0, 0), Vector3(10, 0, 0)], foot = Vector3(-40, 0, 0), fingers = Vector3(20, 0, 0)},
	"float": {upperarm = [Vector3(54, 0, 22), Vector3(40, 0, -30)], lowerarm = [Vector3(34, 0, 0), Vector3(26, 0, 0)], hand = Vector3(-18, 0, 0), head = Vector3(-16, 8, 4), neck_01 = Vector3(-8, 0, 0), spine_02 = Vector3(-6, 0, 0), thigh = [Vector3(26, 0, 4), Vector3(4, 0, -8)], calf = [Vector3(30, 0, 0), Vector3(22, 0, 0)], foot = Vector3(-30, 0, 0), fingers = Vector3(8, 0, 0)},
	"brace": {upperarm = [Vector3(34, 0, 26), Vector3(30, 0, -28)], lowerarm = [Vector3(18, 0, 0), Vector3(24, 0, 0)], hand = Vector3(-62, 0, 0), head = Vector3(-26, 0, 0), neck_01 = Vector3(-16, 0, 0), spine_01 = Vector3(10, 0, 0), spine_02 = Vector3(8, 0, 0), clavicle = Vector3(0, 0, 0), thigh = Vector3.ZERO, calf = Vector3.ZERO, fingers = Vector3(4, 0, 0)},
	"stiff": {upperarm = [Vector3(4, 10, -34), Vector3(4, -10, 34)], lowerarm = Vector3(6, 0, 0), thigh = Vector3.ZERO, calf = Vector3(2, 0, 0)},
	"plinth": {upperarm = [Vector3(30, 18, -26), Vector3(128, -30, -8)], lowerarm = [Vector3(62, 0, 0), Vector3(70, 0, 0)], hand = Vector3(-14, 0, 0), spine_01 = Vector3(0, 0, 4), spine_03 = Vector3(-4, 0, -4), thigh = [Vector3(6, 6, 3), Vector3(-10, 0, -4)], calf = [Vector3(4, 0, 0), Vector3(22, 0, 0)], foot = [Vector3(0, 0, 0), Vector3(-10, 0, 0)], fingers = Vector3(20, 0, 0)},
}
const FINGERS := ["thumb_02", "index_01", "index_02", "middle_01", "middle_02", "ring_01", "ring_02", "pinky_01", "pinky_02"]

var body: Body
## On top of the pose, this frame: {bone: degrees}. Names as in a pose.
var more := {}
## Seconds the last pose takes to come, and how far it is.
var _secs := 0.3
var _k := 1.0
var _from: Array[Quaternion] = []
var _want: Array[Quaternion] = []
var _rest: Array[Quaternion] = []
var _names := PackedStringArray()
var _hips := Vector3()
var _pelvis := -1
var _since := 1.0


func _init(b: Body) -> void:
	body = b
	var s := b.skeleton
	for i in s.get_bone_count():
		_names.append(s.get_bone_name(i))
		_rest.append(s.get_bone_rest(i).basis.get_rotation_quaternion())
		_from.append(s.get_bone_pose_rotation(i))
	_want = _from.duplicate()
	_pelvis = s.find_bone("pelvis")
	_hips = s.get_bone_pose_position(_pelvis)


static func _turn(e: Vector3) -> Quaternion:
	return Basis.from_euler(e * PI / 180.0, EULER_ORDER_ZYX).get_rotation_quaternion()


## What a pose says about this bone.
static func _of(pose: Dictionary, bone: String) -> Variant:
	if pose.has(bone):
		var v: Variant = pose[bone]
		return v
	var side := bone.right(2)
	if side == "_l" or side == "_r":
		var plain := bone.trim_suffix(side)
		if plain in FINGERS and pose.has("fingers"):
			return pose.fingers
		if pose.has(plain):
			var v: Variant = pose[plain]
			return v[0 if side == "_l" else 1] if v is Array else v
	return null


## A pose out of POSES, or one of your own.
func to(what: Variant, secs := 0.3) -> void:
	var p: Dictionary = POSES[what] if what is String else what
	var s := body.skeleton
	for i in _names.size():
		_from[i] = s.get_bone_pose_rotation(i)
		var e: Variant = _of(p, _names[i])
		_want[i] = _rest[i] * (_turn(e) if e != null else Quaternion())
	_secs = maxf(0.01, secs)
	_k = 0.0
	_since = 1.0


func face(eyes: String, mouth: String) -> void:
	body._cell("eyes", eyes)
	body._cell("mouth", mouth)


func tick(dt: float) -> void:
	_k = minf(1.0, _k + dt / _secs)
	_since += dt
	if _since < 1.0 / STEPS:
		return
	_since = fmod(_since, 1.0 / STEPS) if _since < 0.5 else 0.0
	var k := _k * _k * (3.0 - 2.0 * _k)
	var s := body.skeleton
	for i in _names.size():
		var q := _from[i].slerp(_want[i], k)
		if more:
			var e: Variant = _of(more, _names[i])
			if e != null:
				q = q * _turn(e)
		s.set_bone_pose_rotation(i, q)
	s.set_bone_pose_position(_pelvis, s.get_bone_pose_position(_pelvis).lerp(s.get_bone_rest(_pelvis).origin, k))


## Where a bone is now, in the world.
func at(bone: String) -> Vector3:
	var i := body.skeleton.find_bone(bone)
	return body.skeleton.global_transform * body.skeleton.get_bone_global_pose(i).origin if i >= 0 else body.global_position
