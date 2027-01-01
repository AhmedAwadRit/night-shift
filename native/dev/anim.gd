extends Node
# How everybody moves, in the game's own picture: short scenes played by the puppets, taken pose
# by pose and laid out as film strips.
#
#   python tools/native/gd.py shot res://dev/anim.tscn --scene walk --who moth --out walk.jpg
#
#   --scene NAME   say it again for more; {scene} in --out becomes the name
#                  walk      in at the door and across to the counter
#                  mop       along the floor and back, and on the spot
#                  shelf     a thing off the low shelf, off the high one, and put back
#                  counter   asked, given, paid, thanked: the clerk and a customer
#                  three     three things picked up, one after another, and two put back
#                  crowd     everybody waiting about, each in their own manner
#                  turns     round on the spot, and corners
#                  loads     walking with one thing, two, three, a crate, a basket, a mop
#                  box       lifted off the floor, carried, a shelf filled out of it, carried on, set down
#                  morse     one knuckle on the counter: T E A
#                  slip      no grip in a puddle
#                  parade    everybody walks past, one behind another
#                  regulars  the eight side by side (or --who): how each stands, and from 2 s on their
#                            own gesture, with what the floor makes of it
#                  wait, talk, happy … any action's name: that, standing at the counter
#   --who ID       who it is about (base). Say it again for more in crowd and parade
#   --does NAME    in `regulars`: all of them this, in place of each their own
#   --look A=B,C=D what the clerk has on: shoes=boots,trousers=cords (data/looks.json)
#   --plain        everybody has the plain body, with each one's own manner and size
#   --clerk        in `counter`, follow the clerk and not the customer
#   --speed S      units a second in `walk`, `turns` and `loads`, in place of their usual
#   --holding NAME a product in the hands while walking
#   --rate N       poses a second (15). 0 is every frame
#   --from S --secs S --n N    which part, and how many pictures of it. Every pose if left out
#   --zoom N       how many times the drawn pixels are enlarged (3)
#   --wide         the whole drawing each time, not just the part with the figure in it
#   --half W,H     how much of it: so many drawn pixels to each side, up and down (50,78)
#   --at X,Z       round this place, not round the figure
#   --floor        what the floor shows, right way up, in place of what is above it
#   --trail        one picture with all of them in it, to see how it travels
#   --out FILE     .png or .jpg
#   --dump         no pictures: every pose as numbers, one .json for each scene, which
#                  python art/anim/watch.py draws in a few seconds without waiting for a turn:
#                  python tools/native/gd.py headless res://dev/anim_dump.gd --dump --scene walk --out DIR/{scene}.json
#   --cost         no pictures: how long a dozen bodies and their reflections take
#
# Everything moves at exactly 60 frames a second here, whatever the machine is doing.

const Viewer := preload("res://dev/viewer.gd")
const DT := 1.0 / 60.0

var stage: Stage
var world: Node3D
var screen := SubViewport.new()
var opt := {scene = [], who = [], holding = "", rate = 15.0, from = 0.0, secs = 0.0, n = 0, zoom = 3, wide = false, floor = false, trail = false, out = "", cost = false, columns = 0, dump = false, plain = false, clerk = false, speed = 0.0, does = "", look = "", half = "50,78", at = ""}
var scene_ := ""
var wide := false
var secs := 0.0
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
	if opt.dump:
		world = Node3D.new()
		add_child(world)
	else:
		get_window().size = Vector2i(64, 64)
		stage = Stage.new()
		world = stage.world
		screen.size = Vector2i(1920, 1080)
		screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		add_child(screen)
		screen.add_child(stage)
		room()
	if opt.cost:
		await cost()
	else:
		for x: String in opt.scene if opt.scene else ["walk"]:
			scene_ = x
			await play()
			for b: Body in folk:
				b.queue_free()
				if folk[b]:
					folk[b].queue_free()
			for t: Node in world.get_children().filter(func(n): return n.has_meta("prop")):
				t.queue_free()
			folk = {}
			things = {}
			log_ = []
			now = 0.0
			await get_tree().process_frame
	Viewer.leave()


