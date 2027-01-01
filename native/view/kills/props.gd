extends RefCounted
# The pieces of creatures/remains.glb (art/creatures/remains.py), each about its own middle.

const Models := preload("res://view/room/models.gd")
const BONES := ["skull", "jaw", "ribs", "hips", "arm_l", "arm_r", "fore_l", "fore_r", "thigh_l", "thigh_r", "shin_l", "shin_r"]


## One of them by itself. Its place is where it is in the whole skeleton, or nowhere in particular.
static func part(id: String, layers := Stage.ABOVE, middle := true) -> Node3D:
	var all := Models.get_one("creatures", "remains")
	var from := Models.part(all, id) as MeshInstance3D
	var n := MeshInstance3D.new()
	n.name = id
	n.mesh = from.mesh
	n.layers = layers
	var out := Node3D.new()
	out.name = id.to_pascal_case()
	out.add_child(n)
	if middle:
		var c := n.mesh.get_aabb().get_center()
		n.position = -c
		out.position = c
	all.free()
	return out


## All the bones, standing as somebody stands here and faces that way.
static func skeleton(at: Vector3, heading: float, layers := Stage.ABOVE) -> Array[Node3D]:
	var out: Array[Node3D] = []
	var b := Basis(Vector3.UP, heading)
	for id: String in BONES:
		var n := part(id, layers)
		n.transform = Transform3D(b, at) * n.transform
		out.append(n)
	return out
