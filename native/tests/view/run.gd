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
		if not name.begins_with("test_") or only.size() > 0 and not Array(only).any(func(o: String) -> bool: return name.contains(o)):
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


## Somebody who gets everything wrong, and leaves everything lying about.
class Clumsy:
	var n: Night
	var rng := Rng.new(9)
	var inp := NightInput.new()
	var _think := 0.0
	var _mop := 0.0
	var _idle := 0.0
	var _done := {}

	func _init(night: Night) -> void:
		n = night

	## One bus in four finds nobody doing anything.
	func asleep() -> bool:
		return n.bus.i % 4 == 2

	func step(dt: float) -> NightInput:
		inp.act = false
		inp.cycle = 0
		inp.skip = rng.chance(0.002)
		inp.mop = _mop > 0.0
		inp.mx = 0.0
		inp.mz = 0.0
		_mop -= dt
		_think -= dt
		if asleep() and n.bus.phase == "open":
			return inp
		if _think > 0.0:
			return inp
		_think = rng.range(0.15, 0.9)
		var c := n.clerk
		# Off somewhere else in the middle of whatever this was.
		if c.path and not rng.chance(0.04):
			return inp
		var here := n.guests.filter(func(g: Guest) -> bool: return g.state == "waiting" or g.state == "stranded")
		# Whoever has not been given the wrong thing yet comes first.
		here.sort_custom(func(a: Guest, b: Guest) -> bool: return int(_done.has(a.species)) < int(_done.has(b.species)))
		var g: Guest = here[0] if here else null
		var k := rng.next()
		if g and k < 0.75:
			var wrong := _wrong(g)
			if c.hands.size() >= n.carry and not c.hands.has(wrong):
				# Too much of everything: something has to go back first.
				for r in n.slots:
					if r.state.product == c.hands[-1]:
						n.walk_to(0.0, 0.0, {"kind": "slot", "ref": r})
						return inp
			elif c.hands.has(wrong) and c.hands[-1] != wrong:
				inp.cycle = 1
			elif c.hands and (wrong == "" or c.hands[-1] == wrong or rng.chance(0.3)):
				n.walk_to(0.0, 0.0, {"kind": "guest", "guest": g})
			elif c.hands.size() < n.carry and wrong:
				for r in n.slots:
					if r.state.product == wrong and r.state.qty:
						n.walk_to(0.0, 0.0, {"kind": "slot", "ref": r})
		elif g and k < 0.8:
			_mop = 2.5
			n.walk_to(g.x + 0.3, g.z + 0.2)
		elif k < 0.87:
			n.walk_to(0.0, 0.0, {"kind": "slot", "ref": rng.pick(n.slots)})
		elif k < 0.91:
			n.walk_to(0.0, 0.0, {"kind": "stock"})
		elif k < 0.95:
			inp.act = true
		elif k < 0.98:
			inp.cycle = -1 if rng.chance(0.5) else 1
		else:
			inp.mx = rng.range(-1.0, 1.0)
			inp.mz = rng.range(-1.0, 1.0)
		return inp

	## What upsets them if that is to be had, once for each kind of customer; then just the wrong thing, or the right.
	func _wrong(g: Guest) -> String:
		var bad: Array[String] = []
		for r in n.slots:
			if r.state.qty and Night._upsets(r.state.product, g.species):
				bad.append(r.state.product)
		if g.tries < 2 and bad:
			return bad[0]
		return Data.SPECIES[g.species].wants[g.need].item


func test_everything_done_wrong() -> void:
	# Two nights: whoever comes last in the one comes first in the other.
	var seen := {}
	await _botched(seen, 78, false)
	await _botched(seen, 79, true)
	for what: String in ["refuse", "harm", "strand", "bus-honk", "take", "putback", "crate"]:
		check(seen.has(what), "nobody ever did this: %s" % what)
	for sp: String in Data.SPECIES_IDS:
		if sp != "person":
			check(seen.has("incident:" + sp), "no trouble from a %s" % sp)
			check(seen.has("harm:" + sp), "a %s was never given the wrong thing" % sp)
	print("       %s" % seen)


