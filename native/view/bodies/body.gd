class_name Body
extends Node3D
# Anybody in the game, person or creature. The only way they are shown and moved.
#
#   var clerk := Body.make("clerk")            people/<id>.glb
#   var moth := Body.make("moth", true)        what the floor shows: creatures/<id>.glb
#   stage.world.add_child(clerk)
#
# EVERY FRAME, FROM THE RULES
#   clerk.position = Vector3(x, 0, z)          smooth. A foot on the floor stays where it is
#   clerk.turn_to(heading)                     the head goes first, the feet follow in small steps
#   clerk.move(speed)                          units a second, 0 to stand: walk or run, at the right pace
#   clerk.lead(heading, speed, floor)          before those two, for one frame: this way and this fast
#                                              instead, over steps. For the bus, see bus_step.gd
#
# WHAT THEY ARE DOING
#   clerk.loop("mop")                          until told otherwise. Standing it is this, moving it is
#                                              the walk that goes with it (mop_walk). "idle" is the usual
#   clerk.act("take", place) -> seconds        once, then back. Over the walk if they are walking.
#                                              `place`, if there is one, is where the thing stands: they
#                                              reach for that very spot, and bend for a low shelf
#   clerk.stay("knuckle", 0.3)               the same, but it waits at that second, until go_on()
#   clerk.layer("crate")                       the upper body does this over whatever the legs do:
#                                              hold, hold_two, crate, basket. "" for nothing
#   clerk.mark.connect(func(name): ...)        step_l, step_r, touch, release, held, beep, drawer...
#                                              and `shuffle`, a foot moved while turning on the spot
#   clerk.foot("l") -> Transform3D             where that foot is on the floor, in the world
#   clerk.slip(true)                           no grip under the soles, until it is false again
#   clerk.begin(number)                        their own start, pace and order. Without it, by their name
#   clerk.whim("glance")                       one small thing: glance, lamp, nod, shiver, shift, or an action
#
# THINGS IN THE HANDS
#   clerk.hold(node)                           one is carried on both palms, two on one each, a third
#                                              between them; arms and all, by itself. Goods stand on
#                                              their base and face away from them. Call it at `touch`:
#                                              it goes along from where it is
#   clerk.hold(node, "crate")                  also "basket", "mop", or "l" and "r" for one hand
#   clerk.act("give", place, node)             which of them, if there are several. Or else the last
#   var node := clerk.release(world)           lets go of the last, where it is, or of release(world, node)
#   clerk.mop_head() -> Vector3                where the mop meets the floor, for the wet trail
#
# THE FACE
#   clerk.mood("worried")                      neutral, happy, upset, worried: face and bearing
#   clerk.face("cross", "o")                   cells by name (see EYES and MOUTHS). "" is back to the mood
#   clerk.say(2.0)                             the mouth moves for that long
#   clerk.look(place or node)                  eyes, head, neck, chest, as far as a person can; then
#                                              drifts away. look(null) is at once
#
# They blink, breathe, shift from foot to foot and glance about by themselves. How each one does
# all this is in manner.gd. When there is no such action, the nearest there is gets played.
#
# FOR EVERYBODY
#   Body.steps = 15.0                          poses shown each second. 0 is every frame
#   Body.get_ready()                           read the people's actions now, not at the first person

signal mark(name: String)

const EYES := ["open", "half", "shut", "wide", "left", "right", "up", "down", "sad", "cross", "happy", "tired"]
const MOUTHS := ["shut", "small_smile", "smile", "frown", "talk_a", "talk_b", "o", "wobble"]
const EYES_ACROSS := 4
const MOUTHS_ACROSS := 4

static var steps := 15.0
## Read models straight from disk, not as they were last brought into the project. For looking.
static var from_disk := false

const SLOW := 0.12                ## under this they are standing
const TURN := [8.0, 16.0]         ## how fast they come round, standing and moving
## Where a thing is in the hands: to the left, up and ahead of the grips, and how much it is the
## right one's (0.5 both). Then the same for while the right hand is doing something else.
const HANDS := {
	"": [[0.0, 0.0, 0.02, 0.5], [-0.052, 0.0, 0.02, 0.0]],
	"l": [[0.0, 0.0, 0.02, 0.0], [0.0, 0.0, 0.02, 0.0]],
	"r": [[0.0, 0.0, 0.02, 1.0], [0.0, 0.0, 0.02, 1.0]],
	"m": [[0.0, 0.03, 0.11, 0.5], [-0.165, 0.03, 0.11, 0.0]],
	"crate": [[0.0, -0.21, 0.0, 0.5], [-0.248, -0.21, 0.0, 0.0]],
	"basket": [[0.0, -0.36, 0.0, 0.0], [0.0, -0.36, 0.0, 0.0]],
}
const TWIST := 0.62               ## a leg turns this far over its foot; after that the foot turns too, where it is
const UNDER := 0.84               ## of several things, all but the one that goes next are shown this big
const DROOP := 0.62               ## how far forward somebody hangs who has run down
const HELD := 0.93                ## while a pose is held the body goes on, which stretches a step. So: shorter ones

var id := ""
var truth := false
var model: Node3D
var skeleton: Skeleton3D
var actions: BodyActions
var manner := {}
## Do small things for no reason by themselves. Guests are told which, and when: see habits.gd
var whims := true
## How much life there is in them. At 0 they stand as they stood, bent forward, arms hanging: clockwork that has run down.
var power := 1.0
## They go this way with their back first.
var back := false
## How big this one is against the plain body.
var size := 1.0
var _k := 1.0                           # how much of that is in the bones
var _box := Transform3D()               # from the skeleton to us; the rest of it is in here
var _zoom := 1.0

var _map := PackedInt32Array()          # for each bone of the actions, the bone of the model
var _n := 0
var _q: Array[Quaternion] = []          # the pose, before manner, looking and leaning are added
var _from: Array[Quaternion] = []       # the pose before the last change
var _hip := Vector3()
var _from_hip := Vector3()
var _fade := 1.0
var _fade_by := 0.34
var _root := Quaternion()
var _root_inv := Transform3D()
var _legs: Array[BodyLeg] = []
var _leg_bones: Array[PackedInt32Array] = []
var _trunk := PackedInt32Array()        # from the hips up to the head
var _all := PackedInt32Array()          # all but the fingers
var _plain := PackedInt32Array()        # those of them that nothing is added to
var _fingers := PackedInt32Array()
var _grip: BodyActions.Clip             # whose fingers these are now
var _grip_shape := -1
var _share: Array[PackedFloat32Array] = []   # how much of each kind of turn each bone of the back has
var _above := PackedInt32Array()        # everything over the hips
var _above_bare := PackedInt32Array()   # the same without arms
var _bare := PackedInt32Array()         # everything without arms
var _collar := PackedInt32Array()       # collarbones, left and right
var _arm := {}                          # side -> [upper arm, forearm, hand, grip] in the model
var _more := {}

var _stand := "idle"
var _stood := ""
var _band := -1                         # standing, walking, running
var _run_at := INF                      # faster than this is running
var _base: BodyActions.Clip
var _base_t := 0.0
var _rate := 1.0
var _long := 1.0
var _over: BodyActions.Clip
var _over_t := 0.0
var _over_name := ""
var _auto_layer := false
var _act: BodyActions.Clip
var _act_t := 0.0
var _act_place = null
var _going := false

var _time := 0.0
var _step := -1
var _since := 0.0
var _beat := 0.0
var _speed := 0.0
var _led := false
var _floor := Callable()
var _goal := 0.0
var _spin := 0.0
var _bend := 0.0                        # how much shorter the steps are for turning, just now
var _was := Vector3.INF
var _was_turn := 0.0
var _v := Vector3()
var _v_step := Vector3()
var _sunk := 0.0
var _lean := Vector2()                  # forward, and to the side
var _lean_v := Vector2()
var _rng := RandomNumberGenerator.new()

var _look = null
var _look_left := 0.0
var _gaze := Vector2()                  # extra turn of the head, sideways and down
var _mood := "neutral"
var _eyes := ""
var _mouth := ""
var _blink := 2.0
var _shut := 0
var _saying := 0.0
var _said := 0
var _faces := {}
var _shown := {}
var _fidget := 4.0
var _idle := 0.0                        # how long nothing at all has been asked of them
var _weary := false
var _nod := 0
var _bearing := Vector3()               # chest, head and shoulders as the mood has them
var _jerk := Vector3()                  # a head that turns in jumps: sideways, down, tipped
var _jerk_left := 0.0
var _shiver := 0
var _slip := 0.0
var _slipping := false
var _stay := -1.0                       # the second a one-off waits at
var _at_once := false
var _out := 0.0                         # how far an arm of stone is held out
var _arms := PackedInt32Array()         # collarbones, arms and hands of the actions
var _left := PackedInt32Array()         # the left ones

