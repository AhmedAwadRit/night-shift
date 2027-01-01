extends Node3D
# The hand basket: red wire, two handles that fold down, room for three things standing in a row. The clerk's view hangs
# it on their hands, the counter's view stands it beside the till. What goes in is put there by whoever owns it.

const Kit := preload("res://view/room/kit.gd")
const WIRE := "#c8321f"
const DARK := "#7f1a12"
const W := 0.40
const D := 0.25
const H := 0.17
## Where things stand in it.
const PLACES: Array[Vector3] = [Vector3(-0.125, 0.015, 0.0), Vector3(0.0, 0.015, 0.0), Vector3(0.125, 0.015, 0.0)]

var _handles: Node3D
## The handles are up while it is carried.
var up := false:
	set(v):
		up = v
		_handles.rotation.x = 0.0 if v else 1.32


func _init() -> void:
	name = "HandBasket"
	var k := Kit.new()
	k.box(Vector3(W - 0.05, 0.008, D - 0.04), DARK, Vector3.ZERO)
	# Three rings of wire, each a little wider than the one below it, and the uprights.
	for i in 3:
		var t := i / 2.0
		var w := lerpf(W - 0.05, W, t)
		var d := lerpf(D - 0.04, D, t)
		var y := lerpf(0.02, H, t)
		var thick := 0.014 if i == 2 else 0.007
		for s: float in [-1.0, 1.0]:
			k.box(Vector3(w, thick, thick), WIRE, Vector3(0, y, s * d / 2.0))
			k.box(Vector3(thick, thick, d), WIRE, Vector3(s * w / 2.0, y, 0))
	for s: float in [-1.0, 1.0]:
		for i in 7:
			k.box(Vector3(0.006, H, 0.006), WIRE, Vector3((i - 3) * 0.056, 0.0, s * (D - 0.02) / 2.0), Vector3(s * 0.08, 0, 0))
		for i in 3:
			k.box(Vector3(0.006, H, 0.006), WIRE, Vector3(s * (W - 0.025) / 2.0, 0.0, (i - 1) * 0.08), Vector3(0, 0, -s * 0.1))
	k.box(Vector3(0.11, 0.05, 0.006), "#efe6d0", Vector3(0, 0.075, D / 2.0 + 0.004), Vector3(0.08, 0, 0))
	add_child(k.done())
	_handles = Node3D.new()
	_handles.position = Vector3(0, H, 0)
	var h := Kit.new()
	for s: float in [-1.0, 1.0]:
		h.box(Vector3(0.009, 0.17, 0.009), DARK, Vector3(s * (W / 2.0 - 0.012), 0, 0), Vector3(0, 0, s * 0.3))
	h.box(Vector3(W - 0.1, 0.02, 0.02), "#2b1512", Vector3(0, 0.155, 0))
	_handles.add_child(h.done())
	add_child(_handles)
	up = false


## The nth thing in it, standing.
func stow(n: Node3D, i: int) -> void:
	if n.get_parent():
		n.get_parent().remove_child(n)
	add_child(n)
	n.position = PLACES[i % PLACES.size()]
	n.rotation = Vector3(0, [0.15, -0.1, 0.22][i % 3], 0)
