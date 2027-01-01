extends Node
# A creature in the game's own floor, in the game's own light: many poses, headings and wetnesses
# on one sheet. It lives outside the Godot project and is not shipped.
#
#   python tools/native/gd.py shot C:/.../art/creatures/floor.tscn --model native/assets/models/creatures/moth.glb --out sheet.png
#       --turn -45 --turn 0      headings (default: at the counter, walking in, leaving, back to the door)
#       --anim wait --at 0       an action, and moments in it, in seconds
#       --wet 0 --wet 0.5        how wet the floor is (default 1)
#       --above                  show the creature above the floor as well, as when it drops its coat
#       --keep K                 enlarge K times (3)
#       --across N               cells in a row
#       --light 0.35             the tubes at this strength
#       --hide lamp_right        leave a part out (may be given more than once; also what the model itself calls `hidden`)
#       --show blind_n2          or put one in
#       --look 2                 another of its kind: moth_2.png and moth_2_light.png beside the model
# Cells go through wet, then heading, then moment.

const ROOT := "res://../"
const AT := Vector3(2.55, 0, 3.3)   # the middle place at the counter

var stage := Stage.new()
var screen := SubViewport.new()
var parts := {hide = [], show = []}
var o := {model = "", out = "", turn = [], anim = "idle", at = [], wet = [], above = false, keep = 3.0, across = 0.0, light = 1.0, tall = 1.95, look = 1.0}


func _ready() -> void:
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)
	var a := OS.get_cmdline_user_args()
	var i := 0
	while i < a.size():
		var k := a[i].trim_prefix("--")
		if k == "above":
			o.above = true
		elif parts.has(k):
			i += 1
			parts[k].append(a[i])
		elif o.has(k):
			i += 1
			if o[k] is Array:
				o[k].append(float(a[i]))
			else:
				o[k] = float(a[i]) if o[k] is float else a[i]
		i += 1
	for d: Array in [["turn", [-45.0, 0.0, 180.0, 90.0]], ["at", [0.0]], ["wet", [1.0]]]:
		if o[d[0]].is_empty():
			o[d[0]] = d[1]
	get_window().size = Vector2i(64, 64)
	screen.size = Vector2i(1920, 1080)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	screen.add_child(stage)
	await run()
	get_tree().quit()


func path(p: String) -> String:
	return p if p.is_absolute_path() else ProjectSettings.globalize_path(ROOT).path_join(p).simplify_path()


func run() -> void:
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	st.handle_binary_image_mode = GLTFState.HANDLE_BINARY_IMAGE_MODE_EMBED_AS_UNCOMPRESSED
	var e := doc.append_from_file(path(o.model), st)
	if e != OK:
		push_error("floor: cannot read " + o.model)
		return
	var n: Node3D = doc.generate_scene(st, 30.0)
	HouseMaterial.dress_all(n)
	if o.look > 1:
		wear(n, path(o.model).trim_suffix(".glb") + "_%d" % o.look)
	for m: Node in n.find_children("*", "Node3D", true, false):
		var x: Dictionary = m.get_meta("extras", {})
		if x.has("hidden"):
			parts.hide.append_array(JSON.parse_string(x.hidden))
	for m: Node3D in n.find_children("*", "MeshInstance3D", true, false):
		if str(m.name) in parts.hide and not str(m.name) in parts.show:
			m.visible = false
	Stage.show_only(n, Stage.BOTH if o.above else Stage.BELOW)
	stage.world.add_child(n)
	n.position = AT
	stage.set_people([Vector4(AT.x, AT.z, o.tall, 0.5)])
	var player: AnimationPlayer
	for p in n.find_children("*", "AnimationPlayer", true, false):
		player = p
	if player and not player.has_animation(o.anim):
		print("floor: it has ", ", ".join(player.get_animation_list()))
		player = null
	for i in 4:
		stage.tube(i, o.light)
	if stage.has_method("settle"):
		stage.settle()
	var cells: Array[Image] = []
	for wet: float in o.wet:
		var g := PackedByteArray()
		g.resize(9 * 8 * 512)
		for i in range(1, g.size(), 2):
			g[i] = int(wet * 255)
		stage.set_grime(g, 9 * 16, 8 * 16)
		for turn: float in o.turn:
			n.rotation_degrees.y = turn
			for at: float in o.at:
				if player:
					player.play(o.anim)
					player.seek(at, true)
					player.pause()
				for i in 4 if cells else 12:
					await RenderingServer.frame_post_draw
				cells.append(cut())
	var k := int(o.keep)
	var row := int(o.across) if o.across > 0 else maxi(1, mini(cells.size(), 1500 / (cells[0].get_width() * k + 6)))
	var w := cells[0].get_width() * k + 6
	var h := cells[0].get_height() * k + 6
	var sheet := Image.create_empty(w * mini(row, cells.size()), h * ceili(cells.size() / float(row)), false, Image.FORMAT_RGB8)
	for i in cells.size():
		var c := cells[i]
		c.resize(c.get_width() * k, c.get_height() * k, Image.INTERPOLATE_NEAREST)
		sheet.blit_rect(c, Rect2i(Vector2i.ZERO, c.get_size()), Vector2i(i % row * w, i / row * h))
	var out := path(o.out)
	DirAccess.make_dir_recursive_absolute(out.get_base_dir())
	if out.ends_with(".jpg"):
		sheet.save_jpg(out, 0.93)
	else:
		sheet.save_png(out)
	print("floor: %s %dx%d, %d cells" % [out, sheet.get_width(), sheet.get_height(), cells.size()])


## The part of the drawing where the creature's reflection is, pixel for pixel.
func cut() -> Image:
	var im := screen.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	var s: int = stage.pixel
	im.resize(im.get_width() / s, im.get_height() / s, Image.INTERPOLATE_NEAREST)
	var foot := stage.to_screen(AT) / s
	var top := 118 if o.above else 26
	return im.get_region(Rect2i(Vector2i(foot) - Vector2i(66, top), Vector2i(132, top + 122)))


## Give a creature the sheets of another of its kind. The game needs just this, with load() for
## the pictures and a material of its own for each copy of the model.
static func wear(n: Node, sheets: String) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var own: ShaderMaterial = m.get_active_material(i).duplicate()
			for what: Array in [["albedo_texture", ".png"], ["emission_texture", "_light.png"]]:
				own.set_shader_parameter(what[0], HouseMaterial.sharp(ImageTexture.create_from_image(Image.load_from_file(sheets + what[1]))))
			m.set_surface_override_material(i, own)