var _held := []
var _busy_with: Node3D                  # the thing this act is about; anything else stays in the left hand
var _head_at := Vector3()
## What the head of the mop has to stay inside of, in the shop's own measures. Nothing: it goes where the hands put it.
var walls := Rect2()

var _pointer := PackedInt32Array()      # the three joints of the finger that counts

static var _scenes := {}
static var _rolled := {}


# ------------------------------------------------------------------ making one

static func make(id_: String, truth_ := false) -> Body:
	var b := Body.new()
	b.id = id_
	b.truth = truth_
	b.name = id_.to_pascal_case() + ("Below" if truth_ else "")
	var places := ["people/" + id_, "stand_in/people/" + id_, "people/base"]
	if truth_:
		places = ["creatures/" + id_, "stand_in/creatures/" + id_] + places
	var found := ""
	for p: String in places:
		if there("res://assets/models/%s.glb" % p):
			found = "res://assets/models/%s.glb" % p
			break
	b._build(found)
	return b


static func get_ready() -> void:
	BodyActions.of("human", scene.bind(BodyActions.HUMAN))


static func there(path: String) -> bool:
	return ResourceLoader.exists(path) or FileAccess.file_exists(path)


## A model, dressed for the house. Files that are not in the project yet are read as they are.
static func scene(path: String) -> Node3D:
	if not from_disk and ResourceLoader.exists(path):
		if not _scenes.has(path):
			_scenes[path] = load(path)
		return _scenes[path].instantiate()
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	st.handle_binary_image_mode = GLTFState.HANDLE_BINARY_IMAGE_MODE_EMBED_AS_UNCOMPRESSED
	if doc.append_from_file(ProjectSettings.globalize_path(path), st) != OK:
		push_error("body: cannot read %s" % path)
		return Node3D.new()
	var n: Node3D = doc.generate_scene(st, 30.0)
	HouseMaterial.dress_all(n)
	return n


func _build(path: String) -> void:
	manner = BodyManner.of(id) if not truth else BodyManner.PLAIN.duplicate()
	begin(hash(id))
	model = scene(path)
	add_child(model)
	for n in model.find_children("*", "Skeleton3D", true, false):
		skeleton = n
		break
	for n in model.find_children("*", "AnimationPlayer", true, false):
		n.free()
	if skeleton == null:
		# A stand-in with nothing to bend. It is rocked as a whole until the real one comes.
		actions = BodyActions.of("human", scene.bind(BodyActions.HUMAN))
	else:
		var own := truth and skeleton.find_bone("spine_01") < 0
		actions = BodyActions.of(path if own else "human", scene.bind(path if own else BodyActions.HUMAN))
		_join()
		_find_faces()
	loop("idle")


## Their own start, pace and order, out of this number. Two who look the same do nothing together.
func begin(number: int) -> void:
	_rng.seed = number
	_beat = _rng.randf()
	_blink = _rng.randf_range(0.5, 4.0)
	_fidget = manner.fidget * _rng.randf_range(0.3, 1.0)
	var own := BodyManner.of(id) if not truth else BodyManner.PLAIN
	manner.tempo = own.tempo * _rng.randf_range(0.93, 1.07)
	manner.stride = own.stride * _rng.randf_range(0.95, 1.04)
	if _base:
		_base_t = _rng.randf() * _base.seconds


## Match the bones of the actions with the bones of the model, and find our way about them.
func _join() -> void:
	_n = actions.count
	var hips := actions.hips
	var n3: Node3D = skeleton
	while n3 != self:
		_box = n3.transform * _box
		n3 = n3.get_parent()
	_zoom = _box.basis.get_scale().y
	_k = skeleton.get_bone_global_rest(skeleton.find_bone(actions.bones[hips])).origin.y / actions.hips_at.y
	size = _k * _zoom
	_hip = actions.hips_at
	if actions.has("walk") and actions.has("run"):
		_run_at = actions.clip("walk").pace * size * 1.62
	var up := skeleton.get_bone_parent(skeleton.find_bone(actions.bones[hips]))
	var root := skeleton.get_bone_global_rest(up) if up >= 0 else Transform3D()
	_root = root.basis.get_rotation_quaternion()
	_root_inv = root.affine_inverse()
	var arm := {}
	for b in _n:
		_map.append(skeleton.find_bone(actions.bones[b]))
		_q.append(actions.rest[b])
		var n := actions.bones[b]
		var over := actions.hung[b]
		arm[b] = arm.get(over, false) or n.begins_with("clavicle") or n.begins_with("arm_") or n.begins_with("mid_")
		if _map[b] < 0:
			continue
		if arm[b] and n.get_slice("_", 0) in ["thumb", "index", "middle", "ring", "pinky"]:
			_fingers.append(b)
			continue
		_all.append(b)
		var x := b
		while x >= 0 and x != hips:
			x = actions.hung[x]
		var leg := n.begins_with("thigh") or n.begins_with("calf") or n.begins_with("foot") or n.begins_with("ball") or n.begins_with("leg_")
		if x == hips and b != hips and not leg:
			_above.append(b)
			if arm[b]:
				_arms.append(b)
				if n.ends_with("_l"):
					_left.append(b)
			else:
				_above_bare.append(b)
		if not arm[b]:
			_bare.append(b)
	var h := actions.bones.find("head")
	while h >= 0 and h != hips:
		_trunk.insert(0, h)
		h = actions.hung[h]
	for i in _trunk.size():
		var n := _trunk.size()
		var chest := minf(1.0, (i + 1.0) / maxf(1.0, n - 2.0))
		if i == n - 1:
			_share.append(PackedFloat32Array([0.25, 1.0, 1.0, 0.25]))         # head
		elif i == n - 2:
			_share.append(PackedFloat32Array([0.7, 0.5, 0.55, 0.8]))          # neck
		else:
			_share.append(PackedFloat32Array([chest, 0.0, 0.28 * chest, chest]))
	for s in ["l", "r"]:
		var c := actions.bones.find("clavicle_" + s)
		if c >= 0:
			_collar.append(c)
			_collar.append(actions.bones.find("upperarm_" + s))
			_arm[s] = PackedInt32Array(["upperarm_", "lowerarm_", "hand_", "grip_"].map(func(x): return skeleton.find_bone(x + s)))
	_legs = BodyLeg.find(skeleton)
	for l in _legs:
		var which := PackedInt32Array()
		for b in l.bones:
			which.append(actions.bones.find(skeleton.get_bone_name(b)) if b >= 0 else -1)
		_leg_bones.append(which)
	for b in _all:
		if b != hips and not b in _trunk and not _leg_bones.any(func(w): return b in w):
			_plain.append(b)


# ------------------------------------------------------------------ what they are doing

func loop(name_: String) -> void:
	_stand = name_
	_choose()


func move(speed: float) -> void:
	if not _led:
		_speed = maxf(0.0, speed)


## Drawn on another way than the rules have them: until advance() they face and walk like this,
## whatever turn_to() and move() say. `floor_` takes how far down z a foot is and gives how high the
## floor is there, both in the body's own measure.
func lead(heading: float, speed: float, floor_: Callable) -> void:
	_led = false
	turn_to(heading)
	move(speed)
	_led = true
	_floor = floor_


func turn_to(heading: float, now := false) -> void:
	if _led and not now:
		return
	_goal = wrapf(heading, -PI, PI)
	if now:
		rotation.y = _goal
		_spin = 0.0
		_was = Vector3.INF


func act(name_: String, place = null, thing: Node3D = null) -> float:
	var n := name_
	var low := 0.0
	if place is Vector3:
		low = (place.y - position.y) / size
		if n in ["take", "pick"] and actions.has("take_low") and low < 0.45:
			n = "take_low"
		elif n in ["take", "pick"] and actions.has("take_high") and low > 1.08:
			n = "take_high"
	n = actions.nearest(n)
	if n == "":
		return 0.0
	_change()
	_act = actions.clip(n)
	_act_t = 0.0
	_stay = -1.0
	_act_place = place
	_busy_with = null
	if thing:
		for h in _held:
			if h.node == thing:
				_held.erase(h)
				_held.append(h)
				_arrange()
				break
	if _act.info.has("thing") and not _act.info.marks.has("touch"):
		# A box moves only with what is made for its two handles. Anything else is done with the free hand.
		for h in _held:
			if h.want == ("crate" if _act.info.get("both", false) else ""):
				_busy_with = h.node
	return _act.seconds / manner.tempo          # one round of it, if a loop has to stand in


