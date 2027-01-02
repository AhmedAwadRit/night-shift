extends "res://tests/game/kit.gd"
## The first evening with somebody who does what Odete says, and nothing else.

var _lines: Array[String] = []
var _marks: Array[String] = []


func _say() -> String:
	var l: Lessons = app.mode.coach.lessons
	return l._steps[l._i].say if l and l.stage else ""


func _go(target: Dictionary) -> void:
	var n: Night = app.mode.night
	if not n.clerk.path and not n.clerk.then:
		n.walk_to(0.0, 0.0, target)


func _shelf(n: Night, ok: Callable) -> Dictionary:
	return {"kind": "slot", "ref": n.slots.filter(ok)[0]}


## One thing at a time, as it is asked for.
func _obey() -> void:
	var n: Night = app.mode.night
	var l: Lessons = app.mode.coach.lessons
	var c := n.clerk
	var say := _say()
	if say == "clear":
		say = "look"
	if say and (not _lines or _lines[-1] != say):
		print("       ", say, " ", Time.get_ticks_msec() / 1000, " s, ", c.hands, " box ", c.box, " ", c.crate)
		_lines.append(say)
		if app.mode.coach.mark():
			_marks.append(say)
	app.controls.mop_on = say == "mop" or say == "look"
	if app.ui.is_open("prep"):
		var s: PrepScreen = app.ui.screen("prep")
		if not s._out:
			s._out = true
			s.act("done", Handmade.rightly("coffee", s.prep.order))
		return
	if app.ui.is_open("stockroom"):
		app.ui.screen("stockroom").act("take", {"id": "newspaper"})
		return
	if app.ui.is_open("supplier"):
		app.ui.screen("supplier").act("order", {"cart": {"crisps": 1}})
		return
	if app.ui.is_open("change"):
		app.ui.screen("change").act("done", {"back": n.bench.till.bill.due})
		return
	if c.path or c.filling:
		return
	match say:
		"walk":
			n.walk_to(3.2, 3.5)
		"corner":
			_go({"kind": "mop"})
		"counter":
			n.walk_to(0.5, 3.0)
		"curtain":
			n.walk_to(0.8, n.dm.d - 0.9)
		"label":
			n.walk_to(5.5, 3.4)
			if c.target != null and c.target.kind == "slot" and not n.looked:
				app.controls.press("inspect")
		"cold":
			n.walk_to(7.5, 1.4)
		"hot":
			n.walk_to(0.6, 1.4)
		"take":
			_go(_shelf(n, func(r: SlotRef) -> bool: return r.state.product == "socks"))
		"back":
			_go(_shelf(n, func(r: SlotRef) -> bool: return r.state.product == "socks"))
		"gone":
			n.walk_to(5.5, 4.6 if c.z < 4.0 else 3.4)
		"make":
			_go(_shelf(n, func(r: SlotRef) -> bool: return r.state.product == "coffee"))
		"order":
			if not app.ui.beside():
				_go({"kind": "computer"})
		"carry":
			_go({"kind": "box", "box": n.boxes.filter(Delivery.by_door)[0]})
		"put":
			_go({"kind": "stock"})
		"crate", "empty":
			_go({"kind": "stock"})
		"fill":
			_go(_shelf(n, func(r: SlotRef) -> bool: return r.state.product == "newspaper"))
		"mop":
			n.walk_to(2.4 if c.x > 3.2 else 4.4, 5.6)
		"clock":
			_go({"kind": "punch"})
			if app.ui.is_open("ask"):
				app.ui.screen("ask").act("yes")
		"till":
			_go({"kind": "till", "guest": l._g})
		"talk", "give", "careful", "same", "odd":
			if say == "same" or say == "odd":
				var id := Lessons._wish(l._g)
				if not c.hands.has(id):
					_go(_shelf(n, func(r: SlotRef) -> bool: return r.state.product == id))
					return
			_go({"kind": "guest", "guest": l._g})
		"find", "coffee":
			var id := Lessons._wish(l._g)
			_go(_shelf(n, func(r: SlotRef) -> bool: return r.state.product == id))
		"look":
			var g := l._g
			if g:
				n.walk_to(g.x + (0.9 if c.x < g.x + 0.5 else 0.1), g.z + 0.9)
		"":
			# Whoever comes in between is looked after as well.
			for g in n.guests:
				if g.state == "paying":
					_go({"kind": "till", "guest": g})
				elif g.ready:
					_go({"kind": "guest", "guest": g})
				elif g.state == "waiting" and g.says:
					var id := Lessons._wish(g)
					_go({"kind": "guest", "guest": g} if c.hands.has(id) else _shelf(n, func(r: SlotRef) -> bool: return r.state.product == id))
				else:
					continue
				break


func test_done_as_told() -> void:
	await start(["--title", "--saves", clean()])
	await on_screen("title")
	app.ui.screen("title").act("new")
	await in_mode("night")
	await read_all()
	app.switches.fast = 6.0
	var n: Night = app.mode.night
	var money := app.save.money
	var end := Time.get_ticks_msec() + 200000
	var lit := 0.0
	var dark := 0.0
	while n.phase != "dawn" and n.phase != "over" and Time.get_ticks_msec() < end:
		_obey()
		if _say() == "find" and _lines[-1] == "find" and money > 0.0:
			check(n.teaching, "the clocks wait while it is explained")
			under(absf(app.save.money - money), 0.01, "the empty shelf cost nothing")
			money = 0.0
		if _say() == "clock":
			lit = n.danger.lamps
		elif _say() == "one_out":
			dark = n.danger.lamps
		await frames(1)
	app.controls.mop_on = false
	same([dark, lit], [2.0, 3.0], "one lamp goes out to show it, and burns again")
	same(n.phase, "dawn", "the night comes to its end")
	print("       ", " ".join(_lines))
	for id: String in ["walk", "corner", "counter", "curtain", "label", "cold", "hot", "take", "back", "gone", "crate", "fill", "make", "yours", "order", "van", "carry", "put", "mop", "down", "you", "front", "behind", "dries", "lives", "one_out", "all_out", "lit_again", "clock", "look_round", "talk", "find", "give", "till", "paid", "coffee", "careful", "look", "same", "notes"]:
		same(_lines.count(id), 1, "%s, once" % id)
	for id: String in ["corner", "counter", "label", "take", "gone", "crate", "fill", "clock", "talk", "till", "coffee", "look"]:
		check(_marks.has(id), "an arrow for %s" % id)
	check(app.save.taught.has("basics"), "and that is the lesson")
	check(app.settings.value("knows"), "which is remembered for the next game")
	check(not n.teaching, "the clocks go again")


func test_put_aside() -> void:
	await start(["--title", "--saves", clean()])
	await on_screen("title")
	app.ui.screen("title").act("new")
	await in_mode("night")
	await read_all()
	var n: Night = app.mode.night
	var money := app.save.money
	await frames(10)
	for i in 7:
		check(app.mode.coach.can_skip(), "something to put aside (%s)" % _say())
		await tap_key(KEY_R)
		await frames(20)
	same(app.mode.name, "night", "and the key did not open the catalogue")
	same(_say(), "clock", "the clock is left")
	same([app.save.money, n.slots.all(func(r: SlotRef) -> bool: return r.state.qty > 0 or Shop.is_machine(r.kind))], [money, true], "nothing missing from the shelves or the till")
	app.mode.ropes(true)
	await frames(5)
	same(_say(), "walk", "asked for again, it begins again")
	app.mode.ropes(false)
	await frames(5)
	check(not app.mode.coach.lessons and app.mode.coach.text == "", "and no more of it")
