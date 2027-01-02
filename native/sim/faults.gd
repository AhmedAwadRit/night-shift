class_name Faults
extends RefCounted
## What breaks in an old shop, one thing at a time, and always while somebody is waiting: a fuse, a fridge, the drain.
## Mended by hand (see the Mend classes in native/prep); until then it gets worse.
##
## Night emits {e: "fault", kind, on, x, z}, and {e: "spoilt", id, ref} for each thing a broken fridge loses. Pressing the
## button at it begins Night.bench {mend: kind} and emits {e: "repair", kind}; mended() ends it.

const KINDS: Array[String] = ["fuse", "drain", "fridge"]
## Seconds before a fridge begins to lose things, and between two of them.
const WARM := 16.0
const THAWS := 5.0
## Seconds between two belches of the drain.
const BELCH := 3.4

## {kind, x, z, t, ref}, or nothing.
var now := {}
## Where the drain is: a far corner, the same one all night.
var drain := PackedFloat64Array()
var _n: Night
var _luck := RandomNumberGenerator.new()
## The minutes of the clock when the next ones go, and which.
var _due: Array = []
var _t := 0.0


func _init(n: Night, seed_: int) -> void:
	_n = n
	_luck.seed = hash([seed_, "faults"])
	var night := n.save.night
	if night < 3:
		return
	var where := RandomNumberGenerator.new()
	where.seed = hash([n.save.seed, "drain"])
	drain = Lodger.far_corner(n, where)
	var many := 1 if night < 9 else 2
	var first := (night - 3) % KINDS.size()
	for i in many:
		var at := _luck.randf_range(23 * 60.0, 25.2 * 60.0) if i == 0 else _luck.randf_range(26.2 * 60.0, 28.6 * 60.0)
		_due.append([at, KINDS[(first + i) % KINDS.size()]])


## Where the fuse box hangs: on the west wall, between the computer and the till.
static func box_z(dm: Shop.Dims) -> float:
	return dm.d - 1.64


func step(dt: float) -> void:
	if not now:
		if _due and _n.phase == "shift" and not _n.teaching and _n.clock >= _due[0][0] and not _n.bench and _n.power > 0.9 and (not _n.house or not _n.house.ringing and _n.house.tapping <= 0.0):
			_break(_due.pop_front()[1])
		return
	now.t += dt
	_t -= dt
	match now.kind:
		"fuse":
			_n._dark = maxf(_n._dark, 0.5)
		"fridge":
			if now.t > WARM and _t <= 0.0 and now.ref.state.qty > 0:
				_t = THAWS
				now.ref.state.qty -= 1
				_n.tally.waste += Data.PRODUCTS[now.ref.state.product].cost
				_n.grime.splash(now.x, now.z, 0.5, 0.25, 0.9, _n.rng)
				_n._emit({"e": "spoilt", "id": now.ref.state.product, "ref": now.ref})
		"drain":
			if _t <= 0.0:
				_t = BELCH
				var r := minf(1.5, 0.5 + now.t * 0.03)
				_n.grime.splash(now.x, now.z, r, 0.5, 1.0, _n.rng)
				_n.zones = _n.zones.filter(func(o: Zone) -> bool: return not (o.kind == "puddle" and o.x == now.x and o.z == now.z))
				_n.zones.append(Zone.new("puddle", now.x, now.z, r * 0.8, BELCH + 6.0))


func _break(kind: String) -> void:
	var o := {"kind": kind, "x": 0.1, "z": box_z(_n.dm), "t": 0.0, "ref": null}
	match kind:
		"fridge":
			var cold := _n.slots.filter(func(s: SlotRef) -> bool: return (s.kind == "fridge" or s.kind == "freezer") and s.state.product and s.state.qty > 0)
			if not cold:
				return
			o.ref = cold[_luck.randi() % cold.size()]
			var at := _n.frontage(o.ref, 4.2, 0.5, false)
			if not at:
				return
			o.x = at[0]
			o.z = at[1]
		"drain":
			if not drain:
				return
			o.x = drain[0]
			o.z = drain[1]
		"fuse":
			_n._emit({"e": "power", "on": false})
	now = o
	_t = 0.0
	_n._emit({"e": "fault", "kind": kind, "on": true, "x": o.x, "z": o.z})


func mended() -> void:
	if not now:
		return
	var o := now
	now = {}
	if o.kind == "fuse":
		_n._dark = 0.0
	_n.tally.mended += 1
	_n._emit({"e": "fault", "kind": o.kind, "on": false, "x": o.x, "z": o.z})


## Morning. The day shift has a man for that.
func over() -> void:
	_due.clear()
	if now:
		_n._dark = 0.0
		now = {}
