extends SceneTree
## Somebody with a story sits down at the counter of the running game: does the right thing come out of their throat, and
## does it leave off when they are answered? Half a minute, silent and without a picture.
##
##   python tools/native/gd.py headless res://tests/audio/taps.gd


class Someone:
	extends "res://tests/game/test_prep.gd"

	func throats() -> Array:
		return app.sound._throats._lines.filter(func(l: Object) -> bool: return not l.hushed)

	## The first customer of the night, and they are this one.
	func at_the_counter(who: String) -> void:
		var n := await _night_one()
		n.clock_in()
		app.switches.fast = 20.0
		await wait_for(func() -> bool: return n.guests.any(func(g: Guest) -> bool: return g.ready), "somebody at the counter", 60.0)
		app.switches.fast = 1.0
		var g: Guest = n.guests.filter(func(x: Guest) -> bool: return x.ready)[0]
		g.folk = who
		g.species = "person"
		check(n.callers.first_words(g), who + " has something to say")
		await on_screen("talk", 5.0)

	func test_taps_knocks() -> void:
		await at_the_counter("headland")
		var s: TalkScreen = app.ui.screen("talk")
		var heard := 0
		for i in 12:
			if not app.ui.is_open("talk") or s.talk.over:
				break
			await frames(4)
			var due := Morse.beats(s.talk.morse())
			var now := throats()
			same(now.size(), 1 if due else 0, "one knuckle for \"%s\", nobody talking" % s.talk.morse())
			if due and now:
				same([now[0].mouth.name, now[0].words.size()], ["knuckles", due.size()], "all of \"%s\"" % s.talk.morse())
				heard += 1
				s.press("turn")
				await frames(4)
				same(throats().size(), 1, "once more from the top, not both at once")
			s._printed = 1e6
			if s.talk.choices():
				s._answer(0)
			else:
				s._on()
		over(heard, 0, "knocked")
		await wait_for(func() -> bool: return not app.ui.is_open("talk"), "said all there was", 5.0)
		await frames(4)
		check(throats().all(func(l: Object) -> bool: return l.mouth.name != "knuckles"), "and leaves off when it is over")

	func test_the_others_talk() -> void:
		for who: String in ["oldman", "biscuit", "ditto"]:
			await at_the_counter(who)
			var s: TalkScreen = app.ui.screen("talk")
			# Some only stand there to begin with.
			for i in 6:
				await frames(4)
				if s.talk.said():
					break
				s._printed = 1e6
				if s.talk.choices():
					s._answer(0)
				else:
					s._on()
			same(throats().map(func(l: Object) -> String: return l.mouth.name), [who], "in their own voice")


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	Engine.max_fps = 120
	var t := Someone.new()
	t.tree = self
	await process_frame
	for m: String in ["test_taps_knocks", "test_the_others_talk"]:
		t.now = m.trim_prefix("test_").replace("_", " ")
		await t.call(m)
		await t.sweep()
	for f: String in t.failures:
		print("  wrong: ", f)
	print("%d checks, %d wrong" % [t.checks, t.failures.size()])
	quit(1 if t.failures else 0)
