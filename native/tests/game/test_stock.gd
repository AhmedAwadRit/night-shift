extends "res://tests/game/kit.gd"
## Goods that are counted: nothing is made or lost, whoever carries it about, and there is always a way to go on.


static func everything(n: Night) -> Dictionary:
	var all := {}
	var add := func(id: String, k: int) -> void:
		if id and k:
			all[id] = all.get(id, 0) + k
	for r in Shop.all_slots(n.save):
		if not Shop.is_machine(r.kind):
			add.call(r.state.product, r.state.qty)
	for id in n.save.stock:
		add.call(id, n.save.stock[id])
	for id in n.save.loose:
		add.call(id, n.save.loose[id])
	for id in n.clerk.hands:
		add.call(id, 1)
	# What was made here never stood on a shelf. What was only warmed up did.
	for m in n.clerk.made:
		if m.how or not m.has("warm"):
			all[m.id] -= 1
	return all


## Six nights with the bot, counted ten times a second against what was sold, used up and broken.
func test_nothing_is_made_or_lost() -> void:
	_counted(Shop.new_save(5))


## The same where sandwiches come out of the fridge and off a board.
func test_nothing_is_lost_round_a_board() -> void:
	for basket in 2:
		var s := Shop.new_save(5)
		s.night = 4
		s.money = 300.0
		s.up["basket"] = basket
		check(Daytime.buy_fixture(s, "deli") != null, "bought")
		# A box that will not all go into the fridge: the rest has no place at the board either.
		Shop.deliver(s)
		Stockroom.open_up(s)
		for r in Shop.all_slots(s):
			if r.state.product == "sandwich" and r.kind != "deli":
				r.state.qty -= 1
		_counted(s)


func _counted(s: Save) -> void:
	while s.night <= 6:
		Bot.day_shift(s)
		var coming := s.ordered.duplicate()
		var n := Night.new(s, s.night * 91 + 5, false, Rules.new())
		same(s.ordered, {} as Dictionary[String, int], "what was ordered has come")
		for id: String in coming:
			check(everything(n).get(id, 0) >= coming[id], "%d of %s are in the shop" % [coming[id], id])
		var b := Bot.new(n, Bot.DECENT, Rng.new(5))
		var there := everything(n)
		var wrong := ""
		for i in 30 * 1500:
			if n.phase == "over" or wrong:
				break
			var by_hand := n.clerk.made.filter(func(m: Dictionary) -> bool: return m.how or not m.has("warm")).map(func(m: Dictionary) -> String: return m.id)
			# What is counted here are goods. Whoever comes for the clerk is another test's business.
			n.danger.lamps = Danger.ALL
			n.update(1.0 / 30.0, b.step(1.0 / 30.0))
			if i == 900 and n.van.is_empty():
				s.money += 100.0
				check(n.send_van({"water": 2}), "the van is sent for")
				there["water"] = there.get("water", 0) + 10
			for e in n.events:
				var id: String = e.get("id", "")
				if e.e == "serve":
					id = "" if e.get("handed", false) else e.get("given", id)
				if id and not by_hand.has(id) and e.e in ["serve", "hand", "half"] or e.e == "impulse" or e.e == "knock" or e.e == "spoilt":
					there[id] -= 1
				elif e.e == "tube" and e.on:
					there["bulb"] -= 1
				elif e.e == "salted":
					there["salt"] -= 1
			n.events.clear()
			if i % 3 == 0:
				var now := everything(n)
				for id: String in there:
					if now.get(id, 0) != there[id]:
						wrong = "%.1f s: %d of %s, should be %d" % [n.t, now.get(id, 0), id, there[id]]
		same(wrong, "", "night %d, every piece is somewhere" % s.night)
		same(n.phase, "over", "and it ends")
		n.finish()
		same([s.loose.size(), n.boxes.size(), n.clerk.crate], [0, 0, 0], "and is tidied away")
		if wrong:
			break


