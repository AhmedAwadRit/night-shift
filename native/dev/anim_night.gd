extends SceneTree
# Whose feet slide in a real night, and while doing what? The bot plays the rules, the World shows
# them without a picture, and every sole is watched.
#
#   python tools/native/gd.py headless res://dev/anim_night.gd [--night 6] [--seed 3] [--bot good] [--only SPECIES] [--secs 300] [--disk]
#
# A sole that is within 12 thousandths of the floor should stay where it is until it leaves it. This
# looks only at where soles are in the world, not at what the puppet believes about them. In
# thousandths of a unit; a drawn pixel is 16. `slides` counts those over a pixel, `far` the ones over three.
# --help: whoever waits gives up and helps instead, which in a real night is rare.
# --bus: not the soles but the bus. Whose skin goes how deep into a leaf of its doors, a doorpost or
# a step, both what is seen above the floor and what the floor shows, and what they carried.
# --acts: not the soles but what they do: every action begun, by whom, above the floor and in it; how
# often two of them began the same within a tenth of a second; and how much of the time two who
# play the same loop are at the same place in it (by chance it would be 8 in a hundred).
# --ask: by the new rules, where nobody says what they want until asked, and people come on foot.
# --trace T: every frame of 0.7 s (--length) from T on, the clerk's or --who's.
# --disk: models and actions as they are on the disk, not as they were last imported.

const BusStep := preload("res://view/bodies/bus_step.gd")
const STEP := 1.0 / 60.0
const NEAR := 0.012

var opt := {night = 6, seed = 3, bot = "good", only = "", secs = 400.0, disk = false, trace = 0.0, who = "", length = 0.7, help = false, bus = false, acts = false, ask = false}
var world: World
var on := {}
var table := {}
var worst: Array = []
var clock := 0.0


func _initialize() -> void:
	_go()


func _go() -> void:
	await process_frame
	var a := OS.get_cmdline_user_args()
	var i := 0
	while i < a.size():
		var k := a[i].trim_prefix("--")
		if opt[k] is bool:
			opt[k] = true
		else:
			i += 1
			opt[k] = type_convert(a[i], typeof(opt[k]))
		i += 1
	Body.from_disk = opt.disk
	world = World.new()
	root.add_child(world)
	await process_frame
	var s := Shop.new_save(opt.seed)
	for w: String in ["basics", "late", "empty", "wrong"]:
		s.taught.append(w)
	while s.night < opt.night:
		Bot.day_shift(s)
		var q := Night.new(s, s.night * 91 + 5)
		var b := Bot.new(q, Bot.DECENT, Rng.new(5))
		while q.phase != "over":
			q.update(1.0 / 30.0, b.step(1.0 / 30.0))
			q.events.clear()
		q.finish()
	Bot.day_shift(s)
	world.set_save(s)
	var n: Night
	if opt.ask:
		var rules: RefCounted = load("res://sim/rules.gd").new()
		rules.prep = false
		n = Night.new(s, s.night * 91 + opt.seed, false, rules)
	else:
		n = Night.new(s, s.night * 91 + opt.seed)
	if opt.only:
		for g: Guest in n.guests:
			g.species = opt.only
	world.start_night(n)
	var bot := Bot.new(n, {"novice": Bot.NOVICE, "good": Bot.DECENT, "expert": Bot.EXPERT, "none": Bot.DECENT}[opt.bot], Rng.new(5))
	while n.phase != "over" and clock < opt.secs:
		world.keep()
		n.update(STEP, NightInput.new() if opt.bot == "none" else bot.step(STEP))
		clock += STEP
		if opt.help:
			for g: Guest in n.guests:
				if g.state == "waiting" and g.t > 1.0:
					n._leave_spot(g)
					g.says = null
					n._start_helping(g)
		for e in n.events:
			world.hear(e)
			if e.e == "help":
				print("help at %.1f s: %s" % [clock, e.g.species])
		n.events.clear()
		world.update(STEP)
		if opt.acts:
			_count()
		elif opt.bus:
			_doorway()
		else:
			_watch()
	if opt.acts:
		_tell_acts()
	elif opt.bus:
		_tell_bus()
	else:
		_tell()
	quit()


