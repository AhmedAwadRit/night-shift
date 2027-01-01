extends Node
# A conversation in the real shop, one picture for each thing that is said.
#
#   python tools/native/gd.py shot res://dev/talk_try.tscn --who oldman --visit first --picks 0,0,0 --out talk.png [--card] [--size 1920x1080]

const Viewer := preload("res://dev/viewer.gd")

var world := World.new()
var screen := SubViewport.new()
var ui := UiLayer.new()
var stack := UiStack.new()


func _init() -> void:
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var of := func(k: String, d: String) -> String: return a[a.find(k) + 1] if a.has(k) else d
	get_window().size = Vector2i(64, 64)
	var wh: PackedStringArray = of.call("--size", "1920x1080").split("x")
	screen.size = Vector2i(int(wh[0]), int(wh[1]))
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	Body.from_disk = false
	screen.add_child(world)
	screen.add_child(ui)
	ui.root.add_child(stack)
	var who: String = of.call("--who", "oldman")
	var save := Shop.new_save(4)
	save.night = maxi(Folk.book().FOLK[who].from, int(of.call("--night", "0")))
	save.taught.append_array(["basics", "late", "empty", "wrong", "note-1"])
	for o: String in Folk.book().FOLK:
		Folk.of(save, o, true).done = o != who
	var m := Folk.of(save, who, true)
	m.visit = of.call("--visit", "first")
	m.visits = int(of.call("--visits", "0"))
	m.flags.append_array(Array((of.call("--flags", "") as String).split(",", false)))
	if a.has("--card"):
		save.taught.append("mail-card")
	world.set_save(save)
	var night := Night.new(save, 95, false, Rules.new())
	world.start_night(night)
	var bot := Bot.new(night, Bot.DECENT, Rng.new(5))
	var g: Guest
	while not g and night.phase != "over":
		world.keep()
		night.update(1.0 / 30.0, bot.step(1.0 / 30.0))
		for e in night.events:
			world.hear(e)
			if e.e == "story":
				g = e.g
		night.events.clear()
		world.update(1.0 / 30.0)
	# The floor in front of them as somebody who takes care of it would have it.
	for x in 14:
		for z in 14:
			night.grime.mop(g.x + 0.6 + x * 0.22 - 1.2, g.z + z * 0.22 - 0.8, 0.5, 1.0)
	night.grime.dry(60.0, 1.0)
	world.stage.go(TalkScreen.pose(g, screen.size))
	world.stage.settle()
	var t := g.tale
	var s := TalkScreen.new()
	stack.push(s, {"talk": t, "head": func() -> Vector2: return world.on_screen(world.bubble_place(g)), "card": a.has("--card")})
	s.beat.connect(func(down: bool) -> void: world.hear({"e": "tap", "g": g, "down": down}))
	var picks := (of.call("--picks", "") as String).split(",", false)
	var ends := [false]
	s.action_pressed.connect(func(_n: String, _d: Dictionary) -> void: ends[0] = true)
	var rows: Array[Image] = []
	while not ends[0] and rows.size() < 9:
		for i in 75:
			world.update(1.0 / 60.0)
			await get_tree().process_frame
		s._printed = 1e6
		s.queue_redraw()
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im := screen.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		rows.append(im)
		if t.choices():
			s._answer(int(picks[0]) if picks else 0)
			if picks:
				picks.remove_at(0)
		else:
			s._on()
	print("talk: ", t.did)
	var out: String = of.call("--out", "talk.png")
	rows[0].save_png(out.get_basename() + "_full.png")
	var small := Vector2i(960, 960 * screen.size.y / screen.size.x)
	var sheet := Image.create(small.x * 3, small.y * ceili(rows.size() / 3.0), false, Image.FORMAT_RGB8)
	for i in rows.size():
		rows[i].resize(small.x, small.y, Image.INTERPOLATE_LANCZOS)
		sheet.blit_rect(rows[i], Rect2i(Vector2i.ZERO, small), Vector2i(i % 3 * small.x, i / 3 * small.y))
	sheet.save_png(out)
	Viewer.leave()
