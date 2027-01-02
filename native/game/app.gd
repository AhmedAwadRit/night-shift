class_name App
extends Node
## The running game. Holds what every part of it needs, knows which mode is on, and carries the picture from
## one to the next. What happens in a mode is in modes/, what a night looks and sounds like in director.gd.

## A mode has been entered, or something a picture may wait for: receipt, reveal, card, note.
signal came(what: String)

const SoundFront := preload("res://audio/sound.gd")
## Dark and back, as long as in the browser version.
const DARK := 0.28
const LIGHT := 0.45
## From the title into the shop: up to the door and looking down on the wet floor in it; then the same floor from
## where the game looks. In between the floor's own colour, for as long as it takes to put the next mode there: about
## a fifth of a second. The short way is dark in between: seen from across the road, that green would be a flash.
const DOORWAY := {"target": Vector3(4.2, 0.0, 2.3), "yaw": 180.0, "pitch": 30.0, "view": 1.3}
const INSIDE := {"target": Vector3(4.4, 0.0, 1.7), "yaw": 28.0, "pitch": 35.0, "view": 2.2}
const WET := Color("#2f3d34")
const BLINK := 0.1
## Seconds: all the way, the first time; and when it is known, only the beginning and the end of it.
const WALK := [2.0, 1.2]
const STEP := [0.38, 0.48]

var switches: Switches
var settings := GameSettings.new()
var controls := Controls.new()
var world := World.new()
var ui := UiRoot.new()
var director := Director.new(self)
var pace := Pace.new()
## The autoload Sound. By its place and not by its name, which nobody knows who looks at a script on its own.
var sound: SoundFront = (Engine.get_main_loop() as SceneTree).root.get_node_or_null(^"Sound")
## Somebody other than the player has something to do here, or null.
var auto: Autoplay
var mode: GameMode

## The game being played, the place it is kept in (0: nowhere), and the minutes spent on it (-1: nobody counted).
var save: Save
var slot := 0
var minutes := 0.0
## There was so little in the till this morning that Odete had to help. Until she has said so.
var poor := false
## The night as it was left to order and arrange things, before the shop opened. What was mopped stays mopped.
var prepared: Night
## The save as it was when tonight began, for when somebody does not get through it.
var before := {}
## A game begun on the title just now: whose it is has not been asked yet.
var anew := false
## Of which day the new things have been shown already.
var announced := 0
## By which rules a night is played. A test may want the old ones.
var rules := Rules.new()
## Between two modes: nothing pressed counts, and nobody may ask for a third.
var changing := false
## Off in a test that presses everything there is: Quit is only counted then.
var closes := true
var left := 0

## Something in the save is not on the disk yet, and for how long.
var _unsaved := -1.0
var _bright := 1.0
var _told := ""
var _away := false
## On the way in, and somebody would rather be there.
var _walking := false
var _hurry := false
## What a yes to the question on the screen does.
var _then := Callable()


func _init(s := Switches.new()) -> void:
	switches = s
	name = "App"
	process_mode = PROCESS_MODE_ALWAYS


func _ready() -> void:
	get_tree().auto_accept_quit = false
	_hang_photos()
	# In this order: the picture knows where the camera is before anything is written on it.
	add_child(world)
	add_child(ui)
	add_child(controls)
	settings.no_window = switches.quiet or switches.size != Vector2i.ZERO
	if switches.apart():
		settings.path = ""
	elif switches.saves:
		settings.path = switches.saves.path_join("settings.cfg")
		SaveIo.dir = switches.saves
	settings.read()
	for k: String in switches.set_to:
		if GameSettings.fits(k, switches.set_to[k]):
			settings.values[k] = switches.set_to[k]
	settings.changed.connect(_settled)
	pace.slower.connect(func(level: int) -> void: world.stage.quality(level))
	settings.apply()
	if switches.device:
		UiKeys.device = switches.device
	if not Ui.bus.cue.is_connected(sound.play):
		Ui.bus.cue.connect(sound.play)
	Ui.bus.changed.connect(func() -> void: director.touch(UiKeys.device == "touch"))
	sound.where = world.on_screen
	world.marked.connect(sound.mark)
	ui.covered.connect(_covered)
	ui.action_pressed.connect(_heard)
	ui.layer.rescaled.connect(func() -> void: controls.grain = ui.layer.factor)
	controls.grain = ui.layer.factor
	controls.tapped.connect(func(at: Vector2) -> void: mode.tapped(at))
	controls.pointed.connect(func(what: String, at: Vector2) -> void: mode.pointed(what, at))
	controls.asked.connect(_asked)
	world.tube_out.connect(director.tube_out)
	get_window().files_dropped.connect(_dropped)
	world.stage.cover(Color.BLACK)
	if Autoplay.wanted(switches):
		auto = Autoplay.new(self)
	_first()
	_light()


