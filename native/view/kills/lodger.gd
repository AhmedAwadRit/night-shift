extends KillScene
# You stood on its stain too long. Up it reaches, and down you go; and after that it is very clean there.

const Limb := preload("res://view/kills/limb.gd")
const Figure := preload("res://view/guests/lodger_view.gd")
const HOLE := preload("res://view/kills/hole.gdshader")
const UP := Vector3(0, 0.78, 0)      ## from their feet to their hips

var figure: Figure
var hole := MeshInstance3D.new()
var water := ShaderMaterial.new()
var way := Vector3(0, 0, 1)
var mop: Node3D
var _arms: Array[Limb] = []
var _r := 0.0
var _red := 0.0
var _bubbles := 0.0
var _mop_at := Vector3()
var _tips := Transform3D()
var _sunk := false


func _begin() -> void:
	secs = 8.0
	way = _room_to_fall()
	_take_the_mop()
	water.shader = HOLE
	water.set_shader_parameter("middle", at)
	water.render_priority = 1
	var q := QuadMesh.new()
	q.orientation = PlaneMesh.FACE_Y
	q.size = Vector2(2.4, 2.4)
	hole.mesh = q
	hole.material_override = water
	hole.layers = Stage.ABOVE
	hole.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hole.position = at + Vector3(0, 0.014, 0)
	hole.visible = false
	add_child(hole)
	figure = Figure.new()
	figure.world = world
	add_child(figure)
	figure.stand(at, face_to(at, at + way), 1.0)
	look(at + way * 0.35 + Vector3(0, 0.55, 0), 2.9, 0.8, 24.0, 40.0, [at + Vector3(0, 0.05, 0), at + way * 0.8 + Vector3(0, 0.1, 0), at + Vector3(0, 1.2, 0)])
	beat(0.05, func() -> void:
		mark("stain")
		hole.visible = true
		body.look(at + way * 0.3, 2.0)
		body.mood("worried")
		var n := lamp_near(at)
		for i in _tubes.size():
			lamp(i, 0.5 if i == n else 0.35, 6.0)
		key(at + way * 0.5, 1.5, "#dff0e0", 34.0))
	beat(0.5, _hands)
	beat(0.95, func() -> void:
		mark("hands")
		limp("dread", 0.2)
		body.face("wide", "o"))
	beat(1.22, func() -> void:
		mark("grab")
		knock(0.2))
	beat(1.5, func() -> void:
		mark("pull")
		limp("down", 0.34)
		doll.face("wide", "o"))
	beat(1.88, func() -> void:
		mark("fall")
		knock(0.35)
		blood.splat(Vector2(at.x + way.x * 1.62, at.z + way.z * 1.62), Vector2(way.x, way.z) * 3.0, 0.07))
	for i in 3:
		beat(2.35 + 0.62 * i, func() -> void:
			mark("scrape")
			knock(0.1))
	beat(2.4, func() -> void:
		var s := Vector2(-way.z, way.x)
		var a := Vector2(at.x + way.x * 1.72, at.z + way.z * 1.72)
		var b := Vector2(at.x + way.x * 0.5, at.z + way.z * 0.5)
		for k: float in [-1.0, 1.0]:
			for f in 3:
				blood.drag(a + s * (0.20 * k + 0.065 * (f - 1)), b + s * (0.22 * k + 0.07 * (f - 1)), 0.012, 1.9, 1.0, 0.12 * f))
	beat(3.7, func() -> void:
		mark("bite")
		blood.spurt(at + Vector3(0, 0.1, 0), Vector3(0, 1, 0) + way * 0.2, 70, 3.0, 0.7)
		cover(body, "blood", 1.2, 0.2, {from = at + Vector3(0, 0.05, 0), reach = 1.2})
		splash(at + Vector3(0, 0.3, 0), 1.3)
		knock(0.3))
	beat(4.3, func() -> void:
		mark("bite")
		blood.spurt(at + Vector3(0, 0.05, 0), Vector3(0, 1, 0) - way * 0.1, 50, 2.5, 0.8))
	beat(4.75, func() -> void:
		_sunk = true
		clerk.visible = false
		mark("gurgle")
		look(at + way * 0.2 + Vector3(0, 0.25, 0), 2.8, 1.2, 16.0, 50.0, [at + Vector3(0, 0.05, 0), at + way * 0.7 + Vector3(0, 0.05, 0)]))
	beat(6.0, func() -> void:
		mark("clean")
		_wash()
		blood.gone(Vector2(at.x + way.x * 0.7, at.z + way.z * 0.7), 2.1, 0.7)
		lamp(-1, 1.0, 3.0)
		key(at, 1.0, "#f4f8ee", 40.0))
	beat(6.95, func() -> void:
		if mop:
			_tips = mop.global_transform
			beat(7.5, func() -> void:
				mark("mop")
				knock(0.12)))


