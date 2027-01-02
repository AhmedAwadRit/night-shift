extends Node
# The world with a whole night in it. The ported bot plays the rules, the World shows them, and
# pictures are taken at the moments asked for. Nothing on the screen, no sound.
#
#   python tools/native/gd.py shot res://dev/world.tscn --night 6 --seed 3 --bot good --at 95 --out x.png
#
#   --night N      1 to …   the nights before it are played by the bot first, always the same way
#   --seed N       who comes (4, as in docs/native/baseline)
#   --bot NAME     novice, good, expert, or none: nobody touches anything
#   --at SECONDS   of the shop's time. Say it again for more moments in one run. Besides seconds:
#                  bus2       when bus 2 opens its doors. bus2+6.5 for so much later
#                  incident, serve, ask …  the first time the rules say so, and +SECONDS
#                  serve#3    the third time
#                  full       as soon as there is the most people there will be
#                  dawn       and so on: any event's name
#   --save FILE    a saved shop, the browser version's or this one's
#   --day          between nights, the shop shut. --front looks at it from across the road
#   --give A,B     have these handed back already (moth,reservoir… or all)
#   --only A,B     a night for each of these, in which everybody who comes is one of them
#   --wrong        whoever is first at the counter gets something that is very bad for them
#   --out FILE     .png or .jpg. {at} becomes the moment, or else a number is added
#
#   --fittings     one of every kind in the biggest shop, full; and again, each turned by a quarter
#   --walls        the other wall styles, one in each size of shop, from inside and from the road
#   --keepsakes    the clerk out on a clean floor in nothing, in each thing handed back, in all but
#                  the badge and in everything. With --turn 90 seen from another side
#
# WHERE THE CAMERA IS
#   --view NAME    night (the play camera), close, title, guest (whoever something happened to last),
#                  clerk, mirror (only what the floor shows, right way up)
#   --look X,Z,V   on this place, V tiles high (4)
#   --size WxH     the window (1920x1080)
#   --drawn        save the drawing itself, one pixel to a pixel
#   --strip N      N pictures from each moment on, side by side, a row to a moment, all in one file
#   --every S      seconds from one to the next (0.1)
#   --crop WxH     only so much of each, round the guest, or the clerk with --on clerk
#
# WHAT IT COSTS
#   --perf         ten people in the biggest shop, then nobody: what the world's own work and a picture cost
#   --goods X      goods lit this much by themselves (1 as the game has it)

const Viewer := preload("res://dev/viewer.gd")
const STEP := 1.0 / 60.0
const BAD := {"moth": "bulb", "reservoir": "salt", "beetroot": "pickles", "pigeons": "sandwich", "frost": "coffee", "statue": "glue", "fossil": "hotdog", "signal": "foil", "person": "salt"}

var world := World.new()
var screen := SubViewport.new()
var opt := {
	night = 1, seed = 4, bot = "good", save = "", out = "world.png", size = "1920x1080", view = "night", look = "", give = "", only = "", on = "guest", crop = "",
	goods = -1.0, every = 0.1, strip = 1, turn = 0.0, day = false, front = false, drawn = false, wrong = false, keepsakes = false, fittings = false, walls = false, perf = false,
}
var moments: Array[String] = []
var save: Save
var night: Night
var bot: Bot
var at := 0.0
## Every event's times, by name.
var seen := {}
var left := 0.0
var last: Guest
var rows: Array[Image] = []


func _init() -> void:
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)


