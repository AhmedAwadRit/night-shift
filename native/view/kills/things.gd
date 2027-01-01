extends RefCounted
# Small things a scene needs and nobody else: a wick, a straw, a thread, a key, a spring, a label.
# Each is a Node3D with its origin where it is fastened, made here out of what Godot has lying about.

const Models := preload("res://view/room/models.gd")
const FONT := preload("res://assets/fonts/Galmuri11-Bold.ttf")
const BRASS := "#cf9a2c"
const STEEL := "#93a2aa"


static func _piece(mesh: Mesh, colour: String, shine := 0.2, layers := Stage.ABOVE) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = mesh
	n.material_override = HouseMaterial.plain(Color(colour))
	n.material_override.set_shader_parameter("shine", shine)
	n.layers = layers
	return n


## A stick one long, standing on its origin: lay() puts it between two places.
static func rod(r: float, colour: String, layers := Stage.ABOVE, shine := 0.2) -> Node3D:
	var c := CylinderMesh.new()
	c.top_radius = r
	c.bottom_radius = r
	c.height = 1.0
	c.radial_segments = 7
	c.rings = 1
	var out := Node3D.new()
	var n := _piece(c, colour, shine, layers)
	n.position.y = 0.5
	out.add_child(n)
	return out


static func lay(n: Node3D, a: Vector3, b: Vector3) -> void:
	var d := b - a
	var l := maxf(0.001, d.length())
	var y := d / l
	var x := y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized()
	n.transform = Transform3D(Basis(x, y * l, x.cross(y)), a)


## For winding. It goes in along -Z: its handle is the two rings at +Z.
static func key(size := 1.0, layers := Stage.BOTH) -> Node3D:
	var out := Node3D.new()
	var stem := CylinderMesh.new()
	stem.top_radius = 0.019 * size
	stem.bottom_radius = 0.019 * size
	stem.height = 0.17 * size
	stem.radial_segments = 8
	var s := _piece(stem, BRASS, 0.7, layers)
	s.rotation.x = PI / 2
	s.position.z = 0.085 * size
	out.add_child(s)
	var ring := TorusMesh.new()
	ring.inner_radius = 0.036 * size
	ring.outer_radius = 0.074 * size
	ring.rings = 14
	ring.ring_segments = 6
	for k: float in [-1.0, 1.0]:
		var r := _piece(ring, BRASS, 0.7, layers)
		r.rotation.x = PI / 2
		r.scale = Vector3(1.0, 0.8, 1.15)
		r.position = Vector3(0.062 * k * size, 0, 0.19 * size)
		out.add_child(r)
	return out


## Steel, one high, standing on its origin. Scale its y.
static func spring(r := 0.055, turns := 7.0, wire := 0.010) -> Node3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var steps := int(turns * 12)
	var ring := func(i: int, k: int) -> Vector3:
		var a := TAU * turns * i / steps
		var b := TAU * k / 5.0
		var o := Vector3(sin(a), 0, cos(a))
		# The wire is made for being three times as long as it is now.
		return o * (r + wire * cos(b)) + Vector3(0, float(i) / steps + wire * 2.2 * sin(b), 0)
	for i in steps:
		for k in 5:
			for v: Array in [[0, 0], [0, 1], [1, 1], [0, 0], [1, 1], [1, 0]]:
				st.add_vertex(ring.call(i + v[0], k + v[1]))
	st.generate_normals()
	var out := Node3D.new()
	out.add_child(_piece(st.commit(), STEEL, 0.8))
	return out


## Brown card on a string, with something written on it. It hangs from its origin and looks along +Z.
static func label(text: String) -> Node3D:
	var out := Node3D.new()
	var card := BoxMesh.new()
	card.size = Vector3(0.21, 0.13, 0.006)
	var c := _piece(card, "#d8b67c", 0.05)
	c.position.y = -0.16
	out.add_child(c)
	var hole := BoxMesh.new()
	hole.size = Vector3(0.022, 0.022, 0.009)
	var h := _piece(hole, "#8a2a20")
	h.position.y = -0.112
	out.add_child(h)
	var string := rod(0.004, "#f2eee2")
	out.add_child(string)
	lay(string, Vector3(0, -0.11, 0.0), Vector3.ZERO)
	for side: float in [1.0, -1.0]:
		var l := Label3D.new()
		l.text = text
		l.font = FONT
		l.font_size = 24
		l.pixel_size = 0.0033
		l.modulate = Color("#2c1a12")
		l.outline_size = 0
		l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		l.alpha_cut = Label3D.ALPHA_CUT_DISCARD
		l.double_sided = false
		l.layers = Stage.ABOVE
		l.position = Vector3(0, -0.172, 0.005 * side)
		l.rotation.y = 0.0 if side > 0.0 else PI
		out.add_child(l)
	return out


## The fire off the top of a candle, by itself, standing on its origin.
static func flame(size := 1.0) -> Node3D:
	var all := Models.get_one("creatures", "wax")
	var from := Models.part(all, "flame") as MeshInstance3D
	var out := Node3D.new()
	var n := MeshInstance3D.new()
	n.mesh = from.mesh
	n.layers = Stage.BOTH
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var b := n.mesh.get_aabb()
	n.position = -Vector3(b.get_center().x, b.position.y, b.get_center().z) * size
	n.scale = Vector3.ONE * size
	out.add_child(n)
	all.free()
	return out
