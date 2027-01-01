extends Node
# The shop on an early night, always the same, to judge the picture by.
#
#   python tools/native/gd.py shot res://dev/bench.tscn --view night --out night.png
#
#   --view NAME   night     as docs/night.jpg is framed
#                 wide      a step further back, street and bus
#                 counter, fridge, rack    closer, where things are bought
#                 mirror    a customer's reflection, as when first seen
#                 clerk     the clerk out on the floor: what it shows of them
#                 street    out of the shopfront
#                 dirty     an hour without a mop
#                 feet      everybody's footprints side by side
#                 dark      a power cut
#                 dawn      the end of the night
#                 tubes     one tube dead, one failing, and a floor lamp somebody bought
#                 title     the title screen's camera, from the pavement
#                 Say it again for more; {view} in --out becomes the name
#   --out FILE    .png or .jpg
#   --size WxH    the window (1920x1080)
#   --drawn       save the 540-line drawing instead of the enlarged screen
#   --pixels fine|standard|chunky
#   --quality 0 to 2
#   --perf        frame times at several window sizes and settings instead of pictures, with the
#                 clerk and one customer, and with the clerk and eight
#   --cost        the same with one kind of thing left out at a time: what does each cost?
#   --only WORDS  with either: only the cases whose names have one of these in them (street,eight)
#   --check       is every pixel square and still, at any window size? Does the floor keep up?
#   --still       with --check: only the second half of that
#   --secret      does anything but a clean lit floor give somebody away? Part of --check
#   --set name=value   any setting of the screen, ink or floor shader, to compare looks
#   --compare name=v,v,v   the views once with each value; the value is added to the name. Again for
#                 another setting; everything else stays as it is.
#                 Also: floor=lino,checker…  quality=0,1,2  pixels=0,1,2  shadow=0 to 1 (how much
#                 of a tube's light a shadow takes away)
#   --shadows 0 to 5   how soft the engine makes shadow edges, to compare
#   --floor NAME --tier N   another floor
#
# Every model is taken from assets/models/<group>/<id>.glb if it is there, else from
# assets/models/stand_in (copies of the browser version's own), else a plain shape.

const Viewer := preload("res://dev/viewer.gd")
const ROOT := "res://assets/models/"
const W := 9
const D := 8

## id, tile x, tile z, tiles wide, turn, what is on it. Nothing for a place that has sold out.
const FITTINGS := [
	["coffee", 0, 0, 1, 0, []],
	["fridge", 7, 0, 1, 0, ["sandwich"]],
	["fridge", 8, 0, 1, 0, ["water"]],
	["rack", 5, 2, 2, 0, ["socks", "bulb"]],
	["rack", 5, 4, 2, 0, ["newspaper", ""]],
	["plant", 8, 7, 1, 0, []],
]
## The floors the game sells, and which tier each belongs to.
const FLOORS := {
	lino = [["#b7b594", "#a4a98b", "#6f745f"], 0], checker = [["#dfe3d2", "#3f7a68", "#a9b5a2"], 1],
	octagon = [["#e6e6da", "#2c5f52", "#9fb0a2"], 1], cross = [["#e2e5d6", "#2f8a78", "#e0a638"], 1],
	terrazzo = [["#dfe2d8", "#4f8a78", "#c8713f"], 2], rosette = [["#ecebdc", "#1f6f86", "#e8b52e"], 2],
	wave = [["#e9e8df", "#22282c", "#8e928e"], 2], marble = [["#eef0ea", "#cdd6d0", "#7f918a"], 3],
}
## Where the mop has been: from the door to the till, down the counter, past the fridges.
const MOPPED := [[Vector2(4.2, 0.4), Vector2(3.0, 2.6)], [Vector2(3.0, 2.6), Vector2(3.1, 6.6)], [Vector2(4.2, 1.2), Vector2(8.3, 1.5)]]
const SIZES: Array[Vector2i] = [Vector2i(1280, 720), Vector2i(1366, 768), Vector2i(1920, 1080), Vector2i(1920, 1200), Vector2i(2560, 1080), Vector2i(2560, 1440), Vector2i(3440, 1440), Vector2i(3840, 2160), Vector2i(1023, 767), Vector2i(701, 933)]

