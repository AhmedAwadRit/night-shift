extends Node
# The title without the game round it: the world's street, the letters on the roof and the board, from any place.
#
#   python tools/native/gd.py shot res://dev/title_try.tscn --out <folder>/title.png --night 5
#   --pose x,y,z,yaw,pitch,view   again for more pictures; without one it is RoofSign.POSE
#   --size WxH   --bare (no board)   --dead (the loose letter out)

const Sign := preload("res://ui/logo/roof_sign.gd")

var screen := SubViewport.new()


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var out := ""
	var night := 1
	var size := Vector2i(1920, 1080)
	var bare := false
	var dead := false
	var poses: Array[Dictionary] = []
	var i := 0
	while i < a.size():
		match a[i]:
			"--out":
				i += 1
				out = a[i]
			"--night":
				i += 1
				night = int(a[i])
			"--size":
				i += 1
				size = Vector2i(int(a[i].get_slice("x", 0)), int(a[i].get_slice("x", 1)))
			"--bare":
				bare = true
			"--dead":
				dead = true
			"--pose":
				i += 1
				var p := a[i].split_floats(",")
				poses.append({target = Vector3(p[0], p[1], p[2]), yaw = p[3], pitch = p[4], view = p[5]})
		i += 1
	if poses.is_empty():
		poses.append(Sign.POSE)
	get_window().size = Vector2i(64, 64)
	screen.size = size
	screen.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(screen)
	var world := World.new()
	screen.add_child(world)
	var save := UiShopStandIn.shop_on(night)
	world.set_save(save)
	world.start_day(0.0)
	world.front(true)
	var sign_ := Sign.new()
	world.stage.world.add_child(sign_)
	if dead:
		sign_._left = 1e6
		sign_.level[Sign.LOOSE] = 0.0
	if not bare:
		var ui := UiRoot.new()
		screen.add_child(ui)
		Ui.motion = false
		ui.hud.visible = false
		ui.open("title", {"night": night if night > 1 else 0, "money": save.money, "saves": int(night > 1), "records": false, "version": "2.0.0"})
	world.stage.settle()
	for k in poses.size():
		world.stage.go(poses[k])
		for f in 40:
			world.update(1.0 / 30.0)
			if f > 30:
				await RenderingServer.frame_post_draw
		var im := screen.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		var to := out if poses.size() == 1 else "%s_%d.%s" % [out.get_basename(), k, out.get_extension()]
		if to.ends_with(".jpg"):
			im.save_jpg(to, 0.92)
		else:
			im.save_png(to)
		print(to, "  ", poses[k])
	OS.kill(OS.get_process_id())
