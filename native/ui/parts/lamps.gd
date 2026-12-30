class_name UiLamps
extends Control
## A panel of lamps behind dark glass. Write on it, then turn(): only the columns that are different change over, a few
## at a time, the way a bus sign does.

const BRIGHT := Color("#ffb84a")
const GLOW := preload("res://ui/parts/lamps.gdshader")

var cols: int
var rows: int
## How large one lamp is, in interface pixels. Always a whole number of real ones.
var pitch := 4.0 / 3.0
## The same before rounding. 2 for a sign that is read from across the road.
var grain := 4.0 / 3.0

var _want := PackedByteArray()
var _shown := PackedByteArray()
var _tex: ImageTexture
var _late: PackedInt32Array = []
var _each := 1
var _left := 0.0
var _look := ShaderMaterial.new()


func _init(c := 120, r := 20, unlit := Color("#20180c")) -> void:
	cols = c
	rows = r
	_want.resize(c * r * 4)
	_shown.resize(c * r * 4)
	_tex = ImageTexture.create_from_image(Image.create_from_data(c, r, false, Image.FORMAT_RGBA8, _shown))
	_look.shader = GLOW
	_look.set_shader_parameter("grid", Vector2(c, r))
	_look.set_shader_parameter("unlit", unlit)
	material = _look
	mouse_filter = MOUSE_FILTER_IGNORE


func _ready() -> void:
	fit()


## Work out the lamp size again. Call it when the interface is scaled anew.
func fit() -> void:
	var f := 3.0
	if is_inside_tree():
		f = maxf(0.5, get_global_transform_with_canvas().get_scale().x)
	var px := maxf(2.0, roundf(f * grain)) if f >= 1.5 else f * grain
	pitch = px / f
	_look.set_shader_parameter("px", px)
	custom_minimum_size = Vector2(cols, rows) * pitch
	size = custom_minimum_size


func _draw() -> void:
	draw_texture_rect(_tex, Rect2(Vector2.ZERO, size), false)


func clear() -> void:
	_want.fill(0)


func put(x: int, y: int, c: Color) -> void:
	if x < 0 or y < 0 or x >= cols or y >= rows:
		return
	var i := (y * cols + x) * 4
	_want[i] = c.r8
	_want[i + 1] = c.g8
	_want[i + 2] = c.b8
	_want[i + 3] = c.a8


static func wide(s: String) -> int:
	var n := 0
	for ch in s.to_upper():
		n += (Ui.At.LAMPS.get(ch, Ui.At.LAMPS["?"]) as Array).size() + 1
	return maxi(0, n - 1)


## Five by seven letters. Returns where the next one would go.
func write(s: String, x: int, y: int, c := BRIGHT) -> int:
	for ch in s.to_upper():
		var g: Array = Ui.At.LAMPS.get(ch, Ui.At.LAMPS["?"])
		for i in g.size():
			for j in 7:
				if g[i] >> j & 1:
					put(x + i, y + j, c)
		x += g.size() + 1
	return x


static func big_wide(s: String) -> int:
	var n := 0
	for ch in s:
		n += int(Ui.At.BIG[ch][0]) + 1 if Ui.At.BIG.has(ch) else 0
	return maxi(0, n - 1)


## Figures thirteen lamps high.
func write_big(s: String, x: int, y: int, c := BRIGHT) -> int:
	for ch in s:
		if not Ui.At.BIG.has(ch):
			continue
		var g: Array = Ui.At.BIG[ch]
		var w: int = g[0]
		for j in 13:
			for i in w:
				if g[j + 1] >> (w - 1 - i) & 1:
					put(x + i, y + j, c)
		x += w + 1
	return x


## Seven lamps square: who is on the next bus.
func who(species: String, x: int, y: int) -> void:
	var f: Array = Ui.At.FACES[species]
	for j in 7:
		for i in 7:
			if f[j + 1][i] == "#":
				put(x + i, y + j, Color(f[0]))


func bar(x: int, y: int, w: int, h: int, c := BRIGHT) -> void:
	for j in h:
		for i in w:
			put(x + i, y + j, c)


## Everything written since clear() swaps places with everything unlit, inside this box.
func invert(x: int, y: int, w: int, h: int, c: Color) -> void:
	for j in range(y, mini(y + h, rows)):
		for i in range(x, mini(x + w, cols)):
			put(i, j, Color(0, 0, 0, 0) if _want[(j * cols + i) * 4 + 3] else c)


## Show what has been written, at once or column by column.
func turn(now := false) -> void:
	_late.clear()
	for x in cols:
		for y in rows:
			var i := (y * cols + x) * 4
			if _want.decode_u32(i) != _shown.decode_u32(i):
				_late.append(x)
				break
	if now or not Ui.motion:
		_each = cols
	else:
		_each = maxi(1, ceili(_late.size() / 9.0))
	_left = 0.0
	if now or not Ui.motion or not is_inside_tree():
		_step()


func _step() -> void:
	if not _late:
		return
	for k in mini(_each, _late.size()):
		var x := _late[k]
		for y in rows:
			var i := (y * cols + x) * 4
			_shown.encode_u32(i, _want.decode_u32(i))
	_late = _late.slice(_each)
	_tex.update(Image.create_from_data(cols, rows, false, Image.FORMAT_RGBA8, _shown))


func _process(dt: float) -> void:
	_look.set_shader_parameter("waver", 1.0 if Ui.flicker and Ui.motion else 0.0)
	if _late:
		_left -= dt
		if _left <= 0.0:
			_left = 1.0 / 60.0
			_step()
