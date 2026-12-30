extends Node
# Listens for feet.
#
# Everybody walks in ordinary shoes, and none of them walk like it. A step is two sounds: a shoe
# on whatever the floor is made of, which says nothing, and under it the step as the browser
# version had it, which is a clue and exactly as loud a clue as it was. Where the floor shows
# plainly who it is, the shoe steps back a little and lets the other one through.

const Shelf := preload("res://audio/shelf.gd")
const Players := preload("res://audio/players.gd")

## No more than this many steps in one frame.
const MOST := 3

## Steps come from Body.mark, when a foot is seen to land, and not from the rules.
var by_mark := false

var _players: Players
var _shelf: Shelf
var _seen := {}
var _clerk := -1.0
var _slid := 0.0


func _init(players: Players, shelf: Shelf) -> void:
	name = "Feet"
	_players = players
	_shelf = shelf


func change() -> void:
	_seen.clear()
	_clerk = -1.0
	_slid = 0.0


## One footfall. `floor` is street, lino, tile, wet or ice. `plain`: how well the floor shows them.
func step(species: String, at: Vector3, floor_ := "lino", gain := 1.0, plain := 0.0) -> void:
	_play("tread_" + species, at, gain)
	var shoe := gain * lerpf(1.0, 0.55, clampf(plain * 1.4, 0.0, 1.0))
	match floor_:
		"wet":
			_play("step_wet", at, gain)
			_play("step_tile", at, shoe * 0.6)
		"ice":
			_play("step_ice", at, gain)
		_:
			_play("step_" + floor_, at, shoe)


func _play(name_: String, at: Vector3, gain: float) -> void:
	var k := _shelf.find(name_)
	if k:
		_players.start(k, _shelf.pick(k), at, {"gain": gain})


## The step of a guest or of the clerk, where they are and on what they stand on.
func fall(n: Variant, who: Variant) -> void:
	var at := Vector3(who.x, 0.1, who.z)
	if who == n.clerk:
		if who.mopping:
			# Behind a mop you only hear the shoes, and hardly those.
			_play("step_wet", at, 0.35)
		else:
			step("person", at, under(n, who.x, who.z), 0.72 if who.crate else 0.5)
		return
	var gain := 0.3 if who.z < -0.1 else 0.7 if who.z < 0.6 else 1.0
	step(who.species, at, under(n, who.x, who.z), gain, n.sight(who) if who.z > 0.0 else 0.0)


## Somebody turns on the spot. Only the shoes: nobody has to be guessed any easier for it.
func shuffle(n: Variant, who: Variant) -> void:
	var on := under(n, who.x, who.z)
	_play("step_" + on, Vector3(who.x, 0.1, who.z), 0.3 if on != "wet" else 0.4)


func tick(n: Variant) -> void:
	var room := MOST
	for g: Variant in n.guests:
		var was: Variant = _seen.get(g.id)
		_seen[g.id] = g.step_at
		if by_mark or was == null or was == g.step_at or g.state == "riding" or room <= 0:
			continue
		room -= 1
		fall(n, g)
	var c: Variant = n.clerk
	if _clerk != c.step_at and _clerk >= 0.0 and c.step_at > 0.0 and not by_mark:
		fall(n, c)
	_clerk = c.step_at
	if c.slide and not _slid:
		_play("slip", Vector3(c.x, 0.1, c.z), 1.0)
	_slid = c.slide


## What somebody at this place is standing on.
static func under(n: Variant, x: float, z: float) -> String:
	if z < -0.1:
		return "street"
	for q: Variant in n.zones:
		if q.kind == "ice" and Vector2(q.x - x, q.z - z).length() < q.r:
			return "ice"
	if n.grime.wet_at(x, z) > 0.3:
		return "wet"
	return "lino" if int(n.save.up.get("floor", 0)) == 0 else "tile"