func _ready() -> void:
	_read(OS.get_cmdline_user_args())
	get_window().size = Vector2i(64, 64)
	screen.size = _wh(opt.size)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	Body.from_disk = false
	var t0 := Time.get_ticks_msec()
	screen.add_child(world)
	_prepare()
	print("world: the nights before took %d ms" % (Time.get_ticks_msec() - t0))
	t0 = Time.get_ticks_msec()
	world.set_save(save)
	print("world: the shop took %d ms" % (Time.get_ticks_msec() - t0))
	if opt.day:
		world.start_day()
		world.front(opt.front or opt.view == "title")
		_camera()
		world.stage.settle()
		for j in 40:
			world.update(STEP)
		await _row("day")
	elif opt.perf:
		await _measure()
	elif opt.keepsakes:
		await _keepsakes()
	elif opt.walls:
		var kinds := ["metro", "azulejo", "panel"]
		for i in 6:
			save.style.wall = kinds[i / 2]
			save.up["room"] = i / 2
			opt.front = i % 2 == 1
			world.set_save(save)
			world.start_day()
			world.front(opt.front or opt.view == "title")
			_camera()
			world.stage.settle()
			for j in 60:
				world.update(STEP)
			for j in 3:
				await RenderingServer.frame_post_draw
			var im := screen.get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			_save(im, "%s_%d.%s" % [opt.out.get_basename(), i, opt.out.get_extension()])
	elif opt.fittings:
		for turned in 2:
			save = everything(turned)
			world.set_save(save)
			world.start_day()
			_camera()
			# And one more in the hand: where it may stand, and where it may not.
			var g := world.ghost("jukebox")
			world.put(g, "jukebox", 5, 7 + turned * 2, turned)
			world.plan(save, "jukebox", 5, 7 + turned * 2, turned, turned == 0)
			world.stage.settle()
			for j in 60:
				world.update(STEP)
			for j in 3:
				await RenderingServer.frame_post_draw
			var im := screen.get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			_save(im, "%s_%d.%s" % [opt.out.get_basename(), turned, opt.out.get_extension()])
	else:
		for who: String in (opt.only.split(",") if opt.only else PackedStringArray([""])):
			_open(who)
			for m in moments:
				if not _run_to(m):
					print("world: %s %s never came" % [who, m])
					break
				await _row(m)
	if rows.size() > 0:
		_save(_stack(rows), opt.out)
	print("world: stand-ins: ", ", ".join(world.Models.stand_ins.keys()))
	if world.Models.missing:
		print("world: nothing at all for: ", ", ".join(world.Models.missing.keys()))
	Viewer.leave()


static func _wh(s: String) -> Vector2i:
	var p := s.split("x")
	return Vector2i(int(p[0]), int(p[p.size() - 1]))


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


## The shop on the evening before this night: every night before it played by the same bot. Kept
## for the next time, until the rules change.
func _prepare() -> void:
	if opt.save:
		save = SaveIo.from_browser(FileAccess.get_file_as_string(opt.save))
	else:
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


## Open for the night. `who`: everybody on the buses is one of these.
func _open(who: String) -> void:
	night = Night.new(save, save.night * 91 + opt.seed)
	if who:
		var wants: Dictionary = Data.SPECIES[who].wants
		for b in night.plan:
			for p in b.pax:
				p.species = who
				if not wants.has(p.need):
					p.need = wants.keys()[0]
	bot = Bot.new(night, {"novice": Bot.NOVICE, "good": Bot.DECENT, "decent": Bot.DECENT, "expert": Bot.EXPERT}.get(opt.bot, Bot.NOVICE), Rng.new(5))
	at = 0.0
	left = 0.0
	seen.clear()
	last = null
	world.start_night(night)
	_camera()
	world.stage.settle()
	if opt.goods >= 0.0:
		world.update(0.0)
		for n: MultiMeshInstance3D in world.find_children("*", "MultiMeshInstance3D", true, false):
			n.set_instance_shader_parameter("lift", opt.goods)


# ------------------------------------------------------------------ time

