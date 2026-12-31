class_name RoofSign
extends Node3D
## The name of the game, as it stands in the street: NIGHT in lit letters on the edge of the shop's roof. In the wet road
## under them, where their reflection should be, stands SHIFT. One letter does not hold: now and then the G goes out. What
## stands under it burns on.
##
##   var sign := RoofSign.new()
##   app.world.stage.world.add_child(sign)     only for the title: nobody inside the shop ever sees it
##   app.world.stage.go(RoofSign.POSE)
##   sign.calm = app.world.calm                nothing flickers
##
## Everything it is made from is drawn by art/ui/logo/logo.py.

const Kit := preload("res://view/room/kit.gd")

## Where the title is seen from: far enough back, and low enough, for the road to show the roof. Not anywhere else: from
## here all of SHIFT falls into one puddle, no lamp post stands before a letter, and the board has the left to itself.
const POSE := {target = Vector3(9.6, -0.3, -0.4), yaw = 163.5, pitch = 3.7, view = 13.0}

## The letter that fails. N I G H T.
const LOOSE := 2
const HIGH := 1.18
const WIDE := HIGH * 56.0 / 66.0
const STEP := WIDE * 66.0 / 56.0
const DEEP := 0.13
const ROOF := 3.76
const FRONT := -0.4
## Over the door, in a shop of any size.
const MIDDLE := 4.5

## The letter went out, or came back.
signal failed(on: bool)

var calm := false
## How bright each letter is, 0 to 1. Those in the road have their own current.
var level := PackedFloat32Array([1, 1, 1, 1, 1])

var _faces: Array[MeshInstance3D] = []
var _halos: Array[ShaderMaterial] = []
var _rng := RandomNumberGenerator.new()
## What the loose letter is going through: [how bright, for how long], one after another.
var _fit: Array[Vector2] = []
var _left := 6.0


func _init() -> void:
	name = "RoofSign"
	_rng.randomize()
	position = Vector3(MIDDLE, ROOF, FRONT)
	# It faces the road. From there it reads from left to right, and the road turns it over without turning it round.
	rotation.y = PI
	_word("night", Stage.ABOVE, Color("#ffb46a"), 0.34)
	_word("shift", Stage.BELOW, Color("#7fd8b4"), 0.3)
	var k := Kit.new()
	for y: float in [0.24, 0.8]:
		k.box(Vector3(STEP * 5.0 + 0.1, 0.07, 0.05), "#1d5049", Vector3(0, y, -0.12))
	for i in 6:
		var x := (i - 2.5) * STEP
		k.box(Vector3(0.06, 1.0, 0.06), "#17423e", Vector3(x, 0, -0.16))
		k.box(Vector3(0.05, 0.05, 0.62), "#17423e", Vector3(x, 0, -0.45))
	var frame := k.done()
	frame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(frame)


func _word(id: String, layer: int, light: Color, strength: float) -> void:
	var lit := _picture(id)
	var face := ShaderMaterial.new()
	face.shader = HouseMaterial.CUT
	face.set_shader_parameter("albedo", Color(0.55, 0.55, 0.55))
	face.set_shader_parameter("albedo_texture", _picture("night_off") if id == "night" else lit)
	face.set_shader_parameter("emission_texture", lit)
	face.set_shader_parameter("emission", Color.WHITE)
	face.set_shader_parameter("emission_energy", 1.25)
	var tin := HouseMaterial.plain(Color("#1b4c47"))
	var glow := _picture(id + "_glow")
	for i in 5:
		var x := (i - 2) * STEP
		var f := Kit.hang(self, Kit.card(Vector2(WIDE, HIGH), Rect2(i / 5.0, 0, 0.2, 1)), face, Vector3(x, 0.02, 0))
		var side := Kit.hang(self, _tin(lit.get_image(), i), tin, Vector3(x, 0.02, 0))
		var m := ShaderMaterial.new()
		m.shader = preload("res://ui/logo/glow.gdshader")
		m.set_shader_parameter("shape", glow)
		m.set_shader_parameter("light", light)
		m.set_shader_parameter("strength", strength)
		# Behind the letters and in front of the night.
		var h := Kit.hang(self, Kit.card(Vector2(WIDE * 120.0 / 56.0, HIGH * 2.0), Rect2(i / 5.0, 0, 0.2, 1)), m, Vector3(x, 0.02 - HIGH * 0.5, -0.02))
		for n: MeshInstance3D in [f, side, h]:
			n.layers = layer
		if id == "night":
			_faces.append(f)
			_halos.append(m)