## Who, what the floor shows if that is something else, where, which way they face, what they are
## doing, their face, and how high and half as wide as this the floor's picture of them is.
const PEOPLE := [
	{id = "clerk", at = Vector2(0.62, 2.55), faces = 1.8, does = "idle", face = ["", ""], tall = 1.6, half = 0.3},
	{id = "moth", below = "moth", at = Vector2(2.6, 1.9), faces = -1.5, does = "wait", face = ["", ""], tall = 1.9, half = 0.5, wants = "bulb"},
	{id = "moth", at = Vector2(4.35, 5.9), faces = 0.75, does = "idle", face = ["tired", "frown"], tall = 1.66, half = 0.3},
]

var stage := Stage.new()
var screen := SubViewport.new()
var opt := {out = "", size = "1920x1080", drawn = false, pixels = "standard", quality = 2, perf = false, cost = false, check = false, still = false, secret = false, only = "", floor = "lino", tier = -1, shadows = -1}
var views: Array[String] = []
var sets: Array[String] = []
var compares: Array[String] = []
var missing: Array[String] = []
var folk: Array[Node3D] = []
var stands: Array[String] = []
var crowd := []
var extra: Array[Node3D] = []
var fittings: Array[Node3D] = []
var goods: Array[Node3D] = []
var fixed: Array = []
var who := {}        # body -> its line in PEOPLE
var served := 0
var counter: Node3D
var bus: Node3D
var front: Node3D     # roof, sign and the walls the play view leaves out


func _init() -> void:
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var i := 0
	while i < a.size():
		var k := a[i].trim_prefix("--")
		match k:
			"view":
				i += 1
				views.append(a[i])
			"set":
				i += 1
				sets.append(a[i])
			"compare":
				i += 1
				compares.append(a[i])
			"drawn", "perf", "cost", "check", "still", "secret":
				opt[k] = true
			"quiet-window":
				pass
			_:
				if opt.has(k) and i + 1 < a.size():
					i += 1
					opt[k] = int(a[i]) if opt[k] is int else a[i]
				else:
					push_error("bench: what is %s?" % a[i])
		i += 1
	if views.is_empty() and not (opt.perf or opt.cost or opt.check or opt.secret) or compares and views.is_empty():
		views = ["night"]
	get_window().size = Vector2i(64, 64)
	var wh: PackedStringArray = opt.size.split("x")
	screen.size = Vector2i(int(wh[0]), int(wh[1]))
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	screen.add_child(stage)
	stage.pixels = {fine = Stage.FINE, standard = Stage.STANDARD, chunky = Stage.CHUNKY}[opt.pixels]
	stage.quality(opt.quality)
	if opt.shadows >= 0:
		RenderingServer.positional_soft_shadow_filter_set_quality(opt.shadows)
		RenderingServer.directional_soft_shadow_filter_set_quality(opt.shadows)
	build()
	for s in sets:
		tune(s.get_slice("=", 0), s.get_slice("=", 1))
	stage.settle()
	if compares.is_empty():
		for v in views:
			await shoot(v)
	for c in compares:
		var what := c.get_slice("=", 0)
		var was: Variant = null
		for m: ShaderMaterial in [stage._floor_mat, stage.screen_look, stage.ink_look]:
			was = was if was != null else m.get_shader_parameter(what)
			# What nobody has set yet is as the shader itself has it.
			was = was if was != null else RenderingServer.shader_get_parameter_default(m.shader.get_rid(), what)
		for value in c.get_slice("=", 1).split(","):
			tune(what, value)
			for v in views:
				await shoot(v, "_%s_%s" % [what, value])
		tune(what, {floor = opt.floor, quality = str(opt.quality), pixels = "1", shadow = str(stage.lamps.SHADOW)}.get(what, str(was)))
	if opt.check:
		await check()
	if opt.check or opt.secret:
		await tells()
	if opt.perf or opt.cost:
		await perf()
	print("bench: stand-ins used: %s" % ", ".join(stands) if stands else "bench: every model is a real one")
	if missing:
		print("bench: nothing at all for: %s" % ", ".join(missing))
	Viewer.leave()


func tune(what: String, value: String) -> void:
	match what:
		"floor":
			lay(value)
		"quality":
			stage.quality(int(value))
		"pixels":
			stage.pixels = int(value)
		"shadow":
			for l in stage.lamps._tubes:
				l.shadow_opacity = float(value)
		_:
			for m: ShaderMaterial in [stage.screen_look, stage.ink_look, stage._floor_mat]:
				m.set_shader_parameter(what, float(value))


func _exit_tree() -> void:
	for n: Node in _cache.values():
		n.free()


