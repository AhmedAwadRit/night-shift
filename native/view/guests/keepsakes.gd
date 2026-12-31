extends RefCounted
# What the regulars have handed back, on the clerk's reflection. Each piece hangs on the bones it
# goes with and is built over a plain body, so that it looks right over an empty apron, over the
# whole clerk, and with any of the others. From the inside out: body, coat, apron, watch; the
# scarf over all, mittens over the sleeves, hat over the visor, boots over the shoes.
#
# An artist's own piece is used as soon as there is one: people/keepsake_<species>.glb, built on
# the people's skeleton at rest. Its stiff parts are named after the bones they go with (head,
# hand_l …); hung_<bone> goes with that bone too, but hangs straight down from its own middle.
# What is cut like clothes, with weights on the people's bones, bends with the body.

const Kit := preload("res://view/room/kit.gd")
const Models := preload("res://view/room/models.gd")
const MARK := "keepsake"

const SCARF := "#d23f34"
const CREAM := "#f5e9cf"
const TRENCH := "#b58f57"

static var _stuff: ShaderMaterial


## Everything of this kind that hangs on somebody.
static func worn(b: Body) -> Array[Node3D]:
	var out: Array[Node3D] = []
	if b.skeleton:
		for n in b.skeleton.get_children():
			if n.has_meta(MARK):
				out.append(n)
	return out


static func hang(b: Body, species: String) -> void:
	if not b.skeleton:
		return
	var id := "keepsake_" + species
	if Models.real("people", id):
		_made(b, Models.get_one("people", id))
		return
	match species:
		"moth":
			_scarf(b)
		"reservoir":
			_umbrella(b)
		"beetroot":
			_boots(b)
		"pigeons":
			_hat(b)
		"frost":
			_mittens(b)
		"statue":
			_watch(b)
		"fossil":
			_coat(b)


static func _made(b: Body, all: Node3D) -> void:
	for m: MeshInstance3D in all.find_children("*", "MeshInstance3D", true, false):
		if m.skin:
			_move(m, b.skeleton)
			m.transform = Transform3D()
			m.skeleton = ^".."
			m.set_meta(MARK, true)
	for part in all.get_children():
		var hangs := part.name.begins_with("hung_")
		var bone := part.name.trim_prefix("hung_")
		if part is Node3D and b.skeleton.find_bone(bone) >= 0:
			var on := _on(b, bone)
			if hangs:
				on = _hook(on, part.position)
				part.position = Vector3.ZERO
				_somebody(part)
			_move(part, on)
	all.free()


static func _move(n: Node, to: Node) -> void:
	n.owner = null
	n.get_parent().remove_child(n)
	to.add_child(n)


## The floor treats their reflection with care.
static func _somebody(n: Node) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false) + ([n] if n is MeshInstance3D else []):
		for i in m.mesh.get_surface_count():
			var stuff := m.get_active_material(i) as ShaderMaterial
			if stuff:
				stuff.set_shader_parameter("body", 1.0)


static func _hook(on: Node3D, at: Vector3) -> Node3D:
	var hook := Node3D.new()
	hook.set_script(preload("res://view/guests/hang_down.gd"))
	hook.position = at
	on.add_child(hook)
	return hook


## A place to hang things that goes with a bone, in the figure's own space: metres, left +x, up +y,
## ahead +z, with the arms and legs as they are at rest.
static func _on(b: Body, bone: String) -> Node3D:
	var s := b.skeleton
	var at := BoneAttachment3D.new()
	at.set_meta(MARK, true)
	s.add_child(at)
	at.bone_name = bone
	var n := Node3D.new()
	n.transform = s.get_bone_global_rest(s.find_bone(bone)).affine_inverse() * Models.within(s, b).affine_inverse()
	at.add_child(n)
	return n


## The shapes, in stuff that the floor takes for part of somebody.
static func _put(on: Node3D, k: Kit) -> void:
	if not _stuff:
		_stuff = Kit.paint().duplicate()
		_stuff.set_shader_parameter("body", 1.0)
	var m := k.done()
	m.material_override = _stuff
	on.add_child(m)


## Where a joint is at rest, in the figure's space.
static func _joint(b: Body, bone: String) -> Vector3:
	return Models.within(b.skeleton, b) * b.skeleton.get_bone_global_rest(b.skeleton.find_bone(bone)).origin


## How to turn something that stands upright so that it runs this way.
static func _along(d: Vector3) -> Vector3:
	return Vector3(atan2(d.z, d.y), 0, -atan2(d.x, Vector2(d.y, d.z).length()))


## A flattened ring lying round something: thick, wide and deep.
static func _ring(k: Kit, at: Vector3, wide: float, deep: float, thick: float, colours: Array, tip := 0.0) -> void:
	const N := 12
	for i in N:
		var a := TAU * i / N
		var p := Vector3(cos(a) * wide, sin(a * 2.0) * 0.006, sin(a) * deep)
		k.box(Vector3(thick, thick * 1.25, TAU * maxf(wide, deep) / N * 1.12), colours[i % colours.size()], at + p - Vector3(0, thick * 0.62, 0), Vector3(tip * sin(a), -a, 0.12 * sin(a * 3.0)))


