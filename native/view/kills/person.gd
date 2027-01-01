extends KillScene
# "I'd like to speak to the manager." It does not matter who says it: what comes is the manager.

const Limb := preload("res://view/kills/limb.gd")
const Props := preload("res://view/kills/props.gd")

var arm: Limb
var door := Vector3()
var _held := false
var _way_back := 0.0
var _spin := 0.0
var _apron: Node3D
var _hook := Vector3()
var _down := 0.0


func _begin() -> void:
	secs = 8.9
	var dm := Shop.dims(world._save)
	door = Vector3(0.0, 0.0, Shop.stock_z(dm.d))
	_hook = Vector3(0.03, 1.45, door.z - 1.3)
	from_heading = face_to(from, at)
	heading = face_to(at, from)
	body.mood("worried")
	body.look(from + Vector3(0, 1.45, 0), 2.0)
	view.coat.mood("neutral")
	look((at + from) * 0.5 + Vector3(0, 0.85, 0), 3.5, 1.0)
	beat(0.35, func() -> void:
		view.act("ask")
		for b in view._bodies():
			b.say(1.3)
		say("I'd like to speak to the manager.", view.anchor()))
	_lamps()
	beat(2.75, func() -> void:
		power = 0.0
		key(at, 1.1, "#a8d8c0", 34.0)
		mark("dark")
		heading = face_to(at, door)
		body.look(door + Vector3(0.1, 1.5, 0), 2.0)
		look((at + door) * 0.5 + Vector3(0.35, 0.8, 0.0), maxf(3.7, at.distance_to(door) * 1.05), 0.9, 34.0, 32.0))
	beat(3.05, func() -> void:
		world._shell.brush()
		mark("curtain"))
	beat(3.2, _reach)
	beat(3.75, func() -> void: limp("dread", 0.4))
	beat(3.5, func() -> void:
		body.face("wide", "o")
		heading = face_to(at, door))
	beat(4.85, _take)
	beat(5.15, func() -> void:
		mark("squeeze")
		blood.spurt(arm.held() + Vector3(0, 0.25, 0), Vector3(0.3, 1.0, 0.2), 90, 2.7, 0.9)
		splash(arm.held(), 1.5)
		cover(body, "blood", 1.25, 0.2, {from = arm.held() + Vector3(0.25, 0.1, 0.25), reach = 1.1})
		cover(arm, "blood", 1.0, 0.2, {from = arm.held() + Vector3(0.1, 0.4, 0.1), reach = 0.9})
		blood.drag(Vector2(at.x, at.z), Vector2(door.x + 0.1, door.z), 0.36, 0.55, 0.8, 0.2)
		doll.face("shut", "o")
		knock(0.3))
	beat(5.95, _gone)
	beat(7.35, _hang_up)
	beat(8.0, func() -> void:
		view.act("bye")
		for b in view._bodies():
			b.mood("happy")
			b.say(0.6)
		say("Thank you.", view.anchor()))


## One after the other, and the one over the curtain last.
func _lamps() -> void:
	var spots: Array = world.stage.lamps.spots
	var order := range(spots.size())
	var d := Vector2(door.x, door.z)
	order.sort_custom(func(a: int, b: int) -> bool: return d.distance_to(spots[a]) > d.distance_to(spots[b]))
	for i in order.size():
		beat(1.55 + 1.2 * i / maxf(1.0, order.size() - 1), func() -> void:
			lamp(order[i], 0.0, 30.0)
			mark("lamp"))


## The line it comes along: out of the door, and low if the way is free, else over everything.
func _reach() -> void:
	arm = Limb.new("manager")
	arm.begins = 0.42
	add_child(arm)
	var low := at.x < 1.3
	var chest := at + Vector3(0, 1.05, 0)
	var d := Vector3(at.x - 0.55, 0, at.z - door.z)
	d = d.normalized() if d.length() > 0.5 else Vector3.RIGHT
	# The wrist ends up behind them as seen from the hand, so that the fingers close round them.
	var wrist := chest - d * 0.46
	if low:
		arm.way = Limb.through([door + Vector3(-0.5, 1.2, 0), door + Vector3(0.16, 1.22, 0), Vector3(lerpf(0.5, at.x, 0.5), 1.45, lerpf(door.z, at.z, 0.35)), wrist], 0.42)
	else:
		arm.way = Limb.through([door + Vector3(-0.5, 1.2, 0), door + Vector3(0.2, 1.4, 0), door + Vector3(0.9, 2.2, 0).lerp(d * 0.9 + Vector3(0.2, 2.2, 0), 0.6), (door + at) * 0.5 + Vector3(0, 2.35, 0), wrist - d * 0.55 + Vector3(0, 0.75, 0), wrist], 0.42)
	# Palm towards us: we see what it has got hold of.
	arm.toward = d.cross(Vector3.UP) * (1.0 if d.cross(Vector3.UP).dot(Vector3(0.47, 0, 0.88)) < 0.0 else -1.0)
	arm.out = -0.9
	arm.lay()
	mark("creak")


