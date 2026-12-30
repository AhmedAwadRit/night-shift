extends RefCounted
# Light that has bounced off things. The engine lights what a lamp can see; this fills in
# the rest: mint from the walls on the back of a coat, orange from the counter on the floor
# beside it, teal in a corner no tube reaches. It is worked out on the graphics card from
# plain boxes standing in for walls and fittings, in about half a second, spread over
# frames, and again whenever a fitting moves. Turning a tube off or flickering it is free:
# each lamp's share is kept apart and only added up again.
#
#   bounce.build(solids, lamps, room)   start over. Things have moved
#   bounce.work(4)                      do some of it. Call every frame; false when finished
#   bounce.level[i] = 0.4               0 to 5 tubes, then GLOW NIGHT DAWN BUS
#   bounce.tint = Color                 colour of the tubes, linear
#
# Surfaces read the result with ns_bounce() in shaders/common.gdshaderinc.

enum { GLOW = 6, NIGHT, DAWN, BUS, SOURCES }

const GLOBALS := ["ns_gi_r", "ns_gi_g", "ns_gi_b"]
const STEP := 0.5
const DIM := Vector3i(27, 7, 29)
const FIRST := Vector3(-1.0, 0.1, -3.5)
const RAYS := 32
const PASSES := 32
const ROUNDS := 48

var level := PackedFloat32Array([1, 1, 1, 1, 1, 1, 1, 1, 0, 0])
var tint := Color(0.75, 1.0, 0.86)
var done := 0

var _rd: RenderingDevice
var _shader: RID
var _pipe: RID
var _mix_shader: RID
var _mix_pipe: RID
var _store: RID
var _boxes: RID
var _lamps: RID
var _set: RID
var _mix_set: RID
var _tex: Array[RID] = []
var _wrap: Array[Texture3DRD] = []
var _n := Vector2i()
var _room := Vector2(9, 8)
var _mixed := PackedFloat32Array()
var _failed := false
var _blank: ImageTexture3D


func _init() -> void:
	RenderingServer.call_on_render_thread(_start)


## The compute shader as the engine wants it. Reads the file itself if it was never imported.
static func _spirv(path: String) -> RDShaderSPIRV:
	if ResourceLoader.exists(path):
		var f := load(path) as RDShaderFile
		if f:
			return f.get_spirv()
	var src := RDShaderSource.new()
	src.source_compute = FileAccess.get_file_as_string(path).replace("#[compute]", "")
	return RenderingServer.get_rendering_device().shader_compile_spirv_from_source(src)


func _start() -> void:
	_rd = RenderingServer.get_rendering_device()
	if not _rd:
		_failed = true    # No graphics card: a test without a picture. Everything else goes on.
		return
	var a := _spirv("res://shaders/bounce.glsl")
	var b := _spirv("res://shaders/bounce_mix.glsl")
	for s: RDShaderSPIRV in [a, b]:
		if s == null or s.compile_error_compute != "":
			push_error("bounce: %s" % (s.compile_error_compute if s else "no shader"))
			_failed = true
			return
	_shader = _rd.shader_create_from_spirv(a)
	_pipe = _rd.compute_pipeline_create(_shader)
	_mix_shader = _rd.shader_create_from_spirv(b)
	_mix_pipe = _rd.compute_pipeline_create(_mix_shader)
	var size := DIM.x * DIM.y * DIM.z * SOURCES * 12 * 4
	var zero := PackedByteArray()
	zero.resize(size)
	_store = _rd.storage_buffer_create(size, zero)
	var f := RDTextureFormat.new()
	f.texture_type = RenderingDevice.TEXTURE_TYPE_3D
	f.format = RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
	f.width = DIM.x
	f.height = DIM.y
	f.depth = DIM.z
	f.usage_bits = RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
	for c in GLOBALS:
		var t := _rd.texture_create(f, RDTextureView.new())
		var w := Texture3DRD.new()
		w.texture_rd_rid = t
		_tex.append(t)
		_wrap.append(w)
		RenderingServer.global_shader_parameter_set(c, w)
	RenderingServer.global_shader_parameter_set("ns_gi_from", FIRST - Vector3.ONE * STEP * 0.5)
	RenderingServer.global_shader_parameter_set("ns_gi_size", Vector3(DIM) * STEP)
	_mix_set = _rd.uniform_set_create([_buffer(0, _store), _image(1, 0), _image(2, 1), _image(3, 2)], _mix_shader, 0)


static func _buffer(at: int, id: RID) -> RDUniform:
	var u := RDUniform.new()
	u.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	u.binding = at
	u.add_id(id)
	return u


func _image(at: int, i: int) -> RDUniform:
	var u := RDUniform.new()
	u.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
	u.binding = at
	u.add_id(_tex[i])
	return u


