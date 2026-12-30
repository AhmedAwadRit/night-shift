extends Node3D
# Rain, and the wet air under the street lamps. Everything else about the weather is in
# the shaders: puddles in wet.gdshaderinc, drops on the shopfront in house.gdshaderinc.

const COUNT := 1100
const FROM := Vector3(-10, 0, -12)
const SIZE := Vector3(30, 9, 11.4)

var _rain := ShaderMaterial.new()
var _haze: Array[ShaderMaterial] = []
var _drops := MultiMesh.new()


func _init(heads: Array) -> void:
	name = "Weather"
	_rain.shader = preload("res://shaders/rain.gdshader")
	_rain.set_shader_parameter("lamps", PackedVector3Array(heads))
	var q := QuadMesh.new()
	_drops.transform_format = MultiMesh.TRANSFORM_3D
	_drops.use_custom_data = true
	_drops.mesh = q
	_drops.instance_count = COUNT
	var r := RandomNumberGenerator.new()
	r.seed = 7
	for i in COUNT:
		_drops.set_instance_transform(i, Transform3D(Basis(), FROM + Vector3(r.randf(), r.randf(), r.randf()) * SIZE))
		# When it appears as rain grows heavier, how fast, how long, how bright.
		_drops.set_instance_custom_data(i, Color(float(i) / COUNT, r.randf_range(10.0, 14.0), r.randf_range(0.28, 0.62), r.randf_range(0.5, 1.0)))
	var n := MultiMeshInstance3D.new()
	n.multimesh = _drops
	n.material_override = _rain
	n.custom_aabb = AABB(FROM, SIZE)
	n.layers = 2
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)
	for h: Vector3 in heads:
		var c := CylinderMesh.new()
		c.height = h.y
		c.top_radius = 0.1
		c.bottom_radius = h.y * 0.62
		c.radial_segments = 24
		c.rings = 1
		c.cap_top = false
		c.cap_bottom = false
		var m := ShaderMaterial.new()
		m.shader = preload("res://shaders/haze.gdshader")
		var cone := MeshInstance3D.new()
		cone.mesh = c
		cone.material_override = m
		cone.position = Vector3(h.x, h.y / 2.0, h.z)
		cone.layers = 2
		cone.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(cone)
		_haze.append(m)


## The share of the streaks that are drawn at all.
func many(share: float) -> void:
	_drops.visible_instance_count = int(COUNT * share)


## lamps: how bright each street lamp is now, 0 to 1.
func tick(lamps: PackedFloat32Array, shop: float, bus_x: float, bus_lit: float) -> void:
	_rain.set_shader_parameter("lamp_level", lamps)
	_rain.set_shader_parameter("shop_lit", shop)
	_rain.set_shader_parameter("bus_x", bus_x)
	_rain.set_shader_parameter("bus_lit", bus_lit)
	for i in _haze.size():
		_haze[i].set_shader_parameter("level", lamps[i])
