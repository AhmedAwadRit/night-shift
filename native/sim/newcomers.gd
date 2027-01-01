class_name Newcomers
extends RefCounted
## Customers the browser version never met: one more kind on the second, the ninth, tenth, eleventh and twelfth night. They
## take the places of people on the buses and on the pavement once the timetable is written, so that the timetable itself
## stays what it always was.


static func known(night: int) -> Array[String]:
	return Data.NEWCOMERS.filter(func(sp: String) -> bool: return Data.SPECIES[sp].night <= night)


static func plan(night: int, buses: Array[Routes.BusPlan], visits: Array[Footfall.Visit], seed_: int) -> void:
	var about := known(night)
	if not about:
		return
	var rng := Rng.new(seed_ ^ 0x51C0_77E)
	var deck := Routes.Deck.new(rng, night)
	var come: Array[String] = []
	for sp in about:
		if Data.SPECIES[sp].night == night:
			# Twice on the first night, so that what was learnt the first time is good for something.
			come.append_array([sp, sp])
		elif rng.chance(0.62 if night < 9 else 0.5):
			come.append(sp)
	for sp in come:
		var seats: Array = []
		for i in range(1 if night > 2 else 0, buses.size()):
			for k in buses[i].pax.size():
				if buses[i].pax[k].species == "person" and not buses[i].pax[k].folk:
					seats.append([buses[i].pax, k, i])
		for v in visits:
			if v.pax.species == "person" and not v.pax.folk and not v.pax.duty:
				seats.append([v, -1, v.gap])
		if not seats:
			# Somebody squeezes in.
			var b := buses[1 + rng.int(buses.size() - 1)]
			b.pax.append(_one(sp, deck, rng))
			b.dwell += 9.0
			continue
		# The second of two not on the same bus as the first.
		var apart := seats.filter(func(s: Array) -> bool: return not _has(buses[s[2]], sp))
		var seat: Array = rng.pick(apart if apart else seats)
		if seat[1] < 0:
			seat[0].pax = _one(sp, deck, rng)
		else:
			var was: Routes.Passenger = seat[0][seat[1]]
			seat[0][seat[1]] = _one(sp, deck, rng)
			seat[0][seat[1]].stays = was.stays


# ------------------------------------------------------------- what people come in for


## Once there is a machine for it in the shop, some people want what comes out of it, and say so.
static func crave(g: Guest, here: Array[String]) -> void:
	if g.species != "person" or g.folk or g.duty or g.wish or not here:
		return
	var luck := RandomNumberGenerator.new()
	luck.seed = hash([g.seed, "craves"])
	if luck.randf() > 0.2 + 0.1 * here.size():
		return
	var id := here[luck.randi() % here.size()]
	var c: Dictionary = Data.CRAVINGS[id]
	g.line = c.lines[luck.randi() % c.lines.size()]
	g.wish = Data.Want.new({"item": id, "hint": c.hint, "thanks": c.thanks[luck.randi() % c.thanks.size()]})


static func _has(b: Routes.BusPlan, sp: String) -> bool:
	return b.pax.any(func(p: Routes.Passenger) -> bool: return p.species == sp)


static func _one(sp: String, deck: Routes.Deck, rng: Rng) -> Routes.Passenger:
	var need := deck.need(sp)
	var own: Array = Data.SPECIES[sp].lines.get(need, [])
	return Routes.Passenger.new(sp, need, rng.pick(own) if own else deck.line(need), rng.int(100000))