## solids: [{from, to: Vector3, paint, glow: Color, open: 0 to 1}], everything light can meet, in
## room units. `open` is how much gets through.
## lamps: [{at: Vector3, half: float, reach, fall, into: int, strength, wide, soft: float}].
func build(solids: Array, lamps: Array, room: Vector2) -> void:
	_room = room
	var b := PackedFloat32Array()
	for s: Dictionary in solids:
		var p: Color = s.get("paint", Color(0.3, 0.3, 0.3))
		var g: Color = s.get("glow", Color.BLACK)
		b.append_array([s.from.x, s.from.y, s.from.z, s.get("open", 0.0), s.to.x, s.to.y, s.to.z, 0, p.r, p.g, p.b, 0, g.r, g.g, g.b, 0])
	var l := PackedFloat32Array()
	for m: Dictionary in lamps:
		l.append_array([m.at.x, m.at.y, m.at.z, m.half, m.reach, m.fall, m.into, m.strength, cos(deg_to_rad(m.wide)), 1.0 / m.soft, 0, 0])
	_n = Vector2i(solids.size(), lamps.size())
	done = 0
	RenderingServer.call_on_render_thread(_upload.bind(b.to_byte_array(), l.to_byte_array()))


func _upload(b: PackedByteArray, l: PackedByteArray) -> void:
	if _failed:
		return
	for r in [_set, _boxes, _lamps]:
		if r.is_valid():
			_rd.free_rid(r)
	_boxes = _rd.storage_buffer_create(maxi(16, b.size()), b)
	_lamps = _rd.storage_buffer_create(maxi(16, l.size()), l)
	_set = _rd.uniform_set_create([_buffer(0, _boxes), _buffer(1, _lamps), _buffer(2, _store)], _shader, 0)


## Some rounds of work. True while there is more to do.
func work(rounds: int) -> bool:
	var todo := mini(rounds, ROUNDS - done)
	if todo > 0:
		RenderingServer.call_on_render_thread(_trace.bind(done, todo))
		done += todo
	var now := level.duplicate()
	now.append_array([tint.r, tint.g, tint.b])
	if todo > 0 or now != _mixed:
		_mixed = now
		RenderingServer.call_on_render_thread(_mix.bind(level.duplicate(), tint))
	return done < ROUNDS


func _trace(from: int, count: int) -> void:
	if _failed or not _set.is_valid():
		return
	var groups := ceili(DIM.x * DIM.y * DIM.z / 64.0)
	for i in range(from, from + count):
		var pc := PackedInt32Array([DIM.x, DIM.y, DIM.z, i]).to_byte_array()
		pc.append_array(PackedFloat32Array([FIRST.x, FIRST.y, FIRST.z, STEP]).to_byte_array())
		pc.append_array(PackedInt32Array([_n.x, _n.y, RAYS, SOURCES]).to_byte_array())
		# Early rounds count less and less as later ones know more about what has bounced twice.
		var share := 1.0 / (1.0 + minf(i, 20.0))
		pc.append_array(PackedFloat32Array([_room.x, _room.y, share, 2.82, RAYS * PASSES, PASSES, 0, 0]).to_byte_array())
		var c := _rd.compute_list_begin()
		_rd.compute_list_bind_compute_pipeline(c, _pipe)
		_rd.compute_list_bind_uniform_set(c, _set, 0)
		_rd.compute_list_set_push_constant(c, pc, pc.size())
		_rd.compute_list_dispatch(c, groups, 1, 1)
		_rd.compute_list_end()


func _mix(lv: PackedFloat32Array, t: Color) -> void:
	if _failed:
		return
	var pc := PackedInt32Array([DIM.x, DIM.y, DIM.z, 0]).to_byte_array()
	var f := PackedFloat32Array([t.r, t.g, t.b, 0])
	f.append_array(lv)
	f.resize(28)
	pc.append_array(f.to_byte_array())
	var c := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(c, _mix_pipe)
	_rd.compute_list_bind_uniform_set(c, _mix_set, 0)
	_rd.compute_list_set_push_constant(c, pc, pc.size())
	_rd.compute_list_dispatch(c, ceili(DIM.x / 4.0), ceili(DIM.y / 4.0), ceili(DIM.z / 4.0))
	_rd.compute_list_end()


## Give the memory back. Call once, when the stage goes.
func close() -> void:
	# Something else has to stand where the volume was, or every material complains.
	var im := Image.create_empty(1, 1, false, Image.FORMAT_RGBAF)
	_blank = ImageTexture3D.new()
	_blank.create(Image.FORMAT_RGBAF, 1, 1, 1, false, [im])
	for c in GLOBALS:
		RenderingServer.global_shader_parameter_set(c, _blank)
	for r in [_mix_set, _set, _boxes, _lamps, _store, _pipe, _mix_pipe, _shader, _mix_shader]:
		if _rd and r.is_valid():
			_rd.free_rid(r)
	_wrap.clear()
	for t in _tex:
		_rd.free_rid(t)
	_tex.clear()
	_failed = true