## Leave off whatever is being done once.
func stop() -> void:
	if _act:
		_change()
		_act = null
		_act_place = null
		_busy_with = null


## Once, but no further than this second of it until told otherwise: a hand held ready, a knuckle on
## the counter. `now`: there at once, in a pose of its own, because it is being heard.
func stay(name_: String, second: float, place = null, now := false) -> void:
	if _act == null or _act.name != actions.nearest(name_):
		act(name_, place)
	if _act == null:
		return
	_stay = second
	if now or _act_t > second:
		_act_t = second
	_at_once = _at_once or now


## And on with it, from this second.
func go_on(second := 0.0) -> void:
	if _stay >= 0.0:
		_stay = -1.0
		_act_t = maxf(_act_t, second)


func slip(on: bool) -> void:
	_slipping = on


func foot(side: String) -> Transform3D:
	for l in _legs:
		if (l.side > 0.0) == (side == "l"):
			var t := Transform3D(Basis(Vector3.UP, l.yaw), l.at) if l.down else Transform3D(Basis(Vector3.UP, rotation.y), position + Basis(Vector3.UP, rotation.y) * Vector3(l.touch.x, 0.0, l.touch.z) * _zoom + l.fix)
			return get_parent_node_3d().global_transform * t if is_inside_tree() and get_parent_node_3d() else t
	return global_transform if is_inside_tree() else transform


## True while a one-off is still going.
func busy() -> bool:
	return _act != null


func layer(name_: String) -> void:
	_auto_layer = false
	_set_layer(name_)


func _set_layer(name_: String) -> void:
	if name_ == _over_name:
		return
	_change()
	_over_name = name_
	_over = actions.clip(actions.nearest(name_)) if name_ != "" and actions.nearest(name_) != "" else null
	if _over and not _over.info.get("layer", false):
		_over = null
	_over_t = 0.0


## What the hips and legs are doing, from what was asked for and how fast they are going.
func _choose() -> void:
	var band := 0 if _speed <= SLOW else 2 if _speed > _run_at * (0.85 if _band == 2 else 1.0) else 1
	if band == _band and _stand == _stood:
		return
	_band = band
	_stood = _stand
	var name_: String = manner.waits if _stand == "wait" else _stand
	if manner.stands != "" and _stand in ["idle", "wait"]:
		name_ = manner.stands
	elif _weary and _stand == "idle":
		name_ = "idle_tired"
	if band > 0:
		name_ = "mop_walk" if _stand == "mop" else "run" if band == 2 else "walk"
	name_ = actions.nearest(name_)
	if name_ == "":
		return
	var c := actions.clip(name_)
	if c == _base:
		return
	_change()
	var walking := c.stride > 0.0
	if walking and _base and _base.stride > 0.0:
		_base_t = _base_t / _base.seconds * c.seconds         # from one walk to another, on the same foot
	elif walking:
		_base_t = _first_step(c)
	else:
		_base_t = 0.0 if c.info.has("mop") else _rng.randf() * c.seconds        # no two of them in step
	_base = c


## Set off with the foot that has nothing on it, from the middle of its swing.
func _first_step(c: BodyActions.Clip) -> float:
	var down: Dictionary = c.info.get("down", {})
	if down.is_empty() or _legs.size() < 2:
		return 0.0
	var left := _hip.x < (_legs[0].ankle.x + _legs[1].ankle.x) / 2.0
	if absf(_spin) > 1.0:
		left = _spin > 0.0
	var d: Array = down["l" if left else "r"]
	return fposmod(d[1] + fposmod(d[0] - d[1], c.seconds) * 0.42, c.seconds)


## Something is about to change: go there from the pose being shown, in this many poses.
func _change(poses := 3) -> void:
	if _step == -1:
		return                              # nobody has seen them yet
	_from.assign(_q)
	_from_hip = _hip
	_fade = 0.0
	_fade_by = 1.0 / poses


# ------------------------------------------------------------------ things in the hands

func hold(node: Node3D, hand := "") -> void:
	var place := global_transform.affine_inverse() * node.global_transform if node.is_inside_tree() and is_inside_tree() else Transform3D()
	var fresh := not node.is_inside_tree()
	if node.get_parent():
		node.get_parent().remove_child(node)
	add_child(node)
	node.transform = place
	if _act and _act.info.has("thing") and _act.info.marks.has("touch"):
		_busy_with = node
	var base := Vector3.ZERO
	if not hand in ["crate", "basket", "mop"]:
		var box := _box_of(node, Transform3D())
		base = Vector3(box.get_center().x, box.position.y, box.get_center().z)
	_held.append({node = node, want = hand, hand = hand, from = place, k = 0.0, base = base, big = place.basis.get_scale(), show = 1.0})
	_arrange()
	if fresh:
		_held[-1].k = 1.0
	if skeleton:
		_carry(true)


func release(to: Node = null, node: Node3D = null) -> Node3D:
	for i in range(_held.size() - 1, -1, -1):
		var n: Node3D = _held[i].node
		if node == null or n == node:
			var big: Vector3 = _held[i].big
			_held.remove_at(i)
			n.transform.basis = n.transform.basis.orthonormalized().scaled_local(big)
			if to:
				var at := n.global_transform
				remove_child(n)
				to.add_child(n)
				n.global_transform = at
			_arrange()
			return n
	return null


## Everything there is to see of a thing, in its own space. It need not be anywhere yet.
static func _box_of(n: Node, t: Transform3D) -> AABB:
	var out := AABB()
	if n is MeshInstance3D and n.mesh:
		out = t * n.get_aabb()
	for c in n.get_children():
		if c is Node3D and c.visible:
			var b := _box_of(c, t * c.transform)
			if b.size != Vector3.ZERO:
				out = b if out.size == Vector3.ZERO else out.merge(b)
	return out


## Goods nobody gave a hand to: one lies on both palms, two on one each, the last between them.
func _arrange() -> void:
	var goods := _held.filter(func(h): return h.want == "")
	for i in goods.size():
		var h: Dictionary = goods[i]
		var hand: String = "r" if manner.carved else "" if goods.size() == 1 else ["l", "r", "m"][mini(i, 2)]
		if hand != h.hand:
			h.hand = hand
			h.from = h.node.transform
			h.k = 0.0
	if _over == null or _auto_layer:
		_auto_layer = true
		_set_layer(_layer_for())


func _layer_for() -> String:
	var hands := _held.map(func(h): return h.hand)
	if "mop" in hands:
		return ""
	for k in ["crate", "basket"]:
		if k in hands:
			return k
	if "r" in hands and "l" in hands:
		return "hold_two"
	return "hold" if hands else ""


func mop_head() -> Vector3:
	return transform * _head_at if not is_inside_tree() else to_global(_head_at)


# ------------------------------------------------------------------ the face

func mood(name_: String) -> void:
	_mood = name_ if BodyManner.MOODS.has(name_) else "neutral"
	_eyes = ""
	_mouth = ""


func face(eyes: String, mouth: String) -> void:
	_eyes = eyes
	_mouth = mouth


func say(seconds: float) -> void:
	_saying = seconds


func look(at, seconds := 2.6) -> void:
	_look = at
	_look_left = seconds if at != null else 0.0


func _find_faces() -> void:
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null:
			continue
		for i in m.mesh.get_surface_count():
			var mat := m.get_active_material(i) as ShaderMaterial
			if mat == null:
				continue
			for k in ["eyes", "mouth"]:
				if mat.resource_name.begins_with(k + "_cut"):
					var own: ShaderMaterial = mat.duplicate()
					m.set_surface_override_material(i, own)
					_faces[k] = [own, mat.get_shader_parameter("albedo_texture")]


