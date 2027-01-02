extends "res://tests/sim/kit.gd"
## What the game's tests start from: the program itself in a screen of its own, and hands to play it with.

## Where the games and settings of a test are kept. Emptied before each.
## Where these games are kept. Two runs at once must not share one.
## A folder for this run alone: two runs side by side would take each other's saves away.
static var place := "user://tests/game-%d" % OS.get_process_id()

var tree: SceneTree
## A complaint of the engine's that belongs to this test.
var expected := ""
var app: App
var _screen: SubViewport


## The program, started with these switches. It never touches what the player keeps.
func start(args: Array[String] = [], size := Vector2i(1280, 720)) -> App:
	await sweep()
	_screen = SubViewport.new()
	_screen.size = size
	_screen.handle_input_locally = true
	tree.root.add_child(_screen)
	app = App.new(Switches.new(PackedStringArray(["--quiet-window"] + args)))
	_screen.add_child(app)
	await frames(4)
	return app


## Taken down again, with everything as it was.
func sweep() -> void:
	if app:
		app.queue_free()
		_screen.queue_free()
		app = null
		_screen = null
		await frames(2)
	SaveIo.dir = "user://saves"
	Ui.text_size = 0
	Ui.plain_hand = false
	Ui.colours = ""
	Ui.motion = true
	UiKeys.device = "keys"
	UiKeys.reset()


## An empty place for games. Only ever that one: with a script that does not parse, `place` can be "", which is the
## folder of the project itself.
static func clean() -> String:
	if not place.begins_with("user://tests/game-"):
		push_error("No folder of its own to empty: " + place)
		(Engine.get_main_loop() as SceneTree).quit(1)
		return "user://tests/none"
	for f in DirAccess.get_files_at(place) if DirAccess.dir_exists_absolute(place) else PackedStringArray():
		DirAccess.remove_absolute(place.path_join(f))
	DirAccess.make_dir_recursive_absolute(place)
	return place


func frames(n := 3) -> void:
	for i in n:
		await tree.process_frame


## Wait for something to come true. Complains instead of hanging.
func wait_for(ok: Callable, what: String, secs := 30.0) -> bool:
	var until_ := Time.get_ticks_msec() + int(secs * 1000.0)
	while not ok.call():
		if Time.get_ticks_msec() > until_:
			return check(false, "still waiting for %s after %.0f s (%s, on top: %s)" % [what, secs, app.mode.name if app else "no program", top()])
		await tree.process_frame
	return check(true, what)


## The name of the screen on top.
func top() -> String:
	return str(app.ui._names.get(app.ui.stack.top(), "")) if app and app.ui.stack.top() else ""


## Put away whatever lies on top before anything can be done: letters, what is new, Odete's card. Says how many letters.
func read_all() -> int:
	var letters := 0
	for i in 40:
		if not top() in ["start", "note", "unlocked", "house"]:
			break
		if top() == "start":
			app.ui.screen("start").act("done")
			await frames(6)
			continue
		letters += int(top() == "note")
		app.ui.stack.key("act")
		await frames(6)
	return letters


func on_screen(name: String, secs := 30.0) -> bool:
	return await wait_for(func() -> bool: return app.ui.is_open(name) and not app.changing, name, secs)


func in_mode(name: String, secs := 30.0) -> bool:
	return await wait_for(func() -> bool: return app.mode.name == name and not app.changing, name, secs)


# ------------------------------------------------------------- hands

func push(e: InputEvent) -> void:
	_screen.push_input(e, true)


func key(code: Key, down := true) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.keycode = code
	e.pressed = down
	push(e)


func tap_key(code: Key) -> void:
	key(code)
	await frames(1)
	key(code, false)


func mouse(at: Vector2, down: bool, button := MOUSE_BUTTON_LEFT) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = button
	e.position = at
	e.global_position = at
	e.pressed = down
	push(e)


func move(at: Vector2) -> void:
	var e := InputEventMouseMotion.new()
	e.position = at
	e.global_position = at
	push(e)


func click(at: Vector2) -> void:
	move(at)
	mouse(at, true)
	await frames(1)
	mouse(at, false)


func pad(button: JoyButton, down := true) -> void:
	var e := InputEventJoypadButton.new()
	e.button_index = button
	e.pressed = down
	push(e)


func axis(which: JoyAxis, v: float) -> void:
	var e := InputEventJoypadMotion.new()
	e.axis = which
	e.axis_value = v
	push(e)


## A bot instead of hands, from now on, at so many times the speed.
func let_play(fast := 30.0, skill: Bot.Skill = Bot.EXPERT) -> void:
	app.switches.fast = fast
	app.mode.bot = Bot.new(app.mode.night, skill, Rng.new(5))
