extends "res://tests/ui/kit.gd"


func test_a_key_only_ever_does_one_thing_at_a_time() -> void:
	same(UiKeys.bind("mop", KEY_E), "act", "E is taken from")
	check(not UiKeys.bound.act[0].has(KEY_E), "and does not use things any more")
	same(UiKeys.bind("turn", KEY_SPACE, 1), "", "by day Space is free, though it mops at night")
	check(UiKeys.bound.mop[0].has(KEY_SPACE) or UiKeys.bound.mop[0][0] == KEY_E, "the night did not notice")


func test_changed_keys_survive_being_written_down() -> void:
	UiKeys.bind("mop", KEY_G)
	UiKeys.bind("act", "x")
	var file := JSON.stringify(UiKeys.dump())
	var want := UiKeys.bound.duplicate(true)
	UiKeys.reset()
	UiKeys.restore(JSON.parse_string(file))
	same(str(UiKeys.bound), str(want), "read back")
	UiKeys.restore({"mop": "nonsense", "act": [["a"], [7]], "fly": [[1], []]})
	same(str(UiKeys.bound.mop), str(UiKeys.USUAL.mop), "nonsense is left alone")
	check(not UiKeys.bound.has("fly"), "so is what nobody knows")


func test_the_next_key_pressed_is_the_new_one() -> void:
	var s := put_up(screens()["settings, keys"])
	await frames()
	s.top().hand_on("k.mop")
	s.key("act")
	var e := InputEventKey.new()
	e.keycode = KEY_G
	e.physical_keycode = KEY_G
	e.pressed = true
	s._input(e)
	same(UiKeys.bound.mop[0][0], KEY_G, "mopping is on")
	await frames()
	same(called(held(s)), "k.mop", "the hand is still on")
	s.key("act")
	e = InputEventKey.new()
	e.keycode = KEY_ESCAPE
	e.pressed = true
	s._input(e)
	same(UiKeys.bound.mop[0][0], KEY_G, "Esc changes nothing")
	check(s.depth() == 1, "and does not close the page either")


func test_letters_are_typed_so_the_badge_shows_enter() -> void:
	same(UiKeys.cap("enter"), {"text": "Enter"}, "on a keyboard")
	UiKeys.device = "xbox"
	same(UiKeys.cap("enter"), UiKeys.cap("act"), "on a pad the usual button does")


func test_every_action_has_a_picture_on_every_pad() -> void:
	for d: String in ["xbox", "playstation"]:
		UiKeys.device = d
		for a: String in UiKeys.USUAL:
			var c := UiKeys.cap(a)
			check(c.has("piece") and UiAtlas.AT.has(c.piece), "%s on %s: %s" % [a, d, c])
