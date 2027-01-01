extends RefCounted
# Taking somebody apart. Their clothes, hair and hat are whatever they had on.
#
#   Carve.dress(body)                 a living body, or anything, that may now be cut or sink through the floor
#   var whole := Carve.bake(body)     a still copy of it in this very pose, its origin between their feet
#   Carve.between(node, a, b)         of that only what lies between two heights is drawn: a slice
#   Carve.shards(whole, 18)           a Node3D for each piece it breaks into, each about its own middle

const SHADER := preload("res://view/kills/carved.gdshader")
## How an apron with nobody in it lies, hangs or comes down: see apron().
enum { FLAT, HUNG, WORN }
const KEYS := ["albedo", "albedo_texture", "vertex_colour", "emission_texture", "emission", "emission_energy", "shine", "body"]

static var _done := {}


static func _stuff(m: Material) -> ShaderMaterial:
	var was := m as ShaderMaterial
	if not was or was.shader == SHADER:
		return was
	if _done.has(was) and not was.resource_name.contains("_cut"):
		return _done[was]
	var now := ShaderMaterial.new()
	now.resource_name = was.resource_name
	now.shader = SHADER
	for k: String in KEYS:
		var v: Variant = was.get_shader_parameter(k)
		if v != null:
			now.set_shader_parameter(k, v)
	now.set_shader_parameter("holes", was.shader == HouseMaterial.CUT or was.shader == HouseMaterial.CUT_TWO)
	_done[was] = now
	return now


static func meshes(n: Node) -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		if m.mesh and m.visible and m.layers & (Stage.BOTH | Stage.ABOVE):
			out.append(m)
	return out


static func dress(b: Node) -> void:
	for m in meshes(b):
		for i in m.mesh.get_surface_count():
			var was := m.get_active_material(i)
			var now := _stuff(was)
			m.set_surface_override_material(i, now)
			if b is Body:
				for k: String in b._faces:
					if b._faces[k][0] == was:
						b._faces[k][0] = now


## Everything that can be seen of them above the floor, as it is at this moment.
static func bake(b: Body) -> Node3D:
	var out := Node3D.new()
	out.name = "Carved"
	var here := Transform3D(Basis(Vector3.UP, b.global_rotation.y), b.global_position).affine_inverse()
	for m in meshes(b):
		var mesh: ArrayMesh = m.mesh as ArrayMesh
		if not mesh:
			continue
		if m.skin:
			mesh = m.bake_mesh_from_current_skeleton_pose()
		var t := here * m.global_transform
		var turn := Transform3D(t.basis.orthonormalized(), Vector3())
		var now := ArrayMesh.new()
		for i in mesh.get_surface_count():
			var a := mesh.surface_get_arrays(i)
			a[Mesh.ARRAY_VERTEX] = t * (a[Mesh.ARRAY_VERTEX] as PackedVector3Array)
			if a[Mesh.ARRAY_NORMAL] != null:
				a[Mesh.ARRAY_NORMAL] = turn * (a[Mesh.ARRAY_NORMAL] as PackedVector3Array)
			a[Mesh.ARRAY_BONES] = null
			a[Mesh.ARRAY_WEIGHTS] = null
			a[Mesh.ARRAY_TANGENT] = null
			now.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
			now.surface_set_material(i, _stuff(m.get_active_material(i)))
		var n := MeshInstance3D.new()
		n.name = m.name
		n.mesh = now
		n.layers = Stage.ABOVE
		out.add_child(n)
	return out


## The same pieces once more. Meshes are shared.
static func copy(n: Node3D) -> Node3D:
	var out := Node3D.new()
	for m: MeshInstance3D in n.get_children():
		var c := MeshInstance3D.new()
		c.name = m.name
		c.mesh = m.mesh
		c.layers = m.layers
		out.add_child(c)
	return out


static func say(n: Node, what: String, v: Variant) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		m.set_instance_shader_parameter(what, v)


static func between(n: Node, low: float, high: float, bones: Array = []) -> void:
	say(n, "above", Vector4(0, 1, 0, low))
	say(n, "below", Vector4(0, 1, 0, high))
	for i in mini(2, bones.size()):
		say(n, ["bone_a", "bone_b"][i], bones[i])


