class_name KillScene
extends Node3D
## What they do to you. One of these takes over the clerk, whoever does it, the floor and the lamps for five
## to nine seconds, and leaves nothing behind when it is freed: World.end_night() does that, and so does the
## next start_night().
##
##   var k := KillScene.make("moth", world, guest)      guest may be null: then a body of its own stands in
##   k.over.connect(…)                                  the picture may go dark
##   k.marked.connect(func(name): …)                    for the ears: splash, crack, bite, snap …
##   k.said.connect(func(text, at): …)                  somebody says something. `at`: over their head
##   k.still = true                                     before play(): no shake (setting "shake" or "motion" off)
##   k.play()
##   every frame   world.stage.go(k.shot())             eased already. World.update() lets its time pass
##   k.skip()                                           `over`, now
##
## world.calm (setting "flicker" off) is heeded: lamps then fade, and nothing blinks. A page on each scene and
## on how to make another: README.md beside this file.

## The picture may go dark now. Once.
signal over
## A moment for the ears. The names are listed in README.md.
signal marked(what: String)
signal said(text: String, at: Vector3)

const Blood := preload("res://view/kills/blood.gd")
const Carve := preload("res://view/kills/carve.gd")
const Doll := preload("res://view/kills/doll.gd")
const Loose := preload("res://view/kills/loose.gd")
const Models := preload("res://view/room/models.gd")
const COVER := preload("res://view/kills/cover.gdshader")
const KINDS := {frost = 0, blood = 1, wax = 2, thread = 3, glow = 4, wet = 5, marble = 6, snow = 7, pale = 8}
## How high the counter is. Its own box goes as far up as the till.
const DESK := 1.03
## Nobody else stands nearer to the clerk than this.
const ROOM := 1.25
const ALL := ["moth", "reservoir", "beetroot", "pigeons", "frost", "statue", "fossil", "signal", "vampire", "wax", "tailor", "windup", "person", "lodger"]
## What the joints of a creature are called in somebody who is one of us.
const HUMAN := {"hips": "spine_01", "chest": "spine_03", "neck": "neck_01", "arm_l_1": "upperarm_l", "arm_l_2": "lowerarm_l", "arm_l_3": "hand_l", "arm_r_1": "upperarm_r", "arm_r_2": "lowerarm_r", "arm_r_3": "hand_r", "leg_l_1": "thigh_l", "leg_l_2": "calf_l", "leg_l_3": "foot_l", "leg_r_1": "thigh_r", "leg_r_2": "calf_r", "leg_r_3": "foot_r"}

var by := ""
var world: World
var guest: Guest
## Who does it, in a coat and out of it. Null for the lodger.
var view: GuestView
## The clerk: still on their feet, or a doll.
var clerk: ClerkView
var body: Body
var doll: Doll
## Where the clerk stands and which way they face, and the same for whoever does it.
var at := Vector3()
var heading := 0.0
var from := Vector3()
var from_heading := 0.0
var from_speed := 0.0
var blood: Blood
var loose: Loose
## Seconds so far, and how long it is.
var t := 0.0
var secs := 7.0
## No shake and no jolts.
var still := false
## No quick changes of light.
var calm := false
var going := false
var ended := false
## Of the shop's electricity, 0 to 1.
var power := 1.0

var _beats: Array = []
var _tubes := PackedFloat32Array()
var _want := PackedFloat32Array()
var _rate := 12.0
var _key := SpotLight3D.new()
var _key_want := 0.0
var _cam := {}
var _cam_from := {}
var _cam_to := {}
var _cam_k := 1.0
var _cam_secs := 1.0
var _boxes: Array[AABB] = []
## The same, for looking past them.
var _hides: Array[AABB] = []
var _covers: Array = []
var _along: Array = []
var _falling: Array = []
## Joints of what they are that are held by hand: {bone: degrees, (nod down, turn to its left, lean to its
## right)}, counted from how it was built. reach() fills in arms.
var bends := {}
var _reaches := {}
var _gives := {}
## And how big: {bone: size}. 0 takes it away with all that hangs on it.
var sizes := {}
## Not a breath: whoever it is stays exactly as they are, but for bends and reach().
var hold := false
var _own_view := false
var _moving := 0.0
var _jolt := 0.0
var _quiet := false
var _rng := RandomNumberGenerator.new()


