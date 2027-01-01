extends Node3D
# An arm as long as it has to be: a chain of bones called a_0, a_1 … with a hand at the end of it, laid
# along any line. The manager's and the Lodger's are made this way (art/creatures/manager.py, lodger_arm.py).
#
#   var arm := Limb.new("manager")
#   arm.way = Limb.through([a, b, c])          the line, in the world
#   arm.out = 2.4                              how far along it the wrist is. Less than 0: not there yet
#   arm.toward = Vector3.DOWN                  where the palm looks, or nothing: down
#   arm.grip = 0.0                             0 open, 1 shut. arm.fingers(name, 0.5) for one alone
#   arm.lay()                                  every frame, after all that

const FINGERS := ["thumb", "index", "middle", "ring", "pinky"]
## Degrees of every joint, from the palm on, for an open and for a shut hand.
const OPEN := {"thumb": [-8, 0, 0], "index": [-16, 8, 6, 4], "middle": [-12, 8, 6, 4], "ring": [-14, 8, 6, 4], "pinky": [-18, 8, 6, 4]}
const SHUT := {"thumb": [34, 40, 44], "index": [44, 62, 56, 40], "middle": [48, 62, 56, 40], "ring": [50, 62, 56, 40], "pinky": [54, 60, 56, 40]}

var way := Curve3D.new()
var out := 0.0
var toward := Vector3.DOWN
var grip := 0.0
## How thick it all is against how it was made, and how long its links are.
var size := 1.0
## From where its line begins it is a whole arm. Behind that there is none: a door, a hole.
var begins := 0.0
var model: Node3D
var skeleton: Skeleton3D
var hand := Transform3D()          ## in the world: where the wrist is, Y along the hand, Z out of its back

var _links := PackedInt32Array()
var _link := 0.3
var _hand := -1
var _fingers := {}
var _own := {}
var _rest := {}


func _init(id: String, layers := Stage.ABOVE) -> void:
	name = id.to_pascal_case()
	model = Body.scene("res://assets/models/creatures/%s.glb" % id)
	add_child(model)
	for p in model.find_children("*", "AnimationPlayer", true, false):
		p.free()
	skeleton = model.find_children("*", "Skeleton3D", true, false)[0]
	var i := 0
	while skeleton.find_bone("a_%d" % i) >= 0:
		_links.append(skeleton.find_bone("a_%d" % i))
		i += 1
	_hand = skeleton.find_bone("hand")
	_link = skeleton.get_bone_rest(_links[1]).origin.length()
	for f: String in FINGERS:
		var all := []
		var k := 1
		while skeleton.find_bone("%s_%d" % [f, k]) >= 0:
			all.append(skeleton.find_bone("%s_%d" % [f, k]))
			k += 1
		_fingers[f] = all
		for b: int in all:
			_rest[b] = skeleton.get_bone_rest(b).basis.get_rotation_quaternion()
	Stage.show_only(self, layers, true)


## A smooth line through these places.
static func through(p: Array, round_ := 0.3) -> Curve3D:
	var c := Curve3D.new()
	c.bake_interval = 0.05
	for i in p.size():
		var a: Vector3 = p[maxi(0, i - 1)]
		var b: Vector3 = p[mini(p.size() - 1, i + 1)]
		var d := (b - a).normalized()
		var l: float = minf((p[i] as Vector3).distance_to(a) if i > 0 else INF, (p[i] as Vector3).distance_to(b) if i < p.size() - 1 else INF) * round_
		c.add_point(p[i], -d * l, d * l)
	return c


func long() -> float:
	return way.get_baked_length()


func fingers(which: String, shut: float) -> void:
	_own[which] = shut


func _at(s: float) -> Vector3:
	if s < 0.0:
		var a := way.sample_baked(0.0)
		return a + (a - way.sample_baked(0.1)).normalized() * -s
	var l := long()
	if s > l:
		var b := way.sample_baked(l)
		return b + (b - way.sample_baked(l - 0.1)).normalized() * (s - l)
	return way.sample_baked(s, true)


func lay() -> void:
	var world := skeleton.global_transform.affine_inverse()
	var n := _links.size()
	var step := _link * size
	var was := Transform3D()
	var up := Vector3.UP
	var back := -toward.normalized()
	for i in n + 1:
		var s := out - (n - i) * step
		var a := _at(s)
		var d := (_at(s + step) - a).normalized()
		# What is its upper side stays its upper side, and turns with the hand over the last stretch.
		var k := smoothstep(float(n) - 5.0, float(n), float(i))
		var z := up - d * up.dot(d)
		if z.length() < 0.05:
			z = Vector3.BACK - d * d.z
		up = z.normalized()
		var w := back - d * back.dot(d)
		if k > 0.0 and w.length() > 0.05:
			z = up.slerp(w.normalized(), k) if up.dot(w.normalized()) > -0.99 else w.normalized()
		z = z.normalized()
		var wide := size * clampf((s - begins) / step + 1.0, 0.02, 1.0)
		if s < begins:
			a = _at(maxf(s, begins - 0.02))
		var g := Transform3D(Basis(d.cross(z), d, z).scaled_local(Vector3(wide, wide, wide)), a)
		var own := (world * g)
		var bone := _links[i] if i < n else _hand
		var local := was.affine_inverse() * own if i > 0 else own
		skeleton.set_bone_pose_position(bone, local.origin)
		skeleton.set_bone_pose_rotation(bone, local.basis.get_rotation_quaternion())
		skeleton.set_bone_pose_scale(bone, local.basis.get_scale())
		was = own
		if i == n:
			hand = g
	for f: String in _fingers:
		var shut: float = _own.get(f, grip)
		var all: Array = _fingers[f]
		for j in all.size():
			var deg := lerpf(OPEN[f][j], SHUT[f][j], shut)
			var turn := Quaternion(Vector3.RIGHT, deg_to_rad(-deg))
			if f == "thumb" and j == 0:
				turn = Quaternion(Vector3.BACK, deg_to_rad(shut * -22.0)) * turn
			skeleton.set_bone_pose_rotation(all[j], _rest[all[j]] * turn)


## What the hand has hold of: the middle of what is between palm and fingers, in the world.
func held() -> Vector3:
	return hand.origin + hand.basis.y * 0.46 - hand.basis.z * 0.20


## Where the tip of a finger is.
func tip(which: String) -> Vector3:
	var all: Array = _fingers[which]
	var t := skeleton.global_transform * skeleton.get_bone_global_pose(all[-1])
	return t * Vector3(0, 0.1, 0)
