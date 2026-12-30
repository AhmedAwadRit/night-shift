extends MeshInstance3D
# A coat that has come off by itself: it opens, turns over once in the air, comes down beside its
# owner and lies there in a heap until it is wanted again. Eight drawings of one piece of cloth,
# shown one after another at the pace the bodies are.

const ACROSS := 8
const DOWN := 9
const DRAWINGS := 9
## How long it is in the air, and how far from its owner it lands.
const AIR := 0.72
const FAR := 0.78

static var _sheets := {}

var _k := 1.0
var _way := 1.0
var _from := Vector3()
var _to := Vector3()
var _turn := 0.0
var _shown := -1
var _set: Array


func _init(cloth: String, lining: String) -> void:
	name = "Cloth"
	var key := cloth + lining
	if not _sheets.has(key):
		_sheets[key] = _draw_all(Color(cloth), Color(lining))
	_set = _sheets[key]
	layers = Stage.ABOVE
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	visible = false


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
		mesh = _set[i]
	var along := smoothstep(0.0, 1.0, _k)
	position = _from.lerp(_to, along) + Vector3(0, 0.55 * sin(_k * PI) * (1.0 - _k * 0.4), 0)
	rotation.y = _turn + _k * 1.9
	return _k < 1.0


static func _draw_all(cloth: Color, lining: Color) -> Array:
	var out := []
	for i in DRAWINGS:
		out.append(_sheet(float(i) / (DRAWINGS - 1), cloth, lining))
	return out


## The coat at one moment: 0 still round its owner, open in front, 1 a heap on the floor.
static func _sheet(k: float, cloth: Color, lining: Color) -> ArrayMesh:
	var p: Array[Vector3] = []
	for y in DOWN:
		var v := float(y) / (DOWN - 1)              # 0 collar, 1 hem
		for x in ACROSS:
			var u := float(x) / (ACROSS - 1) * 2.0 - 1.0       # -1 and 1 the two fronts
			# Worn: most of the way round, wider at the shoulders and at the hem.
			var a := u * 2.35
			var r := 0.23 - 0.05 * absf(v - 0.55) + 0.11 * v
			var worn := Vector3(-sin(a) * (r + 0.06), 1.28 - v * 0.92, -cos(a) * r)
			# In the air: flung wide, the hem trailing.
			var air := Vector3(u * (0.62 - 0.12 * v), 1.0 - v * 0.5 + 0.16 * sin(u * 3.0 + v * 4.0), -0.12 + v * 0.42 + 0.1 * cos(u * 5.0))
			# On the floor: crumpled, ridges running every way, the collar on top.
			var q := Vector2(u * 0.36, (v - 0.45) * 0.62)
			var ridge := 0.055 + 0.045 * sin(u * 7.0 + v * 3.0) + 0.04 * sin(v * 11.0 - u * 4.0)
			var heap := Vector3(q.x + 0.05 * sin(v * 9.0), maxf(0.012, ridge + 0.14 * exp(-q.length_squared() * 14.0)), q.y + 0.04 * cos(u * 8.0))
			var one := smoothstep(0.0, 0.38, k)
			var two := smoothstep(0.45, 1.0, k)
			p.append(worn.lerp(air, one).lerp(heap, two))
	var out := ArrayMesh.new()
	for face in 2:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for y in DOWN - 1:
			for x in ACROSS - 1:
				var a := p[y * ACROSS + x]
				var b := p[y * ACROSS + x + 1]
				var c := p[(y + 1) * ACROSS + x + 1]
				var d := p[(y + 1) * ACROSS + x]
				for t: Array in ([[a, b, c], [a, c, d]] if face == 0 else [[a, c, b], [a, d, c]]):
					var n := ((t[2] - t[0]) as Vector3).cross(t[1] - t[0]).normalized()
					st.set_normal(n)
					for q: Vector3 in t:
						st.add_vertex(q)
		st.set_material(HouseMaterial.plain(cloth if face == 0 else lining))
		st.commit(out)
	return out