# ------------------------------------------------------------------ the shop

func put(path: String, at: Vector3, turn := 0.0) -> Node3D:
	for p in ["res://assets/models/%s.glb" % path, "res://assets/models/stand_in/%s.glb" % path]:
		if FileAccess.file_exists(p):
			var n := Viewer.model(ProjectSettings.globalize_path(p))
			n.position = at
			n.rotation.y = turn
			world.add_child(n)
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


## Anybody on the plain body, with their own manner and size. For as long as they have no model.
static func plain(id: String) -> Body:
	var b := Body.make("base")
	var s: float = {"beetroot": 0.92, "frost": 1.08, "statue": 1.05, "fossil": 0.9, "signal": 1.06}.get(id, 1.0)
	b.id = id
	b.manner = BodyManner.of(id)
	b._rng.seed = hash(id)
	b._beat = b._rng.randf()
	b.model.scale *= s
	b._box = Transform3D(Basis().scaled(Vector3.ONE * s)) * b._box
	b._zoom *= s
	b.size *= s
	b._run_at *= s
	return b


func body(id: String, at: Vector3, heading := 0.0) -> Body:
	var b := plain(id) if opt.plain else Body.make(id)
	world.add_child(b)
	b.set_process(false)
	b.position = at
	b.turn_to(heading, true)
	if opt.look != "" and id == "clerk":
		var wears := {}
		for x: String in opt.look.split(","):
			wears[x.get_slice("=", 0)] = x.get_slice("=", 1)
		ClerkView.wear(b, wears, "#c8452c")
	folk[b] = null
	var floor_ := id
	for who: Dictionary in Folk.book().FOLK.values():
		floor_ = who.truth if who.get("coat", "") == id else floor_        # those with a story are called otherwise in the floor
	if not opt.dump and FileAccess.file_exists("res://assets/models/creatures/%s.glb" % floor_):
		var t := Body.make(floor_, true)
		world.add_child(t)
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
			var n := Viewer.model(ProjectSettings.globalize_path(p))
			n.set_meta("prop", id)
			return n
	return Node3D.new()


# ------------------------------------------------------------------ the scenes

