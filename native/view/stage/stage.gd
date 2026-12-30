class_name Stage
extends Node
# The picture. Everything the player sees of the world goes through here: the camera, the
# low-resolution drawing, the mirror under the floor, light and weather.
#
#   var stage := Stage.new()
#   add_child(stage)                     fills whatever viewport it is put in
#   stage.room(9, 8)                     size of the shop floor, in tiles
#   stage.world.add_child(thing)         seen above the floor and in it
#   Stage.show_only(thing, Stage.BELOW)  or only one of the two
#   stage.go(Stage.PLAY, 0.0)            a camera pose, at once or over some seconds
#
# FIRST VERSION. The names above and below stay; what is behind them will get better.

const BOTH := 1    ## above the floor, and in it
const ABOVE := 2   ## what everybody can see. The floor never shows it
const BELOW := 4   ## what the floor shows. Never seen directly, and its shadow is never seen either

## Camera poses: where it looks, how far round (0 looks due north), how steeply down, and
## how many units fit between the top and the bottom of the picture at the target.
const PLAY := {target = Vector3(4.3, 0.6, 3.6), yaw = 28.0, pitch = 35.0, view = 8.4}
const TITLE := {target = Vector3(4.4, 2.15, 0.0), yaw = 192.0, pitch = 5.0, view = 7.6}
const FOV := 24.0
const NEAR := 2.0
const FAR := 90.0
const MARGIN := 1

enum { FINE, STANDARD, CHUNKY }

## Put things in here.
var world := Node3D.new()
var pixels := STANDARD : set = _set_pixels
## Screen pixels to one drawn pixel.
var pixel := 2
## The drawn picture, margins included.
var drawn := Vector2i(962, 542)

var _w3 := World3D.new()
var _view := SubViewport.new()
var _mirror := SubViewport.new()
var _cam := Camera3D.new()
var _mcam := Camera3D.new()
var _env := Environment.new()
var _layer := CanvasLayer.new()
var _screen := TextureRect.new()
var _floor: MeshInstance3D
var _floor_mat := ShaderMaterial.new()
var _tubes: Array[Light3D] = []
var _size := Vector2i(9, 8)
var _host := Vector2(1920, 1080)
var _pose := PLAY.duplicate()
var _from := {}
var _to := {}
var _k := 1.0
var _secs := 0.0
var _basis := Basis()
var _eye := Vector3()
var _far_off := 1.0
var _unit := 1.0
var _shift := Vector2()
var _corner := Vector2()
var _grime: ImageTexture


func _init() -> void:
	for v: SubViewport in [_mirror, _view]:
		v.world_3d = _w3
		v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		v.use_hdr_2d = true
		v.positional_shadow_atlas_size = 2048
	_w3.environment = _env
	_env.background_mode = Environment.BG_COLOR
	_env.background_color = Color("#04090a")
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.ambient_light_color = Color("#2c625c")
	_env.ambient_light_energy = 1.0
	_env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	for c: Camera3D in [_cam, _mcam]:
		c.projection = Camera3D.PROJECTION_FRUSTUM
		c.near = NEAR
		c.far = FAR
	_cam.cull_mask = BOTH | ABOVE
	_mcam.cull_mask = BOTH | BELOW
	_view.add_child(world)
	_view.add_child(_cam)
	_mirror.add_child(_mcam)
	_layer.layer = -100
	_screen.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_screen.stretch_mode = TextureRect.STRETCH_SCALE
	_screen.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/screen.gdshader")
	_screen.material = m
	_layer.add_child(_screen)


func _enter_tree() -> void:
	if not _view.is_inside_tree() and _view.get_parent() == null:
		add_child(_mirror)
		add_child(_view)
		add_child(_layer)


func _ready() -> void:
	_screen.texture = _view.get_texture()
	_floor_mat.shader = preload("res://shaders/floor.gdshader")
	_floor_mat.set_shader_parameter("mirror", _mirror.get_texture())
	_floor = MeshInstance3D.new()
	_floor.material_override = _floor_mat
	_floor.layers = ABOVE
	world.add_child(_floor)
	get_viewport().size_changed.connect(_fit)
	room(_size.x, _size.y)
	_fit()


# ------------------------------------------------------------------ for the game

## Size of the shop floor in tiles. Moves the tubes to suit.
func room(w: int, d: int) -> void:
	_size = Vector2i(w, d)
	var p := PlaneMesh.new()
	p.size = Vector2(w, d)
	_floor.mesh = p
	_floor.position = Vector3(w / 2.0, 0, d / 2.0)
	_floor_mat.set_shader_parameter("room", Vector2(w, d))
	for t in _tubes:
		t.queue_free()
	_tubes.clear()
	for at in tube_spots(w, d):
		var l := AreaLight3D.new()
		l.area_size = Vector2(1.5, 0.3)
		l.area_range = 7.0
		l.light_color = Color("#d6f3de")
		l.light_energy = 5.0
		l.light_specular = 0.4
		l.position = Vector3(at.x, 2.68, at.y)
		l.rotation_degrees = Vector3(-90, 0, 0)
		l.shadow_enabled = true
		l.shadow_caster_mask = 0xFFFFFFFF & ~BELOW
		world.add_child(l)
		_tubes.append(l)
	if not _grime:
		var clean := PackedByteArray()
		clean.resize(w * d * 512)
		for i in range(1, clean.size(), 2):
			clean[i] = 255
		set_grime(clean, w * 16, d * 16)


