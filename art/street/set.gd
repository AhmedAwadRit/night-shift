extends Node
# The street by itself in the game's own light, for looking after every change. No people, no rules.
#
#   python tools/native/gd.py shot <repository>/art/street/set.tscn --view play --view road --trial --out {view}.png
#
#   --view NAME   play     the play camera          mirror   what the floor shows of it
#                 near     the bus alone            doors    its doors, close
#                 road     from the title's side    nose, tail   its ends
#                 stop, cars, far, high, title
#                 van, van_play, van_back, van_load, van_nose, van_road   the wholesaler's van on the pavement
#   --shut        doors shut                        --away   no bus     --cars   cars instead
#   --open DEG    how far the van's rear doors stand open (0 to 100)      --unlit   its lamps out
#   --trial       models from review/ where there are any, not the shipped ones
#   --at X,H,Z,YAW,PITCH,V   any other place, called `here`

const Viewer := preload("res://dev/viewer.gd")
const ROOT := "res://assets/models/"
const VIEWS := {
	play = {}, mirror = {},
	near = {target = Vector3(3.2, 1.0, -3.3), yaw = 28.0, pitch = 30.0, view = 5.6},
	doors = {target = Vector3(5.2, 1.1, -3.3), yaw = 20.0, pitch = 24.0, view = 3.4},
	road = {target = Vector3(4.1, 1.2, -5.8), yaw = 192.0, pitch = 5.0, view = 6.2},
	nose = {target = Vector3(8.6, 1.3, -4.8), yaw = 115.0, pitch = 10.0, view = 4.2},
	tail = {target = Vector3(-0.8, 1.3, -4.6), yaw = 236.0, pitch = 12.0, view = 4.2},
	stop = {target = Vector3(9.8, 1.1, -1.8), yaw = 28.0, pitch = 32.0, view = 4.4},
	cars = {target = Vector3(4.6, 0.6, -7.7), yaw = 28.0, pitch = 30.0, view = 5.6},
	far = {target = Vector3(4.3, 1.4, -9.0), yaw = 28.0, pitch = 22.0, view = 11.0},
	high = {target = Vector3(4.1, 1.0, -4.5), yaw = 28.0, pitch = 40.0, view = 9.5},
	title = {target = Vector3(4.4, 2.15, 0.0), yaw = 192.0, pitch = 5.0, view = 7.6},
	van_play = {},
	van = {target = Vector3(3.2, 0.8, -1.7), yaw = 28.0, pitch = 35.0, view = 4.0},
	van_back = {target = Vector3(1.7, 0.9, -1.7), yaw = 236.0, pitch = 24.0, view = 3.6},
	van_load = {target = Vector3(1.4, 1.0, -1.7), yaw = 272.0, pitch = 14.0, view = 2.4},
	van_nose = {target = Vector3(4.2, 0.8, -1.7), yaw = 58.0, pitch = 18.0, view = 3.2},
	van_road = {target = Vector3(3.2, 0.8, -1.7), yaw = 192.0, pitch = 12.0, view = 3.6},
}
const VAN := Vector3(3.2, 0.0, -1.7)

var stage: Stage
var screen := SubViewport.new()
var views: Array[String] = []
var out := ""
var shut := false
var away := false
var cars := false
var trial := false
var open := 0.0
var unlit := false
var here := {}


func _init() -> void:
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	for i in a.size():
		match a[i]:
			"--view": views.append(a[i + 1])
			"--out": out = a[i + 1]
			"--shut": shut = true
			"--away": away = true
			"--cars": cars = true
			"--trial": trial = true
			"--open": open = float(a[i + 1])
			"--unlit": unlit = true
			"--at":
				var p := a[i + 1].split_floats(",")
				here = {target = Vector3(p[0], p[1], p[2]), yaw = p[3], pitch = p[4], view = p[5]}
				views.append("here")
	get_window().size = Vector2i(64, 64)
	screen.size = Vector2i(1920, 1080)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	for v in views:
		await shoot(v)
	Viewer.leave()


