extends "res://tests/game/kit.gd"
## What somebody at a real computer does besides playing: looks away, comes back, turns the sound down, has a damaged
## file, closes the window.


func _look(away: bool) -> void:
	app.notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT if away else Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	await frames(2)


func _night() -> void:
	await start(["--night", "4", "--seed", "3"])
	await in_mode("night")
	# As in a window of its own: a quiet one has nobody to look away.
	app.switches.quiet = false
	await read_all()


func test_looking_away_pauses_the_night() -> void:
	await _night()
	await frames(20)
	var t: float = app.mode.night.t
	over(t, 0.0, "time goes by")
	await _look(true)
	same(top(), "settings", "the pause card is up")
	check(app.sound._hushed, "and nothing is heard")
	t = app.mode.night.t
	await frames(20)
	same(app.mode.night.t, t, "the night waits")
	await _look(false)
	check(not app.sound._hushed, "it is heard again")
	same(top(), "settings", "it still waits, until the player is ready")
	await tap_key(KEY_ESCAPE)
	await frames(10)
	same(top(), "", "Escape goes on")
	over(app.mode.night.t, t, "and so does the night")


## The night goes on behind Odete's notes, so it has to be stopped there too. A sheet it stands still for stays as it is.
func test_looking_away_while_reading_stops_the_night() -> void:
	await _night()
	await tap_key(KEY_TAB)
	await frames(3)
	same(top(), "who", "the notes are open")
	await _look(true)
	await _look(false)
	same(top(), "settings", "it waits")
	check(not app.ui.beside(), "and the night with it")
	await _look(true)
	await _look(false)
	same(app.ui.stack.depth(), 2, "nothing more on top")
	await tap_key(KEY_ESCAPE)
	await frames(10)
	same(top(), "who", "and the notes are still there")


func test_the_volumes_reach_the_loudspeaker() -> void:
	await _night()
	var loud := func(bus: String) -> float: return AudioServer.get_bus_volume_db(AudioServer.get_bus_index(bus))
	await tap_key(KEY_ESCAPE)
	await on_screen("settings", 5.0)
	var was := {}
	for i in AudioServer.bus_count:
		was[AudioServer.get_bus_name(i)] = AudioServer.get_bus_volume_db(i)
	app.ui.screen("settings").act("set", {"what": "master", "value": 0.0})
	await tap_key(KEY_ESCAPE)
	await frames(60)
	var quiet := 0.0
	for i in AudioServer.bus_count:
		quiet = minf(quiet, AudioServer.get_bus_volume_db(i))
	under(quiet, -50.0, "with everything at nought, nothing: %s" % [was])
	app.settings.change("master", 0.8)
	app.settings.change("music", 0.0)
	await frames(60)
	check(AudioServer.get_bus_index("Radio") < 0 or loud.call("Radio") < -50.0 or AudioServer.get_bus_index("Music") >= 0 and loud.call("Music") < -50.0, "and the radio alone")


func test_a_damaged_game_is_told_of() -> void:
	var place := clean()
	SaveIo.dir = place
	var s := Shop.new_save(4)
	s.night = 5
	SaveIo.write(1, s, 3.0)
	for f in DirAccess.get_files_at(place):
		var w := FileAccess.open(place.path_join(f), FileAccess.WRITE)
		w.store_string("{\"night\": 5, \"mon")
		w.close()
	await start(["--title", "--saves", place])
	await on_screen("title")
	same(top(), "ask", "it is said at once")
	check(str(app.ui.screen("ask").data.text).contains("damaged"), "in words: %s" % app.ui.screen("ask").data.text)
	await tap_key(KEY_ENTER)
	await frames(4)
	same(top(), "saves", "and the cards are shown")
	await tap_key(KEY_ESCAPE)
	await frames(4)
	same(top(), "title", "back to the title")
	app.ui.screen("title").act("new")
	await frames(4)
	same(top(), "saves", "a new game asks for a place, because there is something there")
	app.ui.screen("saves").act("take", {"slot": 1, "state": "damaged"})
	await frames(4)
	same(top(), "ask", "are you sure")
	app.ui.screen("ask").act("yes")
	await in_mode("night")
	same(app.save.night, 1, "and off it goes")


func test_a_disk_that_takes_nothing() -> void:
	expected = "Could not create directory"
	var place := clean()
	await start(["--title", "--saves", place])
	await on_screen("title")
	app.begin(1)
	SaveIo.dir = "Q:/nowhere/at/all"
	app.keep(true)
	await frames(3)
	same(top(), "ask", "not being able to save is said: %s" % (app.ui.screen("ask").data.text if app.ui.screen("ask") else ""))
	app.ui.screen("ask").act("no")
	await frames(3)
	same(top(), "title", "and the game goes on")
	app.keep(true)
	await frames(3)
	same(top(), "title", "it is said once")
	SaveIo.dir = place
	app.keep(true)
	same(SaveIo.card(1).state, "good", "as soon as it can, it does")


## The cross in the corner, in the middle of a night and in the middle of a change.
func test_closing_the_window() -> void:
	await _night()
	app.closes = false
	app.notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	same(app.left, 1, "at night")
	app.go(load("res://game/modes/title.gd").new(app))
	await frames(2)
	check(app.changing, "between two scenes")
	app.notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	same(app.left, 2, "as well")


## With a signal in the shop, seen in the floor, and the mop going, the radio finds the clerk's own song. W-06.
func test_the_radio_knows_the_clerks_song() -> void:
	await start(["--night", "9", "--seed", "3"])
	await in_mode("night")
	var n: Night = app.mode.night
	app.ui.clear()
	n.clock_in()
	n.plan[0].pax = [Routes.Passenger.new("signal", "bored", "I could eat.", 5)] as Array[Routes.Passenger]
	n.plan[0].dwell = 90.0
	n.bus.wait = 0.1
	app.switches.fast = 6.0
	await wait_for(func() -> bool: return n.guests.any(func(g: Guest) -> bool: return g.species == "signal" and g.state == "waiting"), "the signal waits", 30.0)
	app.switches.fast = 1.0
	var radio: Object = app.sound.radio
	same(radio._own_to, 0.0, "not without the mop")
	var g: Guest = n.guests.filter(func(o: Guest) -> bool: return o.species == "signal")[0]
	n.grime.splash(g.x + 0.7, g.z + 1.0, 3.0, -1.0, 1.0, n.rng)
	stand(n, 3.4, 5.5, 0.0, [])
	key(KEY_SPACE)
	await wait_for(func() -> bool: return radio._own_to > 0.0, "it slips onto the song", 12.0)
	key(KEY_SPACE, false)
	await wait_for(func() -> bool: return radio._own_to <= 0.0, "and back again", 12.0)
