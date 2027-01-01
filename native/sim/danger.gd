class_name Danger
extends RefCounted
## Three lamps over the counter, and what puts them out. A mistake dims one, a bad one puts one out, and whoever puts out
## the last one is the last thing the clerk sees that night. A run of orders done right lights half a lamp again.
##
## Whoever loses a night finds a candle on the counter the next time, from Odete: it goes out instead of a lamp, once. One
## more for each time the same night is lost.
##
## Night emits {e: "candle", left, g, why} for one of those, {e: "lamp", lamps, was, g, why} each time, and {e: "doom", by, g, why} once. After that its phase is "doom"
## and nothing in it moves any more.

const ALL := 3.0
const COSTS := {"wrong": 0.5, "harm": 1.0, "change": 0.5, "walkout": 0.5, "rule": 0.5, "dirty": 0.5, "quirk": 0.5, "lodger": 1.0, "missed": 1.0}
## So many right in a row light half a lamp.
const RUN := 3
## Nobody is taken on their first night. So much is always left.
const FIRST := 0.5
const CANDLES := 3

var lamps := ALL
## Candles that still burn.
var candles := 0
## What happened so far: {why, species}, for whoever wants to know how it came to this.
var slips: Array[Dictionary] = []
var _n: Night


func _init(n: Night) -> void:
	_n = n
	candles = mini(CANDLES, n.save.again)


func slip(why: String, g: Guest = null) -> void:
	if _n.teaching or not _n.phase in ["shift", "dawn"]:
		return
	if candles:
		candles -= 1
		slips.append({"why": why, "species": g.species if g else ""})
		_n._emit({"e": "candle", "left": candles, "g": g, "why": why})
		return
	var was := lamps
	lamps = maxf(FIRST if _n.save.night == 1 else 0.0, lamps - COSTS[why])
	slips.append({"why": why, "species": g.species if g else ""})
	if lamps != was:
		_n._emit({"e": "lamp", "lamps": lamps, "was": was, "g": g, "why": why})
	if lamps <= 0.0:
		doom(killer(g), g, why)


## Somebody has been served, and it was all as it should be.
func right() -> void:
	if lamps >= ALL or _n.streak % RUN:
		return
	lamps += 0.5
	_n._emit({"e": "lamp", "lamps": lamps, "was": lamps - 0.5, "g": null, "why": "streak"})


func doom(by: String, g: Guest, why: String) -> void:
	if _n.phase == "doom":
		return
	_n.phase = "doom"
	_n.bench = {}
	_n.rummaging = false
	_n._emit({"e": "doom", "by": by, "g": g, "why": why})


## People do not do it themselves. They ask for the manager.
static func killer(g: Guest) -> String:
	return "person" if not g or g.duty or Data.SPECIES[g.species].human else g.species