func set_up() -> void:
	var who: String = opt.who[0] if opt.who else "base"
	var once := {}
	var at_ := func(s: float, key: String, what: Callable) -> void:
		if now >= s and not once.has(key):
			once[key] = true
			what.call()
	wide = opt.wide
	match scene_:
		"walk":
			subject = body(who, Vector3(4.2, 0, 0.7), 0.1)
			var v: float = opt.speed if opt.speed > 0.0 else pace(who)
			if opt.holding != "":
				subject.hold(product(opt.holding))
			script_ = func():
				var to := Vector3(2.75, 0, 3.6) - subject.position
				var near := now > 0.9 and to.length() < 0.25 or things.has("there")
				if near:
					things.there = true
				go(subject, 0.0 if near else v * clampf(now * 5.0, 0.0, 1.0), -0.9 if near else 0.25 if now < 0.75 else atan2(to.x, to.z))
			length = 3.2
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
		"three":
			subject = body(who, Vector3(6, 0, 3.65), PI)
			var goods := ["sandwich", "water", "sandwich"].map(product)
			for i in 3:
				world.add_child(goods[i])
				goods[i].position = Vector3(5.7 + 0.3 * i, 0.66, 2.9)
			subject.mark.connect(func(m):
				if m == "touch":
					subject.hold(things.next)
				elif m == "release":
					subject.release(world, things.next).position = things.to
			)
			script_ = func():
				go(subject, 0.0, PI)
				for i in 3:
					at_.call(0.3 + i, "t%d" % i, func():
						things.next = goods[i]
						subject.act("take", goods[i].global_position))
				for i in 2:
					at_.call(3.6 + i * 1.1, "p%d" % i, func():
						things.next = goods[i]
						things.to = Vector3(5.7 + 0.6 * i, 0.66, 2.9)
						subject.act("put", things.to, goods[i]))
			length = 6.2
		"counter":
			# The first serving place: the till is within reach of it.
			var z := 1.8
			var clerk := body("clerk", Vector3(0.57, 0, z), PI / 2)
			var guest := body(who, Vector3(2.55, 0, z), -1.6)
			subject = clerk if opt.clerk else guest
			var thing := product("sandwich")
			clerk.hold(thing)
			var serve := Vector3(1.69, 1.005, z)
			var keys := Vector3(1.28, 1.12, 1.52)
			clerk.mark.connect(func(m):
				if m == "release":
					clerk.release(world)
					things.slides = true)
			guest.mark.connect(func(m):
				if m == "touch" and guest._act.name == "accept":
					things.erase("slides")
					guest.hold(thing))
			script_ = func():
				go(clerk, 0.0, atan2(keys.x - 0.57, keys.z - z) - 0.27 if now > 4.6 and now < 7.2 else PI / 2)
				go(guest, 0.0, -0.78 - (PI / 2 - 0.78) * 0.4)
				if things.has("slides"):
					thing.position = thing.position.move_toward(serve, 1.7 * DT)
				at_.call(0.2, "a", func():
					both(guest, func(b): b.act("ask"))
					guest.say(1.4)
					clerk.look(guest, 3.0))
				at_.call(2.0, "b", func():
					clerk.act("give", serve)
					both(guest, func(b): b.act("accept", serve)))
				at_.call(3.9, "d", func(): both(guest, func(b): b.act("pay")))
				at_.call(5.4, "e", func(): clerk.act("till", keys))
				at_.call(6.6, "f", func(): both(guest, func(b): b.mood("happy"); b.act("happy")))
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
			wide = true
		"regulars":
			var ids: Array = opt.who if opt.who else ["moth", "reservoir", "beetroot", "pigeons", "frost", "statue", "fossil", "signal"]
			for i in ids.size():
				var b := body(ids[i], Vector3(2.6 + (i % 4) * 1.35, 0, 3.4 + (i / 4) * 2.1), 0.35)
				b.whims = false
				subject = b
				if opt.does != "":
					both(b, func(x): x.loop(opt.does))
			script_ = func():
				for b: Body in folk:
					go(b, 0.0, 0.35)
				if opt.does != "":
					at_.call(0.4, "does", func():
						for b: Body in folk:
							both(b, func(x): if not x.actions.clip(x.actions.nearest(opt.does)).loop: x.act(opt.does)))
					return
				at_.call(2.0, "own", func():
					for b: Body in folk:
						b.whim(b.manner.own)
						if folk[b]:
							folk[b].act("own"))
			length = 6.0
			wide = opt.at == ""
		"parade":
			var ids: Array = opt.who if opt.who else ["clerk", "moth", "reservoir", "beetroot", "pigeons", "frost", "statue", "fossil", "signal"]
			for i in ids.size():
				subject = body(ids[i], Vector3(3.0, 0, 3.4 + i * 0.55), PI / 2)
			script_ = func():
				for b: Body in folk:
					go(b, pace(b.id), PI / 2)
			length = 2.5
			wide = true
		"loads":
			var kinds := [["one", 1], ["two", 2], ["three", 3], ["crate", 0], ["basket", 0], ["mop", 0]]
			for i in kinds.size():
				var b := body(who, Vector3(3.0, 0, 2.9 + i * 0.85), PI / 2)
				b.id = kinds[i][0]
				for k in kinds[i][1]:
					b.hold(product(["sandwich", "water", "sandwich"][k]))
				if kinds[i][0] == "crate":
					b.hold(product("../fixtures/crate"), "crate")
				elif kinds[i][0] == "basket":
					b.hold(product("sandwich"), "basket")
				elif kinds[i][0] == "mop":
					b.hold(product("../people/mop"), "mop")
				subject = b
			script_ = func():
				for b: Body in folk:
					go(b, (opt.speed if opt.speed > 0.0 else 3.4) if now < 1.1 else 0.0, PI / 2)
			length = 2.0
		"box":
			subject = body(who, Vector3(4.3, 0, 4.9), PI * 0.75)
			var box := product("../fixtures/crate")
			world.add_child(box)
			box.position = Vector3(4.3 + 0.42 * sin(PI * 0.75), 0, 4.9 + 0.42 * cos(PI * 0.75))
			box.rotation.y = PI * 0.75
			subject.mark.connect(func(m):
				if m == "touch" and subject._act.name == "lift":
					subject.hold(box, "crate")
				elif m == "release":
					subject.release(world, box))
			script_ = func():
				at_.call(0.2, "a", func(): subject.act("lift", box.position + Vector3(0, 0.235, 0)))
				var to := Vector3(6, 0, 3.65) - subject.position
				var walks := now > 2.0 and to.length() > 0.08 and not things.has("there")
				if now > 2.0 and not walks:
					things.there = true
				go(subject, 3.0 if walks else 0.0, PI if things.has("there") else atan2(to.x, to.z) if now > 2.0 else PI * 0.75)
				if things.has("there") and not things.has("when"):
					things.when = now + 0.3
				for i in 2:
					at_.call(things.get("when", 99.0) + i * 1.05, "s%d" % i, func(): subject.act("stock", Vector3(5.95, 0.85, 2.9)))
				at_.call(things.get("when", 99.0) + 2.6, "d", func(): subject.act("set_down", subject.position + Vector3(0, 0.235, -0.42), box))
			length = 8.0
		"morse":
			subject = body(who, Vector3(2.55, 0, 1.8), -PI / 2)
			var beats := Morse.beats("TEA")
			var hand := func(sec: float, below_: float, fast: bool):
				subject.stay("knuckle", sec, Vector3(2.03, 1.08, 1.8), fast)
				if folk[subject]:
					folk[subject].stay("knock", below_, null, fast)
			script_ = func():
				go(subject, 0.0, -PI / 2)
				at_.call(0.3, "up", func(): hand.call(0.27, 0.06, false))
				var on := Morse.down(beats, now - 0.65)
				if on != things.get("on", false):
					things.on = on
					hand.call(0.41 if on else 0.27, 0.13 if on else 0.06, on)
				at_.call(3.0, "rest", func():
					subject.go_on(0.62)
					if folk[subject]:
						folk[subject].go_on(0.22))
			length = 3.6
		"slip":
			subject = body(who, Vector3(3.0, 0, 5.0), PI / 2)
			script_ = func():
				subject.slip(now > 0.4 and now < 1.2)
				go(subject, 3.6 if now < 1.6 else 0.0, PI / 2)
			length = 2.2
		"turns":
			subject = body(who, Vector3(4.6, 0, 5.0), 0.0)
			script_ = func():
				go(subject, 1.9 if now > 3.0 else 0.0, [0.0, 1.9, -0.6, 2.8, 1.2, -0.4][mini(5, int(now / 0.9))])
			length = 5.0
		_:
			subject = body(who, Vector3(4.6, 0, 5.0), 0.5)
			var name_ := scene_
			var c := subject.actions.clip(subject.actions.nearest(name_))
			if c.loop:
				both(subject, func(b): b.loop(name_))
			script_ = func():
				go(subject, 0.0, 0.5)
				if not c.loop:
					at_.call(0.3, "a", func(): both(subject, func(b): b.act(name_)))
			length = c.seconds + (0.6 if not c.loop else 0.0)
	secs = opt.secs if opt.secs > 0.0 else length - opt.from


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
	if stage:
		stage.set_people(seen)
	now += DT


