extends Node3D
# The building: the wall behind the counter, the shopfront with its sliding doors, the clock, the
# stockroom's curtain, and for looking at it from the road the roof, the sign and the two walls
# the play view leaves out. The counter and the shelves behind the till are fittings, not this.
#
# The artists' own building is used as soon as there is one: shop/shell_9x8, shell_11x8 and
# shell_11x10, and shop/front_… for what only the road sees. In those, these names mean something:
#   door_l, door_r          slide apart along x
#   clock_hour, clock_minute   turn about their own z. Both point up at twelve
#   curtain_0, curtain_1 …  strips over the stockroom's doorway, hung from their origins
#   poster_0 …              where a shelf behind the till could go: hidden when there is one
#   sign                    its material gets the player's sign as a picture
#   wall_paint, wall_tile, wall_trim   materials painted in greys: they get the player's colours
# Until then it is built here, in the player's wall style, for every size of room.

const Kit := preload("res://view/room/kit.gd")
const Dots := preload("res://view/room/dots.gd")
const Models := preload("res://view/room/models.gd")

const DOOR_X := 4.2
const HIGH := 2.7
const LOW := 0.52
const SLIDE := 0.86
const FRAME := "#2f6f5e"

## What only the road sees.
var front := Node3D.new()

var _doors: Array[Node3D] = []
var _at: Array[float] = []
var _hour: Node3D
var _minute: Node3D
var _strips: Array[Node3D] = []
var _still: Array[Node3D] = []
## The stockroom's doorway: shut, opening, open, closing, or held by whoever stands in it.
enum Curtain { CLOSED, OPENING, OPEN, CLOSING, BLOCKED }
var curtain := Curtain.CLOSED
## How far the strips are pushed aside, 0 to 1, and how fast that is changing.
var _aside := 0.0
var _speed := 0.0
## How long it stays open yet, and each strip's own way of hanging.
var _stay := 0.0
var _hang: Array[Vector3] = []
var _way_out: MeshInstance3D
var _dark := -1.0


func _init(w: int, d: int, save: Save) -> void:
	name = "Shell"
	front.name = "Front"
	var pal := pal_of(save)
	var id := "%dx%d" % [w, d]
	if Models.real("shop", "shell_" + id):
		var n := Models.get_one("shop", "shell_" + id)
		_restyle(n, "wall", "wall_%s_%s" % [save.style.wall, id])
		_theirs(n, save, pal)
	else:
		_ours(w, d, save, pal)
	if Models.real("shop", "front_" + id):
		var f := Models.get_one("shop", "front_" + id)
		_restyle(f, "back_wall", "back_%s_%s" % [save.style.wall, id])
		_paint(f, save, pal)
		front.add_child(f)
	else:
		_road_side(w, d, save, pal)
	front.visible = false
	add_child(front)
	_emergency_light(d - 0.85)


## Three colours: paint, tile and trim.
static func pal_of(save: Save) -> Array:
	var style: Data.WallStyle = Data.WALLS[0]
	for s in Data.WALLS:
		if s.kind == save.style.wall:
			style = s
	return style.pals[save.style.wall_pal if save.style.wall_pal < style.pals.size() else 0]


## What stands still for good, for Stage.still().
func still() -> Array:
	return _still + ([front] if front.visible else [])


# ------------------------------------------------------------------ what moves

## 0 shut, 1 open.
func open(k: float) -> void:
	for i in _doors.size():
		_doors[i].position.x = _at[i] + (k * SLIDE if i else -k * SLIDE)


## Minutes since midnight.
func clock(minutes: float) -> void:
	if _minute:
		_minute.rotation.z = -fposmod(minutes, 60.0) / 60.0 * TAU
		_hour.rotation.z = -fposmod(minutes, 720.0) / 720.0 * TAU


## Somebody has gone through the curtain. Once more while it is open only keeps it open.
func brush() -> void:
	_stay = maxf(_stay, 0.55)


