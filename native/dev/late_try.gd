extends "res://dev/world.gd"
# Customers put down in the shop on a clean wet floor, to look at: above and in the floor at once.
# Nothing on the screen, no sound, no rules: they stand or walk where this says.
#
#   python tools/native/gd.py shot res://dev/late_try.tscn --who sleeper,vampire,wax --at 0.5,3 --out x.jpg
#
#   --who A,B,…    a kind of customer each, and after colons whatever is to be different:
#                  wax:melt=0.8   windup:wound=0   person:costume=moth   moth:open   sleeper:seed=2
#                  vampire:state=doorstep   tailor:got=socks   statue:turn=90
#   --at A,B,…     seconds. A row for each
#   --walk         they walk along instead, all of them, towards the door side and back
#   --do NAME      all of them do this at half a second (a name as in view/bodies)
#   --near V       so many tiles high (4.2; 0 is the play camera). --mid X,Z: round this place (3.6,3.9)
#   --turn DEG     which way they face (20: towards the camera side)
#   --lodger X,Z,CLOSE   what lives in the dirt has its stain there. --who none: nobody else
#   --calm         the settings `motion` and `flicker` off
#   --mirror       what the floor shows, by itself
#   --half         half as big

var more := {who = "sleeper,vampire,wax", at = "1", walk = false, near = 4.2, mid = "3.7,3.9", turn = 20.0, mirror = false, half = false, apart = 1.05, lodger = "", calm = false}
var does := ""
var all: Array[Guest] = []


func _read(a: PackedStringArray) -> void:
	var rest := PackedStringArray()
	var i := 0
	while i < a.size():
		var k := a[i].trim_prefix("--")
		if k == "do":
			i += 1
			does = a[i]
		elif more.has(k) and more[k] is bool:
			more[k] = true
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
	save.night = maxi(save.night, 15)
	world.set_save(save)
	night = Night.new(save, save.night * 91 + opt.seed, false, Rules.new())
	world.start_night(night)
	night.clock_in()
	night.clerk.x = 0.55
	night.clerk.z = 3.0
	night.grime.mop(4.0, 4.0, 12.0, 2.0)
	var mid := Vector2(float(more.mid.get_slice(",", 0)), float(more.mid.get_slice(",", 1)))
	if more.calm:
		world.calm = true
	if more.lodger:
		var l := night.lodger
		var q: PackedStringArray = more.lodger.split(",")
		l.state = "here"
		l._settle(float(q[0]), float(q[1]))
		l.close = float(q[2])
	var names: PackedStringArray = more.who.split(",") if more.who != "none" else PackedStringArray()
	for i in names.size():
		all.append(_guest(names[i], i, mid + Vector2(1, 0).rotated(-0.35) * (i - (names.size() - 1) * 0.5) * more.apart))
	night.guests = all
	var sheet: Array[Image] = []
	var t := 0.0
	for s: String in more.at.split(","):
		while t < float(s):
			_go(t)
			t += STEP
		if more.near > 0.0:
			world.stage.go({target = Vector3(mid.x, 0.35, mid.y), view = more.near})
		else:
			_camera()
		world.stage.only_mirror(more.mirror)
		world.stage.settle()
		_go(t)
		t += STEP
		for j in 3:
			await RenderingServer.frame_post_draw
		var im := screen.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		if more.half:
			im.resize(im.get_width() / 2, im.get_height() / 2, Image.INTERPOLATE_BILINEAR)
		sheet.append(im)
	var size := sheet[0].get_size()
	var cols := 2 if sheet.size() > 2 else 1
	var out := Image.create_empty(size.x * cols, size.y * ceili(float(sheet.size()) / cols), false, Image.FORMAT_RGB8)
	for i in sheet.size():
		out.blit_rect(sheet[i], Rect2i(Vector2i(), size), Vector2i(size.x * (i % cols), size.y * (i / cols)))
	_save(out, opt.out)
	Viewer.leave()


func _guest(what: String, i: int, at: Vector2) -> Guest:
	var g := Guest.new()
	g.id = 900 + i
	g.species = what.get_slice(":", 0)
	g.seed = i
	g.state = "waiting"
	g.spot = 1
	g.need = Data.SPECIES[g.species].wants.keys()[0]
	g.x = at.x
	g.z = at.y
	g.heading = deg_to_rad(more.turn)
	g.patience = 99.0
	g.wound = 1.0
	for x in what.split(":").slice(1):
		var k := x.get_slice("=", 0)
		if k == "turn":
			g.heading = deg_to_rad(float(x.get_slice("=", 1)))
		else:
			g.set(k, type_convert(x.get_slice("=", 1) if x.contains("=") else "true", typeof(g.get(k))))
	return g


func _go(t: float) -> void:
	world.keep()
	if more.walk:
		for g in all:
			var way := 1.0 if fmod(t, 4.0) < 2.0 else -1.0
			g.state = "browsing"
			g.speed = 1.25
			g.x += way * g.speed * STEP * 0.95
			g.z -= way * g.speed * STEP * 0.3
			g.heading = atan2(way * 0.95, -way * 0.3) + (PI if g.species == "backwards" else 0.0)
	if does and t >= 0.5 and t - STEP < 0.5:
		for v: GuestView in world._views.values():
			v.act(does)
	world.update(STEP, STEP, 1.0)
	world.stage._process(STEP)
