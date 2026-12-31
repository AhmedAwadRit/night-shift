extends "res://tests/game/kit.gd"
## Somebody who presses everything, all the time and without sense: a child, a cat, a tester. The program may never end
## up where nothing helps any more.

const KEYS: Array[Key] = [
	KEY_W, KEY_A, KEY_S, KEY_D, KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_E, KEY_E, KEY_E, KEY_ENTER, KEY_ENTER, KEY_SPACE, KEY_SHIFT, KEY_Q, KEY_R,
	KEY_TAB, KEY_N, KEY_ESCAPE, KEY_ESCAPE, KEY_P, KEY_M, KEY_O, KEY_O, KEY_F11, KEY_BACKSPACE, KEY_DELETE, KEY_1, KEY_B,
]
const PADS: Array[JoyButton] = [
	JOY_BUTTON_A, JOY_BUTTON_A, JOY_BUTTON_A, JOY_BUTTON_B, JOY_BUTTON_X, JOY_BUTTON_Y, JOY_BUTTON_START, JOY_BUTTON_BACK, JOY_BUTTON_LEFT_SHOULDER,
	JOY_BUTTON_RIGHT_SHOULDER, JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_RIGHT,
]

var _rng := RandomNumberGenerator.new()
var _lately: Array[String] = []


func _something() -> void:
	var at := Vector2(_rng.randf_range(0, 1280), _rng.randf_range(0, 720))
	var said := ""
	match _rng.randi() % 10:
		0, 1, 2, 3:
			var k: Key = KEYS[_rng.randi() % KEYS.size()]
			said = OS.get_keycode_string(k)
			key(k)
			await frames(_rng.randi() % 4)
			key(k, false)
		4, 5:
			var b: JoyButton = PADS[_rng.randi() % PADS.size()]
			said = "pad %d" % b
			pad(b)
			await frames(_rng.randi() % 3)
			pad(b, false)
		6, 7:
			# Whatever can be pressed, more often than bare floor.
			var all := app.ui.stack.top().find_children("*", "BaseButton", true, false).filter(func(q: Control) -> bool: return q.is_visible_in_tree()) if app.ui.stack.top() else []
			if all:
				var c: Control = all[_rng.randi() % all.size()]
				at = c.get_global_transform_with_canvas() * (c.size / 2.0)
			said = "click %s" % at
			await click(at)
		8:
			said = "drag from %s" % at
			move(at)
			mouse(at, true, MOUSE_BUTTON_RIGHT if _rng.randf() < 0.3 else MOUSE_BUTTON_LEFT)
			for i in 4:
				move(at + Vector2(_rng.randf_range(-200, 200), _rng.randf_range(-200, 200)))
				await frames(1)
			mouse(at, false, MOUSE_BUTTON_LEFT)
			mouse(at, false, MOUSE_BUTTON_RIGHT)
		9:
			said = "wheel and stick"
			mouse(at, true, MOUSE_BUTTON_WHEEL_DOWN)
			mouse(at, false, MOUSE_BUTTON_WHEEL_DOWN)
			axis(JOY_AXIS_LEFT_X, _rng.randf_range(-1, 1))
			await frames(2)
			axis(JOY_AXIS_LEFT_X, 0.0)
	_lately.append("%s/%s: %s" % [app.mode.name, top(), said])
	if _lately.size() > 14:
		_lately.pop_front()


## Keeps on for so long, then has to be able to get to the title and start a night.
func _press_everything(luck: int, args: Array[String], secs: float) -> void:
	_rng.seed = luck
	_lately.clear()
	await start(args)
	app.closes = false
	app.switches.fast = 8.0
	var seen := {}
	var end := Time.get_ticks_msec() + int(secs * 1000.0)
	var since := Time.get_ticks_msec()
	while Time.get_ticks_msec() < end:
		await _something()
		await frames(_rng.randi() % 3)
		seen[app.mode.name + "/" + top()] = seen.get(app.mode.name + "/" + top(), 0) + 1
		if not app.changing:
			since = Time.get_ticks_msec()
		elif Time.get_ticks_msec() - since > 8000:
			check(false, "stuck between two scenes after: %s" % " | ".join(_lately))
			return
	print("         seen: ", seen, "  quit pressed %d times" % app.left)
	# And out again, with nothing but what is on the screen.
	for i in 80:
		if app.mode.name == "title" and top() == "title" and not app.changing:
			break
		if app.changing:
			await frames(4)
			continue
		match top():
			"":
				await tap_key(KEY_ESCAPE)
			"settings":
				app.ui.screen("settings").act("leave" if app.mode.name != "title" else "back")
			"day":
				if app.ui.screen("day").moving():
					await tap_key(KEY_ESCAPE)
				else:
					app.ui.screen("day").act("menu")
			"ask":
				app.ui.screen("ask").act("no")
			"receipt", "note", "keepsake", "lines":
				await tap_key(KEY_ENTER)
			_:
				await tap_key(KEY_ESCAPE)
		await frames(6)
	if not check(app.mode.name == "title" and top() == "title", "back at the title: %s, %s; before that: %s" % [app.mode.name, top(), " | ".join(_lately)]):
		return


func test_at_the_title() -> void:
	await _press_everything(1, ["--title", "--saves", clean()], 14.0)


func test_in_a_first_night() -> void:
	await _press_everything(2, ["--title", "--saves", clean(), "--fresh"], 4.0)
	await _press_everything(3, ["--fresh"], 14.0)


func test_in_a_later_night() -> void:
	await _press_everything(4, ["--night", "7", "--seed", "5"], 14.0)


func test_in_the_day() -> void:
	await _press_everything(5, ["--day", "8"], 16.0)
	await _press_everything(6, ["--day", "3"], 10.0)
