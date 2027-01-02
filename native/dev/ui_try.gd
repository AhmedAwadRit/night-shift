extends "res://dev/play_try.gd"
# The screens in the running game, worked with real keys, a real pad and a real mouse, and photographed on the way.
#
#   python tools/native/gd.py shot res://dev/ui_try.tscn --what short,convention,first,sendback --out ui.png [--size 1280x720]


## Something on the screen by its name, and where a mouse has to go for it.
func _on(name_: String) -> Control:
	return UiScreen._named(kit.app.ui.stack.top(), name_)


func _click(name_: String) -> void:
	var c := _on(name_)
	if not c:
		print("  not there: ", name_)
		return
	await kit.click(c.get_global_transform_with_canvas() * (c.size / 2.0))
	await kit.frames(4)


func _say(what: String) -> void:
	var s: Save = kit.app.save
	print("  %s: on top %s, in the till %s, owed %s, missing %s" % [what, kit.top(), Ui.euro2(s.money), s.owed if "owed" in s else "-", Errands.missing(s) if kit.app.mode.name == "day" else "-"])


func _letters() -> void:
	await kit.frames(4)
	print("  letters: ", await kit.read_all())


## Nothing in the till and no candles: borrow with the pad, get all of it with the mouse, change a shelf with the keys.
func _short() -> void:
	await kit.start(["--day", "3", "--seed", "4", "--skill", "expert"], size)
	await kit.in_mode("day")
	await _letters()
	var s := kit.app.save
	for f in s.fixtures:
		for slot in f.slots:
			if slot.product in ["candles", "salt", "crisps"]:
				slot.product = ""
				slot.qty = 0
	s.money = 15.0
	kit.app.ui.screen("day").refresh({"save": s})
	_say("before")
	await _snap(0.4)
	var b := _on("borrow")
	if b:
		b.grab_focus()
		kit.pad(JOY_BUTTON_A)
		await kit.frames(1)
		kit.pad(JOY_BUTTON_A, false)
		await kit.frames(4)
	_say("borrowed with the pad")
	await _click("errands")
	_say("got with the mouse")
	await _snap(0.4)
	var d: UiDay = kit.app.ui.screen("day")
	d.pick(s.fixtures.filter(func(f: Placed) -> bool: return f.kind == "rack")[0].uid)
	await kit.frames(6)
	await kit.tap_key(KEY_E)
	await kit.frames(6)
	print("  with the keys: ", d.sel, ", under the hand ", d.spot())
	await kit.tap_key(KEY_D)
	await kit.frames(2)
	print("  one to the right: ", d.spot())
	await _snap(0.3)
	await kit.tap_key(KEY_E)
	await kit.frames(6)
	print("  after that: ", d.sel, ", under the hand ", d.spot())
	_say("a shelf changed")


## The day before the convention, its night, and the card.
func _convention() -> void:
	await kit.start(["--day", "6", "--seed", "4", "--skill", "expert"], size)
	await kit.in_mode("day")
	await _letters()
	await _snap(0.4)
	# Twice: the first time the panel says what is not there.
	await kit.tap_key(KEY_O)
	await kit.frames(4)
	await kit.tap_key(KEY_O)
	for i in 400:
		if kit.top() == "house" and not kit.app.changing:
			break
		if kit.top() == "ask":
			await kit.tap_key(KEY_E)
		await kit.frames(2)
	_say("at night")
	await _snap(0.8)
	await kit.tap_key(KEY_E)
	await kit.frames(4)
	if kit.top() == "house":
		await kit.tap_key(KEY_E)
	await kit.frames(10)
	_say("after the card")
	await _snap(1.5)


## The first morning: every note of hers, one key after the other.
func _first() -> void:
	await kit.start(["--day", "1", "--seed", "4"], size)
	await kit.in_mode("day")
	await _letters()
	var d: UiDay = kit.app.ui.screen("day")
	for i in 14:
		var t := d.find_children("*", "", true, false).filter(func(c: Node) -> bool: return c is UiTour and not c.is_queued_for_deletion())
		print("  note %d: %s" % [i, t[0].step if t and "step" in t[0] else "none"])
		if not t:
			break
		if i in [1, 2]:
			await _snap(0.3)
		await kit.tap_key(KEY_X)
		await kit.frames(6)


func _sendback() -> void:
	await kit.start(["--day", "6", "--seed", "4", "--skill", "expert"], size)
	await kit.in_mode("day")
	await _letters()
	await kit.tap_key(KEY_R)
	await kit.on_screen("supplier", 5.0)
	_say("the list")
	await _click("sendback")
	await _snap(0.4)
	var id := kit.app.ui.screen("supplier").spot() as String
	print("  under the hand: ", id)
	await kit.tap_key(KEY_E)
	await kit.frames(6)
	_say("one box back")
	await _snap(0.4)
	await kit.tap_key(KEY_ESCAPE)
	await kit.frames(6)
	await kit.tap_key(KEY_ESCAPE)
	await kit.frames(6)
	_say("back out of it")


## The day as it stands after a while, with her notes put away: does the shop fit in beside the panel?
func _settled() -> void:
	await kit.start(["--day", "6", "--seed", "4", "--skill", "expert"], size)
	await kit.in_mode("day")
	await _letters()
	await kit.tap_key(KEY_X)
	await _snap(3.0)


## Room for two, one bottle too many: taken and put back with the keys, and looked at closer.
func _putback() -> void:
	await kit.start(["--night", "4", "--seed", "4", "--skill", "expert"], size)
	await kit.in_mode("night")
	await _letters()
	var n: Night = (kit.app.mode as NightMode).night
	n.save.found.append("frost")
	var r: SlotRef = n.slots.filter(func(s: SlotRef) -> bool: return s.state.product == "water")[0]
	r.state.qty = maxi(r.state.qty, 4)
	var at := n.frontage(r, n.clerk.x, n.clerk.z)
	n.walk_to(at[0], at[1])
	for i in 400:
		await kit.frames(1)
		if n.clerk.target != null and n.clerk.target.kind == "slot" and n.clerk.target.ref == r and not n.clerk.path:
			break
	var say := func(what: String) -> void: print("  %s: in hand %s, on the shelf %d, keys %s" % [what, n.clerk.hands, r.state.qty, kit.app.ui.hud.prompt._items.map(func(i: Dictionary) -> String: return i.text)])
	await kit.frames(4)
	say.call("there")
	for k: Array in [[KEY_E, "one"], [KEY_E, "two"], [KEY_F, "one back"], [KEY_F, "both back"], [KEY_E, "one again"]]:
		await kit.tap_key(k[0])
		await kit.frames(12)
		say.call(k[1])
	await _snap(0.5)
	await kit.tap_key(KEY_C)
	await _snap(0.5)
	n.walk_to(0.8, n.dm.d - 1.0)
	await _snap(2.5)
	await kit.tap_key(KEY_C)
	await _snap(0.5)
