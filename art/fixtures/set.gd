extends Node
# The fittings standing together in the shop, stocked, with people at the counter: to judge
# them as one room and in every state they have. It also shows how the parts are meant to be used.
#
#   python tools/native/gd.py shot C:/.../art/fixtures/set.tscn --view night --out night.png
#
#   --view NAME   night      the play camera
#                 counter, till, shelves, rack, fridge, stock     closer
#                 sold       every other place sold out
#                 open       a fridge door open and the till's drawer out
#                 lost       under the counter, from where only the clerk goes
#                 flap       the counter with the flap, up
#                 seven      the biggest shop's counter with its flap down, from where it is seen
#                 turned     racks and fridges the other ways round
#                 dark       a power cut
#                 colours    the counter in each of the player's colours, one picture each
#                 Say it again for more; {view} in --out becomes the name
#   --big         from where the camera stands in the two bigger shops: further back. Whatever
#                 has to be read must be read from there too
#   --trial       models from review/, where the scripts put them without `ship`, if there are any
#   --drawn       one picture pixel for one drawn pixel

const Viewer := preload("res://dev/viewer.gd")
const ROOT := "res://assets/models/"
const VIEWS := {
	night = {}, sold = {}, dark = {}, flap = {}, seven = {}, turned = {},
	counter = {target = Vector3(2.1, 0.7, 2.8), view = 4.4},
	till = {target = Vector3(1.55, 0.95, 2.2), view = 2.9},
	shelves = {target = Vector3(0.5, 1.55, 2.9), view = 4.4},
	rack = {target = Vector3(6.0, 0.4, 3.9), view = 4.4},
	fridge = {target = Vector3(6.9, 0.7, 1.0), view = 4.4},
	stock = {target = Vector3(6.0, 0.45, 6.1), view = 4.4},
	open = {target = Vector3(4.6, 0.7, 2.0), view = 7.0},
	lost = {target = Vector3(1.2, 0.5, 4.4), yaw = -74.0, pitch = 26.0, view = 3.4},
}
## Three by five, a bit a dot, for the till's display. A full stop is one dot wide.
const FIGURES := {"0": 0x7B6F, "1": 0x2C97, "4": 0x5BC9, "5": 0x79CF, "8": 0x7BEF, ".": 0x0001}
const WALL := [["birdseed", "fishflakes"], ["coffee", "coffee"], ["batteries", "glue"]]

## What the player may paint the counter: COUNTERS in data/style.json.
const COLOURS := ["#c8553d", "#2f7a66", "#2f5f86", "#d9a441", "#7a4a8a", "#5b6266", "#a86f38", "#d47a92"]

var stage: Stage
var screen := SubViewport.new()
var views: Array[String] = []
var out := ""
var paint := ""
var drawn := false
var big := false
var trial := false
var shell: Node3D
var counter: Node3D
var wall: Array[Node3D] = []
var things: Array[Node3D] = []
var solids := []
var seen := {}


func _init() -> void:
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	for i in a.size():
		match a[i]:
			"--view": views.append(a[i + 1])
			"--out": out = a[i + 1]
			"--drawn": drawn = true
			"--big": big = true
			"--trial": trial = true
	get_window().size = Vector2i(64, 64)
	screen.size = Vector2i(1920, 1080)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	for v in views:
		if v == "colours":
			for c in COLOURS:
				paint = c
				await shoot("counter")
			paint = ""
		else:
			await shoot(v)
	Viewer.leave()


