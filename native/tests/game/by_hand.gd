extends Node
## The demo as somebody plays it who has just started it: title, first night with Odete's lesson, receipt, the day,
## a second night, out through the menu, and, in a second run, in again and on with a pad. Everything goes in as
## key presses, clicks and buttons. A small picture of every step, all in one file.
##
##   python tools/native/gd.py shot res://tests/game/by_hand.tscn --part 1 --out x.png
##   python tools/native/gd.py shot res://tests/game/by_hand.tscn --part 2 --out y.png       the same games again
##   python tools/native/gd.py shot res://tests/game/by_hand.tscn --part 3 --out z.png       every page of a later day
##   python tools/native/gd.py shot res://tests/game/by_hand.tscn --part 4                   the window: its sizes and no frame
##   python tools/native/gd.py shot res://tests/game/by_hand.tscn --part 5                   how fast it draws a full night
##
## Part 1 ends by pressing Quit on the title, so that it is the program itself that leaves.

const SMALL := Vector2i(640, 360)
const Person := preload("res://tests/game/person.gd")


class Kit:
	extends "res://tests/game/kit.gd"


class Ears:
	extends Logger
	var heard: Array[String] = []

	func _log_error(_f: String, file: String, line: int, code: String, why: String, _n: bool, kind: int, _t: Array[ScriptBacktrace]) -> void:
		if kind != ERROR_TYPE_WARNING:
			heard.append("%s (%s, line %d)" % [why if why else code, file, line])


var k := Kit.new()
var me := Person.new(k)
var ears := Ears.new()
var out := "user://tests/by_hand.png"
var fast := 2.5
var _part := 1
var _taken: Array[Image] = []
var _names: Array[String] = []
var _began := Time.get_ticks_msec()


func _ready() -> void:
	OS.add_logger(ears)
	var a := OS.get_cmdline_user_args()
	for i in a.size():
		match a[i]:
			"--part":
				_part = int(a[i + 1])
			"--out":
				out = a[i + 1]
			"--fast":
				fast = float(a[i + 1])
	get_window().size = Vector2i(64, 64)
	k.tree = get_tree()
	k.place = "user://tests/by_hand"
	k.now = "part %d" % _part
	_go.call_deferred()


func _go() -> void:
	if _part == 1:
		await _first()
	elif _part == 2:
		await _second()
	elif _part == 3:
		await _pages()
	elif _part == 4:
		await _window()
	else:
		await _speed()


func _program() -> void:
	await k.start(["--title", "--saves", k.place])
	k._screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	k._screen.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	k.app.switches.fast = fast


func snap(what: String) -> void:
	await RenderingServer.frame_post_draw
	var i: Image = k._screen.get_texture().get_image()
	i.convert(Image.FORMAT_RGB8)
	i.resize(SMALL.x, SMALL.y, Image.INTERPOLATE_BILINEAR)
	_taken.append(i)
	_names.append(what)
	print("%3d s  %2d  %s" % [(Time.get_ticks_msec() - _began) / 1000, _taken.size(), what])


func _write() -> void:
	var cols := 4
	if not _taken:
		_taken.append(Image.create_empty(SMALL.x, SMALL.y, false, Image.FORMAT_RGB8))
	var all := Image.create_empty(SMALL.x * cols, SMALL.y * ceili(_taken.size() / float(cols)), false, Image.FORMAT_RGB8)
	for i in _taken.size():
		all.blit_rect(_taken[i], Rect2i(Vector2i.ZERO, SMALL), Vector2i(i % cols, i / cols) * SMALL)
	all.save_png(out)
	for f in k.failures:
		print("WRONG  ", f)
	for g in me.gave_up:
		print("gave up: ", g)
	for e in ears.heard.slice(0, 12):
		print("engine: ", e)
	print("%s  %d checks, %d wrong, %d given up, %d engine errors, pressed %s, %d s" % [out, k.checks, k.failures.size(), me.gave_up.size(), ears.heard.size(), me.did, (Time.get_ticks_msec() - _began) / 1000])


# ------------------------------------------------------------- finding things on a screen