static func _scarf(b: Body) -> void:
	var n := _on(b, "spine_03")
	var at := _joint(b, "neck_01")
	var k := Kit.new()
	_ring(k, at + Vector3(0, 0.03, 0.012), 0.098, 0.098, 0.062, [SCARF, "#b9332a", SCARF])
	_ring(k, at + Vector3(0, -0.018, 0.02), 0.118, 0.112, 0.056, ["#c43a30", SCARF, SCARF])
	# The end that hangs in front, left of the middle, in stripes, with a fringe.
	for i in 6:
		k.box(Vector3(0.1 - i * 0.002, 0.066, 0.034), CREAM if i % 2 else SCARF, Vector3(0.062 + i * 0.004, at.y - 0.1 - i * 0.062, 0.182 + 0.006 * sin(i * 1.4)), Vector3(-0.05, 0, 0.03))
	for i in 4:
		k.box(Vector3(0.016, 0.045, 0.02), SCARF, Vector3(0.05 + i * 0.024, at.y - 0.46, 0.186))
	_put(n, k)


## Hangs from the elbow, so that it does not stick out like a lance when the arm comes up.
static func _umbrella(b: Body) -> void:
	var e := _joint(b, "lowerarm_l")
	var h := _joint(b, "hand_l")
	var n := _on(b, "lowerarm_l")
	var hook := _hook(n, e.lerp(h, 0.35))
	var k := Kit.new()
	k.round_([[-0.66, 0.006], [-0.62, 0.014], [-0.58, 0.026], [-0.2, 0.052], [-0.12, 0.05], [-0.08, 0.018], [-0.02, 0.014]], "#2f7fd0", Vector3(0, 0, 0.03), Vector3.ZERO, 8)
	k.round_([[-0.3, 0.054], [-0.27, 0.055]], "#1b4f96", Vector3(0, 0, 0.03), Vector3.ZERO, 8)
	for i in 6:
		var a := PI * i / 5.0
		k.box(Vector3(0.024, 0.036, 0.024), "#1b4f96", Vector3(0, 0.0 + sin(a) * 0.05, 0.03 - (1.0 - cos(a)) * 0.042), Vector3(-a * 0.9, 0, 0))
	_put(hook, k)


static func _boots(b: Body) -> void:
	for s in ["l", "r"]:
		var foot := _joint(b, "foot_" + s)
		var knee := _joint(b, "calf_" + s)
		var toes := _on(b, "foot_" + s)
		var k := Kit.new()
		k.box(Vector3(0.15, 0.115, 0.2), "#e8b21f", Vector3(foot.x, 0.012, foot.z + 0.02))
		k.box(Vector3(0.146, 0.1, 0.12), "#e8b21f", Vector3(foot.x, 0.012, foot.z + 0.15))
		k.box(Vector3(0.12, 0.08, 0.05), "#f0c445", Vector3(foot.x, 0.016, foot.z + 0.22))
		k.box(Vector3(0.158, 0.024, 0.34), "#b98512", Vector3(foot.x, 0.0, foot.z + 0.08))
		_put(toes, k)
		var shaft := _on(b, "calf_" + s)
		var up := Kit.new()
		var lean := (knee - foot).normalized()
		up.round_([[-0.03, 0.078], [0.1, 0.08], [0.26, 0.096]], "#e8b21f", foot, _along(lean), 9)
		up.round_([[0.25, 0.103], [0.285, 0.104]], "#b98512", foot, _along(lean), 9)
		_put(shaft, up)


static func _hat(b: Body) -> void:
	var n := _on(b, "head")
	var crown := b.skeleton.find_bone("crown")
	var top := _joint(b, "crown") if crown >= 0 else _joint(b, "head") + Vector3(0, 0.26, 0)
	var at := Vector3(0, top.y - 0.115, top.z - 0.01)
	var tip := Vector3(-0.07, 0, 0.05)
	var k := Kit.new()
	k.round_([[0.0, 0.275], [0.02, 0.28], [0.034, 0.19]], "#33415e", at, tip, 14)
	k.round_([[0.024, 0.182], [0.13, 0.168], [0.185, 0.115], [0.2, 0.04]], "#3f5078", at, tip, 12)
	k.round_([[0.03, 0.188], [0.068, 0.184]], "#e9c04a", at, tip, 12)
	_put(n, k)


