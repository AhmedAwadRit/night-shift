extends "res://tests/ui/kit.gd"


const SIZES: Array[Vector2] = [Vector2(640, 360), Vector2(640, 400), Vector2(640, 480), Vector2(860, 360), Vector2(800, 450)]


func test_something_is_under_your_hand_as_soon_as_a_screen_opens() -> void:
	var all := screens()
	for name in all:
		if all[name][0] == UiLines:
			continue
		var s := put_up(all[name])
		await frames()
		if s.top() is UiReceipt:
			# Until all of it is printed there is nothing to press.
			check(held(s) == null, "%s: something is, before it is printed" % name)
			s.key("act")
		check(held(s) != null, "%s: nothing is" % name)
		sweep()
		await frames(1)


func test_arrows_alone_get_to_everything() -> void:
	var all := screens()
	for name in all:
		if all[name][0] == UiLines:
			continue
		var s := put_up(all[name])
		await frames(4)
		if s.top() is UiReceipt:
			s.key("act")
		var names: Array[String] = []
		for c in holds(s.top()):
			check(not names.has(called(c)), "%s: two things are called %s" % [name, called(c)])
			names.append(called(c))
		var got: Array[String] = await reachable(s)
		for c in names:
			check(got.has(c), "%s: not %s" % [name, c])
		sweep()
		await frames(1)


func test_everything_you_can_get_to_has_a_name_to_be_read_out() -> void:
	var all := screens()
	for name in all:
		if all[name][0] == UiLines:
			continue
		var s := put_up(all[name])
		await frames(2)
		if s.top() is UiReceipt:
			s.key("act")
		for c in holds(s.top()):
			c.grab_focus()
			check(c.accessibility_name.strip_edges() and not c.accessibility_name.contains("<null>"), "%s: %s is called \"%s\"" % [name, called(c), c.accessibility_name])
		sweep()
		await frames(1)


func test_back_always_answers() -> void:
	var all := screens()
	for name in all:
		if all[name][0] == UiLines:
			continue
		var s := put_up(all[name])
		await frames()
		var said: Array[String] = []
		s.action_pressed.connect(func(_s: UiScreen, n: String, _d: Dictionary) -> void: said.append(n))
		s.key("back")
		match name:
			"title", "title, new", "keepsake", "badge":
				check(said.is_empty(), "%s: there is nowhere to go back to, but it said %s" % [name, said])
			"receipt":
				check((s.top() as UiReceipt).finished(), "receipt: the first press prints the rest")
			_:
				check(said.size() == 1, "%s: said %s" % [name, said])
		sweep()
		await frames(1)


func test_what_was_under_your_hand_is_there_again_when_the_screen_above_goes() -> void:
	var s := put_up(screens()["day, fittings"])
	await frames(4)
	s.key("down")
	var was := called(held(s))
	s.push(UiWho.new(), {"save": UiShopStandIn.lived_in(6)})
	await frames()
	check(held(s) != null and s.top() is UiWho, "the notes took it")
	var got: Array[String] = await reachable(s)
	check(got.size() == holds(s.top()).size(), "arrows get to everything in the notes")
	s.pop()
	await frames()
	same(called(held(s)), was, "back in the day")


func test_nothing_sticks_out_at_any_size_of_window_or_lettering() -> void:
	var all := screens()
	for big: int in range(3) if every else [0, 2]:
		for size: Vector2 in SIZES if every else SIZES.slice(0, 1) + SIZES.slice(3, 4):
			for name in all:
				Ui.text_size = big
				var s := put_up(all[name], size)
				await frames(2)
				_inside(s.top(), Rect2(Vector2.ZERO, size).grow(3.0), "%s at %s, lettering %d" % [name, size, big])
				sweep()


## Everything outside a scrolling list has to be on the screen as a whole.
func _inside(n: Node, room: Rect2, where: String) -> void:
	for c in n.get_children():
		if c is ScrollContainer or not c is Control or not c.visible or c.clip_contents:
			if not c is ScrollContainer:
				continue
		if (c is UiTicket or c is UiWords or c is UiBay or c is UiRail or c is ScrollContainer or c is UiWheels) and c.size.x > 0.0:
			var r: Rect2 = c.get_global_rect()
			check(room.encloses(r), "%s: %s is at %s" % [where, called(c) if not c is UiWords else str(c.text).left(24), r])
		if not c is ScrollContainer:
			_inside(c, room, where)


func test_nothing_is_cut_short() -> void:
	var all := screens()
	for big: int in range(3) if every else [0, 2]:
		for name in all:
			Ui.text_size = big
			Ui.cut = []
			var s := put_up(all[name])
			await frames(3)
			if s.top() is UiReceipt:
				s.key("act")
			# Whatever only shows for the thing under your hand, too.
			for c in holds(s.top()):
				if is_instance_valid(c) and c.is_inside_tree():
					c.grab_focus()
					await frames(1)
			for t: String in Ui.cut:
				check(false, "%s, lettering %d: “%s”" % [name, big, t])
			check(true, name)
			sweep()