## Small pictures of everything the interface talks about. Taken by tests/game/studio.gd.
static func _hang_photos() -> void:
	const PHOTOS := "res://assets/ui/photos/"
	for f in ResourceLoader.list_directory(PHOTOS):
		if f.ends_with(".png"):
			UiPhotos.put(f.get_basename(), load(PHOTOS + f))


## The title, unless the program was started with something else in mind.
func _first() -> void:
	var s := switches
	if s.title or not (s.night or s.day or s.fresh or (s.bot and not s.saves)):
		_enter(TitleMode.new(self))
		if not s.apart():
			_warn()
		return
	begin(0)
	save = Shop.new_save(7)
	if s.night or s.day:
		save = Autoplay.catch_up(save, s.day if s.day else s.night, s.skill, not s.day)
	_enter(DayMode.new(self) if s.day else NightMode.new(self))


## Something is wrong with what is kept: say so before anybody wonders where their shop has gone.
func _warn() -> void:
	var last := SaveIo.latest()
	for c in SaveIo.list():
		if c.problem and (not last or c.slot == last):
			ask("Card %d. %s" % [c.slot, c.problem], "Look at the cards", func() -> void: mode.heard("title", "load", {}), false, "Got it")
			return


# ------------------------------------------------------------- games

## A new game, in this place. Nothing is written down before the first night is over.
func begin(where: int) -> void:
	save = Shop.new_save(randi() & 0xffff)
	slot = where
	minutes = 0.0
	poor = false
	prepared = null


## The game kept in this place, or false if it cannot be read.
func take_up(where: int) -> bool:
	var s := SaveIo.read(where)
	if not s:
		return false
	save = s
	slot = where
	minutes = maxf(0.0, SaveIo.card(where).minutes)
	poor = false
	prepared = null
	return true


## The save has changed. It is on the disk within a second or so, and at once when it matters.
func keep(now := false) -> void:
	if now:
		_write()
	elif _unsaved < 0.0:
		_unsaved = 0.0


func _write() -> void:
	_unsaved = -1.0
	if not slot or not save or (switches.apart() and not switches.saves):
		return
	if not SaveIo.write(slot, save, minutes):
		push_warning("not saved: " + SaveIo.problem)
		if _told != SaveIo.problem:
			_told = SaveIo.problem
			ask(SaveIo.problem, "Try again", func() -> void:
				_told = ""
				_write(), false, "Go on without")
	else:
		_told = ""


# ------------------------------------------------------------- from one mode to the next

func _enter(m: GameMode) -> void:
	if mode:
		mode.on = false
		mode.leave()
	controls.release()
	controls.mop_on = false
	mode = m
	mode.on = true
	_bright = 1.0
	mode.enter()
	director.frame(true)
	pace.rest()
	_listen()
	came.emit(m.name)


## The night runs on into its ending: nothing in between.
func finale(m: EndingMode) -> void:
	_enter(m)


## Dark, the next mode behind it, and light again.
func go(m: GameMode) -> void:
	cut(_enter.bind(m))


## Dark, then this, then light again. Asked for in the middle of another one, it does not happen.
func cut(what: Callable) -> void:
	if changing:
		return
	_close_hands(true)
	var t := create_tween()
	t.tween_property(ui.layer.root, "modulate:a", 0.0, 0.16)
	world.stage.cover(Color.BLACK, DARK)
	await wait(DARK)
	what.call()
	_close_hands(false)
	t.kill()
	ui.layer.root.modulate.a = 1.0
	await _drawn()
	_light()


## The shop's shutter instead of the dark: between a night and the day after it.
func shut(word: String, m: GameMode) -> void:
	if changing:
		return
	_close_hands(true)
	await ui.shutter.down(word)
	_enter(m)
	# Whoever comes from a lost night comes out of the dark, and nobody sees it get light behind this.
	world.stage.cover(Color(0, 0, 0, 1.0 - _bright))
	await _drawn()
	_close_hands(false)
	await ui.shutter.up()