## Where the ceiling tubes hang.
static func tube_spots(w: int, d: int) -> Array[Vector2]:
	var out: Array[Vector2] = []
	for j in 2:
		for x: float in ([3.0, 6.1, 9.2] if w > 10 else [3.0, 7.1]):
			out.append(Vector2(x, (j + 0.5) / 2.0 * d))
	return out


## The floor's dirt and water, two bytes a cell.
func set_grime(bytes: PackedByteArray, w: int, h: int) -> void:
	var im := Image.create_from_data(w, h, false, Image.FORMAT_RG8, bytes)
	if _grime and _grime.get_size() == Vector2(w, h):
		_grime.update(im)
	else:
		_grime = ImageTexture.create_from_image(im)
		_floor_mat.set_shader_parameter("grime", _grime)


## Move the camera to a pose. 0 seconds is a cut.
func go(pose: Dictionary, seconds := 0.0) -> void:
	_from = _pose.duplicate()
	_to = _pose.merged(pose, true)
	_secs = seconds
	_k = 0.0 if seconds > 0.0 else 1.0
	if seconds <= 0.0:
		_pose = _to.duplicate()
		_aim()


## Show something only above the floor, only in it, or in both.
static func show_only(n: Node, layers: int) -> void:
	if n is VisualInstance3D:
		n.layers = layers
	for c in n.get_children():
		show_only(c, layers)


## A point in the world, in screen pixels.
func to_screen(p: Vector3) -> Vector2:
	var v := (p - _eye) * _basis
	var k := _far_off / maxf(0.001, -v.z) / _unit
	return _corner + Vector2(drawn) * pixel / 2.0 + Vector2(v.x * k - _shift.x, -(v.y * k - _shift.y)) * pixel


## Where a line through the screen starts and which way it goes.
func ray(at: Vector2) -> Array[Vector3]:
	var q := (at - _corner) / pixel - Vector2(drawn) / 2.0
	return [_eye, (_basis * Vector3((q.x + _shift.x) * _unit, (-q.y + _shift.y) * _unit, -_far_off)).normalized()]


## The point of the floor under a point of the screen.
func floor_at(at: Vector2, height := 0.0) -> Vector3:
	var r := ray(at)
	return r[0] + r[1] * ((height - r[0].y) / minf(-0.0001, r[1].y))


# ------------------------------------------------------------------ inside

func _set_pixels(v: int) -> void:
	pixels = v
	if is_inside_tree():
		_fit()


func _fit() -> void:
	_host = get_viewport().get_visible_rect().size
	var lines: float = _host.y
	var standard := maxi(2, roundi(lines / 540.0))
	pixel = [mini(standard - 1, roundi(lines / 720.0)), standard, maxi(standard + 1, roundi(lines / 360.0))][pixels]
	pixel = maxi(1, pixel)
	drawn = Vector2i((_host / pixel).ceil()) + Vector2i.ONE * 2 * MARGIN
	_view.size = drawn
	_mirror.size = drawn
	_screen.size = Vector2(drawn * pixel)
	_aim()


func _process(dt: float) -> void:
	if _k < 1.0:
		_k = minf(1.0, _k + dt / _secs)
		var e := _k * _k * (3.0 - 2.0 * _k)
		_pose = {
			target = (_from.target as Vector3).lerp(_to.target, e),
			yaw = rad_to_deg(lerp_angle(deg_to_rad(_from.yaw), deg_to_rad(_to.yaw), e)),
			pitch = lerpf(_from.pitch, _to.pitch, e),
			view = lerpf(_from.view, _to.view, e),
		}
		_aim()


func _aim() -> void:
	var yaw := deg_to_rad(_pose.yaw)
	var pitch := deg_to_rad(_pose.pitch)
	_far_off = _pose.view / 2.0 / tan(deg_to_rad(FOV / 2.0))
	_unit = _pose.view / (_host.y / pixel)
	var back := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch))
	var right := Vector3(cos(yaw), 0, -sin(yaw))
	_basis = Basis(right, back.cross(right), back)
	_eye = _pose.target + back * _far_off
	_shift = Vector2()
	var size := _unit * drawn.y * NEAR / _far_off
	_cam.size = size
	_mcam.size = size
	_cam.frustum_offset = _shift * _unit * NEAR / _far_off
	_mcam.frustum_offset = Vector2(_shift.x, -_shift.y) * _unit * NEAR / _far_off
	_cam.transform = Transform3D(_basis, _eye)
	# Under the floor, looking up through it. The picture comes out upside down, and the
	# floor turns it back by reading it from the bottom: pixel for pixel, no projection.
	var flip := Vector3(1, -1, 1)
	_mcam.transform = Transform3D(Basis(right, -(_basis.y * flip), back * flip), _eye * flip)
	_corner = ((_host - Vector2(drawn * pixel)) / 2.0).floor()
	_screen.position = _corner