# ------------------------------------------------------------------ the pictures

func play() -> void:
	set_up()
	while now < opt.from:
		tick()
	var shots: Array[Image] = []
	var last := subject._step
	var gap: float = secs / opt.n if opt.n else 0.0
	var due := now
	var end: float = opt.from + secs
	var whole: Image
	var frames := []
	var out: String = opt.out.replace("{scene}", scene_)
	while now < end - 1e-4:
		tick()
		var shoot := now >= due if opt.n else subject._step != last
		last = subject._step
		if not shoot:
			continue
		due += gap
		if opt.dump:
			frames.append(numbers())
			continue
		stage.only_mirror(opt.floor)
		for i in 2:
			await RenderingServer.frame_post_draw
		var im := screen.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		im.resize(im.get_width() / stage.pixel, im.get_height() / stage.pixel, Image.INTERPOLATE_NEAREST)
		if opt.trail:
			whole = im if whole == null else brighter(whole, im)
		var cut := Rect2i(Vector2i.ZERO, im.get_size())
		if not wide:
			var mid := subject.position
			if opt.at != "":
				mid = Vector3(float(opt.at.get_slice(",", 0)), 0, float(opt.at.get_slice(",", 1)))
			var p := stage.to_screen(mid + Vector3(0, 0.45, 0)) / stage.pixel
			var half := Vector2i(int(opt.half.get_slice(",", 0)), int(opt.half.get_slice(",", 1)))
			cut = Rect2i(Vector2i(p) - half, half * 2).intersection(cut)
		shots.append(im.get_region(cut))
	if opt.dump:
		var f := FileAccess.open(Viewer.place(out), FileAccess.WRITE)
		f.store_string(JSON.stringify({scene = scene_, frames = frames, log = log_}))
		print("anim: %s, %d poses. %s" % [out, frames.size(), ", ".join(log_)])
		return
	if opt.trail:
		save(whole, out.get_basename() + "_trail." + out.get_extension())
	lay_out(shots, out)
	print("anim: %s, %d pictures. %s" % [out, shots.size(), ", ".join(log_)])