## From the title through the door. The first time all the way across the road, later only as much of it as the dark
## would have taken anyway. Any key, button or finger: there at once.
func walk_in(m: GameMode, all_of_it: bool) -> void:
	if changing:
		return
	if not settings.value("motion") or not world.road().cross(WALK[0]):
		go(m)
		return
	_close_hands(true)
	_walking = true
	_hurry = false
	var s := world.stage
	var secs: Array = WALK if all_of_it else STEP
	var to := DOORWAY
	if not all_of_it:
		# As fast as that, thirty metres would be a jolt. A few steps towards it, and the dark does the rest.
		to = {"target": (s._pose.target as Vector3).lerp(DOORWAY.target, 0.3), "view": s._pose.view * 0.72}
	var t := create_tween()
	t.tween_property(ui.layer.root, "modulate:a", 0.0, 0.16)
	s.go(to, secs[0])
	came.emit("way_in")
	await _on_the_way(secs[0] * 0.45)
	world.hold_door(true)
	await _on_the_way(secs[0] * 0.55 - BLINK)
	s.cover(WET if all_of_it else Color.BLACK, 0.0 if _hurry else BLINK)
	await _on_the_way(BLINK)
	t.kill()
	ui.layer.root.modulate.a = 0.0
	_enter(m)
	# What it has to say waits until somebody is there to read it.
	var awake := ui.process_mode
	ui.process_mode = PROCESS_MODE_DISABLED
	world.hold_door(false)
	await _drawn()
	var home: Dictionary = s._to.duplicate()
	if not _hurry:
		s.go(INSIDE)
		s.go(home, secs[1])
	s.cover(Color(0, 0, 0, 1.0 - _bright), BLINK * 2.0)
	await _on_the_way(secs[1])
	if _hurry:
		s.go(home)
	ui.process_mode = awake
	_walking = false
	_close_hands(false)
	create_tween().tween_property(ui.layer.root, "modulate:a", 1.0, 0.12)


## So many seconds, or until somebody presses something.
func _on_the_way(secs: float) -> void:
	var from := Time.get_ticks_msec()
	while not _hurry and Time.get_ticks_msec() - from < secs * 1000.0:
		await get_tree().process_frame


func _input(e: InputEvent) -> void:
	if mode is NightMode and mode.kill and e.is_pressed() and not e.is_echo() and (e is InputEventKey or e is InputEventMouseButton or e is InputEventJoypadButton or e is InputEventScreenTouch):
		mode.seen_it()
		get_viewport().set_input_as_handled()
		return
	if _walking and e.is_pressed() and not e.is_echo() and (e is InputEventKey or e is InputEventMouseButton or e is InputEventJoypadButton or e is InputEventScreenTouch):
		_hurry = true
		get_viewport().set_input_as_handled()


## Something large has been put up: the pictures that took so long are not the ones to begin a movement with.
func _drawn() -> void:
	for i in 3:
		await get_tree().process_frame


## How bright the picture is meant to be, 0 to 1.
func light(k: float) -> void:
	_bright = k
	if not changing:
		_light()


func _light() -> void:
	world.stage.cover(Color(0, 0, 0, 1.0 - _bright), LIGHT)


func _close_hands(yes: bool) -> void:
	changing = yes
	ui.stack.set_process_input(not yes)
	ui.layer.root.mouse_behavior_recursive = Control.MOUSE_BEHAVIOR_DISABLED if yes else Control.MOUSE_BEHAVIOR_INHERITED
	_listen()


## Real seconds, whatever the clock of the shop does.
func wait(secs: float) -> void:
	await get_tree().create_timer(secs, true, false, true).timeout


# ------------------------------------------------------------- every picture

func _process(gap: float) -> void:
	var real := minf(0.1, gap)
	pace.feed(gap)
	if save and mode and mode.name != "title" and not _away:
		minutes += real / 60.0
	mode.tick(real)
	director.tick(real)
	sound.follow(mode.night if mode is NightMode and mode.running() else null, world.air())
	if auto:
		auto.tick(real)
	if _unsaved >= 0.0:
		_unsaved += real
		if _unsaved > 1.2:
			_write()


# ------------------------------------------------------------- what the player does

## The shop hears nothing during a change, and nothing under a sheet. By day the panel is open all the time, and
## what it has no use for goes to the shop.
func _listen() -> void:
	controls.open = not changing and mode != null and (ui.stack.depth() == 0 or (ui.stack.depth() == 1 and ui.is_open("day")))


