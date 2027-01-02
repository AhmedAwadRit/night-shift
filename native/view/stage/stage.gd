class_name Stage
extends Node
# The picture. Everything the player sees of the world goes through here: the camera, the
# low-resolution drawing, the mirror under the floor, light and weather. The title screen,
# the game and the viewer all use this one.
#
#   var stage := Stage.new()
#   add_child(stage)                      fills whatever viewport it is put in, and follows its size
#   stage.world.add_child(thing)          put things in here, in room units
#
# WHO SEES WHAT
#   Stage.show_only(coat, Stage.ABOVE)    seen above the floor, never in it
#   Stage.show_only(moth, Stage.BELOW)    seen in the floor, never above it, and casts no shadow
#   Stage.show_only(rack, Stage.BOTH)     both (what everything is until you say otherwise)
#
# THE ROOM
#   stage.room(9, 8)                      size of the shop floor in tiles: floor, tubes, ceiling
#   stage.floor_look("lino", ["#b7b594", "#a4a98b", "#6f745f"], 0)   pattern, three colours, tier
#   stage.walls(colour)                   the walls' average colour, for the light they throw back
#   stage.ceiling(node)                   a modelled ceiling instead of the plain one, after room().
#                                         Only the floor shows it. The burning tubes stay the stage's
#   stage.furnish(list)                   what stands where, whenever a fitting is put down, moved or
#                                         taken away: [stage.box("rack", node), …]. Leave out what is
#                                         being carried
#   stage.still([nodes])                  walls, shopfront, shelter: what never moves at all. Again
#                                         when one of them is shown or hidden
#   stage.lamp("fridge", node)            a fitting that gives light. Kinds are in lamps.gd
#   stage.wire(node)                      whatever glows in there goes out in a power cut
#                                         (lamp() does this for you)
#   stage.hero(clerk)                     the one the player follows: a little light goes along.
#                                         Call it after show_only
#
# EVERY FRAME OR WHENEVER IT CHANGES
#   stage.set_grime(bytes, w, h)          the rules' own grid, two bytes a cell: dirt, wet
#   stage.set_people(list)                [Vector4(x, z, height, half width)] of everybody. Only the
#                                         place is used: a size would tell on a floor too dirty to
#   stage.mop(at, heading)                while the mop is on the floor: its streaks
#   stage.tube(i, level)                  one tube, 0 dead to 1. Flicker by changing it
#   stage.power(level)                    0 is a power cut
#   stage.dawn(t)                         0 the middle of the night, 1 morning
#   stage.rain(level)                     0 dry to 1 pouring
#   stage.bus(x, windows, headlights)     where it stands or drives, and how bright (0 to 1)
#
# THE CAMERA
#   stage.go(Stage.play(9, 8), 0.0)       a pose at once, or eased over some seconds
#   stage.go({view = 4.4}, 0.6)           leave out what stays the same
#   stage.follow(point)                   lean the picture so that this point is where the pose's
#                                         target was. Whole pixels only: nothing crawls
#   stage.close_up(t)                     1 while the reflection is the point of the shot
#   stage.shake(0.3)                      a knock. Dies away by itself
#   stage.cover(Color(0, 0, 0, 1), 0.8)   fade to a colour over seconds; alpha 0 to come back
#
# FOR THE INTERFACE
#   stage.to_screen(point) -> Vector2     where a place in the world is, in screen pixels
#   stage.ray(at) -> [from, direction]    the line under a point of the screen
#   stage.floor_at(at) -> Vector3         the place on the floor under a point of the screen
#   stage.pixel                           screen pixels to one drawn pixel
#
# SETTINGS
#   stage.pixels = Stage.FINE | STANDARD | CHUNKY       about 720, 540 and 360 lines
#   Stage.sizes(1080) -> [2, 2, 3]        screen pixels to a drawn one for each, in a window this
#                                         high. Where two are the same there is no choice to offer
#   stage.quality(0 to 2)                 2 is everything. 0 keeps the look and drops shadows
#   stage.settle()                        finish the bounced light now instead of over half a second

const Bounce := preload("res://view/stage/bounce.gd")
const Lamps := preload("res://view/stage/lamps.gd")
const Weather := preload("res://view/stage/weather.gd")
const Shade := preload("res://view/stage/shade.gd")

const BOTH := 1    ## above the floor, and in it
const ABOVE := 2   ## what everybody can see. The floor never shows it
const BELOW := 4   ## what the floor shows. Never seen directly, and its shadow is never seen either

const SOMEBODY := 32   ## set by show_only itself on whoever has bones: the light they are recognised by
const HUNG := 16   ## ceiling, tubes and fan: like BELOW, but the light on people does not fall on them

const TITLE := {target = Vector3(4.4, 2.15, 0.0), yaw = 192.0, pitch = 5.0, view = 7.6}
const FOV := 24.0
const NEAR := 2.0          ## closer than this nothing is drawn; less when the camera itself is close
const FAR := 90.0
const MARGIN := 1
const SWEPT := 4           ## places a tile that remember which way the mop went

