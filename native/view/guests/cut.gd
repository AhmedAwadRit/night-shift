extends RefCounted
# The clerk is a man or a woman. There is one body and one set of clothes, all of it cut on the same man; for a woman
# everything is taken in and let out on the bones it hangs on: shoulders, arms, waist, hips, neck and jaw. Each point
# moves by where it is and not by what it belongs to, so a shirt stays under its apron and an arm in its sleeve, and
# whatever is cut for him one day fits her as well. Hands and feet stay as they are: they hold things and stand on things.

## How wide and how deep she is next to him, by height in metres at rest.
const TRUNK: Array[Vector3] = [
	Vector3(0.66, 1.0, 1.02), Vector3(0.74, 1.06, 1.06), Vector3(0.82, 1.05, 1.05), Vector3(0.89, 0.95, 0.96), Vector3(0.96, 0.83, 0.88),
	Vector3(1.03, 0.86, 0.95), Vector3(1.10, 0.9, 1.0), Vector3(1.18, 0.88, 0.92), Vector3(1.25, 0.84, 0.86), Vector3(1.30, 0.8, 0.84),
]
## The shoulders come in by this much, and less and less down the arm: the hands stay where they were.
const IN := 0.024
const META := "as_cut"

static var _made := {}


## Everything that bends with this body, as he or as she would have it. As often as you like.
static func fit(b: Body, woman: bool) -> void:
	for m: MeshInstance3D in b.skeleton.find_children("*", "MeshInstance3D", true, false):
		if not m.skin or not m.mesh:
			continue
		var as_cut: Mesh = m.get_meta(META, m.mesh)
		if not woman and m.mesh == as_cut:
			continue
		m.set_meta(META, as_cut)
		var own: Array[Material] = []
		for i in m.get_surface_override_material_count():
			own.append(m.get_surface_override_material(i))
		m.mesh = _hers(as_cut, m.skin, b.skeleton) if woman else as_cut
		for i in own.size():
			m.set_surface_override_material(i, own[i])


static func _hers(mesh: Mesh, skin: Skin, sk: Skeleton3D) -> Mesh:
	if _made.has(mesh):
		return _made[mesh]
	var out := ArrayMesh.new()
	# What is done to a point, by the bone it goes with: [how, from, along, length, how thick she is there].
	var ways: Array = []
	for i in skin.get_bind_count():
		var bone := skin.get_bind_bone(i)
		var who := String(skin.get_bind_name(i))
		if bone < 0:
			bone = sk.find_bone(who)
		ways.append(_way(sk, sk.get_bone_name(bone)))
	for s in mesh.get_surface_count():
		var a := mesh.surface_get_arrays(s)
		var at: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var bones: PackedInt32Array = a[Mesh.ARRAY_BONES]
		var weights: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
		var n := bones.size() / maxi(1, at.size())
		for v in at.size():
			var p := at[v]
			var to := Vector3.ZERO
			var all := 0.0
			for k in n:
				var w := weights[v * n + k]
				if w > 0.0:
					to += _moved(p, ways[bones[v * n + k]]) * w
					all += w
			if all > 0.0:
				at[v] = to / all
		a[Mesh.ARRAY_VERTEX] = at
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS if n == 8 else 0)
		out.surface_set_material(s, mesh.surface_get_material(s))
	_made[mesh] = out
	return out


static func _way(sk: Skeleton3D, bone: String) -> Array:
	var side := bone.right(2)
	match bone.trim_suffix(side) if side in ["_l", "_r"] else bone:
		"upperarm":
			return _limb(sk, "upperarm" + side, "lowerarm" + side, 0.84, IN, 0.5)
		"lowerarm":
			return _limb(sk, "lowerarm" + side, "hand" + side, 0.84, IN * 0.5, 0.0)
		"thigh":
			return _limb(sk, "thigh" + side, "calf" + side, 0.95, 0.0, 0.0)
		"calf":
			return _limb(sk, "calf" + side, "foot" + side, 0.88, 0.0, 0.0)
		"pelvis", "spine_01", "spine_02", "spine_03", "clavicle", "neck_01":
			return ["trunk"]
		"head", "crown":
			return ["head"]
	return []


static func _limb(sk: Skeleton3D, from: String, to: String, thick: float, inwards: float, rest: float) -> Array:
	var a := sk.get_bone_global_rest(sk.find_bone(from)).origin
	var b := sk.get_bone_global_rest(sk.find_bone(to)).origin
	return ["limb", a, (b - a).normalized(), a.distance_to(b), thick, -signf(a.x) * inwards, rest]


static func _moved(p: Vector3, way: Array) -> Vector3:
	if not way:
		return p
	match way[0]:
		"limb":
			var along: float = (p - way[1]).dot(way[2])
			var t := clampf(along / way[3], 0.0, 1.0)
			var middle: Vector3 = way[1] + way[2] * along
			# Cuffs end at the wrist and trousers on the shoe: there it is as thick as it was.
			var thick: float = way[4] if way[6] > 0.0 else lerpf(way[4], 1.0, smoothstep(0.7, 1.0, t))
			return middle + (p - middle) * thick + Vector3(lerpf(way[5], way[5] * way[6], t), 0, 0)
		"head":
			# The jaw is narrower. From the eyes up there is nothing between them.
			var k := smoothstep(1.43, 1.30, p.y)
			return Vector3(p.x * (1.0 - 0.12 * k), p.y + 0.006 * k, p.z * (1.0 - 0.05 * k))
	var i := 0
	while i < TRUNK.size() - 2 and p.y > TRUNK[i + 1].x:
		i += 1
	var f := TRUNK[i].lerp(TRUNK[i + 1], clampf((p.y - TRUNK[i].x) / (TRUNK[i + 1].x - TRUNK[i].x), 0.0, 1.0))
	var out := Vector3(p.x * f.y, p.y, p.z * f.z)
	if p.z > 0.0:
		var wide := maxf(0.0, absf(p.x) - 0.06) / 0.05
		var high := (p.y - 1.07) / 0.055
		out.z += 0.03 * exp(-wide * wide - high * high) * smoothstep(0.0, 0.05, p.z)
	return out
