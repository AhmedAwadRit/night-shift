extends Node3D
# Ice somebody left on the floor. A pale skin with cracks in it, that shrinks away at the edges as
# it melts. Only above the floor: the mirror is under it.

const Kit := preload("res://view/room/kit.gd")

static var _shape: ArrayMesh

var _discs := {}


func _init() -> void:
	name = "Ice"


## One for each patch the rules have, and none for those that have melted.
func show_zones(zones: Array[Zone]) -> void:
	var n := 0
	for z in zones:
		if z.kind != "ice":
			continue
		n += 1
		var d: MeshInstance3D = _discs.get(z)
		if not d:
			d = MeshInstance3D.new()
			d.mesh = _make()
			d.position = Vector3(z.x, 0.012, z.z)
			d.rotation.y = z.x * 2.7
			d.layers = Stage.ABOVE
			d.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(d)
			_discs[z] = d
		var k := z.r * minf(1.0, z.t / 3.0 + 0.05)
		d.scale = Vector3(k, 1.0, k)
	if _discs.size() > n:
		for z: Zone in _discs.keys():
			if not z in zones:
				_discs[z].queue_free()
				_discs.erase(z)


func clear() -> void:
	for z in _discs:
		_discs[z].queue_free()
	_discs.clear()


static func _make() -> ArrayMesh:
	if _shape:
		return _shape
	const N := 11
	var rim: Array[Vector3] = []
	for i in N:
		rim.append(Vector3(cos(TAU * i / N), 0, sin(TAU * i / N)) * (0.82 + (i * 37 % 10) * 0.03))
	_shape = ArrayMesh.new()
	var skin := SurfaceTool.new()
	skin.begin(Mesh.PRIMITIVE_TRIANGLES)
	skin.set_normal(Vector3.UP)
	for i in N:
		for p: Vector3 in [Vector3.ZERO, rim[i], rim[(i + 1) % N]]:
			skin.add_vertex(p)
	skin.set_material(_clear(Color(0.75, 0.92, 1.0, 0.27), 2))
	skin.commit(_shape)
	# Cracks run from the middle to the edge and fork once. A drawn pixel and a half wide.
	var cracks := SurfaceTool.new()
	cracks.begin(Mesh.PRIMITIVE_TRIANGLES)
	cracks.set_normal(Vector3.UP)
	for i: int in [0, 3, 5, 8]:
		var mid := rim[i] * 0.46 + rim[(i + 4) % N] * 0.1
		_line(cracks, rim[(i + 6) % N] * 0.12, mid)
		_line(cracks, mid, rim[i] * 0.93)
		_line(cracks, mid, rim[(i + 1) % N] * 0.8)
	cracks.set_material(_clear(Color(0.93, 1.0, 1.0, 0.5), 3))
	cracks.commit(_shape)
	return _shape


static func _line(st: SurfaceTool, a: Vector3, b: Vector3) -> void:
	var side := (b - a).cross(Vector3.UP).normalized() * 0.012
	for p: Vector3 in [a - side, a + side, b + side, a - side, b + side, b - side]:
		st.add_vertex(p + Vector3(0, 0.002, 0))


static func _clear(c: Color, first: int) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = c
	m.render_priority = first
	return m