# ------------------------------------------------------------------ what they do

var doing := {}
var begun := []
var tally := {}
var together := {}


func _count() -> void:
	var here: Array[Body] = []
	for v: GuestView in world._views.values():
		if not v.visible:
			continue
		if not v.bare or v.truth == v.coat:
			here.append(v.coat)
		for b: Body in v._bodies():
			_began(b, "%s %s" % [v.guest.species, "coat" if b == v.coat else "floor"])
	if world.clerk:
		_began(world.clerk.body, "clerk")
	for i in here.size():
		for j in i:
			var a := here[i]
			var b := here[j]
			if a._base and a._base == b._base and a._going == b._going:
				var d := fposmod((a._base_t - b._base_t) / a._base.seconds, 1.0)
				var of: Array = together.get_or_add(a._base.name, [0, 0])
				of[1] += 1
				if minf(d, 1.0 - d) < 0.04:
					of[0] += 1


func _began(b: Body, who: String) -> void:
	var t := b._act_t if b._act else INF
	var was: float = doing.get(b, INF)
	doing[b] = t
	if t >= was and was != INF or t == INF:
		return
	var what := b._act.name
	if not tally.has(who):
		tally[who] = {}
	tally[who][what] = tally[who].get(what, 0) + 1
	if not who.ends_with("floor"):
		begun.append([clock, what, b.get_instance_id()])


func _tell_acts() -> void:
	var who := tally.keys()
	who.sort()
	for w: String in who:
		var l := PackedStringArray()
		for k: String in tally[w]:
			l.append("%s %d" % [k, tally[w][k]])
		print("%-16s %s" % [w, ", ".join(l)])
	var same := PackedStringArray()
	for i in begun.size():
		for j in range(maxi(0, i - 12), i):
			if begun[i][1] == begun[j][1] and begun[i][2] != begun[j][2] and begun[i][0] - begun[j][0] < 0.1:
				same.append("%s at %.1f" % [begun[i][1], begun[i][0]])
	print("%d actions in %.0f s; begun together: %d %s" % [begun.size(), clock, same.size(), ", ".join(same)])
	for k: String in together:
		print("two who %s: in step %.1f %% of %.0f s" % [k, 100.0 * together[k][0] / together[k][1], together[k][1] * STEP])


# ------------------------------------------------------------------ the bus

var skins := {}
var passed := {}


func _doorway() -> void:
	for v: GuestView in world._views.values() + world._boarding:
		if not v.visible or v.place.z > -2.0:
			continue
		var gets_on: bool = v.guest.state != "entering"
		for b: Body in v._bodies():
			if b == v.coat and v.bare and v.truth != v.coat or not b.skeleton:
				continue
			var key := [v.guest.id, b == v.coat, gets_on]
			if not passed.has(key):
				passed[key] = {who = v.guest.species, part = "coat" if b == v.coat else "floor", way = "on" if gets_on else "off", has = v.guest.got, leaf = 0.0, post = 0.0, step = 0.0, at = clock, n = 0, side = 0.0, fastest = 0.0}
			var o: Dictionary = passed[key]
			o.n += 1
			o.fastest = maxf(o.fastest, b._speed * (v.look.size if b == v.coat else 1.0))
			if o.n % 2:
				_against_the_bus(b, o, Night.BUS.on if gets_on else Night.BUS.off)