## One frame of the game as the game itself would do it.
func _frame(dt: float) -> void:
	left += dt
	while left >= STEP:
		left -= STEP
		world.keep()
		night.update(STEP, NightInput.new() if opt.bot == "none" else bot.step(STEP))
		at += STEP
		if opt.wrong and not seen.has("incident"):
			for g in night.guests:
				if g.state == "waiting" and g.t > 0.6:
					night._harm(g, BAD[g.species], true)
					break
		for e in night.events:
			world.hear(e)
			seen.get_or_add(e.e, []).append(at)
			if e.e == "bus-stop":
				seen["bus%d" % night.bus.i] = [at]
			if e.has("g") and not (opt.wrong and last and last.act):
				last = e.g
		night.events.clear()
	world.mark(night)
	world.update(dt, dt, left / STEP)


## Faster than it happens, but every frame of it: whatever breaks in a night breaks here too.
func _run_to(moment: String) -> bool:
	var name_ := moment.get_slice("+", 0)
	var more := float(moment.get_slice("+", 1)) if "+" in moment else 0.0
	var goal := float(name_) if name_.is_valid_float() else INF
	var which := int(name_.get_slice("#", 1)) - 1 if "#" in name_ else 0
	name_ = name_.get_slice("#", 0)
	var full := 0
	if name_ == "full":
		for b in night.plan:
			full = maxi(full, b.pax.size())
	while night.phase != "over":
		if goal == INF:
			if name_ == "full" and night.guests.filter(func(g: Guest) -> bool: return g.state in ["waiting", "browsing"]).size() >= full:
				goal = at + more
			elif seen.has(name_) and seen[name_].size() > which:
				goal = seen[name_][which] + more
		if at >= goal - 0.0001:
			return true
		_frame(STEP)
	return false


# ------------------------------------------------------------------ pictures

func _camera() -> void:
	var dm := Shop.dims(save)
	var s := world.stage
	s.only_mirror(opt.view == "mirror")
	if opt.look:
		var to: PackedStringArray = opt.look.split(",")
		s.go({target = Vector3(float(to[0]), 0.35, float(to[1])), view = float(to[2]) if to.size() > 2 else 4.0})
	elif opt.front or opt.view == "title":
		s.go(Stage.TITLE)
	elif opt.view == "close":
		s.go({view = 4.4})
	elif opt.view in ["guest", "clerk"] and night:
		var p := _subject()
		s.go({target = Vector3(p.x + 0.3, 0.35, p.z + 0.7), view = 3.7})
	else:
		s.go(Stage.play(dm.w, dm.d))


func _subject() -> Vector3:
	if opt.on == "clerk" or opt.view == "clerk" or not last:
		return world.clerk.place if world.clerk else Vector3(4, 0, 4)
	var v := world.guest(last)
	return v.place if v else Vector3(last.x, 0, last.z)


## As many pictures as asked for from now on. One of a kind is written at once, strips are kept.
func _row(moment: String) -> void:
	if opt.view in ["guest", "clerk"]:
		_camera()
	var shots: Array[Image] = []
	for k in maxi(1, opt.strip):
		if k:
			for j in roundi(opt.every / STEP):
				if night:
					_frame(STEP)
				else:
					world.update(STEP)
		for j in 2 if k else 3:
			await RenderingServer.frame_post_draw
		var im := (world.stage._finish if opt.drawn else screen).get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		if opt.crop:
			var wh := _wh(opt.crop)
			var c := world.on_screen(_subject() + Vector3(0, 0.55, 0)) * (float(im.get_width()) / screen.size.x)
			im = im.get_region(Rect2i(clampi(int(c.x) - wh.x / 2, 0, im.get_width() - wh.x), clampi(int(c.y) - wh.y / 2, 0, im.get_height() - wh.y), wh.x, wh.y))
		shots.append(im)
	print("world: %s at %.1f s, %s" % [moment, at, _who()])
	if shots.size() > 1 or opt.only.contains(","):
		var row := Image.create_empty(shots[0].get_width() * shots.size(), shots[0].get_height(), false, Image.FORMAT_RGB8)
		for k in shots.size():
			row.blit_rect(shots[k], Rect2i(Vector2i(), shots[k].get_size()), Vector2i(shots[k].get_width() * k, 0))
		rows.append(row)
		return
	var out: String = opt.out
	if "{at}" in out:
		out = out.replace("{at}", moment.replace("+", "_"))
	elif moments.size() > 1:
		out = "%s_%d.%s" % [out.get_basename(), moments.find(moment), out.get_extension()]
	_save(shots[0], out)


