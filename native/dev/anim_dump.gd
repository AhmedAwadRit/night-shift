extends SceneTree
# res://dev/anim.tscn with nothing drawn. See the top of anim.gd, under --dump.


func _initialize() -> void:
	root.add_child(load("res://dev/anim.tscn").instantiate())
