extends "res://tests/sim/kit.gd"
## The third brief's later wishes: the basket that goes back, the hand basket, orders of more than one thing, saying that
## there is none, selling goods back, and Odete's loan. Also who needs asking in, and what is on of a Saturday.

func near(got: float, want: float, by: float, what: String) -> bool:
	return check(absf(got - want) <= by, "%s: %.2f and not %.2f" % [what, got, want])


func _night(at := 4, mine := func(_s: Save) -> void: pass) -> Night:
	var s := Shop.new_save(5)
	s.night = at
	s.taught.append("mop")
	s.money = 100.0
	Stockroom.open_up(s)
	mine.call(s)
	return Night.new(s, 77, false, Rules.new())


## Somebody at the counter who has said what they want.
func _guest(n: Night, species := "person", need := "hungry", i := 0) -> Guest:
	var g := Guest.new()
	g.id = 900 + i
	g.species = species
	g.need = need
	g.line = "I am hungry."
	g.bus = -1
	g.patience = 90.0
	g.state = "waiting"
	g.x = Shop.SPOT_X
	g.z = Shop.spot_z(i, n.dm)
	g.says = Guest.Says.new(g.line, "ask")
	n.guests.append(g)
	return g


func _behind(n: Night, z := 2.6) -> void:
	n.clerk.x = 0.55
	n.clerk.z = z
	n.clerk.heading = PI / 2.0


func _heard(n: Night, what: String) -> Array:
	return n.events.filter(func(e: Dictionary) -> bool: return e.e == what)


func test_the_clock_is_nowhere_near_the_curtain() -> void:
	var n := _night()
	var clock := n.punch_clock()
	check(absf(clock[1] - Shop.stock_z(n.dm.d)) > 2.2, "more than two steps apart")
	check(absf(clock[1] - (n.dm.d - Night.COMPUTER)) > 0.85, "and not on top of the computer")
	for at: Array in [[clock[1], "punch"], [Shop.stock_z(n.dm.d), "stock"], [n.dm.d - Night.COMPUTER, "computer"]]:
		n.clerk.x = 0.62
		n.clerk.z = at[0]
		for h: float in [-PI / 2.0, 0.0, PI]:
			n.clerk.heading = h
			var t: Variant = n._pick_target()
			check(t != null and t.kind == at[1], "in front of the %s it is the %s, whichever way one looks: %s" % [at[1], at[1], t])


func test_an_empty_basket_goes_back() -> void:
	var n := _night()
	var c := n.clerk
	var shelf: SlotRef = n.slots.filter(func(r: SlotRef) -> bool: return r.state.product == "newspaper")[0]
	shelf.state.qty = 0
	Stockroom.put(n.save, "newspaper", 10)
	var had := Stockroom.has(n.save, "newspaper")
	c.x = shelf.x - 0.9
	c.z = shelf.z + 0.1
	check(n.fetch_box("newspaper"), "a box of newspapers")
	same(c.crate, 5, "five in it")
	n._use_slot(shelf)
	for i in 90:
		n._goods(STEP)
	same(shelf.state.qty, 5, "all on the shelf")
	check(c.empty and not c.crate, "and the basket is still in their arms")
	check(_heard(n, "emptied").size() == 1, "said once")
	# Out of the way for a moment.
	n.set_down()
	check(not c.empty and n.basket_out(), "it stands on the floor")
	same(n.save.loose.size(), 0, "with nothing in it")
	n.events.clear()
	n.interact({"kind": "stock"})
	check(not n.rummaging and _heard(n, "no-basket").size() == 1, "no second one until the first is back")
	n.interact({"kind": "box", "box": n.boxes[0]})
	check(c.empty and not n.basket_out(), "picked up again, as empty as it was")
	n.interact({"kind": "stock"})
	check(not c.empty and not c.crate, "behind the curtain")
	n.interact({"kind": "stock"})
	check(n.rummaging, "and now there is one to fill")
	same(Stockroom.has(n.save, "newspaper"), had - 5, "five fewer behind it, and no more")


func test_a_basket_on_the_arm_and_on_the_counter() -> void:
	var n := _night(4, func(s: Save) -> void: s.up.basket = 1)
	var c := n.clerk
	same(n.carry, 3, "three things on the arm")
	c.hands.assign(["water", "crisps", "socks"])
	_behind(n)
	n.interact({"kind": "basket"})
	check(n.orders.stands and not c.hands, "it stands on the counter, and the hands are free")
	same(n.orders.inside, ["water", "crisps", "socks"] as Array[String], "with everything in it")
	same(n.carry, 1, "one thing in the hand now")
	same(n.offered(), "socks", "the last one comes first")
	n.orders.turn(1)
	same(n.offered(), "crisps", "then the one before")
	var g := _guest(n, "person", "thirsty", 1)
	g.line = "I am thirsty."
	_behind(n, g.z)
	n.orders.turn(1)
	same(n.offered(), "water", "and the water")
	check(n._pick_target().kind == "guest", "whoever stands there can be given it")
	n.interact({"kind": "guest", "guest": g})
	check(g.state in ["paying", "thanking"], "handed straight out of the basket: %s" % g.state)
	same(n.orders.inside.size(), 2, "two left")
	check(not c.hands, "nothing stays in the hand")
	# The wrong thing goes back in.
	var h := _guest(n, "person", "hungry", 2)
	n.interact({"kind": "guest", "guest": h})
	same(n.orders.inside.size(), 2, "what nobody wanted is back in the basket")
	check(not c.hands and h.tries == 1, "and that was a mistake")
	c.x = 3.5
	same(n.offered(), "", "nothing from the other side of the shop")
	_behind(n)
	n.interact({"kind": "basket"})
	check(not n.orders.stands and c.hands.size() == 2, "and up it goes again")