static func _holds(node: Node, found: Array[Control] = []) -> Array[Control]:
	for c in node.get_children():
		if c is Control and not c.visible:
			continue
		if c is Control and c.has_meta("spot"):
			found.append(c)
		_holds(c, found)
	return found


func find(name_: String) -> Control:
	if not k.app.ui.stack.top():
		return null
	for c in _holds(k.app.ui.stack.top()):
		if str(c.get_meta("spot")) == name_:
			return c
	return null


static func _rect(c: Control) -> Rect2:
	return c.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, c.size)


## Point at it, turning the wheel first if it is further down, and click.
func click(name_: String) -> bool:
	for i in 60:
		var c := find(name_)
		if not c:
			return k.check(false, "there is no %s on %s" % [name_, k.top()])
		var at := _rect(c).get_center()
		var box: Control = c.get_parent()
		while box and not box is ScrollContainer:
			box = box.get_parent() as Control
		if not box or _rect(box).grow(-4.0).has_point(at):
			me.count("click")
			await k.click(at)
			await k.frames(3)
			return true
		var b := MOUSE_BUTTON_WHEEL_DOWN if at.y > _rect(box).get_center().y else MOUSE_BUTTON_WHEEL_UP
		k.mouse(_rect(box).get_center(), true, b)
		k.mouse(_rect(box).get_center(), false, b)
		await k.frames(2)
	return k.check(false, "%s never comes into view" % name_)


## With arrows only, until the hand is on it. The way a pad gets about.
func reach(name_: String) -> bool:
	var seen := {}
	for i in 60:
		var on := k._screen.gui_get_focus_owner()
		if on and str(on.get_meta("spot", "")) == name_:
			return true
		var c := find(name_)
		if not c:
			return k.check(false, "there is no %s on %s" % [name_, k.top()])
		if not on:
			k.pad(JOY_BUTTON_DPAD_DOWN)
			await k.frames(1)
			k.pad(JOY_BUTTON_DPAD_DOWN, false)
			await k.frames(2)
			continue
		var d := _rect(c).get_center() - _rect(on).get_center()
		var ways: Array[String] = ["down" if d.y > 0 else "up", "right" if d.x > 0 else "left"]
		if absf(d.x) > absf(d.y) * 2.0:
			ways.reverse()
		var tried: Array = seen.get_or_add(str(on.get_meta("spot", on.name)), [])
		var way := ""
		for w: String in ways + (["down", "right", "up", "left"] as Array[String]):
			if not tried.has(w):
				way = w
				break
		if not way:
			tried.clear()
			way = ["down", "right", "up", "left"].pick_random()
		tried.append(way)
		k.pad(Person.PAD[way])
		await k.frames(2)
		k.pad(Person.PAD[way], false)
		await k.frames(3)
	return k.check(false, "%s cannot be reached with arrows on %s" % [name_, k.top()])


## Read whatever Odete has left, pressing a key for each.
func letters() -> int:
	var c := 0
	while k.app.ui.is_open("note") and c < 12:
		await k.frames(20)
		await me.press("act")
		await k.frames(12)
		c += 1
	return c


## Plays until this is true or the night is over. Answers whatever sheet comes up on the way.
func play(ok: Callable, what: String, secs := 400.0) -> bool:
	var end := Time.get_ticks_msec() + int(secs * 1000.0)
	var last := Time.get_ticks_msec()
	while not ok.call():
		await get_tree().process_frame
		var now := Time.get_ticks_msec()
		if now > end:
			me.let_go()
			print("stuck: ", me.doing())
			return k.check(false, "still waiting for %s after %.0f s" % [what, secs])
		var top: String = k.top()
		if top == "note":
			me.let_go()
			await letters()
		elif top == "keepsake":
			me.let_go()
			await k.frames(40)
			await me.press("act")
		elif top == "ask":
			me.let_go()
			await k.frames(20)
			await me.press("act")
			await k.frames(20)
		elif top == "prep":
			me.let_go()
			me.make(k.app.ui.screen("prep"))
		elif top == "stockroom":
			me.let_go()
			await k.frames(20)
			if me.how == "pad":
				await reach(me.fetch)
				await me.press("act")
			else:
				await click(me.fetch)
			await k.frames(4)
		elif top == "talk":
			me.let_go()
			await k.frames(20)
			await me.press("act")
		elif top == "receipt":
			me.let_go()
			return k.check(ok.call(), what)
		elif not me.tick((now - last) / 1000.0):
			return k.check(ok.call(), what)
		last = now
	me.let_go()
	return k.check(true, what)


