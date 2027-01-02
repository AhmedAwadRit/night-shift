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
	await read_all()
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


## Whoever counts out money for it gets their change, to the cent.
func _paid(n: Night, g: Guest) -> void:
	if g.state == "paying":
		n.settle(g, g.bill.due)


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
	await wait_for(func() -> bool: return n.tally.served == 1 or g.state == "paying", "handed over", 20.0)
	_paid(n, g)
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
	await wait_for(func() -> bool: return n.tally.served == 1 or g.state == "paying", "they take it all the same", 20.0)
	_paid(n, g)
	same([n.tally.tips, n.tally.perfect, g.says.tone], [0.0, 0, "note"], "but pay nothing for it and say so: %s" % g.says.text)


# ------------------------------------------------------------- sandwiches


## A night with a sandwich counter, without the program round it: [night, somebody hungry at the counter].
func _hungry(luck := 5) -> Array:
	var s := Shop.new_save(7)
	s.night = 4
	s.money = 300.0
	var deli := Daytime.buy_fixture(s, "deli")
	check(deli != null and deli.slots[0].product == "sandwich", "there is room for it, and it knows what it makes")
	var n := Night.new(s, 5, false, Rules.new())
	var g := _guest("person", "hungry", luck)
	g.state = "waiting"
	g.order = Handmade.order(g, false, true)
	g.says = Guest.Says.new("Is there anything to eat?", "ask")
	n.guests.append(g)
	n.phase = "shift"
	return [n, g]


func _slot(n: Night, kind: String) -> SlotRef:
	return n.slots.filter(func(r: SlotRef) -> bool: return r.kind == kind and r.state.product == "sandwich")[0]


func test_a_sandwich_made_here() -> void:
	same(Handmade.order(_guest("person", "hungry"), false), {}, "without the counter nobody says how")
	for sp: String in ["moth", "fossil"]:
		var h := _guest(sp, "hungry")
		Handmade.order(h, false, true)
		same(Handmade.of(h), "hotdog" if sp == "fossil" else "sandwich", "%s, hungry, and a counter" % sp)
	var all := _hungry()
	var n: Night = all[0]
	var g: Guest = all[1]
	var board := _slot(n, "deli")
	same(n.at_machine(board), "make", "theirs is made")
	n._use_machine(board)
	same([n.bench.id, n.bench.order, g.ordered], ["sandwich", g.order, true], "and they have said how")
	n.made(board, "sandwich", Handmade.rightly("sandwich", g.order))
	n.offer(g)
	_paid(n, g)
	same([g.state, n.clerk.hands.size(), n.clerk.made.size()], ["thanking", 0, 0], "handed over")
	same(n.tally.sales, Data.PRODUCTS.sandwich.price + 1.0, "for a euro more")


func test_one_out_of_the_fridge_and_one_off_the_board() -> void:
	var all := _hungry()
	var n: Night = all[0]
	var g: Guest = all[1]
	var c := n.clerk
	var board := _slot(n, "deli")
	var fridge := _slot(n, "fridge")
	var there := fridge.state.qty
	n._use_slot(fridge)
	same([c.hands, c.made.size(), fridge.state.qty], [["sandwich"] as Array[String], 0, there - 1], "one out of the fridge")
	n._use_machine(board)
	n.made(board, "sandwich", Handmade.rightly("sandwich", g.order))
	same([c.hands.size(), c.made.size(), fridge.state.qty, n.tally.waste], [1, 1, there, 0.0], "it goes back into the fridge, and nothing is thrown away")
	n._use_slot(fridge)
	same([c.hands.size(), c.made.size(), fridge.state.qty, board.state.qty], [1, 0, there - 1, 1], "the other way round it waits on the board")
	n.save.up.basket = 1
	n._use_machine(board)
	same([c.hands.size(), c.made.size()], [2, 1], "one of each")
	n.offer(g)
	_paid(n, g)
	same([c.hands.size(), c.made.size(), n.tally.perfect], [1, 0, 1], "they get the one that was made for them")
	n._reshelve(c.hands.pop_back())
	same([fridge.state.qty, board.state.qty], [there, 0], "and the other is a fridge's business")
	all = _hungry(9)
	n = all[0]
	g = all[1]
	g.ordered = true
	n._use_slot(_slot(n, "fridge"))
	n.offer(g)
	_paid(n, g)
	same([g.state, n.tally.sales, n.tally.botched], ["thanking", Data.PRODUCTS.sandwich.price, 0], "one out of the fridge will do: %s" % g.says.text)


