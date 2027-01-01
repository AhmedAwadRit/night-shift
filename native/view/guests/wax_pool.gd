extends MeshInstance3D
# What runs off somebody who gets shorter while they wait. It lies where they stood, grows with
# guest.melt, and is trodden away again once they have gone. Above the floor only: what is in the floor drips by itself.

const WAX := Color("#e6dcc0")
const ROUND := 22

static var _mesh: ArrayMesh

var _r := 0.0


func _init(at: Vector3, turn: float) -> void:
	name = "Wax"
	top_level = true
	position = at + Vector3(0, 0.004, 0)
	rotation.y = turn
	if not _mesh:
		_mesh = _pool()
	mesh = _mesh
	material_override = HouseMaterial.plain(WAX)
	material_override.set_shader_parameter("shine", 0.55)
	layers = Stage.ABOVE
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	scale = Vector3.ONE * 0.01


## Each frame: how much has run down, 0 to 1, and whether they still stand there.
func tick(melt: float, here: bool, dt: float) -> void:
	_r = lerpf(_r, 0.16 + 0.24 * sqrt(melt), 1.0 - exp(-dt * 1.5)) if here else maxf(0.0, _r - dt * 0.07)
	scale = Vector3(maxf(0.01, _r), 1.0, maxf(0.01, _r))
	visible = _r > 0.02


## Flat, with a rounded rim and tongues that got further than the rest.
static func _pool() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	var rim := func(i: int, s: float) -> Vector3:
		var a := TAU * i / ROUND
		var r := 0.86 + 0.12 * sin(a * 3.0 + 1.0) + 0.09 * sin(a * 5.0 + 4.0) + 0.06 * sin(a * 9.0)
		return Vector3(sin(a) * r * s, [0.014, 0.011, 0.0][[0.0, 0.88, 1.0].find(s)], cos(a) * r * s)
	for i in ROUND:
		st.add_vertex(rim.call(0, 0.0))
		st.add_vertex(rim.call(i + 1, 0.88))
		st.add_vertex(rim.call(i, 0.88))
		for v: Array in [[i, 0.88], [i + 1, 0.88], [i + 1, 1.0], [i, 0.88], [i + 1, 1.0], [i, 1.0]]:
			st.add_vertex(rim.call(v[0], v[1]))
	st.generate_normals()
	return st.commit()
