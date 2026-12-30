extends Node
# How everybody moves, in the game's own picture: short scenes played by the puppets, taken pose
# by pose and laid out as film strips.
#
#   python tools/native/gd.py shot res://dev/anim.tscn --scene walk --who moth --out walk.jpg
#
#   --scene NAME   walk      past the camera, once across the shop
#                  mop       along the floor and back, and on the spot
#                  shelf     a thing off the low shelf, off the high one, and put back
#                  counter   asked, given, paid, thanked: the clerk and a customer
#                  crowd     everybody waiting about, each in their own manner
#                  turns     round on the spot, and corners
#                  parade    everybody walks past, one behind another
#                  wait, talk, happy … any action's name: that, standing at the counter
#   --who ID       who it is about (base). Say it again for more in crowd and parade
#   --holding NAME a product in the hands while walking
#   --rate N       poses a second (15). 0 is every frame
#   --from S --secs S --n N    which part, and how many pictures of it. Every pose if left out
#   --zoom N       how many times the drawn pixels are enlarged (3)
#   --wide         the whole drawing each time, not just the part with the figure in it
#   --floor        what the floor shows, right way up, in place of what is above it
#   --trail        one picture with all of them in it, to see how it travels
#   --out FILE     .png or .jpg
#   --cost         no pictures: how long a dozen bodies and their reflections take
#
# Everything moves at exactly 60 frames a second here, whatever the machine is doing.

const Viewer := preload("res://dev/viewer.gd")
const DT := 1.0 / 60.0

var stage := Stage.new()
var screen := SubViewport.new()
var opt := {scene = "walk", who = [], holding = "", rate = 15.0, from = 0.0, secs = 0.0, n = 0, zoom = 3, wide = false, floor = false, trail = false, out = "", cost = false, columns = 0}
var folk := {}
var below := {}
var now := 0.0
var subject: Body
var script_: Callable
var length := 2.0
var things := {}
var log_ := []


func _init() -> void:
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var i := 0
	while i < a.size():
		var k := a[i].trim_prefix("--").replace("-", "_")
		if opt.get(k) is bool:
			opt[k] = true
		elif opt.has(k) and i + 1 < a.size():
			i += 1
			if opt[k] is Array:
				opt[k].append(a[i])
			else:
				opt[k] = float(a[i]) if opt[k] is float else int(a[i]) if opt[k] is int else a[i]
		i += 1
	Body.from_disk = true
	Body.steps = opt.rate
	get_window().size = Vector2i(64, 64)
	screen.size = Vector2i(1920, 1080)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	screen.add_child(stage)
	room()
	if opt.cost:
		await cost()
	else:
		await play()
	Viewer.leave()


# ------------------------------------------------------------------ the shop

func put(path: String, at: Vector3, turn := 0.0) -> Node3D:
	for p in ["res://assets/models/%s.glb" % path, "res://assets/models/stand_in/%s.glb" % path]:
		if FileAccess.file_exists(p):
			var n := Viewer.model(ProjectSettings.globalize_path(p))
			n.position = at
			n.rotation.y = turn
			stage.world.add_child(n)
			return n
	return null


func room() -> void:
	put("shop/shell_9x8", Vector3())
	put("fixtures/counter", Vector3(1.5, 0, 3.5))
	things.rack = put("fixtures/rack", Vector3(6, 0, 2.5))
	put("fixtures/fridge", Vector3(8.5, 0, 0.5))
	stage.furnish([
		{from = Vector3(1.05, 0, 1.0), to = Vector3(1.92, 1.0, 6.0), paint = Color("#5c7a6c").srgb_to_linear()},
		{from = Vector3(5.1, 0, 2.1), to = Vector3(6.9, 1.0, 2.9), paint = Color("#7d8a80").srgb_to_linear()},
		{from = Vector3(8.05, 0, 0.1), to = Vector3(8.95, 1.7, 0.9), paint = Color("#8fc3aa").srgb_to_linear()},
	])
	var wet := PackedByteArray()
	wet.resize(9 * 8 * 512)
	for i in range(1, wet.size(), 2):
		wet[i] = 200
	stage.set_grime(wet, 144, 128)
	stage.go(Stage.play(9, 8))
	stage.settle()


func body(id: String, at: Vector3, heading := 0.0) -> Body:
	var b := Body.make(id)
	stage.world.add_child(b)
	b.set_process(false)
	b.position = at
	b.turn_to(heading, true)
	folk[b] = null
	if FileAccess.file_exists("res://assets/models/creatures/%s.glb" % id):
		var t := Body.make(id, true)
		stage.world.add_child(t)
		t.set_process(false)
		t.position = at
		t.turn_to(heading, true)
		Stage.show_only(b, Stage.ABOVE)
		Stage.show_only(t, Stage.BELOW)
		folk[b] = t
	b.mark.connect(func(m): log_.append("%.2f %s %s" % [now, b.id, m]))
	return b


