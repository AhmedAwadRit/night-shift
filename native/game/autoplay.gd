class_name Autoplay
extends RefCounted
## Plays the program the way a person would, through the same screens and modes, and takes a picture when asked:
## for tests and for looking at a night that is a long way off. See Switches for what it can be told.

## Where nights already played by a bot are remembered. The rules do not change, so neither do they.
const KEPT := "user://tests"

var app: App
## Whoever is playing. Null: nobody, it only waits for its moment.
var skill: Bot.Skill

var _t := 0.0
## When whatever the picture waits for happened, or -1.
var _mark := -1.0
var _taken := false
var _next := 0.0
var _done := 0
var _began := 0
var _slowest := 0.0
var _longest := 0.0
var _pictures := 0


func _init(a: App) -> void:
	app = a
	if a.switches.bot:
		skill = Switches.who(a.switches.bot)
	_began = Time.get_ticks_msec()
	a.came.connect(saw)
	if a.switches.odd:
		print("no such switch: ", " ".join(a.switches.odd))


## Whether there is anything for it to do.
static func wanted(s: Switches) -> bool:
	return s.bot != "" or s.shot != "" or s.nights > 0 or s.check


## Everything up to this night, played by a bot without a picture.
static func catch_up(s: Save, to: int, who: String, stocked: bool) -> Save:
	var key := "%s/%s_%d_%s_%s.json" % [KEPT, who, to, "night" if stocked else "day", FileAccess.get_md5("res://sim/night.gd").left(8)]
	var was: Variant = JSON.parse_string(FileAccess.get_file_as_string(key)) if FileAccess.file_exists(key) else null
	if was is Dictionary:
		return Save.from_data(SaveIo._filled_in(was))
	var rng := Rng.new(11)
	while s.night < to:
		Bot.day_shift(s)
		var n := Night.new(s, s.night * 91 + 5)
		var b := Bot.new(n, Switches.who(who), rng)
		for i in 60 * 900:
			if n.phase == "over":
				break
			n.update(1.0 / 30.0, b.step(1.0 / 30.0))
			n.events.clear()
		n.finish()
	if stocked:
		Bot.day_shift(s)
	for id: String in ["basics", "late", "empty", "wrong"]:
		if not s.taught.has(id):
			s.taught.append(id)
	DirAccess.make_dir_recursive_absolute(KEPT)
	var f := FileAccess.open(key, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(s.to_data(), "", false, true))
	return s


# ------------------------------------------------------------- waiting for the moment

## A mode, a scene, or an event of the rules has come.
func saw(what: String) -> void:
	if what == "receipt":
		_count()
	if _mark < 0.0 and what == app.switches.until:
		_mark = _t


func saw_event(e: Dictionary) -> void:
	saw(e.e)
	if e.has("species"):
		saw("%s:%s" % [e.e, e.species])


## How many seconds of this night may go by unseen, because the picture is of later.
func ahead(n: NightMode) -> float:
	var s := app.switches
	if not s.shot or _taken:
		return 0.0
	if s.until:
		return INF if _mark < 0.0 else 0.0
	return maxf(0.0, s.after - 2.5 - n.night.t)


func tick(real: float) -> void:
	_t += real
	_pictures += 1
	_longest = maxf(_longest, app.get_process_delta_time())
	var s := app.switches
	if s.check and not s.shot and not s.bot and _t > 1.0:
		print("Night Shift %s on %s" % [ProjectSettings.get_setting("application/config/version"), RenderingServer.get_video_adapter_name()])
		app.quit()
		s.check = false
		return
	if s.shot and not _taken and (not app.changing or s.strip > 1) and _due():
		_taken = true
		_take()
		return
	if skill and not _taken:
		_play(real)


func _due() -> bool:
	var s := app.switches
	if s.until:
		return _mark >= 0.0 and _t - _mark >= maxf(0.0, s.after)
	var n: NightMode = app.mode if app.mode is NightMode and app.mode.running() else null
	return (n.night.t if n else _t) >= s.after


## Several in a row are written down only when the last one is taken: that takes longer than there is between two.
func _take() -> void:
	var to := app.switches.shot
	DirAccess.make_dir_recursive_absolute(to.get_base_dir())
	await app.get_tree().process_frame
	await RenderingServer.frame_post_draw
	var im := app.get_viewport().get_texture().get_image()
	if app.switches.strip > 1:
		var all: Array[Image] = [im]
		for i in app.switches.strip - 1:
			await app.wait(app.switches.strip_gap)
			await RenderingServer.frame_post_draw
			all.append(app.get_viewport().get_texture().get_image())
		for i in all.size():
			all[i].save_png("%s_%02d.png" % [to.get_basename(), i])
	var bad := im.save_jpg(to, 0.93) if to.get_extension().to_lower() == "jpg" else im.save_png(to)
	print("%s  %dx%d  %s%s, %d pictures in %.0f s, the longest %d ms%s" % [
		to, im.get_width(), im.get_height(), app.mode.name,
		" %d at %s, %.0f s in" % [app.save.night, Ui.clock(app.mode.night.clock), app.mode.night.t] if app.mode is NightMode else "",
		_pictures, (Time.get_ticks_msec() - _began) / 1000.0, _longest * 1000.0, "" if bad == OK else ", BUT IT COULD NOT BE WRITTEN",
	])
	app.quit(0 if bad == OK else 1)


# ------------------------------------------------------------- playing

func _count() -> void:
	_done += 1
	var n: NightMode = app.mode
	var h: Dictionary = app.save.history[-1]
	print("night %d: %d of %d served, %d bonuses, %s in the till, %d back, %.0f s long, %.0f s after the start, slowest picture %d ms" % [
		h.night, h.served, h.total, h.goals, Ui.euro2(app.save.money), app.save.found.size(), n.night.t, (Time.get_ticks_msec() - _began) / 1000.0, _longest * 1000.0])
	_longest = 0.0
	if app.switches.nights and _done >= app.switches.nights:
		_taken = true
		print("ended: %s  said once: %s" % [app.save.ended if app.save.ended else "not yet", ", ".join(app.save.taught)])
		app.quit.call_deferred()


func _play(real: float) -> void:
	if app.changing:
		return
	if app.mode is NightMode and app.mode.running() and app.mode.night.phase == "last" and app.mode.bot:
		# The bots were never asked about the last bus.
		if app.mode.night.bus.phase == "open":
			app.mode.bot = null
			var to := {"kind": "board", "x": Night.BUS.off} if app.switches.ending == "left" else {"kind": "stay"}
			app.mode.night.walk_to(0.0, 0.0, to)
	_next -= real * maxf(1.0, app.switches.fast)
	if _next > 0.0:
		return
	_next = 0.8
	var ui := app.ui
	var top := ui.stack.top()
	if not top:
		return
	if top is UiKeepsake and top.badge():
		top._wheels.value = "BO"
		top._take()
	elif top is UiDay:
		Bot.day_shift(app.save)
		app.mode._done("")
		top.act("open_up")
	elif top is UiNote or top is UiReceipt or top is UiLines or top is UiKeepsake or top is UiTitle or top is UiCards or top is UiUnlocked or top is UiHouse or top == ui.screen("doomed"):
		ui.stack.key("act")
	else:
		ui.stack.key("back")