func _against_the_bus(b: Body, o: Dictionary, middle: float) -> void:
	var road := world.road()
	var kneel: float = road.doors * BusStep.Street.KNEEL
	var to := b.global_transform * b._box
	var pose: Array[Transform3D] = []
	for i in b.skeleton.get_bone_count():
		pose.append(to * b.skeleton.get_bone_global_pose(i))
	var leaves: Array[Transform3D] = []
	for l: Node3D in road._leaves:
		leaves.append(l.global_transform.affine_inverse())
	for q: Array in _skin(b):
		var p: Vector3 = pose[q[0]] * q[1]
		if p.z < BusStep.SIDE + 0.8:
			for i in leaves.size():
				var r := leaves[i] * p
				var x := r.x if i % 2 == 0 else -r.x
				if x > 0.0 and x < 0.65 and r.y > 0.0 and r.y < 1.97 and r.z > -0.11 and r.z < -0.01:
					var deep := minf(minf(r.z + 0.11, -0.01 - r.z), 0.65 - x)
					if deep > o.leaf:
						o.leaf = deep
						o.leaf_at = "%s at %.1f s, doors %.2f, x %.2f z %.2f" % [b.skeleton.get_bone_name(q[0]), clock, road.doors, p.x - middle, p.z]
		if absf(p.z - BusStep.SIDE) < 0.05 and p.y > 0.33 and p.y < 2.3:
			o.side = maxf(o.side, absf(p.x - middle))
			o.post = maxf(o.post, absf(p.x - middle) - 0.65)
		for i in BusStep.EDGES.size():
			# In from the front or down from the top, whichever is nearer.
			var sunk: float = minf(BusStep.EDGES[i] - p.z, BusStep.HIGH[i] - kneel - p.y)
			if sunk > o.step:
				o.step = sunk
				o.step_at = "%s at %.2f s, y %.2f z %.2f, body %.2f %.2f" % [b.skeleton.get_bone_name(q[0]), clock, p.y, p.z, b.global_position.y, b.global_position.z]


## Every fourth corner of the skin, with the bone that has the most to say about it.
func _skin(b: Body) -> Array:
	if skins.has(b):
		return skins[b]
	var out := []
	for m: MeshInstance3D in b.skeleton.find_children("*", "MeshInstance3D", true, false):
		if not m.skin or not m.mesh:
			continue
		for f in m.mesh.get_surface_count():
			var a := m.mesh.surface_get_arrays(f)
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var w: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
			var j: PackedInt32Array = a[Mesh.ARRAY_BONES]
			var n := j.size() / v.size()
			for i in range(0, v.size(), 4):
				var best := 0
				for k in n:
					if w[i * n + k] > w[i * n + best]:
						best = k
				var c := j[i * n + best]
				var bone := m.skin.get_bind_bone(c)
				if bone < 0:
					bone = b.skeleton.find_bone(m.skin.get_bind_name(c))
				out.append([bone, m.skin.get_bind_pose(c) * v[i]])
	skins[b] = out
	return out


func _tell_bus() -> void:
	print("night %d, seed %d, %.0f s. How deep, in thousandths; how far off the middle the widest part was; how fast" % [opt.night, opt.seed, clock])
	var most := {}
	for o: Dictionary in passed.values():
		var k := "%-10s %-5s %-3s" % [o.who, o.part, o.way]
		var r: Dictionary = most.get_or_add(k, {n = 0, leaf = 0.0, post = 0.0, step = 0.0, side = 0.0, fastest = 0.0, has = 0, at = "", under = ""})
		r.n += 1
		r.has += 1 if o.has else 0
		if o.leaf > r.leaf:
			r.at = o.leaf_at
		if o.step > r.step:
			r.under = o.step_at
		for x in ["leaf", "post", "step", "side", "fastest"]:
			r[x] = maxf(r[x], o[x])
	var keys := most.keys()
	keys.sort()
	for k: String in keys:
		var r: Dictionary = most[k]
		print("%s %3d times, %2d carrying: leaf %4.0f post %4.0f step %4.0f  widest %.2f  %.1f a second  leaf: %s  step: %s" % [k, r.n, r.has, r.leaf * 1000, r.post * 1000, r.step * 1000, r.side, r.fastest, r.at, r.under])


func _watch() -> void:
	var c := world.clerk
	_soles(c.body, "clerk", "mopping" if c._rules and c._rules.mopping else "")
	for v: GuestView in world._views.values():
		if v.visible and v.guest.state != "acting":
			var state: String = v.guest.state
			if state == "helping" and v._mops(v.guest):
				state = "helping, mops"
			_soles(v.truth if v.bare else v.coat, v.guest.species, state)