func go(b: Body, speed: float, heading: float) -> void:
	for x: Body in [b, folk[b]]:
		if x:
			x.move(speed)
			x.turn_to(heading)
			x.position += Vector3(sin(b.rotation.y), 0, cos(b.rotation.y)) * speed * DT


func both(b: Body, what: Callable) -> void:
	what.call(b)
	if folk[b]:
		what.call(folk[b])


func product(id: String) -> Node3D:
	for p in ["res://assets/models/products/%s.glb" % id, "res://assets/models/stand_in/products/%s.glb" % id]:
		if FileAccess.file_exists(p):
			return Viewer.model(ProjectSettings.globalize_path(p))
	return Node3D.new()


# ------------------------------------------------------------------ the scenes

func set_up() -> void:
	var who: String = opt.who[0] if opt.who else "base"
	var once := {}
	var at_ := func(s: float, key: String, what: Callable) -> void:
		if now >= s and not once.has(key):
			once[key] = true
			what.call()
	match opt.scene:
		"walk":
			subject = body(who, Vector3(7.6, 0, 6.2), -2.2)
			var v := pace(who)
			if opt.holding != "":
				subject.hold(product(opt.holding))
			script_ = func():
				go(subject, v * clampf(now * 5.0, 0.0, 1.0) * (1.0 if now < 3.0 else maxf(0.0, 1.0 - (now - 3.0) * 6.0)), -2.2 if now < 1.6 else -1.4)
			length = 4.0
		"mop":
			subject = body(who, Vector3(3.2, 0, 4.4), 0.9)
			var mop := product("../people/mop")
			subject.loop("mop")
			subject.hold(mop, "mop")
			script_ = func():
				var on := now > 1.4 and now < 3.6
				go(subject, 2.6 if on else 0.0, 0.9 if now < 2.6 else 2.4)
			length = 4.6
		"shelf":
			subject = body(who, Vector3(6, 0, 3.65), PI)
			var world := stage.world
			var one := product("sandwich")
			world.add_child(one)
			one.position = Vector3(5.93, 0.23, 2.85)
			var two := product("water")
			world.add_child(two)
			two.position = Vector3(6.1, 0.66, 2.9)
			var do := func(name_: String, thing: Node3D):
				subject.act(name_, thing.global_position)
				things.next = thing
			subject.mark.connect(func(m):
				if m == "touch":
					subject.hold(things.next)
				elif m == "release":
					var n := subject.release(world)
					n.position = things.to
			)
			script_ = func():
				go(subject, 0.0, PI)
				at_.call(0.3, "a", do.bind("take", one))
				at_.call(1.9, "b", func():
					things.to = Vector3(5.93, 0.66, 2.9)
					subject.act("put", things.to))
				at_.call(3.2, "c", do.bind("take", two))
			length = 4.4
		"counter":
			var clerk := body("base", Vector3(0.57, 0, 3.3), PI / 2)
			subject = body(who, Vector3(2.55, 0, 3.3), -1.6)
			clerk.manner = BodyManner.of("clerk")
			var thing := product("sandwich")
			clerk.hold(thing)
			var serve := Vector3(1.69, 1.005, 3.3)
			clerk.mark.connect(func(m):
				if m == "release":
					clerk.release(stage.world)
					thing.position = serve)
			subject.mark.connect(func(m):
				if m == "touch" and subject._act.name == "accept":
					subject.hold(thing))
			script_ = func():
				go(clerk, 0.0, PI / 2)
				go(subject, 0.0, -0.78 - (PI / 2 - 0.78) * 0.4)
				at_.call(0.2, "a", func():
					both(subject, func(b): b.act("ask"))
					subject.say(1.4)
					clerk.look(subject, 3.0))
				at_.call(2.0, "b", func():
					clerk.act("give", serve)
					subject.look(serve, 1.6))
				at_.call(2.7, "c", func(): both(subject, func(b): b.act("accept", serve)))
				at_.call(4.5, "d", func(): both(subject, func(b): b.act("pay")))
				at_.call(5.4, "e", func(): clerk.act("till"))
				at_.call(6.6, "f", func(): both(subject, func(b): b.mood("happy"); b.act("happy")))
			length = 9.0
		"crowd":
			var ids: Array = opt.who if opt.who else ["clerk", "moth", "reservoir", "beetroot", "pigeons", "frost", "statue", "fossil", "signal"]
			for i in ids.size():
				var b := body(ids[i], Vector3(3.0 + (i % 5) * 1.15, 0, 4.2 + (i / 5) * 1.5), 0.3)
				b.loop(["wait", "idle", "wait", "talk"][i % 4])
				subject = b
			script_ = func():
				for b in folk:
					go(b, 0.0, 0.3)
			length = 8.0
			opt.wide = true
		"parade":
			var ids: Array = opt.who if opt.who else ["clerk", "moth", "reservoir", "beetroot", "pigeons", "frost", "statue", "fossil", "signal"]
			for i in ids.size():
				subject = body(ids[i], Vector3(3.0, 0, 3.4 + i * 0.55), PI / 2)
			script_ = func():
				for b: Body in folk:
					go(b, pace(b.id), PI / 2)
			length = 2.5
			opt.wide = true
		"turns":
			subject = body(who, Vector3(4.6, 0, 5.0), 0.0)
			script_ = func():
				go(subject, 1.9 if now > 3.0 else 0.0, [0.0, 1.9, -0.6, 2.8, 1.2, -0.4][mini(5, int(now / 0.9))])
			length = 5.0
		_:
			subject = body(who, Vector3(4.6, 0, 5.0), 0.5)
			var name_: String = opt.scene
			var c := subject.actions.clip(subject.actions.nearest(name_))
			if c.loop:
				both(subject, func(b): b.loop(name_))
			script_ = func():
				go(subject, 0.0, 0.5)
				if not c.loop:
					at_.call(0.3, "a", func(): both(subject, func(b): b.act(name_)))
			length = c.seconds + (0.6 if not c.loop else 0.0)
	if opt.secs == 0.0:
		opt.secs = length - opt.from


