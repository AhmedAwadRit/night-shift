extends "res://tests/ui/kit.gd"


func test_a_loan_and_what_was_not_there_are_on_it_only_when_there_is_one() -> void:
	var d := UiShopStandIn.result(6)
	var r: Night.Result = d.result
	var words := func(loan := {}) -> Array: return UiReceipt.rows(r, d.save, [], false, [], loan).map(func(q: Dictionary) -> String: return q.get("a", ""))
	for w: String in ["Back to Odete", "Still owed to her", "Not in stock"]:
		check(not words.call().has(w), "no %s" % w)
	r.tally.sorry = 2
	var all: Array = words.call({"paid_back": 8.0, "owed": 12.0})
	for w: String in ["Back to Odete", "Still owed to her", "Not in stock"]:
		check(all.has(w), w)


func _put(met := []) -> UiStack:
	var d := UiShopStandIn.result(6)
	d.met = met
	return put_up([UiReceipt, d])


func test_it_prints_a_line_at_a_time_and_then_waits() -> void:
	var s := _put()
	var r: UiReceipt = s.top()
	r.set_process(false)
	r._process(0.36)
	check(r._n == 1, "one line at first, not %d" % r._n)
	for i in 200:
		r._process(0.05)
	check(r.finished(), "all of it after ten seconds")


func test_any_press_prints_the_rest_and_only_the_next_one_locks_up() -> void:
	var s := _put()
	var said: Array[String] = []
	s.action_pressed.connect(func(_s: UiScreen, n: String, _d: Dictionary) -> void: said.append(n))
	await frames()
	s.key("act")
	check(said.is_empty() and (s.top() as UiReceipt).finished(), "the first press prints")
	same(called(held(s)), "go", "then the way on is under your hand")
	s.key("act")
	same(said, ["lock_up"] as Array[String], "the second")


func test_the_sums_on_it_add_up() -> void:
	var d := UiShopStandIn.result(6)
	var r: Night.Result = d.result
	var rows := UiReceipt.rows(r, d.save)
	var by := {}
	for q in rows:
		by[q.get("a", "")] = q.get("b", "")
	var bonus := 0.0
	for g in r.goals:
		bonus += g.pay if g.done else 0.0
	same(by["Made tonight"], Ui.euro2(r.tally.sales + r.tally.tips + r.tally.impulse + r.tally.coins - r.tally.stock + bonus), "made tonight")
	same(by["In the till"], Ui.euro2(d.save.money), "in the till")
	check(by.has("Grabbed in passing") and by.has("Coin machines") and by.has("Stayed to help"), "what there was is on it")
	r.tally.impulse = 0.0
	r.tally.coins = 0.0
	r.tally.helped = 0
	var fewer := UiReceipt.rows(r, d.save).map(func(q: Dictionary) -> String: return q.get("a", ""))
	check(not fewer.has("Grabbed in passing") and not fewer.has("Coin machines") and not fewer.has("Stayed to help") and fewer.has("Tips"), "what there was not is not, but for the tips")


func test_the_till_ends_on_what_is_in_it() -> void:
	var s := _put()
	var r: UiReceipt = s.top()
	await frames()
	s.key("act")
	same(r._till._money, (r.data.save as Save).money, "the till says")
	same(snappedf(r._paid, 0.01), snappedf((r.data.result as Night.Result).bonus, 0.01), "the bonuses went in one by one")


func test_two_fingers_on_a_trackpad_scroll_it_and_the_credits() -> void:
	var s := _put()
	await frames()
	s.key("act")
	var c := put_up([UiCredits, {}])
	await frames()
	# The receipt rests at its end and can only go back, the credits start at the top.
	for which: Array in [[s.top(), "_up", -1.0], [c.top(), "_out", 1.0]]:
		var screen: Control = which[0]
		var before: float = screen.get(which[1])
		var e := InputEventPanGesture.new()
		e.position = screen.size / 2.0
		e.delta = Vector2(0.0, which[2])
		screen._gui_input(e)
		check(screen.get(which[1]) - before > 1.0, "%s moves: from %s to %s" % [which[1], before, screen.get(which[1])])