func build(v: String) -> void:
	if stage:
		stage.free()
	stage = Stage.new()
	screen.add_child(stage)
	stage.room(9, 8)
	stage.floor_look("lino", ["#b7b594", "#a4a98b", "#6f745f"], 1)
	wall.clear()
	things.clear()
	seen.clear()
	solids = [{from = Vector3(1.05, 0, 1.0), to = Vector3(1.92, 1.0, 6.0), paint = Color("#8fc3aa").srgb_to_linear()}]
	shell = put("shop/shell_9x8", Vector3.ZERO)
	# The browser version's own counter and posters, out of the stand-in shell.
	cut(shell, AABB(Vector3(0.9, -0.01, 0.9), Vector3(1.3, 2.0, 5.3)))
	cut(shell, AABB(Vector3(0.005, 1.0, 0.95), Vector3(0.6, 1.65, 3.5)))

	# The counter. Its origin is the middle of its footprint; it is never turned.
	var id: String = {flap = "counter_flap", seven = "counter_7_flap"}.get(v, "counter")
	counter = put("fixtures/" + id, Vector3(1.5, 0, 4.5 if v == "seven" else 3.5))
	stage.lamp("counter", counter)
	if v == "flap":
		part(counter, "flap").rotation.x = deg_to_rad(92)
	if paint:
		tint(counter, Color(paint))
	price(counter, "184.50")
	hold(part(counter, "serve_0"), "bulb")

	# The wall behind the till. Each unit shows its own things and hides its neighbours'.
	for i in 3:
		var b := put("fixtures/backbar", Vector3(0, 0, 1.6 + 1.12 * i))
		for k in 3:
			part(b, "unit_%d" % k).visible = k == i
		stage.lamp("counter", b).light_color = Color("#ffc98a")
		wall.append(b)
		stock(b, 0, WALL[i], 90)

	var turn: Array = [90, -90, 180, 90] if v == "turned" else [0, 0, 0, 0]
	for f in [["fridge", Vector3(7.5, 0, 0.5), ["sandwich"], turn[0]], ["fridge", Vector3(8.5, 0, 0.5), ["water"], turn[1]],
			["rack", Vector3(6, 0, 2.5), ["socks", "bulb"], turn[2]], ["rack", Vector3(6, 0, 4.5), ["newspaper", "painkillers"], turn[3]]]:
		var n := put("fixtures/" + f[0], f[1], f[3])
		things.append(n)
		for p in f[2].size():
			stock(n, p, [f[2][p]])
		var b := Viewer.box_of(n)
		solids.append({from = b.position, to = b.end, paint = Color("#7d8a80").srgb_to_linear(), glow = Color(0.16, 0.24, 0.3) if f[0] == "fridge" else Color.BLACK})
		if f[0] == "fridge":
			stage.lamp("fridge", n)

	# Empty until a product runs out.
	var i := 0
	for n in things + wall:
		for e in n.find_children("empty_*", "", true, false):
			e.visible = v == "sold" and i % 2 == 0
			i += 1
			for s in n.find_children("slot_%s_*" % String(e.name).get_slice("_", 1), "", true, false):
				for g in s.get_children():
					g.visible = not e.visible

	if v == "open":
		part(things[0], "door").rotation.y = deg_to_rad(-95)
		var d := part(counter, "drawer")
		d.position += d.transform.basis.z * 0.24

	# Stock: a loaded trolley, one left with an empty crate on it, and a full crate.
	var t := put("fixtures/trolley", Vector3(7.0, 0, 6.35), 35)
	things.append(t)
	crate(part(t, "crate_0"), false)
	t = put("fixtures/trolley", Vector3(4.55, 0, 6.6), 208)
	things.append(t)
	crate(part(t, "crate_0"), true)
	crate(part(t, "crate_1"), true)
	part(t, "tag").rotation.z = 0.14
	var floor_ := Node3D.new()
	floor_.position = Vector3(5.8, 0, 7.0)
	floor_.rotation.y = 1.36
	stage.world.add_child(floor_)
	things.append(floor_)
	crate(floor_, true)

	# Somebody at every place, so that whatever hides a customer or the clerk's hands is seen.
	var who := []
	for p in [["moth", 2.55, 1.8, -90], ["person_2", 2.55, 3.3, -90], ["person_5", 2.55, 4.8, -90], ["clerk", 0.62, 3.3, 90]]:
		var n := put("people/" + p[0], Vector3(p[1], 0, p[2]), p[3])
		things.append(n)
		who.append(Vector4(p[1], p[2], 1.7, 0.3))
		if p[0] == "clerk":
			stage.hero(n)
	stage.set_people(who)
	if v == "lost":
		shell.visible = false
		for b in wall:
			b.visible = false
	stage.furnish(solids)
	stage.settle()


func shoot(v: String) -> void:
	build(v)
	stage.power(0.0 if v == "dark" else 1.0)
	var wet := PackedByteArray()
	wet.resize(9 * 8 * 512)
	for i in range(1, wet.size(), 2):
		wet[i] = 90
	stage.set_grime(wet, 144, 128)
	stage.go(Stage.play(11, 10) if big or v == "seven" else Stage.play(9, 8))
	stage.go(VIEWS[v])
	stage.clock = 12.0
	for i in 5:
		await RenderingServer.frame_post_draw
	var im := screen.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	if drawn:
		im.resize(im.get_width() / stage.pixel, im.get_height() / stage.pixel, Image.INTERPOLATE_NEAREST)
	var path: String = Viewer.place(out.replace("{view}", v + paint.replace("#", "_")))
	if path.get_extension() == "jpg":
		im.save_jpg(path, 0.93)
	else:
		im.save_png(path)
	print("set: ", path)


