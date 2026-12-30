extends SceneTree
# Opens every page of the gallery without a picture, so that anything that goes wrong is printed.
#
#   python tools/native/gd.py headless res://tests/ui/pages.gd --pages all --dry 1

func _initialize() -> void:
	root.add_child((load("res://dev/ui_gallery.tscn") as PackedScene).instantiate())