# ------------------------------------------------------------------ the shop

func build() -> void:
	stage.room(W, D)
	lay(opt.floor, opt.tier)
	var shell := put("shop", "shell_9x8", Vector3.ZERO)
	if FileAccess.file_exists(ROOT + "fixtures/counter.glb"):
		if "shop/shell_9x8" in stands:
			Viewer.trim(shell, Viewer.OLD_COUNTER)
		counter = put("fixtures", "counter", Vector3(1.485, 0, 3.5))
		stage.lamp("counter", counter)
	if FileAccess.file_exists(ROOT + "shop/ceiling_9x8.glb"):
		stage.ceiling(load_model("shop", "ceiling_9x8"))
	front = put("shop", "shell_front", Vector3.ZERO)
	fixed = [shell, front, put("street", "stop", Vector3.ZERO)]
	bus = put("street", "bus", Vector3(4.1, 0, -4.55))
	var solids := [stage.box("counter", counter)]
	for f in FITTINGS:
		var n := put("fixtures", f[0], Vector3(f[1] + f[3] / 2.0, 0, f[2] + 0.5), f[4])
		fittings.append(n)
		for s in f[5].size():
			stock(n, s, f[5][s])
		if Stage.Lamps.KINDS.has(f[0]):
			stage.lamp(f[0], n)
		solids.append(stage.box(f[0], n))
		# Jokes are told once, on the first of a kind.
		for o in n.find_children("once_*", "", true, false) + n.find_children("some_*", "", true, false):
			o.visible = f == FITTINGS.filter(func(x): return x[0] == f[0])[0]
	var till := Node3D.new()
	till.position = Vector3(1.45, 1.05, 1.42)
	stage.world.add_child(till)
	stage.lamp("till", till)
	stage.furnish(solids)
	stage.still(fixed)
	Body.from_disk = true
	for p in PEOPLE:
		join(p)
	crowd = standing()
	grime(0)


## Somebody comes in, in the pose they hold, and what they asked for is put on the counter.
func join(p: Dictionary) -> Array:
	var all := [Body.make(p.id)]
	if p.has("below"):
		all.append(Body.make(p.below, true))
	for b: Body in all:
		stage.world.add_child(b)
		b.set_process(false)
		b.position = Vector3(p.at.x, 0, p.at.y)
		b.turn_to(p.faces, true)
		b.loop(p.does)
		if p.face[0]:
			b.face(p.face[0], p.face[1])
		for i in 40:
			b.advance(1.0 / 15.0)
		folk.append(b)
		who[b] = p
	Stage.show_only(all[0], Stage.ABOVE if p.has("below") else Stage.BOTH)
	if p.has("below"):
		Stage.show_only(all[1], Stage.BELOW)
	if p.id == "clerk":
		# The floor shows an apron with nobody in it.
		for m: Node3D in all[0].find_children("*", "MeshInstance3D", true, false):
			Stage.show_only(m, Stage.BOTH if m.name.begins_with("apron") else Stage.ABOVE)
		stage.hero(all[0])
	if p.get("wants"):
		var place := counter.find_child("serve_%d" % served, true, false) as Node3D
		served += 1
		var g := load_model("products", p.wants)
		place.add_child(g)
	return all


## Everybody who is there, for the floor: x, z, height, half width.
func standing() -> Array:
	var out := []
	for b: Body in folk:
		if b.visible and not b.truth:
			out.append(Vector4(b.position.x, b.position.z, who[b].tall, who[b].half))
	return out


func lay(pattern: String, tier := -1) -> void:
	stage.floor_look(pattern, FLOORS[pattern][0], FLOORS[pattern][1] if tier < 0 else tier)


