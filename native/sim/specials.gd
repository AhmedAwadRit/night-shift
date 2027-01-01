class_name Specials
extends RefCounted
## Saturdays. Every seventh night has something on, and the first of them is a convention: ordinary people come in dressed
## up as what the shop has been serving all week, and what has been coming all week does not bother with a coat. What
## stands above the floor says nothing then. The Saturday after that is a full moon: nobody ordinary is out at all, and
## whoever is out is in a good mood.
##
## Night.special is the name of it, or "". The words are in data/specials.json.

const FIRST := 6
const EVERY := 7
const ORDER: Array[String] = ["convention", "moon"]
## Tips on a full moon.
const GENEROUS := 2.0


static func of(night: int) -> String:
	return ORDER[(night - FIRST) / EVERY % ORDER.size()] if night >= FIRST and (night - FIRST) % EVERY == 0 else ""


## What somebody could go as: whoever has been in this shop before tonight and is nobody's idea of a person.
static func costumes(night: int) -> Array[String]:
	return Data.SPECIES_IDS.filter(func(sp: String) -> bool: return not Data.SPECIES[sp].human and Data.SPECIES[sp].night < night)


static func plan(what: String, night: int, buses: Array[Routes.BusPlan], visits: Array[Footfall.Visit], seed_: int) -> void:
	if not what:
		return
	var luck := RandomNumberGenerator.new()
	luck.seed = hash([seed_, what])
	var all: Array[Routes.Passenger] = []
	for b in buses:
		all.append_array(b.pax)
	for v in visits:
		all.append(v.pax)
	all = all.filter(func(p: Routes.Passenger) -> bool: return not p.folk and not p.duty)
	var suits := costumes(night)
	for p in all:
		var human: bool = Data.SPECIES[p.species].human
		match what:
			"convention":
				if not human and p.species in Data.SPECIES_IDS and Data.SPECIES[p.species].night < night and luck.randf() < 0.4:
					_become(p, "person", luck)
					human = true
				if p.species == "person":
					if luck.randf() < 0.85:
						p.costume = suits[luck.randi() % suits.size()]
				elif not human:
					p.open = true
			"moon":
				if p.species == "person":
					_become(p, suits[luck.randi() % suits.size()], luck)


static func _become(p: Routes.Passenger, sp: String, luck: RandomNumberGenerator) -> void:
	p.species = sp
	var wants: Dictionary = Data.SPECIES[sp].wants
	if not wants.has(p.need):
		p.need = wants.keys()[luck.randi() % wants.size()]
		var lines: Array = Data.LINES[p.need]
		p.line = lines[luck.randi() % lines.size()]
