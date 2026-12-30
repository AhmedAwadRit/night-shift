extends Node3D
# Whatever stands still throws its shadow in a few large pieces instead of hundreds of small
# ones. A lamp draws all its shadows again whenever anybody near it moves, which is always,
# and that costs by the piece, not by the size.

const CELL := 5.0      # tiles to a piece, so that a lamp can leave out what is far from it
const WAIT := 0.3      # seconds after the last change: putting a fitting down never stutters

var _things: Array = []
var _asleep: Array[GeometryInstance3D] = []
var _wait := -1.0
var _stuff := StandardMaterial3D.new()


func _init() -> void:
	name = "Shade"
	_stuff.cull_mode = BaseMaterial3D.CULL_DISABLED


## These stand still from now on. Until the pieces are made everything throws its own shadow.
func still(things: Array) -> void:
	_things = things
	_wake()
	_wait = WAIT


func tick(dt: float) -> void:
	if _wait >= 0.0:
		_wait -= dt
		if _wait < 0.0:
			make()


func make() -> void:
	_wake()
	_wait = -1.0
	var piles := {}
	for n: Variant in _things:
		if not is_instance_valid(n) or not n.is_inside_tree():
			continue
		var all: Array = n.find_children("*", "MeshInstance3D", true, false)
		if n is MeshInstance3D:
			all.append(n)
		for m: MeshInstance3D in all:
			var parts := _solid_parts(m)
			if parts.is_empty():
				continue
			var middle := m.global_transform * m.get_aabb().get_center()
			var cell := Vector2i(floori(middle.x / CELL), floori(middle.z / CELL))
			if not piles.has(cell):
				piles[cell] = SurfaceTool.new()
			for i in parts:
				piles[cell].append_from(m.mesh, i, m.global_transform)
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_asleep.append(m)
	for cell: Vector2i in piles:
		var a: Array = piles[cell].commit_to_arrays()
		for i in Mesh.ARRAY_MAX:
			if i != Mesh.ARRAY_VERTEX and i != Mesh.ARRAY_INDEX:
				a[i] = null
		var whole := ArrayMesh.new()
		whole.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		var g := MeshInstance3D.new()
		g.mesh = whole
		g.material_override = _stuff
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		add_child(g)


func _wake() -> void:
	for g in _asleep:
		if is_instance_valid(g):
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_asleep.clear()
	for c in get_children():
		remove_child(c)
		c.queue_free()


## The parts of a mesh that can go into the pile. None if it moves by its bones, throws no
## shadow of its own, or has holes cut into it, which only its own material knows.
static func _solid_parts(m: MeshInstance3D) -> PackedInt32Array:
	var out := PackedInt32Array()
	if m.mesh == null or m.skin or m.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_ON or not m.is_visible_in_tree():
		return out
	for i in m.mesh.get_surface_count():
		var s := m.get_active_material(i) as ShaderMaterial
		if s and s.shader in [HouseMaterial.CUT, HouseMaterial.CUT_TWO]:
			return PackedInt32Array()
		if not (s and s.shader in [HouseMaterial.GLASS, HouseMaterial.GLASS_TWO]):
			out.append(i)
	return out