## How far the clerk is from the middle of the doorway. It opens nearer than it shuts, so that nobody
## standing at the edge can make it change its mind.
func at_curtain(far: float) -> void:
	if far < 0.62:
		_stay = maxf(_stay, 0.12)
		if curtain == Curtain.OPEN:
			curtain = Curtain.BLOCKED
	elif far < 0.95 and _aside > 0.3:
		_stay = maxf(_stay, 0.12)
	elif curtain == Curtain.BLOCKED:
		curtain = Curtain.OPEN


## One spring for all the strips, so that they part together and never swing through each other.
func _part(dt: float) -> void:
	_stay = maxf(0.0, _stay - dt)
	var want := 1.0 if _stay > 0.0 else 0.0
	if want == 0.0 and _aside == 0.0 and _speed == 0.0:
		return
	# Pushed open quickly, falls back softly with one small swing past the middle.
	var k := 90.0 if want else 38.0
	var brake := 19.0 if want else 7.4
	_speed += ((want - _aside) * k - _speed * brake) * minf(dt, 0.033)
	_aside += _speed * minf(dt, 0.033)
	if want == 0.0 and absf(_aside) < 0.004 and absf(_speed) < 0.02:
		_aside = 0.0
		_speed = 0.0
		curtain = Curtain.CLOSED
	elif want == 0.0:
		curtain = Curtain.CLOSING
	elif _aside > 0.93:
		curtain = Curtain.BLOCKED if curtain == Curtain.BLOCKED else Curtain.OPEN
	else:
		curtain = Curtain.OPENING
	var n := _strips.size()
	for i in n:
		# -1 at one side of the doorway to 1 at the other: the middle ones give way most.
		var side := (i - (n - 1) / 2.0) / maxf(1.0, (n - 1) / 2.0)
		var give := 1.0 - 0.55 * absf(side)
		_strips[i].rotation = _hang[i] + Vector3(signf(side + 0.001) * -0.2 * give, 0.0, 0.34 * give) * _aside


func tick(dt: float, power := 1.0) -> void:
	if power != _dark:
		# It has a battery, and comes on when nothing else does.
		_dark = power
		_way_out.set_instance_shader_parameter("glow", lerpf(1.0, 0.06, power))
	_part(dt)


# ------------------------------------------------------------------ the artists' building

func _theirs(n: Node3D, save: Save, pal: Array) -> void:
	add_child(n)
	_paint(n, save, pal)
	for id in ["door_l", "door_r"]:
		var leaf := Models.part(n, id)
		if leaf:
			_doors.append(leaf)
			_at.append(leaf.position.x)
	_hour = Models.part(n, "clock_hour")
	_minute = Models.part(n, "clock_minute")
	if not _hour:
		_minute = null
	for s: Node3D in n.find_children("curtain_*", "Node3D", true, false):
		_strips.append(s)
		_hang.append(s.rotation)
	for i in save.backbar.size():
		var p := Models.part(n, "poster_%d" % i)
		if p:
			p.visible = false
	for c: Node3D in n.get_children():
		if not c in _doors and not c in _strips:
			_still.append(c)


## The building comes with the first wall style on it. The others are models of their own, put where that part was.
static func _restyle(n: Node3D, id: String, by: String) -> void:
	var was := Models.part(n, id)
	if not was or not Models.real("shop", by):
		return
	var on := was.get_parent()
	on.remove_child(was)
	was.free()
	var now := Models.get_one("shop", by)
	now.name = id
	on.add_child(now)


## The player's colours and words on a model.
func _paint(n: Node3D, save: Save, pal: Array) -> void:
	var own := {}
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat := m.get_active_material(i) as ShaderMaterial
			if not mat:
				continue
			var which := ["wall_paint", "wall_tile", "wall_trim"].find(mat.resource_name.trim_suffix("_two"))
			if which >= 0:
				if not own.has(mat):
					own[mat] = mat.duplicate()
					own[mat].set_shader_parameter("albedo", Color(pal[which]))
				m.set_surface_override_material(i, own[mat])
		if m.name.begins_with("sign"):
			m.material_override = _sign(save)