func test_hot_things_go_cold() -> void:
	for lined: bool in [false, true]:
		var n := _night(4, func(s: Save) -> void: s.up.basket = 2 if lined else 1)
		n.clerk.hands.assign(["coffee", "crisps"])
		n.clerk.made.assign([{"id": "coffee", "how": {"grade": "right"}}])
		n.orders.step(Orders.COLD - 1.0)
		check(not Orders.cold(n.clerk.made[0]), "still hot")
		_behind(n)
		n.orders.use()
		n.orders.step(2.0)
		same(Orders.cold(n.orders.made[0]), not lined, "a minute and a quarter later, %s a lining" % ("with" if lined else "without"))


func test_more_than_one_thing() -> void:
	var n := _night(4)
	var g := _guest(n, "person", "hungry")
	g.says = null
	g.ready = true
	n._ask(g)
	check(g.also.size() == 1, "the first big order is a small one: %s" % [g.also])
	check(g.says.text.contains(Orders.things(g.also)), "and they say so: %s" % g.says.text)
	g.also.assign(["water", "socks"])
	_behind(n, g.z)
	var money := n.save.money
	n.clerk.hands.assign(["water"])
	n.offer(g)
	check(g.state == "waiting" and g.also == (["socks"] as Array[String]), "the water first")
	same(g.tries, 0, "which is no mistake")
	n.clerk.hands.assign([g.want().item])
	n.offer(g)
	check(g.state == "waiting" and not g.main.is_empty(), "then what they came for")
	check(g.says.text == Data.ALSO.rest % "a pair of socks", "and they say what is missing: %s" % g.says.text)
	n.clerk.hands.assign(["crisps"])
	n.offer(g)
	same(g.tries, 1, "crisps they did not ask for")
	check(g.says.text.contains("socks"), "they say it again")
	n.clerk.hands.assign(["socks"])
	n.offer(g)
	check(g.state in ["paying", "thanking"], "that was all of it")
	var sum: float = Data.PRODUCTS.water.price + Data.PRODUCTS.socks.price + Data.PRODUCTS[g.want().item].price
	if g.state == "paying":
		near(g.bill.price, sum, 0.01, "one bill for everything")
		n.settle(g, g.bill.due)
	check(n.save.money >= money + sum - 0.01, "and paid for")
	same(n.tally.served, 1, "one customer")
	# Never on the first nights, and nothing that hurts them.
	check(Orders.new(_night(3), 1)._due == false, "not before the fourth night")
	var moth := _guest(n, "moth", "hungry", 1)
	for id in n.orders._on_sale(moth):
		check(not Night._upsets(id, "moth"), "a moth does not ask for %s" % id)


func test_there_is_none() -> void:
	var n := _night(4)
	var g := _guest(n, "person", "hungry")
	var what := g.want().item
	n.phase = "shift"
	var lamps := n.danger.lamps
	n.orders.sorry(g)
	check(g.state == "waiting" and g.tries == 1, "the %s is right there" % what)
	check(n.danger.lamps < lamps, "which is a mistake")
	lamps = n.danger.lamps
	for s in n.slots:
		if s.state.product == what:
			s.state.qty = 0
	n.save.stock.erase(what)
	g.also.assign(["water"])
	n.events.clear()
	n.orders.sorry(g)
	check(g.state != "waiting" and g.says.tone == "note", "now there is none, and they go: %s, %s" % [g.state, g.says.text])
	near(n.danger.lamps, lamps, 0.001, "and no lamp goes out")
	same(n.tally.sorry, 1, "counted")
	# The rest of the order is still good.
	var h := _guest(n, "person", "thirsty", 1)
	h.also.assign(["chocolate", "socks"])
	n.orders.sorry(h)
	check(h.state == "waiting" and h.also == (["socks"] as Array[String]), "without the chocolate, then: %s" % [h.also])