static func make(by_: String, world_: World, guest_: Guest = null) -> KillScene:
	if not by_ in ALL or not ResourceLoader.exists("res://view/kills/%s.gd" % by_):
		by_ = "person"
	var k: KillScene = load("res://view/kills/%s.gd" % by_).new()
	k.by = by_
	k.world = world_
	k.guest = guest_
	k.name = "Kill" + k.by.to_pascal_case()
	if world_.kill:
		world_.kill.queue_free()
	world_.stage.world.add_child(k)
	world_.kill = k
	return k


## What these need besides whoever does it: World has it read in the background when a night begins.
static func files() -> PackedStringArray:
	var out := PackedStringArray()
	for m: String in ["remains", "manager", "lodger", "lodger_arm", "bird", "alan", "roots", "sprout"]:
		out.append("res://assets/models/creatures/%s.glb" % m)
	return out


func play() -> void:
	calm = world.calm
	still = still or world.confetti < 1.0
	_rng.seed = 4
	clerk = world.clerk
	_tubes.resize(world._glow.size())
	_tubes.fill(1.0)
	_want = _tubes.duplicate()
	for s: Dictionary in world._fittings.solids():
		_boxes.append(AABB(s.from, s.to - s.from))
	_boxes[0].size.y = DESK
	var dm := Shop.dims(world._save)
	blood = Blood.new(dm.w, dm.d, _boxes.duplicate())
	add_child(blood)
	loose = Loose.new()
	loose.walls = _boxes.duplicate()
	loose.room = Vector2(dm.w, dm.d)
	add_child(loose)
	# The walls are only in the way of the camera.
	_boxes.append(AABB(Vector3(-0.4, 0, -0.3), Vector3(0.35, 2.8, dm.d + 0.4)))
	_boxes.append(AABB(Vector3(-0.4, 0, -0.4), Vector3(dm.w + 0.5, 2.7, 0.3)))
	# A hair smaller, because people stand against it. What is thinner than that hair stays as it is.
	for b in _boxes:
		_hides.append(b.grow(-0.02) if b.get_shortest_axis_size() > 0.05 else b)
	_key.light_color = Color("#ffe9c4")
	_key.spot_angle = 30.0
	_key.spot_range = 5.0
	_key.spot_attenuation = 0.9
	_key.spot_angle_attenuation = 0.5
	_key.rotation_degrees = Vector3(-90, 0, 0)
	_key.light_energy = 0.0
	_key.light_cull_mask = Stage.BOTH | Stage.ABOVE
	_key.shadow_enabled = true
	_key.shadow_opacity = 0.8
	_key.shadow_blur = 1.2
	_key.visible = false
	add_child(_key)
	_cam = _camera_now()
	_cam_to = _cam.duplicate()
	if clerk:
		body = clerk.body
		at = clerk.place
		heading = body.rotation.y
		body.stop()
		body.loop("idle")
		for n in clerk.let_go(loose):
			n.set_meta("held", true)
			loose.drop(n, Vector3(sin(heading), 0.6, cos(heading)) * 0.5, Vector3(1.5, 0, 0.7), 4.0, 0.15)
	_meet()
	going = true
	_begin()
	_beats.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])


## The end, now. What is left goes on unheard while the picture goes dark.
func skip() -> void:
	if not going or ended:
		return
	_quiet = true
	ended = true
	over.emit()


