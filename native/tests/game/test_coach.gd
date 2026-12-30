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