## Where there is a body's length of floor, and we can see it: towards the camera rather than away from it.
func _room_to_fall() -> Vector3:
	var g := Shop.build_grid(world._save)
	var dm := Shop.dims(world._save)
	var best := Vector3(0, 0, 1)
	var most := -INF
	for i in 16:
		var d := Vector3(sin(TAU * i / 16.0), 0, cos(TAU * i / 16.0))
		var good := 0.35 * d.dot(Vector3(0.6, 0, 0.8))
		for s in range(1, 9):
			var c := at + d * 0.24 * s
			if c.x < 0.2 or c.z < 0.2 or c.x > dm.w - 0.2 or c.z > dm.d - 0.2 or g.cells[int(c.z) * dm.w + int(c.x)] == 1:
				good -= 0.6
		if good > most:
			most = good
			best = d
	return best


## It was in their hands. It stays where it is, upright, as if nothing was the matter.
func _take_the_mop() -> void:
	for o in loose.all:
		if o.node.get_meta("mop", false):
			mop = o.node
			loose.all.erase(o)
			break
	if not mop:
		return
	# Behind them, as we see it, or it would stand in the picture.
	var g := Shop.build_grid(world._save)
	var dm := Shop.dims(world._save)
	var most := -INF
	for i in 16:
		var d := Vector3(sin(TAU * i / 16.0), 0, cos(TAU * i / 16.0))
		var c := at + d * 0.85
		if c.x < 0.25 or c.z < 0.25 or c.x > dm.w - 0.25 or c.z > dm.d - 0.25 or g.cells[int(c.z) * dm.w + int(c.x)] == 1:
			continue
		var good := -d.dot(Vector3(0.42, 0, 0.9)) - 0.8 * maxf(0.0, d.dot(way))
		if good > most:
			most = good
			_mop_at = c


func _hands() -> void:
	for k: float in [-1.0, 1.0]:
		var a := Limb.new("lodger_arm")
		a.size = 0.52
		Carve.dress(a)
		add_child(a)
		_arms.append(a)
	mark("creak")


## Where an ankle is, and the hand that has it.
func _ankle(i: int) -> Vector3:
	if doll:
		return doll.at("foot_l" if i == 1 else "foot_r")
	var side := Vector3(cos(heading), 0, -sin(heading))
	return at + side * (0.1 if i == 1 else -0.1) + Vector3(0, 0.1, 0)


func _frame(dt: float) -> void:
	_r = 0.62 * soft(0.05, 0.9) * (1.0 - 0.0 * t)
	if t > 5.6:
		_r = 0.62 * (1.0 - soft(5.6, 6.35))
	_red = soft(3.6, 4.6)
	water.set_shader_parameter("r", _r)
	water.set_shader_parameter("red", _red)
	water.set_shader_parameter("now", t)
	water.set_shader_parameter("boil", soft(4.5, 4.9) * (1.0 - soft(5.5, 5.9)))
	heading = lerp_angle(heading, face_to(at, at + way), 1.0 - exp(-dt * (7.0 if t > 0.5 else 0.0)))
	if t > 4.75 and t < 5.6:
		_bubbles -= dt
		if _bubbles <= 0.0:
			_bubbles = 0.07
			var p := at + Vector3(_rng.randf_range(-0.35, 0.35), 0.03, _rng.randf_range(-0.35, 0.35))
			blood.spurt(p, Vector3.UP, 5, 1.5, 0.5, 0.035)
	_fall_and_go()
	for i in _arms.size():
		_arm(i, _arms[i])
	if mop and t < 6.95:
		mop.global_position = mop.global_position.lerp(Vector3(_mop_at.x, mop.global_position.y, _mop_at.z), 1.0 - exp(-dt * 14.0))
		var b := mop.global_basis.orthonormalized()
		var axis := b.y.cross(Vector3.UP)
		if axis.length() > 0.001:
			mop.global_basis = Basis(axis.normalized(), minf(axis.length(), dt * 9.0)) * b
		var low := INF
		var box := Loose._own_box(mop)
		for e in 8:
			low = minf(low, (mop.global_transform * box.get_endpoint(e)).y)
		mop.global_position.y -= low * (1.0 - exp(-dt * 14.0))
	elif mop:
		# About the end it stands on, away from us.
		var k := pow(span(6.95, 7.5), 2.0) * 86.0 - 5.0 * sin(span(7.5, 7.75) * PI)
		var foot := Vector3(_tips.origin.x, 0.0, _tips.origin.z)
		mop.global_transform = Transform3D(Basis(Vector3.UP.cross(_mop_at - at + Vector3(0.01, 0, 0)).normalized(), deg_to_rad(k)), foot) * Transform3D(Basis(), -foot) * _tips
	figure.still(dt)
	if t > 5.9:
		# It goes back to its room with what it has.
		figure.position.y = 2.6 * pow(span(5.9, 7.9), 1.5)
		figure.close = 1.0 - soft(5.9, 6.9)