## The receipt, read to the end and torn off.
func receipt() -> void:
	await k.wait_for(func() -> bool: return k.app.ui.is_open("receipt"), "the receipt", 60.0)
	await k.frames(20)
	await me.press("act")
	await k.frames(50)
	await snap("the receipt of night %d" % (k.app.save.night - 1))
	for i in 20:
		if k.app.changing or k.app.mode.name != "night":
			break
		await me.press("act")
		await k.frames(20)
	await k.in_mode("day")


# ------------------------------------------------------------- part 1: keys and mouse

func _first() -> void:
	k.clean()
	await _program()
	await k.on_screen("title")
	await k.frames(60)
	k.same(k.app.ui.screen("title").data.saves, 0, "no games are kept")
	await snap("the title")
	await click("new")
	await k.in_mode("night")
	k.check(k.app.ui.is_open("start"), "who is on tonight")
	await k.frames(50)
	await snap("who is on tonight")
	await me.press("open")
	await k.frames(12)
	k.check(k.app.ui.is_open("note"), "Odete's first note")
	await k.frames(50)
	await snap("her first note")
	await letters()
	await play(func() -> bool: return k.app.mode.coach.text != "", "the lesson begins", 30.0)
	await k.frames(20)
	await snap("the lesson: %s" % k.app.mode.coach.text)
	var hints := {}
	k.app.mode.coach.say.connect(func(s: String) -> void: hints[s] = true)
	await play(func() -> bool: return k.app.mode.night.tally.served >= 1, "somebody is served with keys", 240.0)
	await k.frames(6)
	await snap("somebody served, by keyboard")
	# Escape in the middle of it, and back.
	await me.press("pause")
	await k.on_screen("settings", 5.0)
	var clock: float = k.app.mode.night.t
	await k.frames(40)
	k.same(k.app.mode.night.t, clock, "the clock stands still meanwhile")
	await snap("Escape: the pause card")
	await me.press("back")
	await k.wait_for(func() -> bool: return k.app.ui.stack.depth() == 0, "Escape closes it again", 5.0)
	me.how = "mouse"
	var by: int = k.app.mode.night.tally.served
	await play(func() -> bool: return k.app.mode.running() and k.app.mode.night.tally.served > by, "somebody is served with the mouse", 240.0)
	await k.frames(6)
	await snap("somebody served, by mouse")
	await play(func() -> bool: return k.app.ui.is_open("receipt"), "the first night ends", 500.0)
	await receipt()
	k.check(k.app.save.taught.has("basics"), "the lesson has been learned")
	k.same(SaveIo.card(1).night, 2, "kept on the disk")
	print("hints: ", "  |  ".join(hints.keys()))
	await letters()
	await k.frames(50)
	await snap("the day")
	await _shopping()
	await _open_up()
	k.same(k.app.save.night, 2, "the second night")
	me.how = "keys"
	await play(func() -> bool: return k.app.mode.night.tally.served >= 2, "two served in the second night", 240.0)
	await snap("the second night")
	await play(func() -> bool: return k.app.ui.is_open("receipt"), "the second night ends", 500.0)
	await receipt()
	k.same(SaveIo.card(1).night, 3, "kept on the disk as well")
	await letters()
	await k.frames(30)
	await click("menu")
	await k.on_screen("settings", 5.0)
	await k.frames(20)
	await click("leave")
	await k.in_mode("title")
	await k.frames(60)
	await snap("back at the title")
	k.same(k.app.ui.screen("title").data.night, 3, "it knows where we were")
	_write()
	# The program leaves by itself from here, and part 2 is another run.
	await click("quit")
	await k.app.wait(3.0)
	print("WRONG  the program is still here three seconds after Quit")
	get_tree().quit(1)