func _botched(seen: Dictionary, luck: int, backwards: bool) -> void:
	var s := _shop(9)
	s.up["basket"] = 1
	# Between them these upset everybody there is.
	s.up["backbar"] = 1
	s.backbar.assign([SlotState.new("bulb", 5)])
	var bad := ["candles", "salt", "pickles", "glue", "fizz"]
	for r in Shop.all_slots(s):
		for id: String in bad:
			if not Shop.is_machine(r.kind) and Shop.keeps_in(r.kind, id):
				r.state.product = id
				r.state.qty = Shop.cap_of(s, r.kind)
				bad.erase(id)
				break
	check(bad.is_empty(), "no place for %s" % [bad])
	world.set_save(s)
	var n := Night.new(s, luck, true)
	# Everybody comes at least once.
	var kinds := Data.SPECIES_IDS.duplicate()
	if backwards:
		kinds.reverse()
	var k := 0
	for b in n.plan:
		for q in b.pax:
			q.species = kinds[k % kinds.size()]
			q.need = Data.SPECIES[q.species].wants.keys()[0]
			k += 1
	world.start_night(n)
	var who := Clumsy.new(n)
	var t := 0.0
	var full := false
	var crept := {}
	while n.phase != "over" and t < 1200.0:
		world.keep()
		n.update(STEP, who.step(STEP))
		t += STEP
		for e in n.events:
			seen[e.e] = seen.get(e.e, 0) + 1
			if e.e == "harm":
				seen["harm:" + e.g.species] = 1
				who._done[e.g.species] = true
			if e.e == "incident":
				seen["incident:" + e.species] = 1
			world.hear(e)
		n.events.clear()
		world.mark(n)
		world.update(STEP)
		full = full or n.clerk.hands.size() >= n.carry
		for g in n.guests:
			if g.state in ["entering", "leaving", "acting", "thanking"] and g.t > 100.0:
				crept["%s %s" % [g.species, g.state]] = g.t
			var v: GuestView = world._views.get(g.id)
			# Getting off, they are where the step of the bus is.
			if v and g.state != "riding" and g.z > -2.0 and Vector2(v.place.x - g.x, v.place.z - g.z).length() > 0.6:
				crept["%s is shown elsewhere while %s" % [g.species, g.state]] = [v.place, g.x, g.z]
		if int(t * 60.0) % 600 == 0:
			await process_frame
	check(n.phase == "over", "the night never ended")
	check(crept.is_empty(), "stuck: %s" % crept)
	check(full, "the basket was never full")
	for i in 90:
		world.keep()
		world.update(STEP)
	check(world.clerk._names.size() == n.clerk.hands.size() or n.clerk.crate > 0, "in hand %s, shown %s" % [n.clerk.hands, world.clerk._names])
	var goods := 0
	for r in n.slots:
		goods += mini(r.state.qty, world._fittings._shelves[Vector2i(r.uid, r.index)].spots.size()) if r.state.product else 0
	check(world.tally().goods == goods, "%d things on the shelves, the rules say %d" % [world.tally().goods, goods])
	world.end_night()
	await process_frame
	await process_frame
	check(world._people.get_child_count() == 0, "%d bodies left at dawn" % world._people.get_child_count())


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


func test_the_stockroom_curtain() -> void:
	# In and out twenty times, the key hammered, somebody standing right on the edge: never a jump, never two
	# strips through each other, and still when it is over.
	world.set_save(Shop.new_save(4))
	world.start_day()
	var s := world._shell
	var most := 0.0
	var was: Array = s._strips.map(func(n: Node3D) -> Vector3: return n.rotation)
	var turns := 0
	var state: int = s.curtain
	for i in 60 * 40:
		var t := i / 60.0
		var far := 3.0
		if t < 24.0:
			far = absf(fmod(t, 1.2) - 0.6) * 4.0
		elif t < 32.0:
			far = 0.62 + 0.02 * sin(t * 40.0)
		if t < 8.0 and i % 5 == 0:
			s.brush()
		s.at_curtain(far)
		s.tick(STEP)
		if s.curtain != state:
			state = s.curtain
			turns += int(t > 25.0 and t < 32.0)
		for k in s._strips.size():
			most = maxf(most, (s._strips[k].rotation - was[k]).length())
			was[k] = s._strips[k].rotation
			if k:
				check(s._strips[k].rotation.x - s._hang[k].x > s._strips[k - 1].rotation.x - s._hang[k - 1].x - 0.42, "strips %d and %d cross at %.1f s" % [k - 1, k, t])
	check(most < 0.08, "a strip jumps by %.3f in one frame" % most)
	check(turns <= 3, "at the edge it changes its mind %d times" % turns)
	check(s.curtain == 0 and s._aside == 0.0, "it never comes to rest")
	world.end_night()


