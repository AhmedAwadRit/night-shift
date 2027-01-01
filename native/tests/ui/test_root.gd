extends "res://tests/ui/kit.gd"
## The whole interface in one node, the way the game has it.

var said: Array[Array] = []
var cover: Array[bool] = []


func _root() -> UiRoot:
	var r := UiRoot.new()
	tree.root.add_child(r)
	_up.append(r)
	said.clear()
	cover.clear()
	r.action_pressed.connect(func(s: String, n: String, d: Dictionary) -> void: said.append([s, n, d]))
	r.covered.connect(func(yes: bool) -> void: cover.append(yes))
	return r


## Something real to show on the screen of that name.
func _data(which: String) -> Dictionary:
	var all := screens()
	for name in all:
		if all[name][0] == UiRoot.SCREENS[which]:
			return all[name][1]
	check(false, "the tests have nothing to show on %s" % which)
	return {}


func test_every_screen_opens_and_closes_by_its_name() -> void:
	var r := _root()
	for which in UiRoot.SCREENS:
		# Those need a night around them, and have tests of their own.
		if UiRoot.BESIDE.has(which):
			continue
		cover.clear()
		var s := r.open(which, _data(which))
		await frames(2)
		check(r.is_open(which) and r.screen(which) == s and r.stack.top() == s, "%s is open" % which)
		check(r.hud.quiet, "%s: the night is put away" % which)
		r.close(which)
		await frames(1)
		check(not r.is_open(which) and r.stack.depth() == 0, "%s is gone" % which)
		check(not r.hud.quiet, "%s: the night is back" % which)
		same(cover, [true, false] as Array[bool], "%s: covered" % which)


func test_what_puts_itself_away_does() -> void:
	var r := _root()
	for which: String in UiRoot.CLOSES:
		for n: String in UiRoot.CLOSES[which]:
			said.clear()
			var s := r.open(which, _data(which))
			await frames(1)
			s.act(n)
			await frames(1)
			check(not r.is_open(which), "%s stays after %s" % [which, n])
			same(said.size(), 1, "%s, %s: said once" % [which, n])
			check(said and said[0][0] == which and said[0][1] == n, "%s, %s: said %s" % [which, n, said])
	for which: String in ["title", "day", "receipt", "lines"]:
		check(not UiRoot.CLOSES.has(which), "%s waits for the game" % which)


func test_screens_lie_on_top_of_each_other() -> void:
	var r := _root()
	r.open("title", _data("title"))
	r.open("credits")
	r.open("licences")
	await frames(2)
	r.close("credits")
	await frames(1)
	check(r.is_open("title") and not r.is_open("credits") and not r.is_open("licences"), "what lay on it went with it")
	check(r.hud.quiet, "the title is still there")
	r.clear()
	await frames(1)
	check(r.stack.depth() == 0 and not r.is_open("title"), "all gone")


func test_the_licences_open_from_the_credits_by_themselves() -> void:
	var r := _root()
	r.open("credits").act("licences")
	await frames(2)
	check(r.stack.top() == r.screen("licences"), "on top")
	r.stack.key("back")
	await frames(1)
	check(r.stack.top() == r.screen("credits"), "back in the credits")
	r.stack.key("back")
	await frames(1)
	same(r.stack.depth(), 0, "and out")
