class_name BodyActions
extends RefCounted
# A set of actions as plain tables: for every frame, the turn of every bone. People share one
# set (assets/anim/human.glb); a creature's are in its own file. Body mixes its poses out of
# these itself, because it needs what an AnimationPlayer does not do: feet that stay where they
# were put, poses shown in steps, the upper half doing one thing while the legs do another.

const FPS := 30.0
const HUMAN := "res://assets/anim/human.glb"

## What to play when there is no such action. See docs/native/ANIMATION_LIBRARY.md
const INSTEAD := {
	pay = "give", give = "accept", accept = "idle", ask = "talk", talk = "wait", wait = "idle",
	reject = "upset", upset = "wait", pick = "take", take = "accept", take_low = "take", take_high = "take", put = "give",
	tap = "own", worry = "own", watch = "own", look_bus = "own", adjust = "own", own = "wait",
	browse = "idle", sit = "idle", look_down = "accept", bye = "accept", happy = "accept",
	alight = "walk", board = "walk", run = "walk", mop_walk = "walk", mop = "idle", idle_tired = "idle",
	hold_two = "hold", crate = "hold", inspect = "look_down", coin = "till", receipt = "till", fridge = "take_high",
	lift = "take_low", set_down = "put", tube = "take_high", salt = "put", yawn = "look_down", look_round = "look_down",
	startle = "upset", wave = "talk", apron = "look_down", clock_in = "take", clock_out = "put",
	label = "take", turn_over = "take", price = "look_down", sigh = "look_down", hail = "ask", bell = "give", knock = "give",
	look_bus_r = "look_bus", stand_light = "idle", stand_full = "idle", stand_small = "idle", stand_perch = "idle",
	stand_wide = "idle", stand_still = "idle", stand_kept = "idle", stand_beat = "idle",
	stock = "put", look_over = "look_down", knuckle = "knock", carved_low = "carved", shrug = "upset", huff = "upset", deflate = "upset",
	back = "own", pockets = "own", warm = "own", rock = "own", nails = "own", hitch = "own", neck = "own", coins = "own",
	cough = "own", sweep = "own", smooth = "own",
	hair = "own", belly = "own", bask = "own", ruffle = "own", side = "own", profile = "own", card = "own", tune = "own",
}


class Clip:
	var name := ""
	var seconds := 1.0
	var loop := false
	var frames := 1                         ## a loop leaves out the repeated last one
	var turns: Array[Quaternion] = []       ## frame after frame, bone after bone
	var hips := PackedVector3Array()        ## where the hips are, in the figure's space
	var high := 0.0                         ## how high they are on average
	var more := []                          ## [bone, true for scale, places]: whatever else moves
	var down: Array[PackedByteArray] = []   ## for each leg and frame: is this foot on the floor
	var high_feet: Array[PackedFloat32Array] = []   ## and how high it is
	var shape := PackedInt32Array()         ## a new number whenever the fingers have moved
	var marks := []                         ## [second, name]
	var info := {}                          ## stride, at, thing, tilt, layer, mop: as the artist wrote it
	var stride := 0.0
	var pace := 0.0                         ## how fast it walks by nature

	func frame(t: float) -> float:
		var x := t * FPS
		return fposmod(x, frames) if loop else clampf(x, 0.0, frames - 1.0)


var bones := PackedStringArray()
var rest: Array[Quaternion] = []
var count := 0
var hips := -1
var legs: Array[BodyLeg] = []
var root := Transform3D()                   ## what the hips hang from
var hips_at := Vector3()                    ## and where they are at rest, in the figure's space
var hung := PackedInt32Array()              ## for each bone, the bone it hangs from
var _digits := PackedInt32Array()
var _skel: Skeleton3D
var _player: AnimationPlayer
var _clips := {}
var _notes := {}

static var _made := {}


## The set called this. `open` gives the scene it is in, and is only asked the first time.
static func of(key: String, open: Callable) -> BodyActions:
	if not _made.has(key):
		var scene: Node = open.call()
		_made[key] = BodyActions.new(scene)
		scene.free()
	return _made[key]


func _init(scene: Node) -> void:
	for n in scene.find_children("*", "Skeleton3D", true, false):
		_skel = n
		break
	for n in scene.find_children("*", "AnimationPlayer", true, false):
		_player = n
		break
	for n in scene.find_children("*", "", true, false):
		if n.has_meta("extras") and n.get_meta("extras").has("actions"):
			_notes = JSON.parse_string(n.get_meta("extras").actions)
	if _skel == null:
		return
	count = _skel.get_bone_count()
	for b in count:
		bones.append(_skel.get_bone_name(b))
		rest.append(_skel.get_bone_rest(b).basis.get_rotation_quaternion())
		hung.append(_skel.get_bone_parent(b))
		if bones[b].get_slice("_", 0) in ["thumb", "index", "middle", "ring", "pinky"]:
			_digits.append(b)
	hips = first_bone(_skel, ["pelvis", "hips"])
	if hips >= 0:
		root = _skel.get_bone_global_rest(hung[hips]) if hung[hips] >= 0 else Transform3D()
		hips_at = _skel.get_bone_global_rest(hips).origin
		legs = BodyLeg.find(_skel)
	for n in names():
		_make(n)