func pace(id: String) -> float:
	return {clerk = 4.2, moth = 2.1, reservoir = 1.7, beetroot = 1.8, pigeons = 2.0, frost = 1.5, statue = 1.15, fossil = 2.2}.get(id, 1.8 if id == "signal" else 1.9)


func tick() -> void:
	script_.call()
	var seen := []
	for b: Body in folk:
		b.advance(DT)
		if folk[b]:
			folk[b].advance(DT)
		seen.append(Vector4(b.position.x, b.position.z, 1.7, 0.4))
	stage.set_people(seen)
	now += DT


# ------------------------------------------------------------------ the pictures

func play() -> void:
	set_up()
	while now < opt.from:
		tick()
	var shots: Array[Image] = []
	var last := subject._step
	var gap: float = opt.secs / opt.n if opt.n else 0.0
	var due := now
	var end: float = opt.from + opt.secs
	var whole: Image
	while now < end - 1e-4:
		tick()
		var shoot := now >= due if opt.n else subject._step != last
		last = subject._step
		if not shoot:
			continue
		due += gap
		stage.only_mirror(opt.floor)
		for i in 2:
			await RenderingServer.frame_post_draw
		var im := screen.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		im.resize(im.get_width() / stage.pixel, im.get_height() / stage.pixel, Image.INTERPOLATE_NEAREST)
		if opt.trail:
			whole = im if whole == null else brighter(whole, im)
		var cut := Rect2i(Vector2i.ZERO, im.get_size())
		if not opt.wide:
			var p := stage.to_screen(subject.position + Vector3(0, 0.45, 0)) / stage.pixel
			var half := Vector2i(50, 78)
			cut = Rect2i(Vector2i(p) - half, half * 2).intersection(cut)
		shots.append(im.get_region(cut))
	if opt.trail:
		save(whole, opt.out.get_basename() + "_trail." + opt.out.get_extension())
	lay_out(shots)
	print("anim: %s, %d pictures. %s" % [opt.out, shots.size(), ", ".join(log_)])


## All of them in one: wherever somebody was, there they are.
func brighter(a: Image, b: Image) -> Image:
	if not things.has("empty"):
		things.empty = a.duplicate()
	var out := a.duplicate()
	var e: Image = things.empty
	for y in b.get_height():
		for x in b.get_width():
			var c := b.get_pixel(x, y)
			var o := e.get_pixel(x, y)
			if absf(c.r - o.r) + absf(c.g - o.g) + absf(c.b - o.b) > 0.12:
				out.set_pixel(x, y, c)
	return out


func lay_out(shots: Array[Image]) -> void:
	if shots.is_empty():
		print("anim: nothing to show")
		return
	var w := 0
	var h := 0
	for s in shots:
		w = maxi(w, s.get_width())
		h = maxi(h, s.get_height())
	var z: int = 1 if opt.wide else opt.zoom
	var across: int = opt.columns if opt.columns else maxi(1, 1900 / (w * z + 4))
	var rows := ceili(shots.size() / float(across))
	var sheet := Image.create_empty(mini(across, shots.size()) * (w * z + 4), rows * (h * z + 4), false, Image.FORMAT_RGB8)
	for i in shots.size():
		var s := shots[i]
		s.resize(s.get_width() * z, s.get_height() * z, Image.INTERPOLATE_NEAREST)
		sheet.blit_rect(s, Rect2i(Vector2i.ZERO, s.get_size()), Vector2i(i % across * (w * z + 4), i / across * (h * z + 4)))
	save(sheet, opt.out)


func save(im: Image, path: String) -> void:
	var p := Viewer.place(path)
	DirAccess.make_dir_recursive_absolute(p.get_base_dir())
	if p.get_extension().to_lower() in ["jpg", "jpeg"]:
		im.save_jpg(p, 0.92)
	else:
		im.save_png(p)


# ------------------------------------------------------------------ the cost

func cost() -> void:
	pass