# ------------------------------------------------------------------ the one built here

func _ours(w: int, d: int, save: Save, pal: Array) -> void:
	var wall := HouseMaterial.plain(Color.WHITE)
	wall.set_shader_parameter("albedo_texture", _wallpaper(save.style.wall, pal))
	var k := Kit.new()
	# The wall behind the counter, and the cut edges that say this is a slice of a building.
	_wall(self, wall, Vector3(0, 0, d), Vector3(0, 0, 0), 0.0, HIGH)
	k.box(Vector3(0.2, HIGH, d + 0.2), "#22332f", Vector3(-0.12, 0, d / 2.0 - 0.1))
	k.box(Vector3(0.24, 0.05, d + 0.22), "#3c5a51", Vector3(-0.11, HIGH, d / 2.0 - 0.1))
	k.box(Vector3(w + 0.3, 0.1, 0.14), "#2b4a42", Vector3(w / 2.0, 0, d + 0.07))
	k.box(Vector3(0.14, 0.1, d), "#2b4a42", Vector3(w + 0.07, 0, d / 2.0))
	# The shopfront: a low tiled wall, posts, rails and glass.
	var glass := _pane()
	for part: Array in [[0.0, DOOR_X - 1.0], [DOOR_X + 1.0, float(w)]]:
		var a: float = part[0]
		var b: float = part[1]
		var long := b - a
		var mid := (a + b) / 2.0
		_wall(self, wall, Vector3(a, 0, 0), Vector3(b, 0, 0), 0.0, LOW)
		k.box(Vector3(long, LOW, 0.16), "#5f7f73", Vector3(mid, 0, -0.085))
		k.box(Vector3(long, 0.05, 0.26), "#c9d6cc", Vector3(mid, LOW, -0.06))
		var n := maxi(1, roundi(long / 1.6))
		for i in n + 1:
			k.box(Vector3(0.07, 2.42 - LOW, 0.09), FRAME, Vector3(a + long * i / n + (0.035 if i == 0 else -0.035 if i == n else 0.0), LOW + 0.05, -0.08))
		k.box(Vector3(long, 0.05, 0.07), FRAME, Vector3(mid, 1.95, -0.08))
		Kit.hang(self, Kit.card(Vector2(long, 1.9), Rect2(0, 0, long * 0.5, 1)), glass, Vector3(mid, LOW, -0.08)).layers = Stage.ABOVE
	k.box(Vector3(w + 0.2, 0.2, 0.14), FRAME, Vector3(w / 2.0 - 0.1, 2.42, -0.08))
	k.box(Vector3(w + 0.22, 0.04, 0.18), "#4b8f7c", Vector3(w / 2.0 - 0.1, 2.62, -0.08))
	for x: float in [DOOR_X - 1.0, DOOR_X + 1.0]:
		k.box(Vector3(0.12, 2.42, 0.18), FRAME, Vector3(x, 0, -0.08))
	k.box(Vector3(2.0, 0.22, 0.22), "#24564a", Vector3(DOOR_X, 2.2, -0.08))
	k.box(Vector3(2.0, 0.015, 0.5), "#6f7f79", Vector3(DOOR_X, 0.001, -0.1))
	for s: float in [-1.0, 1.0]:
		var leaf := Node3D.new()
		leaf.name = "door_l" if s < 0.0 else "door_r"
		leaf.position = Vector3(DOOR_X + s * 0.5, 0, -0.03 - (0.05 if s > 0.0 else 0.0))
		add_child(leaf)
		var f := Kit.new()
		f.box(Vector3(0.96, 0.12, 0.05), "#3f8a75", Vector3(0, 0.01, 0))
		f.box(Vector3(0.96, 0.08, 0.05), "#3f8a75", Vector3(0, 2.12, 0))
		for e: float in [-1.0, 1.0]:
			f.box(Vector3(0.07, 2.18, 0.05), "#3f8a75", Vector3(e * 0.445, 0.01, 0))
		f.box(Vector3(0.05, 0.36, 0.09), "#c9d3d0", Vector3(-s * 0.36, 0.9, 0))
		for z: float in [-0.02, 0.02]:
			f.box(Vector3(0.84, 0.07, 0.01), "#d8cba4", Vector3(0, 1.15, z))
		leaf.add_child(f.done())
		Kit.hang(leaf, Kit.card(Vector2(0.84, 2.0), Rect2(0, 0, 0.42, 1)), glass, Vector3(0, 0.12, 0)).layers = Stage.ABOVE
		_doors.append(leaf)
		_at.append(leaf.position.x)
	_behind_the_till(k, d, save)
	var solid := k.done()
	solid.name = "Solid"
	add_child(solid)
	_still.append(solid)


