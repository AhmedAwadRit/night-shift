extends Node3D
# The old computer one orders from, on a board on the wall behind the counter. The artists' own is used as soon as it is
# there: shop/computer, its back at z = 0, facing +z, standing on y = 0. A part called `screen` in it glows.

const Kit := preload("res://view/room/kit.gd")
const Models := preload("res://view/room/models.gd")
const HIGH := 0.98

var _lines: Array[Node3D] = []
var _t := 0.0


func _init() -> void:
	name = "computer"
	rotation.y = PI / 2.0
	if Models.real("shop", "computer"):
		add_child(Models.get_one("shop", "computer"))
		return
	var k := Kit.new()
	# The board and its two brackets.
	k.box(Vector3(0.56, 0.03, 0.34), "#8a6a45", Vector3(0, -0.03, 0.17))
	k.box(Vector3(0.56, 0.035, 0.012), "#6e5236", Vector3(0, -0.033, 0.344))
	for x: float in [-0.2, 0.2]:
		k.box(Vector3(0.025, 0.14, 0.02), "#3a4643", Vector3(x, -0.17, 0.012))
		k.box(Vector3(0.025, 0.02, 0.2), "#3a4643", Vector3(x, -0.05, 0.1))
	# The case underneath, with its slot and its light, and the set on top with a deep back.
	k.box(Vector3(0.36, 0.07, 0.27), "#c9c2a6", Vector3(-0.03, 0.0, 0.155))
	k.box(Vector3(0.14, 0.012, 0.01), "#4d4a3d", Vector3(-0.1, 0.034, 0.292))
	k.box(Vector3(0.3, 0.235, 0.13), "#cfc8ac", Vector3(-0.03, 0.085, 0.205))
	k.box(Vector3(0.24, 0.19, 0.12), "#b8b196", Vector3(-0.03, 0.1, 0.085))
	k.box(Vector3(0.2, 0.02, 0.1), "#a8a187", Vector3(-0.03, 0.07, 0.19))
	k.box(Vector3(0.245, 0.175, 0.008), "#4d4a3d", Vector3(-0.03, 0.115, 0.268))
	# Keys, a cable, and a yellow note somebody stuck to it.
	k.box(Vector3(0.3, 0.018, 0.1), "#d8d1b6", Vector3(-0.03, 0.0, 0.335), Vector3(0.12, 0, 0))
	for r in 3:
		k.box(Vector3(0.26, 0.008, 0.02), "#8f8972", Vector3(-0.03, 0.017 + r * 0.003, 0.365 - r * 0.028), Vector3(0.12, 0, 0))
	k.box(Vector3(0.05, 0.05, 0.004), "#f0d24a", Vector3(0.098, 0.245, 0.272), Vector3(0, 0, 0.1))
	add_child(k.done())
	var glow := Kit.new()
	glow.box(Vector3(0.215, 0.145, 0.004), "#0f3b2c", Vector3(-0.03, 0.13, 0.2725))
	glow.box(Vector3(0.018, 0.012, 0.006), "#ffb21e", Vector3(0.1, 0.03, 0.291))
	add_child(glow.done(false))
	for i in 5:
		var l := Kit.new()
		l.box(Vector3([0.15, 0.17, 0.1, 0.14, 0.04][i], 0.009, 0.003), "#8ff0b4", Vector3([-0.055, -0.045, -0.08, -0.06, -0.11][i], 0.25 - i * 0.024, 0.276))
		var n := l.done(false)
		add_child(n)
		_lines.append(n)


## The line it waits at goes on and off.
func _process(dt: float) -> void:
	_t += dt
	if _lines:
		_lines[-1].visible = fmod(_t, 1.1) < 0.6
