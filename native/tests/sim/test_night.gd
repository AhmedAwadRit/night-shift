extends "res://tests/sim/kit.gd"
## tests/night.test.ts in the browser version.

# ------------------------------------------------------------- serving people


func test_the_right_thing_pays_thanks_and_teaches() -> void:
	for sp in Data.SPECIES_IDS:
		for need in Data.SPECIES[sp].wants:
			var item := Data.SPECIES[sp].wants[need].item
			var what := "%s %s" % [sp, need]
			var v := visit(sp, need)
			var had := v.s.money
			var got := names(hand(v.n, v.g, item))
			check(got.has("serve"), what + ": no sale")
			at_least(v.s.money, had + Data.PRODUCTS[item].price, what + ": money")
			check(v.g.says and v.g.says.tone == "thanks", what + ": no thanks")
			same(v.n.clerk.hands.size(), 0, what + ": hands")
			check(v.s.learned.has("%s.%s" % [sp, need]), what + ": nothing learned")
			check(v.s.met.has(sp), what + ": not met")
			var t := v.n.tally
			same([t.served, t.perfect, t.harmed, t.refused], [1, 1, 0, 0], what + ": tally")


func test_the_wrong_thing_gives_a_hint_and_not_a_sale() -> void:
	var v := visit("reservoir", "hungry")
	var had := v.s.money
	check(names(hand(v.n, v.g, "sandwich")).has("refuse"), "not refused")
	same(v.s.money, had, "money")
	same(v.n.clerk.hands, ["sandwich"] as Array[String], "hands")
	same(v.g.state, "waiting", "state")
	# A second try still works.
	until(v.n, func() -> bool: return v.g.says and v.g.says.tone == "hint", 6.0)
	check(names(hand(v.n, v.g, "fishflakes")).has("serve"), "the second try")
	same(v.n.tally.perfect, 0, "perfect")


func test_upsets_exactly_the_people_it_should() -> void:
	for sp in Data.SPECIES_IDS:
		for need in Data.SPECIES[sp].wants:
			var v: Visit = null
			for id in Data.PRODUCT_IDS:
				if id == Data.SPECIES[sp].wants[need].item:
					continue
				# Whoever is only puzzled can be handed the next thing. Whoever is upset is no use any more.
				if not v or v.g.state != "waiting":
					v = visit(sp, need)
				var bad := Data.PRODUCTS[id].tags.any(func(t: String) -> bool: return Data.SPECIES[sp].harm.has(t))
				var got := names(hand(v.n, v.g, id))
				var what := "%s to a %s who is %s" % [id, sp, need]
				same(got.has("harm"), bad, what + ": harm")
				same(got.has("refuse"), not bad, what + ": refuse")


func test_only_counts_from_behind_the_counter() -> void:
	var v := visit("person", "hungry")
	stand(v.n, 3.4, v.g.z, -PI / 2.0, ["sandwich"])
	v.n.update(STEP, NightInput.new())
	check(not v.n.clerk.target or v.n.clerk.target.kind != "guest", "served from the wrong side")


func test_a_moth_puts_a_lamp_out_and_a_bulb_puts_it_back() -> void:
	var v := visit("moth", "hungry")
	var n := v.n
	hand(n, v.g, "candles")
	var out := func() -> int:
		for i in n.tubes.size():
			if n.tubes[i] < 0.5:
				return i
		return -1
	until(n, func() -> bool: return out.call() >= 0, 20.0)
	var i: int = out.call()
	var at := n.tube_at[i]
	under(n.light_at(at[0], at[1]), 0.7, "light under it")
	n.clerk.x = at[0]
	n.clerk.z = at[1]
	n.clerk.hands = ["bulb"]
	n.clerk.path = []
	n.clerk.then = null
	n.update(STEP, NightInput.new())
	same(n.clerk.target, {"kind": "tube", "i": i}, "target")
	var act := NightInput.new()
	act.act = true
	n.update(STEP, act)
	same(n.tubes[i], 1.0, "lamp")
	same(n.clerk.hands.size(), 0, "hands")


