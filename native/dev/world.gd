extends Node
# The world with a whole night in it. The ported bot plays the rules, the World shows them, and
# pictures are taken at the moments asked for. Nothing on the screen, no sound.
#
#   python tools/native/gd.py shot res://dev/world.tscn --night 6 --seed 3 --bot good --at 95 --out x.png
#
#   --night N      1 to …   the nights before it are played by the bot first, always the same way
#   --seed N       who comes (4, as in docs/native/baseline)
#   --bot NAME     novice, good or expert
#   --at SECONDS   of the shop's time. Say it again for more moments in one run. Besides seconds:
#                  bus2       when bus 2 opens its doors. bus2+6.5 for so much later
#                  incident, serve, ask …  the first time the rules say so, and +SECONDS
#                  full       as soon as there is the most people there will be
#                  dawn       and so on: any event's name
#   --save FILE    a saved shop, the browser version's or this one's
#   --day          between nights, the shop shut. --front looks at it from across the road
#   --view NAME    night (the play camera), close, title, or the people: guest (whoever came last),
#                  clerk, mirror (only what the floor shows, right way up)
#   --look X,Z,V   the camera on this place, V tiles high (4)
#   --give A,B     have these handed back already (moth,reservoir… or all)
#   --only SPECIES --who   everybody who comes is one of these
#   --out FILE     .png or .jpg. {at} becomes the moment, or else a number is added
#   --size WxH     the window (1920x1080)
#   --drawn        save the drawing itself, one pixel to a pixel
#   --strip N      N pictures from each moment on, a tenth of a second apart, side by side
#   --goods X      goods lit this much by themselves (1 as the game has it)
#   --hud          the names and states of everybody written over them
#   --perf         play the whole night in real time and write down how long frames take
#   --cost         at the fullest moment: what each kind of thing costs

const Viewer := preload("res://dev/viewer.gd")
const STEP := 1.0 / 60.0

var world := World.new()
var screen := SubViewport.new()
var opt := {night = 1, seed = 4, bot = "good", save = "", out = "", size = "1920x1080", view = "night", look = "", give = "", only = "", goods = -1.0, strip = 1, day = false, front = false, drawn = false, hud = false, perf = false, cost = false}
var moments: Array[String] = []
var save: Save
var night: Night
var bot: Bot
var at := 0.0
var seen := {}
var left := 0.0
var last: Guest


func _init() -> void:
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)


func _ready() -> void:
	_read(OS.get_cmdline_user_args())
	get_window().size = Vector2i(64, 64)
	var wh: PackedStringArray = opt.size.split("x")
	screen.size = Vector2i(int(wh[0]), int(wh[1]))
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	Body.from_disk = false
	var t0 := Time.get_ticks_msec()
	screen.add_child(world)
	_prepare()
	print("world: the nights before took %d ms" % (Time.get_ticks_msec() - t0))
	t0 = Time.get_ticks_msec()
	world.set_save(save)
	if opt.day:
		world.start_day()
		world.front(opt.front)
	else:
		if opt.only:
			pass
		night = Night.new(save, save.night * 91 + opt.seed)
		if opt.only:
			for b in night.plan:
				for p in b.pax:
					p.species = opt.only
					if not Data.SPECIES[opt.only].wants.has(p.need):
						p.need = Data.SPECIES[opt.only].wants.keys()[0]
		bot = Bot.new(night, {"novice": Bot.NOVICE, "good": Bot.DECENT, "decent": Bot.DECENT, "expert": Bot.EXPERT}[opt.bot], Rng.new(5))
		world.start_night(night)
	world.stage.settle()
	if opt.goods >= 0.0:
		world.update(0.0)
		for n: MultiMeshInstance3D in world.find_children("*", "MultiMeshInstance3D", true, false):
			n.set_instance_shader_parameter("lift", opt.goods)
	print("world: the shop took %d ms" % (Time.get_ticks_msec() - t0))
	var dm := Shop.dims(save)
	world.stage.go(Stage.TITLE if opt.front or opt.view == "title" else Stage.play(dm.w, dm.d))
	if opt.perf or opt.cost:
		await _measure()
	elif opt.day:
		await _picture("day", 0)
	else:
		for i in moments.size():
			if not _run_to(moments[i]):
				print("world: %s never came" % moments[i])
				break
			await _picture(moments[i], i)
	print("world: stand-ins: ", ", ".join(world.Models.stand_ins.keys()))
	if world.Models.missing:
		print("world: nothing at all for: ", ", ".join(world.Models.missing.keys()))
	Viewer.leave()


func _read(a: PackedStringArray) -> void:
	var i := 0
	while i < a.size():
		var k := a[i].trim_prefix("--").replace("-", "_")
		if k == "at":
			i += 1
			moments.append(a[i])
		elif k == "quiet_window":
			pass
		elif opt.has(k) and opt[k] is bool:
			opt[k] = true
		elif opt.has(k) and i + 1 < a.size():
			i += 1
			opt[k] = int(a[i]) if opt[k] is int else float(a[i]) if opt[k] is float else a[i]
		else:
			push_error("world: what is %s?" % a[i])
		i += 1
	if moments.is_empty():
		moments = ["bus0+8"]


