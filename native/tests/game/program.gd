extends SceneTree
## The real program without a picture, for many nights in a row. It says a line about each night and leaves.
##
##   NS_LIMIT=3000 python tools/native/gd.py headless res://tests/game/program.gd --quiet-window --fresh --bot expert --nights 15 --fast 40
##
## See game/switches.gd for everything it can be told.


func _initialize() -> void:
	change_scene_to_file("res://main.tscn")