## At the supplier's computer: whatever usually goes, and it is paid for and on its way.
func _ordering() -> void:
	var s: Save = k.app.save
	var had := s.money
	var on_order := s.ordered.size()
	await me.press("turn")
	await k.on_screen("supplier", 5.0)
	await k.frames(20)
	await snap("the supplier, with %.2f" % had)
	if me.how == "pad":
		await reach("usual")
		await me.press("act")
		await k.frames(6)
		await reach("order")
		await me.press("act")
	else:
		await click("usual")
		await k.frames(6)
		await click("order")
	await k.frames(20)
	var cost := 0.0
	for id: String in s.ordered:
		cost += Data.PRODUCTS[id].cost * s.ordered[id]
	k.check(s.ordered.size() > 0, "something is on its way")
	if not on_order:
		k.same(snappedf(had - s.money, 0.01), snappedf(cost, 0.01), "and it cost what it says")
	await snap("ordered, %.2f left" % s.money)
	if k.app.ui.is_open("supplier"):
		await me.press("back")
	await k.frames(20)


## Goods for tonight, a fitting bought, put down and filled, and another one moved.
func _shopping() -> void:
	var app: App = k.app
	var s := app.save
	for i in 6:
		var need := Shop.missing_stock(s)
		if need.is_empty() or not find("m." + need[0]):
			break
		var had := s.money
		await click("m." + need[0])
		k.check(not Shop.missing_stock(s).has(need[0]), "%s is out now, for %.2f" % [need[0], had - s.money])
	await k.frames(20)
	await snap("goods for tonight put out")
	await _ordering()
	var had := s.fixtures.size()
	await click("t.fittings")
	await k.frames(10)
	await snap("fittings: %.2f in the till" % s.money)
	var kinds := ["crate", "stand", "stool", "lamp", "plant"].filter(func(q: String) -> bool: return Data.FIXTURES.has(q) and Data.FIXTURES[q].price <= s.money and Data.FIXTURES[q].night <= s.night)
	if k.check(not kinds.is_empty(), "something there is money for: %.2f" % s.money):
		await click("f." + str(kinds[0]))
		k.check(app.mode.carried.size() > 0, "a %s is in the air" % kinds[0])
		await k.tap_key(KEY_D)
		await k.frames(2)
		await k.tap_key(KEY_A)
		await k.frames(2)
		await k.tap_key(KEY_R)
		await k.frames(20)
		await snap("a %s, about to be put down" % kinds[0])
		var where: Variant = Daytime.auto_place(s, kinds[0])
		var fp := Shop.footprint(kinds[0], app.mode.carried.rot)
		for i in 4:
			if app.mode.carried.why == "":
				break
			await k.tap_key(KEY_R)
			await k.frames(3)
		if app.mode.carried.why != "" and where:
			k.move(app.world.on_screen(Vector3(where.x + fp.w / 2.0, 0, where.z + fp.d / 2.0)))
			await k.frames(3)
		k.same(app.mode.carried.get("why", "gone"), "", "it fits there")
		await k.tap_key(KEY_E)
		await k.frames(6)
		k.same(s.fixtures.size(), had + 1, "bought and put down")
	# What it is to hold is asked at once.
	var goods := _holds(app.ui.stack.top()).filter(func(c: Control) -> bool: return str(c.get_meta("spot")).begins_with("p.") and not c.get("shut"))
	if goods:
		await click(str(goods[0].get_meta("spot")))
	await k.frames(20)
	await snap("filled")
	# Another one is dragged somewhere else with the mouse.
	var f: Placed = null
	var to: Variant = null
	for q in s.fixtures:
		var hit := app.world.at(_place(q))
		if hit.is_empty() or hit.uid != q.uid:
			continue
		to = _elsewhere(s, q)
		if to != null:
			f = q
			break
	if k.check(f != null, "something that can be moved"):
		var fp := Shop.footprint(f.kind, f.rot)
		var from := _place(f)
		var there := from + app.world.on_screen(Vector3(to.x + fp.w / 2.0, 0, to.y + fp.d / 2.0)) - app.world.on_screen(Vector3(f.x + fp.w / 2.0, 0, f.z + fp.d / 2.0))
		k.move(from)
		k.mouse(from, true)
		for i in 8:
			k.move(from.lerp(there, (i + 1) / 8.0))
			await k.frames(2)
		await k.frames(10)
		await snap("a %s, dragged" % f.kind)
		k.mouse(there, false)
		await k.frames(6)
		k.same([f.x, f.z], [to.x, to.y], "and it stands where it was let go of")