## Show one cell of a sheet. The model shows the first; the sheet is slid along under it.
func _cell(k: String, name_: String) -> void:
	if not _faces.has(k) or _shown.get(k) == name_:
		return
	var names: Array = EYES if k == "eyes" else MOUTHS
	var i := names.find(name_)
	if i < 0:
		return
	_shown[k] = name_
	var sheet: Texture2D = _faces[k][1]
	if sheet == null:
		return
	var key := [sheet, i]
	if not _rolled.has(key):
		var im := sheet.get_image()
		if im.is_compressed():
			im.decompress()
		im.clear_mipmaps()
		var across := EYES_ACROSS if k == "eyes" else MOUTHS_ACROSS
		var w := im.get_width() / across
		var h := im.get_height() / (names.size() / across)
		var out := Image.create_empty(im.get_width(), im.get_height(), false, im.get_format())
		var at := Vector2i(i % across * w, i / across * h)
		for x in 2:
			for y in 2:
				out.blit_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i(x * im.get_width(), y * im.get_height()) - at)
		out.generate_mipmaps()
		_rolled[key] = ImageTexture.create_from_image(out)
	_faces[k][0].set_shader_parameter("albedo_texture", _rolled[key])


func _show_face(dt: float) -> void:
	if _faces.is_empty():
		return
	var m: Dictionary = BodyManner.MOODS[_mood]
	var eyes := _eyes if _eyes != "" else m.eyes if m.eyes != "" else manner.eyes as String
	var mouth := _mouth if _mouth != "" else m.mouth if m.mouth != "" else manner.mouth as String
	if _act and _act.info.has("face") and _act_t > _act.info.face[2] and _act_t < _act.info.face[3]:
		eyes = _act.info.face[0]
		mouth = _act.info.face[1]
	if manner.gaze > 0.0 and _look == null and not _going and _act == null and _eyes == "" and _mood != "upset":
		eyes = "up"
	# The eyes are there before the head is.
	if _look != null and _eyes == "" and eyes != "sad" and manner.notch == 0.0:
		var side := _aim().x - _gaze.x
		if absf(side) > 0.35:
			eyes = "left" if side > 0.0 else "right"
	if manner.asleep:
		eyes = "shut"
	_blink -= dt * (1.0 if manner.blink < 90.0 else 0.0)
	if _blink <= 0.0:
		_shut = 2 if _rng.randf() < 0.8 else 4
		_blink = manner.blink * _rng.randf_range(0.35, 1.7) if _rng.randf() < 0.85 else 0.25
	if _shut > 0:
		_shut -= 1
		if eyes != "happy":
			eyes = "shut"
	if _saying > 0.0:
		_saying -= dt
		if _said <= 0:
			_said = _rng.randi_range(1, 2)
			var was: String = _shown.get("mouth", "")
			mouth = ["talk_a", "talk_b", "shut", "talk_a", "o"][_rng.randi() % 5]
			if mouth == was:
				mouth = "talk_b" if was != "talk_b" else "shut"
			_cell("mouth", mouth)
		_said -= 1
	else:
		_cell("mouth", mouth)
	_cell("eyes", eyes)


# ------------------------------------------------------------------ time

func _process(dt: float) -> void:
	advance(dt)


## Everything that happens in this much time.
func advance(dt: float) -> void:
	if dt <= 0.0:
		return
	if not _led:
		_floor = Callable()
	_led = false
	_time += dt
	_since += dt
	if _was == Vector3.INF or _was.distance_squared_to(position) > 2.0:
		_put_down()
	if _goal != rotation.y or _spin != 0.0:
		_come_round(dt)
	var moved := position != _was or rotation.y != _was_turn
	if moved or _v != Vector3.ZERO:
		_v = _v.lerp((position - _was) / dt, 1.0 - exp(-dt * 16.0))
		if _v.length_squared() < 1e-5:
			_v = Vector3.ZERO
	_was = position
	_was_turn = rotation.y
	var fps: float = manner.ticks if manner.ticks > 0.0 else steps
	var k := floori(_time * fps + _beat) if fps > 0.0 else _step + 1
	if k == _step and not _at_once:
		# The pose is held. Only a foot on the floor has to be seen to, because the body goes on.
		if moved:
			_feet(false)
		return
	_at_once = false
	_going = _speed > SLOW
	_run(_since)
	_step = k
	_since = 0.0
	if skeleton == null:
		_rock()
		return
	_pose(1.0 / fps if fps > 0.0 else dt)
	_feet(true)


func _come_round(dt: float) -> void:
	var d := wrapf(_goal - rotation.y, -PI, PI)
	var most: float = TURN[1 if _going else 0] * dt
	var by := clampf(d * (1.0 - exp(-dt * 20.0)), -most, most)
	rotation.y = wrapf(rotation.y + by, -PI, PI) if absf(d) > 0.0005 else _goal
	_spin = lerpf(_spin, by / dt, 1.0 - exp(-dt * 12.0))
	if absf(_spin) < 0.002:
		_spin = 0.0


## Clocks of whatever is playing, and the moments in them. They go when a pose is due, so that a
## foot is heard when it is seen.
func _run(dt: float) -> void:
	_choose()
	if not _going:
		dt *= power
	_rate = 1.0
	_long = 1.0
	# In a bend steps are shorter, and stay so until the foot that was left outside is picked up.
	_bend = maxf(minf(absf(_spin) * 0.11, 0.34), _bend - dt * 1.1)
	if _base and _base.stride > 0.0 and _going:
		# Faster is partly longer steps and partly more of them.
		var r: float = _speed / (_base.pace * size)
		_long = clampf(pow(r, 0.36) * manner.stride * (1.0 - _bend) * (HELD if steps > 0.0 else 1.0), 0.42, 0.98 if _base.info.has("mop") else 1.12)
		_rate = r / _long
		if manner.limp > 0.0:
			_rate *= 1.0 + manner.limp * cos(TAU * (_base_t / _base.seconds - 0.8))        # off the bad leg again, quickly
	elif _base:
		_rate = manner.tempo
	if _base:
		_base_t = _pass(_base, _base_t, dt * _rate * (-1.0 if back and _going and _base.stride > 0.0 else 1.0))
	if _over:
		_over_t = _pass(_over, _over_t, dt * manner.tempo)
	if _act:
		if _stay < 0.0:
			_act_t = _pass(_act, _act_t, dt * manner.tempo)
		elif _act_t < _stay:
			_act_t = minf(_pass(_act, _act_t, dt * manner.tempo), _stay)
		if _act_t >= _act.seconds:
			_change()
			_act = null
			_act_place = null
			_busy_with = null


func _pass(c: BodyActions.Clip, t: float, dt: float) -> float:
	var end := t + dt
	var lo := minf(t, end)
	var hi := maxf(t, end)
	for m in c.marks:
		if (m[0] >= lo and m[0] < hi) or (c.loop and m[0] + c.seconds >= lo and m[0] + c.seconds < hi) or (c.loop and m[0] - c.seconds >= lo and m[0] - c.seconds < hi):
			mark.emit(m[1])
	return fposmod(end, c.seconds) if c.loop and c != _act else end


# ------------------------------------------------------------------ the pose

func _pose(dt: float) -> void:
	# A pose is held for a while, so it is the one for the middle of that while.
	var ahead := dt * 0.5 if steps > 0.0 else 0.0
	var still := not _going
	var legs := _base
	var x := _base.frame(fposmod(_base_t + ahead * _rate * (-1.0 if back and _going else 1.0), _base.seconds))
	_hip = _mix(_base, x, _all)
	if manner.swing != 1.0 and _base.stride > 0.0:
		# Half a round later each arm is where the other is now: between the two is an arm that does not swing.
		var other := int(_base.frame(_base_t + _base.seconds * 0.5)) * _n
		var by: float = (1.0 - manner.swing) * 0.5
		for b in _arms:
			_q[b] = _q[b].slerp(_base.turns[other + b], by)
	var base_hips := _q[actions.hips]
	var hands := _base
	var z := x
	var y_over := 0.0
	if _over:
		var y := _over.frame(_over_t + ahead)
		y_over = y
		hands = _over
		z = y
		if still and _act == null and _base.stride == 0.0 and _stand == "idle":
			_hip = _mix(_over, y, _all)
			legs = _over
			x = y
		else:
			_lay(_over, y, _above, base_hips)
	if _act:
		var y: float = _act.frame(_act_t if _act.loop else minf(_act_t + ahead * manner.tempo, _act.seconds))
		var arms := _over == null or _has_arms()
		if arms:
			hands = _act
			z = y
		if still:
			_hip = _mix(_act, y, _all if arms else _bare)
			legs = _act
			x = y
		else:
			_lay(_act, y, _above if arms else _above_bare, base_hips)
		if arms and _over and _held.any(func(h): return h.node != _busy_with):
			_mix(_over, y_over, _left)
	if _fade < 1.0:
		_fade = minf(1.0, _fade + (_fade_by if steps > 0.0 else dt * _fade_by * 15.0))
		var w := 1.0 - (1.0 - _fade) * (1.0 - _fade)
		for b in _all:
			_q[b] = _from[b].slerp(_q[b], w)
		_hip = _from_hip.lerp(_hip, w)
	if manner.carved and actions.has("carved"):
		# Held out while there is something to give or to take, and otherwise straight down. Stone takes its time.
		_out = move_toward(_out, 1.0 if _held or _act and _has_arms() else 0.0, 0.2)
		hands = actions.clip("carved" if _out > 0.5 else actions.nearest("carved_low"))
		z = 0.0
		_mix(actions.clip(actions.nearest("carved_low")), z, _arms)
		if _out > 0.0:
			var up := actions.clip("carved").turns
			for b in _arms:
				_q[b] = _q[b].slerp(up[b], smoothstep(0.0, 1.0, _out))
	_grasp(hands, int(z))
	_others(legs, x)
	_whims(dt)
	_leaning(dt)
	_show_face(dt)
	_set_pose(legs, int(x), dt)