static func _picture(id: String) -> ImageTexture:
	var path := "res://assets/ui/logo/%s.png" % id
	var im: Image = (load(path) as Texture2D).get_image() if ResourceLoader.exists(path) else Image.load_from_file(ProjectSettings.globalize_path(path))
	im = im.duplicate()
	if im.is_compressed():
		im.decompress()
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)


## The box behind a letter's front: a strip of tin along every edge of it.
static func _tin(im: Image, i: int) -> ArrayMesh:
	var full := func(x: int, y: int) -> bool: return x >= 0 and y >= 0 and x < 56 and y < 66 and im.get_pixel(i * 56 + x, y).a > 0.5
	var s := HIGH / 66.0
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_color(Color.WHITE)
	var strip := func(a: Vector2, b: Vector2, n: Vector3) -> void:
		var p := Vector3(a.x * s - WIDE / 2.0, HIGH - a.y * s, 0)
		var q := Vector3(b.x * s - WIDE / 2.0, HIGH - b.y * s, 0)
		var back := Vector3(0, 0, -DEEP)
		st.set_normal(n)
		for v: Vector3 in [p, q, q + back, p, q + back, p + back]:
			st.add_vertex(v)
	# Upright edges, then lying ones: as long as they go on.
	for x in 57:
		for side: int in [-1, 1]:
			var from := -1
			for y in 67:
				var on: bool = full.call(x - (1 if side == 1 else 0), y) and not full.call(x - (0 if side == 1 else 1), y)
				if on and from < 0:
					from = y
				elif not on and from >= 0:
					strip.call(Vector2(x, y if side == 1 else from), Vector2(x, from if side == 1 else y), Vector3(side, 0, 0))
					from = -1
	for y in 67:
		for side: int in [-1, 1]:
			var from := -1
			for x in 57:
				var on: bool = full.call(x, y - (1 if side == 1 else 0)) and not full.call(x, y - (0 if side == 1 else 1))
				if on and from < 0:
					from = x
				elif not on and from >= 0:
					strip.call(Vector2(from if side == 1 else x, y), Vector2(x if side == 1 else from, y), Vector3(0, -side, 0))
					from = -1
	return st.commit()


func _process(dt: float) -> void:
	_left -= dt
	while _left <= 0.0:
		_next()
	for i in 5:
		# A dead letter still catches what the others throw at it: you see that it is there and out.
		_faces[i].set_instance_shader_parameter("glow", maxf(level[i], 0.07))
		_halos[i].set_shader_parameter("on", level[i])


## Most of the time it burns. Then it stutters, and sometimes it gives up for a while.
func _next() -> void:
	var was := level[LOOSE]
	if calm:
		_fit.clear()
	if _fit.is_empty():
		level[LOOSE] = 1.0
		_left = 3.0 if calm else _rng.randf_range(7.0, 19.0)
		if not calm:
			for i in _rng.randi_range(1, 3):
				_fit.append_array([Vector2(0.15, _rng.randf_range(0.03, 0.07)), Vector2(0.9, _rng.randf_range(0.04, 0.16))])
			if _rng.randf() < 0.55:
				_fit.append(Vector2(0.0, _rng.randf_range(1.2, 4.5)))
				# Cold, it needs a few tries, as tubes do.
				for i in _rng.randi_range(2, 4):
					_fit.append_array([Vector2(0.45, 0.04), Vector2(0.05, _rng.randf_range(0.08, 0.4))])
	else:
		var f: Vector2 = _fit.pop_front()
		level[LOOSE] = f.x
		_left += f.y
	if (was < 0.02) != (level[LOOSE] < 0.02):
		failed.emit(level[LOOSE] > 0.02)
