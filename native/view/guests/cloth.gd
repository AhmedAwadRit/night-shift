extends MeshInstance3D
# A coat that has come off by itself: it opens, turns over once in the air, comes down beside its
# owner and lies there in a heap, sleeves anyhow, until it is wanted again. Nine drawings of one
# coat, shown one after another at the pace the bodies are, the same for everybody: only the cloth
# and the collar are their own.

const ACROSS := 13
const DOWN := 15
const DRAWINGS := 9
## How long it is in the air, and how far from its owner it lands.
const AIR := 0.72
const FAR := 0.8

static var _shapes: Array[ArrayMesh] = []
static var _paints := {}

var _k := 1.0
var _way := 1.0
var _from := Vector3()
var _to := Vector3()
var _turn := 0.0
var _shown := -1


func _init(cloth: String, collar: String) -> void:
	name = "Cloth"
	prepare()
	mesh = _shapes[-1]
	for i in 2:
		set_surface_override_material(i, _paint([cloth, collar][i]))
	layers = Stage.ABOVE
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	visible = false


## Draw it now, so that nobody has to wait for it when the moment comes.
static func prepare() -> void:
	if _shapes.is_empty():
		for i in DRAWINGS:
			_shapes.append(_coat(float(i) / (DRAWINGS - 1)))


static func _paint(colour: String) -> ShaderMaterial:
	if not _paints.has(colour):
		_paints[colour] = HouseMaterial.plain(Color(colour))
		_paints[colour].set_shader_parameter("vertex_colour", true)
	return _paints[colour]


## Off, from round somebody standing here and facing this way.
func throw(at: Vector3, heading: float, side: float) -> void:
	_from = at
	_turn = heading
	_to = at + Vector3(sin(heading + side), 0, cos(heading + side)) * FAR
	_k = 0.0
	_way = 1.0
	visible = true
	tick(0.0)


## And back on. They may have walked on meanwhile.
func fetch(at: Vector3, heading: float) -> void:
	_from = at
	_turn = heading
	_way = -1.45
	_k = 1.0


## True while it is in the air.
func tick(dt: float) -> bool:
	if not visible:
		return false
	_k = clampf(_k + dt / AIR * _way, 0.0, 1.0)
	if _way < 0.0 and _k <= 0.0:
		visible = false
		return false
	var i := roundi(_k * (DRAWINGS - 1))
	if i != _shown:
		_shown = i
		mesh = _shapes[i]
	position = _from.lerp(_to, smoothstep(0.0, 1.0, _k)) + Vector3(0, 0.55 * sin(_k * PI) * (1.0 - _k * 0.4), 0)
	rotation.y = _turn + _k * 1.9
	return _k < 1.0


# ------------------------------------------------------------------ drawing it

## Worn, flung open, and in a heap: how much of each at this moment.
static func _between(k: float, worn: Vector3, air: Vector3, heap: Vector3) -> Vector3:
	return worn.lerp(air, smoothstep(0.0, 0.38, k)).lerp(heap, smoothstep(0.45, 1.0, k))


## Where a place of the back and the two fronts is. `u` -1 to 1 from one front edge round to the
## other, `v` 0 the collar, 1 the hem.
static func _place(u: float, v: float, k: float) -> Vector3:
	var a := u * 2.5
	var r := 0.22 - 0.05 * sin(v * PI) + 0.12 * v
	var worn := Vector3(-sin(a) * (r + 0.05), 1.3 - v * 0.95, -cos(a) * r)
	var air := Vector3(u * (0.52 + 0.14 * v), 1.05 - v * 0.62 + 0.09 * sin(u * 5.0 + v * 4.0), -0.16 + v * 0.46 + 0.12 * cos(u * 6.5 + v * 2.0))
	# Folds run from the middle of the back to the hem, deep and then flat, never the same twice.
	var q := Vector2(u * (0.24 + 0.2 * v), (v - 0.4) * 0.66)
	var fold := absf(sin(u * 6.2 + v * 1.7 + sin(v * 5.0))) * 0.09 * (1.0 - 0.5 * absf(u)) + absf(sin(v * 8.0 - u * 2.6)) * 0.06
	var heap := Vector3(q.x + 0.07 * sin(v * 6.0 + u), 0.014 + fold * (1.0 - 0.55 * v) + 0.13 * exp(-(q - Vector2(0.02, -0.12)).length_squared() * 22.0), q.y + 0.06 * sin(u * 5.0))
	return _between(k, worn, air, heap)


