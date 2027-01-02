extends "res://tests/game/kit.gd"
## What the coach does differently from the browser version: F-02 and F-03. That it is the same otherwise is for
## tests/sim to show.

var _said: Array[String] = []


func _coach(n: Night, mends := true) -> Coach:
	var c := Coach.new(n, n.save)
	c.mends = mends
	_said.clear()
	c.say.connect(func(t: String) -> void: _said.append(t))
	return c


## Plays a first night. `busy`: a bot does the work, otherwise nobody does anything.
func _first_night(seed_: int, busy: bool, mends := true) -> Coach:
	var s := Shop.new_save(seed_)
	var n := Night.new(s, seed_)
	var c := _coach(n, mends)
	var b := Bot.new(n, Bot.EXPERT, Rng.new(5)) if busy else null
	var i := NightInput.new()
	for k in 30 * 900:
		if n.phase == "over":
			break
		n.update(STEP, b.step(STEP) if b else i)
		for e in n.events:
			c.hear(e)
		n.events.clear()
		c.update(STEP)
	same(n.phase, "over", "the night ends")
	return c


## F-02
func test_every_first_night_ends_with_the_notebook() -> void:
	var notes: String = Data.HINTS.keys.notes
	for busy: bool in [true, false]:
		for seed_ in [1, 2, 3]:
			var c := _first_night(seed_, busy)
			var how := "seed %d, %s" % [seed_, "served" if busy else "nobody served"]
			check(c._save.taught.has("basics"), how + ": the lesson is over")
			same(_said.count(notes), 1, how + ": it ends with the notebook, once")


func test_without_the_mends_it_is_the_browser_version() -> void:
	var c := _first_night(1, false, false)
	check(not c._save.taught.has("basics"), "whoever served nobody never got the notebook")


func test_a_game_past_its_first_night_knows_the_basics() -> void:
	var s := Shop.new_save(4)
	s.night = 2
	var c := _coach(Night.new(s, 4))
	check(s.taught.has("basics"), "whatever its first night was like")
	same(c.stage, "free", "and is taught nothing twice")


## F-03
func test_a_slip_goes_with_the_one_it_speaks_of() -> void:
	var s := Shop.new_save(3)
	var n := Night.new(s, 3)
	var c := _coach(n)
	var i := NightInput.new()
	var waited := false
	for k in 30 * 300:
		n.update(STEP, i)
		for e in n.events:
			c.hear(e)
		n.events.clear()
		c.update(STEP)
		var there := n.guests.any(func(g: Guest) -> bool: return g.state == "waiting")
		waited = waited or there
		if waited and not there and c.stage != "take":
			break
	check(_said.has(Data.HINTS.keys.take), "somebody wanted feeding")
	check(c.text != Data.HINTS.keys.take, "nobody does any more: %s" % c.text)


## Each of the slips can be reached, and is one the interface can show.
func test_every_slip() -> void:
	var s := Shop.new_save(5)
	s.night = 9
	var n := Night.new(s, 5)
	var c := _coach(n)
	var ref := n.slots[0]
	var ice := {"e": "incident", "species": "frost"}
	for e: Dictionary in [
		{"e": "bus-honk"}, {"e": "empty", "ref": ref}, {"e": "crate", "on": true}, {"e": "refuse"}, {"e": "tube", "on": false}, {"e": "power", "on": false}, {"e": "strand"}, ice,
		{"e": "last-bus"},
	]:
		var had := _said.size()
		c.hear(e)
		check(_said.size() == had + 1 and _said[-1] != "", "%s says something" % e.e)
		var once := _said.size()
		if e.e != "last-bus":
			c.hear(e)
			same(_said.size(), once, "%s only once" % e.e)


func _second_night(rule: String) -> Array:
	var s := Shop.new_save(8)
	s.night = 2 if rule == "phone" else 6
	s.taught.assign(["basics", "look"])
	s.money = 60.0
	Stockroom.open_up(s)
	var n := Night.new(s, 3, false, Rules.new())
	n.house.tonight.assign([rule])
	n.house._at.clear()
	return [n, _coach(n), s]


func _go_on(n: Night, c: Coach, secs: float, until := func() -> bool: return false) -> void:
	for k in int(secs * 30.0):
		if until.call():
			return
		n.update(STEP, NightInput.new())
		for e in n.events:
			c.hear(e)
		n.events.clear()
		c.update(STEP)


## Somebody played this, heard it ring, and had no idea where the telephone was. She shows it before it ever rings,
## with an arrow, and once more the first time it does.
func test_the_phone_is_pointed_out() -> void:
	for rule: String in ["phone", "phone_not"]:
		var q := _second_night(rule)
		var n: Night = q[0]
		var c: Coach = q[1]
		var s: Save = q[2]
		var here: String = Data.TIPS.phone.here
		_go_on(n, c, 60.0, func() -> bool: return c.text == here)
		same(c.text, here, "before opening she says where it is")
		same(n.phase, "prep", "with time to look")
		var at: Vector3 = c.mark().get("at", Vector3.ZERO)
		check(Vector2(at.x, at.z).distance_to(Vector2(n.phone()[0], n.phone()[1])) < 0.3, "and points at it: %s" % at)
		_go_on(n, c, 12.0)
		check(s.taught.has("phone-here") and c.text != here, "once")
		same(c.mark(), {}, "the arrow goes with the words")
		n.clock_in()
		_go_on(n, c, 14.0)
		n.house._ring(1)
		n.house._t = House.RING
		_go_on(n, c, 0.2)
		same(c.text, c._phone("ring" if rule == "phone" else "leave"), "the first ring: where, and what to do")
		check(c.mark() != {}, "with the arrow")
		if rule == "phone":
			n.house.ringing = 3
			n.house.answer()
			_go_on(n, c, 0.1)
			same(c.text, "", "picked up: no more of it")
		var said := _said.size()
		n.house._ring(1)
		n.house._t = House.RING
		_go_on(n, c, 2.0)
		check(not _said.slice(said).any(func(t: String) -> bool: return t.contains("phone")), "and never again: %s" % [_said.slice(said)])


## Whoever was busy when she wanted to show it is shown it later, and it isn't done until it could be read.
func test_the_phone_is_pointed_out_again_if_something_came_in_between() -> void:
	var q := _second_night("phone")
	var n: Night = q[0]
	var c: Coach = q[1]
	var here: String = Data.TIPS.phone.here
	_go_on(n, c, 60.0, func() -> bool: return c.text == here)
	_go_on(n, c, 1.0)
	c.notice("Something else.", 2.0)
	_go_on(n, c, 1.0)
	check(not n.save.taught.has("phone-here"), "a second of it doesn't count")
	_go_on(n, c, 3.0)
	same(c.text, here, "so there it is again")


## Whoever gives the wrong change is told, once, that there is something for that.
func test_the_calculator_is_pointed_out() -> void:
	for have: bool in [false, true]:
		var s := Shop.new_save(3)
		s.night = 3
		s.taught.append("basics")
		if have:
			s.up["calculator"] = 1
		var n := Night.new(s, 3)
		var c := _coach(n)
		c.hear({"e": "change", "right": true, "short": 0.0, "over": 0.0})
		same(_said.has(Data.TIPS.calculator.text), false, "not for the right change")
		for i in 2:
			c.hear({"e": "change", "right": false, "short": 1.5, "over": 0.0})
		same(_said.count(Data.TIPS.calculator.text), 0 if have else 1, "nothing to sell to somebody who has one" if have else "once")
