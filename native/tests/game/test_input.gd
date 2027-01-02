extends "res://tests/game/kit.gd"
## Keys, mouse, controller and touch, through the real program: what is pressed is what the clerk does.


func _night() -> void:
	await start(["--night", "6", "--seed", "3"])
	await in_mode("night")
	app.ui.clear()
	await frames(2)
	app.mode.night.events.clear()


func _walked(before: Vector2) -> Vector2:
	var c: Clerk = app.mode.night.clerk
	return Vector2(c.x, c.z) - before


func _at() -> Vector2:
	var c: Clerk = app.mode.night.clerk
	return Vector2(c.x, c.z)


## Up on the keyboard is away from the camera, whatever way it looks.
func test_walking_with_keys() -> void:
	await _night()
	var c := app.controls
	for a: Array in [["up", KEY_W, Vector2(0, 1)], ["down", KEY_S, Vector2(0, -1)], ["left", KEY_A, Vector2(-1, 0)], ["right", KEY_D, Vector2(1, 0)]]:
		key(a[1])
		var i := c.read(0.0)
		same(Vector2(i.mx, -i.mz), a[2], "%s, camera looking north" % a[0])
		var j := c.read(PI / 2.0)
		check(Vector2(j.mx, -j.mz).is_equal_approx((a[2] as Vector2).rotated(PI / 2.0)), "%s, camera turned" % a[0])
		key(a[1], false)
	key(KEY_W)
	key(KEY_D)
	var k := c.read(0.3)
	check(absf(Vector2(k.mx, k.mz).length() - 1.0) < 1e-6, "slantwise is no faster")
	key(KEY_W, false)
	key(KEY_D, false)
	same(c.read(0.0).mx, 0.0, "let go, nothing")
	# And for real.
	app.mode.night.clerk.x = 3.4
	app.mode.night.clerk.z = 3.4
	var from := _at()
	key(KEY_D)
	await wait_for(func() -> bool: return _walked(from).length() > 0.3, "the clerk walks", 10.0)
	key(KEY_D, false)
	var on := app.world.on_screen(Vector3(_at().x, 0, _at().y)) - app.world.on_screen(Vector3(from.x, 0, from.y))
	check(on.x > 10.0 and absf(on.y) < on.x * 0.35, "to the right on the screen: %s" % on)


func test_presses_count_once() -> void:
	await _night()
	var c := app.controls
	app.changing = true
	app._listen()
	key(KEY_E)
	same(c.read(0.0).act, false, "nothing counts during a change")
	key(KEY_E, false)
	app.changing = false
	app._listen()
	key(KEY_E)
	key(KEY_E, false)
	same(c.read(0.0).act, true, "pressed and let go between two steps still counts")
	same(c.read(0.0).act, false, "but only once")


func test_the_mop_held_or_switched() -> void:
	await _night()
	var c := app.controls
	var k: Key = UiKeys.bound.mop[0][0]
	key(k)
	same(c.read(0.0).mop, true, "held")
	key(k, false)
	same(c.read(0.0).mop, false, "let go")
	app.settings.change("mop", "toggle")
	key(k)
	key(k, false)
	same(c.read(0.0).mop, true, "pressed once: on")
	key(k)
	key(k, false)
	same(c.read(0.0).mop, false, "and once more: off")


func test_other_keys() -> void:
	await _night()
	UiKeys.bound.right[0].assign([KEY_L])
	key(KEY_D)
	same(app.controls.read(0.0).mx, 0.0, "D is no longer right")
	key(KEY_L)
	same(app.controls.read(0.0).mx, 1.0, "L is")


func test_a_controller() -> void:
	await _night()
	var c := app.controls
	axis(JOY_AXIS_LEFT_X, 0.1)
	same(c.read(0.0).mx, 0.0, "a worn stick walks nowhere")
	axis(JOY_AXIS_LEFT_X, 0.6)
	check(absf(c.read(0.0).mx - 0.6) < 0.01, "half way is half as fast")
	axis(JOY_AXIS_LEFT_X, 0.0)
	axis(JOY_AXIS_LEFT_Y, -1.0)
	same(c.read(0.0).mz, -1.0, "up is up")
	axis(JOY_AXIS_LEFT_Y, 0.0)
	pad(JOY_BUTTON_A)
	pad(JOY_BUTTON_A, false)
	same(c.read(0.0).act, true, "A")
	same(UiKeys.device == "xbox" or UiKeys.device == "playstation", true, "and the slips show buttons now: %s" % UiKeys.device)