func test_boxes() -> void:
	var s := Shop.new_save(5)
	var n := Night.new(s, 1, false, Rules.new())
	same(Stockroom.has(s, "water"), 5, "one box of everything behind the curtain to begin with")
	var shelf: SlotRef = n.slots.filter(func(r: SlotRef) -> bool: return r.state.product == "water")[0]
	shelf.state.qty = 2
	check(n.fetch_box("water"), "a box of water")
	same([n.clerk.box, n.clerk.crate, Stockroom.has(s, "water")], ["water", 5, 0], "in your arms")
	n.clerk.x = shelf.x
	n.clerk.z = shelf.z + 0.9
	n.interact({"kind": "slot", "ref": shelf})
	for i in 90:
		n.update(1.0 / 30.0, NightInput.new())
	same([shelf.state.qty, n.clerk.crate], [5, 2], "three go on, two stay in the box")
	var other: SlotRef = n.slots.filter(func(r: SlotRef) -> bool: return r.state.product == "socks")[0]
	n.interact({"kind": "slot", "ref": other})
	same([other.state.qty, n.clerk.crate], [5, 2], "water does not go with the socks")
	n.set_down()
	same([n.clerk.crate, n.boxes.size(), n.boxes[0].n, s.to_data().stock.water], [0, 1, 2, 2], "set down, and safe on the disk")
	n.interact({"kind": "box", "box": n.boxes[0]})
	same([n.clerk.crate, n.boxes.size()], [2, 0], "and taken up again")
	n.interact({"kind": "stock"})
	same([n.clerk.crate, Stockroom.has(s, "water")], [0, 2], "what is left goes back")
	n.unload({"socks": 200})
	same(n.boxes.slice(0, 4).map(func(b: GoodsBox) -> int: return b.level), [0, 0, 0, 0], "beside each other first")
	var put := n.boxes.size()
	check(put >= 12 and put % Night.STACK == 0, "as many by the door as there is room for: %d" % put)
	same(Stockroom.has(s, "socks"), 205 - put * Stockroom.BOX, "and the rest is behind the curtain")
	n.interact({"kind": "box", "box": n.boxes[0]})
	same(n.boxes.filter(func(b: GoodsBox) -> bool: return b.level == 2).size(), put / Night.STACK - 1, "the pile is one lower")
	n.put_down()
	same([n.boxes.size(), Stockroom.has(s, "socks")], [0, 205], "everything away")


func test_ordering() -> void:
	var s := Shop.new_save(5)
	Stockroom.open_up(s)
	s.money = 20.0
	check(not Stockroom.order(s, {"socks": 3}), "too dear")
	same([s.money, s.ordered.size()], [20.0, 0], "and nothing has happened")
	check(not Stockroom.order(s, {}), "nothing at all is not an order")
	check(Stockroom.order(s, {"water": 2, "newspaper": 1}), "three boxes")
	same([s.money, s.ordered.water, s.ordered.newspaper], [12.5, 10, 5], "paid and on the list")
	var back := Save.from_data(JSON.parse_string(JSON.stringify(s.to_data())))
	same([back.ordered, back.stock, back.finite], [s.ordered, s.stock, true], "kept")
	same(SaveIo._wrong_with(JSON.parse_string(JSON.stringify(s.to_data()))), "", "and a good save")
	Stockroom.cancel(s)
	same([s.money, s.ordered.size()], [20.0, 0], "taken back")
	# A shop with nothing left and nothing in the till gets going again.
	for r in Shop.all_slots(s):
		r.state.qty = 0
	s.stock.clear()
	s.money = 3.0
	Daytime.top_up(s)
	var cart := Stockroom.usual(s)
	check(Stockroom.total(cart) > 0.0 and Stockroom.order(s, cart), "there is always something to open with: %s" % [cart])
	var old := Shop.new_save(3).to_data()
	check(not old.has("stock"), "a game that has not counted yet looks as it did")


