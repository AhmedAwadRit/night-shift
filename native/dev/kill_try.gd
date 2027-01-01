extends "res://dev/world.gd"
# The kill scenes (view/kills/) in the shop, as a sheet of pictures. Nothing on the screen, no sound.
#
#   python tools/native/gd.py shot res://dev/kill_try.tscn --by moth --at 0.5,1.5,3,5,7 --out x.jpg
#
#   --by NAME      which. --night, --seed, --save, --size, --crop, --give as in dev/world.gd
#   --at A,B,…     seconds of the scene
#   --cols N       pictures in a row (3)
#   --stand X,Z    the clerk is here instead of behind the counter
#   --alone        nobody is with them: the scene has to make somebody itself
#   --calm         lamps do not flicker; --still: nothing shakes
#   --wear K=V,…   what the clerk has on (native/data/looks.json)
#   --mirror       what the floor shows, by itself
#   --skip         after the last of those: on to the end at once, and a picture of that
#   --after        once more after it is over and the night has started again: is everything gone?

var more := {by = "moth", at = "0.3,1,2,3,4,5,6,7", cols = 3, stand = "", alone = false, calm = false, still = false, wear = "", mirror = false, after = false, skip = false, half = false}


func _read(a: PackedStringArray) -> void:
	var rest := PackedStringArray()
	var i := 0
	while i < a.size():
		var k := a[i].trim_prefix("--")
		if more.has(k) and more[k] is bool:
			more[k] = true
		elif more.has(k):
			i += 1
			more[k] = int(a[i]) if more[k] is int else a[i]
		else:
			rest.append(a[i])
		i += 1
	opt.night = 6
	super._read(rest)


func _ready() -> void:
	_read(OS.get_cmdline_user_args())
	get_window().size = Vector2i(64, 64)
	screen.size = _wh(opt.size)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	screen.add_child(world)
	_prepare()
	for kv in (more.wear as String).split(",", false):
		if not save.get("look") is Dictionary or save.look.is_empty():
			save.look = {}
		save.look[kv.get_slice("=", 0)] = kv.get_slice("=", 1)
	world.set_save(save)
	world.calm = more.calm
	var sheet: Array[Image] = []
	for who: String in more.by.split(","):
		sheet.append_array(await _one(who))
	var cols := mini(more.cols, sheet.size())
	var s := sheet[0].get_size()
	var out := Image.create_empty(s.x * cols, s.y * ceili(float(sheet.size()) / cols), false, Image.FORMAT_RGB8)
	for i in sheet.size():
		out.blit_rect(sheet[i], Rect2i(Vector2i(), s), Vector2i(s.x * (i % cols), s.y * (i / cols)))
	_save(out, opt.out)
	Viewer.leave()


func _one(who: String) -> Array[Image]:
	var sp := who if Data.SPECIES.has(who) and who != "lodger" else "person"
	_open(sp if Data.SPECIES.has(sp) else "person")
	var g: Guest
	while not g and night.phase != "over":
		_frame(STEP)
		for x in night.guests:
			if x.state == "waiting" and x.t > 0.7:
				g = x
	var c := night.clerk
	c.mopping = who == "lodger"
	c.speed = 0.0
	if more.stand:
		c.x = float(more.stand.get_slice(",", 0))
		c.z = float(more.stand.get_slice(",", 1))
	elif g:
		c.x = 0.55
		c.z = g.z
		c.heading = PI / 2.0
	for i in 20:
		world.keep()
		world.update(STEP)
	var t0 := Time.get_ticks_usec()
	var k := KillScene.make(who, world, null if more.alone or who == "lodger" else g)
	k.marked.connect(func(m: String) -> void: print("kill: %5.2f  %s" % [k.t, m]))
	k.said.connect(func(m: String, _at: Vector3) -> void: print("kill: %5.2f  \"%s\"" % [k.t, m]))
	k.over.connect(func() -> void: print("kill: %5.2f  over" % k.t))
	k.still = more.still
	k.play()
	print("kill: %s, to begin took %.1f ms" % [who, (Time.get_ticks_usec() - t0) / 1000.0])
	world.stage.only_mirror(more.mirror)
	var out: Array[Image] = []
	var worst := 0.0
	for s: String in more.at.split(","):
		while k.t < float(s) - 0.001:
			var t1 := Time.get_ticks_usec()
			world.update(STEP, STEP, 1.0)
			world.stage.go(k.shot())
			worst = maxf(worst, (Time.get_ticks_usec() - t1) / 1000.0)
			world.stage._process(STEP)
		for j in 3:
			await RenderingServer.frame_post_draw
		out.append(_picture())
	if more.skip:
		var t2 := Time.get_ticks_usec()
		k.skip()
		world.stage.go(k.shot())
		world.update(STEP, STEP, 1.0)
		for j in 3:
			await RenderingServer.frame_post_draw
		out.append(_picture())
		print("kill: skipped in %.1f ms" % ((Time.get_ticks_usec() - t2) / 1000.0))
	print("kill: the slowest step took %.1f ms" % worst)
	if more.after:
		_open(sp)
		for i in 60:
			_frame(STEP)
		for j in 30:
			world.stage._process(STEP)
		for j in 3:
			await RenderingServer.frame_post_draw
		out.append(_picture())
	return out


func _picture() -> Image:
	var im := screen.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	if opt.crop:
		var wh := _wh(opt.crop)
		im = im.get_region(Rect2i((im.get_width() - wh.x) / 2, (im.get_height() - wh.y) / 2, wh.x, wh.y))
	if more.half:
		im.resize(im.get_width() / 2, im.get_height() / 2, Image.INTERPOLATE_BILINEAR)
	return im