static func first_bone(s: Skeleton3D, names: Array) -> int:
	for n: String in names:
		var i := s.find_bone(n)
		if i >= 0:
			return i
	return -1


func has(name: String) -> bool:
	return _clips.has(name)


## This action, or the nearest thing to it that there is. "" if there is nothing at all.
func nearest(name: String) -> String:
	var n := name
	for i in 8:
		if has(n):
			return n
		n = INSTEAD.get(n, "idle")
	return ""


func names() -> PackedStringArray:
	return _player.get_animation_list() if _player and is_instance_valid(_player) else PackedStringArray(_clips.keys())


func clip(name: String) -> Clip:
	return _clips.get(name)


func _make(name: String) -> void:
	var c := Clip.new()
	_clips[name] = c
	c.name = name
	var a := _player.get_animation(name)
	var note: Dictionary = _notes.get(name, {})
	c.info = note
	c.seconds = note.get("seconds", a.length)
	c.loop = note.get("loop", a.loop_mode != Animation.LOOP_NONE)
	c.frames = maxi(1, roundi(c.seconds * FPS) + (0 if c.loop else 1))
	c.stride = note.get("stride", 0.0)
	c.pace = c.stride / c.seconds
	for k: String in note.get("marks", {}):
		var at = note.marks[k]
		for s: float in (at if at is Array else [at]):
			c.marks.append([s, k])
	c.marks.sort()
	c.turns.resize(c.frames * count)
	c.hips.resize(c.frames)
	for f in c.frames:
		c.hips[f] = hips_at
		for b in count:
			c.turns[f * count + b] = rest[b]
	for i in a.get_track_count():
		var b := _skel.find_bone(a.track_get_path(i).get_concatenated_subnames())
		if b < 0:
			continue
		match a.track_get_type(i):
			Animation.TYPE_ROTATION_3D:
				for f in c.frames:
					c.turns[f * count + b] = a.rotation_track_interpolate(i, f / FPS)
			Animation.TYPE_POSITION_3D:
				if b == hips:
					for f in c.frames:
						c.hips[f] = root * a.position_track_interpolate(i, f / FPS)
				else:
					_other(c, b, false, a, i)
			Animation.TYPE_SCALE_3D:
				_other(c, b, true, a, i)
	for v in c.hips:
		c.high += v.y / c.frames
	_feet(c)
	_fists(c)


## Most of the time fingers do nothing. Say when, so that nobody has to look.
func _fists(c: Clip) -> void:
	var now := 0
	var last := 0
	for f in c.frames:
		for b in _digits:
			if c.turns[f * count + b].dot(c.turns[last * count + b]) < 0.9998:
				now += 1
				last = f
				break
		c.shape.append(now)


## Places and sizes of other bones, kept only if they do change.
func _other(c: Clip, b: int, size: bool, a: Animation, i: int) -> void:
	var out := PackedVector3Array()
	var still := Vector3.ONE if size else _skel.get_bone_rest(b).origin
	var moves := false
	for f in c.frames:
		var v: Vector3 = a.scale_track_interpolate(i, f / FPS) if size else a.position_track_interpolate(i, f / FPS)
		moves = moves or v.distance_squared_to(still) > 4e-6
		out.append(v)
	if moves:
		c.more.append([b, size, out])


## When each foot is on the floor, and how high it is. The artist says when for walks; otherwise it is seen.
func _feet(c: Clip) -> void:
	for i in legs.size():
		var l := legs[i]
		var on := PackedByteArray()
		var given: Array = c.info.get("down", {}).get("l" if l.side > 0 else "r", [])
		var high_ := PackedFloat32Array()
		for f in c.frames:
			var h := root.basis.get_rotation_quaternion() * c.turns[f * count + hips]
			l.read(c.turns, f * count, c.hips[f], h, h, l.bones)
			high_.append(l.touch.y)
		var least := INF
		for y in high_:
			least = minf(least, y)
		for f in c.frames:
			if given.is_empty():
				on.append(1 if high_[f] < maxf(least, 0.0) + 0.012 else 0)
			else:
				var s := fposmod(f / FPS - given[0], c.seconds)
				on.append(1 if s < fposmod(given[1] - given[0], c.seconds) else 0)
		c.down.append(on)
		c.high_feet.append(high_)
