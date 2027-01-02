extends Node3D
# Marks on the floor that are for the player and not in the shop: brackets round what the button
# would use, and while something is being placed, the tiles it covers and the ones to keep clear.
# Only above the floor; the mirror knows nothing of them.

const LONG := 0.24
const WIDE := 0.047
const ORANGE := Color("#ffb02e")
const GOOD := Color(0.3, 1.0, 0.6, 0.34)
const BAD := Color(1.0, 0.24, 0.12, 0.46)
const KEEP := Color(1.0, 0.7, 0.12, 0.2)
const LINES := Color(0.03, 0.12, 0.1, 0.5)
## Over the floor, in this order: grid, tiles, brackets.
const UP := [0.008, 0.014, 0.02]

var _brackets := MeshInstance3D.new()
var _pads := MeshInstance3D.new()
var _grid := MeshInstance3D.new()
var _pad_mat: StandardMaterial3D
var _room := Vector2i()
var _pad_key := ""


func _init() -> void:
	name = "Marks"
	var corners := ArrayMesh.new()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		var c := s * 0.5
		_rect(st, c, c - Vector2(s.x * LONG, s.y * WIDE))
		_rect(st, c - Vector2(0, s.y * WIDE), c - Vector2(s.x * WIDE, s.y * LONG))
	st.commit(corners)
	_brackets.mesh = corners
	_brackets.material_override = _flat(ORANGE, true, 9)
	_pad_mat = _flat(GOOD, true, 8)
	_pads.material_override = _pad_mat
	_grid.mesh = null
	for i in 3:
		var n: MeshInstance3D = [_grid, _pads, _brackets][i]
		n.name = ["Grid", "Pads", "Brackets"][i]
		n.position.y = UP[i]
		n.layers = Stage.ABOVE
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.visible = false
		add_child(n)


static func _flat(c: Color, over_all: bool, first: int) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = c
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.no_depth_test = over_all
	m.render_priority = first
	return m


static func _rect(st: SurfaceTool, a: Vector2, b: Vector2) -> void:
	var lo := a.min(b)
	var hi := a.max(b)
	st.set_normal(Vector3.UP)
	for p: Vector2 in [lo, Vector2(hi.x, lo.y), hi, lo, hi, Vector2(lo.x, hi.y)]:
		st.add_vertex(Vector3(p.x, 0, p.y))


# ------------------------------------------------------------------ brackets

## Round a patch of floor, from its middle. Nothing if there is no size. `up`: on top of something that high.
func ring(middle: Vector2, size: Vector2, up := 0.0) -> void:
	_brackets.visible = size.x > 0.0
	if _brackets.visible:
		_brackets.transform = Transform3D(Basis.from_scale(Vector3(size.x, 1, size.y)), Vector3(middle.x, up + UP[2], middle.y))


## The same round something that hangs on the west wall: `size` is how high and how wide.
func ring_wall(middle: Vector3, size: Vector2) -> void:
	_brackets.visible = true
	_brackets.transform = Transform3D(Basis(Vector3(0, size.x, 0), Vector3(1, 0, 0), Vector3(0, 0, size.y)), middle)


# ------------------------------------------------------------------ placing

func plan(save: Save, kind: String, x: int, z: int, rot: int, fits: bool) -> void:
	_lay_grid(save)
	var f := Shop.footprint(kind, rot)
	var key := "%dx%d" % [f.w, f.d]
	if key != _pad_key:
		_pad_key = key
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in f.w * f.d:
			var o := Vector2(i % f.w, i / f.w) + Vector2(0.03, 0.03)
			_rect(st, o, o + Vector2(0.94, 0.94))
		_pads.mesh = st.commit()
	_pads.position = Vector3(x, UP[1], z)
	_pad_mat.albedo_color = GOOD if fits else BAD
	_pads.visible = true
	_grid.visible = true


func unplan() -> void:
	_pads.visible = false
	_grid.visible = false


## A line between all tiles, and an amber pad where a door or a customer needs the room.
func _lay_grid(save: Save) -> void:
	var dm := Shop.dims(save)
	if _room == Vector2i(dm.w, dm.d):
		return
	_room = Vector2i(dm.w, dm.d)
	var lines := SurfaceTool.new()
	lines.begin(Mesh.PRIMITIVE_TRIANGLES)
	const T := 0.016
	for x in range(2, dm.w + 1):
		_rect(lines, Vector2(x - T, 0), Vector2(x + T, dm.d))
	for z in dm.d + 1:
		_rect(lines, Vector2(2, z - T), Vector2(dm.w, z + T))
	lines.set_material(_flat(LINES, false, 2))
	var keep := SurfaceTool.new()
	keep.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tiles := [Vector2(3, 0), Vector2(4, 0), Vector2(4, 1)]
	for i in dm.spots:
		tiles.append(Vector2(2, floori(Shop.spot_z(i, dm))))
	for t: Vector2 in tiles:
		_rect(keep, t + Vector2(0.06, 0.06), t + Vector2(0.94, 0.94))
	keep.set_material(_flat(KEEP, false, 2))
	_grid.mesh = keep.commit(lines.commit())