static func _stack(list: Array[Image]) -> Image:
	var h := 0
	for im in list:
		h += im.get_height()
	var out := Image.create_empty(list[0].get_width(), h, false, Image.FORMAT_RGB8)
	var y := 0
	for im in list:
		out.blit_rect(im, Rect2i(Vector2i(), im.get_size()), Vector2i(0, y))
		y += im.get_height()
	return out


static func _save(im: Image, out: String) -> void:
	if out.ends_with(".jpg"):
		im.save_jpg(out, 0.9)
	else:
		im.save_png(out)


## A shop with one of every kind of fitting in it, full of different goods.
static func everything(turned: int) -> Save:
	var out := Shop.new_save(4)
	out.up["room"] = 2
	out.fixtures.clear()
	var x := 3
	var z := 1
	var deep := 0
	var uid := 10
	var goods := Data.PRODUCT_IDS.duplicate()
	# And what is made by hand, which is on no such list.
	for id: String in Data.PRODUCTS:
		if not goods.has(id):
			goods.append(id)
	var kinds: Array = Data.FIXTURES.keys()
	kinds.sort_custom(func(a: String, b: String) -> bool: return Data.FIXTURES[a].height > Data.FIXTURES[b].height)
	for kind: String in kinds:
		var f := Shop.footprint(kind, turned)
		if x + f.w > 11:
			x = 3
			z += deep
			deep = 0
		var slots: Array[SlotState] = []
		for i in Data.FIXTURES[kind].slots:
			var st := SlotState.new()
			for id: String in goods:
				if Shop.keeps_in(kind, id):
					st.product = id
					goods.erase(id)
					goods.append(id)
					break
			if kind == "deli":
				st.product = "sandwich"
			st.qty = 8
			slots.append(st)
		out.fixtures.append(Placed.new(uid, kind, x, z, turned, slots))
		uid += 1
		x += f.w
		deep = maxi(deep, f.d + 1)
	return out


func _keepsakes() -> void:
	_open("")
	opt.bot = "none"
	opt.on = "clerk"
	var c := night.clerk
	c.x = 5.0
	c.z = 5.2
	c.heading = deg_to_rad(28.0 + opt.turn)
	for p in save.fixtures.duplicate():
		if absf(p.x - 5.0) < 3.0 and absf(p.z - 5.5) < 3.0:
			save.fixtures.erase(p)
	world.set_save(save)
	night.grime.splash(5.0, 6.0, 3.0, -1.0, 1.0, Rng.new(2))
	world.stage.go({target = Vector3(5.2, 0.1, 5.9), view = 3.6})
	var sets := [[]]
	for sp: String in Data.SPECIES_IDS:
		if sp != "person":
			sets.append([sp])
	sets.append(["moth", "reservoir", "beetroot", "pigeons", "frost", "statue", "fossil"])
	sets.append(sets[-1] + ["signal"])
	var row: Array[Image] = []
	for set_: Array in sets:
		save.found.assign(set_)
		world.redress()
		world.clerk.truth.mood("neutral")
		for j in 70:
			_frame(STEP)
		for j in 3:
			await RenderingServer.frame_post_draw
		var im := screen.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		var at_ := world.on_screen(Vector3(5.0, 0.0, 5.2))
		row.append(im.get_region(Rect2i(int(at_.x) - 160, int(at_.y) - 60, 320, 480)))
	var out := Image.create_empty(320 * 6, 480 * 2, false, Image.FORMAT_RGB8)
	for i in row.size():
		out.blit_rect(row[i], Rect2i(0, 0, 320, 480), Vector2i(320 * (i % 6), 480 * (i / 6)))
	_save(out, opt.out)