## Does what is done once need the arms, full or not? To get hold of something, to look at what is in
## them, or to wave: that takes one, and the other keeps what there is.
func _has_arms() -> bool:
	return _act.info.has("at") or _act.info.has("thing") or _act.name in ["bye", "hail", "wave"]


## Put some bones of an action, at a frame and a bit, into the pose. Returns where the hips are.
func _mix(c: BodyActions.Clip, x: float, which: PackedInt32Array) -> Vector3:
	var a := int(x)
	var k := x - a
	var turns := c.turns
	var i := a * _n
	if k < 0.02:
		for b in which:
			_q[b] = turns[i + b]
		return c.hips[a]
	var z := (a + 1) % c.frames if c.loop else mini(a + 1, c.frames - 1)
	var j := z * _n
	for b in which:
		_q[b] = turns[i + b].slerp(turns[j + b], k)
	return c.hips[a].lerp(c.hips[z], k)


## Fingers go to a new shape in two poses, and most of the time have nothing to do.
func _grasp(c: BodyActions.Clip, frame: int) -> void:
	if c == _grip and c.shape[frame] == _grip_shape:
		return
	var i := frame * _n
	var there_ := true
	for b in _fingers:
		var to := c.turns[i + b]
		if _q[b].dot(to) < 0.9995:
			to = _q[b].slerp(to, 0.7)
			there_ = false
		_q[b] = to
		skeleton.set_bone_pose_rotation(_map[b], to)
	_grip = c if there_ else null
	_grip_shape = c.shape[frame]


## The same for the upper body alone, over somebody else's hips: it keeps half its own balance.
func _lay(c: BodyActions.Clip, x: float, which: PackedInt32Array, hips: Quaternion) -> void:
	_mix(c, x, which)
	if _trunk.is_empty():
		return
	var own := c.turns[int(x) * _n + actions.hips]
	_q[_trunk[0]] = Quaternion.IDENTITY.slerp(hips.inverse() * own, 0.55) * _q[_trunk[0]]


## Bones that stretch or shift. People have none; creatures may.
func _others(c: BodyActions.Clip, x: float) -> void:
	if c.more.is_empty() and _more.is_empty():
		return
	var want := {}
	for m in c.more:
		want[[m[0], m[1]]] = m[2][int(x)]
	for k in _more:
		if not want.has(k):
			want[k] = Vector3.ONE if k[1] else skeleton.get_bone_rest(_map[k[0]]).origin
	for k in want:
		var v: Vector3 = want[k]
		if _more.has(k):
			v = (_more[k] as Vector3).lerp(v, 0.7)
		_more[k] = v
		if k[1]:
			skeleton.set_bone_pose_scale(_map[k[0]], v)
		else:
			skeleton.set_bone_pose_position(_map[k[0]], v)


## Leaning into a start, a stop and a bend, and a little past upright again after it.
func _leaning(dt: float) -> void:
	var h := rotation.y
	var a := (_v - _v_step) / dt
	_v_step = _v
	var ahead := Vector3(sin(h), 0, cos(h))
	var goal := Vector2(clampf(a.dot(ahead) * 0.016, -0.15, 0.17), clampf(-_v.dot(ahead) * _spin * 0.017, -0.17, 0.17))
	var stiff := lerpf(190.0, 48.0, manner.loose)
	var drag := lerpf(13.0, 2.2, manner.loose)
	goal *= 1.0 + 0.5 * manner.loose
	for i in 3:
		_lean_v += ((goal - _lean) * stiff - _lean_v * drag) * minf(dt, 0.08) / 3.0
		_lean += _lean_v * minf(dt, 0.08) / 3.0


## Manner, mood, leaning and looking are turns of the back, neck and head in the figure's own
## space, on top of what the action does with them. Then the lot goes to the skeleton.
func _set_pose(legs: BodyActions.Clip, frame: int, dt: float) -> void:
	var hips := actions.hips
	var gait := legs.stride > 0.0
	var m: Dictionary = BodyManner.MOODS[_mood]
	_bearing = _bearing.lerp(Vector3(m.chest, m.head, m.shoulders), 0.35)
	var tip := 0.0
	var at := _hip * _k
	if gait:
		var u := _base_t / _base.seconds * TAU
		tip = -deg_to_rad(manner.waddle) * sin(u)
		if manner.limp > 0.0:
			tip += manner.limp * 0.3 * maxf(0.0, cos(u - 0.8 * TAU))
		at.x -= tip * 0.16 * _k
		at.y = (legs.high + (_hip.y - legs.high) * manner.bounce + (0.0 if legs.info.has("mop") else 0.05 * manner.tall) - manner.limp * 0.05 * maxf(0.0, cos(u - 0.2 * TAU))) * _k
	elif manner.sway > 0.0:
		tip = deg_to_rad(manner.sway) * sin(_time * 1.35 + _beat * TAU)
	_slip = lerpf(_slip, 1.0 if _slipping else 0.0, 0.5)
	if _slip > 0.02:
		tip += _slip * 0.15 * sin(_time * 14.0)
	if _shiver > 0:
		_shiver -= 1
		tip += 0.022 * (1.0 if _shiver % 2 else -1.0)
	var raised := at.y - _hip.y * _k
	var later_ := frame
	if gait and _going:
		later_ = int(legs.frame(fposmod(_base_t + dt * _rate * 0.95 * (-1.0 if back else 1.0), _base.seconds)))
	elif legs == _act:
		later_ = int(legs.frame(_act_t + dt * manner.tempo * 0.95))
	var reach := _reach()
	at += reach[0]
	var low := Quaternion.from_euler(Vector3(_lean.x * 0.35, 0.0, tip * 0.5 + _lean.y * 0.5))
	var trunk := low * _root * _q[hips]
	for b in _plain:
		skeleton.set_bone_pose_rotation(_map[b], _q[b])
	skeleton.set_bone_pose_rotation(_map[hips], _root.inverse() * trunk)
	_backbone(low, trunk, tip, reach, dt)
	# The legs, as the action has them. _feet() then sees to it that they stand.
	for i in _legs.size():
		var l := _legs[i]
		var was := l.on_toes
		l.read(_q, 0, at, trunk, _root * _q[hips], _leg_bones[i])
		var d := l.roll(was)
		if l.down and l.going < 0.0:
			l.at += d.rotated(Vector3.UP, rotation.y + l.off_by(rotation.y)) * _zoom * Vector3(1, 0, 1)
		var shift := Vector3(l.side * manner.wide * _k, -raised, l.touch.z * (_long - 1.0) if gait and _going else 0.0)
		l.ankle += shift
		l.touch += shift
		# A foot that comes down before this pose is over is down in it: poses are held, and it would glide.
		l.held = legs.down[i][frame] == 1 or legs.down[i][later_] == 1 if i < legs.down.size() else true
		if not l.held or not gait or not _going:
			l.gone = false
		elif l.gone or l.down and l.left_behind(_ankle(l), (_v * dt).rotated(Vector3.UP, -rotation.y) / _zoom, back):
			l.gone = true
			l.held = false
		l.clear = maxf(legs.high_feet[i][frame] * _k, 0.05 if l.gone else 0.022) if not l.held and i < legs.high_feet.size() else 0.0
	_plant(dt)
	at.y -= _sink_in(dt)
	skeleton.set_bone_pose_position(_map[hips], _root_inv * at)
	if reach[4] > 0.0:
		_stretch(reach)
	if manner.counts:
		_count()
	_carry(false)


