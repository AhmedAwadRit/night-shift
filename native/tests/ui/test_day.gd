extends "res://tests/ui/kit.gd"

var s: UiStack
var d: UiDay
var k: UiKeeperStandIn
var save: Save
var sounds: Array[String] = []


func _open(night := 6, money := 400.0, save_: Save = null) -> void:
	save = save_ if save_ else UiShopStandIn.lived_in(night)
	save.money = money
	s = put_up([UiDay, {"save": save}])
	d = s.top()
	k = UiKeeperStandIn.new(save, d)
	sounds.clear()
	Ui.bus.cue.connect(_hear)
	await frames(4)


func _hear(name: String) -> void:
	sounds.append(name)


func sweep() -> void:
	if Ui.bus.cue.is_connected(_hear):
		Ui.bus.cue.disconnect(_hear)
	super()


## Walks to something with the arrows alone.
func _walk(name: String) -> bool:
	var want := UiScreen._named(d, name)
	if not check(want != null, "there is a %s" % name):
		return false
	# Breadth first over where the arrows lead.
	var from: Dictionary[Control, Array] = {held(s): []}
	var todo: Array[Control] = [held(s)]
	while todo:
		var c: Control = todo.pop_front()
		if c == want:
			break
		for m in MOVES:
			c.grab_focus()
			s.key(m)
			var to := held(s)
			if to and not from.has(to):
				from[to] = from[c] + [m]
				todo.append(to)
	if not check(from.has(want), "arrows lead to %s" % name):
		return false
	want.grab_focus()
	return true


func test_a_whole_day_with_keys_alone() -> void:
	await _open()
	var had := save.fixtures.size()
	# To the fittings, buy a rack, turn it, put it down, fill it.
	s.key("next")
	await frames(4)
	if not _walk("f.rack"):
		return
	s.key("act")
	await frames(4)
	check(d.moving(), "it is in your hands")
	s.key("turn")
	s.key("left")
	s.key("right")
	for i in 40:
		if not k.mv.why:
			break
		s.key(MOVES[i % 4])
	await frames(4)
	same(k.mv.why, "", "a place that will do")
	s.key("act")
	await frames(6)
	same(save.fixtures.size(), had + 1, "bought")
	check(d.sel and d.sel.uid == save.fixtures[-1].uid, "it goes straight on to filling it")
	same(called(held(s)), "swap.0", "with the button for that under your hand")
	check(UiScreen._named(d, "p.none") == null and UiDay._first_good(d._scroll, "p.") == null, "and no list of goods before it is asked for")
	s.key("act")
	await frames(6)
	s.key("act")
	await frames(6)
	check(save.fixtures[-1].slots[0].product != "", "filled")
	same(called(held(s)), "swap.0", "back at the shelf, where you were")
	if _walk("swap.1"):
		s.key("act")
		await frames(6)
		same(d.sel.index, 1, "the other side of it")
		s.key("back")
		await frames(6)
		same(called(held(s)), "swap.1", "a way back")
		check(d.sel and not d.sel.get("swap", false), "to the shelf and not further")
	# Sell it again, look at another page, change the counter, and open.
	if _walk("sell"):
		s.key("act")
		await frames(4)
	same(save.fixtures.size(), had, "sold")
	for i in 3:
		s.key("prev")
	await frames(4)
	same(d.tab, "look", "round by the last page to the one before")
	if _walk("c.3"):
		s.key("act")
		await frames(4)
	same(save.style.counter, Data.COUNTERS[3], "the counter")
	s.key("open")
	await frames(2)
	if d.sure:
		s.key("open")
	check(k.heard.has("open_up"), "open")


func test_too_dear_goes_no_further() -> void:
	await _open(6, 5.0)
	s.key("next")
	await frames(4)
	if _walk("f.rack"):
		s.key("act")
	check(not k.heard.has("buy"), "nothing was bought")
	check(sounds.has("ui_no"), "and it said so: %s" % [sounds])


func test_what_is_not_sold_yet_can_be_looked_at_but_not_bought() -> void:
	await _open(3, 999.0)
	s.key("next")
	await frames(4)
	if _walk("f.jukebox"):
		s.key("act")
	check(not k.heard.has("buy"), "not before its night")


