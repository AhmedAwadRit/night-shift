class_name TitleMode
extends GameMode
## The shop from across the road, in the rain, and the board at the stop. The game played last is the one standing
## behind it, with its own floor and sign.

const Roof := preload("res://ui/logo/roof_sign.gd")
const Idle := preload("res://game/modes/title_idle.gd")

## What the rack of cards was opened for.
var _cards_for := "load"
## The name of the game, on the roof. Only the road ever sees it.
var _sign: Roof
var _idle: Idle
## Nobody has ever been in the shop: the way in is shown in full.
var _never := false


func _init(a: App) -> void:
	super(a)
	name = "title"


func enter() -> void:
	var at := 0 if app.switches.apart() else SaveIo.latest()
	_never = not at
	if not at or not app.take_up(at):
		app.begin(0)
	app.ui.clear()
	app.ui.hud.visible = false
	app.director.reset()
	var w := app.world
	w.end_night()
	w.set_save(app.save)
	w.start_day(0.0)
	w.front(true)
	_sign = Roof.new()
	_sign.failed.connect(func(on: bool) -> void: app.sound.play("tube_on" if on else "tube_off", null, {"gain": 0.4}))
	w.stage.world.add_child(_sign)
	app.ui.open("title", _board())
	app.sound.scene("title")
	_idle = Idle.new(app)
	w.stage.world.add_child(_idle)


func leave() -> void:
	_sign.queue_free()
	_idle.queue_free()
	app.world.road().clear()
	app.ui.clear()


func tick(real: float) -> void:
	_sign.calm = app.world.calm
	_idle.tick(real)
	app.world.update(real, real)


func _board() -> Dictionary:
	var taken := 0
	if not app.switches.apart():
		for c in SaveIo.list():
			if c.state != "empty":
				taken += 1
	return {
		"night": app.save.night if app.slot else 0, "money": app.save.money, "saves": taken, "records": app.slot > 0 and not app.save.history.is_empty(),
		"version": ProjectSettings.get_setting("application/config/version", ""),
	}


func heard(screen: String, what: String, d: Dictionary) -> void:
	match screen + " " + what:
		"title continue":
			if app.slot:
				_go_in(DayMode.new(app))
		"title things":
			if app.slot:
				app.ui.open("things", {"save": app.save})
		"things wear":
			if Wardrobe.wear(app.save, d.part, d.id):
				app.keep()
				app.world.set_save(app.save)
			app.ui.screen("things").refresh({"save": app.save})
		"title new":
			if (app.ui.screen("title").data as Dictionary).saves:
				_rack("new")
			else:
				_start(1)
		"title load":
			_rack("load")
		"title records":
			app.ui.open("records", {"save": app.save})
		"title settings":
			app.open_settings()
		"title credits":
			app.ui.open("credits")
		"title quit":
			_quit()
		"saves take":
			_take(d.slot, d.state)
		"saves erase":
			app.ask("This clears the shop you have. It can’t be put back together.", "Tear it up", _erase.bind(int(d.slot)), true)
		"settings start_over":
			SaveIo.erase(app.slot)
			app.go(TitleMode.new(app))


func _rack(why: String) -> void:
	_cards_for = why
	app.ui.open("saves", {"cards": SaveIo.list(), "mode": why, "now": app.slot if why == "load" else 0})


func _take(where: int, state: String) -> void:
	if _cards_for == "new":
		if state == "empty":
			_start(where)
		else:
			app.ask("This clears the shop you have. It can’t be put back together.", "Tear it up", func() -> void:
				SaveIo.erase(where)
				_start(where), true)
	elif app.take_up(where):
		_go_in(DayMode.new(app))
	else:
		Ui.cue("ui_no")
		app.ui.screen("saves").refresh({"cards": SaveIo.list()})


func _erase(where: int) -> void:
	SaveIo.erase(where)
	if where == app.slot:
		# The shop across the road was that one.
		app.go(TitleMode.new(app))
		return
	app.ui.screen("saves").refresh({"cards": SaveIo.list()})
	app.ui.screen("title").refresh(_board())


## The first night of a new game: no day before it, only Odete's note.
func _start(where: int) -> void:
	app.begin(where)
	app.anew = true
	_go_in(NightMode.new(app))


func _go_in(m: GameMode) -> void:
	app.sound.play("start")
	_idle.wait_for(App.WALK[0])
	app.walk_in(m, _never)


func _quit() -> void:
	app.cut(app.quit)


## A game from the browser version, let go of over the window.
func dropped(files: PackedStringArray) -> void:
	for f in files:
		var s := SaveIo.from_browser(FileAccess.get_file_as_string(f))
		if not s:
			app.ask(SaveIo.problem, "Got it", Callable(), false, "")
			return
		for c in SaveIo.list():
			if c.state == "empty":
				if SaveIo.write(c.slot, s):
					app.go(TitleMode.new(app))
				else:
					app.ask(SaveIo.problem, "Got it", Callable(), false, "")
				return
		app.ask("Every card is taken. Tear one up first.", "Got it", Callable(), false, "")
		return
