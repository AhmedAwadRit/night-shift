extends "res://tests/game/kit.gd"
## From the title through the door: in full for somebody who has never been in the shop, short for everybody else, and
## over at once for whoever presses something.

var _walked := false
## How the interface runs when nothing is going on.
var _usual := 0


func _title(args: Array[String] = []) -> void:
	_walked = false
	args.append_array(["--title", "--saves", place])
	await start(args)
	await on_screen("title")
	_usual = app.ui.process_mode
	app.came.connect(func(what: String) -> void: _walked = _walked or what == "way_in")


func _kept() -> void:
	SaveIo.dir = clean()
	var s := Shop.new_save(5)
	s.night = 4
	check(SaveIo.write(1, s, 10.0), "somebody has been here before")


## Seconds from now until this mode has the player's hands in it.
func _until(name: String) -> float:
	var from := Time.get_ticks_msec()
	await in_mode(name, 10.0)
	return (Time.get_ticks_msec() - from) / 1000.0


func _arrived(name: String) -> void:
	same(app.mode.name, name, "in the shop")
	same(app.ui.process_mode, _usual, "the interface is awake")
	await app.wait(0.3)
	check(app.ui.layer.root.modulate.a > 0.99, "and can be seen")
	check(app.world.stage._k >= 1.0, "the camera is where it belongs")
	check(absf(app.world.stage._pose.view - app.world.stage._to.view) < 0.01, "and not on its way")
	check(app.world._held_open == false, "nobody holds the door")


func test_first_time() -> void:
	clean()
	await _title()
	app.ui.screen("title").act("new")
	await app.wait(0.8)
	same([app.mode.name, app.changing, _walked], ["title", true, true], "still on the way across the road")
	var secs := await _until("night")
	check(secs > 1.0 and secs < 5.0, "all of the way: %.1f s more" % secs)
	same(top(), "start", "who is on tonight is asked at the end of it")
	await _arrived("night")


func test_a_key_ends_it() -> void:
	for after: float in [0.3, 2.2]:
		clean()
		await _title()
		app.ui.screen("title").act("new")
		await app.wait(after)
		same(app.changing, true, "on the way after %.1f s" % after)
		await tap_key(KEY_SPACE)
		var secs := await _until("night")
		check(secs < 1.0, "there at once: %.2f s" % secs)
		same(top(), "start", "the key that did it has not answered that as well")
		await _arrived("night")


func test_so_does_a_finger() -> void:
	clean()
	await _title()
	app.ui.screen("title").act("new")
	await app.wait(0.3)
	await click(Vector2(640, 360))
	check(await _until("night") < 1.0, "there at once")
	same(top(), "start", "and the question is still there")


func test_later() -> void:
	_kept()
	await _title()
	app.ui.screen("title").act("continue")
	var secs := await _until("day")
	same(_walked, true, "a few steps of it")
	check(secs < 2.0, "short: %.2f s" % secs)
	await _arrived("day")


func test_less_movement() -> void:
	_kept()
	await _title(["--set", "motion=false"])
	same(app.settings.value("motion"), false, "asked for less movement")
	app.ui.screen("title").act("continue")
	await _until("day")
	same(_walked, false, "dark, and there")
	await _arrived("day")


## A car where one would cross: nobody is run over, it is dark for a moment instead.
func test_a_car_in_the_way() -> void:
	clean()
	await _title()
	var road: Object = app.world.road()
	road._send()
	road._cars[-1].node.position.x = 12.0
	app.ui.screen("title").act("new")
	await _until("night")
	same(_walked, false, "not in front of a car")
	await _arrived("night")