func test_opening_with_something_missing_asks_once() -> void:
	await _open(8, 300.0)
	if not check(not Shop.missing_stock(save).is_empty(), "something is missing"):
		return
	s.key("open")
	check(d.sure and not k.heard.has("open_up"), "it asks")
	check(str(d._slip.usual.text).begins_with("People will ask for"), "in words")
	s.key("open")
	check(k.heard.has("open_up"), "and does it the second time")


func test_changing_something_forgets_the_question() -> void:
	await _open(8, 300.0)
	s.key("open")
	s.key("next")
	await frames(3)
	check(not d.sure, "it will ask again")


func test_putting_out_what_is_needed() -> void:
	await _open(8, 300.0)
	var id := Shop.missing_stock(save)[0]
	if _walk("m." + id):
		s.key("act")
		await frames(4)
	check(Shop.is_stocked(save, id), "%s is out" % id)
	check(k.heard.has("put_right"), "asked for as one thing")
	check(held(s) != null, "and something is under your hand still")


func _beginner(money: float) -> Save:
	var v := Shop.new_save(7)
	Stockroom.open_up(v)
	v.night = 3
	v.met.assign(["person", "moth"])
	v.taught.append(UiTour.KNOWN)
	v.money = money
	return v


func test_one_button_gets_everything_that_will_be_asked_for() -> void:
	await _open(3, 300.0, _beginner(300.0))
	var miss := Errands.missing(save)
	if not check(miss.size() > 1, "several things are missing: %s" % [miss]):
		return
	var sum := 0.0
	for e in Errands.of(save):
		check(e.cost > 0.0 and absf(e.cost - e.place - e.box) < 0.001, "%s costs something" % e.id)
		sum += e.cost
	same(called(held(s)), "errands", "it is the first thing under your hand")
	s.key("act")
	await frames(6)
	same(Errands.missing(save).size(), 0, "nothing is missing any more")
	check(absf(300.0 - save.money - sum) < 0.01, "for what it said: %s" % sum)
	for id in miss:
		check(Shop.is_stocked(save, id), "%s has a place" % id)
		check(Stockroom.shelves(save, id).out + Stockroom.has(save, id) + save.ordered.get(id, 0) > 0 or Shop.is_machine(Daytime.holder_for(id)), "and there is some of %s" % id)
	check(UiScreen._named(d, "errands") == null, "and the button is gone")


## The owner clicked "Get it" for a sandwich, and a fridge came.
func test_furniture_is_bought_last() -> void:
	var v := _beginner(300.0)
	var fridge: SlotRef = null
	for r in Shop.all_slots(v):
		if r.kind == "fridge" and r.state.product == "sandwich":
			fridge = r
	if not check(fridge != null, "there is a place for sandwiches"):
		return
	# Water twice, sandwiches nowhere.
	Shop.assign(v, fridge, "water")
	fridge.state.qty = 3
	v.stock.erase("sandwich")
	var water: int = Stockroom.has(v, "water")
	var n := v.fixtures.size()
	await _open(3, 300.0, v)
	var e: Dictionary = Errands.of(save).filter(func(q: Dictionary) -> bool: return q.id == "sandwich")[0]
	same([e.instead, e.holder, snappedf(e.cost, 0.01)], ["water", "", snappedf(Stockroom.box_price("sandwich"), 0.01)], "a box, where there is water twice")
	same(Errands.run(save, ["sandwich"]), ["sandwich"] as Array[String], "got")
	same([save.fixtures.size(), save.ordered.get("sandwich", 0)], [n, 5], "and nothing else")
	check(Shop.is_stocked(save, "sandwich") and Shop.is_stocked(save, "water"), "both have a place")
	over(Stockroom.has(save, "water"), water, "what stood there is behind the curtain")
	same(Errands.in_words([e]), "That buys a box of 5. The bottled water goes behind the curtain to make room.", "and the page says so")


func test_never_an_empty_shelf_for_the_last_money() -> void:
	await _open(3, 16.0, _beginner(16.0))
	var n := save.fixtures.size()
	# Enough for the shelf, and not for the box.
	check(Errands.of(save).all(func(e: Dictionary) -> bool: return e.cost > 16.0), "all of it is too dear")
	same(Errands.run(save, Errands.missing(save)).size(), 0, "nothing is done")
	same([save.fixtures.size(), save.money], [n, 16.0], "and nothing is spent")
	check(UiScreen._named(d, "errands") == null, "nor offered")


