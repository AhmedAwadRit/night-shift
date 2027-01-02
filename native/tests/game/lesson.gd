extends Node
## Odete's lesson as it looks: one picture of every line, twelve to a sheet.
##
##   NS_LIMIT=300 python tools/native/gd.py shot res://tests/game/lesson.tscn --out x.png [--full find]

const Pupil := preload("res://tests/game/test_lessons.gd")

var k := Pupil.new()
var _taken: Array[Image] = []


func _ready() -> void:
	get_window().size = Vector2i(64, 64)
	k.tree = get_tree()
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var out: String = a[a.find("--out") + 1]
	var full: PackedStringArray = a[a.find("--full") + 1].split(",") if a.has("--full") else PackedStringArray()
	await k.start(["--title", "--saves", k.clean()], Vector2i(1280, 720))
	k._screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	k._screen.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	await k.on_screen("title")
	k.app.ui.screen("title").act("new")
	await k.in_mode("night")
	await k.read_all()
	while k.app.ui.is_open("note"):
		k.app.ui.stack.key("act")
		await k.frames(6)
	var n: Night = k.app.mode.night
	var last := ""
	var wait := 0
	var end := Time.get_ticks_msec() + 240000
	k.app.switches.fast = 2.0
	while n.phase != "dawn" and Time.get_ticks_msec() < end:
		var say: String = k._say()
		if say != last:
			last = say
			wait = 22
		if wait > 0:
			wait -= 1
			if wait == 0 and say:
				await RenderingServer.frame_post_draw
				var i: Image = k._screen.get_texture().get_image()
				i.convert(Image.FORMAT_RGB8)
				if full.has(say):
					i.save_png("%s_%s.png" % [out.get_basename(), say])
				i.resize(640, 360, Image.INTERPOLATE_BILINEAR)
				_taken.append(i)
				print(say)
		# What is asked for is done once there is a picture of it.
		if wait == 0:
			k.app.switches.fast = 2.0 if say else 6.0
			k._obey()
		await k.frames(1)
	for s in ceili(_taken.size() / 12.0):
		var some := _taken.slice(s * 12, s * 12 + 12)
		var all := Image.create_empty(1920, 360 * ceili(some.size() / 3.0), false, Image.FORMAT_RGB8)
		for i in some.size():
			all.blit_rect(some[i], Rect2i(0, 0, 640, 360), Vector2i(i % 3 * 640, i / 3 * 360))
		all.save_png("%s_%d.png" % [out.get_basename(), s])
	get_tree().quit()
