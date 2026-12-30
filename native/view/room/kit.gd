extends RefCounted
# Plain painted shapes put together into one mesh, for the few things nobody models: marks on the
# floor, and the building until its own model is there. Colours are as painted, one for each shape.
#
#   var k := Kit.new()
#   k.box(Vector3(1, 0.1, 0.2), "#e6eee6", Vector3(2, 0.52, 0))     size, colour, middle of its foot
#   node.add_child(k.done())                                         a MeshInstance3D

const SIDES := [Vector3.RIGHT, Vector3.LEFT, Vector3.UP, Vector3.DOWN, Vector3.BACK, Vector3.FORWARD]

static var _paint: ShaderMaterial
static var _shine: ShaderMaterial

var _st := SurfaceTool.new()
var _any := false


func _init() -> void:
	_st.begin(Mesh.PRIMITIVE_TRIANGLES)


func box(size: Vector3, colour: Variant, foot: Vector3, turn := Vector3.ZERO) -> void:
	var t := Transform3D(Basis.from_euler(turn), foot)
	var h := size / 2.0
	_st.set_color(Color(colour).srgb_to_linear())
	for n: Vector3 in SIDES:
		var u := Vector3(n.y, n.z, n.x)
		var v := n.cross(u)
		_st.set_normal(t.basis * n)
		var c := n * h + Vector3(0, h.y, 0)
		for q: Vector2 in [Vector2(-1, -1), Vector2(1, 1), Vector2(1, -1), Vector2(-1, -1), Vector2(-1, 1), Vector2(1, 1)]:
			_st.add_vertex(t * (c + u * h * q.x + v * h * q.y))
	_any = true


## A round thing standing on its foot: [height, radius] from the bottom up.
func round_(rings: Array, colour: Variant, foot: Vector3, turn := Vector3.ZERO, sides := 10) -> void:
	var t := Transform3D(Basis.from_euler(turn), foot)
	_st.set_color(Color(colour).srgb_to_linear())
	var at := func(r: Array, i: int) -> Vector3:
		var a := TAU * i / sides
		return Vector3(cos(a) * r[1], r[0], sin(a) * r[1])
	for k in rings.size() - 1:
		for i in sides:
			_quad(t, at.call(rings[k], i), at.call(rings[k], i + 1), at.call(rings[k + 1], i + 1), at.call(rings[k + 1], i))
	for end: int in [0, rings.size() - 1]:
		var r: Array = rings[end]
		if r[1] < 0.002:
			continue
		var c := Vector3(0, r[0], 0)
		for i in sides:
			if end:
				_tri(t, c, at.call(r, i), at.call(r, i + 1))
			else:
				_tri(t, c, at.call(r, i + 1), at.call(r, i))
	_any = true


## Skin between rings of points, all with as many of them, from the bottom up, going round from
## +x towards +z. No lids.
func loft(rings: Array, colour: Variant) -> void:
	_st.set_color(Color(colour).srgb_to_linear())
	for k in rings.size() - 1:
		var a: Array = rings[k]
		var b: Array = rings[k + 1]
		for i in a.size():
			var j := (i + 1) % a.size()
			_quad(Transform3D(), a[i], a[j], b[j], b[i])
	_any = true


func _quad(t: Transform3D, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	_tri(t, a, b, c)
	_tri(t, a, c, d)


func _tri(t: Transform3D, a: Vector3, b: Vector3, c: Vector3) -> void:
	var n := (c - a).cross(b - a)
	if n.length_squared() < 1e-12:
		return
	_st.set_normal(t.basis * n.normalized())
	for p in [a, b, c]:
		_st.add_vertex(t * p)


func mesh() -> ArrayMesh:
	return _st.commit() if _any else ArrayMesh.new()


## `lit` false: it shines by itself, as bright as it is painted.
func done(lit := true) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh()
	m.material_override = paint() if lit else shine()
	if not lit:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


static func paint() -> ShaderMaterial:
	if not _paint:
		_paint = HouseMaterial.plain(Color.WHITE)
		_paint.set_shader_parameter("vertex_colour", true)
	return _paint


static func shine() -> ShaderMaterial:
	if not _shine:
		_shine = HouseMaterial.plain(Color.WHITE)
		_shine.set_shader_parameter("vertex_colour", true)
		_shine.set_shader_parameter("emission", Color.WHITE)
	return _shine


## An upright sheet, its foot in the middle, facing +z before it is turned. `uv` is which part of
## the picture it shows, more than 1 to repeat it.
static func card(size: Vector2, uv := Rect2(0, 0, 1, 1)) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.BACK)
	st.set_color(Color.WHITE)
	for q: Vector2 in [Vector2(0, 0), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0), Vector2(0, 1), Vector2(1, 1)]:
		st.set_uv(uv.position + Vector2(q.x, 1.0 - q.y) * uv.size)
		st.add_vertex(Vector3((q.x - 0.5) * size.x, q.y * size.y, 0))
	return st.commit()


## A thing to look at, not to walk into: throws no shadow.
static func hang(on: Node, m: Mesh, material: Material, at: Vector3, turn := 0.0) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = m
	n.material_override = material
	n.position = at
	n.rotation.y = turn
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	on.add_child(n)
	return n


## A picture painted dot by dot: `ink` is asked for the colour of each. Top row first.
static func picture(w: int, h: int, ink: Callable) -> ImageTexture:
	var im := Image.create_empty(w, h, false, Image.FORMAT_RGBA8)
	for y in h:
		for x in w:
			im.set_pixel(x, y, ink.call(x, y))
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)


## Lighter or darker by a share of what is left either way.
static func tone(c: Color, k: float) -> Color:
	return c.lerp(Color.WHITE if k > 0.0 else Color.BLACK, absf(k))


static func chance(x: float, y: float, s := 0.0) -> float:
	var v := sin(x * 127.1 + y * 311.7 + s * 74.7) * 43758.5453
	return v - floorf(v)