func test_moving_a_shelf_loses_nothing() -> void:
	var s := Shop.new_save(5)
	Stockroom.open_up(s)
	var money := s.money
	var r: SlotRef = Shop.all_slots(s).filter(func(q: SlotRef) -> bool: return q.state.product == "socks")[0]
	Shop.assign(s, r, "newspaper")
	same([Stockroom.has(s, "socks"), s.money, r.state.qty], [10, money, 0], "the socks are behind the curtain, not in the till")
	var price := Data.FIXTURES.fridge.price
	Daytime.sell_fixture(s, 2)
	same([Stockroom.has(s, "sandwich"), s.money], [10, money + price], "and the sandwiches, when their fridge is sold")


## The whole way with the keys: ordered by day, brought by the van, carried from the door to its shelf, another box from
## behind the curtain.
func test_with_the_keys() -> void:
	await start(["--day", "3", "--seed", "4", "--skill", "expert"])
	await in_mode("day")
	await read_all()
	var s := app.save
	s.taught.append("shop-tour")
	check(s.finite, "goods are counted from the first day on")
	s.stock.clear()
	s.ordered.clear()
	s.money = 60.0
	for r in Shop.all_slots(s):
		if r.state.product == "water":
			r.state.qty = 1
	await frames(6)
	await tap_key(KEY_R)
	await on_screen("supplier", 5.0)
	await frames(6)
	var u: UiSupplier = app.ui.screen("supplier")
	check(app.get_viewport().gui_get_focus_owner() is UiSupplier.Line, "the hand is on the list")
	same(app.get_viewport().gui_get_focus_owner().id, "water", "on what is needed most")
	await tap_key(KEY_D)
	await tap_key(KEY_D)
	await tap_key(KEY_A)
	same(u.cart, {"water": 1}, "one more, one more, one less")
	await tap_key(KEY_O)
	await frames(4)
	same([s.ordered, s.money, app.ui.is_open("supplier")], [{"water": 5} as Dictionary[String, int], 57.5, false], "ordered and paid")
	app.ui.screen("day").act("open_up")
	await in_mode("night", 20.0)
	await read_all()
	app.mode.ropes(false)
	var n: Night = app.mode.night
	same([n.boxes.size(), s.ordered.size(), n.van.cart], [0, 0, {"water": 5}], "it is in the van")
	app.switches.fast = 4.0
	await wait_for(func() -> bool: return n.porter.walks(), "the driver gets out", 15.0)
	await wait_for(func() -> bool: return app.world._porter != null, "and can be seen", 5.0)
	await wait_for(func() -> bool: return n.boxes.size() == 1, "a box by the door", 15.0)
	check(Delivery.by_door(n.boxes[0]) and n.van.is_empty(), "where they belong, and that was all")
	app.switches.fast = 1.0
	same(n.boxes[0].id, "water", "water")
	n.walk_to(0.0, 0.0, {"kind": "box", "box": n.boxes[0]})
	await wait_for(func() -> bool: return n.clerk.box == "water", "carried", 15.0)
	var shelf: SlotRef = n.slots.filter(func(r: SlotRef) -> bool: return r.state.product == "water")[0]
	var at := n.frontage(shelf, n.clerk.x, n.clerk.z)
	n.walk_to(at[0], at[1])
	await wait_for(func() -> bool: return n.clerk.path.is_empty(), "at the fridge", 15.0)
	n.clerk.heading = atan2(shelf.x - n.clerk.x, shelf.z - n.clerk.z)
	await frames(4)
	same(n.clerk.target.kind if n.clerk.target else "", "slot", "facing it")
	await tap_key(KEY_E)
	await wait_for(func() -> bool: return shelf.state.qty == 5, "filled", 10.0)
	await wait_for(func() -> bool: return n.clerk.filling == null, "done", 5.0)
	same(n.clerk.crate, 1, "one is left over")
	await tap_key(KEY_Q)
	await frames(4)
	same([n.clerk.crate, n.boxes.size()], [0, 1], "and set down")
	Stockroom.put(s, "socks", 10)
	n.walk_to(0.0, 0.0, {"kind": "stock"})
	await on_screen("stockroom", 15.0)
	await app.wait(0.4)
	check(app.world.clerk.visible, "the clerk stands at the curtain meanwhile")
	await tap_key(KEY_E)
	await wait_for(func() -> bool: return not app.ui.is_open("stockroom"), "out again", 5.0)
	same([n.clerk.box, n.clerk.crate, Stockroom.has(s, "socks")], ["socks", 5, 5], "with a box")
	n.walk_to(0.0, 0.0, {"kind": "computer"})
	await on_screen("supplier", 15.0)
	var money := s.money
	await tap_key(KEY_D)
	await tap_key(KEY_O)
	await frames(4)
	check(not app.ui.is_open("supplier") and not n.van.is_empty() and s.money < money - Stockroom.EXPRESS, "the van is on its way")
	var many := n.boxes.size()
	app.switches.fast = 6.0
	await wait_for(func() -> bool: return n.van.is_empty(), "and here", 15.0)
	over(n.boxes.size(), many, "with a box")