# ------------------------------------------------------------------ how things are used

## A part by its name. (find_child leaves out nodes nobody owns, and a loaded model's are such.)
static func part(n: Node, id: String) -> Node3D:
	return n.find_child(id, true, false)


## The real model if it exists, else the browser version's.
func model(id: String) -> Node3D:
	var own: String = get_script().resource_path.get_base_dir() + "/review/" + id.get_file() + ".glb"
	for p in ([own] if trial and id.begins_with("fixtures/") else []) + [ROOT + id + ".glb", ROOT + "stand_in/" + id + ".glb"]:
		if FileAccess.file_exists(p):
			return Viewer.model(ProjectSettings.globalize_path(p))
	push_error("set: no model called " + id)
	return Node3D.new()


func put(id: String, at: Vector3, turn := 0.0) -> Node3D:
	var n := model(id)
	n.position = at
	n.rotation.y = deg_to_rad(turn)
	stage.world.add_child(n)
	# Jokes are only funny once: the second rack does without.
	for o in n.find_children("once_*", "", true, false):
		o.visible = not seen.has(id)
	for o in n.find_children("some_*", "", true, false):
		o.visible = seen.get(id, 0) % 2 == 0
	seen[id] = seen.get(id, 0) + 1
	return n


func hold(on: Node3D, product: String, turn := 0.0) -> void:
	var g := model("products/" + product)
	g.rotation.y = deg_to_rad(turn)
	on.add_child(g)


## Money on the customers' display, and what is light in the picture shines. No dot may be
## smaller than a pixel, or figures fall to pieces: 23 by 8 of them for every size of shop.
func price(n: Node3D, words: String) -> void:
	var im := Image.create_empty(23, 8, false, Image.FORMAT_RGB8)
	im.fill(Color("#05201c"))
	var x := 22
	for i in range(words.length() - 1, -1, -1):
		var w := 1 if words[i] == "." else 3
		x -= w
		for b in 15:
			if b % 3 >= 3 - w and FIGURES[words[i]] >> (14 - b) & 1:
				im.set_pixel(x + b % 3 - 3 + w, 2 + b / 3, Color("#8dfcc0"))
		x -= 1
	var m: Material = (part(n, "screen") as MeshInstance3D).mesh.surface_get_material(0)
	for k in ["albedo_texture", "emission_texture"]:
		m.set_shader_parameter(k, ImageTexture.create_from_image(im))


## Three quarters full, as a shelf mostly is.
func stock(n: Node3D, place: int, goods: Array, turn := 0.0) -> void:
	var s := n.find_children("slot_%d_*" % place, "", true, false)
	for j in s.size():
		if j % 4 != 3:
			hold(s[j], goods[j * goods.size() / s.size()], turn + (j % 3) * 6 - 6)


func crate(on: Node3D, full: bool) -> void:
	var c := model("fixtures/crate")
	part(c, "crate_goods").visible = full
	c.rotation.y = 0.04 if full else -0.06
	on.add_child(c)


func tint(n: Node, c: Color) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for s in m.mesh.get_surface_count():
			var k: Material = m.mesh.surface_get_material(s)
			if k.resource_name == "tint_panel":
				k.set_shader_parameter("albedo", c)


## Leave out whatever part of a mesh has its middle in this box.
func cut(n: Node3D, box: AABB) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var fresh := ArrayMesh.new()
		for s in m.mesh.get_surface_count():
			var a: Array = m.mesh.surface_get_arrays(s)
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] else PackedInt32Array(range(v.size()))
			var keep := PackedInt32Array()
			for i in range(0, idx.size(), 3):
				if not box.has_point(m.global_transform * ((v[idx[i]] + v[idx[i + 1]] + v[idx[i + 2]]) / 3.0)):
					keep.append_array([idx[i], idx[i + 1], idx[i + 2]])
			if keep.size():
				a[Mesh.ARRAY_INDEX] = keep
				fresh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
				fresh.surface_set_material(fresh.get_surface_count() - 1, m.mesh.surface_get_material(s))
		m.mesh = fresh