func test_changing_the_lettering_or_the_pad_keeps_your_place() -> void:
	var s := put_up(screens()["settings, easier"])
	await frames()
	for i in 4:
		s.key("down")
	var was := called(held(s))
	Ui.text_size = 1
	await frames()
	same(called(held(s)), was, "with larger letters")
	UiKeys.device = "xbox"
	await frames()
	same(called(held(s)), was, "with a pad")


func test_a_notice_has_one_ticket_and_back_takes_it() -> void:
	var s := put_up([UiAsk, {"text": "That file is not a game.", "yes": "Got it", "no": ""}])
	await frames()
	var said: Array[String] = []
	s.action_pressed.connect(func(_s: UiScreen, n: String, _d: Dictionary) -> void: said.append(n))
	same(holds(s.top()).size(), 1, "tickets")
	same(called(held(s)), "yes", "the hand is on")
	s.key("back")
	same(said, ["yes"] as Array[String], "back says")


func test_what_cannot_be_undone_does_not_get_your_hand_first() -> void:
	var s := put_up(screens()["are you sure"])
	await frames()
	same(called(held(s)), "no", "the hand is on")


func test_a_menu_works_whatever_was_done_to_the_keys() -> void:
	for a: String in ["up", "down", "left", "right", "act", "back"]:
		UiKeys.bound[a] = [[], []]
	var s := put_up(screens()["title"])
	await frames()
	var said: Array[String] = []
	s.action_pressed.connect(func(_s: UiScreen, n: String, _d: Dictionary) -> void: said.append(n))
	for k: Key in [KEY_DOWN, KEY_DOWN, KEY_ENTER]:
		var e := InputEventKey.new()
		e.keycode = k
		e.physical_keycode = k
		e.pressed = true
		s._input(e)
	same(said, ["load"] as Array[String], "two down and Enter")


func test_the_badge_takes_a_name_from_a_pad() -> void:
	UiKeys.device = "xbox"
	var s := put_up(screens()["badge"])
	await frames()
	var said: Array[Dictionary] = []
	s.action_pressed.connect(func(_s: UiScreen, _n: String, d: Dictionary) -> void: said.append(d))
	s.hand_on_name("name")
	# Down from nothing goes to the end of the alphabet, up to its start.
	s.key("up")
	s.key("right")
	s.key("up")
	s.key("up")
	s.key("act")
	check(said.size() == 1 and str(said[0].name).length() == 2, "two letters and done: %s" % [said])


func test_the_badge_will_not_stay_blank() -> void:
	var s := put_up(screens()["badge"])
	await frames()
	var said: Array[String] = []
	s.action_pressed.connect(func(_s: UiScreen, n: String, _d: Dictionary) -> void: said.append(n))
	s.hand_on_name("go")
	s.key("act")
	check(said.is_empty(), "it has a name on it, so it has to be read")
	for ch in "Zoë":
		var e := InputEventKey.new()
		e.unicode = ch.unicode_at(0)
		e.keycode = KEY_Z
		e.pressed = true
		s._input(e)
	s.hand_on_name("go")
	s.key("act")
	check(said.size() == 1, "Zoë")


func test_an_ending_goes_through_all_its_lines() -> void:
	var s := put_up(screens()["ending"])
	var said: Array[String] = []
	s.action_pressed.connect(func(_s: UiScreen, n: String, d: Dictionary) -> void: said.append(n + str(d.get("i", ""))))
	for i in 12:
		s.top()._process(0.4)
		s.key("act")
	same(said, ["line0", "line1", "line2", "line3", "line4", "done"] as Array[String], "five lines, then done")


func test_every_letter_there_is_to_print_is_among_the_drawn_ones() -> void:
	var all := ""
	for f in DirAccess.get_files_at("res://data"):
		if f.ends_with(".json"):
			all += JSON.stringify(JSON.parse_string(FileAccess.get_file_as_string("res://data/" + f)), "", false)
	for l in UiLicences.all():
		all += l.text
	for role: String in ["tiny", "label", "strong", "plain", "head", "read", "bold", "small", "story"]:
		for big in 3:
			Ui.text_size = big
			var f := Ui.face(role).font
			var none: Dictionary[String, bool] = {}
			for i in all.length():
				if all.unicode_at(i) > 31 and not f.has_char(all.unicode_at(i)):
					none[all[i]] = true
			same(none.keys(), [], "%s, lettering %d" % [role, big])
	Ui.text_size = 0