func _who() -> String:
	if not night:
		return "shut"
	var out := PackedStringArray()
	for g in night.guests:
		out.append("%s %s" % [g.species, g.state])
	return "night %d, clock %02d:%02d, bus %d %s, %d on the shelves, %s" % [save.night, int(night.clock / 60) % 24, int(night.clock) % 60, night.bus.i, night.bus.phase, world.tally().goods, ", ".join(out) if out else "nobody"]


func _measure() -> void:
	save = everything(0)
	save.night = 9
	world.set_save(save)
	var n := Night.new(save, 5)
	for b in n.plan:
		b.pax.clear()
	world.start_night(n)
	var kinds: Array = Data.SPECIES_IDS + ["moth", "person"]
	for i in 10:
		var g := Guest.new()
		g.id = 100 + i
		g.species = kinds[i % kinds.size()]
		g.seed = i * 31
		g.state = "leaving"
		g.need = Data.SPECIES[g.species].wants.keys()[0]
		n.guests.append(g)
	_camera()
	world.stage.settle()
	var views := get_tree().root.find_children("*", "SubViewport", true, false)
	for v: SubViewport in views:
		RenderingServer.viewport_set_measure_render_time(v.get_viewport_rid(), true)
	for round_ in ["ten people", "nobody"]:
		var own: Array[float] = []
		var gap: Array[float] = []
		var card: Array[float] = []
		var cpu: Array[float] = []
		var parts := {"people": 0.0, "clerk": 0.0, "fittings": 0.0, "effects": 0.0}
		if round_ == "nobody":
			n.guests.clear()
		var was := Time.get_ticks_usec()
		for f in 300:
			world.keep()
			# Everybody walks round and round.
			for i in n.guests.size():
				var a := f * 0.02 + i * TAU / 10.0
				var g := n.guests[i]
				g.x = 5.5 + cos(a) * 3.0
				g.z = 5.0 + sin(a) * 3.0
				g.heading = -a
				g.speed = 1.2
				g.dist += STEP * 1.2
				g.t += STEP
			var t := Time.get_ticks_usec()
			world.update(STEP)
			own.append((Time.get_ticks_usec() - t) / 1000.0)
			await get_tree().process_frame
			gap.append((Time.get_ticks_usec() - was) / 1000.0)
			was = Time.get_ticks_usec()
			var c := 0.0
			var p := 0.0
			for v: SubViewport in views:
				c += RenderingServer.viewport_get_measured_render_time_gpu(v.get_viewport_rid())
				p += RenderingServer.viewport_get_measured_render_time_cpu(v.get_viewport_rid())
			card.append(c)
			cpu.append(p)
			if f >= 200:
				# What its parts take, asked for once more without any time going by.
				t = Time.get_ticks_usec()
				world._guests(0.0, 1.0)
				parts.people += Time.get_ticks_usec() - t
				t = Time.get_ticks_usec()
				world.clerk.tick(n.clerk, 0.0, 1.0)
				parts.clerk += Time.get_ticks_usec() - t
				t = Time.get_ticks_usec()
				world._fittings.tick(world._t, 0.0, 1.0)
				parts.fittings += Time.get_ticks_usec() - t
				t = Time.get_ticks_usec()
				world.fx.tick(0.0)
				parts.effects += Time.get_ticks_usec() - t
		print("%s: from picture to picture %s; world.update %s; drawing, processor %s, card %s ms (middle / slowest of twenty)" % [round_, _mid(gap), _mid(own), _mid(cpu), _mid(card)])
		print("   of the update, about: ", ", ".join(parts.keys().map(func(k: String) -> String: return "%s %.2f" % [k, parts[k] / 100000.0])))


static func _mid(of: Array[float]) -> String:
	var a := of.slice(60)
	a.sort()
	return "%.1f / %.1f" % [a[a.size() / 2], a[int(a.size() * 0.95)]]

