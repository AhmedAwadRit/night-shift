extends SceneTree
## The world without a picture: whole nights by each bot, every fitting, all goods, a full shop.
##
##   python tools/native/gd.py headless res://tests/view/run.gd            all of it
##   python tools/native/gd.py headless res://tests/view/run.gd fittings   only tests with that in their name
##
## Exits with 1 if anything is wrong.

const Viewer := preload("res://dev/world.gd")
const STEP := 1.0 / 60.0


## A mistake in a script stops the function it is in without a word, so listen for the engine's.
class Ears:
	extends Logger
	var heard: Array[String] = []

	func _log_error(_function: String, file: String, line: int, code: String, why: String, _notify: bool, kind: int, _traces: Array[ScriptBacktrace]) -> void:
		if kind != ERROR_TYPE_WARNING:
			heard.append("%s (%s, line %d)" % [why if why else code, file, line])


var ears := Ears.new()
var world: World
var failures: Array[String] = []
var checks := 0
var now := ""


func _initialize() -> void:
	OS.add_logger(ears)
	_run()


func _run() -> void:
	await process_frame
	world = World.new()
	root.add_child(world)
	await process_frame
	var only := OS.get_cmdline_user_args()
	for m in get_script().get_script_method_list():
		var name: String = m.name
		if not name.begins_with("test_") or only.size() > 0 and not name.contains(only[0]):
			continue
		now = name.trim_prefix("test_").replace("_", " ")
		var t := Time.get_ticks_msec()
		var before := failures.size()
		ears.heard.clear()
		await call(name)
		check(ears.heard.is_empty(), "error lines: %s" % [ears.heard.slice(0, 4)])
		print("%s  %s  %.1f s" % ["ok   " if failures.size() == before else "WRONG", now, (Time.get_ticks_msec() - t) / 1000.0])
	for f in failures:
		print("  ", f)
	print("%d checks, %d wrong" % [checks, failures.size()])
	quit(1 if failures else 0)


func check(ok: bool, what: String) -> bool:
	checks += 1
	if not ok:
		failures.append("%s: %s" % [now, what])
	return ok


func _nodes(n: Node) -> int:
	var c := 1
	for k in n.get_children(true):
		c += _nodes(k)
	return c


## An evening with something of everything, so that a night has all it can have.
static func _shop(night: int) -> Save:
	var s := Viewer.everything(0)
	s.night = night
	s.money = 500.0
	for w: String in ["basics", "late", "empty", "wrong"]:
		s.taught.append(w)
	return s


func _night(night: int, skill: Bot.Skill, luck: int) -> void:
	var s := Shop.new_save(luck)
	for w: String in ["basics", "late", "empty", "wrong"]:
		s.taught.append(w)
	while s.night < night:
		Bot.day_shift(s)
		var q := Night.new(s, s.night * 91 + 5)
		var b := Bot.new(q, Bot.DECENT, Rng.new(5))
		while q.phase != "over":
			q.update(1.0 / 30.0, b.step(1.0 / 30.0))
			q.events.clear()
		q.finish()
	Bot.day_shift(s)
	world.set_save(s)
	world.start_night(Night.new(s, s.night * 91 + luck))
	var n := world.night
	var bot := Bot.new(n, skill, Rng.new(5))
	var counts := PackedInt32Array()
	var most := 0
	var t := 0.0
	while n.phase != "over" and t < 900.0:
		world.keep()
		n.update(STEP, bot.step(STEP))
		t += STEP
		for e in n.events:
			world.hear(e)
			if e.e == "bus-gone":
				counts.append(_nodes(world._people) - _nodes(world.clerk))
		n.events.clear()
		world.mark(n)
		world.update(STEP)
		most = maxi(most, world.tally().guests)
		if int(t * 60.0) % 600 == 0:
			await process_frame
	check(n.phase == "over", "night %d never ended" % night)
	var goods := 0
	for r in n.slots:
		goods += mini(r.state.qty, world._fittings._shelves[Vector2i(r.uid, r.index)].spots.size()) if r.state.product else 0
	check(world.tally().goods == goods, "night %d: %d things on the shelves, the rules say %d" % [night, world.tally().goods, goods])
	world.end_night()
	await process_frame
	await process_frame
	check(world._people.get_child_count() == 0, "night %d: %d bodies left at dawn" % [night, world._people.get_child_count()])
	check(world._boarding.is_empty() and world._later.is_empty(), "night %d: somebody still boards" % night)
	print("       night %d: %d buses, at most %d people, nodes of those left behind after each %s" % [night, counts.size(), most, counts])


func test_nights_by_a_novice() -> void:
	await _night(4, Bot.NOVICE, 3)


func test_nights_by_a_decent_one() -> void:
	await _night(9, Bot.DECENT, 4)


func test_nights_by_an_expert() -> void:
	await _night(12, Bot.EXPERT, 5)