static func _coat(k: float) -> ArrayMesh:
	var cloth := SurfaceTool.new()
	var collar := SurfaceTool.new()
	for st in [cloth, collar]:
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var p: Array[Vector3] = []
	var low := INF
	var high := -INF
	for y in DOWN:
		for x in ACROSS:
			p.append(_place(float(x) / (ACROSS - 1) * 2.0 - 1.0, float(y) / (DOWN - 1), k))
			low = minf(low, p[-1].y)
			high = maxf(high, p[-1].y)
	# Both sides of the cloth, darker in the folds and darker still inside.
	for side in 2:
		for y in DOWN - 1:
			for x in ACROSS - 1:
				var c := [y * ACROSS + x, y * ACROSS + x + 1, (y + 1) * ACROSS + x + 1, (y + 1) * ACROSS + x]
				for i: int in ([0, 1, 2, 0, 2, 3] if side == 0 else [0, 2, 1, 0, 3, 2]):
					var at := p[c[i]]
					var deep := clampf((at.y - low) / maxf(0.1, high - low), 0.0, 1.0) if k > 0.7 else 0.75 + 0.25 * sin(at.x * 21.0)
					cloth.set_color(Color.WHITE * ((0.5 + 0.62 * deep) * (1.0 if side == 0 else 0.42)))
					cloth.set_smooth_group(side)
					cloth.add_vertex(at)
	# Sleeves: by the sides, flung out, and then each its own way.
	for s: float in [-1.0, 1.0]:
		var middle := PackedVector3Array()
		for i in 6:
			var t := i / 5.0
			var worn := Vector3(s * (0.24 + 0.1 * t), 1.2 - 0.55 * t, 0.02 + 0.04 * t)
			var air := Vector3(s * (0.34 + 0.5 * t), 1.1 + 0.3 * sin(t * 2.4 + s) * t, -0.08 + 0.12 * t)
			var heap := Vector3(s * (0.16 + 0.42 * t), 0.075 - 0.035 * t, -0.16 + (0.44 * t * t if s > 0.0 else -0.1 * sin(t * PI) + 0.1 * t))
			middle.append(_between(k, worn, air, heap))
		_tube(cloth, middle, 0.078, 0.062, 0.55 if k > 0.7 else 1.0)
	# The collar, thick and of something else.
	var edge := PackedVector3Array()
	for i in 9:
		edge.append(_place(lerpf(-0.86, 0.86, i / 8.0), 0.0, k) + Vector3(0, 0.02, 0))
	_tube(collar, edge, 0.05, 0.05, 1.0)
	var out := ArrayMesh.new()
	for st in [cloth, collar]:
		st.index()
		st.generate_normals()
		st.commit(out)
	return out


## Round a line of points, flattened by its own weight.
static func _tube(st: SurfaceTool, at: PackedVector3Array, r0: float, r1: float, flat: float) -> void:
	const N := 6
	var rings: Array[PackedVector3Array] = []
	for i in at.size():
		var way := (at[mini(i + 1, at.size() - 1)] - at[maxi(i - 1, 0)]).normalized()
		var side := way.cross(Vector3.UP if absf(way.y) < 0.9 else Vector3.BACK).normalized()
		var up := side.cross(way)
		var r := lerpf(r0, r1, float(i) / (at.size() - 1))
		var ring := PackedVector3Array()
		for j in N:
			var a := TAU * j / N
			ring.append(at[i] + side * cos(a) * r + up * sin(a) * r * flat)
		rings.append(ring)
	st.set_smooth_group(7)
	for i in rings.size() - 1:
		for j in N:
			var l := (j + 1) % N
			for q: Array in [[i, j], [i + 1, j], [i + 1, l], [i, j], [i + 1, l], [i, l]]:
				st.set_color(Color.WHITE * (0.68 + 0.4 * maxf(0.0, sin(TAU * q[1] / N))))
				st.add_vertex(rings[q[0]][q[1]])
