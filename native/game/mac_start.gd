class_name MacStart
extends RefCounted
## Which of Godot's two ways of drawing a Mac gets. Does nothing anywhere else.
##
## The good one (Forward+) asks the graphics card for sums across neighbouring pixels. Macs from before 2016 or so
## cannot do that and fall over at the first picture, so they get the plain one (Mobile), which looks nearly the same.
## And should any Mac ever fall over before its first pictures, it gets the plain one from the next start on.

const MARK := "user://drawing.txt"
## RenderingDevice has this limit but does not name it for scripts: LIMIT_SUBGROUP_OPERATIONS in Godot 4.6 to 4.8.
const OPERATIONS := 41
## Arithmetic and ballot.
const NEEDED := 4 | 8
## After so many pictures the good way has proved itself.
const PICTURES := 60

static var _trying := false


## True if the program is about to start again, the plain way. Then nothing else should happen here.
static func again(s: Switches) -> bool:
	if OS.get_name() != "macOS" or RenderingServer.get_current_rendering_method() != "forward_plus":
		return false
	var able := RenderingServer.get_rendering_device().limit_get(OPERATIONS as RenderingDevice.Limit) & NEEDED == NEEDED
	var said := "" if s.quiet or not FileAccess.file_exists(MARK) else FileAccess.get_file_as_string(MARK)
	# Plain counts for one version only. The next may do better.
	var plain: String = "plain " + ProjectSettings.get_setting("application/config/version", "")
	if able and said != "trying" and said != plain:
		if not s.quiet:
			_trying = true
			_note("trying")
		return false
	if able:
		_note(plain)
	print("drawing the plain way: ", "it fell over the last time" if able else "this graphics card cannot do the other")
	var args := PackedStringArray(["--rendering-method", "mobile"])
	args.append_array(OS.get_cmdline_args())
	if OS.get_cmdline_user_args():
		args.append("--")
		args.append_array(OS.get_cmdline_user_args())
	OS.set_restart_on_exit(true, args)
	return true


## It has drawn enough, or been closed properly.
static func fine() -> void:
	if _trying:
		_trying = false
		DirAccess.remove_absolute(MARK)


static func _note(what: String) -> void:
	var f := FileAccess.open(MARK, FileAccess.WRITE)
	if f:
		f.store_string(what)