func _fall_and_go() -> void:
	if not doll or _sunk:
		return
	var tip := 86.0 * pow(span(1.5, 1.88), 1.7)
	# Three pulls: each goes a little further than the last, and in between they hold on.
	var gone := 0.0
	for i in 3:
		gone += smoothstep(0.0, 1.0, span(2.35 + 0.62 * i, 2.72 + 0.62 * i)) / 3.0
	var hips := UP.rotated(Vector3.UP.cross(way).normalized(), deg_to_rad(tip)) + Vector3(0, 0.10 * soft(1.6, 1.88), 0)
	var ahead := 0.78 - 0.72 * minf(1.0, gone * 1.25)
	if t > 1.88:
		hips = way * ahead + Vector3(0, hips.y, 0)
	var down := smoothstep(0.0, 1.0, span(3.62, 4.7))
	tip = lerpf(tip, 16.0, down)
	hips.y -= 1.62 * down * down + 0.10 * gone
	var turn := Basis(Vector3.UP.cross(way).normalized(), deg_to_rad(tip)) * Basis(Vector3.UP, heading)
	body.global_transform = Transform3D(turn, at + hips - turn * UP)
	# What no longer fits on the floor hangs down into it.
	var bend := rad_to_deg(acos(clampf(ahead / 0.78, 0.0, 1.0))) * (1.0 - down) if t > 1.88 else 0.0
	var claw := sin(t * 15.0) * soft(2.0, 2.3)
	doll.more = {
		thigh = [Vector3(bend, 0, 3), Vector3(bend * 0.8, 0, -3)],
		upperarm = [Vector3(8 * claw, 0, 0), Vector3(-8 * claw, 0, 0)],
		lowerarm = [Vector3(maxf(0, 16 * claw), 0, 0), Vector3(maxf(0, -16 * claw), 0, 0)],
		fingers = Vector3(20 + 20 * claw, 0, 0),
		head = Vector3(-14, 12 * claw, 0),
	}


func _arm(i: int, a: Limb) -> void:
	var k := -1.0 if i == 0 else 1.0
	var side := Vector3(way.z, 0, -way.x) * k
	# First by the ankles. Then it climbs: one hand on the back, the other on the neck.
	var climb := soft(2.55, 2.9) if i == 1 else soft(3.05, 3.4)
	var hold := _ankle(i) + side * 0.05
	if doll and climb > 0.0:
		var higher := doll.at("spine_02" if i == 1 else "neck_01") + Vector3(0, 0.10, 0) - side * 0.04
		hold = hold.lerp(higher, climb) + Vector3(0, 0.28 * sin(climb * PI), 0)
	hold.y = maxf(hold.y, -0.7)
	# Out behind the heels, over the top, and down on them.
	var root := at - way * 0.28 + side * 0.30
	var high := lerpf(0.52, 0.34, soft(1.4, 2.4)) * (1.0 - span(3.9, 4.7)) + minf(0.0, hold.y)
	var away := (hold - (root + Vector3(0, high, 0)))
	away.y = 0.0
	var wrist := hold - away.normalized() * 0.16 + Vector3(0, 0.10, 0)
	a.way = Limb.through([root + Vector3(0, -1.6, 0), root + Vector3(0, -0.3, 0), root.lerp(wrist, 0.25) + Vector3(0, high, 0), wrist], 0.4)
	a.begins = -9.0
	a.toward = (Vector3.DOWN * 0.5 - side).normalized() if t > 1.15 else Vector3.DOWN
	var l := a.long()
	var come := lerpf(1.1, l - 0.25, soft(0.5, 0.95))
	come = lerpf(come, l, pow(span(1.05, 1.22), 2.0))
	a.out = come if t < 4.9 else come - 1.4 * soft(4.9, 5.5)
	a.grip = lerpf(-0.3, 0.95, soft(1.16, 1.28)) if t > 0.95 else lerpf(0.5, -0.3, soft(0.6, 0.95))
	a.grip -= 0.9 * sin(climb * PI) + 0.35 * climb
	a.visible = t < 5.5
	a.lay()


## The cleanest spot in the shop.
func _wash() -> void:
	var g := world._grime
	if not g:
		return
	var b := g.data.duplicate()
	var per := float(g.w) / Shop.dims(world._save).w
	for z in g.h:
		for x in g.w:
			var d := Vector2(x / per - at.x - way.x * 0.4, z / per - at.z - way.z * 0.4).length()
			if d < 1.35:
				var i := (z * g.w + x) * 2
				b[i] = int(b[i] * smoothstep(1.1, 1.35, d))
				b[i + 1] = maxi(b[i + 1], int(170.0 * (1.0 - smoothstep(0.9, 1.35, d))))
	world.stage.set_grime(b, g.w, g.h)
