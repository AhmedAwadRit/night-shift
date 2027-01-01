class_name BodyLeg
extends RefCounted
# One leg, and the piece of floor its foot is on. The action says how the leg would like to be;
# once the foot is down it stays exactly where it was put, whatever the body above it does.

## Bones in the skeleton: thigh, shin, foot, toes (-1 if it has none)
var bones := PackedInt32Array()
var side := 1.0                  ## 1 the left leg, -1 the right
var thigh := 0.3
var shin := 0.3
var _off: Array[Vector3] = []
var _heel := Vector3()           # the two places a foot stands on, as seen from the ankle
var _toe := Vector3()

# The pose being shown, in the figure's own space. `ankle` and `touch` may be moved afterwards.
var trunk := Quaternion()        ## the hips
var hip := Vector3()
var ankle := Vector3()
var way_thigh := Vector3()       ## which way each bone runs
var way_shin := Vector3()
var bow := Vector3()             ## which way the knee sticks out
var turn_thigh := Quaternion()
var turn_shin := Quaternion()
var turn_foot := Quaternion()
var turn_toes := Quaternion()    ## from the foot
var touch := Vector3()           ## where the foot meets the floor
var on_toes := false             ## and which end of it does
var points := 0.0                ## which way it points, seen from the figure
var clear := 0.0                 ## in the air: not lower than this
var goal := Vector3()            ## where the ankle is to be

# On the floor, in the world.
var down := false
var held := false                ## the action has the foot on the floor
var torn := false                ## but the body has gone too far for it to stay there
var gone := false                ## picked up before the action says so: too short, and no toes to come up on
var at := Vector3()
var yaw := 0.0                   ## how the figure was turned when it came down, and how the foot pointed
var aim := 0.0
var fix := Vector3()             ## how far a foot in the air still is from where the action has it
var twist := 0.0
var going := -1.0                ## 0 to 1 during a small step on the spot
var from := Vector3()
var from_yaw := 0.0
var from_aim := 0.0
var lift := 0.0
var haste := 1.0                 ## a small step on the spot takes less time the further it has to go


## The legs of a skeleton, left and then right. Empty if it has none we know how to handle.
static func find(s: Skeleton3D) -> Array[BodyLeg]:
	var out: Array[BodyLeg] = []
	for set_: Array in [["thigh_%s", "calf_%s", "foot_%s", "ball_%s"], ["leg_%s_1", "leg_%s_2", "leg_%s_3", "leg_%s_4"]]:
		for k: String in ["l", "r"]:
			var l := BodyLeg.new()
			l.side = 1.0 if k == "l" else -1.0
			for n: String in set_:
				l.bones.append(s.find_bone(n % k))
			if l.bones[2] >= 0:
				l._measure(s)
				out.append(l)
		if out.size() == 2:
			return out
		out.clear()
	return out


func _measure(s: Skeleton3D) -> void:
	for i in 3:
		_off.append(s.get_bone_rest(bones[i]).origin)
	thigh = _off[1].length()
	shin = _off[2].length()
	var foot := s.get_bone_global_rest(bones[2])
	var a := foot.origin
	if bones[3] >= 0:
		var b := s.get_bone_global_rest(bones[3]).origin
		_heel = foot.affine_inverse() * Vector3(a.x, 0.0, a.z - 0.056)
		_toe = foot.affine_inverse() * Vector3(b.x, 0.0, b.z + 0.015)
	else:
		# No toes: the foot stands on the end of its last bone.
		var d := foot.basis.y.normalized()
		var end := a + d * minf(0.3, a.y / -d.y) if d.y < -0.2 else Vector3(a.x, 0.0, a.z)
		_heel = foot.affine_inverse() * Vector3(end.x, 0.0, end.z)
		_toe = _heel


