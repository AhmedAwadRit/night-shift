extends RefCounted
# The desk calculator, once it has been bought: lies beside the till, with its window tipped up towards whoever stands
# behind the counter.

const Kit := preload("res://view/room/kit.gd")


## Its front edge is towards +z, its middle at the origin.
static func make() -> Node3D:
	var n := Node3D.new()
	n.name = "Calculator"
	var k := Kit.new()
	k.box(Vector3(0.15, 0.022, 0.2), "#b9ae8e", Vector3.ZERO)
	k.box(Vector3(0.15, 0.03, 0.06), "#a99e7e", Vector3(0, 0.014, -0.07), Vector3(0.3, 0, 0))
	for r in 4:
		for c in 4:
			var last := c == 3
			k.box(Vector3(0.026, 0.01, 0.022), "#e4572e" if last and r == 3 else "#7c8480" if last else "#3a4340", Vector3(-0.05 + c * 0.033, 0.021, -0.02 + r * 0.03))
	# The window lies on the slope, with a dark rim to it and a sum already in it.
	k.box(Vector3(0.126, 0.004, 0.044), "#2b332c", Vector3(0, 0.043, -0.07), Vector3(0.3, 0, 0))
	k.box(Vector3(0.116, 0.004, 0.034), "#7f9466", Vector3(0, 0.045, -0.07), Vector3(0.3, 0, 0))
	for i in 3:
		k.box(Vector3(0.014, 0.004, 0.022), "#1d2b1c", Vector3(-0.002 + i * 0.021, 0.0475, -0.07), Vector3(0.3, 0, 0))
	n.add_child(k.done())
	return n
