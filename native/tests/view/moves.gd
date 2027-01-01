extends SceneTree
## Movement in numbers, a few seconds of it: a box stays in both hands from the floor to the shelf and back,
## one knock a sign, and an arm of stone that is only held out when there is something to take.
##
##   python tools/native/gd.py headless res://tests/view/moves.gd
##
## Exits with 1 if anything is wrong.

const DT := 1.0 / 60.0

var wrong := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	_box()
	_knocks()
	_stone()
	print("moves: %s" % ("all right" if wrong == 0 else "%d wrong" % wrong))
	quit(1 if wrong else 0)


func check(ok: bool, what: String) -> void:
	print("%s  %s" % ["ok   " if ok else "WRONG", what])
	wrong += 0 if ok else 1


func somebody(id: String) -> Body:
	var b := Body.make(id)
	root.add_child(b)
	b.set_process(false)
	b.whims = false
	for i in 30:
		b.advance(DT)
	return b


func hand(b: Body, side: String) -> Vector3:
	return b.global_transform * b._box * b.skeleton.get_bone_global_pose(b.skeleton.find_bone("grip_" + side)).origin


## How far the handles of the box are from the hands that should have them, at the worst; and its longest jump.
func _box() -> void:
	var b := somebody("clerk")
	var box := Node3D.new()
	root.add_child(box)
	box.position = Vector3(0, 0, 0.42)
	var off := 0.0
	var jump := 0.0
	b.act("lift", Vector3(0, 0.235, 0.42))
	var was := box.global_position
	var held := false
	for i in 300:
		b.advance(DT)
		if i == 25:
			b.hold(box, "crate")
		if i == 110:
			b.act("stock", Vector3(0, 0.9, 0.62))
		if i == 190:
			b.act("set_down", Vector3(0, 0.235, 0.42), box)
		if i == 190 + 27:
			b.release(root, box)
			held = true
		if i > 40 and not held:
			var l := box.global_position + box.global_basis * Vector3(0.248, 0.21, 0)
			off = maxf(off, l.distance_to(hand(b, "l")))
		if i > 25:
			jump = maxf(jump, was.distance_to(box.global_position))
		was = box.global_position
	check(off < 0.09, "a handle is never further than %.0f mm from the left hand" % (off * 1000))
	check(jump < 0.2, "the box never goes further than %.0f mm in one pose" % (jump * 1000))
	check(box.global_position.distance_to(Vector3(0, 0, 0.42)) < 0.06, "it stands where it was, give or take %.0f mm" % (box.global_position.distance_to(Vector3(0, 0, 0.42)) * 1000))
	b.free()
	box.free()


func _knocks() -> void:
	var b := somebody("taps")
	var beats := Morse.beats("TEA PLEASE")
	var down := false
	var knocks := 0
	var late := 0
	var low := false
	b.stay("knuckle", 0.27, Vector3(0, 1.07, 0.6))
	for i in 24:
		b.advance(DT)
	var up := hand(b, "r").y
	for i in roundi(Morse.length(beats) / DT) + 8:
		var d := Morse.down(beats, i * DT)
		if d != down:
			down = d
			b.stay("knuckle", 0.41 if d else 0.27, Vector3(0, 1.07, 0.6), d)
		b.advance(DT)
		var is_low := hand(b, "r").y < up - 0.05
		if is_low and not low:
			knocks += 1
			late += 0 if down else 1
		low = is_low
	check(knocks == beats.size() and late == 0, "%d signs, %d knocks, %d of them not in time" % [beats.size(), knocks, late])
	b.go_on(0.62)
	for i in 60:
		b.advance(DT)
	check(not b.busy() and hand(b, "r").y < 0.95, "and the hand goes down again")
	b.free()


func _stone() -> void:
	var b := somebody("statue")
	var at := [hand(b, "r").y]
	var thing := Node3D.new()
	b.hold(thing)
	for i in 60:
		b.advance(DT)
	at.append(hand(b, "r").y)
	b.release(root, thing)
	for i in 60:
		b.advance(DT)
	at.append(hand(b, "r").y)
	check(at[0] < 0.88 and at[1] > 0.93 and at[2] < 0.88, "the stone hand hangs at %.2f, is held out at %.2f, and hangs again at %.2f" % at)
	b.free()
	thing.free()