## Take the leg out of a pose: the turns of all bones from index `i` on, where the hips are and
## how they are turned. `which` is where this leg's bones are in that table. `own` is how the hips
## are turned in the action alone: whoever leans takes the hips along, but not the feet.
func read(turns: Array[Quaternion], i: int, hips_at: Vector3, hips: Quaternion, own: Quaternion, which: PackedInt32Array) -> void:
	trunk = hips
	hip = hips_at + trunk * _off[0]
	turn_thigh = own * turns[i + which[0]]
	way_thigh = turn_thigh * _off[1]
	turn_shin = turn_thigh * turns[i + which[1]]
	way_shin = turn_shin * _off[2]
	var way := way_thigh + way_shin
	ankle = hips_at + own * _off[0] + way
	var u := way.normalized()
	bow = way_thigh - u * way_thigh.dot(u)
	turn_foot = turn_shin * turns[i + which[2]]
	if which[3] >= 0:
		turn_toes = turns[i + which[3]]
	var h := ankle + turn_foot * _heel
	var t := ankle + turn_foot * _toe
	# On whichever end is lower. While it is flat, stay with the one it was on.
	if absf(h.y - t.y) > 0.006:
		on_toes = t.y < h.y
	touch = t if on_toes else h
	if _heel != _toe:
		points = atan2(t.x - h.x, t.z - h.z)


## How far the foot on the floor is turned from where the pose would have it.
func off_by(heading: float) -> float:
	return wrapf(yaw + aim - points - heading, -PI, PI)


## The other end of the foot takes the weight: the same place on the floor, seen from there.
func roll(was_on_toes: bool) -> Vector3:
	if was_on_toes == on_toes:
		return Vector3.ZERO
	var d := turn_foot * (_toe - _heel)
	return d if on_toes else -d


## How much too far away a place for the ankle is from a hip that will have moved by `on`,
## measured straight down. A foot left behind can come up on its toes first, and in a walk it
## leaves the floor sooner than the whole body goes down for it.
func lack(to: Vector3, on: Vector3, walks: bool) -> float:
	var v := to - hip - on
	if v.z < 0.0:
		v += Vector3(0.0, 0.055, 0.045)
	var most := thigh + shin - 0.004
	var room := most * most - v.x * v.x - v.z * v.z
	return clampf(-v.y - sqrt(maxf(room, 0.0)), 0.0, 0.035 if walks and v.z < 0.0 else 0.14)


## A foot without toes cannot come up on them when it is left behind. Is it that far, for a body that
## will have moved by `on`?
func left_behind(to: Vector3, on: Vector3, back := false) -> bool:
	var v := to - hip - on
	var most := thigh + shin - 0.004
	return _heel == _toe and (v.z > 0.0 if back else v.z < 0.0) and -v.y - 0.02 > sqrt(maxf(most * most - v.x * v.x - v.z * v.z, 0.0))


## Bend the leg so that the ankle gets to a place, with the foot turned so. Returns how far the
## foot had to be pulled off its place because the leg is not long enough.
func bend(s: Skeleton3D, to: Vector3, foot: Quaternion, twisted: float) -> float:
	var v := to - hip
	var far := v.length()
	var most := thigh + shin - 0.002
	var toes := turn_toes
	if far > most and _heel != _toe:
		# Too far behind: come up on the toes, as anybody does.
		var tip := to + foot * _toe
		var ahead := foot * (_toe - _heel)
		ahead.y = 0.0
		var over := Vector3.UP.cross(ahead.normalized())
		var rise := 0.0
		for i in 2:
			var arm := (to - tip).rotated(over, rise)
			var w := tip + arm - hip
			var near := w.length()
			var gain := -(w / near).dot(over.cross(arm))
			if near <= most or gain < 0.02:
				break
			rise = clampf(rise + (near - most) / gain, 0.0, 0.7)
		if rise > 0.0:
			var q := Quaternion(over, rise)
			to = tip + q * (to - tip)
			toes = (q * foot).inverse() * foot * toes
			foot = q * foot
			v = to - hip
			far = v.length()
	var pulled := maxf(0.0, far - most)
	var u := v / far
	far = clampf(far, absf(thigh - shin) + 0.02, most)
	var end := hip + u * far
	var out := bow.rotated(Vector3.UP, twisted * 0.6)
	out = (out - u * out.dot(u)).normalized()
	var x := (thigh * thigh - shin * shin + far * far) / (2.0 * far)
	var k := hip + u * x + out * sqrt(maxf(0.0, thigh * thigh - x * x))
	var a := Quaternion(way_thigh / thigh, (k - hip).normalized()) * turn_thigh
	var b := Quaternion(way_shin / shin, (end - k).normalized()) * turn_shin
	s.set_bone_pose_rotation(bones[0], trunk.inverse() * a)
	s.set_bone_pose_rotation(bones[1], a.inverse() * b)
	s.set_bone_pose_rotation(bones[2], b.inverse() * foot)
	if bones[3] >= 0:
		s.set_bone_pose_rotation(bones[3], toes)
	return pulled