func test_a_wet_signal_takes_the_power_out_and_it_comes_back() -> void:
	var v := visit("signal", "hungry")
	hand(v.n, v.g, "water")
	until(v.n, func() -> bool: return v.n.power < 0.1, 20.0)
	until(v.n, func() -> bool: return v.n.power > 0.95, 60.0)


# ------------------------------------------------------------- the floor


func test_shows_people_for_what_they_are_only_where_it_is_clean_and_lit() -> void:
	var v := visit("beetroot", "hungry")
	v.n.grime.splash(v.g.x + 0.5, v.g.z + 1.0, 4.0, 1.0, 0.0, v.n.rng)
	var dirty := v.n.sight(v.g)
	v.n.grime.splash(v.g.x + 0.5, v.g.z + 1.0, 4.0, -1.0, 1.0, v.n.rng)
	over(v.n.sight(v.g), dirty + 0.3, "clean and lit")
	v.n.power = 0.0
	under(v.n.sight(v.g), 0.05, "in the dark")


func test_gets_cleaner_where_you_mop() -> void:
	var n := Night.new(Shop.new_save(2), 5)
	n.clerk.x = 4.0
	n.clerk.z = 6.0
	var was := n.grime.clarity_at(4.5, 6.0, n.gloss)
	var inp := NightInput.new()
	inp.mop = true
	for i in 150:
		inp.mx = JsMath.sin(i / 8.0)
		inp.mz = JsMath.cos(i / 8.0)
		n.update(STEP, inp)
	over(n.tally.mopped, 0.0, "mopped")
	over(n.grime.clarity_at(n.clerk.x, n.clerk.z, n.gloss), was, "underfoot")


# ------------------------------------------------------------- buses


func test_leaves_people_behind_when_nobody_serves_them_and_still_gets_to_morning() -> void:
	var s := Shop.new_save(4)
	s.night = 6
	var n := Night.new(s, 9)
	var seen: Dictionary[String, bool] = {}
	var still := NightInput.new()
	var steps := 0
	while n.phase != "over" and steps < 30 * 60 * 25:
		n.update(STEP, still)
		for e in n.events:
			seen[e.e] = true
		n.events.clear()
		for g in n.guests:
			if not is_finite(g.x + g.z):
				check(false, "%s walked off the map" % g.species)
				return
		steps += 1
	same(n.phase, "over", "phase")
	same(n.guests.size(), 0, "people still there")
	same(n.tally.stranded, n.tally.total, "stranded")
	for e: String in ["bus-honk", "strand", "walkout", "dawn", "over"]:
		check(seen.has(e), "there was no " + e)


func test_a_stranded_customer_helps_out_once_they_are_looked_after() -> void:
	var v := visit("statue", "sore")
	var n := v.n
	var g := v.g
	until(n, func() -> bool: return g.state == "stranded", 90.0)
	n.clerk.x = g.x + 0.6
	n.clerk.z = g.z
	n.clerk.hands = ["glue"]
	n.clerk.path = []
	n.clerk.then = null
	until(n, func() -> bool: return not g.path, 30.0)
	stand(n, g.x + 0.6, g.z, -PI / 2.0, ["glue"])
	press(n)
	until(n, func() -> bool: return g.state == "helping" or g.state == "leaving", 20.0)
	same(n.tally.helped, 1, "helped")


func test_a_bus_comes_sooner_when_asked() -> void:
	var early := Night.new(Shop.new_save(4), 9)
	var ring := NightInput.new()
	ring.skip = true
	until(early, func() -> bool: return early.bus.phase == "open", 40.0, ring)
	var late := Night.new(Shop.new_save(4), 9)
	until(late, func() -> bool: return late.bus.phase == "open", 40.0)
	under(early.t, late.t - 10.0, "arrival")


func test_a_bus_waits_half_as_long_again_for_patient_players() -> void:
	var a := Night.new(Shop.new_save(4), 9).plan[0].dwell
	var b := Night.new(Shop.new_save(4), 9, true).plan[0].dwell
	same(b, JsMath.round(a * 1.5), "dwell")