func test_looking_away_lets_go() -> void:
	await _night()
	key(KEY_D)
	app.controls.notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	same(app.controls.read(0.0).mx, 0.0, "nobody walks on by themselves")


## Tapping a shelf fetches from it; tapping the floor goes there.
func test_tapping() -> void:
	await _night()
	var n: Night = app.mode.night
	var ref: SlotRef = n.slots.filter(func(r: SlotRef) -> bool: return r.uid >= 0 and r.state.qty > 0 and not Shop.is_machine(r.kind))[0]
	var at := app.world.on_screen(Vector3(ref.x, 0.5, ref.z + 0.2))
	var t: Variant = app.mode.under(at)
	check(t != null and t.kind == "slot", "a shelf is under the pointer: %s" % [t])
	await click(at)
	await wait_for(func() -> bool: return not n.clerk.hands.is_empty(), "something is fetched", 20.0)
	n.clerk.hands.clear()
	n.clerk.path.clear()
	var free: Variant = null
	for x: float in [3.5, 4.5, 5.5, 2.8]:
		for z: float in [3.4, 2.4, 4.4]:
			var p := app.world.on_screen(Vector3(x, 0, z))
			if free == null and app.mode.under(p) == null and n.nav.find(n.clerk.x, n.clerk.z, x, z) != null:
				free = [p, x, z]
	if check(free != null, "there is bare floor somewhere"):
		await click(free[0])
		await wait_for(func() -> bool: return _at().distance_to(Vector2(free[1], free[2])) < 0.4, "the clerk goes there", 15.0)


## Held down, the clerk follows; with the right button the mop comes along.
func test_leading() -> void:
	await _night()
	var n: Night = app.mode.night
	n.clerk.x = 3.4
	n.clerk.z = 3.6
	await frames(2)
	mouse(app.world.on_screen(Vector3(5.6, 0, 3.6)), true, MOUSE_BUTTON_RIGHT)
	await wait_for(func() -> bool: return n.clerk.mopping and n.clerk.x > 3.8, "mopping on the way", 10.0)
	mouse(Vector2(700, 400), false, MOUSE_BUTTON_RIGHT)
	await wait_for(func() -> bool: return not n.clerk.mopping, "put away again", 5.0)


## From behind the counter to the other side of it, with the button held: round the end, not into it.
func test_leading_round_the_counter() -> void:
	await _night()
	var n: Night = app.mode.night
	n.clerk.x = 0.6
	n.clerk.z = 2.4
	await frames(2)
	for i in 400:
		# The camera comes along, the pointer stays on that piece of floor.
		var at := app.world.on_screen(Vector3(3.2, 0, 2.4))
		if i:
			move(at)
		else:
			mouse(at, true, MOUSE_BUTTON_RIGHT)
		await frames(1)
		if n.clerk.x > 2.8:
			break
	check(n.clerk.x > 2.8, "on the other side of the counter: %.1f %.1f" % [n.clerk.x, n.clerk.z])
	mouse(Vector2(700, 400), false, MOUSE_BUTTON_RIGHT)


## What is pressed under a sheet stays there.
func test_a_sheet_keeps_keys_to_itself() -> void:
	await _night()
	await tap_key(KEY_ESCAPE)
	await on_screen("settings", 5.0)
	var from := _at()
	var t: float = app.mode.night.t
	key(KEY_D)
	await frames(10)
	key(KEY_D, false)
	same(_walked(from).length(), 0.0, "the clerk stands still")
	same(app.mode.night.t, t, "and so does the clock")
	await tap_key(KEY_ESCAPE)
	await wait_for(func() -> bool: return not app.ui.is_open("settings"), "closed by the same key", 5.0)
	await wait_for(func() -> bool: return app.mode.night.t > t, "the night goes on", 5.0)