## The shop on the evening before this night: every night before it played by the same bot.
func _prepare() -> void:
	if opt.save:
		save = SaveIo.from_browser(FileAccess.get_file_as_string(opt.save))
		return
	var kept := OS.get_temp_dir().path_join("night_shift_evening_%d_%d_%d.json" % [opt.night, opt.seed, FileAccess.get_modified_time("res://sim/night.gd") % 1000000])
	if FileAccess.file_exists(kept):
		save = SaveIo.from_browser(FileAccess.get_file_as_string(kept))
	if not save:
		save = Shop.new_save(opt.seed)
		for w: String in ["basics", "late", "empty", "wrong"]:
			save.taught.append(w)
		while save.night < opt.night:
			Bot.day_shift(save)
			var n := Night.new(save, save.night * 91 + 5)
			var b := Bot.new(n, Bot.DECENT, Rng.new(5))
			while n.phase != "over":
				n.update(1.0 / 30.0, b.step(1.0 / 30.0))
				n.events.clear()
			n.finish()
		if opt.night > 1:
			Bot.day_shift(save)
		var f := FileAccess.open(kept, FileAccess.WRITE)
		if f:
			f.store_string(JSON.stringify(save.to_data()))
	for sp: String in (Data.SPECIES_IDS if opt.give == "all" else opt.give.split(",", false)):
		if sp != "person" and not save.found.has(sp):
			save.found.append(sp)


# ------------------------------------------------------------------ time

## One frame of the game as the game itself would do it.
func _frame(dt: float) -> void:
	left += dt
	while left >= STEP:
		left -= STEP
		world.keep()
		night.update(STEP, bot.step(STEP))
		at += STEP
		for e in night.events:
			world.hear(e)
			if not seen.has(e.e):
				seen[e.e] = at
			if e.e == "bus-stop":
				seen["bus%d" % night.bus.i] = at
			if e.e == "alight":
				last = e.g
		night.events.clear()
	world.mark(night)
	world.update(dt, dt, left / STEP)


## Faster than it happens, but every frame of it: whatever breaks in a night breaks here too.
func _run_to(moment: String) -> bool:
	var name_ := moment.get_slice("+", 0)
	var more := float(moment.get_slice("+", 1)) if "+" in moment else 0.0
	var goal := float(name_) if name_.is_valid_float() else INF
	var full := 0
	if name_ == "full":
		for b in night.plan:
			full = maxi(full, b.pax.size())
	while night.phase != "over":
		if goal == INF:
			if name_ == "full" and night.guests.filter(func(g: Guest) -> bool: return g.state in ["waiting", "browsing"]).size() >= full:
				goal = at + more
			elif seen.has(name_):
				goal = seen[name_] + more
		if at >= goal - 0.0001:
			return true
		_frame(STEP)
	return false


# ------------------------------------------------------------------ pictures

func _picture(moment: String, i: int) -> void:
	var s := world.stage
	if opt.look:
		var to: PackedStringArray = opt.look.split(",")
		s.go({target = Vector3(float(to[0]), 0.35, float(to[1])), view = float(to[2]) if to.size() > 2 else 4.0})
	match opt.view:
		"close":
			s.go({view = 4.4})
		"guest":
			if last:
				s.go({target = Vector3(last.x + 0.3, 0.35, last.z + 0.7), view = 3.7})
		"clerk":
			var c := world.clerk.place
			s.go({target = Vector3(c.x + 0.3, 0.35, c.z + 0.7), view = 3.7})
		"mirror":
			s.only_mirror(true)
	var shots: Array[Image] = []
	for k in maxi(1, opt.strip):
		if k:
			for j in 6:
				if night:
					_frame(STEP)
				else:
					world.update(STEP)
		elif not night:
			for j in 40:
				world.update(STEP)
		for j in 2 if k else 3:
			await RenderingServer.frame_post_draw
		shots.append((s._finish if opt.drawn else screen).get_texture().get_image())
	var im := shots[0]
	if shots.size() > 1:
		var w := im.get_width() / 2
		var h := im.get_height()
		im = Image.create_empty(w * shots.size(), h, false, shots[0].get_format())
		for k in shots.size():
			im.blit_rect(shots[k], Rect2i(w / 2, 0, w, h), Vector2i(w * k, 0))
	var out: String = opt.out if opt.out else "world.png"
	if "{at}" in out:
		out = out.replace("{at}", moment.replace("+", "_"))
	elif moments.size() > 1:
		out = "%s_%d.%s" % [out.get_basename(), i, out.get_extension()]
	im.convert(Image.FORMAT_RGB8)
	if out.ends_with(".jpg"):
		im.save_jpg(out, 0.9)
	else:
		im.save_png(out)
	print("world: %s at %.1f s, %s" % [out.get_file(), at, _who()])


func _who() -> String:
	if not night:
		return "shut"
	var out := PackedStringArray()
	for g in night.guests:
		out.append("%s %s" % [g.species, g.state])
	return "night %d, clock %02d:%02d, bus %d %s, %d on the shelves, %s" % [save.night, int(night.clock / 60) % 24, int(night.clock) % 60, night.bus.i, night.bus.phase, world.tally().goods, ", ".join(out) if out else "nobody"]


func _measure() -> void:
	print("world: not written yet")
