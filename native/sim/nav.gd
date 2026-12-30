class_name Nav
extends RefCounted
## Finding a way round the shelves.
##
## A point is a PackedFloat64Array of [x, z]: Vector2 holds 32 bits a side, which is not enough
## to play the same night twice.


class Grid:
	var w: int
	var d: int
	## 0 open, 1 blocked, 2 staff only.
	var cells := PackedByteArray()

	func _init(w_: int, d_: int) -> void:
		w = w_
		d = d_
		cells.resize(w * d)

	func put(x: int, z: int, v: int) -> void:
		if x >= 0 and z >= 0 and x < w and z < d:
			cells[z * w + x] = v


## Straight-line distance between tiles up to 16 apart, by how far across and down.
static var _far := PackedFloat64Array()

var g: Grid
## Where customers may walk, and where staff may, with a closed border all round so that
## looking at a neighbour never needs a check for the edge.
var _anyone := PackedByteArray()
var _staff := PackedByteArray()
## Where nobody may, not counting outside the shop.
var _walls := PackedByteArray()
var _wide: int
## The eight ways to step, in reading order.
var _steps: PackedInt32Array
## Routes already worked out, by where from and where to. Nothing on the floor moves at night.
var _known: Dictionary[int, PackedInt32Array] = {}


static func _static_init() -> void:
	for dz in 16:
		for dx in 16:
			_far.append(JsMath.hypot(dx, dz))


func _init(grid: Grid) -> void:
	g = grid
	_wide = g.w + 2
	_anyone.resize(_wide * (g.d + 2))
	_staff.resize(_anyone.size())
	_walls.resize(_anyone.size())
	for z in g.d:
		for x in g.w:
			var c := g.cells[z * g.w + x]
			_anyone[(z + 1) * _wide + x + 1] = int(c == 0)
			_staff[(z + 1) * _wide + x + 1] = int(c == 0 or c == 2)
			_walls[(z + 1) * _wide + x + 1] = int(c == 1)
	_steps = [-_wide - 1, -_wide, -_wide + 1, -1, 1, _wide - 1, _wide, _wide + 1]


func open(x: int, z: int, staff: bool) -> bool:
	if x < 0 or z < 0 or x >= g.w or z >= g.d:
		return false
	return (_staff if staff else _anyone)[(z + 1) * _wide + x + 1] == 1


## Is any corner of this box over something solid? It has to be in the shop, or within a tile of it.
func touches_wall(x0: float, z0: float, x1: float, z1: float) -> bool:
	var near := (floori(z0) + 1) * _wide + 1
	var far := (floori(z1) + 1) * _wide + 1
	var left := floori(x0)
	var right := floori(x1)
	return _walls[far + right] or _walls[far + left] or _walls[near + right] or _walls[near + left]


## Closest open tile to a point.
func nearest(x: float, z: float, staff: bool) -> Vector2i:
	var tx := floori(x)
	var tz := floori(z)
	if open(tx, tz, staff):
		return Vector2i(tx, tz)
	var best := Vector2i(4, 0)
	var bd := 1e9
	for j in g.d:
		for i in g.w:
			if not open(i, j, staff):
				continue
			var dx := i + 0.5 - x
			var dz := j + 0.5 - z
			var d := dx * dx + dz * dz
			if d < bd:
				bd = d
				best = Vector2i(i, j)
	return best


## Can someone of radius r walk in a straight line?
func clear(ax: float, az: float, bx: float, bz: float, staff: bool, r := 0.27) -> bool:
	var can := _staff if staff else _anyone
	var right := g.w - 0.001
	var low := g.d - 0.001
	# Nothing in the way anywhere near is the usual answer, and the quickest to find.
	var about := r + 1e-9
	var from_x := int(maxf(0.001, minf(right, minf(ax, bx) - about))) + 1
	var to_x := int(maxf(0.001, minf(right, maxf(ax, bx) + about))) + 2
	var from_z := int(maxf(0.001, minf(low, minf(az, bz) - about))) + 1
	var to_z := int(maxf(0.001, minf(low, maxf(az, bz) + about))) + 2
	while from_z < to_z and not can.slice(from_z * _wide + from_x, from_z * _wide + to_x).has(0):
		from_z += 1
	if from_z == to_z:
		return true
	var n := maxi(1, ceili(JsMath.hypot(bx - ax, bz - az) / 0.12))
	var was := -1
	for i in n + 1:
		var x := ax + ((bx - ax) * i) / n
		var z := az + ((bz - az) * i) / n
		var x0 := int(maxf(0.001, minf(right, x - r)))
		var x1 := int(maxf(0.001, minf(right, x + r)))
		var z0 := (int(maxf(0.001, minf(low, z - r))) + 1) * _wide + 1
		var z1 := (int(maxf(0.001, minf(low, z + r))) + 1) * _wide + 1
		# Most steps are still over the same four tiles as the last.
		var at := (z0 + x0) << 20 | (z1 + x1)
		if at == was:
			continue
		was = at
		if not (can[z1 + x1] and can[z1 + x0] and can[z0 + x1] and can[z0 + x0]):
			return false
	return true