enum { FINE, STANDARD, CHUNKY }

## How shiny each flooring tier is when clean and dry, and how far it breaks reflections up,
## in drawn pixels. The first row is the game's own (sim), and decides how well anybody is seen.
const GLOSS := [0.7, 0.81, 0.9, 0.97]
const BROKEN := [2.0, 1.4, 0.8, 0.0]

## How bright the floor's paint is, and how far apart its colours may be (0 to 1, as painted).
const FLOOR_BRIGHT := 0.34
const FLOOR_APART := 0.13

## What bounced light has to know of each fitting: its average colour, the light it gives off,
## and how much gets through it. A kind that is not here is grey and solid.
const STUFF := {
	counter = {paint = "#76907e"},
	rack = {paint = "#7d8a80", open = 0.65},
	stand = {paint = "#8a8f84", open = 0.5},
	fridge = {paint = "#8fc3aa", glow = Color(0.16, 0.24, 0.3)},
	freezer = {paint = "#c3d3ce", glow = Color(0.08, 0.12, 0.15)},
	coffee = {paint = "#8a6a58", glow = Color(0.05, 0.03, 0.01)},
	grill = {paint = "#a0573f", glow = Color(0.08, 0.03, 0.01)},
	plant = {paint = "#3f7a45", open = 0.6},
	cactus = {paint = "#4f7a4a", open = 0.7},
	bench = {paint = "#9a6a3f", open = 0.6},
	lamp = {paint = "#c9b27a", open = 0.9},
	umbrellas = {open = 0.6},
	gumball = {paint = "#a8473a", open = 0.3},
	heater = {glow = Color(0.15, 0.05, 0.01), open = 0.3},
	aquarium = {paint = "#4a7f8a", glow = Color(0.05, 0.2, 0.25)},
	cat = {paint = "#c8a56a", open = 0.8},
	jukebox = {paint = "#a0483a", glow = Color(0.2, 0.08, 0.12)},
	claw = {paint = "#a8556a", glow = Color(0.2, 0.18, 0.12)},
	photobooth = {paint = "#8a8f9a", glow = Color(0.12, 0.11, 0.09)},
	trolley = {open = 0.7},
}

## Put things in here.
var world := Node3D.new()
var lamps := Lamps.new()
var weather := Weather.new(Lamps.HEADS)
var bounce: Bounce
var shade := Shade.new()
var pixels := STANDARD : set = _set_pixels
## Screen pixels to one drawn pixel.
var pixel := 2
## The drawn picture, margins included.
var drawn := Vector2i(962, 542)
## Seconds, for everything that moves by itself. Settable, so that a picture can be repeated.
var clock := 0.0
var screen_look := ShaderMaterial.new()
var ink_look := ShaderMaterial.new()

var _w3 := World3D.new()
var _view := SubViewport.new()
var _mirror := SubViewport.new()
var _finish := SubViewport.new()     # the drawing with its colours decided, one pixel for one pixel
var _paper := ColorRect.new()
var _cam := Camera3D.new()
var _mcam := Camera3D.new()
var _env := Environment.new()
var _sky: Environment        # the mirror's: puddles show the sky, the picture itself never does
var _layer := CanvasLayer.new()
var _screen := TextureRect.new()
var _floor := MeshInstance3D.new()
var _floor_mat := ShaderMaterial.new()
var _ground := MeshInstance3D.new()
var _ground_mat := ShaderMaterial.new()
## The same pavement along both sides of the shop, until it is too dark to see. Only ever looked at from inside.
var _beside := MeshInstance3D.new()
var _ceiling := Node3D.new()
var _tube_mats: Array[StandardMaterial3D] = []
var _fan: MeshInstance3D
var _wall := Color(0.42, 0.58, 0.5)     # linear
var _size := Vector2i(9, 8)
var _solids: Array = []
var _fixed: Array = []
var _host := Vector2(1920, 1080)
var _pose := play(9, 8)
var _from := {}
var _to := {}
var _k := 1.0
var _secs := 0.0
var _basis := Basis()
var _eye := Vector3()
var _far_off := 1.0
var _unit := 1.0
var _pan := Vector2()
var _pan_goal := Vector2()
var _shift := Vector2()
var _corner := Vector2()
var _grime: ImageTexture
var _swept: Image
var _swept_pic: ImageTexture
var _swept_new := false
var _settling := 0.0
var _people: Array = []
var _knock := 0.0
var _cover_from := Color(0, 0, 0, 0)
var _cover_to := Color(0, 0, 0, 0)
var _cover_k := 1.0
var _cover_secs := 0.0