func _place(f: Placed) -> Vector2:
	var fp := Shop.footprint(f.kind, f.rot)
	return k.app.world.on_screen(Vector3(f.x + fp.w / 2.0, 0.4, f.z + fp.d / 2.0))


static func _elsewhere(s: Save, f: Placed) -> Variant:
	var dm := Shop.dims(s)
	var fp := Shop.footprint(f.kind, f.rot)
	for z in dm.d - fp.d + 1:
		for x in dm.w - fp.w + 1:
			if absi(x - f.x) + absi(z - f.z) > 1 and not Shop.place_problem(s, f.kind, x, z, f.rot, f.uid):
				return Vector2i(x, z)
	return null


## The way on, by its key. It may ask once whether you are sure.
func _open_up() -> void:
	for i in 4:
		await me.press("open")
		await k.frames(10)
		if k.app.changing or k.app.mode.name == "night":
			break
		if k.app.ui.is_open("day") and k.app.ui.screen("day").sel:
			await me.press("back")
			await k.frames(6)
	await k.in_mode("night")


# ------------------------------------------------------------- part 5: how fast it is

## A busy night at its own speed, a bot at the counter, in three sizes.
func _speed() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	for size: Vector2i in [Vector2i(1280, 720), Vector2i(2560, 1440), Vector2i(3072, 1920)]:
		await k.start(["--night", "12", "--seed", "4"], size)
		k._screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		k._screen.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
		await k.in_mode("night")
		# Everything on that there is to put on.
		var look := {}
		for part: String in Wardrobe.parts():
			look[part] = Wardrobe.parts()[part].of.keys()[-1]
		k.app.save.look = look
		k.app.world.clerk.change(look, k.app.save.style.apron)
		k.let_play(1.0)
		await k.app.wait(22.0)
		var gaps: Array[float] = []
		var last := Time.get_ticks_usec()
		var end := last + 12000000
		while last < end:
			await get_tree().process_frame
			var now := Time.get_ticks_usec()
			gaps.append((now - last) / 1000.0)
			last = now
		gaps.sort()
		var sum := 0.0
		for g in gaps:
			sum += g
		print("%s: %.0f pictures a second, middle %.1f ms, one in a hundred over %.1f ms, longest %.1f ms, %d people" % [
			size, gaps.size() * 1000.0 / sum, gaps[gaps.size() / 2], gaps[gaps.size() * 99 / 100], gaps[-1], k.app.mode.night.guests.size()])
		await snap("%s" % size)
	_write()
	get_tree().quit()


# ------------------------------------------------------------- part 4: the window itself

## On the desktop nobody sees, but a real one.
func _window() -> void:
	var w := get_window()
	var g := GameSettings.new()
	g.path = ""
	g.read()
	var room := DisplayServer.screen_get_usable_rect(w.current_screen)
	print("screen %s, room for a window %s, first size %s" % [DisplayServer.screen_get_size(w.current_screen), room, g.value("size")])
	g._window()
	await k.frames(10)
	var first := w.size
	print("in a window: %s at %s, with frame %s" % [w.size, w.position, w.get_size_with_decorations()])
	k.check("%dx%d" % [w.size.x, w.size.y] == g.value("size"), "the size it is meant to have")
	k.check(room.encloses(Rect2i(w.get_position_with_decorations() + Vector2i(8, 0), w.get_size_with_decorations() - Vector2i(16, 8))), "all of it on the screen, frame and all")
	for s: Array in g.sizes():
		g.change("size", s[0])
		await k.frames(6)
		print("asked for %s, got %s at %s" % [s[0], w.size, w.position])
	g.change("window", "borderless")
	await k.frames(10)
	print("no frame: %s at %s" % [w.size, w.position])
	k.check(w.size.x >= DisplayServer.screen_get_size(w.current_screen).x, "the whole screen")
	g.change("size", "%dx%d" % [first.x, first.y])
	g.change("window", "window")
	await k.frames(10)
	k.same(w.size, first, "and back in a window")
	_write()
	get_tree().quit()