## One moment as numbers: every bone of every person, and every loose thing, in the world.
func numbers() -> Dictionary:
	var out := {t = now, folk = [], things = []}
	for b: Body in folk:
		var bones := {}
		var x := b.global_transform * b._box
		for i in b.skeleton.get_bone_count():
			var g := x * b.skeleton.get_bone_global_pose(i)
			var q := g.basis.get_rotation_quaternion()
			bones[b.skeleton.get_bone_name(i)] = [q.w, q.x, q.y, q.z, g.origin.x, g.origin.y, g.origin.z].map(func(v): return snappedf(v, 0.0001))
		out.folk.append({id = b.id, at = [b.position.x, b.position.z, b.rotation.y], bones = bones, down = b._legs.map(func(l): return l.down), size = b.size, subject = b == subject})
	for n: Node3D in world.find_children("*", "Node3D", true, false):
		if n.has_meta("prop"):
			var g := n.global_transform
			var o := AABB()
			for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
				var b := (g.affine_inverse() * m.global_transform) * m.get_aabb()
				o = b if o.size == Vector3.ZERO else o.merge(b)
			out.things.append({id = n.get_meta("prop"), at = [g.origin.x, g.origin.y, g.origin.z], x = [g.basis.x.x, g.basis.x.y, g.basis.x.z], y = [g.basis.y.x, g.basis.y.y, g.basis.y.z], z = [g.basis.z.x, g.basis.z.y, g.basis.z.z], low = [o.position.x, o.position.y, o.position.z], size = [o.size.x, o.size.y, o.size.z]})
	return out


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