func test_nobody_is_stuck_without_money() -> void:
	await _open(3, 2.0, _beginner(2.0))
	same(called(held(s)), "borrow", "she can lend some")
	var sum := Daytime.lends(save)
	s.key("act")
	await frames(6)
	same([save.money, save.owed], [2.0 + sum, sum], "in the till")
	check(UiScreen._named(d, "borrow") == null, "not twice")
	# And what is on the shelves can go back.
	for r in Shop.all_slots(save):
		if r.state.product and not Shop.is_machine(r.kind):
			d.pick(r.uid, r.index)
			await frames(6)
			var id := r.state.product
			var had := [save.money, Stockroom.spare(save, id)]
			var worth := Stockroom.worth(save, id)
			if _walk("back.%d" % r.index):
				s.key("act")
				await frames(6)
			check(had[1] > 0 and absf(save.money - had[0] - worth) < 0.01, "%d of %s for %s" % [had[1], id, worth])
			check(held(s) != null and d.is_ancestor_of(held(s)), "something is under your hand still")
			break


func test_pressing_what_is_there_takes_it_away() -> void:
	await _open()
	var r: SlotRef = null
	for q in Shop.all_slots(save):
		if q.state.product and not Shop.is_machine(q.kind):
			r = q
			break
	d.pick(r.uid, r.index)
	await frames(6)
	s.key("act")
	await frames(6)
	same(r.state.product != "", true, "asking changes nothing")
	if _walk("keep"):
		s.key("act")
		await frames(6)
	check(r.state.product != "" and not d.sel.get("swap", false), "nor does keeping it")
	s.key("act")
	await frames(6)
	if _walk("p.none"):
		s.key("act")
		await frames(6)
	same(r.state.product, "", "gone")
	same((UiScreen._named(d, "swap.%d" % r.index) as UiTicket).look, "need", "and its place asks for something")


func test_a_shelf_says_what_is_on_it_and_how_much() -> void:
	await _open()
	var f: Placed = save.fixtures.filter(func(q: Placed) -> bool: return q.kind == "rack")[0]
	f.slots[0].qty = 3
	d.pick(f.uid, 0)
	await frames(6)
	var all := d.find_children("*", "", true, false).filter(func(n: Node) -> bool: return n is UiGood)
	same(all.size(), f.slots.size(), "only what is on it")
	var g: UiGood = all[0]
	same(g.label, Data.PRODUCTS[f.slots[0].product].name, "what")
	same(g.note, "3 of %d left" % Shop.cap_of(save, f.kind), "how much")
	check(g.still and g.focus_mode == Control.FOCUS_NONE, "that is no button")
	# A click on the thing itself goes to its button, and nowhere else.
	g.push()
	same(called(held(s)), "swap.0", "its button")
	check(not d.sel.get("swap", false), "nothing opened by that")


func _first_day() -> Save:
	var v := Shop.new_save(7)
	v.night = 2
	v.met.assign(["person", "moth"])
	return v