func _covered(_yes: bool) -> void:
	_listen()
	sound.pause(mode is NightMode and mode.running() and ui.stack.depth() > 0 and not ui.beside())


func _heard(screen: String, what: String, d: Dictionary) -> void:
	if changing:
		return
	match screen + " " + what:
		"settings set":
			if d.what == "ropes":
				_ropes(d.value)
			else:
				settings.change(d.what, d.value)
		"settings keys":
			settings.change_keys()
		"settings notes":
			ui.open("manual", {"save": save})
		"settings leave":
			# A night broken off is not written down: it starts again the next time.
			if _unsaved >= 0.0:
				_write()
			go(TitleMode.new(self))
		"ask yes":
			var f := _then
			_then = Callable()
			if f.is_valid():
				f.call()
	mode.heard(screen, what, d)


## Are you sure? `then` is what a yes does. Red: it cannot be undone. An empty `no`: there is nothing to decide.
func ask(text: String, yes: String, then: Callable, red := false, no := "Never mind") -> void:
	_then = then
	ui.open("ask", {"text": text, "yes": yes, "no": no, "red": red})


func _asked(what: String) -> void:
	if what != "window":
		mode.asked(what)
	elif not settings.no_window:
		settings.change("window", "window" if settings.value("window") != "window" else "full")
		if ui.is_open("settings"):
			ui.screen("settings").refresh({"values": UiSettings.USUAL.merged(settings.values, true)})


func open_settings() -> void:
	if changing or ui.is_open("settings"):
		return
	var without: Array[String] = []
	if switches.quiet:
		without.append_array(["window", "size"])
	if mode is TitleMode:
		without.append("ropes")
	ui.open("settings", {
		"values": UiSettings.USUAL.merged(settings.values, true).merged({"ropes": Lessons.wanted(save)}, true), "where": mode.name, "sizes": settings.sizes(), "without": without,
		"start_over": mode is TitleMode and slot > 0,
	})


## Odete's lesson once more, or no more of it.
func _ropes(yes: bool) -> void:
	if mode is NightMode:
		mode.ropes(yes)
	elif yes:
		Lessons.again(save)
	else:
		Lessons.drop(save)


func open_notes() -> void:
	if changing or ui.is_open("who"):
		return
	if mode is NightMode and mode.running() and ui.stack.depth() == 0:
		mode.read()
	else:
		ui.open("who", {"save": save})


func _settled(what: String) -> void:
	if GameSettings.VOLUMES.has(what):
		sound.volumes(settings.volumes())
	match what:
		"detail":
			world.stage.pixels = GameSettings.LINES[settings.value("detail")]
		"quality":
			var q: Variant = settings.value("quality")
			pace.on = q is String and not switches.quiet
			pace.level = 2 if q is String else q
			world.stage.quality(pace.level)
		"flicker":
			world.calm = not settings.value("flicker")
		"motion":
			world.confetti = 1.0 if settings.value("motion") else 0.4
		"smaller":
			ui.layer.smaller = settings.value("smaller")
		"mop":
			controls.toggles = settings.value("mop") == "toggle"
			controls.mop_on = false
		"need_icons", "hints", "keys":
			ui.hud.refresh({"settings": hud_settings()})


func hud_settings() -> Dictionary:
	return {"need_icons": settings.value("need_icons"), "hints": settings.value("hints"), "keys": settings.value("keys")}


## A save from the browser version, let go of over the window: into the first free place.
func _dropped(files: PackedStringArray) -> void:
	if mode is TitleMode and not changing:
		mode.dropped(files)


# ------------------------------------------------------------- the window

func _notification(what: int) -> void:
	match what:
		NOTIFICATION_APPLICATION_FOCUS_OUT:
			_gone(true)
		NOTIFICATION_APPLICATION_FOCUS_IN:
			_gone(false)
		NOTIFICATION_WM_CLOSE_REQUEST:
			quit()


## Somebody looked away. The night waits for them, and there is nothing to hear.
func _gone(yes: bool) -> void:
	if switches.quiet or not mode or yes == _away:
		return
	_away = yes
	sound.hush(yes)
	if yes:
		if _unsaved >= 0.0:
			_write()
		if mode is NightMode and mode.running() and (ui.stack.depth() == 0 or ui.reading()):
			open_settings()


func quit(code := 0) -> void:
	if _unsaved >= 0.0:
		_write()
	if not closes:
		left += 1
		return
	sound.silence()
	get_tree().quit(code)
