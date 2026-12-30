extends Node
# Look at any model the way the player will see it, straight from its .glb. No import needed.
#
#   python tools/native/gd.py shot res://dev/viewer.tscn --model native/assets/models/products/sandwich.glb --out look.png
#
# You get one picture: the game's own 540-line drawing, pixel for pixel, and beside it the
# subject and its reflection four times larger. Look at it with the Read tool.
#
#   --model FILE     what to look at. Say it again for more things side by side
#   --below FILE     stands in the same place as the model before it, and only the floor shows
#                    it. That model is then seen only above the floor: a coat and its truth
#   --out FILE       .png or .jpg
#   --view NAME      game   the play camera (the usual)
#                    close  as when a customer is first seen: twice as near
#                    title  low and three times as near, for finish
#                    turn   eight headings in a strip
#   --turn DEGREES   which way it faces. 0 is towards the camera side, as in the game
#   --anim NAME      an action in the file, and one or more times to show it at:
#   --at SECONDS     --anim walk --at 0 --at 0.2 --at 0.4 makes a strip
#   --mirror-only    only what the floor shows, right way up
#   --up HEIGHT      stand it on something this high (products: 1.0 is the counter)
#   --full           also save what the screen shows at 1920x1080, as FILE_full
#
# Paths may be absolute, or from the repository root.

const ROOT := "res://../"
const AT := Vector3(4.55, 0, 3.9)

var stage := Stage.new()
var screen := SubViewport.new()
var args := {model = [], below = {}, out = "", view = "game", turn = 0.0, anim = "", at = [], mirror_only = false, up = 0.0, full = false}


func _init() -> void:
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)


func _ready() -> void:
	read(OS.get_cmdline_user_args())
	if args.model.is_empty() or args.out == "":
		print("viewer: needs --model FILE and --out FILE. See the top of native/dev/viewer.gd")
		get_tree().quit(2)
		return
	get_window().size = Vector2i(64, 64)
	screen.size = Vector2i(1920, 1080)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	screen.add_child(stage)
	await shoot()
	get_tree().quit()


func read(a: PackedStringArray) -> void:
	var i := 0
	while i < a.size():
		var k := a[i].trim_prefix("--").replace("-", "_")
		match k:
			"model":
				i += 1
				args.model.append(a[i])
			"below":
				i += 1
				args.below[args.model.size() - 1] = a[i]
			"at":
				i += 1
				args.at.append(float(a[i]))
			"mirror_only", "full":
				args[k] = true
			"quiet_window":
				pass
			_:
				if args.has(k) and i + 1 < a.size():
					i += 1
					args[k] = float(a[i]) if args[k] is float else a[i]
				else:
					push_error("viewer: what is %s?" % a[i])
		i += 1


static func place(path: String) -> String:
	return path if path.is_absolute_path() else ProjectSettings.globalize_path(ROOT).path_join(path).simplify_path()


## A model straight from disk, dressed for the house.
static func model(path: String) -> Node3D:
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	st.handle_binary_image_mode = GLTFState.HANDLE_BINARY_IMAGE_MODE_EMBED_AS_UNCOMPRESSED
	var e := doc.append_from_file(place(path), st)
	if e != OK:
		push_error("viewer: cannot read %s (%s)" % [path, error_string(e)])
		return Node3D.new()
	var n: Node3D = doc.generate_scene(st, 30.0)
	HouseMaterial.dress_all(n)
	return n


static func box_of(n: Node, to := Transform3D()) -> AABB:
	var out := AABB()
	if n is Node3D:
		to = to * n.transform
	if n is MeshInstance3D and n.mesh:
		out = to * n.mesh.get_aabb()
	for c in n.get_children():
		var b := box_of(c, to)
		if b.size != Vector3.ZERO:
			out = b if out.size == Vector3.ZERO else out.merge(b)
	return out


