extends Node3D
# Blood: what runs on the floor, what flies, and what sticks to the counter and the goods.
#
#   blood.pool(at, 0.9, 3.0)                  spreads to that radius in so many seconds
#   blood.splat(at, way, size)                one drop that has landed, drawn out the way it went
#   blood.spray(at, way, 30, 1.6)             many of them at once, in a fan
#   blood.drag(a, b, 0.3, 1.0)                something wet pulled from here to there
#   blood.spurt(at3, way3, 24, 3.0)           through the air: each drop lands where it lands
#   blood.drip(node or place, 0.2)            a drop every so often, until it is told to stop
#   blood.gone(at, r, secs)                   drains away again, from the outside in
#
# The floor is a map with a time for every dot (blood.gdshader). In the air and on things it is
# small cubes, as everything that flies in this game.

const SHADER := preload("res://view/kills/blood.gdshader")
const DOTS := 32           ## to a tile
const SPAN := 12.75        ## the longest a scene can be: what fits in a byte
const MOST := 640
const RED := ["#7a0c0c", "#5c0709", "#8f1613", "#480508"]
const FALL := 9.0

var clock := 0.0
var wet := 0               ## dots laid so far, for whoever wants to know

var _w := 9
var _d := 8
var _bytes := PackedByteArray()
var _wide := 0
var _high := 0
var _pic: ImageTexture
var _sheet := MeshInstance3D.new()
var _mat := ShaderMaterial.new()
var _new := false
var _rng := RandomNumberGenerator.new()
var _mm := MultiMesh.new()
var _drops := MultiMeshInstance3D.new()
## In the air: [place, speed, size]. On something: [place, normal, size, how fast it runs down, how far it may].
var _air: Array = []
var _stuck: Array = []
var _drips: Array = []
var _boxes: Array[AABB] = []


func _init(w: int, d: int, boxes: Array[AABB]) -> void:
	name = "Blood"
	_w = w
	_d = d
	_boxes = boxes
	_rng.seed = 5
	_wide = w * DOTS
	_high = d * DOTS
	_bytes.resize(_wide * _high * 3)
	_bytes.fill(0)
	_pic = ImageTexture.create_from_image(Image.create_from_data(_wide, _high, false, Image.FORMAT_RGB8, _bytes))
	_mat.shader = SHADER
	_mat.render_priority = 1
	_mat.set_shader_parameter("map", _pic)
	var q := QuadMesh.new()
	q.orientation = PlaneMesh.FACE_Y
	q.size = Vector2(w, d)
	_sheet.mesh = q
	_sheet.material_override = _mat
	_sheet.position = Vector3(w / 2.0, 0.011, d / 2.0)
	_sheet.layers = Stage.ABOVE
	_sheet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_sheet)
	_mm.transform_format = MultiMesh.TRANSFORM_3D
	_mm.use_colors = true
	_mm.mesh = BoxMesh.new()
	_mm.instance_count = MOST
	_mm.visible_instance_count = 0
	_drops.multimesh = _mm
	var paint := HouseMaterial.plain(Color.WHITE)
	paint.set_shader_parameter("vertex_colour", true)
	paint.set_shader_parameter("shine", 0.9)
	_drops.material_override = paint
	_drops.layers = Stage.ABOVE
	_drops.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_drops.custom_aabb = AABB(Vector3(-4, -1, -4), Vector3(w + 8, 6, d + 8))
	add_child(_drops)


# ------------------------------------------------------------------ the floor

func _dot(x: int, z: int, when: float, much: float) -> void:
	if x < 0 or z < 0 or x >= _wide or z >= _high:
		return
	var i := (z * _wide + x) * 3
	var t := clampi(int(when / SPAN * 255.0), 0, 255)
	var g := clampi(int(much * 255.0), 0, 255)
	if _bytes[i + 1] == 0 or _bytes[i + 2] < 255 and _bytes[i + 2] < t:
		_bytes[i] = t
		_bytes[i + 1] = g
		_bytes[i + 2] = 255
		wet += 1
	else:
		_bytes[i] = mini(_bytes[i], t) if _bytes[i + 1] > 70 or g < 70 else t
		_bytes[i + 1] = maxi(_bytes[i + 1], g)
	_new = true


static func _bumps(a: float, k: float) -> float:
	return sin(a * 3.0 + k) * 0.5 + sin(a * 5.0 + k * 2.3) * 0.3 + sin(a * 8.0 + k * 5.1) * 0.2


