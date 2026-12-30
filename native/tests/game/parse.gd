extends SceneTree
## Do all scripts of the game parse? `gd.py check` can't tell: it looks at a script before Sound is there.
##
##   python tools/native/gd.py headless res://tests/game/parse.gd


func _initialize() -> void:
	await process_frame
	var bad := 0
	for path in _all("res://game") + ["res://main.gd"] + _all("res://tests/game"):
		if path == "res://tests/game/parse.gd":
			continue
		var s := load(path) as GDScript
		if not s or not s.can_instantiate():
			print("does not parse: ", path)
			bad += 1
	print("%d do not parse" % bad)
	quit(1 if bad else 0)


static func _all(dir: String) -> Array:
	var out := []
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".gd"):
			out.append(dir + "/" + f)
	for d in DirAccess.get_directories_at(dir):
		out.append_array(_all(dir + "/" + d))
	return out
