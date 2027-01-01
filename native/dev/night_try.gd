extends "res://dev/world.gd"
# What the third brief put into a night, one picture of each on a sheet. Nothing on the screen, no sound.
#
#   python tools/native/gd.py shot res://dev/night_try.tscn --night 7 --what lamps,phone,fuse,glass --out x.jpg
#
#   --what A,B,…   mop, lamps, phone, fuse, drain, fridge, glass, money, laid, lodger, or a kind of customer
#                  back@0.2 and fetch@0.2: a basket in and out through the curtain, so many seconds later
#   --near V       that close, in tiles high, to where it happens (0: the play camera)
#   --cols N       pictures in a row (2). --half: each half as big

var more := {what = "lamps,phone,fuse,glass,money,laid", near = 4.2, cols = 2, half = false, at = 0.15}


func _read(a: PackedStringArray) -> void:
	var rest := PackedStringArray()
	var i := 0
	while i < a.size():
		var k := a[i].trim_prefix("--")
		if k == "half":
			more.half = true
		elif more.has(k):
			i += 1
			more[k] = type_convert(a[i], typeof(more[k]))
		else:
			rest.append(a[i])
		i += 1
	opt.night = 7
	super._read(rest)


func _ready() -> void:
	_read(OS.get_cmdline_user_args())
	get_window().size = Vector2i(64, 64)
	screen.size = _wh(opt.size)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	screen.add_child(world)
	_prepare()
	if more.what.contains("mop"):
		save.taught.erase("mop")
	world.set_save(save)
	var sheet: Array[Image] = []
	for w: String in more.what.split(","):
		more.at = float(w.get_slice("@", 1)) if w.contains("@") else 0.15
		sheet.append(await _one(w.get_slice("@", 0)))
	var cols := mini(more.cols, sheet.size())
	var s := sheet[0].get_size()
	var out := Image.create_empty(s.x * cols, s.y * ceili(float(sheet.size()) / cols), false, Image.FORMAT_RGB8)
	for i in sheet.size():
		out.blit_rect(sheet[i], Rect2i(Vector2i(), s), Vector2i(s.x * (i % cols), s.y * (i / cols)))
	_save(out, opt.out)
	Viewer.leave()


func _pass(secs: float, with := Callable()) -> void:
	for i in roundi(secs / STEP):
		world.keep()
		night.update(STEP, NightInput.new())
		for e in night.events:
			world.hear(e)
		night.events.clear()
		if with:
			with.call()
		world.update(STEP, STEP, 1.0)
		world.stage._process(STEP)


func _stand_here(species: String, state := "waiting") -> Guest:
	var g := Guest.new()
	g.id = 900
	g.species = species
	g.seed = 3
	g.state = state
	g.spot = 1
	g.need = Data.SPECIES[species].wants.keys()[0]
	g.x = 2.35
	g.z = Shop.spot_z(1, night.dm)
	g.heading = -PI / 2.0
	g.patience = 99.0
	night.guests = [g]
	return g


func _one(what: String) -> Image:
	save.again = 3
	night = Night.new(save, save.night * 91 + opt.seed, false, Rules.new())
	world.start_night(night)
	if what != "mop":
		night.clock_in()
	night.clerk.x = 0.55
	night.clerk.z = 3.0
	var at_ := Vector3(1.5, 0.9, 3.5)
	match what:
		"mop":
			night.mop_at = PackedFloat64Array([2.3, 0.36])
			world.start_night(night)
			at_ = Vector3(2.3, 0.7, 0.4)
			_pass(0.3)
		"lamps":
			at_ = Vector3(1.2, 1.5, 3.2)
			for why: String in ["harm", "wrong"]:
				night.danger.slip(why)
			_pass(1.6)
		"candle":
			at_ = Vector3(1.06, 1.05, 2.3)
			night.danger.slip("wrong")
			_pass(0.5)
		"phone":
			night.house.ringing = 2
			at_ = Vector3(1.5, 1.0, night.dm.counter + 0.5)
			world.hear({"e": "phone", "n": 2})
			_pass(0.4)
		"fuse", "drain", "fridge":
			night.faults._break(what)
			if night.faults.now:
				at_ = Vector3(night.faults.now.x + (0.5 if what == "fuse" else 0.0), 1.2 if what == "fuse" else 0.4, night.faults.now.z)
			_pass(2.2)
		"glass":
			at_ = Vector3(6.0, 1.2, 0.6)
			night.house.tapping = 8.0
			world.hear({"e": "glass", "on": true})
			_pass(2.3)
		"money":
			var g := _stand_here("person", "paying")
			g.bill = {"price": 4.5, "given": 14.5, "pieces": [10.0, 2.0, 2.0, 0.5], "due": 10.0}
			at_ = Vector3(1.7, 1.0, g.z)
			_pass(0.6)
		"laid":
			var g := _stand_here("statue")
			g.laid = "batteries"
			at_ = Vector3(1.7, 1.0, g.z)
			_pass(0.3)
		"arm", "basket":
			save.up.basket = 1
			for id: String in ["water", "crisps", "newspaper"]:
				night.clerk.hands.append(id)
			at_ = Vector3(1.2, 1.0, 2.7)
			night.clerk.z = 2.6
			night.clerk.heading = PI / 2.0
			if more.at > 1.0:
				night.clerk.x = 3.4
				at_ = Vector3(3.4, 0.8, 2.7)
			_pass(0.5)
			if what == "basket":
				night.orders.use()
			_pass(0.5)
		"back", "fetch":
			# In steps, side by side: see --at.
			at_ = Vector3(0.6, 0.9, Shop.stock_z(night.dm.d) - 0.3)
			night.clerk.x = 0.62
			night.clerk.z = Shop.stock_z(night.dm.d)
			night.clerk.heading = -PI / 2.0
			if what == "back":
				night._take_up("", 0)
				_pass(1.0)
				night.interact({"kind": "stock"})
			else:
				night.fetch_box("newspaper")
			_pass(minf(more.at, 0.5))
			if more.at > 0.5:
				night.clerk.heading = 0.9
				_pass(more.at - 0.5)
		"lodger":
			night.lodger.t = 0.0
			_pass(0.1)
			night.grime.clean(night.lodger.x + 0.6, night.lodger.z + 0.5, 0.7, 1.0) if night.grime.has_method("clean") else null
			at_ = Vector3(night.lodger.x, 0.3, night.lodger.z)
			_pass(1.5)
		_:
			var g := _stand_here(what)
			at_ = Vector3(g.x, 0.8, g.z)
			_pass(1.2)
	if more.near > 0.0:
		world.stage.go({target = at_, view = more.near})
	else:
		_camera()
	world.stage.settle()
	_pass(0.05)
	for j in 3:
		await RenderingServer.frame_post_draw
	var im := screen.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	if more.half:
		im.resize(im.get_width() / 2, im.get_height() / 2, Image.INTERPOLATE_BILINEAR)
	return im