## Runs out from here. `much` 1 is deep, 0.3 hardly covers the floor.
func pool(at: Vector2, r: float, secs: float, much := 1.0, after := 0.0, squash := Vector2.ONE) -> void:
	var c := at * DOTS
	var k := _rng.randf() * 9.0
	var big := r * DOTS * 1.3
	for z in range(int(c.y - big * squash.y), int(c.y + big * squash.y) + 1):
		for x in range(int(c.x - big * squash.x), int(c.x + big * squash.x) + 1):
			var q := Vector2((x + 0.5 - c.x) / squash.x, (z + 0.5 - c.y) / squash.y)
			var l := q.length() / DOTS
			var rim := r * (1.0 + 0.2 * _bumps(q.angle(), k))
			if l > rim:
				continue
			var s := l / rim
			_dot(x, z, clock + after + secs * s * s, much * (1.0 - 0.45 * smoothstep(0.55, 1.0, s)))


## One drop that lands here. `way`: where it was going, its length how fast.
func splat(at: Vector2, way := Vector2(), size := 0.05, when := -1.0) -> void:
	var t := clock if when < 0.0 else when
	var long := minf(way.length() * 0.16, 2.6)
	var dir := way.normalized() if long > 0.0 else Vector2(1, 0)
	var r := maxf(0.6, size * DOTS)
	var c := at * DOTS
	var n := ceili(r * (1.0 + long)) + 1
	for z in range(-n, n + 1):
		for x in range(-n, n + 1):
			var q := Vector2(floorf(c.x) + x + 0.5 - c.x, floorf(c.y) + z + 0.5 - c.y)
			var u := q.dot(dir)
			var v := absf(q.dot(Vector2(-dir.y, dir.x)))
			# A drop with a tail in front.
			var wide := r if u < 0.0 else r * (1.0 - u / (r * (1.0 + long)))
			var e := Vector2(u if u < 0.0 else u / (1.0 + long), v * r / maxf(wide, 0.2)).length()
			if e < r and wide > 0.0:
				_dot(int(c.x + x), int(c.y + z), t, 0.5 if r < 1.5 else 0.9 - 0.4 * e / r)
	if size > 0.05 and _rng.randf() < 0.6:
		splat(at + dir.rotated(_rng.randf_range(-0.7, 0.7)) * size * (2.0 + long + _rng.randf()), Vector2(), size * 0.3, t)


## All at once, in a fan. `open`: half its angle.
func spray(at: Vector2, way: Vector2, n: int, far: float, open := 0.7, size := 0.045) -> void:
	for i in n:
		var d := way.normalized().rotated(_rng.randfn(0.0, open * 0.6))
		var f := far * pow(_rng.randf(), 0.7)
		splat(at + d * f, d * f * 3.0, size * _rng.randf_range(0.3, 1.5), clock + f * 0.08)


## Something wet is pulled over the floor: streaks, thinner and thinner.
func drag(a: Vector2, b: Vector2, wide: float, secs: float, much := 0.75, after := 0.0) -> void:
	var l := a.distance_to(b)
	if l < 0.02:
		return
	var dir := (b - a) / l
	var side := Vector2(-dir.y, dir.x)
	var k := _rng.randf() * 99.0
	var steps := ceili(l * DOTS * 1.5)
	var across := ceili(wide * DOTS * 1.5)
	for i in steps + 1:
		var u := float(i) / steps
		for j in across + 1:
			var v := float(j) / across * 2.0 - 1.0
			# Each hair of the brush runs dry somewhere else.
			var hair := 0.5 + 0.5 * sin(v * 9.0 + k) * sin(v * 23.0 + k * 1.7)
			var left := 1.0 - u * (0.25 + 0.75 * hair) - absf(v) * 0.25
			left *= 0.75 + 0.25 * sin(u * l * 11.0 + v * 6.0 + k)
			if left < 0.2:
				continue
			var p := (a + dir * l * u + side * (v * wide * 0.5 + sin(u * 5.0 + k) * 0.03)) * DOTS
			_dot(int(p.x), int(p.y), clock + after + secs * u, much * left)


## It goes again: from its edge inwards, in so many seconds.
func gone(at: Vector2, r: float, secs: float, after := 0.0) -> void:
	var c := at * DOTS
	var n := ceili(r * DOTS)
	for z in range(maxi(0, int(c.y) - n), mini(_high, int(c.y) + n + 1)):
		for x in range(maxi(0, int(c.x) - n), mini(_wide, int(c.x) + n + 1)):
			var l := Vector2(x + 0.5 - c.x, z + 0.5 - c.y).length() / n
			if l <= 1.0:
				_bytes[(z * _wide + x) * 3 + 2] = clampi(int((clock + after + secs * (1.0 - l * l)) / SPAN * 255.0), 0, 254)
	_new = true


# ------------------------------------------------------------------ in the air

## Out of here, this way. Whatever it hits it stays on.
func spurt(at: Vector3, way: Vector3, n: int, speed: float, open := 0.5, size := 0.027) -> void:
	for i in n:
		if _air.size() + _stuck.size() >= MOST:
			_stuck.pop_front()
		var d := (way.normalized() + Vector3(_rng.randfn(), _rng.randfn(), _rng.randfn()) * open * 0.55).normalized()
		_air.append([at + d * 0.04, d * speed * _rng.randf_range(0.35, 1.15), size * _rng.randf_range(0.45, 1.25), RED[_rng.randi() % RED.size()]])


