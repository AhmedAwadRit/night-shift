class_name Inspector
extends RefCounted
## Somebody with a clipboard. They come in by the door like anybody, go round the far corners of the shop, look at each,
## and every dirty one is a mistake. All clean, and there is something in it for the till.
##
## Night emits {e: "inspect", g, x, z, ok, n, of} at each corner and {e: "inspected", g, bad, of, pay} at the end.

const CORNERS := 5
## Dirt round a corner that still passes.
const PASSES := 0.17
const LOOKS := 1.7
const PAYS := 10.0

var _n: Night
var g: Guest
## [x, z] of each corner still to look at, and how many were bad.
var todo: Array[PackedFloat64Array] = []
var bad := 0
var _looking := 0.0
var _luck := RandomNumberGenerator.new()


func _init(n: Night, seed_: int) -> void:
	_n = n
	_luck.seed = hash([seed_, "inspector"])


## The fourth night, and every third one after it.
static func due(night: int) -> bool:
	return night >= 4 and (night - 4) % 3 == 0


## They come on foot, in the second half of the night, when it is quiet.
static func plan(night: int, buses: Array[Routes.BusPlan], visits: Array[Footfall.Visit]) -> void:
	if not due(night):
		return
	var best := -1
	var least := 99.0
	for i in range(maxi(1, buses.size() / 2), buses.size()):
		var many := visits.filter(func(v: Footfall.Visit) -> bool: return v.gap == i).size()
		if many < least:
			least = many
			best = i
	if best < 0:
		return
	var v := Footfall.Visit.new()
	v.gap = best
	v.at = 3.0
	v.east = false
	v.pax = Routes.Passenger.new("person", "bored", "", 9173)
	v.pax.duty = "inspector"
	visits.append(v)
	buses[best].gap = maxf(buses[best].gap, 40.0)


## Through the door. Where they go: as far apart as the shop allows, the far end first.
func begin(who: Guest) -> void:
	g = who
	g.state = "inspecting"
	g.t = 0.0
	bad = 0
	_looking = 0.0
	todo = corners(_n)
	_n._emit({"e": "inspector", "g": g})
	_next()


static func corners(n: Night) -> Array[PackedFloat64Array]:
	var all: Array[PackedFloat64Array] = []
	for z in range(1, n.dm.d):
		for x in range(2, n.dm.w):
			if n.nav.open(x, z, false) and n.frontage_from_door(x, z):
				all.append(PackedFloat64Array([x + 0.5, z + 0.5]))
	var out: Array[PackedFloat64Array] = []
	var from: Array[PackedFloat64Array] = [PackedFloat64Array([2.5, 3.5])]
	for i in mini(CORNERS, all.size()):
		var best := all[0]
		var far := -1.0
		for p in all:
			var near := 1e9
			for q in from:
				near = minf(near, JsMath.hypot(p[0] - q[0], p[1] - q[1]))
			if near > far:
				far = near
				best = p
		out.append(best)
		from.append(best)
	# Round the shop once, instead of across it each time.
	out.sort_custom(func(a: PackedFloat64Array, b: PackedFloat64Array) -> bool: return atan2(a[1] - n.dm.d / 2.0, a[0] - n.dm.w / 2.0) < atan2(b[1] - n.dm.d / 2.0, b[0] - n.dm.w / 2.0))
	return out


func _next() -> void:
	if todo:
		g.path = _n._way(g.x, g.z, todo[0][0], todo[0][1])


func step(dt: float) -> void:
	if not _n._walk(g, dt, 1.7):
		return
	_looking += dt
	g.face = -0.5
	g.heading = Night._turn(g.heading, g.face, dt * 5.0)
	if _looking < LOOKS:
		return
	_looking = 0.0
	if todo:
		var p: PackedFloat64Array = todo.pop_front()
		var ok := _n.grime.dirt_near(p[0], p[1], 0.7) < PASSES
		bad += int(not ok)
		_n._emit({"e": "inspect", "g": g, "x": p[0], "z": p[1], "ok": ok, "n": CORNERS - todo.size(), "of": CORNERS})
		if not ok:
			g.says = Guest.Says.new(Data.HOUSE_WORDS.dirty[bad % Data.HOUSE_WORDS.dirty.size()], "upset")
			_n.danger.slip("dirty", g)
			if _n.phase == "doom":
				return
		_next()
		if todo:
			return
	var pay := 0.0 if bad else PAYS
	_n.save.money += pay
	_n.tally.tips += pay
	_n._emit({"e": "inspected", "g": g, "bad": bad, "of": CORNERS, "pay": pay})
	_n._walk_off(g)
	g.says = Guest.Says.new(Data.HOUSE_WORDS["passed" if not bad else "failed"], "thanks" if not bad else "note")
