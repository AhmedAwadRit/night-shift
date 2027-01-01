extends "res://tests/game/kit.gd"
## Before opening time, and speaking first: the night waits for the clock, what was done until then is kept, and
## nobody says what they want until somebody asks.


func _dirt() -> int:
	var sum := 0
	var g: Grime = app.mode.night.grime
	for i in range(0, g.data.size(), 2):
		sum += g.data[i]
	return sum


func _walk_to(target: Dictionary) -> void:
	var n: Night = app.mode.night
	check(n.walk_to(0.0, 0.0, target), "a way to the %s" % target.kind)
	await wait_for(func() -> bool: return not n.clerk.path, "getting there", 20.0)


func _night_one() -> Night:
	await start(["--title", "--saves", clean()])
	await on_screen("title")
	app.ui.screen("title").act("new")
	await in_mode("night")
	await read_all()
	# Nobody to show round.
	app.mode.ropes(false)
	return app.mode.night


func test_nothing_begins_before_the_clock() -> void:
	var n := await _night_one()
	app.switches.fast = 20.0
	same([n.phase, n.clock], ["prep", Night.EARLY], "before opening time")
	await wait_for(func() -> bool: return n.t > 60.0, "a minute goes by", 20.0)
	same([n.phase, n.clock, n.guests.size(), n.bus.phase], ["prep", Night.EARLY, 0, "away"], "and nothing has happened")
	# Some work.
	var dirty := _dirt()
	app.controls.mop_on = true
	n.walk_to(3.0, 2.0)
	await wait_for(func() -> bool: return not n.clerk.path, "there", 20.0)
	same(n.clerk.mopping, false, "nobody mops without a mop")
	app.controls.mop_on = false
	await _walk_to({"kind": "mop"})
	await wait_for(func() -> bool: return not n.mop_at, "out of its corner", 5.0)
	app.controls.mop_on = true
	n.walk_to(4.2, 2.4)
	await wait_for(func() -> bool: return n.tally.mopped > 1.0, "some mopping", 20.0)
	app.controls.mop_on = false
	await wait_for(func() -> bool: return not n.clerk.path, "done", 20.0)
	under(_dirt(), dirty, "it is cleaner now")
	var shelf: SlotRef = n.slots.filter(func(r: SlotRef) -> bool: return r.state.product == "newspaper")[0]
	shelf.state.qty = 1
	Stockroom.put(app.save, "newspaper", Stockroom.BOX)
	await _walk_to({"kind": "stock"})
	await on_screen("stockroom", 5.0)
	app.ui.screen("stockroom").act("take", {"id": "newspaper"})
	same(n.clerk.crate, Stockroom.BOX, "a box")
	await _walk_to({"kind": "slot", "ref": shelf})
	await wait_for(func() -> bool: return not n.clerk.filling, "emptied", 5.0)
	same(shelf.state.qty, Shop.cap_of(app.save, shelf.kind), "a full shelf")
	# Not yet.
	await _walk_to({"kind": "punch"})
	await on_screen("ask", 5.0)
	check("night 1" in app.ui.screen("ask").data.text, "the question names the night")
	app.ui.screen("ask").act("no")
	await frames(20)
	same(n.phase, "prep", "no means not yet")
	# To the catalogue and back.
	dirty = _dirt()
	var money := app.save.money
	await tap_key(KEY_R)
	await in_mode("day")
	await read_all()
	app.ui.screen("day").act("open_up")
	await in_mode("night")
	check(app.mode.night != n, "a night set up again")
	n = app.mode.night
	same([n.phase, _dirt()], ["prep", dirty], "still before opening, and as clean as it was left")
	over(n.tally.mopped, 1.0, "the mopping counts")
	shelf = n.slots.filter(func(r: SlotRef) -> bool: return r.state.product == "newspaper")[0]
	same(shelf.state.qty, Shop.cap_of(app.save, shelf.kind), "the shelf is still full")
	at_least(money, app.save.money, "and nobody was paid for it")
	await _walk_to({"kind": "punch"})
	await on_screen("ask", 5.0)
	app.ui.screen("ask").act("yes")
	await wait_for(func() -> bool: return n.phase == "shift", "open", 5.0)
	await wait_for(func() -> bool: return n.clock > 22 * 60.0 - 1.0, "the hands go round to ten", 20.0)
	await wait_for(func() -> bool: return n.guests.size() > 0, "and somebody comes", 30.0)


func test_asked_once() -> void:
	var n := await _night_one()
	n.clock_in()
	app.switches.fast = 20.0
	await wait_for(func() -> bool: return n.guests.any(func(g: Guest) -> bool: return g.ready), "somebody at the counter", 60.0)
	app.switches.fast = 1.0
	var g := n.guests[0]
	# Somebody with a story would sit down to it instead.
	g.folk = ""
	check(g.says == null, "who says nothing")
	same(g.bus, -1, "and has no bus to catch")
	var seen: Array[String] = []
	n.clerk.x = 0.6
	n.clerk.z = g.z
	n.clerk.heading = PI / 2.0
	n.events.clear()
	for i in 90:
		var inp := NightInput.new()
		inp.act = i % 6 == 0
		n.update(1.0 / 60.0, inp)
		for e in n.events:
			seen.append(e.e)
		n.events.clear()
	same([seen.count("ask"), g.ready, g.says.tone if g.says else ""], [1, false, "ask"], "asked many times, said once")
	over(seen.count("talk"), 1, "and repeated on request")
	same(n.tally.refused, 0, "nothing was handed over by mistake")


## The supplier's computer is on the wall behind the far end of the counter.
func test_the_computer_waits_for_the_customer() -> void:
	var n := await _night_one()
	n.clock_in()
	n.visits.clear()
	var g := Guest.new()
	g.id = 77
	g.species = "person"
	g.need = "sore"
	g.line = "My head."
	g.state = "waiting"
	g.ready = true
	g.chatted = true
	g.bus = -1
	g.x = 2.55
	g.z = 4.8
	g.patience = 60.0
	n.guests.assign([g])
	n.clerk.x = 0.6
	n.clerk.z = 4.8
	n.clerk.heading = PI / 2.0
	n.events.clear()
	var seen: Array[String] = []
	for i in 90:
		var inp := NightInput.new()
		inp.act = i % 6 == 0
		n.update(1.0 / 60.0, inp)
		for e in n.events:
			seen.append(e.e)
		n.events.clear()
	same([seen.count("computer"), seen.count("ask")], [0, 1], "facing them, it is them")
	over(seen.count("talk"), 1, "as often as one likes")
	n.clerk.heading = -PI / 2.0
	n.update(1.0 / 60.0, NightInput.new())
	same(n.clerk.target.kind if n.clerk.target else "", "computer", "turned to the wall, it is the computer")


func test_nobody_asks() -> void:
	var n := await _night_one()
	n.clock_in()
	var seen: Dictionary[String, int] = {}
	var still := NightInput.new()
	for i in 60 * 400:
		n.update(1.0 / 60.0, still)
		for e in n.events:
			if e.has("g") and e.g.id == 1:
				seen[e.e] = seen.get(e.e, 0) + 1
		n.events.clear()
		if seen.has("walkout"):
			break
	same([seen.get("hail", 0), seen.has("bell"), seen.get("ask", 0), seen.get("walkout", 0)], [1, true, 0, 1], "a hand, the bell, and in the end they go")
