extends Node
# Something being made by hand, in the real shop, as pictures one under the other.
#
#   python tools/native/gd.py shot res://dev/prep_try.tscn --out prep.png [--large] [--milk] [--sugar 2] [--extra can] [--upgraded] [--tea]
#   ... --hotdog [--dark] [--mustard] [--ketchup] [--onions]
#   ... --sandwich [--brown] [--in cheese,pickle] [--nocrusts]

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
	screen.size = Vector2i(1920, 1080)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	Body.from_disk = false
	screen.add_child(world)
	screen.add_child(ui)
	ui.root.add_child(stack)
	var save := Shop.new_save(4)
	var kind := "grill" if a.has("--hotdog") else "deli" if a.has("--sandwich") else "coffee"
	if kind == "grill":
		save.fixtures[0] = Placed.new(1, "grill", 0, 0, 0, [SlotState.new("hotdog", 3)])
	if kind == "deli":
		save.fixtures[0] = Placed.new(1, "deli", 0, 0, 0, [SlotState.new("sandwich", 3)])
	world.set_save(save)
	var night := Night.new(save, 95)
	world.start_night(night)
	var on: Node3D
	for o in save.fixtures:
		if o.kind == kind:
			on = world.fixture(o.uid)
			night.slots.filter(func(s: SlotRef) -> bool: return s.uid == o.uid)[0].state.qty = 0
	var order := {"cup": "large" if a.has("--large") else "small", "milk": a.has("--milk"), "sugar": int(of.call("--sugar", "0")), "extra": of.call("--extra", "")}
	if a.has("--tea"):
		order.drink = "tea"
	if kind == "grill":
		order = {"how": "dark" if a.has("--dark") else "golden", "mustard": a.has("--mustard"), "ketchup": a.has("--ketchup"), "onions": a.has("--onions")}
	if kind == "deli":
		order = {"bread": "brown" if a.has("--brown") else "white", "in": Array(of.call("--in", "cheese,pickle,salad").split(",")), "crusts": not a.has("--nocrusts")}
	var what: String = {"grill": "hotdog", "deli": "sandwich"}.get(kind, "coffee")
	var prep := Handmade.prep(what, order, a.has("--upgraded"))
	var bench := PrepBench.make(prep, world.fx)
	on.add_child(bench)
	world.clerk.visible = false
	world.stage.go(PrepBench.pose(on, bench))
	world.stage.settle()
	world.stock()
	var s := PrepScreen.new()
	stack.push(s, {"prep": prep, "place": func(id: String) -> Vector2: return world.on_screen(bench.place(id)), "title": Handmade.title(what, order), "first": true})
	var ends := {}
	s.action_pressed.connect(func(n: String, d: Dictionary) -> void: ends[n] = d)
	var rows: Array[Image] = []
	var shots := 0
	for i in 900:
		world.update(1.0 / 60.0)
		await get_tree().process_frame
		if i < 30:
			continue
		if i % 26 == 0 and not prep.held and not ends and prep.next():
			s._look()
			s.at = prep.next()
			s._take_hold()
			if not prep.held:
				s._let_go()
		if prep.held and (prep.made[prep.held] > 1.0 if kind == "grill" else prep.level() > (0.6 if prep.held != "milk" and order.milk else 0.86)):
			s._let_go()
		if (i % 26 == 14 or (prep.held and i % 26 == 6)) and rows.size() < 12:
			await RenderingServer.frame_post_draw
			var im := screen.get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			rows.append(im)
		if ends:
			break
	print("prep: ", ends)
	var out: String = of.call("--out", "prep.png")
	var cols := 3
	var small := Vector2i(960, 540)
	var sheet := Image.create(small.x * cols, small.y * ceili(rows.size() / float(cols)), false, Image.FORMAT_RGB8)
	for i in rows.size():
		if i == 3:
			rows[i].save_png(out.get_basename() + "_full.png")
		rows[i].resize(small.x, small.y, Image.INTERPOLATE_LANCZOS)
		sheet.blit_rect(rows[i], Rect2i(Vector2i.ZERO, small), Vector2i(i % cols * small.x, i / cols * small.y))
	sheet.save_png(out)
	Viewer.leave()