func _take() -> void:
	_held = true
	limp("grip", 0.16)
	doll.face("wide", "o")
	mark("grab")
	knock(0.25)
	look(at.lerp(door, 0.15) + Vector3(0.1, 1.0, 0), 2.5, 0.35, 34.0, 32.0)
	key(at, 1.5, "#cfe8d8", 30.0)
	beat(5.32, func() -> void:
		look(at.lerp(door, 0.75) + Vector3(0.3, 0.85, 0), 3.0, 0.6, 38.0, 30.0)
		key(door + Vector3(0.6, 0, -0.4), 0.9, "#cfe8d8", 40.0))


func _gone() -> void:
	world._shell.brush()
	mark("curtain")
	clerk.visible = false
	arm.visible = false
	var z := door.z
	beat(6.2, func() -> void:
		mark("crunch")
		knock(0.4)
		blood.spurt(Vector3(0.08, 0.35, z), Vector3(1, 0.5, 0), 34, 3.2, 0.7))
	beat(6.25, func() -> void:
		blood.pool(Vector2(0.18, z), 0.62, 2.4, 1.0, 0.0, Vector2(1.5, 1.0))
		blood.pool(Vector2(0.75, z - 0.1), 0.42, 2.2, 0.9, 0.9, Vector2(1.6, 0.8)))
	beat(6.65, func() -> void:
		mark("crunch")
		world._shell.brush()
		blood.spurt(Vector3(0.08, 0.25, z + 0.1), Vector3(1, 0.3, -0.3), 26, 2.6, 0.7))
	look(door + Vector3(0.5, 0.75, -0.25), 2.9, 0.7, 40.0, 30.0)


## They are tidy about the uniform.
func _hang_up() -> void:
	_apron = Carve.apron(body, Carve.HUNG)
	add_child(_apron)
	cover(_apron, "blood", 1.1, 0.01, {from = door + Vector3(0.5, 1.0, 0.3), reach = 2.4})
	var h := Props.part("hook", Stage.ABOVE, false)
	h.transform = Transform3D(Basis(Vector3.UP, PI / 2.0), _hook) * Transform3D(Basis(), Vector3(-4.0, -1.5, 0))
	add_child(h)
	world._shell.brush()
	mark("apron")
	look(_hook + Vector3(0.45, -0.55, 0.45), 2.35, 0.6, 42.0, 28.0)
	key(_hook + Vector3(0.5, 0, 0.1), 1.3, "#dff0e4", 30.0)


func _frame(dt: float) -> void:
	if arm and arm.visible:
		world._shell.brush()
		var l := arm.long()
		var come := lerpf(-0.5, 0.45, soft(3.2, 3.6))
		come = lerpf(come, minf(l * 0.45, 1.5), soft(3.75, 4.35))
		come = lerpf(come, l, pow(span(4.55, 4.85), 2.2))
		if t > 5.3:
			come = lerpf(l, -1.1, pow(span(5.3, 5.98), 1.6))
		arm.out = come
		var open := soft(3.3, 3.6) * 0.45 * (1.0 - soft(3.7, 4.1))
		arm.grip = open if t < 4.5 else lerpf(-0.25, 1.0, soft(4.78, 4.92))
		if t < 4.7:
			# It feels its way, one finger after the other.
			for i in Limb.FINGERS.size():
				arm.fingers(Limb.FINGERS[i], arm.grip + 0.22 * sin(t * 7.0 - i * 0.9) * soft(3.4, 3.7) * (1.0 - soft(4.4, 4.6)))
		else:
			arm._own.clear()
		if t > 5.15:
			arm.grip += 0.1 * sin((t - 5.15) * 30.0) * (1.0 - span(5.15, 5.4))
		arm.lay()
		if _held:
			_spin = move_toward(_spin, 1.0, dt * 2.2)
			var up := Vector3(0, 0.34 * soft(4.9, 5.25), 0)
			var b := Basis(Vector3.UP, heading)
			if t > 5.3:
				b = Basis(arm.hand.basis.y.normalized(), sin(t * 9.0) * 0.16) * b
			body.global_transform = Transform3D(b, arm.held() + up * 0.0 - b * Vector3(0, 1.05, 0.0) + up)
			doll.more = {thigh = [Vector3(28 * sin(t * 19.0), 0, 4), Vector3(28 * sin(t * 19.0 + 2.4), 0, -4)], calf = Vector3(24 + 20 * sin(t * 23.0), 0, 0)}
	if _apron:
		_down += dt
		var k := clampf(_down / 0.45, 0.0, 1.0)
		var a := door + Vector3(0.1, 1.2, 0)
		_apron.position = a.lerp(_hook + Vector3(0.11, 0.03, 0), smoothstep(0.0, 1.0, k)) + Vector3(0.35 * sin(k * PI), 0.35 * sin(k * PI), 0)
		var swing := exp(-maxf(0.0, _down - 0.45) * 2.2)
		_apron.basis = Basis(Vector3.UP, PI / 2.0 + (1.0 - k) * 4.0) * Basis(Vector3.BACK, 0.5 * swing * sin((_down - 0.45) * 8.0) * k)