## World.update() calls this, with the time that has passed in the shop.
func tick(dt: float) -> void:
	if not going or dt <= 0.0:
		return
	t += dt
	while _beats and _beats[0][0] <= t:
		var b: Array = _beats.pop_front()
		b[1].call()
	_frame(dt)
	_fall()
	if body and is_instance_valid(body):
		if doll:
			doll.tick(dt)
			for arm: String in _gives:
				_arm_to(body.skeleton, arm, _gives[arm])
		else:
			body.position = at
			body.turn_to(heading)
			body.move(_moving)
			body.advance(dt)
	if view and is_instance_valid(view) and not view.is_queued_for_deletion():
		_guest(dt)
		_bend()
	_step_back(dt)
	blood.tick(dt)
	loose.tick(dt)
	for c: Array in _covers:
		if c[3] != c[2]:
			c[2] = move_toward(c[2], c[3], dt * c[4])
			c[1].set_shader_parameter("amount", c[2])
	for a: Array in _along:
		if is_instance_valid(a[1]):
			a[0].set_shader_parameter("space", Projection((a[1] as Node3D).global_transform.affine_inverse()))
	_light(dt)
	_cam_k = minf(1.0, _cam_k + dt / _cam_secs)
	_jolt = maxf(0.0, _jolt - dt * 1.9)
	if t >= secs and not ended:
		ended = true
		over.emit()


# ------------------------------------------------------------------ for the scenes: each overrides these two

func _begin() -> void:
	pass


func _frame(_dt: float) -> void:
	pass


# ------------------------------------------------------------------ and uses these

## Do this at that second.
func beat(when: float, what: Callable) -> void:
	_beats.append([when, what])
	if going:
		_beats.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])


func mark(what: String) -> void:
	if not _quiet:
		marked.emit(what)


func say(text: String, who: Vector3) -> void:
	if not _quiet:
		said.emit(text, who)


## How far we are from one second to another, 0 to 1. soft(): the same without corners.
func span(a: float, b: float) -> float:
	return clampf((t - a) / maxf(0.001, b - a), 0.0, 1.0)


func soft(a: float, b: float) -> float:
	return smoothstep(a, b, t)


## Something heavy has happened.
func knock(much: float) -> void:
	if not still and not _quiet:
		world.stage.shake(much)


## A doll from here on.
func limp(pose: Variant = null, secs_ := 0.3) -> void:
	if not doll:
		body.stop()
		doll = Doll.new(body)
	if pose != null:
		doll.to(pose, secs_)