func test_nobody_is_stuck() -> void:
	var s := Shop.new_save(3)
	s.night = 2
	Stockroom.open_up(s)
	s.money = 0.5
	check(Shop.missing_stock(s).has("candles"), "no candles in the shop")
	check(Daytime.need(s) >= Stockroom.box_price("candles"), "a box of them is needed: %.2f" % Daytime.need(s))
	var all := Stockroom.spare(s, "socks")
	var pieces: int = Stockroom.has(s, "socks") + Stockroom.shelves(s, "socks").out
	var got := Stockroom.send_back(s, "socks")
	near(got, all * Data.PRODUCTS.socks.cost * Stockroom.BACK, 0.01, "less than they cost")
	near(s.money, 0.5 + got, 0.01, "in the till")
	same(Stockroom.has(s, "socks") + Stockroom.shelves(s, "socks").out, pieces - all, "and the socks are gone")
	s.money = 0.5
	var lent := Daytime.borrow(s)
	check(lent > 0.0 and s.money >= minf(Daytime.LENDS, Daytime.need(s)), "Odete lends %.2f" % lent)
	same(Daytime.lends(s), 0.0, "once")
	same(Save.from_data(s.to_data()).owed, lent, "and it is written down")
	s.money = 60.0
	var back := Daytime.pay_back(s)
	near(back, minf(lent, 20.0), 0.01, "half of what is over twenty")
	near(s.owed, lent - back, 0.01, "the rest another day")
	var rich := Shop.new_save(3)
	rich.money = 400.0
	same(Daytime.lends(rich), 0.0, "nothing for somebody who can pay")


func test_somebody_has_to_be_asked_in() -> void:
	var n := _night(5)
	var g := _guest(n, "vampire", "hungry")
	g.state = "entering"
	g.x = Night.DOOR_X
	g.z = -0.6
	g.path = [PackedFloat64Array([Night.DOOR_X, 0.45])]
	n._guest(g, STEP)
	same(g.state, "doorstep", "stops in the doorway")
	for i in 200:
		n._guest(g, STEP)
	check(g.state == "doorstep" and g.z < 0.0, "and stays there")
	n.clerk.x = Night.DOOR_X
	n.clerk.z = 1.0
	n.clerk.heading = PI
	var t: Variant = n._pick_target()
	check(t != null and t.kind == "invite", "the clerk can ask them in")
	n.interact(t)
	for i in 120:
		n._guest(g, STEP)
	check(g.z > 0.2, "and in they come: %.2f" % g.z)


func test_saturdays() -> void:
	same([5, 6, 7, 13, 20].map(Specials.of), ["", "convention", "", "moon", "convention"], "what is on")
	var n := _night(6)
	var dressed := 0
	for p in n.everybody():
		if p.costume:
			dressed += 1
			same(p.species, "person", "only people dress up")
			check(Specials.costumes(6).has(p.costume), "as somebody who has been here: %s" % p.costume)
		if not Data.SPECIES[p.species].human and not p.duty:
			check(p.open or p.species in Data.NEWCOMERS or Data.SPECIES[p.species].night == 6, "%s comes as they are" % p.species)
	check(dressed >= 3, "%d in costume" % dressed)
	for p in _night(13).everybody():
		check(p.species != "person" or p.folk or p.duty, "nobody ordinary under a full moon")


## With room for two and one in hand the button took another one, and round it went: nothing could be put back.
func test_putting_back_with_room_to_spare() -> void:
	var n := _night(4, func(s: Save) -> void: s.up["basket"] = 1)
	var r: SlotRef = n.slots.filter(func(s: SlotRef) -> bool: return s.uid >= 0 and s.state.qty > 2 and not Shop.is_machine(s.kind))[0]
	var id := r.state.product
	var was := r.state.qty
	n.clerk.hands.clear()
	n._use_slot(r)
	n._use_slot(r)
	same([n.clerk.hands.size(), r.state.qty], [2, was - 2], "two taken")
	check(n.put_back({"kind": "slot", "ref": r}) and n.put_back({"kind": "slot", "ref": r}), "both back, one after the other")
	same([n.clerk.hands.size(), r.state.qty], [0, was], "and all is as it was")
	check(not n.put_back({"kind": "slot", "ref": r}), "nothing left to put back")
	# Not the one on top, and not where it does not belong.
	var other: SlotRef = n.slots.filter(func(s: SlotRef) -> bool: return s.uid >= 0 and s.state.qty and s.state.product != id and not Shop.is_machine(s.kind))[0]
	n.clerk.hands.assign([id, other.state.product])
	same(n.goes_back({"kind": "slot", "ref": r}), id, "the one that belongs here")
	n.put_back({"kind": "slot", "ref": r})
	same(n.clerk.hands, [other.state.product], "the other one stays")
	check(not n.put_back({"kind": "slot", "ref": r}), "that one lives somewhere else")
	var behind := Stockroom.has(n.save, other.state.product)
	check(n.put_back({"kind": "stock"}), "but the stockroom takes anything")
	same(Stockroom.has(n.save, other.state.product), behind + 1, "and has it now")
