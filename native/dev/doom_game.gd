extends Node
# A kill scene in the game itself, with everything that belongs to it: the bot works until somebody of that kind
# stands at the counter, then the last lamp goes. A sheet of pictures, up to the card and the evening after it.
#
#   python tools/native/gd.py shot res://dev/doom_game.tscn --night 9 --by wax --at 0.3,3,6,9,12 --out x.jpg
#
#   --by NAME     who, or `costume`: somebody dressed up (--night 6), or `lodger`
#   --at A,B,…    seconds after it. Once the card is up it is pressed away and the last picture is the evening

const Kit := preload("res://tests/game/kit.gd")
const Viewer := preload("res://dev/viewer.gd")

var opt := {night = "6", by = "moth", at = "0.3,3,6,9,12", out = "user://doom.jpg", fast = "6", seed = "1"}
var k := Kit.new()


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	for i in a.size() - 1:
		if opt.has(a[i].trim_prefix("--")):
			opt[a[i].trim_prefix("--")] = a[i + 1]
	get_window().size = Vector2i(64, 64)
	k.tree = get_tree()
	k.place = "user://tests/doom_game"
	k.now = "doom"
	_go.call_deferred()


func _go() -> void:
	var app: App = await k.start(["--night", opt.night, "--seed", opt.seed, "--bot", "decent", "--fast", opt.fast, "--set", "music=0"])
	k._screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var g: Guest
	var n: Night
	var until_ := Time.get_ticks_msec() + 90000
	while not g and Time.get_ticks_msec() < until_:
		await get_tree().process_frame
		n = app.mode.get("night")
		if not n or n.phase != "shift":
			continue
		for x in n.guests:
			var right: bool = x.costume != "" if opt.by == "costume" else x.species == opt.by or opt.by == "lodger"
			if x.state == "waiting" and x.t > 1.5 and right:
				g = x
	if not g:
		print("nobody of that kind came. Mode %s, night %s" % [app.mode.name, n.save.night if n else 0])
		Viewer.leave()
		return
	app.switches.fast = 1.0
	app.mode.bot = null
	# From here on nobody presses anything but us.
	app.auto = null
	var by: String = opt.by if opt.by != "costume" else Danger.killer(g)
	print("doom: by %s, costume \"%s\", open %s" % [by, g.costume, g.open])
	n.danger.doom(by, null if by == "lodger" else g, "wrong")
	var t0 := Time.get_ticks_msec()
	var all: Array[Image] = []
	for s: String in opt.at.split(","):
		while Time.get_ticks_msec() - t0 < float(s) * 1000.0:
			await get_tree().process_frame
		all.append(await _picture())
	if await k.on_screen("doomed", 12.0):
		all.append(await _picture())
		await get_tree().create_timer(1.0).timeout
		app.ui.stack.key("act")
		for secs in [0.8, 1.4, 2.0]:
			await get_tree().create_timer(secs).timeout
			all.append(await _picture())
		print("doom: the card is %s" % ("still there" if app.ui.is_open("doomed") else "gone"))
		print("doom: then %s, night %s, lamps %s" % [app.mode.name, app.save.night, app.mode.night.danger.lamps if app.mode.get("night") and "lamps" in app.mode.night.danger else "?"])
	var size := all[0].get_size()
	var cols := 4
	var sheet := Image.create_empty(size.x * cols, size.y * ceili(all.size() / float(cols)), false, Image.FORMAT_RGB8)
	for i in all.size():
		sheet.blit_rect(all[i], Rect2i(Vector2i(), size), Vector2i(i % cols, i / cols) * size)
	sheet.save_jpg(opt.out, 0.9)
	for f in k.failures:
		print("WRONG  ", f)
	Viewer.leave()


func _picture() -> Image:
	await RenderingServer.frame_post_draw
	var i: Image = k._screen.get_texture().get_image()
	i.convert(Image.FORMAT_RGB8)
	i.resize(960, 540, Image.INTERPOLATE_BILINEAR)
	return i