func _behind_the_till(k: Kit, d: int, save: Save) -> void:
	# Where a shelf could go hangs an old poster for now.
	for i in range(save.backbar.size(), 3):
		var hue := i * 0.11
		var p := Kit.picture(24, 32, func(x: int, y: int) -> Color:
			var o := Vector2(x - 11.5, y - 14.5)
			if y in range(3, 6) and x in range(2, 22) or y in range(24, 26) and x in range(2, 16) or y == 27 and x in range(2, 20) or o.length() < 6.0 and not (absf(o.x) < 3.0 and y in range(10, 21)):
				return Color.from_hsv(0.56 + hue, 0.5, 0.36)
			if absf(o.x) < 3.0 and y in range(10, 21):
				return Color.from_hsv(0.03 + hue, 0.7, 0.62)
			return Color.from_hsv(0.09 + hue, 0.3, 0.62))
		var m := HouseMaterial.plain(Color.WHITE)
		m.set_shader_parameter("albedo_texture", p)
		Kit.hang(self, Kit.card(Vector2(0.62, 0.82)), m, Vector3(0.012, 1.36, 1.6 + i * 1.12), PI / 2.0).name = "poster_%d" % i
	# The clock.
	var face := Node3D.new()
	face.name = "clock"
	face.position = Vector3(0.05, 2.28, 5.35)
	face.rotation.y = PI / 2.0
	add_child(face)
	var c := Kit.new()
	c.round_([[0.0, 0.21], [0.05, 0.21]], "#22332f", Vector3.ZERO, Vector3(PI / 2.0, 0, 0), 16)
	c.round_([[0.0, 0.18], [0.056, 0.18]], "#d9dccb", Vector3.ZERO, Vector3(PI / 2.0, 0, 0), 16)
	for i in 12:
		c.box(Vector3(0.016, 0.03, 0.006), "#22262a", Vector3(sin(i * PI / 6.0) * 0.145, cos(i * PI / 6.0) * 0.145 - 0.015, 0.06))
	face.add_child(c.done())
	for hand: Array in [["clock_hour", Vector3(0.028, 0.1, 0.004), "#15181a", 0.066], ["clock_minute", Vector3(0.02, 0.145, 0.004), "#e4572e", 0.071]]:
		var h := Kit.new()
		h.box(hand[1], hand[2], Vector3.ZERO)
		var n := h.done()
		n.name = hand[0]
		n.position.z = hand[3]
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		face.add_child(n)
	_hour = face.get_child(1)
	_minute = face.get_child(2)
	# The stockroom, behind a curtain of plastic strips.
	var z := d - 0.85
	k.box(Vector3(0.05, 2.08, 1.12), FRAME, Vector3(0, 0, z))
	k.box(Vector3(0.02, 2.0, 1.0), "#101c1a", Vector3(0.02, 0, z))
	for i in 7:
		var s := Kit.new()
		# Years of trolleys: none hangs quite straight, and one is short.
		var long := 1.92 if i != 4 else 1.66
		s.box(Vector3(0.012, long, 0.118), "#a9bdb2" if i % 2 else "#8ea79b", Vector3(0, -long, 0))
		var n := s.done()
		n.name = "curtain_%d" % i
		n.position = Vector3(0.045 + (i % 2) * 0.012, 1.96, z - 0.42 + i * 0.14)
		n.rotation.x = [0.016, -0.03, 0.022, 0.05, -0.012, -0.042, 0.02][i]
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(n)
		_strips.append(n)
		_hang.append(n.rotation)
	var board := Image.create_empty(34, 11, false, Image.FORMAT_RGBA8)
	board.fill(Color("#b8431f"))
	Dots.centre(board, "STOCK", 2, Color("#ffe9b8"))
	board.generate_mipmaps()
	var words := HouseMaterial.plain(Color.WHITE)
	words.set_shader_parameter("albedo_texture", ImageTexture.create_from_image(board))
	Kit.hang(self, Kit.card(Vector2(1.06, 0.343)), words, Vector3(0.032, 2.1, z), PI / 2.0)
	# Notices, and a fire extinguisher that has seen things.
	k.box(Vector3(0.03, 0.55, 0.8), "#a87a3c", Vector3(0.015, 1.42, 5.9))
	for i in 5:
		k.box(Vector3(0.012, 0.16, 0.13), ["#d9dcd2", "#d8bd45", "#d0aeb9", "#adc4cf", "#d9dcd2"][i], Vector3(0.036, 1.48 + (i % 2) * 0.24, 5.64 + i * 0.13))
	k.round_([[0.0, 0.07], [0.32, 0.07], [0.38, 0.03]], "#b52a1c", Vector3(0.1, 0.5, d - 1.62), Vector3.ZERO, 9)
	k.box(Vector3(0.06, 0.04, 0.03), "#1a1d1f", Vector3(0.1, 0.88, d - 1.62))
	k.box(Vector3(0.02, 0.24, 0.02), "#1a1d1f", Vector3(0.18, 0.62, d - 1.6))


