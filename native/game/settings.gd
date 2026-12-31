class_name GameSettings
extends RefCounted
## How it looks, sounds and handles for this person. Kept in user://settings.cfg, apart from the games.
## Every change counts at once.

## Something that belongs to the game itself has changed: ask for it again.
signal changed(what: String)

## What the interface has no row for yet, besides UiSettings.USUAL. mop: "hold" the key, or press it once
## for on and once for off ("toggle"). quality: 0 to 2, or "auto" for whatever this machine can keep up with.
const MORE := {"mop": "hold", "quality": "auto"}
const LINES := {300: Stage.CHUNKY, 400: Stage.STANDARD, 540: Stage.FINE}
const VOLUMES: Array[String] = ["master", "music", "sfx", "voices", "ambience", "interface"]
const SIZES: Array[Vector2i] = [
	Vector2i(1280, 720), Vector2i(1366, 768), Vector2i(1600, 900), Vector2i(1920, 1080), Vector2i(1920, 1200), Vector2i(2560, 1080), Vector2i(2560, 1440),
	Vector2i(3440, 1440), Vector2i(3840, 2160),
]

## Only what is not as usual.
var values := {}
## Changed keys, as UiKeys.dump() has them.
var keys := {}
## Empty: nothing is written down.
var path := "user://settings.cfg"
## The window is not ours to move about: a test, or a picture taken where nobody looks.
var no_window := false


func value(what: String) -> Variant:
	return values.get(what, UiSettings.USUAL.get(what, MORE.get(what)))


func read() -> void:
	values = {}
	keys = {}
	var f := ConfigFile.new()
	if not path or f.load(path) != OK:
		_first_time()
		return
	for k in f.get_section_keys("settings") if f.has_section("settings") else PackedStringArray():
		var v: Variant = f.get_value("settings", k)
		if fits(k, v):
			values[k] = v
	var bound: Variant = f.get_value("keys", "bound", {})
	keys = bound if bound is Dictionary else {}


## Whoever has asked Windows for less movement gets less of it here too.
## And the window is as large as looks well on this screen.
func _first_time() -> void:
	if not no_window:
		var room := DisplayServer.screen_get_usable_rect(DisplayServer.window_get_current_screen()).size
		for s in SIZES:
			if s.x <= room.x * 0.86 and s.y <= room.y * 0.9:
				values.size = "%dx%d" % [s.x, s.y]
	if DisplayServer.has_feature(DisplayServer.FEATURE_ACCESSIBILITY_SCREEN_READER) and DisplayServer.accessibility_should_reduce_animation() == 1:
		values.merge({"motion": false, "shake": false, "flicker": false})


## Whether this could be one of ours. A file edited by hand, or by a later version, may hold anything.
static func fits(what: String, v: Variant) -> bool:
	if VOLUMES.has(what):
		return (v is float or v is int) and v >= 0.0 and v <= 1.0
	match what:
		"detail":
			return v is int and LINES.has(v)
		"window":
			return v in ["window", "borderless", "full"]
		"size":
			return v is String and v.split("x").size() == 2 and int(v.split("x")[0]) >= 640 and int(v.split("x")[1]) >= 360
		"keys":
			return v in ["learn", "always", "never"]
		"text_size":
			return v is int and v >= 0 and v <= 2
		"smaller":
			return v is int and v >= 0 and v <= 1
		"colours":
			return v in ["", "blue"]
		"mop":
			return v in ["hold", "toggle"]
		"quality":
			return v is String and v == "auto" or v is int and v >= 0 and v <= 2
	return UiSettings.USUAL.has(what) and typeof(v) == typeof(UiSettings.USUAL[what])


func write() -> void:
	if not path:
		return
	var f := ConfigFile.new()
	for k: String in values:
		f.set_value("settings", k, values[k])
	if keys:
		f.set_value("keys", "bound", keys)
	# Beside the old one first, so that a full disk or a power cut leaves one of the two.
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var fresh := path + ".new"
	if f.save(fresh) == OK:
		DirAccess.rename_absolute(fresh, path)


## The player has changed something.
func change(what: String, v: Variant) -> void:
	if not fits(what, v):
		return
	values[what] = v
	write()
	_act(what)


func change_keys() -> void:
	keys = UiKeys.dump()
	write()


## Everything at once, before anything is drawn.
func apply() -> void:
	var all := UiSettings.USUAL.merged(values, true)
	UiSettings.apply(all)
	UiKeys.restore(keys)
	for what: String in all.merged(MORE.merged(values, true), true):
		if what != "size" and not (VOLUMES.has(what) and what != "master"):
			_act(what)


func volumes() -> Dictionary:
	var v := {}
	for k in VOLUMES:
		v[k] = value(k)
	return v


func _act(what: String) -> void:
	if what == "window" or what == "size":
		_window()
	elif what == "vsync" and not no_window:
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if value("vsync") else DisplayServer.VSYNC_DISABLED)
	changed.emit(what)


## The sizes a window can have on this screen, for the settings page.
func sizes() -> Array:
	var most := DisplayServer.screen_get_size(DisplayServer.window_get_current_screen()) if not no_window else Vector2i(1920, 1080)
	var out := []
	for s in SIZES:
		if s.x <= most.x and s.y <= most.y:
			out.append(["%dx%d" % [s.x, s.y], "%d × %d" % [s.x, s.y]])
	return out


func _window() -> void:
	if no_window:
		return
	var w: Window = (Engine.get_main_loop() as SceneTree).root
	match value("window"):
		"full":
			w.mode = Window.MODE_EXCLUSIVE_FULLSCREEN
		"borderless":
			w.mode = Window.MODE_FULLSCREEN
		_:
			w.mode = Window.MODE_WINDOWED
			w.borderless = false
			var wh: PackedStringArray = value("size").split("x")
			var room := DisplayServer.screen_get_usable_rect(w.current_screen)
			var trim := w.get_size_with_decorations() - w.size
			w.size = Vector2i(int(wh[0]), int(wh[1])).min(room.size - trim)
			w.position = room.position + (room.size - w.get_size_with_decorations()) / 2 + Vector2i(trim.x / 2, trim.y - trim.x / 2)
	w.min_size = Vector2i(640, 360)