## With the feet this far apart the hips have to come down, or the legs would not reach. Counts
## with where the body will be when this pose is over.
func _sink_in(dt: float) -> float:
	var need := 0.0
	var on := (_v * dt if steps > 0.0 else Vector3.ZERO).rotated(Vector3.UP, -rotation.y) / _zoom
	var walks := _going and _base.stride > 0.0
	for l in _legs:
		l.goal = _ankle(l)
		if l.down:
			need = maxf(need, maxf(l.lack(l.goal, Vector3.ZERO, walks), l.lack(l.goal, on, walks)))
	_sunk = maxf(need, _sunk * 0.5)
	for l in _legs:
		l.hip.y -= _sunk                       # a foot in the air stays as high as it was, or it would skim the floor
	return _sunk


func _backbone(low: Quaternion, trunk: Quaternion, tip: float, reach: Array, dt: float) -> void:
	var n := _trunk.size()
	if n == 0:
		return
	var d := deg_to_rad(1.0)
	var bend: float = (manner.stoop + _bearing.x + (manner.ahead if _going and _base.stride > 0.0 else 0.0)) * d * (-0.4 if back and _going else 1.0) + _lean.x + reach[1].x + (1.0 - power) * DROOP
	var hang: float = (manner.head + _bearing.y) * d + (1.0 - power) * 0.45
	var jumps: bool = manner.notch > 0.0
	_gaze = _aim() if jumps else _gaze.lerp(_aim(), 0.55)
	if _nod > 0:
		_nod -= 1
		hang += 0.16 * absf(sin(_nod * 0.8))
	hang += _gaze.y
	var yaw := snappedf(_gaze.x, deg_to_rad(manner.notch)) if jumps else _gaze.x
	var peck := 0.0
	if manner.peck > 0.0 and _going and _base.stride > 0.0:
		var u := fposmod(_base_t / _base.seconds * 2.0 + 0.1, 1.0)
		peck = manner.peck * (u / 0.25 if u < 0.25 else 1.0 - (u - 0.25) / 0.75)        # out in a moment, and slowly left behind
	var round_: float = reach[1].y
	var over := _lean.y + tip
	# Each bone gets what it should have in all, counted from the hips, not from the one below it.
	var before := trunk
	var after := trunk
	for i in n:
		var b := _trunk[i]
		var w := _share[i]
		before = before * _q[b]
		var now := Quaternion.from_euler(Vector3(bend * w[0] + hang * w[1] + (peck * 6.0 if i == n - 2 else 0.0), yaw * w[2] + round_ * w[3], over * w[3] + (_jerk.z if jumps and i == n - 1 else 0.0))) * before
		skeleton.set_bone_pose_rotation(_map[b], after.inverse() * now)
		after = now
		if i == n - 2 and manner.peck > 0.0:
			var h := _map[_trunk[n - 1]]
			skeleton.set_bone_pose_position(h, skeleton.get_bone_rest(h).origin + now.inverse() * Vector3(0.0, 0.0, peck * 0.55 * _k))        # and the neck gets longer
		if i == n - 3 and _collar.size():
			_arms_off(now)


## Shoulders drawn up, and arms held off a wide body.
func _arms_off(chest: Quaternion) -> void:
	if manner.carved:
		return
	var up := deg_to_rad(manner.shoulders + _bearing.z + (7.0 if _shiver > 0 else 0.0))
	var placed: bool = _act.info.has("at") or _act.info.has("placed") if _act else _base.info.has("placed")
	var out := deg_to_rad((manner.arms if not _floor.is_valid() else 0.0) + _slip * 40.0) if _over == null and not placed else 0.0
	var ahead: float = (deg_to_rad(manner.front) if _over == null and not placed and _held.is_empty() else 0.0) + (1.0 - power) * (DROOP + 0.2)
	if absf(up) < 0.005 and absf(out) < 0.005 and absf(ahead) < 0.005:
		return
	for i in 2:
		var side := 1.0 if i == 0 else -1.0
		var c := _collar[i * 2]
		var a := _collar[i * 2 + 1]
		var g := Quaternion(Vector3.BACK, side * up) * chest * _q[c]
		skeleton.set_bone_pose_rotation(_map[c], chest.inverse() * g)
		var arm := Quaternion(Vector3.BACK, side * (out - up)) * Quaternion(Vector3.RIGHT, -ahead) * g * _q[a]
		skeleton.set_bone_pose_rotation(_map[a], g.inverse() * arm)


## One, and one, and one: a finger goes down for each. It is not for anybody to notice.
func _count() -> void:
	if _going or _act or _over or not _held.is_empty() or not _arm.has("r"):
		return
	var u := fposmod(_time * 0.72 + _beat, 1.0)
	var down := smoothstep(0.0, 0.14, u) * (1.0 - smoothstep(0.34, 0.62, u))
	var fore: int = _arm.r[1]
	skeleton.set_bone_pose_rotation(fore, skeleton.get_bone_pose_rotation(fore) * Quaternion(Vector3.RIGHT, 0.16 * (1.0 - down)))
	if _pointer.is_empty():
		for n: String in ["index_01_r", "index_02_r", "index_03_r"]:
			_pointer.append(actions.bones.find(n))
	for i in 3:
		var b := _pointer[i]
		if b >= 0 and _map[b] >= 0:
			skeleton.set_bone_pose_rotation(_map[b], _q[b].slerp(Quaternion.IDENTITY, 0.9) * Quaternion(Vector3.RIGHT, lerpf(-0.35 if i == 0 else 0.0, 0.30 if i == 0 else 0.1, down)))


# ------------------------------------------------------------------ looking and whims

## Where the head would have to turn, on top of what the action does: sideways, and down.
func _aim() -> Vector2:
	var ahead := clampf(wrapf(_goal - rotation.y, -PI, PI) + _spin * 0.09, -0.95, 0.95)
	if manner.asleep or power < 0.3:
		return Vector2(ahead * 0.3, 0.0)
	if _look == null or _look_left <= 0.0:
		if _going or _act:
			return Vector2(ahead, 0.0)
		if manner.notch > 0.0:
			return Vector2(ahead + _jerk.x, _jerk.y)
		if manner.gaze > 0.0:
			return Vector2(ahead + 0.3 * sin(_time * 0.6 + _beat * TAU), -deg_to_rad(manner.gaze) - 0.12 * sin(_time * 0.9))
		return Vector2(ahead, 0.0)
	var at := Vector3()
	if _look is Vector3:
		at = _look
	elif is_instance_valid(_look) and _look.is_inside_tree():
		at = _look.global_position
		if get_parent_node_3d():
			at = get_parent_node_3d().to_local(at)
	else:
		return Vector2(ahead, 0.0)
	var d := (at - position - Vector3(0, 1.36 * size, 0)).rotated(Vector3.UP, -rotation.y)
	var yaw := atan2(d.x, d.z)
	if absf(yaw) > 2.5:
		return Vector2(ahead, 0.0)               # right behind them: they would turn round, not look
	return Vector2(clampf(yaw, -1.25, 1.25), clampf(-atan2(d.y, Vector2(d.x, d.z).length()), -0.75, 0.7) * 0.85)


## Things done for no reason.
func _whims(dt: float) -> void:
	_look_left -= dt
	if _look_left <= 0.0:
		_look = null
	if manner.notch > 0.0:
		_jerk_left -= dt
		if _jerk_left <= 0.0:
			_jerk_left = _rng.randf_range(0.2, 1.3)
			var n: float = deg_to_rad(manner.notch)
			_jerk = Vector3(_rng.randi_range(-2, 2) * n, [0.0, 0.0, -0.12, 0.2][_rng.randi() % 4], [0.0, 0.0, 0.0, 0.3, -0.3][_rng.randi() % 5])
	_idle = 0.0 if _going or _act or _over or _stand != "idle" else _idle + dt
	if manner.tires > 0.0 and _weary != (_idle > manner.tires):
		_weary = not _weary
		_stood = ""
	if not whims or _going or _act or truth or _stand != "idle" and _stand != "wait" and _stand != "browse":
		return
	_fidget -= dt
	if _fidget > 0.0:
		return
	_fidget = manner.fidget * _rng.randf_range(0.5, 1.6)
	var list: Array = manner.fidgets
	whim(list[0] if _rng.randf() < 0.5 else list[_rng.randi() % list.size()])


