extends Node
# Any machine or repair of the third brief, worked by somebody who knows how, in the real shop, as a sheet of pictures.
#
#   python tools/native/gd.py shot res://dev/bench_try.tscn --what microwave --out x.jpg
#
#   --what A,B    microwave, noodles, slush, waffle, coffee, grill, deli, or fuse, fridge, drain. A row each.
#   --luck N      which order, and which fuse (3)
#   --every S     seconds between two pictures (0.8), --cols N in a row (6)
#   --stand       instead: each of the machines in the shop with its goods, from two sides, nobody working
#   --badly       never stops anything in time

const Viewer := preload("res://dev/viewer.gd")
const MAKES := {"microwave": "meal", "noodles": "noodles", "slush": "slush", "waffle": "waffle", "coffee": "coffee", "grill": "hotdog", "deli": "sandwich"}

var world := World.new()
var screen := SubViewport.new()
var ui := UiLayer.new()
var stack := UiStack.new()
var opt := {what = "microwave", luck = 3, every = 0.8, cols = 6, out = "bench.jpg", stand = false, badly = false}


func _init() -> void:
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var i := 0
	while i < a.size():
		var k := a[i].trim_prefix("--")
		if opt.has(k):
			if opt[k] is bool:
				opt[k] = true
			else:
				i += 1
				opt[k] = int(a[i]) if opt[k] is int else float(a[i]) if opt[k] is float else a[i]
		i += 1
	get_window().size = Vector2i(64, 64)
	screen.size = Vector2i(1280, 720)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	Body.from_disk = false
	screen.add_child(world)
	screen.add_child(ui)
	ui.root.add_child(stack)
	var rows: Array = []
	for w: String in opt.what.split(","):
		rows.append(await _standing(w) if opt.stand else await _work(w))
	var small := Vector2i(640, 360)
	var cols := 0
	for r: Array in rows:
		cols = maxi(cols, mini(r.size(), opt.cols))
	var tall := 0
	for r: Array in rows:
		tall += ceili(r.size() / float(cols))
	var sheet := Image.create(small.x * cols, small.y * tall, false, Image.FORMAT_RGB8)
	var y := 0
	for r: Array in rows:
		for n in r.size():
			var im: Image = r[n]
			im.resize(small.x, small.y, Image.INTERPOLATE_LANCZOS)
			sheet.blit_rect(im, Rect2i(Vector2i.ZERO, small), Vector2i(n % cols * small.x, (y + n / cols) * small.y))
		y += ceili(r.size() / float(cols))
	sheet.save_jpg(opt.out, 0.9) if opt.out.ends_with("jpg") else sheet.save_png(opt.out)
	Viewer.leave()


func _picture() -> Image:
	await RenderingServer.frame_post_draw
	var im := screen.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	return im


func _shop(kind: String, stock := 0) -> Array:
	var save := Shop.new_save(4)
	save.night = 12
	save.fixtures[0] = Placed.new(1, kind if MAKES.has(kind) else "coffee", 0, 0, 0, [SlotState.new(MAKES.get(kind, "coffee"), stock)])
	world.set_save(save)
	var night := Night.new(save, 95, false, Rules.new())
	world.start_night(night)
	return [save, night]


func _standing(kind: String) -> Array:
	var all := _shop(kind, 3)
	world.stock()
	world.clerk.visible = false
	var out := []
	var on: Node3D = world.fixture(1)
	for p: Dictionary in [{yaw = 24.0, pitch = 24.0, view = 2.0}, {yaw = 45.0, pitch = 32.0, view = 3.4}]:
		p.target = on.global_position + Vector3(0.1, 0.75, 0.1)
		world.stage.go(p)
		world.stage.settle()
		for k in 24:
			world.update(1.0 / 60.0)
			await get_tree().process_frame
		out.append(await _picture())
	return out


func _work(kind: String) -> Array:
	var all := _shop(kind)
	var night: Night = all[1]
	world.clerk.visible = false
	var p: Prep
	var on: Node3D
	var title := ""
	if MAKES.has(kind):
		var rng := RandomNumberGenerator.new()
		rng.seed = opt.luck
		p = Handmade.prep(MAKES[kind], {})
		p = Handmade.prep(MAKES[kind], p.get_script().ask(rng))
		on = world.fixture(1)
		title = Handmade.title(MAKES[kind], p.order)
		print(kind, ": ", p.get_script().said(p.order))
	else:
		p = Mend.of(kind, opt.luck)
		title = Mend.title(kind)
		if kind == "fridge":
			for f: Placed in all[0].fixtures:
				if f.kind == "fridge":
					on = world.fixture(f.uid)
		else:
			on = Node3D.new()
			on.position = Vector3(0.1, 0.0, Faults.box_z(night.dm)) if kind == "fuse" else Vector3(night.faults.drain[0], 0.0, night.faults.drain[1])
			world.stage.world.add_child(on)
		var ref: Placed = null
		for f: Placed in all[0].fixtures:
			if f.kind == kind:
				ref = f
		night.faults.now = {"kind": kind, "x": on.position.x, "z": on.position.z, "t": 0.0, "ref": ref}
	var bench := PrepBench.make(p, world.fx)
	on.add_child(bench)
	on.set_meta("bench", true)
	world.stage.go(PrepBench.pose(on, bench))
	world.stage.settle()
	world.stock()
	var s := PrepScreen.new()
	stack.push(s, {"prep": p, "place": func(id: String) -> Vector2: return world.on_screen(bench.place(id)), "title": title, "first": false, "guide": true})
	var ends := {}
	s.action_pressed.connect(func(n: String, d: Dictionary) -> void: ends[n] = d)
	var out := []
	var t := 0.0
	var next_ := 0.5
	var rest := 0.5
	while t < 26.0 and out.size() < 24:
		world.update(1.0 / 60.0)
		await get_tree().process_frame
		t += 1.0 / 60.0
		rest -= 1.0 / 60.0
		if not p.finished:
			if p.held:
				if not opt.badly and p.next() != p.held:
					s._let_go()
					rest = 0.45
			elif rest <= 0.0 and p.next():
				s._look()
				s.at = p.next()
				s._take_hold()
				if not p.held:
					s._let_go()
				rest = 0.5
		if t >= next_:
			next_ += opt.every
			out.append(await _picture())
		if ends and t > next_ - opt.every + 0.3:
			break
	print("   ", ends)
	stack.pop() if stack.has_method("pop") else s.queue_free()
	if is_instance_valid(bench):
		bench.queue_free()
	if on and not MAKES.has(kind) and kind != "fridge":
		on.queue_free()
	return out