func shoot(v: String) -> void:
	if stage:
		stage.free()
	stage = Stage.new()
	screen.add_child(stage)
	stage.room(9, 8)
	stage.floor_look("lino", ["#b7b594", "#a4a98b", "#6f745f"], 1)
	var shell := put("shop/shell_9x8")
	var fixed: Array = [shell, put("street/stop")]
	var pose: Dictionary = here if v == "here" else VIEWS[v]
	if v in ["road", "title", "tail"] or pose.get("yaw", 28.0) > 90.0:
		fixed.append(put("shop/front_9x8"))
	if there("street/far"):
		var far := put("street/far")
		var road: bool = pose.get("yaw", 28.0) > 90.0
		(far.find_child("behind", true, false) as Node3D).visible = road
		(far.find_child("over", true, false) as Node3D).visible = not road
	if v == "cars" or cars:
		for i in 4:
			if there("street/car_%d" % i):
				var c := put("street/car_%d" % i)
				c.position = Vector3(-2.6 + 4.6 * i, -0.12, -7.75)
				c.rotation.y = PI
	if v.begins_with("van"):
		shell.visible = not v in ["van", "van_nose"]           # else one looks through the shop window
		var van := put("street/van")
		van.position = VAN
		for i in 2:
			(van.find_child("back_%d" % i, true, false) as Node3D).rotation.y = deg_to_rad(-open if i else open)
		if unlit:
			for id in ["body", "blink"]:
				(van.find_child(id, true, false) as GeometryInstance3D).set_instance_shader_parameter("glow", 0.0)
	elif not away and v != "cars" and not cars:
		var bus := put("street/bus")
		bus.position = Vector3(4.1, 0, -4.55)
		if not shut:
			var i := 0
			for id in ["door_off_0", "door_off_1", "door_on_0", "door_on_1"]:
				var d := bus.find_child(id, true, false) as Node3D
				if d:
					d.rotation.y = 1.42 if i % 2 else -1.42
				i += 1
		for b in bus.find_children("board_*", "MeshInstance3D", true, false):
			b.material_override = board("N7 ALLOTMENTS" if b.name == "board_side" else "N7 ALLOTM", 110 if b.name == "board_side" else 76)
		stage.bus(4.1, 0.75 if shut else 1.1, 0.9)
	stage.still(fixed)
	stage.go(pose if pose else Stage.play(9, 8))
	stage.only_mirror(v == "mirror")
	stage.shade.make()
	stage.clock = 12.0
	for i in 8:
		await RenderingServer.frame_post_draw
	screen.get_texture().get_image().save_png(out.replace("{view}", v))


func board(words: String, wide: int) -> ShaderMaterial:
	var im := Image.create_empty(wide, 11, false, Image.FORMAT_RGBA8)
	im.fill(Color("#0c0a06"))
	preload("res://view/room/dots.gd").centre(im, words, 2, Color("#ffb21e"))
	var m := HouseMaterial.plain(Color.BLACK)
	m.set_shader_parameter("emission_texture", ImageTexture.create_from_image(im))
	m.set_shader_parameter("emission", Color.WHITE)
	m.set_shader_parameter("emission_energy", 1.15)
	return m


func at(id: String) -> String:
	var mine: String = get_script().resource_path.get_base_dir() + "/review/" + id.get_file() + ".glb"
	if trial and FileAccess.file_exists(mine):
		return mine
	return ROOT + id + ".glb" if FileAccess.file_exists(ROOT + id + ".glb") else ROOT + "stand_in/" + id + ".glb"


func there(id: String) -> bool:
	return FileAccess.file_exists(at(id))


func put(id: String) -> Node3D:
	var n := Viewer.model(ProjectSettings.globalize_path(at(id)))
	stage.world.add_child(n)
	return n