## One small thing: a look somewhere, a shift of the weight, or any action.
func whim(what: String) -> void:
	var here := position + Vector3(0, 1.36 * size, 0)
	match what:
		"glance":
			var a := rotation.y + _rng.randf_range(0.5, 1.2) * (1.0 if _rng.randf() < 0.5 else -1.0)
			look(here + Vector3(sin(a), _rng.randf_range(-0.35, 0.1), cos(a)) * 3.0, _rng.randf_range(0.6, 1.5))
		"lamp":
			var a := rotation.y + _rng.randf_range(-0.6, 0.6)
			look(here + Vector3(sin(a), 0.75, cos(a)) * 2.0, _rng.randf_range(1.6, 3.4))
		"nod":
			_nod = 16
		"shiver":
			_shiver = 8
		"shift":
			_change(9)
			_base_t = _rng.randf() * _base.seconds
		_:
			if actions.has(what) and _over == null:
				act(what)


# ------------------------------------------------------------------ reaching for a real place

## How the body goes to meet a place that is not quite where the action has it: the hips,
## the back (forward, round), and the hands.
func _reach() -> Array:
	var none := [Vector3.ZERO, Vector2.ZERO, Vector3.ZERO, false, 0.0]
	if _act == null or not _act_place is Vector3 or not _act.info.has("at") or _legs.is_empty():
		return none
	var a: Array = _act.info.at
	var d := ((_act_place as Vector3) - position).rotated(Vector3.UP, -rotation.y) / size - Vector3(a[0], a[1], a[2])
	d = d.limit_length(0.62)
	var marks: Dictionary = _act.info.marks
	if a[1] > 0.9 and marks.has("release"):
		d.z = minf(d.z, 0.06)               # a counter comes up to their chests: over it nobody gets further. The rest is a push
	var t := _act_t + 0.5 / maxf(steps, 60.0)
	var w := 0.0
	var gives: bool = marks.has("release")
	var meet: float = marks.get("touch", marks.get("release", marks.get("beep", marks.get("key", [0.2])[0] if marks.get("key") is Array else 0.3)))
	var until: float = marks.get("held", marks.get("shut", minf(meet + 0.3, _act.seconds)))
	if t <= meet:
		w = smoothstep(0.0, meet, t)
	elif marks.has("shut"):
		w = 1.0 - smoothstep(until, _act.seconds, t)
	else:
		w = 1.0 - smoothstep(meet + 0.03, until, t)
	if w <= 0.0:
		return none
	d *= w
	var hips := Vector3(clampf(d.x * 0.45, -0.12, 0.12), clampf(d.y * 0.6, -0.30, 0.035), clampf(d.z * 0.6, -0.1, 0.14)) if not _going else Vector3.ZERO
	var rest := d - hips
	var both := gives or marks.has("beep")
	return [hips * _k, Vector2(clampf(rest.z * 0.9 - rest.y * 0.5, -0.3, 0.5), clampf(rest.x * 0.7, -0.4, 0.4)), d * _k, both, w]


## After the back has done its part, the arm does what is left.
func _stretch(reach: Array) -> void:
	for s: String in ["r", "l"] if reach[3] and _held.size() < 2 else [_act.info.get("side", "r")]:
		if not _arm.has(s):
			continue
		var hand := skeleton.get_bone_global_pose((_arm[s] as PackedInt32Array)[2])
		_crook(s, hand.origin.lerp(_plain_hand(s) + reach[2], minf(1.0, reach[4] * 3.0)))


## This hand so much further on, in the body's measures.
func _put_hand(s: String, by: Vector3) -> void:
	if _arm.has(s):
		_crook(s, skeleton.get_bone_global_pose((_arm[s] as PackedInt32Array)[2]).origin + _box.basis.inverse() * by)


## Shoulder and elbow so that the wrist comes to be there. The hand keeps its turn.
func _crook(s: String, want: Vector3) -> void:
	var b: PackedInt32Array = _arm[s]
	var up := skeleton.get_bone_global_pose(b[0])
	var fore := skeleton.get_bone_global_pose(b[1])
	var hand := skeleton.get_bone_global_pose(b[2])
	var v := want - up.origin
	var l1 := (fore.origin - up.origin).length()
	var l2 := (hand.origin - fore.origin).length()
	var far := clampf(v.length(), absf(l1 - l2) + 0.03, l1 + l2 - 0.002)
	var u := v.normalized()
	var bow := fore.origin - up.origin
	bow = (bow - u * bow.dot(u)).normalized()
	var x := (l1 * l1 - l2 * l2 + far * far) / (2.0 * far)
	var elbow := up.origin + u * x + bow * sqrt(maxf(0.0, l1 * l1 - x * x))
	var qu := up.basis.get_rotation_quaternion()
	var qf := fore.basis.get_rotation_quaternion()
	var qh := hand.basis.get_rotation_quaternion()
	var over := skeleton.get_bone_global_pose(skeleton.get_bone_parent(b[0])).basis.get_rotation_quaternion()
	var nu := Quaternion((fore.origin - up.origin).normalized(), (elbow - up.origin).normalized()) * qu
	var nf := Quaternion((hand.origin - fore.origin).normalized(), (up.origin + u * far - elbow).normalized()) * qf
	skeleton.set_bone_pose_rotation(b[0], over.inverse() * nu)
	skeleton.set_bone_pose_rotation(b[1], nu.inverse() * nf)
	skeleton.set_bone_pose_rotation(b[2], nf.inverse() * qh)


## Where the action itself has a hand, with nothing added.
func _plain_hand(s: String) -> Vector3:
	var chain := []
	var b := actions.bones.find("hand_" + s)
	while b >= 0 and b != actions.hips:
		chain.append(b)
		b = actions.hung[b]
	var q := _root * _q[actions.hips]
	var p := _hip * _k
	for i in range(chain.size() - 1, -1, -1):
		p += q * skeleton.get_bone_rest(_map[chain[i]]).origin
		q = q * _q[chain[i]]
	return p


# ------------------------------------------------------------------ standing on the floor

## Everybody has just appeared somewhere: feet under them.
func _put_down() -> void:
	_was = position
	_was_turn = rotation.y
	_v = Vector3.ZERO
	_v_step = Vector3.ZERO
	_step = -1
	for l in _legs:
		l.down = false
		l.torn = false
		l.fix = Vector3.ZERO
		l.twist = 0.0
		l.going = -1.0


func _feet(fresh: bool) -> void:
	for l in _legs:
		if fresh or l.down:
			var d := l.off_by(rotation.y) if l.down else l.twist
			l.bend(skeleton, l.goal if fresh else _ankle(l), Quaternion(Vector3.UP, d) * l.turn_foot, d)


## Where an ankle has to be now, in bones' space: over its foot's own piece of floor if it stands
## on one, and otherwise where the action has it, give or take what is left of the last one.
func _ankle(l: BodyLeg) -> Vector3:
	var h := rotation.y
	if l.down:
		var to := (l.at - position).rotated(Vector3.UP, -h) / _zoom
		to.y = l.lift + _under(l.at.z)
		return to + (l.ankle - l.touch).rotated(Vector3.UP, l.off_by(h))
	var to := l.touch + l.fix.rotated(Vector3.UP, -h) / _zoom
	to.y = maxf(l.clear, l.touch.y) + l.lift
	if _floor.is_valid():
		# In the air it is over the higher of the step it leaves and the one it goes to.
		var z := position.z + to.rotated(Vector3.UP, h).z * _zoom
		to.y += maxf(_under(z), _under(z + cos(h) * 0.22))
	return to + (l.ankle - l.touch).rotated(Vector3.UP, l.twist)


## How much higher than the body's own place the floor is under a foot down there. A foot half over
## an edge is on the upper step.
func _under(z: float) -> float:
	if not _floor.is_valid():
		return 0.0
	var toes := cos(rotation.y) * 0.17 * _zoom
	return (maxf(_floor.call(z), maxf(_floor.call(z + toes), _floor.call(z - toes * 0.5))) - position.y) / _zoom


