class_name Mess
extends RefCounted
## What customers make of a floor nobody mops. They see what lies in front of the counter: what is behind it is hidden
## from them, and from whoever stands at the till. Some say so as they come in, and some only look in and go.
##
## Events: {e: "remark", g, share} for the first and {e: "put-off", g, share} for the second.

## So much of the floor they see is clean, and below it they mind. A shop that is mopped now and then stays above.
const MINDS := 0.64
## Below this some of them turn round, at most so many in a row and never more than that share of the evening.
const TURNS := 0.55
const SHARE := 0.25
const EVERY := 1.5

var _n: Night
var _rng: Rng
var _share := 1.0
var _next := 0.0
## Nobody says it twice in a row, and not everybody says it.
var _quiet := 0.0
var _last := false


func _init(n: Night, seed_: int) -> void:
	_n = n
	_rng = Rng.new(hash([seed_, "mess"]))


## How much of what a customer sees of the floor is clean.
func share() -> float:
	return _share


func step(dt: float) -> void:
	_next -= dt
	_quiet -= dt
	if _next <= 0.0:
		_next = EVERY
		_share = _n.grime.clean_share(func(x: int, z: int) -> bool: return not hidden(x, z) and _n.nav.open(x, z, true))


## Behind the counter.
func hidden(x: int, z: int) -> bool:
	return x < 2 and z >= 1 and z < 1 + _n.dm.counter


## They have set foot in the shop. True if that was all.
func sees(g: Guest) -> bool:
	if _n.teaching or _share >= MINDS or g.duty or g.folk or g.says or g.minded:
		return false
	if not _last and g.bus < 0 and _share < TURNS and _n.tally.put_off < maxf(1.0, _n.tally.total * SHARE) and _rng.chance(clampf(0.4 + (TURNS - _share) * 2.0, 0.0, 0.7)):
		_last = true
		_n.put_off(g, _one_of("turns", g))
		_n._emit({"e": "put-off", "g": g, "share": _share})
		return true
	_last = false
	if _quiet <= 0.0 and _rng.chance(0.65):
		_quiet = 9.0
		g.says = Guest.Says.new(_one_of("says", g), "chat")
		_n.tally.remarks += 1
		_n._emit({"e": "remark", "g": g, "share": _share})
	return false


func _one_of(what: String, g: Guest) -> String:
	var all: Array = Data.DIRTY[what]
	return all[(g.id + _n.save.night) % all.size()]