func _soles(b: Body, who: String, state: String) -> void:
	if not b or not b.skeleton or b._legs.is_empty():
		return
	var to := b.global_transform * b._box
	if opt.trace > 0.0 and who == (opt.who if opt.who else "clerk") and clock > opt.trace and clock < opt.trace + opt.length:
		var said := "%.3f v %.2f spin %.1f %s %.2f" % [clock, b._speed, b._spin, b._base.name, b._base_t]
		said += " sunk %.0f lean %.2f layer %s act %s" % [b._sunk * 1000, b._lean.x, b._over_name, b._act.name if b._act else "-"]
		for l in b._legs:
			var f := to * b.skeleton.get_bone_global_pose(l.bones[2])
			var h: Vector3 = f * l._heel
			var t: Vector3 = f * l._toe
			said += "  | %s%s%s%s heel %3.0f toe %3.0f at %.3f,%.3f (touch %.0f)%s" % ["L" if l.side > 0 else "R", " held" if l.held else " ----", " down" if l.down else " ----", " torn" if l.torn else "", h.y * 1000, t.y * 1000, (t if l.on_toes else h).x, (t if l.on_toes else h).z, l.touch.y * 1000, " going %.1f" % l.going if l.going >= 0.0 else " toes" if l.on_toes else " heel"]
		print(said)
	for l in b._legs:
		var f := to * b.skeleton.get_bone_global_pose(l.bones[2])
		for e in 2:
			var p: Vector3 = f * (l._toe if e else l._heel)
			var key := [b, l, e]
			if p.y > NEAR:
				if on.has(key):
					_note(on[key])
					on.erase(key)
				continue
			var does: String = b._act.name if b._act and not b._going else ("walks" if b._base.stride > 0.0 and b._going else "stands: " + b._stand)
			if not on.has(key):
				on[key] = {at = p, last = p, far = 0.0, way = 0.0, who = who, state = state, does = does, t = clock}
				continue
			var o: Dictionary = on[key]
			var step := Vector2(p.x - o.last.x, p.z - o.last.z).length()
			o.last = p
			o.way += step
			var d := Vector2(p.x - o.at.x, p.z - o.at.z).length()
			if d > o.far:
				o.far = d
				if step > 0.002:
					o.does = does
					o.state = state
					o.when = clock
					o.spin = b._spin
					o.torn = l.torn


func _note(o: Dictionary) -> void:
	var k: String = "%s | %s | %s" % [o.who, o.state, o.does]
	if not table.has(k):
		table[k] = {n = 0, over = 0, far = 0, most = 0.0, sum = 0.0}
	var r: Dictionary = table[k]
	r.n += 1
	r.sum += o.far
	r.most = maxf(r.most, o.far)
	if o.far > 0.016:
		r.over += 1
	if o.far > 0.048:
		r.far += 1
		worst.append(o)


func _tell() -> void:
	var keys := table.keys()
	keys.sort_custom(func(a, b): return table[a].far > table[b].far or table[a].far == table[b].far and table[a].over > table[b].over)
	var all := {n = 0, over = 0, far = 0}
	print("night %d, seed %d, %.0f s" % [opt.night, opt.seed, clock])
	print("%-46s %7s %7s %5s %7s %7s" % ["who | state | doing", "stands", "slides", "far", "usual", "worst"])
	for k: String in keys:
		var r: Dictionary = table[k]
		for x in all:
			all[x] += r[x]
		if r.over or k.contains("helping"):
			print("%-46s %7d %7d %5d %7.1f %7.0f" % [k, r.n, r.over, r.far, r.sum / r.n * 1000, r.most * 1000])
	print("%-46s %7d %7d %5d" % ["all", all.n, all.over, all.far])
	worst.sort_custom(func(a, b): return a.far > b.far)
	for o in worst.slice(0, 14):
		print("  %5.1f s %-10s %-10s %-18s %4.0f over %.2f s, turning %.1f%s" % [o.get("when", o.t), o.who, o.state, o.does, o.far * 1000, o.get("when", o.t) - o.t, o.get("spin", 0.0), ", pulled" if o.get("torn", false) else ""])