func _init() -> void:
	for v: SubViewport in [_mirror, _view]:
		v.world_3d = _w3
		v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		v.use_hdr_2d = true
		v.positional_shadow_atlas_16_bits = true
	# No shadow maps for the mirror: it would draw every one again whenever anybody moves.
	_mirror.positional_shadow_atlas_size = 0
	_view.positional_shadow_atlas_size = 4096
	for q in 4:
		_view.set_positional_shadow_atlas_quadrant_subdiv(q, Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_4)
	_mirror.name = "Mirror"
	_view.name = "View"
	_finish.name = "Finish"
	_finish.disable_3d = true
	_finish.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_w3.environment = _env
	_env.background_mode = Environment.BG_COLOR
	_env.background_color = Color("#04080a")
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.ambient_light_color = Color("#2c625c")
	_env.ambient_light_energy = 0.4
	_env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_sky = _env.duplicate()
	_mcam.environment = _sky
	for c: Camera3D in [_cam, _mcam]:
		c.projection = Camera3D.PROJECTION_FRUSTUM
		c.near = NEAR
		c.far = FAR
	_cam.cull_mask = BOTH | ABOVE
	_mcam.cull_mask = BOTH | BELOW | HUNG
	world.name = "World"
	_view.add_child(world)
	_view.add_child(_cam)
	_mirror.add_child(_mcam)
	_layer.layer = -100
	_screen.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_screen.stretch_mode = TextureRect.STRETCH_SCALE
	_screen.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_screen.mouse_filter = Control.MOUSE_FILTER_IGNORE
	screen_look.shader = preload("res://shaders/screen.gdshader")
	_paper.material = screen_look
	_finish.add_child(_paper)
	_layer.add_child(_screen)
	# In this order: each one reads the one before it, in the same frame.
	add_child(_mirror)
	add_child(_view)
	add_child(_finish)
	add_child(_layer)
	bounce = Bounce.new()
	_furniture()


func _ready() -> void:
	screen_look.set_shader_parameter("picture", _view.get_texture())
	_screen.texture = _finish.get_texture()
	RenderingServer.global_shader_parameter_set("ns_mirror", _mirror.get_texture())
	get_viewport().size_changed.connect(_fit)
	_fit()


func _exit_tree() -> void:
	if get_viewport().size_changed.is_connected(_fit):
		get_viewport().size_changed.disconnect(_fit)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and bounce:
		bounce.close()


# ------------------------------------------------------------------ the room

## The play camera for a room of this size.
static func play(w: int, d: int) -> Dictionary:
	return {target = Vector3(w / 2.0 - 0.25, 0.6, d / 2.0 - 0.55), yaw = 28.0, pitch = 35.0, view = 8.3 * (0.35 + 0.65 * maxf(w / 9.0, d / 8.0))}


## Size of the shop floor in tiles: 9 by 8, 11 by 8 or 11 by 10. Hangs tubes and ceiling to suit.
func room(w: int, d: int) -> void:
	_size = Vector2i(w, d)
	(_floor.mesh as PlaneMesh).size = Vector2(w, d)
	_floor.position = Vector3(w / 2.0, 0, d / 2.0)
	_beside.mesh = _sides(w)
	RenderingServer.global_shader_parameter_set("ns_room", Vector2(w, d))
	_swept = Image.create_empty(w * SWEPT, d * SWEPT, false, Image.FORMAT_RGB8)
	_swept.fill(Color(0.5, 1.0, 0.0))
	_swept_pic = ImageTexture.create_from_image(_swept)
	_floor_mat.set_shader_parameter("swept", _swept_pic)
	var tubes := tube_spots(w, d)
	lamps.room(tubes)
	lamps.way_out(Vector3(0.5, 2.45, d - 0.85))
	_floor_mat.set_shader_parameter("tube_count", tubes.size())
	tubes.resize(6)
	_floor_mat.set_shader_parameter("tube_at", PackedVector2Array(tubes))
	_hang(w, d)
	furnish(_solids)


## The average colour of the walls, paint and tiles together. Light that has bounced off them
## carries it.
func walls(paint: Color) -> void:
	_wall = paint.srgb_to_linear()
	furnish(_solids)


## A ceiling model instead of the plain one: tiles, lamp housings, and if a node in it is
## called `fan` that one turns. Its origin is the room's corner on the floor, like the shell's.
func ceiling(n: Node3D) -> void:
	for c in _ceiling.get_children():
		if c.has_meta("plain"):
			c.queue_free()
	_ceiling.add_child(n)
	var fan := n.find_child("fan*", true, false)
	if fan is MeshInstance3D:
		_fan.queue_free()
		_fan = fan
	_unseen(n)


## Where the ceiling tubes hang.
static func tube_spots(w: int, d: int) -> Array[Vector2]:
	var out: Array[Vector2] = []
	for j in 2:
		for x: float in ([3.0, 6.1, 9.2] if w > 10 else [3.0, 7.1]):
			out.append(Vector2(x, (j + 0.5) / 2.0 * d))
	return out