## The floor as the rules themselves make it, with their own feet, mop and water.
##   guests   how many have walked through since it was last mopped
##   mopped   how long ago the mop went from the door to the counter and past the fridges
func grime(guests: int, mopped := 0.15) -> void:
	var g := Grime.new(W, D)
	var r := Rng.new(5)
	var all: Array = Data.SPECIES_IDS
	for i in guests:
		var kind := Data.SPECIES[all[i % all.size()]].print if i % 3 == 0 else "shoe"
		var x := r.range(3.6, 4.8)
		walk(g, kind, [Vector2(x, 0.1), Vector2(r.range(3.4, 7.6), r.range(1.6, 2.0)), Vector2(r.range(3.4, 8.4), r.range(3.4, 7.2)), Vector2(2.5, r.range(1.6, 5.4)), Vector2(x, 0.1)], 1.0 if kind == "wet" or kind == "frost" else 0.9, r)
	for leg: Array in MOPPED if mopped >= 0.0 else []:
		var d: Vector2 = leg[1] - leg[0]
		for i in 30:
			var p: Vector2 = leg[0] + d * i / 29.0
			g.mop(p.x, p.y, 0.55, 0.2)
			stage.mop(Vector3(p.x, 0, p.y), atan2(d.x, d.y))
	g.dry(mopped * 10.0, 10.0)
	# A few people have been in since.
	for i in 3:
		walk(g, "shoe", [Vector2(4.2, 0.1), [Vector2(4.6, 6.0), Vector2(2.6, 3.4), Vector2(6.3, 1.6)][i]], 0.5, r)
	walk(g, "dust", [Vector2(3.9, 0.1), Vector2(3.4, 1.7), Vector2(2.7, 1.9)], 0.6, r)
	walk(g, "wet", [Vector2(4.4, 0.1), Vector2(5.4, 1.5), Vector2(6.3, 1.4)], 1.0, r)
	g.settle()
	stage.set_grime(g.data, g.w, g.h)


## Everybody's feet side by side on a clean dry floor, muddier to the left.
func feet() -> void:
	var g := Grime.new(W, D)
	var r := Rng.new(5)
	var z := 1.0
	for kind: String in Data.MASKS:
		walk(g, kind, [Vector2(3.0, z), Vector2(8.6, z)], 1.0, r)
		z += 0.72
	stage.set_grime(g.data, g.w, g.h)


static func walk(g: Grime, kind: String, path: Array, mud: float, r: Rng) -> void:
	var step: float = Data.GAIT[kind].step
	var left := false
	for i in path.size() - 1:
		var d: Vector2 = path[i + 1] - path[i]
		for k in int(d.length() / step):
			var p: Vector2 = path[i] + d.normalized() * step * k
			left = not left
			g.stamp(kind, p.x, p.y, atan2(d.x, d.y) + r.range(-0.08, 0.08), left, mud)
			mud = maxf(0.1, mud * 0.962)



## Fill a place, as it is some way into the evening. The card that says it has sold out shows
## only when it has.
func stock(n: Node3D, place: int, id: String) -> void:
	for e in n.find_children("empty_%d" % place, "", true, false):
		e.visible = id == ""
	if id == "":
		return
	for s in n.find_children("slot_%d_*" % place, "", true, false):
		var j := int(String(s.name).get_slice("_", 2))
		if j >= 5 and place == 0 or j >= 6:
			continue
		# Every other one is the second copy, where there is one: no two alike side by side.
		var g := load_model("products", id + "_b" if j % 2 and FileAccess.file_exists(ROOT + "products/%s_b.glb" % id) else id)
		s.add_child(g)
		goods.append(g)
		g.rotation.y = (j % 3) * 0.1 - 0.1


func put(group: String, id: String, at: Vector3, turn := 0.0) -> Node3D:
	var n := load_model(group, id)
	n.position = at
	n.rotation.y = deg_to_rad(turn)
	stage.world.add_child(n)
	return n


var _cache := {}

func load_model(group: String, id: String) -> Node3D:
	var key := group + "/" + id
	if not _cache.has(key):
		var real := ROOT + key + ".glb"
		var stand := ROOT + "stand_in/" + key + ".glb"
		var n: Node3D = null
		if FileAccess.file_exists(real):
			n = Viewer.model(ProjectSettings.globalize_path(real))
		elif FileAccess.file_exists(stand):
			n = Viewer.model(ProjectSettings.globalize_path(stand))
			stands.append(key)
		else:
			missing.append(key)
			n = MeshInstance3D.new()
			var b := BoxMesh.new()
			b.size = Vector3(0.5, 1.6 if group == "people" else 0.4, 0.5)
			n.mesh = b
		_cache[key] = n
	return _cache[key].duplicate()


# ------------------------------------------------------------------ pictures

## An ordinary early night again, whatever was looked at last.
func calm() -> void:
	stage.power(1.0)
	stage.dawn(0.0)
	stage.rain(1.0)
	stage.bus(4.1, 0.0)
	stage.close_up(0.0)
	for i in 6:
		stage.tube(i, 1.0)
	for n: Node3D in fittings + folk:
		n.visible = true
	for b: Body in folk:
		b.position = Vector3(who[b].at.x, 0, who[b].at.y)
		b.turn_to(who[b].faces, true)
	crowd = standing()
	stage._floor_mat.set_shader_parameter("thing_count", fittings.size() + 1)
	for n in extra:
		n.queue_free()
	extra.clear()
	bus.visible = false
	front.visible = false
	grime(0)
	stage.go(Stage.play(W, D))


