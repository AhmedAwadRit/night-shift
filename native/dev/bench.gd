extends Node
# The shop on an early night, always the same, to judge the picture by.
#
#   python tools/native/gd.py shot res://dev/bench.tscn --view night --out night.png
#
#   --view NAME   night     as docs/night.jpg is framed
#                 wide      a step further back, street and bus
#                 counter, fridge, rack    closer, where things are bought
#                 mirror    a customer's reflection, as when first seen
#                 street    out of the shopfront
#                 dirty     an hour without a mop
#                 dark      a power cut
#                 dawn      the end of the night
#                 title     the title screen's camera, from the pavement
#                 Say it again for more; {view} in --out becomes the name
#   --out FILE    .png or .jpg
#   --size WxH    the window (1920x1080)
#   --drawn       save the 540-line drawing instead of the enlarged screen
#   --pixels fine|standard|chunky
#   --quality 0 to 2
#   --perf        frame times at several window sizes instead of pictures
#   --set name=value   any setting of the screen or ink shader, to compare looks
#   --floor NAME --tier N   another floor
#
# Every model is taken from assets/models/<group>/<id>.glb if it is there, else from
# assets/models/stand_in (copies of the browser version's own), else a plain shape.

const Viewer := preload("res://dev/viewer.gd")
const ROOT := "res://assets/models/"
const W := 9
const D := 8

## id, tile x, tile z, tiles wide, turn, what is on it
const FITTINGS := [
	["coffee", 0, 0, 1, 0, []],
	["fridge", 7, 0, 1, 0, ["sandwich"]],
	["fridge", 8, 0, 1, 0, ["water"]],
	["rack", 5, 2, 2, 0, ["socks", "bulb"]],
	["rack", 5, 4, 2, 0, ["newspaper", "painkillers"]],
	["plant", 8, 7, 1, 0, []],
]
const PAINT := {coffee = "#6b7678", fridge = "#8fc3aa", rack = "#7d8a80", plant = "#2f7337"}
const GLOW := {fridge = Color(0.16, 0.24, 0.3), coffee = Color(0.05, 0.03, 0.01)}

## who, seen in the floor as, x, z, heading, height, half width, holding
const PEOPLE := [
	["clerk", "clerk", 0.62, 3.1, 1.57, 1.6, 0.3, ""],
	["moth", "moth", 2.6, 1.9, -1.5, 1.9, 0.5, "bulb"],
	["person_2", "", 2.6, 3.5, -1.4, 1.62, 0.3, "newspaper"],
	["person_5", "", 4.6, 6.0, 0.5, 1.66, 0.3, ""],
	["reservoir", "reservoir", 6.3, 1.2, 2.9, 1.85, 0.42, ""],
	["person_7", "", 6.4, -1.7, 0.4, 1.7, 0.3, ""],
]

var stage := Stage.new()
var screen := SubViewport.new()
var opt := {out = "", size = "1920x1080", drawn = false, pixels = "standard", quality = 2, perf = false, floor = "lino", tier = 0}
var views: Array[String] = []
var sets: Array[String] = []
var missing: Array[String] = []
var stands: Array[String] = []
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
			"drawn", "perf":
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
	if views.is_empty():
		views = ["night"]
	get_window().size = Vector2i(64, 64)
	var wh: PackedStringArray = opt.size.split("x")
	screen.size = Vector2i(int(wh[0]), int(wh[1]))
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	screen.add_child(stage)
	stage.pixels = {fine = Stage.FINE, standard = Stage.STANDARD, chunky = Stage.CHUNKY}[opt.pixels]
	stage.quality(opt.quality)
	build()
	for s in sets:
		var kv := s.split("=")
		for m: ShaderMaterial in [stage.screen_look, stage.ink_look]:
			m.set_shader_parameter(kv[0], float(kv[1]))
	stage.settle()
	if opt.perf:
		await perf()
	else:
		for v in views:
			await shoot(v)
	print("bench: stand-ins used: %s" % ", ".join(stands) if stands else "bench: every model is a real one")
	if missing:
		print("bench: nothing at all for: %s" % ", ".join(missing))
	Viewer.leave()


