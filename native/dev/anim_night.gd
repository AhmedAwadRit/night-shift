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
# --trace T: every frame of 0.7 s (--length) from T on, the clerk's or --who's.
# --disk: models and actions as they are on the disk, not as they were last imported.

const STEP := 1.0 / 60.0
const NEAR := 0.012

var opt := {night = 6, seed = 3, bot = "good", only = "", secs = 400.0, disk = false, trace = 0.0, who = "", length = 0.7, help = false}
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
	var n := Night.new(s, s.night * 91 + opt.seed)
	if opt.only:
		for g: Guest in n.guests:
			g.species = opt.only
	world.start_night(n)
	var bot := Bot.new(n, {"novice": Bot.NOVICE, "good": Bot.DECENT, "expert": Bot.EXPERT}[opt.bot], Rng.new(5))
	while n.phase != "over" and clock < opt.secs:
		world.keep()
		n.update(STEP, bot.step(STEP))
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
		_watch()
	_tell()
	quit()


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
