extends "res://tests/ui/kit.gd"
## Money into the tray and out of it, with each kind of hand.

const BILL := {"price": 3.5, "given": 10.0, "pieces": [10.0], "due": 6.5}


func _till(more := {}) -> UiStack:
	var d := {"bill": BILL, "line": "Here."}
	d.merge(more)
	return put_up([UiChange, d])


func _told(s: UiStack) -> Array:
	var out := []
	s.action_pressed.connect(func(_x: UiScreen, n: String, d: Dictionary) -> void: out.append([n, d]))
	return out


func _key(s: UiStack, code: Key) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.physical_keycode = code
	e.pressed = true
	s._input(e)


func _click(c: Control) -> void:
	var at := c.get_global_transform_with_canvas() * (c.size / 2.0)
	var m := InputEventMouseMotion.new()
	m.position = at
	m.global_position = at
	tree.root.push_input(m, true)
	for down: bool in [true, false]:
		var b := InputEventMouseButton.new()
		b.button_index = MOUSE_BUTTON_LEFT
		b.position = at
		b.global_position = at
		b.pressed = down
		tree.root.push_input(b, true)


func test_with_keys() -> void:
	var s := _till()
	var out := _told(s)
	await frames()
	same(called(held(s)), "give", "the action key is on giving")
	_key(s, KEY_1)
	_key(s, KEY_2)
	_key(s, KEY_6)
	same((s.top() as UiChange).sum(), 21.5, "fifty cents, one and twenty")
	_key(s, KEY_BACKSPACE)
	_key(s, KEY_KP_4)
	same((s.top() as UiChange).sum(), 6.5, "the twenty is out again, a five is in")
	same(called(held(s)), "give", "the hand never moved")
	_key(s, KEY_E)
	same(out, [["done", {"back": 6.5}]], "given")


func test_with_the_mouse() -> void:
	# A click outside the window is no click.
	var was := tree.root.size
	tree.root.size = Vector2i(640, 360)
	var s := _till()
	var out := _told(s)
	await frames()
	for m: String in ["m.1", "m.2", "m.4", "m.3"]:
		_click(find(s.top(), m))
	same((s.top() as UiChange).sum(), 8.5, "four pressed, four in the tray")
	await frames()
	_click(find(s.top(), "pc.2"))
	same((s.top() as UiChange).sum(), 6.5, "pressed in the tray it goes back")
	_click(find(s.top(), "give"))
	same(out, [["done", {"back": 6.5}]], "given")
	tree.root.size = was


func test_with_a_pad() -> void:
	UiKeys.device = "xbox"
	var s := _till()
	var out := _told(s)
	await frames()
	same(called(held(s)), "m.2", "the hand is in the drawer")
	s.key("act")
	s.key("left")
	s.key("act")
	for i in 3:
		s.key("right")
	same(called(held(s)), "m.4", "along the drawer")
	s.key("act")
	s.key("act")
	s.key("carry")
	same((s.top() as UiChange).sum(), 6.5, "one of two fives taken back")
	s.key("turn")
	same(out, [["done", {"back": 6.5}]], "given")


func test_nothing_back_is_asked_about_once() -> void:
	var s := _till()
	var out := _told(s)
	await frames()
	s.key("act")
	same(out, [], "one press is not enough")
	s.key("act")
	same(out, [["done", {"back": 0.0}]], "two are")
	s = _till()
	out = _told(s)
	await frames()
	s.key("back")
	same(out[-1][0], "back", "one can leave it for later")


func test_the_tray_has_an_end() -> void:
	var s := _till()
	await frames()
	for i in 40:
		_key(s, KEY_1)
		_key(s, KEY_5)
	same((s.top() as UiChange).mine.size(), UiChange.NOTES + UiChange.COINS, "no more than fits")
	var t := (s.top() as UiChange)._tray
	for c in (s.top() as UiChange)._in_tray.get_children():
		check(t.encloses(Rect2(c.position, c.size)), "%s lies inside the tray: %s in %s" % [called(c), Rect2(c.position, c.size), t])


## What Odete says the first time is right for every price there is, and never more than they gave.
func test_counting_up_gets_there() -> void:
	for p in range(1, 40):
		for given: float in [5.0, 10.0, 20.0, 12.5, p / 2.0 + 1.0]:
			var at := p / 2.0
			var n := 0
			while at < given and n < 30:
				at += UiChange.next_one(at, given)
				n += 1
			check(at == given or given < p / 2.0, "from %s to %s comes to %s" % [p / 2.0, given, at])
			check(n < 10, "%d pieces from %s to %s" % [n, p / 2.0, given])


func test_the_first_time_it_shows_what_to_press() -> void:
	var s := _till({"first": true})
	var c := s.top() as UiChange
	await frames()
	for n: int in [1, 2, 4]:
		same(called(c._aim()), "m.%d" % n, "the arrow is over")
		check(c._way.visible and c._hint.visible, "with the note beside it")
		_key(s, KEY_0 + n as Key)
	same(called(c._aim()), "give", "and then over giving")
	_key(s, KEY_6)
	same(called(c._aim()), "pn.1", "too much: over what has to come out")


func test_a_calculator_knows_what_they_get() -> void:
	for have: bool in [false, true]:
		var s := _till({"calculator": have})
		await frames()
		var all := s.top().find_children("*", "", true, false).filter(func(c: Node) -> bool: return c is UiChange.Calculator)
		same(all.size(), int(have), "there, once it has been bought" if have else "none before that")
		if have:
			same(all[0]._due, Ui.euro2(BILL.due), "what they get back")
			var till: Control = s.top().find_children("*", "", true, false).filter(func(c: Node) -> bool: return c is UiChange.Till)[0]
			check(not Rect2(all[0].position, all[0].size).intersects(Rect2(till.position, till.size)), "beside the till and not over it")