func shoot(v: String, more := "") -> void:
	calm()
	front.visible = v == "title"
	match v:
		"night":
			pass
		"wide":
			stage.go({target = Vector3(4.3, 0.6, 1.6), view = 11.5})
			bus.visible = true
			stage.bus(4.1, 1.0)
		"counter":
			stage.go({target = Vector3(2.1, 0.7, 2.8), view = 4.4})
		"fridge":
			stage.go({target = Vector3(6.9, 0.7, 1.0), view = 4.4})
		"rack":
			stage.go({target = Vector3(6.0, 0.4, 3.9), view = 4.4})
		"mirror":
			stage.go({target = Vector3(3.1, 0.4, 2.9), view = 4.4})
			stage.close_up(1.0)
			folk[-1].visible = false
			crowd = standing()
		"clerk":
			stage.go({target = Vector3(3.5, 0.45, 4.6), view = 4.4})
			stage.close_up(1.0)
			folk[-1].visible = false
			folk[0].position = Vector3(3.5, 0, 4.5)
			folk[0].turn_to(0.75, true)
			crowd = standing()
		"street":
			stage.go({target = Vector3(5.0, 0.6, -1.6), view = 7.4})
			bus.visible = true
			stage.bus(4.1, 1.0)
		"dirty":
			grime(70, -1.0)
		"feet":
			feet()
			for n in fittings + folk:
				n.visible = false
			crowd = []
			stage._floor_mat.set_shader_parameter("thing_count", 1)
			stage.go({target = Vector3(5.8, 0.0, 3.6), view = 6.0})
		"dark":
			stage.power(0.0)
		"dawn":
			stage.dawn(1.0)
			stage.rain(0.0)
		"tubes":
			stage.tube(1, 0.0)
			stage.tube(2, 0.3)
			var l := put("fixtures", "lamp", Vector3(4.6, 0, 7.3))
			stage.lamp("lamp", l)
			extra.append(l)
		"title":
			stage.go(Stage.TITLE)
		_:
			push_error("bench: no view called %s" % v)
			return
	stage.set_people(crowd)
	# Two seconds to get into their poses. When looks are compared nobody stirs.
	for b: Body in folk:
		for i in 30 if compares.is_empty() else 1:
			b.advance(1.0 / 15.0)
	stage.shade.make()
	stage.clock = 12.0
	for i in 4:
		await RenderingServer.frame_post_draw
	var im := screen.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	if opt.drawn:
		im.resize(im.get_width() / stage.pixel, im.get_height() / stage.pixel, Image.INTERPOLATE_NEAREST)
	var path: String = Viewer.place(String(opt.out).replace("{view}", v + more))
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	if path.get_extension().to_lower() in ["jpg", "jpeg"]:
		im.save_jpg(path, 0.93)
	else:
		im.save_png(path)
	print("bench: %s, %dx%d, %s" % [path, im.get_width(), im.get_height(), numbers(im)])


## Middle brightness and how much of the picture is bright or dark: what the reference
## board measured other games by. Wanted: middle 45 to 65, 5 to 10% over 160, 20 to 35% under 20.
static func numbers(im: Image) -> String:
	var small: Image = im.duplicate()
	small.resize(480, 270, Image.INTERPOLATE_NEAREST)
	small.convert(Image.FORMAT_RGB8)
	var d := small.get_data()
	var hist := PackedInt32Array()
	hist.resize(256)
	for i in range(0, d.size(), 3):
		hist[int(d[i] * 0.2126 + d[i + 1] * 0.7152 + d[i + 2] * 0.0722)] += 1
	var n := d.size() / 3
	var mid := 0
	var sum := 0
	while sum < n / 2:
		sum += hist[mid]
		mid += 1
	var bright := 0
	var dark := 0
	for i in 256:
		if i > 160:
			bright += hist[i]
		if i < 20:
			dark += hist[i]
	return "middle %d, bright %.1f%%, dark %.1f%%" % [mid, 100.0 * bright / n, 100.0 * dark / n]


# ------------------------------------------------------------------ numbers

