class_name MacStart
extends RefCounted
## Which of Godot's two ways of drawing an Intel Mac gets. Apple's own chips can all do the good one, and nothing here
## concerns Windows.
##
## The good one (Forward+) asks the graphics card for sums across neighbouring pixels. Macs from before 2016 or so
## cannot do that and fall over at the first picture, so they get the plain one (Mobile), which looks nearly the same.
## And should an Intel Mac fall over before its first pictures, it gets the plain one from the next start on.
##
## On the Macs that cannot, tools/native/mac_engine.patch picks the plain one before anything is prepared. What is here is
## for those where that was not enough. The choice is kept in a file that Godot reads before anything else (application/config/project_settings_override,
## put in by tools/native/mac.sh), so the program starts twice only once. It holds for one version of the game.

const MARK := "user://drawing.txt"
const PLAIN := "user://drawing.cfg"
## RenderingDevice has this limit but does not name it for scripts: LIMIT_SUBGROUP_OPERATIONS in Godot 4.6 to 4.8.
const OPERATIONS := 41
## Arithmetic and ballot.
const NEEDED := 4 | 8
## After so many pictures the good way has proved itself.
const PICTURES := 60

static var _trying := false


## True if the program is about to start again, drawing the other way. Then nothing else should happen here.
static func again(s: Switches) -> bool:
	if OS.get_name() != "macOS":
		return false
	var version: String = ProjectSettings.get_setting("application/config/version", "")
	var intel := Engine.get_architecture_name() == "x86_64"
	var chosen: String = ProjectSettings.get_setting("drawing/version", "")
	if RenderingServer.get_current_rendering_method() != "forward_plus":
		if chosen == "" or (chosen == version and intel):
			return false
		# Also when somebody's files have moved from an Intel Mac to a new one.
		print("a new version, or a new Mac: drawing the good way")
		DirAccess.remove_absolute(PLAIN)
		return _restart()
	if not intel:
		return false
	var able := RenderingServer.get_rendering_device().limit_get(OPERATIONS as RenderingDevice.Limit) & NEEDED == NEEDED
	var fell := not s.quiet and FileAccess.file_exists(MARK)
	if able and not fell:
		if not s.quiet:
			_trying = true
			_write(MARK, "trying")
		return false
	print("drawing the plain way: ", "it fell over the last time" if able else "this graphics card cannot do the other")
	_write(PLAIN, 'config_version=5\n\n[drawing]\n\nversion="%s"\n\n[rendering]\n\nrenderer/rendering_method="mobile"\n' % version)
	DirAccess.remove_absolute(MARK)
	# Chosen before and still here, or nowhere to write it down: starting again would go on for ever.
	if chosen or not FileAccess.file_exists(PLAIN):
		printerr("the plain way cannot be had")
		if not able and not s.quiet:
			OS.alert("This Mac's graphics card is too old for Night Shift.", "Night Shift")
		return false
	return _restart()


## It has drawn enough, or been closed properly.
static func fine() -> void:
	if _trying:
		_trying = false
		DirAccess.remove_absolute(MARK)


static func _restart() -> bool:
	var args := OS.get_cmdline_args()
	if OS.get_cmdline_user_args():
		args.append("--")
		args.append_array(OS.get_cmdline_user_args())
	OS.set_restart_on_exit(true, args)
	return true


static func _write(path: String, what: String) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f:
		f.store_string(what)