static func _mittens(b: Body) -> void:
	for s in ["l", "r"]:
		var side := 1.0 if s == "l" else -1.0
		var wrist := _joint(b, "hand_" + s)
		var tips := _joint(b, "middle_01_" + s) if b.skeleton.find_bone("middle_01_" + s) >= 0 else wrist + Vector3(side * 0.05, -0.07, 0)
		var d := (tips - wrist).normalized()
		var turn := _along(d)
		var n := _on(b, "hand_" + s)
		var k := Kit.new()
		k.round_([[0.0, 0.056], [0.03, 0.068], [0.1, 0.08], [0.16, 0.07], [0.2, 0.034]], "#3fae6a", wrist, turn, 9)
		k.round_([[-0.06, 0.078], [0.012, 0.08]], CREAM, wrist, turn, 9)
		k.box(Vector3(0.04, 0.075, 0.045), "#369a5c", wrist + d * 0.045 + Vector3(-side * 0.035, 0, 0.055), Vector3(0.5, 0, side * 0.3))
		_put(n, k)


## On the front of the apron, left of the middle, its chain up to the waist.
static func _watch(b: Body) -> void:
	var n := _on(b, "pelvis")
	var hips := _joint(b, "pelvis")
	var at := Vector3(0.1, 0.62, hips.z + 0.185)
	var k := Kit.new()
	k.round_([[-0.012, 0.052], [0.012, 0.052]], "#f2c230", at, Vector3(PI / 2.0, 0, 0), 12)
	k.round_([[0.0, 0.039], [0.018, 0.039]], "#fffbe8", at, Vector3(PI / 2.0, 0, 0), 12)
	k.box(Vector3(0.008, 0.028, 0.006), "#23262a", at + Vector3(0, 0, 0.019))
	k.box(Vector3(0.022, 0.008, 0.006), "#23262a", at + Vector3(0.009, 0, 0.019))
	k.box(Vector3(0.022, 0.02, 0.018), "#f2c230", at + Vector3(0, 0.05, 0))
	for i in 8:
		var u := i / 7.0
		k.box(Vector3(0.016, 0.016, 0.014), "#f2c230", Vector3(at.x - 0.13 * u, at.y + 0.075 + 0.1 * u - 0.05 * sin(u * PI), at.z - 0.004))
	_put(n, k)


## The biggest thing in the box: from the neck to a hand over the floor, under the apron.
static func _coat(b: Body) -> void:
	var dark := Kit.tone(Color(TRENCH), -0.2)
	var light := Kit.tone(Color(TRENCH), 0.14)
	var hips := _joint(b, "pelvis")
	var neck := _joint(b, "neck_01")
	# The skirt goes with the hips and is stiff at the hem.
	var low := Kit.new()
	_round_oval(low, [[0.2, 0.262, 0.245], [0.24, 0.26, 0.242]], dark, hips.z + 0.01)
	_round_oval(low, [[0.24, 0.258, 0.24], [0.52, 0.226, 0.2], [0.74, 0.19, 0.15]], TRENCH, hips.z + 0.01)
	low.box(Vector3(0.012, 0.5, 0.012), dark, Vector3(0.0, 0.22, hips.z + 0.232), Vector3(-0.16, 0, 0))
	_put(_on(b, "pelvis"), low)
	var top := Kit.new()
	_round_oval(top, [[0.72, 0.188, 0.148], [0.9, 0.19, 0.146], [1.06, 0.212, 0.145], [1.16, 0.204, 0.13], [1.225, 0.125, 0.1]], TRENCH, hips.z + 0.004)
	_round_oval(top, [[0.735, 0.197, 0.157], [0.775, 0.197, 0.157]], dark, hips.z)
	for s: float in [-1.0, 1.0]:
		top.box(Vector3(0.085, 0.17, 0.018), light, Vector3(s * 0.06, neck.y - 0.2, hips.z + 0.146), Vector3(-0.16, s * 0.25, s * 0.34))
	_put(_on(b, "spine_02"), top)
	for s in ["l", "r"]:
		for bone: Array in [["upperarm_" + s, "lowerarm_" + s, 0.09, 0.09], ["lowerarm_" + s, "hand_" + s, 0.09, 0.07]]:
			var from := _joint(b, bone[0])
			var to := _joint(b, bone[1])
			var d := to - from
			var k := Kit.new()
			var r: float = bone[2]
			k.round_([[-r * 0.85, r * 0.45], [-r * 0.5, r * 0.85], [0.0, r], [d.length() - 0.02, bone[3]], [d.length() + 0.02, bone[3] * 0.92]], TRENCH, from, _along(d), 9)
			if bone[0].begins_with("lower"):
				k.round_([[d.length() - 0.045, bone[3] * 1.12], [d.length() - 0.005, bone[3] * 1.12]], dark, from, _along(d), 9)
			_put(_on(b, bone[0]), k)


## Rings wider than they are deep: [height, half width, half depth].
static func _round_oval(k: Kit, rings: Array, colour: Variant, z: float) -> void:
	const N := 14
	k.loft(rings.map(func(r: Array) -> Array:
		var out := []
		for i in N:
			var a := TAU * i / N
			out.append(Vector3(cos(a) * r[1], r[0], sin(a) * r[2] + z))
		return out), colour)
