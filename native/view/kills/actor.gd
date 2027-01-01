extends Node3D
# A creature of its own in a scene: a bird, a fish, a plant. Not a Body: it has no manners.
#   var a := Actor.new("bird", 2)          creatures/bird.glb in its second look
#   a.play("flap", 1.4)                    a loop, so fast
#   a.bend("jaw", Vector3(40, 0, 0))       one joint by hand, from how it was built (nod, turn, lean)
#   a.tick(dt)

var model: Node3D
var skeleton: Skeleton3D
var anim: AnimationPlayer
var _speed := 1.0
var _t := 0.0
var _bends := {}


func _init(id: String, look := 1, layers := Stage.BOTH) -> void:
	name = id.to_pascal_case()
	model = Body.scene("res://assets/models/creatures/%s.glb" % id)
	add_child(model)
	skeleton = model.find_children("*", "Skeleton3D", true, false)[0]
	anim = model.find_children("*", "AnimationPlayer", true, false)[0]
	anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	if look > 1:
		_paint(id, look)
	Stage.show_only(self, layers, true)


func _paint(id: String, look: int) -> void:
	var skin := {}
	for what: String in ["", "_light"]:
		var p := "res://assets/models/creatures/%s_%d%s.png" % [id, look, what]
		if ResourceLoader.exists(p):
			skin["albedo_texture" if what == "" else "emission_texture"] = load(p)
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat := m.get_active_material(i).duplicate() as ShaderMaterial
			for k: String in skin:
				mat.set_shader_parameter(k, skin[k])
			m.set_surface_override_material(i, mat)


func play(what: String, speed := 1.0, from := 0.0) -> void:
	_speed = speed
	if anim.current_animation != what:
		anim.play(what)
		_t = from
		anim.seek(from, true)


func bend(bone: String, e: Vector3) -> void:
	_bends[bone] = e


func tick(dt: float) -> void:
	_t += dt * _speed
	if _t > 1.0 / 30.0:
		anim.advance(_t)
		_t = 0.0
		for b: String in _bends:
			var i := skeleton.find_bone(b)
			var p := skeleton.get_bone_parent(i)
			var up := skeleton.get_bone_global_rest(p).basis.get_rotation_quaternion() if p >= 0 else Quaternion()
			var e: Vector3 = _bends[b] * PI / 180.0
			var q := Quaternion(Vector3.UP, e.y) * Quaternion(Vector3.RIGHT, e.x) * Quaternion(Vector3.BACK, e.z)
			skeleton.set_bone_pose_rotation(i, up.inverse() * q * up * skeleton.get_bone_rest(i).basis.get_rotation_quaternion())


func where(bone: String) -> Vector3:
	return skeleton.global_transform * skeleton.get_bone_global_pose(skeleton.find_bone(bone)).origin