## Pattern (a file in assets/textures/floor_*.png), three colours, and tier 0 to 3.
## The colours are the player's choice, but the floor is the quietest thing in the room: it
## is brought down to one low brightness and its two main colours to within a few steps of
## each other, so that reflections have somewhere to glow and orange stays with the bus.
func floor_look(pattern: String, colours: Array, tier: int) -> void:
	_floor_mat.set_shader_parameter("pattern", picture("floor_" + pattern))
	var lum: Array[float] = []
	for c in colours:
		lum.append(Color(c).get_luminance())
	var middle := (lum[0] + lum[1]) / 2.0
	for i in 3:
		var c := Color(colours[i])
		var want := FLOOR_BRIGHT + clampf((lum[i] - middle) * 0.4, -FLOOR_APART / 2.0, FLOOR_APART / 2.0)
		if i == 2:
			want = FLOOR_BRIGHT + FLOOR_APART * (-0.55 if lum[2] < middle else 0.5)
		# Strong warm paint gives up most of its colour, cool paint some, and what is left
		# leans towards the green of the tubes.
		var strong := clampf((maxf(c.r, maxf(c.g, c.b)) - minf(c.r, minf(c.g, c.b))) / 0.4, 0.0, 1.0)
		var warm := smoothstep(0.02, 0.12, c.r - c.b) * strong
		c = c.lerp(Color(lum[i] * 0.90, lum[i] * 1.03, lum[i] * 0.99), 0.42 + 0.38 * warm)
		c = Color(c.r, c.g, c.b) * (want / maxf(0.01, c.get_luminance()))
		var lin := c.srgb_to_linear()
		_floor_mat.set_shader_parameter(["colour_a", "colour_b", "colour_c"][i], Vector3(lin.r, lin.g, lin.b))
	_floor_mat.set_shader_parameter("gloss", GLOSS[tier])
	_floor_mat.set_shader_parameter("broken", BROKEN[tier])


## What stands in the room, so that light bounces off it and the floor darkens under it.
## The nodes among them throw their shadows as one until this is called again.
func furnish(solids: Array) -> void:
	_solids = solids
	still(_fixed)
	var feet := PackedVector4Array()
	for s: Dictionary in solids:
		if s.from.y < 0.15 and feet.size() < 40:
			feet.append(Vector4((s.from.x + s.to.x) / 2.0, (s.from.z + s.to.z) / 2.0, (s.to.x - s.from.x) / 2.0, (s.to.z - s.from.z) / 2.0))
	_floor_mat.set_shader_parameter("thing_count", feet.size())
	feet.resize(40)
	_floor_mat.set_shader_parameter("things", feet)
	bounce.build(_shell() + solids, lamps.for_bounce(), Vector2(_size))


## One entry for furnish(): a fitting of this kind, where its node is now. Another colour than
## usual can be given. Anything that is not a node can be written out by hand, in room units:
## {from, to = Vector3, paint, glow = Color (linear), open = 0 to 1}.
func box(kind: String, node: Node3D, paint := "") -> Dictionary:
	var k: Dictionary = STUFF.get(kind, {})
	var b := bounds(node)
	return {
		node = node, from = b.position, to = b.end, open = k.get("open", 0.0), glow = k.get("glow", Color.BLACK),
		paint = Color(paint if paint else k.get("paint", "#6b7678")).srgb_to_linear(),
	}


## The room a node takes up, in world units.
static func bounds(n: Node3D) -> AABB:
	var out := AABB()
	for m: Node in [n] + n.find_children("*", "MeshInstance3D", true, false):
		if m is MeshInstance3D and m.mesh:
			var b: AABB = m.global_transform * m.get_aabb()
			out = out.merge(b) if out.has_surface() else b
	return out


## What never moves: its shadows and those of the fittings are drawn as one from now on.
func still(nodes: Array) -> void:
	_fixed = nodes
	shade.still(nodes + _solids.map(func(s): return s.get("node")))


## A fitting's own light, hung on its node. Returns the light, to dim or remove.
func lamp(kind: String, on: Node3D) -> Light3D:
	lamps.wire(on)
	return lamps.small(kind, on)


## The clerk: a little light of their own goes with them.
func hero(n: Node3D) -> void:
	lamps.hero(n)


## Whatever glows under this node runs on the shop's electricity: it goes dark in a power cut.
func wire(on: Node) -> void:
	lamps.wire(on)


# ------------------------------------------------------------------ as the night goes on

## The floor's dirt and water, two bytes a cell, west to east and then north to south.
func set_grime(bytes: PackedByteArray, w: int, h: int) -> void:
	var im := Image.create_from_data(w, h, false, Image.FORMAT_RG8, bytes)
	if _grime and _grime.get_size() == Vector2(w, h):
		_grime.update(im)
	else:
		_grime = ImageTexture.create_from_image(im)
		_floor_mat.set_shader_parameter("grime", _grime)


## Everybody standing on the floor: x, z, height, half width. Sizes are not used, on purpose.
func set_people(list: Array) -> void:
	var at := PackedVector4Array()
	var moves := PackedFloat32Array()
	for i in mini(list.size(), 16):
		at.append(list[i])
		var v := 0.0
		for p: Vector4 in _people:
			var d := Vector2(p.x - list[i].x, p.y - list[i].y).length()
			if d < 0.3:
				v = clampf(d * 20.0, 0.0, 1.0)
				break
		moves.append(v)
	_people = list.duplicate()
	_floor_mat.set_shader_parameter("who_count", at.size())
	at.resize(16)
	moves.resize(16)
	_floor_mat.set_shader_parameter("who_at", at)
	_floor_mat.set_shader_parameter("who_moves", moves)


