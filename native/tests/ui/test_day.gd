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
	s.key("act")
	await frames(4)
	check(save.fixtures[-1].slots[0].product != "", "filled")
	if _walk("side.1"):
		s.key("act")
		await frames(4)
		same(d.sel.index, 1, "the other side of it")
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
	check(held(s) != null, "and something is under your hand still")


func test_pressing_what_is_there_takes_it_away() -> void:
	await _open()
	var r: SlotRef = null
	for q in Shop.all_slots(save):
		if q.state.product and not Shop.is_machine(q.kind):
			r = q
			break
	d.pick(r.uid, r.index)
	await frames(6)
	same(called(held(s)), "here", "the hand is on what is there")
	s.key("act")
	await frames(4)
	same(r.state.product, "", "gone")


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