func _exit_tree() -> void:
	for n: Node in _cache.values():
		n.free()


# ------------------------------------------------------------------ the shop

func build() -> void:
	stage.room(W, D)
	stage.floor_look(opt.floor, {lino = ["#b7b594", "#a4a98b", "#6f745f"], checker = ["#dfe3d2", "#3f7a68", "#a9b5a2"], octagon = ["#e6e6da", "#2c5f52", "#9fb0a2"], cross = ["#e2e5d6", "#2f8a78", "#e0a638"], terrazzo = ["#dfe2d8", "#4f8a78", "#c8713f"], rosette = ["#ecebdc", "#1f6f86", "#e8b52e"], wave = ["#e9e8df", "#22282c", "#8e928e"], marble = ["#eef0ea", "#cdd6d0", "#7f918a"]}[opt.floor], opt.tier)
	put("shop", "shell_9x8", Vector3.ZERO)
	front = put("shop", "shell_front", Vector3.ZERO)
	put("street", "stop", Vector3.ZERO)
	bus = put("street", "bus", Vector3(4.1, 0, -4.55))
	var solids := [{from = Vector3(1.05, 0, 1.0), to = Vector3(1.92, 1.0, 6.0), paint = Color("#c8553d").srgb_to_linear()}]
	for f in FITTINGS:
		var n := put("fixtures", f[0], Vector3(f[1] + f[3] / 2.0, 0, f[2] + 0.5), f[4])
		var goods: Array = f[5]
		for s in goods.size():
			stock(n, s, goods[s])
		if Stage.Lamps.KINDS.has(f[0]):
			stage.lamp(f[0], n)
		var b := Viewer.box_of(n)
		solids.append({from = b.position, to = b.end, paint = Color(PAINT.get(f[0], "#6b7678")).srgb_to_linear(), glow = GLOW.get(f[0], Color.BLACK)})
	var till := Node3D.new()
	till.position = Vector3(1.45, 1.05, 1.42)
	stage.world.add_child(till)
	stage.lamp("till", till)
	stage.furnish(solids)
	var who := []
	for p in PEOPLE:
		var at := Vector3(p[2], 0, p[3])
		var up := put("people", p[0], at, rad_to_deg(p[4]))
		var hand := ""
		if p[1] != "":
			var low := put("creatures", p[1], at, rad_to_deg(p[4]))
			Stage.show_only(low, Stage.BELOW)
			Stage.show_only(up, Stage.ABOVE)
		if p[7] != "":
			var g := put("products", p[7], at + Vector3(sin(p[4]), 0, cos(p[4])) * 0.4 + Vector3.UP * 0.85, rad_to_deg(p[4]))
			g.scale = Vector3.ONE * 0.9
		if p[0] == "clerk":
			stage.hero(up)
		who.append(Vector4(p[2], p[3], p[5], p[6]))
	stage.set_people(who)
	grime(0.0)


func grime(dirt: float) -> void:
	var c := 16
	var g := PackedByteArray()
	g.resize(W * c * D * c * 2)
	var n := FastNoiseLite.new()
	n.seed = 4
	n.frequency = 0.045
	for y in D * c:
		for x in W * c:
			var p := Vector2(x + 0.5, y + 0.5) / c
			var i := (y * W * c + x) * 2
			# The mop has been from the door to the till, and across in front of the fridges.
			var path := minf(line(p, Vector2(4.2, 0.4), Vector2(3.0, 2.6)), line(p, Vector2(3.0, 2.6), Vector2(3.1, 6.6)))
			path = minf(path, line(p, Vector2(4.2, 1.2), Vector2(8.3, 1.5)))
			var wet := 1.0 - smoothstep(0.5, 0.8, path)
			var tracks := maxf(0.0, n.get_noise_2d(x * 1.0, y * 1.0) * 0.5 + 0.5)
			var d := dirt * smoothstep(0.3, 0.75, tracks + (0.25 if p.distance_to(Vector2(4.2, 0.3)) < 1.6 else 0.0))
			d += (0.18 + 0.5 * dirt) * smoothstep(0.58, 0.8, tracks) * smoothstep(0.6, 1.1, path)
			g[i] = int(clampf(d, 0.0, 1.0) * 255.0)
			g[i + 1] = int(wet * 255.0 * (1.0 - smoothstep(0.0, 1.0, dirt)))
	stage.set_grime(g, W * c, D * c)
	for leg in [[Vector2(4.2, 0.4), Vector2(3.0, 2.6)], [Vector2(3.0, 2.6), Vector2(3.1, 6.6)], [Vector2(4.2, 1.2), Vector2(8.3, 1.5)]]:
		var d2: Vector2 = leg[1] - leg[0]
		for i in 13:
			var q: Vector2 = leg[0] + d2 * i / 12.0
			stage.mop(Vector3(q.x, 0, q.y), atan2(d2.x, d2.y))