## The night going on: a tube flickers, people sway, the camera leans. Other programs share the
## machine and the card slows its clock when it has little to do, so every case is measured
## again and again in turn, a second at a time, and both the best tenth and the middle are told.
func perf() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	calm()
	bus.visible = true
	stage.bus(4.1, 1.0)
	print("perf: %s, %s" % [RenderingServer.get_video_adapter_name(), Engine.get_version_info().string])
	for vp in ports():
		RenderingServer.viewport_set_measure_render_time(vp, true)
	var street := func(): stage.go({target = Vector3(5.0, 0.6, -1.6), view = 7.4})
	# A late night: everybody has a coat and something in it. With these there are eight customers.
	var second: Body = folk[-1]
	var late: Array = []
	for i in 6:
		late += join({id = "moth", below = "moth", at = Vector2(2.7 + i % 3 * 1.9, 3.1 + i / 3 * 3.6), faces = 1.1 * i, does = "wait", face = ["", ""], tall = 1.9, half = 0.5})
	var one := func(): second.visible = false
	var eight := func(): for b in late: b.visible = true
	var cases := []
	for size: Vector2i in [Vector2i(1280, 720), Vector2i(1920, 1080), Vector2i(2560, 1440), Vector2i(3840, 2160)]:
		cases.append(["%dx%d one" % [size.x, size.y], func(): screen.size = size; one.call()])
		cases.append(["%dx%d eight" % [size.x, size.y], func(): screen.size = size; eight.call()])
	cases += [["quality 1 eight", func(): stage.quality(1); eight.call()], ["quality 0 eight", func(): stage.quality(0); eight.call()],
		["fine 1440 eight", func(): screen.size = Vector2i(2560, 1440); stage.pixels = Stage.FINE; eight.call()],
		["chunky eight", func(): stage.pixels = Stage.CHUNKY; eight.call()], ["street one", func(): street.call(); one.call()]]
	if opt.cost:
		var all := func(list: Array, on: bool): for n: Node3D in list: n.visible = on
		cases = [["everything", func(): pass], ["no goods", func(): all.call(goods, false)], ["no fittings", func(): all.call(fittings, false)],
			["nobody", func(): all.call(folk, false)], ["no shadows", func(): stage.lamps.shadows(0)], ["no weather", func(): stage.weather.visible = false],
			["no edges", func(): stage.ink_look.set_shader_parameter("shade", 0.0)]]
	if opt.only:
		var words: PackedStringArray = opt.only.split(",")
		cases = cases.filter(func(c): return Array(words).any(func(w): return w in c[0]))
	var got := {}
	for round in 4:
		for c in cases:
			screen.size = Vector2i(1920, 1080)
			stage.quality(2)
			stage.pixels = Stage.STANDARD
			stage.weather.visible = true
			for n: Node3D in goods + fittings + folk:
				n.visible = not n in late
			stage.go(Stage.play(W, D))
			c[1].call()
			crowd = standing()
			stage.shade.make()
			await burst(got.get_or_add(c[0], {}))
	for c in cases:
		var g: Dictionary = got[c[0]]
		for k: String in g:
			if k != "size":
				g[k].sort()
		var at := func(k: String, part: float) -> float: return g[k][int(g[k].size() * part)]
		var over: int = g.frame.filter(func(ms): return ms > 1000.0 / 60.0).size()
		var line := "perf: %-15s drawn %4dx%-4d frame %.1f to %.1f ms, %.1f%% over 16.7, worst of 100 %.0f  |  card %.2f to %.2f  |  processor %.2f to %.2f  |  poses %.2f to %.2f  | " % [
			c[0], g.size.x, g.size.y, at.call("frame", 0.1), at.call("frame", 0.5), 100.0 * over / g.frame.size(), at.call("frame", 0.99), at.call("card", 0.1), at.call("card", 0.5), at.call("cpu", 0.1), at.call("cpu", 0.5), at.call("poses", 0.1), at.call("poses", 0.5)]
		for p in PORTS:
			line += " %s %.2f/%.2f" % [p, at.call("card " + p, 0.1), at.call("cpu " + p, 0.1)]
			if at.call("draws " + p, 0.5):
				line += ", %d draws of %dk triangles + %d of %dk in shadows" % [at.call("draws " + p, 0.5), at.call("corners " + p, 0.5), at.call("shadow " + p, 0.5), at.call("shaded " + p, 0.5)]
			line += ";"
		print(line.trim_suffix(";"))
	var t := Time.get_ticks_usec()
	for i in 100:
		stage.set_people(crowd)
		stage._process(0.0)
	# What has holes cut into it cannot share its shadow with the rest and costs a draw a lamp.
	var alone := {}
	for m: MeshInstance3D in stage.world.find_children("*", "MeshInstance3D", true, false):
		if m.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON and m.is_visible_in_tree() and not folk.any(func(b): return b.is_ancestor_of(m)):
			alone[m.name] = alone.get(m.name, 0) + m.mesh.get_surface_count()
	print("perf: still things that throw a shadow of their own: ", alone)
	print("perf: the stage's own script takes %.2f ms a frame" % ((Time.get_ticks_usec() - t) / 100000.0))