# ------------------------------------------------------------- part 3: every page

func _pages() -> void:
	await k.start(["--day", "9", "--skill", "expert"])
	k._screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	k._screen.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	await k.in_mode("day")
	await letters()
	k.app.save.money = 640.0
	k.app.ui.screen("day").refresh({})
	for tab: String in ["shelves", "fittings", "kit", "look"]:
		await click("t." + tab)
		await k.frames(40)
		await snap(tab)
		var list: Control = k.app.ui.screen("day")._scroll
		for i in 9:
			k.mouse(_rect(list).get_center(), true, MOUSE_BUTTON_WHEEL_DOWN)
			k.mouse(_rect(list).get_center(), false, MOUSE_BUTTON_WHEEL_DOWN)
			await k.frames(3)
		await snap(tab + ", further down")
	await click("t.shelves")
	k.app.ui.screen("day").pick(k.app.save.fixtures[0].uid, 0)
	await k.frames(20)
	await snap("one fitting")
	await me.press("back")
	await me.press("notes")
	await k.on_screen("who", 5.0)
	await k.frames(60)
	await snap("who wants what")
	for i in 3:
		await me.press("right")
	await k.frames(20)
	await snap("who wants what, further on")
	await me.press("back")
	await k.frames(10)
	await me.press("pause")
	await k.on_screen("settings", 5.0)
	for tab: String in ["picture", "easier", "keys"]:
		await click("t." + tab)
		await k.frames(10)
		await snap("settings, " + tab)
	_write()
	get_tree().quit()


# ------------------------------------------------------------- part 2: a pad

func _second() -> void:
	me.how = "pad"
	SaveIo.dir = k.place
	var played := SaveIo.read(1) != null
	if not played:
		# Part 1 has not been played here. A game like the one it leaves.
		var s := Shop.new_save(7)
		Stockroom.open_up(s)
		s.night = 3
		s.money = 160.0
		s.taught.append_array(["basics", "note-1", "note-2", "day"])
		k.check(SaveIo.write(1, s), "a game to go on with")
	await _program()
	await k.on_screen("title")
	await k.frames(60)
	k.same(k.app.ui.screen("title").data.night, 3, "started again, and the game is there")
	await reach("continue")
	await k.frames(20)
	await snap("started again: the title, with a pad")
	await me.press("act")
	await k.in_mode("day")
	if played:
		k.same(k.app.ui.is_open("note"), false, "no letter twice")
	await letters()
	await k.frames(30)
	k.same(UiKeys.device, "xbox", "the pad's own buttons are shown")
	await snap("on with the day, by pad")
	var s: Save = k.app.save
	for i in 6:
		var need := Shop.missing_stock(s)
		if need.is_empty() or not find("m." + need[0]):
			break
		await reach("m." + need[0])
		await me.press("act")
		await k.frames(4)
		k.check(not Shop.missing_stock(s).has(need[0]) or k.app.mode.carried.size() > 0 or s.money < 5.0, "%s put out with the pad" % need[0])
	await _ordering()
	await _open_up()
	await letters()
	await play(func() -> bool: return k.app.mode.night.tally.served >= 2, "two served with the pad", 300.0)
	await snap("the third night, by pad")
	await me.press("pause")
	await k.on_screen("settings", 5.0)
	await k.frames(20)
	await snap("Menu button: the pause card")
	var was: Dictionary = SaveIo.read(1).to_data()
	await reach("leave")
	await me.press("act")
	await k.in_mode("title")
	await k.frames(40)
	k.same(SaveIo.read(1).to_data(), was, "a night broken off is not written down")
	_write()
	await reach("quit")
	await me.press("act")
	await k.app.wait(3.0)
	print("WRONG  the program is still here three seconds after Quit")
	get_tree().quit(1)