## Way from A to B as an array of points, not including A. Null if there is none.
func find(ax: float, az: float, bx: float, bz: float, staff := false) -> Variant:
	var s := nearest(ax, az, staff)
	var e := nearest(bx, bz, staff)
	var key := (((s.y + 1) * _wide + s.x + 1) << 20 | ((e.y + 1) * _wide + e.x + 1)) * 2 + int(staff)
	if not _known.has(key):
		_known[key] = _route(s, e, staff)
	var route := _known[key]
	if not route:
		return null
	# The first is where we are.
	var tiles: Array[PackedFloat64Array] = []
	for i in range(1, route.size()):
		tiles.append(PackedFloat64Array([route[i] % _wide - 0.5, route[i] / _wide - 0.5]))
	if floori(bx) == e.x and floori(bz) == e.y:
		if tiles:
			tiles[-1] = PackedFloat64Array([bx, bz])
		else:
			tiles.append(PackedFloat64Array([bx, bz]))
	# Pull the string tight.
	var out: Array[PackedFloat64Array] = []
	var px := ax
	var pz := az
	var i := 0
	while i < tiles.size():
		var j := tiles.size() - 1
		while j > i and not clear(px, pz, tiles[j][0], tiles[j][1], staff):
			j -= 1
		out.append(tiles[j])
		px = tiles[j][0]
		pz = tiles[j][1]
		i = j + 1
	return out


## Every tile on the way, both ends included, or none if there is no way.
func _route(s: Vector2i, e: Vector2i, staff: bool) -> PackedInt32Array:
	var can := _staff if staff else _anyone
	var start := (s.y + 1) * _wide + s.x + 1
	var goal := (e.y + 1) * _wide + e.x + 1
	# Kept in 32 bits because the browser did, and ties between routes hang on it.
	var cost := PackedFloat32Array()
	cost.resize(can.size())
	cost.fill(1e9)
	# What each tile has cost so far plus the straight line from there.
	var total := PackedFloat64Array()
	total.resize(can.size())
	var from := PackedInt32Array()
	from.resize(can.size())
	from.fill(-1)
	var done := PackedByteArray()
	done.resize(can.size())
	cost[start] = 0.0
	var todo: PackedInt32Array = [start]
	while todo:
		var bi := 0
		if todo.size() > 1:
			var least := total[todo[0]]
			for i in range(1, todo.size()):
				var v := total[todo[i]]
				if v < least:
					least = v
					bi = i
		var cur := todo[bi]
		todo.remove_at(bi)
		if cur == goal:
			break
		if done[cur]:
			continue
		done[cur] = 1
		var here := cost[cur]
		for k in 8:
			var ni := cur + _steps[k]
			if not can[ni]:
				continue
			var c := here + 1.0
			if k == 0 or k == 2 or k == 5 or k == 7:
				# Not across the corner of a shelf.
				if not can[cur + (-1 if k == 0 or k == 5 else 1)] or not can[cur + (-_wide if k < 3 else _wide)]:
					continue
				c = here + 1.4142
			if c < cost[ni] - 1e-6:
				cost[ni] = c
				from[ni] = cur
				total[ni] = cost[ni] + _far[absi(ni / _wide - 1 - e.y) * 16 + absi(ni % _wide - 1 - e.x)]
				todo.append(ni)
	var route := PackedInt32Array()
	if start != goal and from[goal] < 0:
		return route
	var at := goal
	while at != start:
		route.append(at)
		at = from[at]
	route.append(start)
	route.reverse()
	return route