## The mop is at this place, going this way (heading). Call while it is on the floor: the
## film it leaves lies in arcs across its path.
func mop(at: Vector3, heading: float) -> void:
	var c := Vector2(at.x, at.z) * SWEPT
	var dir := Color(sin(heading) * 0.5 + 0.5, cos(heading) * 0.5 + 0.5, 1.0)
	var r := 0.75 * SWEPT
	for y in range(maxi(0, int(c.y - r)), mini(_swept.get_height(), int(c.y + r) + 1)):
		for x in range(maxi(0, int(c.x - r)), mini(_swept.get_width(), int(c.x + r) + 1)):
			var k := 1.0 - smoothstep(r * 0.55, r, Vector2(x + 0.5, y + 0.5).distance_to(c))
			if k > 0.0:
				_swept.set_pixel(x, y, _swept.get_pixel(x, y).lerp(dir, k))
	_swept_new = true


func power(level: float) -> void:
	lamps.power = clampf(level, 0.0, 1.0)


func tube(i: int, level: float) -> void:
	if i < lamps.levels.size():
		lamps.levels[i] = clampf(level, 0.0, 1.0)


func dawn(t: float) -> void:
	lamps.dawn = clampf(t, 0.0, 1.0)


func rain(level: float) -> void:
	RenderingServer.global_shader_parameter_set("ns_rain", clampf(level, 0.0, 1.0))


func bus(x: float, windows: float, headlights := 0.0) -> void:
	lamps.bus_at = x
	lamps.bus_lit = windows
	lamps.head_lit = headlights


# ------------------------------------------------------------------ the camera

## Move the camera to a pose. 0 seconds is a cut.
func go(pose: Dictionary, seconds := 0.0) -> void:
	_from = _pose.duplicate()
	_to = _pose.merged(pose, true)
	_secs = seconds
	_k = 0.0 if seconds > 0.0 else 1.0
	if seconds <= 0.0:
		_pose = _to.duplicate()
		_pan = _pan_goal
		_aim()


func follow(point: Vector3) -> void:
	var d := point - (_pose.target as Vector3)
	_pan_goal = Vector2(d.dot(_basis.x), d.dot(_basis.y)) / _unit


func close_up(t: float) -> void:
	_floor_mat.set_shader_parameter("deep", clampf(t, 0.0, 1.0))


func shake(amount: float) -> void:
	_knock = clampf(_knock + amount, 0.0, 1.0)


func cover(colour: Color, seconds := 0.0) -> void:
	_cover_from = _cover_now()
	_cover_to = colour if colour.a > 0.0 else Color(_cover_from, 0.0)
	_cover_secs = seconds
	_cover_k = 0.0 if seconds > 0.0 else 1.0
	screen_look.set_shader_parameter("cover", _cover_now())


# ------------------------------------------------------------------ for the interface

## A place in the world, in screen pixels.
func to_screen(p: Vector3) -> Vector2:
	var v := (p - _eye) * _basis
	var k := _far_off / maxf(0.001, -v.z) / _unit
	return _corner + Vector2(drawn) * pixel / 2.0 + Vector2(v.x * k - _shift.x, -(v.y * k - _shift.y)) * pixel


## Where the line through a point of the screen starts, and which way it goes.
func ray(at: Vector2) -> Array[Vector3]:
	var q := (at - _corner) / pixel - Vector2(drawn) / 2.0
	return [_eye, (_basis * Vector3((q.x + _shift.x) * _unit, (-q.y + _shift.y) * _unit, -_far_off)).normalized()]


## The place on the floor, or at some height above it, under a point of the screen.
func floor_at(at: Vector2, height := 0.0) -> Vector3:
	var r := ray(at)
	return r[0] + r[1] * ((height - r[0].y) / minf(-0.0001, r[1].y))


## For looking at things: the whole picture as the camera under the floor takes it, which is
## the right way up.
func only_mirror(on: bool) -> void:
	screen_look.set_shader_parameter("picture", (_mirror if on else _view).get_texture())


## Show something only above the floor, only in it, or in both.
static func show_only(n: Node, layers: int, body := false) -> void:
	body = body or n is Skeleton3D or n is MeshInstance3D and n.skin != null
	if n is VisualInstance3D and not n is Light3D:
		n.layers = layers | (SOMEBODY if body and layers & BOTH else 0)
	for c in n.get_children():
		show_only(c, layers, body)


# ------------------------------------------------------------------ settings