func test_a_sandwich_with_the_keys() -> void:
	await start(["--night", "4", "--seed", "4", "--skill", "expert"])
	await in_mode("night")
	app.mode.ropes(false)
	app.save.money += 300.0
	check(Daytime.buy_fixture(app.save, "deli") != null, "bought")
	app.go(load("res://game/modes/night.gd").new(app))
	await frames(4)
	await in_mode("night")
	app.mode.ropes(false)
	app.ui.clear()
	var n: Night = app.mode.night
	n.walk_to(0.0, 0.0, {"kind": "slot", "ref": _slot(n, "deli")})
	await on_screen("prep", 20.0)
	var s: PrepScreen = app.ui.screen("prep")
	var turns := 0
	while app.ui.is_open("prep") and is_instance_valid(s) and turns < 60:
		turns += 1
		if s.prep.next() and s.at != s.prep.next():
			await tap_key(KEY_D)
		else:
			await tap_key(KEY_E)
		await frames(2)
	await wait_for(func() -> bool: return not app.ui.is_open("prep"), "finished", 5.0)
	await frames(3)
	same([n.clerk.hands, n.clerk.made.size()], [["sandwich"] as Array[String], 1], "in the hand, in %d presses" % turns)
	check(app.save.taught.has("made-sandwich") and UiRecipe.known(app.save).has("sandwich"), "and in the notebook")


## Right beside a shelf there is no room to stand. One gets as near as one can, and that is that.
func test_a_walk_comes_to_an_end() -> void:
	var s := Shop.new_save(7)
	s.fixtures.append(Placed.new(40, "freezer", 2, 2, 0, [SlotState.new("peas", 3), SlotState.new("ice", 3)]))
	var n := Night.new(s, 5, false, Rules.new())
	var inp := NightInput.new()
	inp.mop = true
	for to: Array in [[4.05, 3.1], [3.98, 2.5], [3.0, 3.06], [2.0, 2.2]]:
		for from: Array in [[4.243, 3.142], [4.4, 3.4], [4.4, 1.6], [3.0, 3.6]]:
			n.clerk.x = from[0]
			n.clerk.z = from[1]
			n.clerk.path = [PackedFloat64Array(to)]
			var secs := 0.0
			while n.clerk.path and secs < 6.0:
				n.update(1.0 / 30.0, inp)
				secs += 1.0 / 30.0
			check(secs < 5.0, "from %s to %s in %.1f s" % [from, to, secs])


## Something to eat off the shelf, asked for hot: to the microwave, the time from its door, and over the counter.
func test_hot_with_the_keys() -> void:
	await start(["--night", "2", "--seed", "4"])
	await in_mode("night")
	await read_all()
	var n: Night = app.mode.night
	n.clock_in()
	n.visits.clear()
	n.bus.wait = 900.0
	var g := _guest("person", "hungry")
	g.id = 901
	g.line = "I could eat something."
	g.bus = -1
	g.patience = 900.0
	g.state = "waiting"
	g.x = Shop.SPOT_X
	g.z = Shop.spot_z(0, n.dm)
	n.spots[0] = g
	n.guests.append(g)
	Warmth.plan(n, g)
	n._ask(g)
	same(g.warm, "hot", "the first who asks wants it hot")
	n.clerk.hands.append("sandwich")
	n.clerk.made.clear()
	n.clerk.x = 0.56
	n.clerk.z = Warmth.place(n.dm)[1] - 0.05
	n.clerk.heading = PI / 2.0
	await wait_for(func() -> bool: return n.clerk.target and n.clerk.target.kind == "oven", "the microwave is within reach", 5.0)
	await tap_key(KEY_E)
	if not await on_screen("prep"):
		return
	var s: PrepScreen = app.ui.screen("prep")
	var pressed: Array[String] = []
	while not s.prep.finished and pressed.size() < 12:
		await wait_for(func() -> bool: return s.at != "" and (s.prep.next() != "" or s.prep.finished), "something to do", 30.0)
		same(s.at, s.prep.next(), "the hand lies on what comes next")
		pressed.append(s.at)
		await tap_key(KEY_E)
		await frames(2)
	same(pressed, ["in", "half", "power", "start", "take"] as Array[String], "in, forty seconds, start, out")
	await wait_for(func() -> bool: return not app.ui.is_open("prep"), "back in the shop", 5.0)
	same(n.clerk.made.size(), 1, "one that is hot")
	same(roundi(n.clerk.made[0].get("warm", 0.0)) if n.clerk.made else 0, 40, "for as long as it says on the door")
	n.interact({"kind": "guest", "guest": g})
	check(g.warmed, "and that is how they wanted it")