## A green box over the stockroom door with a small figure making for it. The only light there is
## when the power goes.
func _emergency_light(z: float) -> void:
	var k := Kit.new()
	k.box(Vector3(0.07, 0.19, 0.42), "#8d978f", Vector3(0.035, 2.5, z))
	add_child(k.done())
	const RUNS := ["...##.......", "...##.....#.", "..####....##", ".#.##.######", "..###.....##", "..#.##....#.", ".##..#......"]
	var face := Kit.picture(12, 7, func(x: int, y: int) -> Color: return Color("#eafff2") if RUNS[y][x] == "#" else Color("#0f8a4c"))
	var m := HouseMaterial.plain(Color("#9db5a6"))
	m.set_shader_parameter("albedo_texture", face)
	m.set_shader_parameter("emission_texture", face)
	m.set_shader_parameter("emission", Color.WHITE)
	m.set_shader_parameter("emission_energy", 1.5)
	_way_out = Kit.hang(self, Kit.card(Vector2(0.36, 0.15)), m, Vector3(0.072, 2.52, z), PI / 2.0)
	_way_out.name = "WayOut"


func _road_side(w: int, d: int, save: Save, pal: Array) -> void:
	var k := Kit.new()
	k.box(Vector3(w + 0.2, 0.96, 0.3), "#22332f", Vector3(w / 2.0, 2.67, -0.2))
	k.box(Vector3(w + 0.6, 0.12, d + 0.7), "#1a2a27", Vector3(w / 2.0, 3.62, d / 2.0 - 0.1))
	k.box(Vector3(w + 0.3, 0.9, 0.2), "#1a2a27", Vector3(w / 2.0, 2.72, d))
	k.box(Vector3(0.2, 0.9, d), "#1a2a27", Vector3(w + 0.1, 2.72, d / 2.0))
	k.box(Vector3(0.2, 0.9, d), "#1a2a27", Vector3(-0.1, 2.72, d / 2.0))
	# Gas bottles in their cage.
	for i in 3:
		var x := w - 0.5 - i * 0.36
		k.round_([[0.0, 0.15], [0.03, 0.16], [0.46, 0.16], [0.56, 0.07]], "#b86c26" if i == 1 else "#2f6b9c", Vector3(x, 0.02, -0.5))
		k.round_([[0.0, 0.05], [0.09, 0.05]], "#a9b0ad", Vector3(x, 0.56, -0.5), Vector3.ZERO, 7)
	for y: float in [0.36, 0.72]:
		k.box(Vector3(1.2, 0.03, 0.03), "#8f9a98", Vector3(w - 0.86, y, -0.7))
	for i in 6:
		k.box(Vector3(0.02, 0.74, 0.02), "#8f9a98", Vector3(w - 0.28 - i * 0.232, 0, -0.7))
	front.add_child(k.done())
	# The walls the play view leaves out, seen from both sides.
	var wall := ShaderMaterial.new()
	wall.shader = HouseMaterial.TWO
	wall.set_shader_parameter("albedo", Color.WHITE)
	wall.set_shader_parameter("albedo_texture", _wallpaper(save.style.wall, pal))
	_wall(front, wall, Vector3(w, 0, d), Vector3(0, 0, d), 0.0, HIGH, false)
	_wall(front, wall, Vector3(w, 0, 0), Vector3(w, 0, d), 0.0, HIGH, false)
	# A bright ceiling, for the view in through the glass.
	var top := Kit.new()
	top.box(Vector3(w, 0.01, d), "#a7bcb0", Vector3(w / 2.0, HIGH + 0.02, d / 2.0))
	front.add_child(top.done(false))
	# Painted tiles under the windows.
	var tiles := Kit.picture(32, 32, func(x: int, y: int) -> Color:
		var o := Vector2(absf(x % 16 - 8.0), absf(y % 16 - 8.0))
		if x % 16 == 0 or y % 16 == 0:
			return Color("#8b9a91")
		if o.x + o.y < 3.0:
			return Color("#b08a25")
		if absf(o.x + o.y - 6.0) < 1.2 or o.x * o.y > 24.0:
			return Color("#1f5a6c")
		return Color("#b6b9ab"))
	var m := HouseMaterial.plain(Color.WHITE)
	m.set_shader_parameter("albedo_texture", tiles)
	for part: Array in [[-0.2, DOOR_X - 1.0], [DOOR_X + 1.0, w + 0.2]]:
		var long: float = part[1] - part[0]
		Kit.hang(front, Kit.card(Vector2(long, LOW), Rect2(0, 0, long * 2.4, 1.25)), m, Vector3((part[0] + part[1]) / 2.0, 0, -0.18), PI)
	Kit.hang(front, Kit.card(Vector2(w + 0.1, 0.86)), _sign(save), Vector3(w / 2.0, 2.72, -0.36), PI).name = "sign"