# ------------------------------------------------------------- the bonuses


func test_does_not_reward_getting_nothing_wrong_by_doing_nothing() -> void:
	var few := func(served: int, refused: int) -> Night.Goal:
		var n := visit("person", "hungry").n
		n.tally.total = 10
		n.tally.served = served
		n.tally.refused = refused
		for q in n.goals():
			if q.id == "first-time":
				return q
		return null
	for p: Array in [[0, 0, false, "0 served"], [4, 0, false, "4 served"], [5, 0, true, ""], [9, 1, true, ""], [9, 2, false, "2 wrong"]]:
		var g: Night.Goal = few.call(p[0], p[1])
		same(g.done, p[2], "%d served, %d wrong" % [p[0], p[1]])
		if p[3]:
			same(g.missed, p[3], "%d served, %d wrong" % [p[0], p[1]])


# ------------------------------------------------------------- the last bus


func _ready_for_it(told := true) -> Save:
	var s := Shop.new_save(4)
	s.night = 12
	for sp in Data.SPECIES_IDS:
		if sp != "person":
			s.found.append(sp)
			s.trust[sp] = 9.0
	if told:
		s.taught.append("last")
	return s


func _to_dawn(n: Night) -> void:
	n.plan.resize(1)
	n.plan[0].pax = []
	n.bus.wait = 0.1
	until(n, func() -> bool: return n.phase == "last" or n.phase == "over", 60.0)


func test_the_last_bus_waits_until_everything_is_found_and_odete_has_said_so() -> void:
	var n := Night.new(_ready_for_it(false), 3)
	_to_dawn(n)
	same(n.phase, "over", "before she has said so")
	var m := Night.new(_ready_for_it(), 3)
	_to_dawn(m)
	same(m.phase, "last", "after")


func test_the_last_bus_can_be_boarded_or_not() -> void:
	for p: Array in [[{"kind": "board", "x": Night.BUS.off}, "left"], [{"kind": "stay"}, "stayed"]]:
		var s := _ready_for_it()
		var n := Night.new(s, 3)
		_to_dawn(n)
		until(n, func() -> bool: return n.bus.phase == "open", 20.0)
		check(n.walk_to(0.0, 0.0, p[0]), "no way to %s" % p[0].kind)
		until(n, func() -> bool: return s.ended != "", 30.0)
		same(s.ended, p[1], p[0].kind)


func test_the_last_bus_only_comes_once() -> void:
	var s := _ready_for_it()
	s.ended = "stayed"
	var n := Night.new(s, 3)
	_to_dawn(n)
	same(n.phase, "over", "phase")


# ------------------------------------------------------------- getting to know people


func test_it_takes_a_few_good_visits_before_somebody_gives_something_back() -> void:
	var s := Shop.new_save(3)
	var visits := 0
	while visits < 20 and not s.found.has("moth"):
		var v := visit("moth", "hungry", func(q: Save) -> void:
			q.trust = s.trust
			q.found = s.found
			q.learned = s.learned)
		hand(v.n, v.g, "socks")
		until(v.n, func() -> bool: return v.g.state != "thanking" and v.g.state != "waiting", 20.0)
		visits += 1
	same(s.found, ["moth"] as Array[String], "found")
	same(Shop.trust_level(s, "moth"), 3, "trust")
	over(visits, 4, "visits")
	under(visits, 12, "visits")


# ------------------------------------------------------------- not in the browser version's tests


func test_a_machine_shows_how_far_along_it_is() -> void:
	var n := Night.new(Shop.new_save(3), 11)
	var cup: SlotRef = n.slots.filter(func(s: SlotRef) -> bool: return s.kind == "coffee")[0]
	same(n.brewing(cup), 0.0, "with a cup standing ready")
	cup.state.qty = 0
	var was := 0.0
	until(n, func() -> bool:
		check(n.brewing(cup) >= was or cup.state.qty == 1, "went backwards")
		was = n.brewing(cup)
		return cup.state.qty == 1, 6.0)
	same(n.brewing(cup), 0.0, "once it is poured")