## Broken where it is brittle: along the edges of its own triangles.
static func shards(n: Node3D, many: int, seed_ := 3) -> Array[Node3D]:
	var r := RandomNumberGenerator.new()
	r.seed = seed_
	var at := PackedVector3Array()
	var all := PackedVector3Array()
	for m: MeshInstance3D in n.get_children():
		for i in m.mesh.get_surface_count():
			all.append_array(m.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX])
	while at.size() < many:
		at.append(all[r.randi() % all.size()] + Vector3(r.randf() - 0.5, r.randf() - 0.5, r.randf() - 0.5) * 0.08)
	var out: Array[Node3D] = []
	for i in many:
		out.append(Node3D.new())
	for m: MeshInstance3D in n.get_children():
		for i in m.mesh.get_surface_count():
			var a := m.mesh.surface_get_arrays(i)
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var nn: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
			var uv: Variant = a[Mesh.ARRAY_TEX_UV]
			var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(v.size()))
			var vs: Array[PackedVector3Array] = []
			var ns: Array[PackedVector3Array] = []
			var us: Array[PackedVector2Array] = []
			for k in many:
				vs.append(PackedVector3Array())
				ns.append(PackedVector3Array())
				us.append(PackedVector2Array())
			for q in range(0, idx.size(), 3):
				var c := v[idx[q]]
				var best := 0
				var far := INF
				for k in many:
					var d := c.distance_squared_to(at[k])
					if d < far:
						far = d
						best = k
				for e in 3:
					var j := idx[q + e]
					vs[best].append(v[j] - at[best])
					ns[best].append(nn[j])
					us[best].append(uv[j] if uv != null else Vector2())
			for k in many:
				if vs[k].is_empty():
					continue
				var arr := []
				arr.resize(Mesh.ARRAY_MAX)
				arr[Mesh.ARRAY_VERTEX] = vs[k]
				arr[Mesh.ARRAY_NORMAL] = ns[k]
				arr[Mesh.ARRAY_TEX_UV] = us[k]
				var one := ArrayMesh.new()
				one.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
				one.surface_set_material(0, m.mesh.surface_get_material(i))
				var s := MeshInstance3D.new()
				s.mesh = one
				s.layers = Stage.ABOVE
				out[k].add_child(s)
	for k in many:
		out[k].position = at[k]
	return out.filter(func(p: Node3D) -> bool: return p.get_child_count() > 0)


# ------------------------------------------------------------------ the apron, when there is nobody in it

## The apron they had on, badge and all, empty. HUNG: by its strap from a nail, which is at its origin, and it
## looks along +Z. FLAT: in a heap on the floor, its origin in the middle. WORN: as if
## somebody still stood in it. The floor shows it too.
static func apron(b: Body, how: int) -> Node3D:
	var out := Node3D.new()
	out.name = "Apron"
	var here := Transform3D(b.global_transform.basis.orthonormalized(), b.global_position).affine_inverse()
	for m: MeshInstance3D in b.model.find_children("*", "MeshInstance3D", true, false):
		var id := String(m.name)
		if not m.visible or not (id.begins_with("apron") or id.begins_with("badge")) or not m.mesh is ArrayMesh:
			continue
		var t := (b.model.get_parent_node_3d() as Node3D).global_transform.affine_inverse() * b.skeleton.global_transform
		var now := ArrayMesh.new()
		for i in m.mesh.get_surface_count():
			# As it was made, standing still: whoever wore it bends it no longer.
			var a := m.mesh.surface_get_arrays(i)
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			for k in v.size():
				v[k] = _empty(t * v[k], how)
			a[Mesh.ARRAY_VERTEX] = v
			a[Mesh.ARRAY_BONES] = null
			a[Mesh.ARRAY_WEIGHTS] = null
			a[Mesh.ARRAY_TANGENT] = null
			var st := SurfaceTool.new()
			st.create_from_arrays(a)
			st.generate_normals()
			st.commit(now)
			now.surface_set_material(i, _plain(m.get_active_material(i)))
		var n := MeshInstance3D.new()
		n.name = id
		n.mesh = now
		n.layers = Stage.BOTH
		out.add_child(n)
	return out


static func _empty(p: Vector3, how: int) -> Vector3:
	if how == WORN:
		return p
	var x := p.x * (1.0 - 0.35 * smoothstep(1.0, 1.4, p.y))
	if how == HUNG:
		# Cloth has no belly of its own: it hangs together, in folds.
		var low := smoothstep(1.3, 0.5, p.y)
		return Vector3(x * (0.62 + 0.1 * low), p.y - 1.5, 0.035 + clampf(p.z, -0.2, 0.2) * 0.28 + 0.022 * sin(p.x * 26.0) * low)
	var q := Vector2(x * (1.05 - 0.3 * sin(p.y * 4.0)), (0.95 - p.y) * 0.8)
	var fold := absf(sin(q.x * 13.0 + q.y * 7.0)) * 0.05 + absf(sin(q.y * 15.0 - q.x * 5.0)) * 0.035
	return Vector3(q.x + 0.06 * sin(q.y * 9.0), 0.016 + fold * (0.5 + 0.5 * smoothstep(0.5, 0.0, q.length())) + (0.012 if p.z > 0.0 else 0.0), q.y + 0.05 * sin(q.x * 8.0))


## A material that is not cut any more, if it was.
static func _plain(m: Material) -> Material:
	for was: Variant in _done:
		if _done[was] == m:
			return was
	return m