func test_what_moves_in_the_fittings() -> void:
	# Each named part has moved after a while, and never leaves the thing it belongs to.
	const PARTS := {
		"plant": ["leaves"], "grill": ["roller_0", "roller_5"], "heater": ["fan"], "aquarium": ["fish_0", "fish_1", "fish_2", "fish_3", "fish_4"],
		"jukebox": ["disc"], "claw": ["claw"], "cat": ["body", "head"],
	}
	var s := Viewer.everything(0)
	world.set_save(s)
	world.start_day()
	world.update(STEP)
	await process_frame
	var was := {}
	var box := {}
	for p in s.fixtures:
		if PARTS.has(p.kind):
			var node := world.fixture(p.uid)
			box[p.uid] = Stage.bounds(node).grow(0.06)
			for id: String in PARTS[p.kind]:
				var n := node.find_child(id, true, false) as Node3D
				if check(n != null, "%s has no %s" % [p.kind, id]):
					was[n] = [p, id, n.transform, 0.0]
	for i in 600:
		if i == 300:
			for p in s.fixtures:
				world._fittings.use(p.uid)
		world.update(STEP)
		for n: Node3D in was:
			var w: Array = was[n]
			var t: Transform3D = w[2]
			w[3] = maxf(w[3], n.transform.origin.distance_to(t.origin) + (n.transform.basis.x - t.basis.x).length() + (n.transform.basis.y - t.basis.y).length())
			if i % 20 == 0:
				var b := Stage.bounds(n)
				check((box[w[0].uid] as AABB).encloses(b), "%s of the %s leaves it: %s, the whole is %s" % [w[1], w[0].kind, b, box[w[0].uid]])
	for n: Node3D in was:
		check(was[n][3] > 0.01, "%s of the %s never moves" % [was[n][1], was[n][0].kind])
	world.end_night()


func test_placing_every_kind() -> void:
	var s := Shop.new_save(4)
	world.set_save(s)
	world.start_day()
	var counts: Array[int] = []
	# The second time round nothing may be made that stays: the lit tiles are kept from the first.
	for round_ in 2:
		for kind: String in Data.FIXTURES:
			for turned in 4:
				var g := world.ghost(kind)
				world.put(g, kind, 5, 4, turned)
				world.plan(s, kind, 5, 4, turned, turned % 2 == 0)
				world.update(STEP)
				var f := Shop.footprint(kind, turned)
				var b := Stage.bounds(g)
				check(absf(b.get_center().x - 5.0 - f.w / 2.0) < 0.35 and absf(b.get_center().z - 4.0 - f.d / 2.0) < 0.35, "%s turned %d is held at %s" % [kind, turned, b.get_center()])
				g.queue_free()
				world.unplan()
		await process_frame
		await process_frame
		# A car that happens to go by, and the shadow under it, have nothing to do with it.
		var outside := 0
		for n: String in ["Street", "Shade"]:
			var o := world.find_child(n, true, false)
			outside += _nodes(o) if o else 0
		counts.append(_nodes(world) - outside)
	check(counts[0] == counts[1], "nodes after each round: %s" % [counts])
	world.end_night()


func test_walls_of_another_style() -> void:
	# No such model yet, so another one stands in for it: what matters is that it takes the wall's place.
	var n := world.Models.get_one("shop", "shell_9x8")
	var parts := n.get_child_count()
	world.Shell._restyle(n, "wall", "no_such_wall")
	check(world.Models.part(n, "wall") is MeshInstance3D, "the wall went without another one to take its place")
	world.Shell._restyle(n, "wall", "front_9x8")
	check(world.Models.part(n, "wall") != null and not world.Models.part(n, "wall") is MeshInstance3D and n.get_child_count() == parts, "the wall was not changed")
	n.free()
	var s := Shop.new_save(4)
	for w in Data.WALLS:
		for room in 3:
			s.style.wall = w.kind
			s.up["room"] = room
			world.set_save(s)
			world.update(STEP)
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