const PORTS := ["mirror", "view", "colours", "screen"]

func ports() -> Array[RID]:
	return [stage._mirror.get_viewport_rid(), stage._view.get_viewport_rid(), stage._finish.get_viewport_rid(), screen.get_viewport_rid()]


## Fifty frames, after ten to settle. Milliseconds of the card, of this program's processor
## time for drawing, and what was drawn, for each of the four pictures a frame is made of.
func burst(into: Dictionary) -> void:
	var last := 0
	for i in 60:
		stage.tube(1, 0.5 + 0.5 * sin(i * 0.3))
		stage.follow(Vector3(4.2 + sin(i * 0.05), 0.6, 3.4))
		var t := Time.get_ticks_usec()
		for b: Body in folk:
			if b.visible:
				b.position.x += cos(i * 0.05) * 0.01
				b.advance(1.0 / 60.0)
		var moving := Time.get_ticks_usec() - t
		stage.set_people(crowd)
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_usec()
		if i >= 10:
			var row := {frame = (now - last) / 1000.0, card = 0.0, cpu = RenderingServer.get_frame_setup_time_cpu(), poses = moving / 1000.0, setup = RenderingServer.get_frame_setup_time_cpu()}
			var k := 0
			for vp in ports():
				var p: String = PORTS[k]
				row["card " + p] = RenderingServer.viewport_get_measured_render_time_gpu(vp)
				row["cpu " + p] = RenderingServer.viewport_get_measured_render_time_cpu(vp)
				row["draws " + p] = RenderingServer.viewport_get_render_info(vp, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)
				row["shadow " + p] = RenderingServer.viewport_get_render_info(vp, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)
				row["corners " + p] = RenderingServer.viewport_get_render_info(vp, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000.0
				row["shaded " + p] = RenderingServer.viewport_get_render_info(vp, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000.0
				row.card += row["card " + p]
				row.cpu += row["cpu " + p]
				k += 1
			for key: String in row:
				into.get_or_add(key, []).append(row[key])
		last = now
	into.size = stage.drawn


# ------------------------------------------------------------------ is it steady

func check() -> void:
	stage.go(Stage.play(W, D))
	bus.visible = false
	front.visible = false
	for s: Vector2i in SIZES if not opt.still else []:
		screen.size = s
		var said := []
		for p in [Stage.FINE, Stage.STANDARD, Stage.CHUNKY]:
			stage.pixels = p
			stage.follow(Vector3(5.03, 0.7, 2.9))
			for i in 4:
				await RenderingServer.frame_post_draw
			var k := stage.pixel
			var im := screen.get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			var from := Vector2i(posmod(int(stage._corner.x), k), posmod(int(stage._corner.y), k))
			var whole := (s - from) / k
			var cut := im.get_region(Rect2i(from, whole * k))
			var again: Image = cut.duplicate()
			again.resize(whole.x, whole.y, Image.INTERPOLATE_NEAREST)
			again.resize(whole.x * k, whole.y * k, Image.INTERPOLATE_NEAREST)
			var square: bool = cut.compute_image_metrics(again, false).max == 0.0
			var covers := stage._corner.x <= 0 and stage._corner.y <= 0 and stage._corner.x + stage.drawn.x * k >= s.x and stage._corner.y + stage.drawn.y * k >= s.y
			said.append("%dx %d lines %s%s" % [k, roundi(float(s.y) / k), "square" if square else "NOT SQUARE", "" if covers else " BUT DOES NOT COVER"])
		print("check: %dx%d  %s" % [s.x, s.y, ",  ".join(said)])
	stage.pixels = Stage.STANDARD
	screen.size = Vector2i(1920, 1080)
	Engine.time_scale = 0.0
	# Slide the camera in steps of no particular size, with time standing still, and see how
	# many pixels are different from the same place a step earlier.
	var before: Image = null
	var was := Vector2()
	var worst := 0.0
	var sum := 0.0
	for i in 12:
		stage._pan = Vector2(i * 7.37, i * 2.61)
		stage._pan_goal = stage._pan
		var now := await drawing()
		if opt.out != "":
			now.save_png(String(opt.out).replace("{view}", "slide_%02d" % i))
		if before:
			var d := Vector2i(stage._shift - was)
			var changed := differ(before, now, Vector2i(d.x, -d.y))
			worst = maxf(worst, changed)
			sum += changed / 11.0
		before = now
		was = stage._shift
	print("check: sliding the camera changes %.2f%% of the pixels a step, %.2f%% at worst" % [sum, worst])
	# Does the floor show people where they are now, or where they were a frame ago?
	stage._pan = Vector2()
	stage._pan_goal = Vector2()
	await drawing()
	var late := 0.0
	for i in 5:
		for n in folk:
			n.position.x += 0.11
		var first := await drawing(1)
		var settled := await drawing(3)
		late = maxf(late, differ(first, settled, Vector2i.ZERO))
		if opt.out != "":
			first.save_png(String(opt.out).replace("{view}", "first"))
			settled.save_png(String(opt.out).replace("{view}", "settled"))
	print("check: %.3f%% of the picture is a frame late when people move" % late)


## Only the floor may say what somebody is. So the same coat in the same place, once as somebody
## ordinary and once with a moth in it, has to be the same picture to the pixel, whatever the
## light: with the floor taken away, and with one so dirty that it shows nothing.
func tells() -> void:
	calm()
	Engine.time_scale = 0.0
	stage.rain(0.0)
	stage.go({target = Vector3(4.4, 0.9, 3.6), view = 7.0})
	var coat: Body = folk[-1]
	var inside: Body = folk.filter(func(b): return b.truth)[0]
	for b in folk:
		b.visible = b == coat
	var filth := PackedByteArray()
	filth.resize(W * D * 16 * 16 * 2)
	for i in range(0, filth.size(), 2):
		filth[i] = 255
	stage.set_grime(filth, W * 16, D * 16)
	for bare in [true, false]:
		stage._floor.visible = not bare
		for light in ["night", "power cut", "morning"]:
			stage.power(0.0 if light == "power cut" else 1.0)
			stage.dawn(1.0 if light == "morning" else 0.0)
			var most := 0.0
			for at in [Vector2(4.35, 5.9), Vector2(2.6, 1.9), Vector2(6.6, 1.5)]:
				coat.position = Vector3(at.x, 0, at.y)
				inside.position = coat.position
				inside.visible = false
				Stage.show_only(coat, Stage.BOTH)
				stage.set_people([Vector4(at.x, at.y, 1.66, 0.3)])
				var plain := await drawing()
				inside.visible = true
				Stage.show_only(coat, Stage.ABOVE)
				stage.set_people([Vector4(at.x, at.y, 1.9, 0.5)])
				var secret := await drawing()
				var d := differ(plain, secret, Vector2i.ZERO)
				if d > most and opt.out != "":
					plain.save_png(String(opt.out).replace("{view}", "plain"))
					secret.save_png(String(opt.out).replace("{view}", "secret"))
				most = maxf(most, d)
			print("secret: %s, %s: %.3f%% of the picture %s" % [light, "without a floor" if bare else "on a filthy floor", most, "TELLS" if most > 0.0 else "tells"])
	stage._floor.visible = true
	Engine.time_scale = 1.0
	calm()


func drawing(frames := 3) -> Image:
	for i in frames:
		await RenderingServer.frame_post_draw
	var im := stage._finish.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	return im


## How much of two pictures is different, in percent, when the second has slid by d pixels.
func differ(a: Image, b: Image, d: Vector2i) -> float:
	var size := a.get_size() - Vector2i(absi(d.x), absi(d.y))
	var pa := a.get_region(Rect2i(Vector2i(maxi(d.x, 0), maxi(d.y, 0)), size)).get_data()
	var pb := b.get_region(Rect2i(Vector2i(maxi(-d.x, 0), maxi(-d.y, 0)), size)).get_data()
	var n := 0
	for i in range(0, pa.size(), 3):
		if pa[i] != pb[i] or pa[i + 1] != pb[i + 1] or pa[i + 2] != pb[i + 2]:
			n += 1
	return 300.0 * n / pa.size()
