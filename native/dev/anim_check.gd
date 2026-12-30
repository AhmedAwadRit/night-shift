extends SceneTree
# Does the puppet keep its promises? Runs everybody through a few scenes with no picture and
# measures them. python tools/native/gd.py headless res://dev/anim_check.gd [id ...] [--rate 15] [--plain]
# ~id is the creature. --plain: the plain body with their manner, for those who have no model yet.
#
#   slid     how far a foot that is on the floor moves while it is, at its worst, in thousandths of
#            a unit (a unit is 64 drawn pixels, so 16 is one pixel). Seen on the skeleton itself
#   pulled   how many times a foot had to be dragged along because the body had gone too far
#   sunk     how far the lowest foot is from the floor
#   gap      how far a hand is from the place it was sent to, when it should be there

const DT := 1.0 / 60.0
const Anim := preload("res://dev/anim.gd")


func _initialize() -> void:
	process_frame.connect(everybody, CONNECT_ONE_SHOT)       # skeletons sleep until the tree is awake


func everybody() -> void:
	var ids := []
	var a := OS.get_cmdline_user_args()
	var i := 0
	while i < a.size():
		if a[i] == "--rate":
			i += 1
			Body.steps = float(a[i])
		elif not a[i].begins_with("--"):
			ids.append(a[i])
		i += 1
	Body.from_disk = true
	for id: String in ids if ids else ["base"]:
		var below := id.begins_with("~")
		var b := Anim.plain(id) if "--plain" in a else Body.make(id.trim_prefix("~"), below)
		root.add_child(b)
		b.set_process(false)
		print("== %s%s: %s, %d bones, size %.2f, %d legs, actions %s" % [b.id, " below" if below else "", b.model.name, b.skeleton.get_bone_count() if b.skeleton else 0, b.size, b._legs.size(), ", ".join(b.actions.names())])
		if b.skeleton:
			scenes(b)
		b.free()
	quit()


func scenes(b: Body) -> void:
	stood = 0
	run("walk 1.9", b, 4.0, func(t: float): go(b, 1.9 * minf(1.0, t * 5.0), 0.0))
	run("walk 1.2", b, 4.0, func(t: float): go(b, 1.2 * minf(1.0, t * 5.0), 0.0))
	run("walk 2.4", b, 4.0, func(t: float): go(b, 2.4 * minf(1.0, t * 5.0), 0.0))
	run("run 4.2", b, 4.0, func(t: float): go(b, 4.2 * minf(1.0, t * 5.0), 0.0))
	run("walk a circle", b, 4.0, func(t: float): go(b, 1.9, b._goal + 2.0 * DT))
	run("walk corners", b, 6.0, func(t: float): go(b, 1.9, floorf(t / 1.5) * PI / 2.0))
	b.loop("mop")
	run("mop", b, 4.0, func(_t): go(b, 0.0, 0.0))
	run("mop_walk 2.6", b, 4.0, func(_t): go(b, 2.6, 0.0))
	run("mop_walk 3.4", b, 4.0, func(_t): go(b, 3.4, 0.0))
	b.loop("idle")
	run("stop and stand", b, 3.0, func(_t): go(b, 0.0, 0.0))
	run("turn on the spot", b, 6.0, func(t: float): go(b, 0.0, floorf(t / 1.5) * PI / 2.0))
	run("wait", b, 6.0, func(_t): go(b, 0.0, 0.0))
	for n: String in ["take", "put", "give", "scan", "till", "accept", "pay", "happy", "upset"]:
		if b.actions.has(n):
			b.act(n)
			run(n, b, b.actions.clip(n).seconds + 0.3, func(_t): go(b, 0.0, 0.0))


func go(b: Body, speed: float, heading: float) -> void:
	b.move(speed)
	b.turn_to(heading)
	b.position += Vector3(sin(b.rotation.y), 0, cos(b.rotation.y)) * speed * DT


var stood := 0


func run(name_: String, b: Body, seconds: float, each: Callable) -> void:
	var worst := 0.0
	var sum := 0.0
	var steps := 0
	var low := INF
	var high := -INF
	var pull := 0.0
	var anchors := {}
	var t := 0.0
	var use := 0
	var pulled := 0
	var torn := {}
	while t < seconds:
		each.call(t)
		var t0 := Time.get_ticks_usec()
		b.advance(DT)
		use += Time.get_ticks_usec() - t0
		var least := INF
		for l in b._legs:
			var f := b.transform * b._box * b.skeleton.get_bone_global_pose(l.bones[2])
			var h := f * l._heel
			var e := f * l._toe
			least = minf(least, minf(h.y, e.y))
			var p := e if l.on_toes else h
			if l.torn and not torn.get(l, false):
				pulled += 1
			torn[l] = l.torn
			if l.down and l.going < 0.0:
				var k := [l, l.on_toes]
				if anchors.get(l, [null])[0] == l.on_toes:
					var d: float = Vector2(p.x - anchors[l][1].x, p.z - anchors[l][1].z).length()
					anchors[l][2] = maxf(anchors[l][2], d)
				else:
					if anchors.has(l):
						worst = maxf(worst, anchors[l][2])
						sum += anchors[l][2]
						steps += 1
					anchors[l] = [l.on_toes, p, 0.0]
			elif anchors.has(l):
				worst = maxf(worst, anchors[l][2])
				sum += anchors[l][2]
				steps += 1
				anchors.erase(l)
		low = minf(low, least)
		high = maxf(high, least)
		t += DT
	for l in anchors:
		worst = maxf(worst, anchors[l][2])
		sum += anchors[l][2]
		steps += 1
	print("  %-18s slid %5.1f worst %5.1f usual over %2d, pulled %d   lowest foot %5.1f to %5.1f   %3.0f us a frame" % [name_, worst * 1000, sum / maxi(1, steps) * 1000, steps, pulled, low * 1000, high * 1000, use / (seconds / DT)])