## Lay something over somebody or something (cover.gdshader). Comes to `much` in so many seconds. Returns its
## material. What is laid on a Body goes along with it; `from` is given in the world all the same.
func cover(on: Node, kind: String, much := 1.0, secs_ := 0.5, more := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = COVER
	m.set_shader_parameter("kind", KINDS[kind])
	m.set_shader_parameter("amount", 0.0)
	for k: String in more:
		m.set_shader_parameter(k, more[k])
	if kind == "blood":
		m.set_shader_parameter("colour", Color("#6e0b0b"))
		m.set_shader_parameter("second", Color("#45060a"))
	if on is Body or more.get("along", false):
		_along.append([m, on])
		var into := (on as Node3D).global_transform.affine_inverse()
		m.set_shader_parameter("space", Projection(into))
		m.set_shader_parameter("from", into * (more.get("from", (on as Node3D).global_position) as Vector3))
	var which: Array[Node] = on.find_children("*", "GeometryInstance3D", true, false)
	if on is GeometryInstance3D:
		which.append(on)
	for g: GeometryInstance3D in which:
		# What the floor alone shows has no business with it.
		if g.layers & (Stage.BOTH | Stage.ABOVE):
			_covers.append([g, m, 0.0, much, much / maxf(0.01, secs_), g.material_overlay])
			g.material_overlay = m
	return m


## Everything near here gets its share: the counter, the goods, the wall, whoever stands by.
func splash(where: Vector3, far := 1.6, much := 0.9) -> void:
	var near: Array[Node] = []
	for s: Dictionary in world._fittings.solids():
		var b := AABB(s.from, s.to - s.from).grow(far)
		if s.get("node") and b.has_point(where):
			near.append(s.node)
	for n in near:
		cover(n, "blood", much, 0.08, {from = where, reach = far})


## A tube's level, for World.
func tube(i: int) -> float:
	return _tubes[i] if i < _tubes.size() else 1.0


## Which tube hangs nearest to a place.
func lamp_near(p: Vector3) -> int:
	var spots: Array = world.stage.lamps.spots
	var best := 0
	for i in spots.size():
		if Vector2(p.x, p.z).distance_to(spots[i]) < Vector2(p.x, p.z).distance_to(spots[best]):
			best = i
	return best


## One tube, or with -1 all of them, to this level. Calm: always slowly.
func lamp(i: int, level: float, rate := 14.0) -> void:
	_rate = minf(rate, 2.2) if calm else rate
	for k in _want.size():
		if i < 0 or i == k:
			_want[k] = level


## A light of its own over a place: what everybody is to look at. 0 is out.
func key(where: Vector3, strength := 3.0, colour := "#ffe9c4", wide := 30.0) -> void:
	if strength > 0.0:
		_key.position = where + Vector3(0, 3.0 - where.y, 0)
		_key.light_color = Color(colour)
		_key.spot_angle = wide
	_key_want = strength


func _light(dt: float) -> void:
	for i in _tubes.size():
		_tubes[i] = lerpf(_tubes[i], _want[i], 1.0 - exp(-_rate * dt))
	_key.light_energy = lerpf(_key.light_energy, _key_want, 1.0 - exp(-(3.0 if calm else 12.0) * dt))
	_key.visible = _key.light_energy > 0.02


# ------------------------------------------------------------------ the camera

func _camera_now() -> Dictionary:
	var s := world.stage
	var p: Dictionary = s._pose.duplicate()
	p.target = (p.target as Vector3) + (s._basis.x * s._pan.x + s._basis.y * s._pan.y) * s._unit
	return p


## Where the camera wants to be now: for Stage.go(), at once.
func shot() -> Dictionary:
	if _cam_to.is_empty():
		return _camera_now()
	var k := _cam_k * _cam_k * (3.0 - 2.0 * _cam_k)
	if _cam_from:
		_cam = {
			target = (_cam_from.target as Vector3).lerp(_cam_to.target, k),
			yaw = rad_to_deg(lerp_angle(deg_to_rad(_cam_from.yaw), deg_to_rad(_cam_to.yaw), k)),
			pitch = lerpf(_cam_from.pitch, _cam_to.pitch, k),
			view = lerpf(_cam_from.view, _cam_to.view, k),
		}
	return _cam


## The yaw from which the clerk and whoever stands there are side by side, or as near to it as we may go.
func side_on(p: Vector3, most := 48.0) -> float:
	var yaw := rad_to_deg(atan2(p.z - at.z, at.x - p.x))
	var off := wrapf(yaw - 28.0, -180.0, 180.0)
	if absf(off) > 90.0:
		off = wrapf(off + 180.0, -180.0, 180.0)
	return 28.0 + clampf(off, -most, most)


## Look at this place, so many tiles high. Yaw and pitch: where nothing stands in the way, near these.
func look(target: Vector3, high := 3.4, secs_ := 0.8, yaw := 28.0, pitch := 33.0, must: Array = []) -> void:
	_cam_from = shot().duplicate()
	var points := must if must else [target + Vector3(0, -0.4, 0), target, target + Vector3(0, 0.5, 0)]
	_cam_to = _clear(target, points, high, yaw, pitch)
	_cam_k = 0.0
	_cam_secs = maxf(0.01, secs_)


func _clear(target: Vector3, points: Array, high: float, yaw: float, pitch: float) -> Dictionary:
	var best := {}
	var least := INF
	for y: float in [yaw, yaw - 14.0, yaw + 14.0, yaw - 26.0, yaw + 26.0]:
		for p: float in [pitch, pitch + 8.0, pitch + 17.0, pitch + 27.0]:
			if p > 66.0:
				continue
			var a := deg_to_rad(y)
			var b := deg_to_rad(p)
			var eye := target + Vector3(sin(a) * cos(b), sin(b), cos(a) * cos(b)) * high / 2.0 / tan(deg_to_rad(Stage.FOV / 2.0))
			var bad := absf(y - yaw) / 60.0 + absf(p - pitch) / 40.0
			for q: Vector3 in points:
				for x in _hides:
					if x.intersects_segment(q, eye) != null:
						bad += 3.0 / points.size()
						break
			if bad < least:
				least = bad
				best = {target = target, yaw = y, pitch = p, view = high}
	return best


# ------------------------------------------------------------------ whoever does it

## Take over the guest's view, or make somebody of that kind and stand them where a customer stands.
func _meet() -> void:
	if by == "lodger":
		return
	view = world.guest(guest) if guest else null
	if not view:
		var g := Guest.new()
		g.id = -7
		g.species = by
		g.seed = 3
		g.state = "waiting"
		var p := _before_the_counter() if at.x < 1.3 else spot(1.5)
		g.x = p.x
		g.z = p.z
		g.heading = atan2(at.x - p.x, at.z - p.z)
		guest = g
		view = GuestView.new()
		add_child(view)
		view.meet(g, world)
		view.visible = true
		view.was = Vector2(g.x, g.z)
		_own_view = true
		for b in view._bodies():
			b.turn_to(g.heading, true)
	from = Vector3(guest.x, 0, guest.z) if _own_view else view.place
	from_heading = guest.heading
	view.place = from


func owns(v: GuestView) -> bool:
	return v == view


func _before_the_counter() -> Vector3:
	return Vector3(2.45, 0, clampf(at.z, 1.8, Shop.dims(world._save).d - 1.5))


## The guest as the scene has them: from, from_heading, from_speed, and view.lift and view.shape as ever.
func _guest(dt: float) -> void:
	view.place = from
	if hold:
		for b in view._bodies():
			b.position = from
			b.turn_to(from_heading, true)
		view.truth.get_parent_node_3d().transform = Transform3D(view.shape, from + view.lift - view.shape * from)
	else:
		view._move(from_heading, from_speed, dt)
	if view._cloth:
		view._cloth.tick(dt)


## The coat comes off by itself, and what it was is there above the floor for everybody to see.
func unmask(throw := 2.5) -> void:
	if view.truth == view.coat or view.bare:
		return
	view.bare = true
	view.coat.get_parent_node_3d().visible = false
	view._see()
	var cloth: Array = GuestView.Looks.CLOTH.get(view.look.kind, ["#4f585c", "#8b9496"])
	if view._cloth:
		view._cloth.queue_free()
	view._cloth = GuestView.Cloth.new(cloth[0], cloth[1])
	view.add_child(view._cloth)
	view._cloth.throw(from, from_heading, throw)


func _bend() -> void:
	if not bends and not _reaches and not sizes:
		return
	var s := view.truth.skeleton
	for b: String in sizes:
		if _bone(s, b) >= 0:
			s.set_bone_pose_scale(_bone(s, b), Vector3.ONE * maxf(0.001, sizes[b]))
	for b: String in bends:
		var i := _bone(s, b)
		if i < 0:
			continue
		var p := s.get_bone_parent(i)
		var up := s.get_bone_global_rest(p).basis.get_rotation_quaternion() if p >= 0 else Quaternion()
		var e: Vector3 = bends[b] * PI / 180.0
		var q := Quaternion(Vector3.UP, e.y) * Quaternion(Vector3.RIGHT, e.x) * Quaternion(Vector3.BACK, e.z)
		s.set_bone_pose_rotation(i, up.inverse() * q * up * s.get_bone_rest(i).basis.get_rotation_quaternion())
	for arm: String in _reaches:
		_arm_to(s, arm, _reaches[arm])


## Put the end of one of its arms there, in the world. `arm`: "arm_l", "arm_r", "leg_l" … `pole`: where its
## elbow goes, as it stands. Every frame, or until let_arm().
func reach(arm: String, to: Vector3, pole := Vector3(0, -1, -0.3), much := 1.0) -> void:
	_reaches[arm] = [to, pole, much]


## The same for the clerk, once they are a doll: this hand there, and no arguing.
func give(arm: String, to: Vector3, pole := Vector3(0.3, -1, -0.3), much := 1.0) -> void:
	_gives[arm] = [to, pole, much]


static func _bone(s: Skeleton3D, name_: String) -> int:
	var i := s.find_bone(name_)
	return i if i >= 0 or not HUMAN.has(name_) else s.find_bone(HUMAN[name_])


func let_arm(arm: String) -> void:
	_reaches.erase(arm)


func _arm_to(s: Skeleton3D, arm: String, r: Array) -> void:
	var a := _bone(s, arm + "_1")
	var b := _bone(s, arm + "_2")
	var c := _bone(s, arm + "_3")
	if a < 0 or b < 0 or c < 0:
		return
	var p := s.get_bone_parent(a)
	var from_ := s.get_bone_global_pose(p) * s.get_bone_rest(a).origin if p >= 0 else s.get_bone_rest(a).origin
	var ra := s.get_bone_global_rest(a).origin
	var rb := s.get_bone_global_rest(b).origin
	var rc := s.get_bone_global_rest(c).origin
	var l1 := ra.distance_to(rb)
	var l2 := rb.distance_to(rc)
	var to := s.global_transform.affine_inverse() * (r[0] as Vector3)
	var d := to - from_
	var l := clampf(d.length(), absf(l1 - l2) + 0.01, l1 + l2 - 0.005)
	d = d.normalized()
	var k := (l1 * l1 - l2 * l2 + l * l) / (2.0 * l)
	var pole: Vector3 = r[1]
	pole.x *= 1.0 if ra.x >= 0.0 else -1.0
	var out := (pole - d * pole.dot(d)).normalized()
	var elbow := from_ + d * k + out * sqrt(maxf(0.0, l1 * l1 - k * k))
	var end := from_ + d * l
	for q: Array in [[a, p, rb - ra, elbow - from_], [b, a, rc - rb, end - elbow]]:
		var up := s.get_bone_global_pose(q[1]).basis.get_rotation_quaternion() if q[1] >= 0 else Quaternion()
		var rest := s.get_bone_global_rest(q[1]).basis.get_rotation_quaternion() if q[1] >= 0 else Quaternion()
		var was := (rest.inverse() * (q[2] as Vector3)).normalized()
		var now := (up.inverse() * (q[3] as Vector3)).normalized()
		var pose := Quaternion(was, now) * s.get_bone_rest(q[0]).basis.get_rotation_quaternion()
		s.set_bone_pose_rotation(q[0], s.get_bone_pose_rotation(q[0]).slerp(pose, r[2]))


## With this joint to that place, all of them: what the legs cannot do. Every frame; k 0 is where they stand.
func lunge(bone: String, to: Vector3, k: float) -> void:
	view.lift = (to - (joint(bone) - view.lift)) * k


## The direction we look from.
func to_us() -> Vector3:
	var y := deg_to_rad(_cam_to.yaw)
	var p := deg_to_rad(_cam_to.pitch)
	return Vector3(sin(y) * cos(p), sin(p), cos(y) * cos(p))


## Where a joint of theirs is now.
func joint(bone: String) -> Vector3:
	var s := view.truth.skeleton
	var i := _bone(s, bone)
	return s.global_transform * s.get_bone_global_pose(i).origin if i >= 0 else from + Vector3.UP


## Where they can stand so close to the clerk: on the floor on their own side, or up on the counter if that is
## what is between the two.
func perch(far := 0.8) -> Vector3:
	var d := from - at
	d.y = 0.0
	d = d.normalized() if d.length() > 0.1 else Vector3(1, 0, 0)
	var p := at + d * far
	p.y = top(p)
	if p.y > 0.0 and p.y != DESK:
		# Not in a freezer and not on a shelf. Next to the clerk there is room.
		return beside(far + 0.12)
	if p.y == DESK:
		p.x = clampf(p.x, _boxes[0].position.x + 0.2, _boxes[0].end.x - 0.15)
	return p


## Right beside the clerk, on the side away from us: whoever stands there shows us their face, and the clerk
## is in front of them.
func beside(far := 0.85) -> Vector3:
	var dm := Shop.dims(world._save)
	var g := Shop.build_grid(world._save)
	var best := at + Vector3(0, 0, -far)
	var most := -INF
	for i in 16:
		var d := Vector3(sin(TAU * i / 16.0), 0, cos(TAU * i / 16.0))
		var p := at + d * far
		if p.x < 0.35 or p.z < 0.35 or p.x > dm.w - 0.35 or p.z > dm.d - 0.35 or g.cells[int(p.z) * dm.w + int(p.x)] == 1:
			continue
		var good := -d.dot(Vector3(0.47, 0, 0.88)) + 0.25 * d.dot((from - at).normalized())
		for b in _boxes:
			if b.grow(0.3).has_point(Vector3(p.x, 0.5, p.z)):
				good -= 0.3 if not b.grow(0.16).has_point(Vector3(p.x, 0.5, p.z)) else 1.2
		if good > most:
			most = good
			best = p
	return best


## From where the clerk stands along the free floor, so far at most, and towards us if that can be: where
## something runs to, or falls.
func free_way(most_far := 2.3) -> Vector2:
	var g := Shop.build_grid(world._save)
	var dm := Shop.dims(world._save)
	var best := Vector2(at.x, at.z + 1.0)
	var most := -INF
	for i in 16:
		var d := Vector2(sin(TAU * i / 16.0), cos(TAU * i / 16.0))
		var far := 0.0
		while far < most_far:
			var c := Vector2(at.x, at.z) + d * (far + 0.2)
			if c.x < 0.1 or c.y < 0.1 or c.x > dm.w - 0.1 or c.y > dm.d - 0.1 or g.cells[int(c.y) * dm.w + int(c.x)] == 1:
				break
			far += 0.2
		var good := far + 0.5 * d.dot(Vector2(0.3, 0.95))
		if good > most:
			most = good
			best = Vector2(at.x, at.z) + d * far
	return best


## What one stands on there: the floor, or something low enough to get up on.
func top(p: Vector3) -> float:
	var y := 0.0
	for b in _boxes:
		if b.end.y < 1.2 and b.grow(0.04).has_point(Vector3(p.x, clampf(0.2, b.position.y, b.end.y), p.z)):
			y = maxf(y, b.end.y)
	return y


## Knees bent, by so much of a right angle. Gives back how much lower they stand then.
func crouch(k: float) -> float:
	var s := view.truth.skeleton
	var h := s.find_bone("leg_l_1")
	var n := s.find_bone("leg_l_2")
	if h < 0 or n < 0:
		return 0.0
	for side: String in ["l", "r"]:
		bends["leg_%s_1" % side] = Vector3(-90.0 * k, 0, 0)
		bends["leg_%s_2" % side] = Vector3(90.0 * k, 0, 0)
	return (s.get_bone_global_rest(h).origin.y - s.get_bone_global_rest(n).origin.y) * (1.0 - cos(k * PI * 0.5))


## Over there in one leap. Call it every frame, k from 0 to 1. view.lift.y carries the height.
func leap(a: Vector3, b: Vector3, k: float, high := 0.6) -> void:
	var e := k * k * (3.0 - 2.0 * k)
	from = Vector3(lerpf(a.x, b.x, e), 0.0, lerpf(a.z, b.z, e))
	view.lift.y = lerpf(a.y, b.y, e) + high * sin(k * PI)


## A free place so far from the clerk, as good as can be had: on the guest's side if there is one, and not
## between the clerk and the camera.
func spot(far: float) -> Vector3:
	var dm := Shop.dims(world._save)
	var g := Shop.build_grid(world._save)
	var best := at + Vector3(0, 0, -far)
	var most := -INF
	for i in 16:
		var a := TAU * i / 16.0
		for f: float in [1.0, 0.85, 1.15]:
			var p := at + Vector3(sin(a), 0, cos(a)) * far * f
			if p.x < 0.3 or p.z < 0.3 or p.x > dm.w - 0.3 or p.z > dm.d - 0.3:
				continue
			if g.cells[int(p.z) * dm.w + int(p.x)] == 1:
				continue
			var good := -absf(f - 1.0)
			# The camera looks from the south-east: beside the clerk is best, in front of them worst.
			good -= 0.8 * maxf(0.0, Vector2(sin(a), cos(a)).dot(Vector2(0.47, 0.88)))
			if view:
				good += 0.5 * (p - at).normalized().dot((from - at).normalized())
			if good > most:
				most = good
				best = p
	return best


## The apron comes down where they stood, with nobody in it. It takes so long to fall.
func drop_apron(after := 0.0, where: Variant = null, secs_ := 0.5) -> Node3D:
	var a := Carve.apron(body, Carve.FLAT)
	var worn := Carve.apron(body, Carve.WORN)
	var p: Vector3 = where if where != null else at
	for n: Node3D in [a, worn]:
		add_child(n)
		n.position = p
		n.rotation.y = heading
		n.visible = false
		cover(n, "blood", 1.0, 0.01, {from = p + Vector3(0, 0.7, 0), reach = 1.5})
	_falling.append([worn, a, t + after, secs_, p])
	return a


func _fall() -> void:
	for f: Array in _falling:
		var k: float = (t - f[2]) / f[3]
		if k < 0.0:
			f[0].visible = true
			continue
		# First it still has their shape, then it is only cloth.
		f[0].visible = k < 0.62
		f[1].visible = k >= 0.62
		if k < 0.62:
			f[0].scale = Vector3(1.0 + 0.25 * k, maxf(0.06, 1.0 - 1.4 * k * k - 0.15 * k), 1.0 + 0.5 * k)
		elif k < 1.4:
			f[1].scale = Vector3(1.0, 1.0 + 5.0 * maxf(0.0, 1.0 - k), 1.0)
		elif not f[1].has_meta("lies"):
			f[1].set_meta("lies", true)
			f[1].scale = Vector3.ONE
			mark("apron")
	_falling = _falling.filter(func(f: Array) -> bool: return not f[1].has_meta("lies"))


## Whoever else is in the shop wants no part of it: they get out of the way, and go on looking.
func _step_back(dt: float) -> void:
	var g := PackedByteArray()
	var dm := Shop.dims(world._save)
	for v: GuestView in world._views.values():
		if v == view or not v.visible or v.is_queued_for_deletion():
			continue
		var p := Vector2(v.guest.x, v.guest.z)
		var off := p - Vector2(at.x, at.z)
		if off.length() > ROOM:
			if v.get_meta("stepping", false):
				v.guest.speed = 0.0
				v.set_meta("stepping", false)
			continue
		if g.is_empty():
			g = Shop.build_grid(world._save).cells
		off = off.normalized() if off.length() > 0.05 else Vector2(0.3, 1).normalized()
		for turn: float in [0.0, 0.6, -0.6, 1.2, -1.2]:
			var to := p + off.rotated(turn) * dt * 1.2
			var ahead := p + off.rotated(turn) * 0.3
			if ahead.x < 0.2 or ahead.y < 0.2 or ahead.x > dm.w - 0.2 or ahead.y > dm.d - 0.2 or g[int(ahead.y) * dm.w + int(ahead.x)] == 1:
				continue
			v.guest.x = to.x
			v.guest.z = to.y
			v.was = to
			v.guest.speed = 1.2
			v.guest.heading = atan2(at.x - to.x, at.z - to.y)
			v.set_meta("stepping", true)
			break


func face_to(p: Vector3, q: Vector3) -> float:
	return atan2(q.x - p.x, q.z - p.z)


# ------------------------------------------------------------------ the end

## As if nothing had been.
func _exit_tree() -> void:
	for c: Array in _covers:
		if is_instance_valid(c[0]):
			c[0].material_overlay = c[5]
	if world and world.kill == self:
		world.kill = null
		world._show_floor(world._grime) if world._grime else null