## Which feet are on the floor, and where. Once for every pose.
func _plant(dt: float) -> void:
	var h := rotation.y
	var round_ := Basis(Vector3.UP, h)
	var here := Vector3(position.x, 0.0, position.z)
	var gait := _base != null and _base.stride > 0.0 and _going
	var ahead := h + clampf(wrapf(_goal - h, -PI, PI), -0.75, 0.75)
	for l in _legs:
		var own := here + round_ * Vector3(l.touch.x, 0.0, l.touch.z) * _zoom
		if l.held:
			if l.torn and gait:
				l.fix *= 0.4                        # picked up, and down again as soon as it is under the body
				l.twist *= 0.4
				l.clear = 0.06 * _k
				l.torn = l.fix.length() > 0.08 or absf(l.twist) > 0.3
			elif not l.down:
				l.down = true                       # it lands, and that is where it stays
				l.at = own + l.fix + (_v * dt * 0.36 if gait else Vector3.ZERO)
				l.yaw = h + l.twist
				l.aim = l.points
			elif gait and ((l.at - own).length() > 0.34 * size or absf(l.off_by(h)) > 1.15):
				_let_go(l, own, h)
				l.torn = true
				l.clear = 0.06 * _k
			elif gait:
				var d := l.off_by(h)
				l.yaw += clampf(d, -TWIST, TWIST) - d
		else:
			l.torn = false
			if l.down:
				_let_go(l, own, h)
			l.fix *= 0.55
			l.twist *= 0.55
			l.going = -1.0
			l.lift = 0.0
	if gait:
		for l in _legs:
			l.going = -1.0
			l.lift = 0.0
		return
	# Standing. A foot that has ended up in the wrong place is picked up and put down in the right
	# one: one at a time, quicker the further it is, and both only when the legs would cross.
	var busy_ := false
	var worst: BodyLeg = null
	var bad := 1.0
	for l in _legs:
		l.torn = false
		var home := here + Basis(Vector3.UP, ahead) * Vector3(l.touch.x, 0.0, l.touch.z) * _zoom
		if l.going < 0.0 and l.down and l.held:
			var off := (l.at - home).length() / (0.09 * size) + absf(l.off_by(ahead)) / 0.45
			if off > 3.4:
				_pick_up(l, off)
			elif off > bad:
				bad = off
				worst = l
		if l.going >= 0.0:
			busy_ = true
			l.going = minf(1.0, l.going + dt / (0.2 * l.haste))
			var e := l.going * l.going * (3.0 - 2.0 * l.going)
			l.at = l.from.lerp(home, e)
			l.yaw = lerp_angle(l.from_yaw, ahead, e)
			l.aim = lerp_angle(l.from_aim, l.points, e)
			l.lift = sin(PI * l.going) * 0.05 * _k
			if l.going >= 1.0:
				l.going = -1.0
				l.lift = 0.0
				busy_ = false
				mark.emit("shuffle")
	if worst and not busy_:
		_pick_up(worst, bad)


func _pick_up(l: BodyLeg, off: float) -> void:
	l.going = 0.0
	l.from = l.at
	l.from_yaw = l.yaw
	l.from_aim = l.aim
	l.haste = clampf(1.7 / off, 0.66, 1.0)


func _let_go(l: BodyLeg, own: Vector3, h: float) -> void:
	l.down = false
	l.fix = l.at - own
	l.twist = l.off_by(h)


# ------------------------------------------------------------------ carrying

func _carry(at_once: bool) -> void:
	if _held.is_empty():
		return
	var box := _box
	var gr := box * skeleton.get_bone_global_pose(_arm.r[3]) if _arm.has("r") else Transform3D()
	var gl := box * skeleton.get_bone_global_pose(_arm.l[3]) if _arm.has("l") else Transform3D()
	var s := size
	var round_ := Quaternion(Vector3.UP, _chest_yaw())
	for h in _held:
		var to := Transform3D()
		if _arm.is_empty():
			var b := skeleton.find_bone("hold")
			if b >= 0:
				var g := box * skeleton.get_bone_global_pose(b)
				to = Transform3D(Basis(Quaternion(Vector3.UP, atan2(g.basis.z.x, g.basis.z.z))), g.origin)
		elif h.hand == "mop":
			to = _mop(gr, gl, s)
		else:
			var row: Array = HANDS[h.hand][0]
			var tilt := 0.0
			var arms: bool = _act != null and _has_arms() and not manner.carved
			if arms and h.node == _busy_with and _act.info.has("thing"):
				var f := int(_act.frame(_act_t))
				row = _act.info.thing[mini(f, _act.info.thing.size() - 1)]
				if _act.info.has("tilt"):
					tilt = deg_to_rad(_act.info.tilt[f])
				if _held.size() > 1:
					# The left hand has something else to do, so the right one has all of it.
					var u := (1.0 - row[3] as float) * 2.0
					row = [lerpf(row[0], 0.0, u), lerpf(row[1], 0.0, u), lerpf(row[2], 0.02, u), 1.0]
			elif arms:
				row = HANDS[h.hand][1]
			var mid := gl.origin.lerp(gr.origin, row[3])
			to = Transform3D(Basis(round_ * Quaternion(Vector3.BACK, -tilt)), mid + Vector3(row[0], row[1], row[2]) * s)
		if h.k < 1.0 and not at_once:
			h.k = minf(1.0, h.k + (0.34 if steps > 0.0 else 0.08))
		var k: float = h.k * h.k * (3.0 - 2.0 * h.k)
		var from: Transform3D = h.from
		h.show = lerpf(h.show, UNDER if h.want == "" and h != _held[-1] else 1.0, 1.0 if at_once and h.k >= 1.0 else 0.5)
		var q := from.basis.orthonormalized().get_rotation_quaternion().slerp(to.basis.get_rotation_quaternion(), k)
		var turned := Basis(q).scaled_local((h.big as Vector3) * h.show)
		h.node.transform = Transform3D(turned, from.origin.lerp(to.origin - turned * (h.base as Vector3), k))


## The pole goes through both fists and its head is on the floor. The left hand slides on it, the
## right one has it 1.16 from the head.
func _mop(gr: Transform3D, gl: Transform3D, s: float) -> Transform3D:
	var up := (gr.origin - gl.origin).normalized()
	var swabbing: bool = _base != null and _base.info.get("mop", false)
	if not swabbing or up.y < 0.35:
		# Only being carried: upright beside them, clear of the floor.
		var at := gr.origin - Vector3(0, 0.62 * s, 0)
		_head_at = at
		return Transform3D(Basis(Quaternion(Vector3.RIGHT, -0.12)), at)
	var head := gr.origin - up * (gr.origin.y / up.y)
	_head_at = Vector3(head.x, 0.0, head.z)
	if walls.has_area():
		var out := transform * _head_at
		var in_ := out.clamp(Vector3(walls.position.x, 0.0, walls.position.y), Vector3(walls.end.x, 0.0, walls.end.y))
		if not in_.is_equal_approx(out):
			# A wall is in the way: the right hand pulls the pole up, and the left one goes along with it.
			_head_at = transform.affine_inverse() * in_
			_head_at.y = 0.0
			up = (gr.origin - _head_at).normalized()
			_put_hand("l", _head_at + up * (gl.origin - _head_at).dot(up) - gl.origin)
	var ahead := Vector3.BACK
	var z := (ahead - up * ahead.dot(up)).normalized()
	return Transform3D(Basis(up.cross(z), up, z), _head_at)


func _chest_yaw() -> float:
	var i := maxi(0, _trunk.size() - 3)
	if _trunk.is_empty():
		return 0.0
	var b := _map[_trunk[i]]
	var f := skeleton.get_bone_global_pose(b).basis * (skeleton.get_bone_global_rest(b).basis.inverse() * Vector3.BACK)
	return atan2(f.x, f.z)


# ------------------------------------------------------------------ nobody inside

## A stand-in made of blocks: it bobs, tips and nods as one piece.
func _rock() -> void:
	var u := _base_t / _base.seconds * TAU if _base else 0.0
	var t := Transform3D()
	if _going:
		t = t.rotated(Vector3.BACK, -0.07 * sin(u)).rotated(Vector3.RIGHT, 0.07)
		t.origin.y = 0.03 * absf(cos(u))
	else:
		t = t.rotated(Vector3.BACK, 0.02 * sin(_time * 1.1 + _beat * TAU))
	if _act:
		var k := sin(PI * clampf(_act_t / _act.seconds, 0.0, 1.0))
		t = t.rotated(Vector3.RIGHT, 0.28 * k)
	model.transform = t
	for h in _held:
		h.node.transform = Transform3D(Basis(), Vector3(0, 0.9, 0.36))
