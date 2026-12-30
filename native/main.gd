extends Node
## The program. Everything else is in game/app.gd.


func _init() -> void:
	# Before the window has been drawn for the first time.
	if "--quiet-window" in OS.get_cmdline_user_args():
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)


func _ready() -> void:
	var s := Switches.new(OS.get_cmdline_user_args())
	if not s.quiet and s.size == Vector2i.ZERO:
		add_child(App.new(s))
		return
	# A test or a picture: drawn at the size asked for, however large the screen is that nobody is looking at.
	get_window().size = Vector2i(64, 64)
	var v := SubViewport.new()
	v.name = "Screen"
	v.size = s.size if s.size != Vector2i.ZERO else Vector2i(1920, 1080)
	v.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	v.handle_input_locally = true
	add_child(v)
	v.add_child(App.new(s))