func test_nothing_grows_in_a_night() -> void:
	# Everything but the people, each time a bus has gone. From the third on nothing may be made any more.
	var s := _shop(9)
	world.set_save(s)
	var n := Night.new(s, 77)
	world.start_night(n)
	var bot := Bot.new(n, Bot.DECENT, Rng.new(5))
	var seen: Array[Dictionary] = []
	while n.phase != "over":
		world.keep()
		n.update(STEP, bot.step(STEP))
		var gone := false
		for e in n.events:
			world.hear(e)
			gone = gone or e.e == "bus-gone"
		n.events.clear()
		world.update(STEP)
		if gone:
			await process_frame
			await process_frame
			var now_ := {}
			for k in world.get_children(true):
				if k != world._people:
					now_[k.name] = _nodes(k) - (_nodes(world._people) if k.is_ancestor_of(world._people) else 0)
			seen.append(now_)
	if check(seen.size() > 3, "only %d buses" % seen.size()):
		for k: StringName in seen[-1]:
			check(seen[-1][k] - seen[2].get(k, 0) <= 4, "%s grows: %s" % [k, seen.map(func(d: Dictionary) -> int: return d.get(k, 0))])
	world.end_night()


func test_every_fitting_turned_every_way() -> void:
	for turned in 4:
		var s := Viewer.everything(turned)
		world.set_save(s)
		world.start_day()
		for i in 5:
			world.update(STEP)
		await process_frame
		check(s.fixtures.size() == Data.FIXTURES.size(), "only %d kinds" % s.fixtures.size())
		for p in s.fixtures:
			var node := world.fixture(p.uid)
			if not check(node != null, "%s has no node" % p.kind):
				continue
			var f := Shop.footprint(p.kind, p.rot)
			var b := Stage.bounds(node)
			check(b.size.length() > 0.2, "%s is nothing" % p.kind)
			# A cat's tail and a plant's leaves may hang over the edge a little.
			check(b.position.x > p.x - 0.2 and b.end.x < p.x + f.w + 0.2 and b.position.z > p.z - 0.2 and b.end.z < p.z + f.d + 0.2, "%s turned %d stands outside its tiles: %s to %s, tiles %d,%d %dx%d" % [p.kind, turned, b.position, b.end, p.x, p.z, f.w, f.d])
		for ref in Shop.all_slots(s):
			if ref.uid >= 0:
				var at := world.slot_place(ref)
				check(Vector2(at.x - ref.x, at.z - ref.z).length() < 0.75, "%s place %d: goods at %s, the rules say %s,%s" % [ref.kind, ref.index, at, ref.x, ref.z])
	world.end_night()


func test_all_goods_full_half_and_empty() -> void:
	var s := Shop.new_save(4)
	s.fixtures.clear()
	var uid := 10
	for id: String in Data.PRODUCT_IDS:
		var kind := ""
		for k: String in Data.FIXTURES:
			if not kind and Data.FIXTURES[k].slots and Shop.keeps_in(k, id):
				kind = k
		if not check(kind != "", "nothing holds %s" % id):
			continue
		var slots: Array[SlotState] = []
		for i in Data.FIXTURES[kind].slots:
			slots.append(SlotState.new(id if i == 0 else "", 0))
		s.fixtures.append(Placed.new(uid, kind, 3 + uid % 5, 2 + uid % 4, 0, slots))
		uid += 1
	world.set_save(s)
	for part: float in [1.0, 0.5, 0.0]:
		var want := 0
		for p in s.fixtures:
			p.slots[0].qty = roundi(Shop.cap_of(s, p.kind) * part)
			want += p.slots[0].qty
		for id: String in Data.PRODUCT_IDS:
			world.count(id)
		check(world.tally().goods == want, "%.0f %%: %d shown, %d there" % [part * 100, world.tally().goods, want])
	check(world.Models.missing.is_empty(), "no model at all for %s" % [world.Models.missing.keys()])


func test_ten_people_at_once() -> void:
	var s := _shop(9)
	world.set_save(s)
	var n := Night.new(s, 5)
	world.start_night(n)
	var i := 0
	for b in n.plan:
		b.pax.resize(0)
	for sp: String in Data.SPECIES_IDS + ["moth", "person"]:
		if i >= 10:
			break
		var g := Guest.new()
		g.id = 100 + i
		g.species = sp
		g.seed = i * 31
		g.state = "stranded"
		g.need = Data.SPECIES[sp].wants.keys()[0]
		g.x = 3.0 + i % 5
		g.z = 1.5 + 2.0 * (i / 5)
		n.guests.append(g)
		i += 1
	for k in 120:
		world.keep()
		world.update(STEP)
	check(world.tally().guests == i and i >= 10, "%d of %d are there" % [world.tally().guests, i])
	var faces := {}
	for v: GuestView in world._views.values():
		faces[v.guest.species + str(v.look.face)] = true
		check(v.visible and v.truth != null, "%s is not to be seen" % v.guest.species)
	check(faces.size() == i, "two of a kind look the same: %s" % [faces.keys()])
	world.end_night()


func test_people_gone_before_it_was_shown() -> void:
	# The game lets the rules run ahead now and then: a sale is heard, and the customer has left
	# before the first frame after it.
	var s := _shop(9)
	world.set_save(s)
	var n := Night.new(s, 6)
	world.start_night(n)
	var bot := Bot.new(n, Bot.EXPERT, Rng.new(5))
	while n.phase != "over":
		for i in 900:
			world.keep()
			n.update(STEP, bot.step(STEP))
			for e in n.events:
				world.hear(e)
			n.events.clear()
		world.update(STEP)
		await process_frame
	world.end_night()
	check(true, "")