func shoot() -> void:
	var poses: Array = args.at if args.at else [0.0]
	var row: Array[Node3D] = []
	var turns := [args.turn]
	if args.view == "turn":
		turns = range(8).map(func(i): return i * 45.0)
	var many: int = maxi(args.model.size(), maxi(turns.size() if args.view == "turn" else 1, poses.size()))
	var widest := 0.0
	var tall := 0.3
	for i in many:
		var stand := Node3D.new()
		var m: int = i % args.model.size()
		var up := model(args.model[m])
		var b := box_of(up)
		widest = maxf(widest, maxf(b.size.x, b.size.z))
		tall = maxf(tall, b.size.y)
		stand.add_child(up)
		if args.below.has(m):
			var low := model(args.below[m])
			stand.add_child(low)
			Stage.show_only(up, Stage.ABOVE)
			Stage.show_only(low, Stage.BELOW)
		stand.rotation.y = deg_to_rad(turns[i % turns.size()])
		for p in stand.find_children("*", "AnimationPlayer", true, false):
			if args.anim != "" and p.has_animation(args.anim):
				p.play(args.anim)
				p.seek(poses[i % poses.size()], true)
				p.pause()
			elif args.anim != "":
				print("viewer: no action called %s. It has: %s" % [args.anim, ", ".join(p.get_animation_list())])
		row.append(stand)
		stage.world.add_child(stand)
	var gap := maxf(0.35, widest * 1.12)
	var across := Vector3(cos(deg_to_rad(28)), 0, -sin(deg_to_rad(28)))
	for i in many:
		row[i].position = AT + across * gap * (i - (many - 1) / 2.0) + Vector3.UP * args.up
	var pose := Stage.PLAY.duplicate()
	match args.view:
		"close":
			pose = {target = AT + Vector3(0.5, 0.4, 1.0), yaw = 28.0, pitch = 35.0, view = 4.4}
		"title":
			pose = {target = AT + Vector3(0, args.up + tall * 0.35, 0), yaw = 12.0, pitch = 9.0, view = maxf(tall * 1.9, 0.8)}
	stage.go(pose)
	for i in 6:
		await RenderingServer.frame_post_draw
	var im := screen.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	if args.full:
		save(im, args.out.get_basename() + "_full." + args.out.get_extension())
	var s := stage.pixel
	var small: Image = im.duplicate()
	small.resize(im.get_width() / s, im.get_height() / s, Image.INTERPOLATE_NEAREST)
	# Where the subject and its reflection are in the drawing.
	var lo := Vector2.INF
	var hi := -Vector2.INF
	for n in row:
		for x in [-0.5, 0.5]:
			for y in [-1.0, 1.0]:
				for z in [-0.5, 0.5]:
					var q := stage.to_screen(n.position * Vector3(1, 0, 1) + Vector3(x * widest, y * (tall + args.up), z * widest)) / s
					lo = lo.min(q)
					hi = hi.max(q)
	var cut := Rect2i(Vector2i(lo) - Vector2i(4, 4), Vector2i(hi - lo) + Vector2i(8, 8)).intersection(Rect2i(Vector2i.ZERO, small.get_size()))
	var k := maxi(2, mini(4, int(1100.0 / maxi(1, cut.size.x))))
	var big: Image = small.get_region(cut)
	big.resize(cut.size.x * k, cut.size.y * k, Image.INTERPOLATE_NEAREST)
	var strip: bool = big.get_width() > 900
	var sheet: Image
	if strip:
		sheet = Image.create_empty(maxi(big.get_width(), small.get_width()), big.get_height() + small.get_height() + 8, false, Image.FORMAT_RGB8)
		sheet.blit_rect(big, Rect2i(Vector2i.ZERO, big.get_size()), Vector2i.ZERO)
		sheet.blit_rect(small, Rect2i(Vector2i.ZERO, small.get_size()), Vector2i(0, big.get_height() + 8))
	else:
		sheet = Image.create_empty(small.get_width() + 8 + big.get_width(), maxi(small.get_height(), big.get_height()), false, Image.FORMAT_RGB8)
		sheet.blit_rect(small, Rect2i(Vector2i.ZERO, small.get_size()), Vector2i.ZERO)
		sheet.blit_rect(big, Rect2i(Vector2i.ZERO, big.get_size()), Vector2i(small.get_width() + 8, 0))
	save(sheet, args.out)
	print("viewer: %s, %dx%d, enlarged %d times" % [args.out, sheet.get_width(), sheet.get_height(), k])


func save(im: Image, path: String) -> void:
	var p := place(path)
	DirAccess.make_dir_recursive_absolute(p.get_base_dir())
	if p.get_extension().to_lower() in ["jpg", "jpeg"]:
		im.save_jpg(p, 0.93)
	else:
		im.save_png(p)
