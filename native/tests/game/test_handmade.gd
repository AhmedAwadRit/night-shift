extends "res://tests/game/kit.gd"
## Coffee and hot dogs made by hand.


func _guest(species: String, need: String, luck := 5) -> Guest:
	var g := Guest.new()
	g.species = species
	g.need = need
	g.seed = luck
	return g


func test_a_steady_hand_gets_everything_right() -> void:
	var kinds := {}
	for luck in 60:
		for g: Guest in [_guest("person", "freezing", luck), _guest("fossil", "hungry", luck)]:
			var id := Handmade.of(g)
			var o := Handmade.order(g, false)
			var how := Handmade.rightly(id, o)
			kinds[Handmade.said(id, o)] = true
			if how.grade != "right":
				check(false, "%s: %s" % [Handmade.said(id, o), how.faults])
	over(kinds.size(), 15, "many ways of taking it")
	for o: Dictionary in [{"cup": "large", "drink": "tea", "milk": true, "sugar": 2, "extra": ""}, {"cup": "small", "milk": false, "sugar": 0, "extra": "can"}]:
		same(Handmade.rightly("coffee", o).grade, "right", Handmade.said("coffee", o))


func test_the_machine_tells_nobody_apart() -> void:
	for sp: String in Data.SPECIES:
		if Data.SPECIES[sp].wants.has("freezing"):
			same(Handmade.of(_guest(sp, "freezing")), "coffee", "%s, freezing" % sp)
	same(Handmade.of(_guest("person", "hungry")), "", "a hungry person wants no hot dog and does not say so")
	same(Handmade.of(_guest("moth", "hungry")), "hotdog", "whoever is not one")
	same(Handmade.order(_guest("person", "sore"), false), {}, "nothing to order for a headache")


func test_held_against_what_was_asked() -> void:
	var black := {"cup": "small", "milk": false, "sugar": 0, "extra": ""}
	var how := Handmade.rightly("coffee", black)
	same(Handmade.judge("coffee", black, how).grade, "right", "theirs")
	var sweet := black.merged({"sugar": 1}, true)
	same([Handmade.judge("coffee", sweet, how).grade, Handmade.judge("coffee", sweet, how).faults.size()], ["nearly", 1], "without the sugar")
	same(Handmade.judge("coffee", {"cup": "large", "milk": true, "sugar": 2, "extra": ""}, how).grade, "wrong", "somebody else's altogether")


## Somebody at the counter who has asked for a coffee, and the clerk at the machine.
func _at_the_machine() -> Night:
	await start(["--night", "3", "--seed", "4", "--skill", "expert"])
	await in_mode("night")
	app.mode.ropes(false)
	var n: Night = app.mode.night
	n.plan[0].pax.clear()
	n.plan[0].pax.append(Routes.Passenger.new("person", "freezing", "It's freezing out there.", 9))
	n.plan[0].dwell = 60.0
	n.visits.clear()
	n.clock_in()
	n.bus.wait = 0.1
	app.switches.fast = 12.0
	await wait_for(func() -> bool: return n.guests.any(func(g: Guest) -> bool: return g.ready), "somebody at the counter", 30.0)
	n.walk_to(0.0, 0.0, {"kind": "guest", "guest": n.guests[0]})
	await wait_for(func() -> bool: return not n.guests[0].ready, "asked", 20.0)
	same(n.guests[0].says.text, "It's freezing out there.", "nothing about a coffee yet")
	app.switches.fast = 1.0
	_machine(n)
	await on_screen("prep", 10.0)
	return n


func _machine(n: Night) -> void:
	n.walk_to(0.0, 0.0, {"kind": "slot", "ref": n.slots.filter(func(r: SlotRef) -> bool: return r.kind == "coffee")[0]})


func test_one_with_the_keys() -> void:
	var n := await _at_the_machine()
	var g := n.guests[0]
	check(g.says.text.ends_with(Handmade.said("coffee", g.order) + "."), "now they say how: %s" % g.says.text)
	var s: PrepScreen = app.ui.screen("prep")
	same(s.prep.order, g.order, "and it is on the slip")
	check(s.data.first, "the first one is shown")
	var left := n.bus.left
	var end := Time.get_ticks_msec() + 60000
	while app.ui.is_open("prep") and is_instance_valid(s) and Time.get_ticks_msec() < end:
		if s._down:
			if not s.prep.held or s.prep.next() != s.prep.held and s.prep.level() > 0.5:
				key(KEY_E, false)
		elif s.at == s.prep.next():
			key(KEY_E)
			await frames(1)
			if not is_instance_valid(s) or not s.prep.held:
				key(KEY_E, false)
		elif s.prep.next():
			await tap_key(KEY_D)
		await frames(1)
	key(KEY_E, false)
	await frames(3)
	check(not app.ui.is_open("prep"), "finished")
	over(n.bus.left, left - 15.0, "the bus has hardly noticed")
	same([n.clerk.hands, n.clerk.made.size()], [["coffee"] as Array[String], 1], "a cup in the hand")
	same(n.clerk.made[0].how.grade, "right", "made right")
	check(app.world.clerk.visible, "and the clerk is there again")
	app.switches.fast = 12.0
	n.walk_to(0.0, 0.0, {"kind": "guest", "guest": g})
	await wait_for(func() -> bool: return n.tally.served == 1, "handed over", 20.0)
	same([n.tally.perfect, n.clerk.hands.size(), n.clerk.made.size()], [1, 0, 0], "and right")


func test_left_alone_it_leaves_nothing() -> void:
	var n := await _at_the_machine()
	var money := n.save.money
	var s: PrepScreen = app.ui.screen("prep")
	await tap_key(KEY_E)
	await frames(10)
	await tap_key(KEY_ESCAPE)
	await wait_for(func() -> bool: return not app.ui.is_open("prep"), "put away", 5.0)
	await frames(10)
	same([n.clerk.hands.size(), n.clerk.made.size(), n.bench, n.save.money], [0, 0, {}, money], "nothing in the hand, nothing paid")
	check(app.world.clerk.visible and not is_instance_valid(app.mode._top), "nothing on the machine")
	check(not s or not is_instance_valid(s) or not s.is_inside_tree(), "and nothing on the screen")
	_machine(n)
	await on_screen("prep", 10.0)
	app.ui.screen("prep").act("done", {"grade": "wrong", "faults": ["x"], "made": Handmade.rightly("coffee", {"cup": "large", "milk": true, "sugar": 2, "extra": "salt"}).made})
	await frames(4)
	app.switches.fast = 12.0
	var g := n.guests[0]
	n.walk_to(0.0, 0.0, {"kind": "guest", "guest": g})
	await wait_for(func() -> bool: return n.tally.served == 1, "they take it all the same", 20.0)
	same([n.tally.tips, n.tally.perfect, g.says.tone], [0.0, 0, "note"], "but pay nothing for it and say so: %s" % g.says.text)