## 2 is the picture as it is meant. 1 throws shadows from every other tube, coarser ones, and
## none in the street. 0 throws none at all, gathers no shade in corners and lets less rain fall.
## The floor, the light and the colours are the same in all three: how well anybody is seen never
## depends on this.
func quality(level: int) -> void:
	level = clampi(level, 0, 2)
	lamps.shadows(level)
	weather.many([0.35, 0.7, 1.0][level])
	ink_look.set_shader_parameter("shade", 0.75 if level > 0 else 0.0)
	_view.positional_shadow_atlas_size = [256, 2048, 4096][level]


func settle() -> void:
	while bounce.work(8):
		pass
	shade.make()


# ------------------------------------------------------------------ inside

## A picture from assets/textures, imported or not.
static func picture(id: String) -> Texture2D:
	var path := "res://assets/textures/%s.png" % id
	# In the finished game as it was imported; until then as the file is this moment.
	if not OS.has_feature("editor") and ResourceLoader.exists(path):
		return load(path)
	var im := Image.load_from_file(ProjectSettings.globalize_path(path))
	if im == null:
		push_error("stage: no picture %s" % path)
		return null
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)


func _furniture() -> void:
	_floor.name = "Floor"
	_floor.mesh = PlaneMesh.new()
	_floor_mat.shader = preload("res://shaders/floor.gdshader")
	_floor.material_override = _floor_mat
	_floor.layers = ABOVE
	_floor.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(_floor)
	_ground.name = "Ground"
	_ground.mesh = _street_mesh()
	_ground_mat.shader = preload("res://shaders/ground.gdshader")
	_ground.material_override = _ground_mat
	_ground.layers = ABOVE
	_ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(_ground)
	_beside.name = "Beside"
	_beside.material_override = _ground_mat
	_beside.layers = ABOVE
	_beside.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(_beside)
	_ceiling.name = "Ceiling"
	world.add_child(_ceiling)
	world.add_child(lamps)
	world.add_child(shade)
	world.add_child(weather)
	var q := QuadMesh.new()
	q.custom_aabb = AABB(Vector3.ONE * -500, Vector3.ONE * 1000)
	ink_look.shader = preload("res://shaders/ink.gdshader")
	ink_look.render_priority = -100
	var ink := MeshInstance3D.new()
	ink.name = "Ink"
	ink.mesh = q
	ink.material_override = ink_look
	ink.layers = BOTH
	ink.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(ink)
	room(_size.x, _size.y)
	floor_look("lino", ["#b7b594", "#a4a98b", "#6f745f"], 0)
	set_people([])
	var clean := PackedByteArray()
	clean.resize(_size.x * _size.y * 512)
	set_grime(clean, _size.x * 16, _size.y * 16)


## Pavement at floor height from the shopfront to the kerb, and a road a step below it.
static func _street_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var quad := func(a: Vector3, b: Vector3, c: Vector3, d: Vector3):
		for v in [a, b, c, a, c, d]:
			st.add_vertex(v)
	for x in range(-26, 34, 6):
		quad.call(Vector3(x, 0, -3), Vector3(x + 6, 0, -3), Vector3(x + 6, 0, 0), Vector3(x, 0, 0))
		quad.call(Vector3(x, -0.12, -26), Vector3(x + 6, -0.12, -26), Vector3(x + 6, -0.12, -3.0001), Vector3(x, -0.12, -3.0001))
		quad.call(Vector3(x, -0.12, -3), Vector3(x + 6, -0.12, -3), Vector3(x + 6, 0, -3), Vector3(x, 0, -3))
	st.generate_normals()
	return st.commit()


## Pavement to the left and right of the shop. How it ends is up to the shader.
static func _sides(w: int) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.UP)
	for x: Vector2 in [Vector2(-9, 0), Vector2(w, w + 9)]:
		for v in [Vector3(x.x, 0, 0), Vector3(x.y, 0, 0), Vector3(x.y, 0, 9), Vector3(x.x, 0, 0), Vector3(x.y, 0, 9), Vector3(x.x, 0, 9)]:
			st.add_vertex(v)
	return st.commit()


## From the road the town stands there instead.
func beside(on: bool) -> void:
	_beside.visible = on


## Ceiling, tubes and fan. Only the floor ever shows them.
func _hang(w: int, d: int) -> void:
	for c in _ceiling.get_children():
		c.queue_free()
	_tube_mats.clear()
	var plane := PlaneMesh.new()
	plane.size = Vector2(w, d)
	var top := MeshInstance3D.new()
	top.mesh = plane
	top.position = Vector3(w / 2.0, 2.82, d / 2.0)
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/ceiling.gdshader")
	top.material_override = m
	top.set_meta("plain", true)
	_ceiling.add_child(top)
	var case := HouseMaterial.plain(Color("#7fa594"))
	for at in tube_spots(w, d):
		var box := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(1.62, 0.07, 0.3)
		box.mesh = bm
		box.material_override = case
		box.position = Vector3(at.x, 2.79, at.y)
		box.set_meta("plain", true)
		_ceiling.add_child(box)
		var glow := StandardMaterial3D.new()
		glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_tube_mats.append(glow)
		for s in [-0.085, 0.085]:
			var t := MeshInstance3D.new()
			var tm := BoxMesh.new()
			tm.size = Vector3(1.5, 0.05, 0.06)
			t.mesh = tm
			t.material_override = glow
			t.position = Vector3(at.x, 2.73, at.y + s)
			_ceiling.add_child(t)
	_fan = _make_fan()
	_fan.position = Vector3(tube_spots(w, d)[0].x + 2.05, 2.5, d / 2.0)
	_ceiling.add_child(_fan)
	_unseen(_ceiling)