func test_the_fossil_without_its_coat() -> void:
	const Looks := preload("res://view/guests/looks.gd")
	var g := Guest.new()
	g.species = "fossil"
	for i in 3:
		g.seed = i
		var before := Looks.of(g, [])
		var after := Looks.of(g, [], ["moth", "fossil"])
		check(before.coat.begins_with("fossil") and not before.coat.contains("shirt"), "before: %s" % before.coat)
		check(after.coat.begins_with("fossil_shirt"), "after: %s" % after.coat)
		check(after.coat in Array(Looks.files("fossil")).map(func(p: String) -> String: return p.get_file().get_basename()), "%s is not read beforehand" % after.coat)
	g.species = "moth"
	check(Looks.of(g, [], ["moth", "fossil"]).coat.begins_with("moth"), "the moth keeps its parka")
	for id: String in ["moth", "frost", "fossil"]:
		check(BodyManner.of(id + "_2") == BodyManner.of(id), "%s_2 does not walk like the %s" % [id, id])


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


## The last lamp can go out wherever the clerk stands. Every scene, at every end of the shop: the moth looked for a
## place to land outside of it.
func _done_for(where: Array, who: Array) -> void:
	# They are cut out of bodies as they stand, and only a graphics card knows that: gd.py shot instead of headless.
	if DisplayServer.get_name() == "headless":
		print("       left out without a graphics card")
		return
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	for by: String in who:
		for to: Vector2 in where:
			var s := _shop(9)
			world.set_save(s)
			var n := Night.new(s, 5)
			world.start_night(n)
			for b in n.plan:
				b.pax.resize(0)
			var dm := Shop.dims(s)
			var grid := Shop.build_grid(s)
			var at := Vector2.ZERO
			for z in dm.d:
				for x in dm.w:
					var c := Vector2(x + 0.5, z + 0.5)
					if grid.cells[z * dm.w + x] != 1 and (not at or c.distance_to(to * Vector2(dm.w, dm.d)) < at.distance_to(to * Vector2(dm.w, dm.d))):
						at = c
			# As close to the edge as somebody can walk.
			n.clerk.x = clampf(lerpf(at.x, to.x * dm.w, 0.3), 0.3, dm.w - 0.3)
			n.clerk.z = clampf(lerpf(at.y, to.y * dm.d, 0.3), 0.3, dm.d - 0.3)
			var g: Guest = null
			if by != "lodger":
				g = Guest.new()
				g.id = 900
				g.species = by
				g.seed = 3
				g.state = "waiting"
				g.spot = 1
				g.need = Data.SPECIES[by].wants.keys()[0]
				g.x = 2.35
				g.z = Shop.spot_z(1, n.dm)
				g.heading = -PI / 2.0
				n.guests = [g]
			for i in 6:
				world.keep()
				world.update(1.0 / 30.0)
			var heard := ears.heard.size()
			var k := KillScene.make(by, world, g)
			var ended := [false]
			k.over.connect(func() -> void: ended[0] = true)
			k.play()
			var t := 0.0
			while not ended[0] and t < 30.0:
				world.update(1.0 / 30.0, 1.0 / 30.0, 1.0)
				k.shot()
				t += 1.0 / 30.0
			check(ended[0], "%s, clerk at %.1f, %.1f: does not end" % [by, n.clerk.x, n.clerk.z])
			check(ears.heard.size() == heard, "%s, clerk at %.1f, %.1f: %s" % [by, n.clerk.x, n.clerk.z, ears.heard.slice(heard, heard + 1)])
			world.end_night()
			await process_frame


func test_done_for_at_the_near_side() -> void:
	await _done_for([Vector2(1, 1), Vector2(0.5, 1), Vector2(0.2, 1)], KillScene.ALL)


func test_done_for_at_the_far_side() -> void:
	await _done_for([Vector2(1, 0), Vector2(1, 0.5), Vector2(0.5, 0)], KillScene.ALL)


func test_done_for_at_the_counter() -> void:
	await _done_for([Vector2(0, 0.3), Vector2(0, 0.9), Vector2(0.4, 0.5)], KillScene.ALL)