func test_the_first_day_is_shown_around_once() -> void:
	await _open(2, 90.0, _first_day())
	var t := d._tour
	if not check(t != null, "somebody shows you round"):
		return
	await frames(6)
	same([t.step, called(held(s))], ["need", "errands"], "first what is missing")
	s.key("act")
	await frames(8)
	same(t.step, "shelf", "then a shelf")
	check(called(held(s)).begins_with("s."), "under your hand")
	s.key("act")
	await frames(8)
	same(t.step, "replace", "then what is on it")
	s.key("act")
	await frames(8)
	same(t.step, "pick", "then what could be")
	# What is yellow, and that is what it says.
	var yellow: bool = UiDay._first_good(d._scroll, "p.").look == "need"
	var keep: UiGood = UiScreen._named(d, "keep")
	same(t.note.text, UiTour.SAYS.yellow if yellow else UiTour.SAYS.keep if keep and keep.look == "need" else UiTour.SAYS.white, "what it says is what is there")
	s.key("act")
	await frames(8)
	same([t.step, t.note.text], ["sell", UiTour.SAYS.sell], "then that it can be sold again")
	t._t = UiTour.READS * 2.0
	await frames(3)
	same([t.step, t.note.text], ["order", UiTour.SAYS.order], "then where goods come from")
	t._t = UiTour.READS * 2.0
	await frames(3)
	if not d.sel.is_empty():
		s.key("back")
		await frames(6)
	for p: String in ["fittings", "kit", "look", "you"]:
		same(t.step, p, "then the pages")
		if p == "fittings":
			s.key("back")
			await frames(6)
		s.key("next")
		await frames(8)
	same(t.step, "money", "then the till")
	t._t = UiTour.READS + 1.0
	await frames(3)
	same(t.step, "open", "then the door")
	check(not save.taught.has(UiTour.KNOWN), "not over before it is")
	s.key("open")
	check(save.taught.has(UiTour.KNOWN) and k.heard.has("toured"), "and that was it")
	s.clear()
	s.push(UiDay.new(), {"save": save})
	await frames(4)
	same((s.top() as UiDay)._tour, null, "only once")


func test_the_way_round_can_be_put_aside() -> void:
	await _open(2, 90.0, _first_day())
	await frames(4)
	s.key("aside")
	await frames(6)
	check(save.taught.has(UiTour.KNOWN) and k.heard.has("toured"), "with one key")
	check(not d._tour.way.visible and not d._tour.is_inside_tree(), "and it is gone")
	s.key("aside")
	same(k.heard.count("toured"), 1, "once")


func test_the_way_round_waits_for_what_is_on_top() -> void:
	save = _first_day()
	s = put_up([UiDay, {"save": save}])
	d = s.top()
	s.push(UiNote.new(), {"title": "A letter", "text": "From Odete.", "buttons": [["close", "Close"]]})
	await frames(10)
	same(d._tour.step, "", "not a word")
	s.pop()
	await frames(6)
	same(d._tour.step, "need", "until it is gone")
	same(UiTour.wanted({"save": save, "tour": false}), false, "and not at all without hints")


func test_esc_goes_back_one_step_at_a_time() -> void:
	await _open()
	d.pick(save.fixtures[0].uid, 0)
	await frames(4)
	s.key("carry")
	await frames(3)
	check(d.moving(), "moving")
	s.key("back")
	await frames(3)
	check(not d.moving() and k.heard[-1] == "cancel", "put back")
	d.pick(save.fixtures[0].uid, 0)
	await frames(3)
	s.key("back")
	await frames(3)
	check(d.sel.is_empty() and not k.heard.has("menu"), "back to the shelves")
	s.key("back")
	check(k.heard.has("menu"), "and then the menu")


func test_every_reason_for_not_there_has_words() -> void:
	for why: String in ["outside", "taken", "door", "counter", "blocks", "buries"]:
		check(UiDay.WHY.has(why), why)


func test_the_sign_changes_when_you_leave_it() -> void:
	await _open()
	s.key("prev")
	s.key("prev")
	await frames(4)
	if not _walk("sign"):
		return
	for ch in "x":
		var e := InputEventKey.new()
		e.unicode = ch.unicode_at(0)
		e.keycode = KEY_X
		e.pressed = true
		s._input(e)
	same(save.style.sign, "BAY 4", "not while writing")
	s.key("down")
	await frames(4)
	same(save.style.sign, "BAY 4X", "in capitals, once left")


func test_the_day_knows_how_much_room_it_takes() -> void:
	await _open()
	same(d.takes(), Vector2(260, 32), "right and below")


func test_every_colour_has_a_name_of_its_own() -> void:
	for of: Array in [Data.APRONS, Data.COUNTERS, Data.SIGNS] + Wardrobe.book().COLOURS.values():
		var names: Array = of.map(func(c: String) -> String: return Wardrobe.colour_name(c))
		check(names.all(func(n: String) -> bool: return n != ""), "all named: %s" % [names])
		var once: Dictionary[String, bool] = {}
		for n: String in names:
			once[n] = true
		same(once.size(), names.size(), "no two the same: %s" % [names])
	for of: Variant in Data.FLOORS + Data.WALLS:
		same(of.pal_names.size(), of.pals.size(), of.name)
