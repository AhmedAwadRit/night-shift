extends Node3D
# Ice somebody left on the floor. It grows out from their feet, lies there, and melts away from the
# edges. Only above the floor: the mirror is under it, and shows through where the ice is clear.

const SHADER := preload("res://shaders/ice.gdshader")
## Seconds it takes to spread, and to melt in the end.
const GROW := 0.9
const MELT := 3.0

static var _shape: QuadMesh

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
			d.layers = Stage.ABOVE
			d.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			d.set_meta("whole", z.t)
			add_child(d)
			_discs[z] = d
		var left := clampf(z.t / MELT, 0.0, 1.0)
		var out := clampf((float(d.get_meta("whole")) - z.t) / GROW, 0.0, 1.0)
		d.set_instance_shader_parameter("reach", z.r * minf(left + 0.05, 1.0) * (0.25 + 0.75 * ease(out, 0.35)))
		d.set_instance_shader_parameter("melt", 1.0 - left)
	if _discs.size() > n:
		for z: Zone in _discs.keys():
			if not z in zones:
				_discs[z].queue_free()
				_discs.erase(z)


func clear() -> void:
	for z in _discs:
		_discs[z].queue_free()
	_discs.clear()


static func _make() -> QuadMesh:
	if not _shape:
		_shape = QuadMesh.new()
		_shape.orientation = PlaneMesh.FACE_Y
		# The rules' widest patch reaches 1.7 tiles, its lobes a fifth further.
		_shape.size = Vector2(4.6, 4.6)
		var m := ShaderMaterial.new()
		m.shader = SHADER
		m.render_priority = 2
		_shape.material = m
	return _shape