## A drop now and then from this place, or from a node wherever that is. Returns what stop() wants.
func drip(from: Variant, every := 0.2, size := 0.03) -> Array:
	var d := [from, every, 0.0, size]
	_drips.append(d)
	return d


func stop(d: Array) -> void:
	_drips.erase(d)


func tick(dt: float) -> void:
	clock += dt
	_mat.set_shader_parameter("now", clock)
	for d: Array in _drips.duplicate():
		d[2] -= dt
		if d[2] > 0.0:
			continue
		d[2] = d[1] * _rng.randf_range(0.5, 1.5)
		if d[0] is Object and not is_instance_valid(d[0]):
			_drips.erase(d)
			continue
		var p: Vector3 = d[0].global_position if d[0] is Node3D else d[0].call() if d[0] is Callable else d[0]
		_air.append([p, Vector3(_rng.randf_range(-0.1, 0.1), -0.2, _rng.randf_range(-0.1, 0.1)), d[3], RED[0]])
	_fly(dt)
	if _new:
		_new = false
		_pic.update(Image.create_from_data(_wide, _high, false, Image.FORMAT_RGB8, _bytes))


func _fly(dt: float) -> void:
	var keep := []
	for d: Array in _air:
		d[1].y -= FALL * dt
		var was: Vector3 = d[0]
		var p: Vector3 = was + d[1] * dt
		d[0] = p
		if p.y <= 0.0:
			var k := was.y / maxf(0.001, was.y - p.y)
			var at := was.lerp(p, k)
			if at.x > 0.0 and at.z > 0.0 and at.x < _w and at.z < _d:
				splat(Vector2(at.x, at.z), Vector2(d[1].x, d[1].z), d[2] * 1.3)
			continue
		if p.x < 0.03 and p.z > 0.0 and was.x >= 0.03:
			_stuck.append([Vector3(0.035, p.y, p.z), Vector3.RIGHT, d[2] * 1.3, _rng.randf_range(0.0, 0.25), _rng.randf_range(0.05, 0.5), d[3], p.y])
			continue
		var hit := false
		for b in _boxes:
			if b.has_point(p) and not b.has_point(was):
				hit = true
				var n := Vector3.UP
				if was.y < b.end.y:
					n = Vector3(signf(was.x - b.get_center().x), 0, 0) if was.x < b.position.x or was.x > b.end.x else Vector3(0, 0, signf(was.z - b.get_center().z))
				var on := p
				if n.y > 0.5:
					on.y = b.end.y + 0.004
				elif n.x != 0.0:
					on.x = b.end.x + 0.006 if n.x > 0.0 else b.position.x - 0.006
				else:
					on.z = b.end.z + 0.006 if n.z > 0.0 else b.position.z - 0.006
				_stuck.append([on, n, d[2] * (1.7 if n.y > 0.5 else 1.3), 0.0 if n.y > 0.5 else _rng.randf_range(0.0, 0.22), _rng.randf_range(0.04, 0.4), d[3], on.y])
				break
		if not hit and p.y < 6.0:
			keep.append(d)
	_air = keep
	# The picture of them.
	var i := 0
	for d: Array in _air:
		if i >= MOST:
			break
		var v: Vector3 = d[1]
		var s: float = d[2]
		var b := Basis.looking_at(v.normalized(), Vector3.UP if absf(v.normalized().y) < 0.95 else Vector3.RIGHT)
		_mm.set_instance_transform(i, Transform3D(b * Basis.from_scale(Vector3(s, s, s * (1.0 + minf(1.6, v.length() * 0.3)))), d[0]))
		_mm.set_instance_color(i, Color(d[3]).srgb_to_linear())
		i += 1
	for d: Array in _stuck:
		if i >= MOST:
			break
		var n: Vector3 = d[1]
		var ran: float = d[6] - d[0].y
		if d[3] > 0.0 and ran < d[4] and d[0].y > 0.03:
			d[0].y -= d[3] * dt * (1.0 - ran / d[4] * 0.8)
			ran = d[6] - d[0].y
		var s: float = d[2]
		var size := Vector3(s, 0.008, s) if n.y > 0.5 else Vector3(0.01 if n.x != 0.0 else s, s + ran, 0.01 if n.z != 0.0 else s)
		if ran > 0.03:
			# The run is thinner than the drop it came from.
			size.x = minf(size.x, 0.022) if n.x == 0.0 else size.x
			size.z = minf(size.z, 0.022) if n.z == 0.0 else size.z
		_mm.set_instance_transform(i, Transform3D(Basis.from_scale(size), d[0] + Vector3(0, ran * 0.5, 0)))
		_mm.set_instance_color(i, Color(d[5]).srgb_to_linear())
		i += 1
	_mm.visible_instance_count = i