func lay_out(shots: Array[Image], path: String) -> void:
	if shots.is_empty():
		print("anim: nothing to show")
		return
	var w := 0
	var h := 0
	for s in shots:
		w = maxi(w, s.get_width())
		h = maxi(h, s.get_height())
	var z: int = 1 if wide else opt.zoom
	var across: int = opt.columns if opt.columns else maxi(1, 1900 / (w * z + 4))
	var rows := ceili(shots.size() / float(across))
	var sheet := Image.create_empty(mini(across, shots.size()) * (w * z + 4), rows * (h * z + 4), false, Image.FORMAT_RGB8)
	for i in shots.size():
		var s := shots[i]
		s.resize(s.get_width() * z, s.get_height() * z, Image.INTERPOLATE_NEAREST)
		sheet.blit_rect(s, Rect2i(Vector2i.ZERO, s.get_size()), Vector2i(i % across * (w * z + 4), i / across * (h * z + 4)))
	save(sheet, path)


func save(im: Image, path: String) -> void:
	var p := Viewer.place(path)
	DirAccess.make_dir_recursive_absolute(p.get_base_dir())
	if p.get_extension().to_lower() in ["jpg", "jpeg"]:
		im.save_jpg(p, 0.92)
	else:
		im.save_png(p)


# ------------------------------------------------------------------ the cost

## A dozen people about the shop, each with their other self under the floor: some walk, some
## stand, some carry. Then the same picture without them. The machine this is made on is busy, so
## the quietest tenth of the frames is given beside the middle one.
func cost() -> void:
	var all: Array[Body] = []
	for i in 12:
		var b := body(opt.who[0] if opt.who else "moth", Vector3(3.0 + (i % 6) * 0.95, 0, 4.2 + (i / 6) * 1.4), i * 0.7)
		all.append(b)
		if folk[b]:
			all.append(folk[b])
		else:
			var t := body(b.id, b.position, i * 0.7)
			Stage.show_only(b, Stage.ABOVE)
			Stage.show_only(t, Stage.BELOW)
			all.append(t)
		if i % 4 == 1:
			b.hold(product("water"))
	var views := stage.find_children("*", "SubViewport", true, false).map(func(v): return v.get_viewport_rid())
	views.append(screen.get_viewport_rid())
	for v: RID in views:
		RenderingServer.viewport_set_measure_render_time(v, true)
	var walk := func():
		for i in all.size():
			var b := all[i]
			var on := (i / 2) % 4 < 2
			var h := b.rotation.y + (1.1 * DT if on else 0.0)
			b.move(1.9 if on else 0.0)
			b.turn_to(h)
			if on:
				b.position += Vector3(sin(h), 0, cos(h)) * 1.9 * DT
	for f in 90:
		walk.call()
		for b in all:
			b.advance(DT)
		await get_tree().process_frame
	var took := {}
	for here: bool in [true, false]:
		for b in all:
			b.visible = here
		var rows := {moving = [], sending = [], drawing = []}
		for f in 300:
			walk.call()
			var t := Time.get_ticks_usec()
			if here:
				for b in all:
					b.advance(DT)
			rows.moving.append((Time.get_ticks_usec() - t) / 1000.0)
			await get_tree().process_frame
			var cpu := 0.0
			var gpu := 0.0
			for v: RID in views:
				cpu += RenderingServer.viewport_get_measured_render_time_cpu(v)
				gpu += RenderingServer.viewport_get_measured_render_time_gpu(v)
			rows.sending.append(cpu)
			rows.drawing.append(gpu)
		took[here] = rows
	print("cost: %d bodies (%s), %d poses a second, %s build. Milliseconds a frame, middle (quietest tenth):" % [all.size(), all[0].id, int(Body.steps), "debug" if OS.is_debug_build() else "release"])
	for k: String in ["moving", "sending", "drawing"]:
		var w := []
		for here: bool in [true, false]:
			took[here][k].sort()
			w.append([took[here][k][150], took[here][k][30]])
		print("  %-8s %.2f (%.2f) with them, %.2f (%.2f) without: they cost %.2f (%.2f)" % [k, w[0][0], w[0][1], w[1][0], w[1][1], w[0][0] - w[1][0], w[0][1] - w[1][1]])