## Three paddles on a round hub. Four plain ones made a cross that looked painted on the floor.
static func _make_fan() -> MeshInstance3D:
	const EDGE := [Vector2(0.1, 0.035), Vector2(0.24, 0.05), Vector2(0.36, 0.125), Vector2(0.62, 0.15), Vector2(0.72, 0.12), Vector2(0.77, 0.05)]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.DOWN)
	for i in 3:
		# A little askew, so that air and light take hold of it.
		var turn := Transform3D(Basis(Vector3.UP, i * TAU / 3.0) * Basis(Vector3.RIGHT, 0.2))
		for k in EDGE.size() - 1:
			var a: Vector2 = EDGE[k]
			var b: Vector2 = EDGE[k + 1]
			for v in [Vector3(a.x, 0, -a.y), Vector3(b.x, 0, -b.y), Vector3(b.x, 0, b.y), Vector3(a.x, 0, -a.y), Vector3(b.x, 0, b.y), Vector3(a.x, 0, a.y)]:
				st.add_vertex(turn * v)
	var fan := MeshInstance3D.new()
	fan.mesh = st.commit()
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("#4d6f66")
	m.resource_name = "fan_two"
	fan.material_override = HouseMaterial.dress(m)
	for r in [[0.15, 0.1, 0.0, "#7fa091"], [0.07, 0.06, -0.07, "#b9cdbb"]]:
		var hub := MeshInstance3D.new()
		var c := CylinderMesh.new()
		c.top_radius = r[0]
		c.bottom_radius = r[0] * 0.85
		c.height = r[1]
		c.radial_segments = 10
		hub.mesh = c
		hub.position.y = r[2]
		hub.material_override = HouseMaterial.plain(Color(r[3]))
		fan.add_child(hub)
	return fan


## Only the floor shows it, and it throws no shadow.
static func _unseen(n: Node) -> void:
	show_only(n, HUNG)
	for g: GeometryInstance3D in n.find_children("*", "GeometryInstance3D", true, false):
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## Walls, shopfront, counter-height glass and ceiling, for the bounced light.
func _shell() -> Array:
	var w := float(_size.x)
	var d := float(_size.y)
	return [
		{from = Vector3(-0.3, 0, -0.1), to = Vector3(0, 2.82, d + 0.1), paint = _wall},
		{from = Vector3(-0.3, 0, -0.12), to = Vector3(3.2, 0.52, 0), paint = Color(0.1, 0.3, 0.26)},
		{from = Vector3(5.2, 0, -0.12), to = Vector3(w + 0.1, 0.52, 0), paint = Color(0.1, 0.3, 0.26)},
		{from = Vector3(-0.3, 2.42, -0.12), to = Vector3(w + 0.1, 2.82, 0), paint = Color(0.1, 0.3, 0.26)},
		{from = Vector3(-0.3, 2.82, -0.1), to = Vector3(w + 0.1, 3.4, d + 0.1), paint = Color(0.2, 0.36, 0.33)},
		{from = Vector3(-0.3, 0, d), to = Vector3(w + 0.1, 0.12, d + 0.1), paint = Color(0.1, 0.2, 0.18)},
		{from = Vector3(-12, 0, -10.4), to = Vector3(24, 1.1, -10.1), paint = Color(0.06, 0.07, 0.08)},
	]


func _set_pixels(v: int) -> void:
	pixels = v
	if is_inside_tree():
		_fit()


## How large a drawn pixel is on the screen when fine, standard or chunky. Always a whole
## number, and fine stops short of drawing the window's own pixels one by one: that is no
## longer this game, and costs four times as much.
static func sizes(lines: int) -> Array[int]:
	var standard := maxi(1, roundi(lines / 540.0))
	if lines < 800:
		standard = maxi(1, roundi(lines / 400.0))
	return [clampi(ceili(lines / 800.0), 1, standard), standard, maxi(standard + 1, roundi(lines / 360.0))]


func _fit() -> void:
	_host = get_viewport().get_visible_rect().size
	pixel = sizes(int(_host.y))[pixels]
	drawn = Vector2i((_host / pixel).ceil()) + Vector2i.ONE * 2 * MARGIN
	_view.size = drawn
	_mirror.size = drawn
	_finish.size = drawn
	_paper.size = Vector2(drawn)
	_screen.size = Vector2(drawn * pixel)
	_aim()


func _cover_now() -> Color:
	return _cover_from.lerp(_cover_to, _cover_k)