static func line(p: Vector2, a: Vector2, b: Vector2) -> float:
	return p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, b))


func stock(n: Node3D, place: int, id: String) -> void:
	for s in n.find_children("slot_%d_*" % place, "", true, false):
		var j := int(String(s.name).get_slice("_", 2))
		if j >= 5 and place == 0 or j >= 6:
			continue
		var g := load_model("products", id)
		s.add_child(g)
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

func shoot(v: String) -> void:
	stage.power(1.0)
	stage.dawn(0.0)
	stage.bus(4.1, 0.0)
	stage.close_up(0.0)
	bus.visible = false
	front.visible = v == "title"
	grime(0.0)
	stage.go(Stage.play(W, D))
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
		"street":
			stage.go({target = Vector3(5.0, 0.6, -1.6), view = 7.4})
			bus.visible = true
			stage.bus(4.1, 1.0)
		"dirty":
			grime(0.85)
		"dark":
			stage.power(0.0)
		"dawn":
			stage.dawn(1.0)
		"title":
			stage.go(Stage.TITLE)
		_:
			push_error("bench: no view called %s" % v)
			return
	stage.clock = 12.0
	for i in 4:
		await RenderingServer.frame_post_draw
	var im := screen.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	if opt.drawn:
		im.resize(im.get_width() / stage.pixel, im.get_height() / stage.pixel, Image.INTERPOLATE_NEAREST)
	var path: String = Viewer.place(String(opt.out).replace("{view}", v))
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

func perf() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	bus.visible = true
	front.visible = false
	stage.bus(4.1, 1.0)
	stage.go(Stage.play(W, D))
	for vp: RID in [stage._view.get_viewport_rid(), stage._mirror.get_viewport_rid(), screen.get_viewport_rid()]:
		RenderingServer.viewport_set_measure_render_time(vp, true)
	for s: Vector2i in [Vector2i(1280, 720), Vector2i(1920, 1080), Vector2i(2560, 1440), Vector2i(3840, 2160)]:
		screen.size = s
		for i in 30:
			await RenderingServer.frame_post_draw
		var times: Array[float] = []
		var sums := [0.0, 0.0, 0.0]
		var last := Time.get_ticks_usec()
		for i in 240:
			stage.lamps.levels[1] = 0.5 + 0.5 * sin(i * 0.3)
			await RenderingServer.frame_post_draw
			var now := Time.get_ticks_usec()
			times.append((now - last) / 1000.0)
			last = now
			sums[0] += RenderingServer.viewport_get_measured_render_time_gpu(stage._mirror.get_viewport_rid())
			sums[1] += RenderingServer.viewport_get_measured_render_time_gpu(stage._view.get_viewport_rid())
			sums[2] += RenderingServer.viewport_get_measured_render_time_gpu(screen.get_viewport_rid())
		times.sort()
		var mean := 0.0
		for t in times:
			mean += t / times.size()
		print("perf: %dx%d drawn %dx%d  frame %.2f ms mean, %.2f at worst of 100, %.2f worst  |  card: mirror %.2f, view %.2f, screen %.2f ms" % [s.x, s.y, stage.drawn.x, stage.drawn.y, mean, times[int(times.size() * 0.99)], times[-1], sums[0] / 240, sums[1] / 240, sums[2] / 240])
	print("perf: %d things drawn, %d triangles" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