func _in_the_middle(c: Control) -> Vector2:
	return c.get_global_transform_with_canvas() * (c.size / 2.0)


## Boxes, the curtain and the computer can be clicked, and a controller gets through both screens.
func test_with_the_mouse_and_a_controller() -> void:
	await start(["--night", "3", "--seed", "4", "--skill", "expert"])
	await in_mode("night")
	await read_all()
	app.mode.ropes(false)
	var n: Night = app.mode.night
	var s := app.save
	s.money = 50.0
	s.stock = {"socks": 5, "water": 5} as Dictionary[String, int]
	n.boxes.clear()
	n.unload({"candles": 5})
	await frames(4)
	var b := n.boxes[0]
	var at := app.world.on_screen(Vector3(b.x, 0.12, b.z))
	var t: Variant = app.mode.under(at)
	same(t.kind if t else "", "box", "the box is under the pointer")
	await click(at)
	await wait_for(func() -> bool: return n.clerk.box == "candles", "fetched with a click", 15.0)
	at = app.world.on_screen(Vector3(0.2, 1.12, n.dm.d - Night.COMPUTER))
	t = app.mode.under(at)
	same(t.kind if t else "", "computer", "the computer is under the pointer")
	await click(at)
	await on_screen("supplier", 15.0)
	await frames(6)
	var u: UiSupplier = app.ui.screen("supplier")
	same(u.cart.size(), 0, "nothing on the list")
	pad(JOY_BUTTON_DPAD_RIGHT)
	pad(JOY_BUTTON_DPAD_RIGHT, false)
	await frames(3)
	same(u.cart.size(), 1, "one with the controller")
	pad(JOY_BUTTON_B)
	pad(JOY_BUTTON_B, false)
	await wait_for(func() -> bool: return not app.ui.is_open("supplier"), "B switches it off", 3.0)
	same(s.money, 50.0, "which costs nothing")
	n.set_down()
	n.walk_to(0.0, 0.0, {"kind": "stock"})
	await on_screen("stockroom", 15.0)
	await frames(6)
	pad(JOY_BUTTON_B)
	pad(JOY_BUTTON_B, false)
	await wait_for(func() -> bool: return not app.ui.is_open("stockroom"), "B comes out again", 3.0)
	same([n.clerk.crate, n.rummaging, s.stock], [0, false, {"socks": 5, "water": 5} as Dictionary[String, int]], "with nothing")
	n.walk_to(2.0, n.dm.d - 1.2)
	await wait_for(func() -> bool: return n.clerk.path.is_empty(), "a step away", 8.0)
	n.walk_to(0.0, 0.0, {"kind": "stock"})
	await on_screen("stockroom", 15.0)
	await frames(6)
	# The screen is put up again for whoever lets go of the controller, and a click on the way would be lost.
	await tap_key(KEY_SHIFT)
	await frames(3)
	var good: Control = null
	for c: Control in app.ui.screen("stockroom").find_children("*", "UiGood", true, false):
		if c.label == "Wool socks":
			good = c
	if check(good != null, "socks are there"):
		await click(_in_the_middle(good))
		await wait_for(func() -> bool: return n.clerk.box == "socks", "a click takes them", 5.0)