func _process(dt: float) -> void:
	clock += dt
	RenderingServer.global_shader_parameter_set("ns_time", clock)
	if _k < 1.0:
		_k = minf(1.0, _k + dt / _secs)
		var e := _k * _k * (3.0 - 2.0 * _k)
		_pose = {
			target = (_from.target as Vector3).lerp(_to.target, e),
			yaw = rad_to_deg(lerp_angle(deg_to_rad(_from.yaw), deg_to_rad(_to.yaw), e)),
			pitch = lerpf(_from.pitch, _to.pitch, e),
			view = lerpf(_from.view, _to.view, e),
		}
	_pan = _pan.lerp(_pan_goal, 1.0 - exp(-dt * 4.0))
	_knock = maxf(0.0, _knock - dt * 1.6)
	if _cover_k < 1.0:
		_cover_k = minf(1.0, _cover_k + dt / _cover_secs)
		screen_look.set_shader_parameter("cover", _cover_now())
	_aim()
	lamps.tick(dt, bounce)
	_fan.rotation.y = clock * 1.3
	_fan.set_instance_shader_parameter("lift", lamps.shop * 0.8)    # no lamp reaches its underside
	weather.tick(lamps.street, lamps.shop, lamps.bus_at, lamps.bus_lit)
	var now := PackedFloat32Array()
	now.resize(6)
	for i in _tube_mats.size():
		now[i] = lamps.levels[i] * lamps.power
		_tube_mats[i].albedo_color = Color("#16302b").lerp(Color("#e8fff2") if lamps.tint == Color.WHITE else lamps.tint.lerp(Color.WHITE, 0.35), now[i])
	_floor_mat.set_shader_parameter("tube_level", now)
	var early := lamps.dawn * lamps.dawn
	RenderingServer.global_shader_parameter_set("ns_night", Vector3(0.012, 0.022, 0.028).lerp(Vector3(0.88, 0.8, 0.88), early))
	_sky.background_color = Color("#04080a").lerp(Color("#d3a894"), early)
	_ground_mat.set_shader_parameter("beyond", _sky.background_color)
	bounce.work(3)
	shade.tick(dt)
	_settling += dt
	if _settling > 0.5:
		_settling = 0.0
		_fade_streaks()
	if _swept_new:
		_swept_new = false
		_swept_pic.update(_swept)


## The film a mop leaves settles in about a quarter of a minute.
func _fade_streaks() -> void:
	var d := _swept.get_data()
	for i in range(2, d.size(), 3):
		if d[i] > 0:
			d[i] = maxi(0, d[i] - 9)
			_swept_new = true
	if _swept_new:
		_swept.set_data(_swept.get_width(), _swept.get_height(), false, Image.FORMAT_RGB8, d)


func _aim() -> void:
	var yaw := deg_to_rad(_pose.yaw)
	var pitch := deg_to_rad(_pose.pitch)
	# A narrow window stands further back rather than cutting the shop off.
	var pull := lerpf(1.0, maxf(1.0, 1.28 / (_host.x / _host.y)), 0.8)
	var tall: float = _pose.view * pull
	_far_off = tall / 2.0 / tan(deg_to_rad(FOV / 2.0))
	_unit = tall / (_host.y / pixel)
	var back := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch))
	var right := Vector3(cos(yaw), 0, -sin(yaw))
	_basis = Basis(right, back.cross(right), back)
	_eye = _pose.target + back * _far_off
	# The lens slides by whole drawn pixels; what is left over moves the enlarged picture.
	var want := _pan
	if _knock > 0.0:
		want += Vector2(sin(clock * 71.0), cos(clock * 57.0)) * _knock * _knock * 0.12 / _unit
	_shift = want.round()
	var rest := want - _shift
	var near := minf(NEAR, _far_off * 0.35)
	var size := _unit * drawn.y * near / _far_off
	for c: Camera3D in [_cam, _mcam]:
		c.near = near
		# On an upright window it stands a long way off.
		c.far = maxf(FAR, _far_off + 40.0)
		c.size = size
	_cam.frustum_offset = _shift * _unit * near / _far_off
	_mcam.frustum_offset = Vector2(_shift.x, -_shift.y) * _unit * near / _far_off
	_cam.transform = Transform3D(_basis, _eye)
	# Under the floor, looking up through it. The picture comes out upside down, and the
	# floor turns it back by reading it from the bottom: pixel for pixel, no projection.
	var flip := Vector3(1, -1, 1)
	_mcam.transform = Transform3D(Basis(right, -(_basis.y * flip), back * flip), _eye * flip)
	_corner = ((_host - Vector2(drawn * pixel)) / 2.0).floor() - (Vector2(rest.x, -rest.y) * pixel).round()
	_screen.position = _corner
	# What is painted by pixel (dither, broken reflections) moves with the world, not the window.
	var anchor := Vector2(_shift.x, -_shift.y)
	screen_look.set_shader_parameter("anchor", Vector2(posmod(anchor.x, 4.0), posmod(anchor.y, 4.0)))
	_floor_mat.set_shader_parameter("anchor", anchor)
