extends Node
## The program. Everything else is in game/app.gd.


func _init() -> void:
	# Before the window has been drawn for the first time.
	if "--quiet-window" in OS.get_cmdline_user_args():
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)


func _ready() -> void:
	var s := Switches.new(OS.get_cmdline_user_args())
	if RenderingServer.get_rendering_device() == null and DisplayServer.get_name() != "headless":
		# Godot has fallen back on OpenGL, which cannot draw the floor. Better said than shown as an empty window.
		var wants := "Metal" if OS.get_name() == "macOS" else "Vulkan"
		printerr("no %s here" % wants)
		if not s.quiet:
			OS.alert("Night Shift needs a graphics card with %s, and this computer doesn't seem to have one that works." % wants, "Night Shift")
		get_tree().quit(3)
		return
	if MacStart.again(s):
		get_tree().quit()
		return
	if s.quiet:
		OS.add_logger(Ears.new())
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


func _process(_dt: float) -> void:
	if Engine.get_process_frames() > MacStart.PICTURES:
		MacStart.fine()
		set_process(false)


func _exit_tree() -> void:
	MacStart.fine()


## In a test, what goes wrong once goes wrong at every picture from then on. A dozen times is enough to read.
class Ears:
	extends Logger
	var heard := 0

	func _log_error(_function: String, _file: String, _line: int, _code: String, _why: String, _notify: bool, kind: int, _traces: Array[ScriptBacktrace]) -> void:
		if kind == ERROR_TYPE_WARNING:
			return
		heard += 1
		if heard == 12:
			print("[stopped: too much goes wrong]")
			(Engine.get_main_loop() as SceneTree).quit.call_deferred(1)