## The name of the shop on a lit sign, drawn once by the engine's own lettering.
func _sign(save: Save) -> ShaderMaterial:
	const SIZE := Vector2i(256, 40)
	var v := SubViewport.new()
	v.size = SIZE
	v.disable_3d = true
	v.render_target_update_mode = SubViewport.UPDATE_ONCE
	var colour := Color(save.style.sign_color)
	for r: Array in [[Rect2(0, 0, SIZE.x, SIZE.y), colour], [Rect2(0, 4, SIZE.x, SIZE.y - 8), Color("#fff1d2")]]:
		var c := ColorRect.new()
		c.position = r[0].position
		c.size = r[0].size
		c.color = r[1]
		v.add_child(c)
	var font: Font = preload("res://assets/fonts/Galmuri11-Bold.ttf")
	var words := Label.new()
	words.text = save.style.sign
	var big := 22 if font.get_string_size(save.style.sign, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x < SIZE.x - 12 else 11
	words.add_theme_font_override("font", font)
	words.add_theme_font_size_override("font_size", big)
	words.add_theme_color_override("font_color", colour)
	words.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	words.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	words.size = Vector2(SIZE)
	v.add_child(words)
	front.add_child(v)
	var m := HouseMaterial.plain(Color(0.5, 0.5, 0.5))
	m.set_shader_parameter("albedo_texture", v.get_texture())
	m.set_shader_parameter("emission_texture", v.get_texture())
	m.set_shader_parameter("emission", Color.WHITE)
	m.set_shader_parameter("emission_energy", 0.62)
	return m


static func _pane() -> ShaderMaterial:
	var streaks := Kit.picture(32, 32, func(x: int, y: int) -> Color:
		var k := (x + y) % 32
		return Color(0.82, 1.0, 0.94, 0.1 if k < 7 else 0.075 if k in [11, 12] else 0.035))
	var m := ShaderMaterial.new()
	m.shader = HouseMaterial.GLASS_TWO
	m.render_priority = 1
	m.set_shader_parameter("albedo", Color.WHITE)
	m.set_shader_parameter("albedo_texture", streaks)
	m.set_shader_parameter("shine", 0.9)
	return m


## A piece of wall from one corner to another, two tiles of room to one width of the pattern.
func _wall(on: Node, m: Material, from: Vector3, to: Vector3, y0: float, y1: float, keep := true) -> void:
	var long := from.distance_to(to)
	var n := Kit.hang(on, Kit.card(Vector2(long, y1 - y0), Rect2(0, 1.0 - y1 / HIGH, long * 0.5, (y1 - y0) / HIGH)), m, (from + to) / 2.0 + Vector3.UP * y0, atan2(-(to.z - from.z), to.x - from.x))
	if keep:
		_still.append(n)


static var _papers := {}

## Tiles below and paint above, 32 dots to a tile of room, 86 high.
static func _wallpaper(kind: String, pal: Array) -> Texture2D:
	var key := kind + ",".join(pal)
	if _papers.has(key):
		return _papers[key]
	const H := 86
	var paint := Color(pal[0])
	var tile := Color(pal[1])
	var trim := Color(pal[2])
	_papers[key] = Kit.picture(64, H, func(x: int, top: int) -> Color:
		var y := H - 1 - top
		var r := Kit.chance(x, y, 11)
		if y < 4:
			return Kit.tone(trim, 0.12 if y == 3 else 0.0)
		if y < 44:
			if kind == "panel":
				return Kit.tone(tile, -0.22 if x % 8 == 0 else (0.1 if x % 8 == 1 else 0.0) + (r - 0.5) * 0.05)
			if kind == "metro":
				var row := y / 5
				var off := x + (row % 2) * 6
				if y % 5 == 4 or off % 12 == 0:
					return Kit.tone(tile, -0.3)
				return Kit.tone(tile, (Kit.chance(off / 12, row, 4) - 0.5) * 0.14 + (0.16 if y % 5 == 3 else 0.0))
			var lx := x % 8
			var ly := y % 8
			if lx == 0 or ly == 0:
				return Kit.tone(tile, -0.3)
			var one := Kit.chance(x / 8, y / 8, 2) - 0.5
			if kind == "azulejo":
				var c := absi(lx - 4) + absi(ly - 4)
				return Kit.tone(tile, 0.55 if c < 2 or c == 4 else one * 0.14)
			return Kit.tone(tile, one * 0.16 + (0.2 if ly == 7 else 0.0))
		if y < 47:
			return Kit.tone(trim, 0.15 if y == 46 else 0.0)
		if y > H - 4:
			return Kit.tone(trim, -0.1)
		return Kit.tone(paint, (r - 0.5) * 0.03 - (0.05 if y > H - 12 else 0.0)))
	return _papers[key]