## The mouse after the controller: every screen is laid out anew for it, and the click is not lost over that.
func test_the_first_click_after_a_controller() -> void:
	await start(["--title"])
	await in_mode("title")
	await frames(30)
	pad(JOY_BUTTON_DPAD_DOWN)
	pad(JOY_BUTTON_DPAD_DOWN, false)
	await frames(4)
	same(UiKeys.pads(), true, "the controller was seen")
	var s := app.ui.screen("title")
	var b := UiScreen._named(s, "settings")
	check(b != null, "there is a button for the settings")
	if not b:
		return
	var at := b.get_global_transform_with_canvas() * (b.size / 2.0)
	# Without a movement before it, as from a tablet.
	mouse(at, true)
	await frames(2)
	mouse(at, false)
	await frames(6)
	same(UiKeys.device, "keys", "and now the mouse")
	check(app.ui.screen("settings") != null, "the click opened the settings")


## The first click on a ringing telephone walks there, the second picks it up: which ring that is, is for the player.
func test_clicking_the_phone() -> void:
	await _night()
	var n: Night = app.mode.night
	n.clock_in()
	n.house.tonight.assign(["phone"])
	n.house._at.clear()
	n.clerk.x = 3.4
	n.clerk.z = 5.4
	n.clerk.path.clear()
	var at := app.world.on_screen(Vector3(n.phone()[0] + 0.05, 1.15, n.phone()[1] + 0.04))
	var t: Variant = app.mode.under(at)
	check(t == null or t.kind != "phone", "while it is quiet there is nothing to do with it")
	n.house._ring(1)
	n.house._t = 60.0
	await frames(2)
	t = app.mode.under(at)
	check(t != null and t.kind == "phone", "it is under the pointer: %s" % [t])
	await click(at)
	await wait_for(func() -> bool: return n.clerk.target != null and n.clerk.target.kind == "phone" and not n.clerk.path, "the clerk stands at it", 15.0)
	same(n.house.ringing, 1, "and it still rings")
	await click(app.world.on_screen(Vector3(n.phone()[0] + 0.05, 1.15, n.phone()[1] + 0.04)))
	await wait_for(func() -> bool: return n.house.ringing == 0, "the second click picks it up", 5.0)


## Everything that can be used with the button can be clicked.
func test_clicking_what_else_there_is() -> void:
	await _night()
	var n: Night = app.mode.night
	n.clock_in()
	n.faults._break("fuse")
	await frames(2)
	if check(n.faults.now.get("kind", "") == "fuse", "the fuse has gone"):
		var t: Variant = app.mode.under(app.world.on_screen(Vector3(n.faults.now.x, 1.3, n.faults.now.z)))
		check(t != null and t.kind == "fault", "the fuse box: %s" % [t])
	n.faults.now = {}
	var g := Guest.new()
	g.id = 903
	g.species = "person"
	g.need = "hungry"
	g.state = "paying"
	g.x = Shop.SPOT_X
	g.z = Shop.spot_z(0, n.dm)
	g.bill = {"price": 4.5, "given": 10.0, "pieces": [10.0], "due": 5.5}
	g.says = Guest.Says.new("There.", "ask")
	n.guests.append(g)
	var p: Variant = app.mode.under(app.world.on_screen(Vector3(1.4, 1.05, g.z)))
	check(p != null and p.kind == "till", "money on the counter: %s" % [p])


## Odete's notes are read while the night goes on, at its own speed. Behind a settings sheet it stands still.
func test_reading_costs_time() -> void:
	await _night()
	var n: Night = app.mode.night
	app.mode.ropes(false)
	# Tests are played faster than people do.
	app.auto = null
	n.clock_in()
	await frames(5)
	var gone := func() -> float:
		# The clock on the wall runs as the buses do, so this is in seconds.
		var was := n.t
		for i in 30:
			app.mode.tick(1.0 / 30.0)
		return n.t - was
	var free: float = gone.call()
	app.open_notes()
	await frames(2)
	same(top(), "who", "the notes are open")
	check(app.ui.reading(), "and the shop goes on")
	var read: float = gone.call()
	check(read > 0.0 and absf(read - free) < free * 0.1, "as fast as without them: %.3f and %.3f" % [read, free])
	await tap_key(KEY_TAB)
	await frames(4)
	check(not app.ui.is_open("who"), "the same key puts them away")
	app.open_settings()
	await frames(2)
	app.open_notes()
	await frames(2)
	same(gone.call(), 0.0, "behind the settings nothing moves")
	check(not app.ui.reading(), "and it knows that")
