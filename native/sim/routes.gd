class_name Routes
extends RefCounted
## The timetable: which buses run on which night, and who tends to be on them.


class Passenger:
	var species: String
	var need: String
	var line: String
	## Picks the disguise.
	@warning_ignore("shadowed_global_identifier")
	var seed: int
	## Trusts the shop enough not to bother with the coat.
	var open: bool
	## Lives here: gets off and needs no other bus.
	var stays := false
	## Which of the people in data/talk.json, or nobody in particular.
	var folk := ""
	## Comes to work, not to buy: "inspector".
	var duty := ""
	## Dressed up as one of those, for the convention. What they are is still what they are.
	var costume := ""

	func _init(species_: String, need_: String, line_: String, seed_ := 0, open_ := false) -> void:
		species = species_
		need = need_
		line = line_
		seed = seed_
		open = open_


class BusPlan:
	var route: Data.Route
	## Seconds the doors stay open.
	var dwell: float
	## Quiet time before it turns up.
	var gap: float
	var pax: Array[Passenger] = []


## Deals every species' needs from its own shuffled pile, so nothing repeats three times running.
class Deck:
	var _rng: Rng
	var _night: int
	var _piles: Dictionary[String, Array] = {}
	var _lines: Dictionary[String, Array] = {}

	func _init(rng: Rng, night: int) -> void:
		_rng = rng
		_night = night

	func need(sp: String) -> String:
		if not _piles.get(sp):
			_piles[sp] = _rng.shuffle(Routes.needs_of(sp, _night))
		return _piles[sp].pop_back()

	func line(n: String) -> String:
		if not _lines.get(n):
			_lines[n] = _rng.shuffle(Data.LINES[n].duplicate())
		return _lines[n].pop_back()


static func shape_of(night: int) -> Array[int]:
	var s: Array[int] = []
	s.assign(Data.SHAPE[mini(night, Data.SHAPE.size()) - 1])
	# Past the campaign the buses slowly fill up.
	for i in range(Data.SHAPE.size(), mini(night - 3, 20)):
		s[i % s.size()] = mini(6, s[i % s.size()] + 1)
	return s


## Which meanings can be asked for, given what the supplier sells by now.
static func needs_of(sp: String, night: int) -> Array[String]:
	var out: Array[String] = []
	var wants := Data.SPECIES[sp].wants
	for need in wants:
		if Data.PRODUCTS[wants[need].item].night <= night and wants[need].from <= night:
			out.append(need)
	return out


static func dwell_for(night: int, pax: int) -> float:
	var n := mini(night, 14)
	return JsMath.round(24.0 - n * 0.6 + pax * (15.5 - n * 0.45))


## trust takes a species and gives its level, 0 to 3.
static func plan_night(night: int, rng: Rng, trust: Callable) -> Array[BusPlan]:
	var deck := Deck.new(rng, night)
	var shape := shape_of(night)
	var run: Array = Data.RUN[night - 1] if night <= Data.RUN.size() else []
	if not run:
		for i in shape.size():
			run.append("n1" if i == 0 and rng.chance(0.5) else _pick_route(night, rng, trust, run[i - 1] if i else ""))
	var about: Array[String] = Data.SPECIES_IDS.filter(func(s: String) -> bool: return Data.SPECIES[s].night <= night)

	var out: Array[BusPlan] = []
	for b in shape.size():
		var p := BusPlan.new()
		p.route = Data.ROUTES[run[b]]
		var who: Array = []
		if night == 1:
			who = [["person"], ["person", "person"], ["moth"], ["person", "moth", "person"]][b]
		else:
			# From the fifth night on, other people's regulars change buses here.
			var stray := 0.28 if night >= 5 else 0.0 if p.route.id != "n1" else 0.35 if night >= 3 else 0.3
			for i in shape[b]:
				who.append(rng.pick(about) if rng.chance(stray) else rng.weighted(p.route.mix))
			# A route always carries at least one of the people it is known for.
			var known := _regulars_on(p.route)
			if known and not who.any(func(s: String) -> bool: return known.has(s)):
				var seat := rng.int(who.size())
				who[seat] = rng.pick(known)
		for i in who.size():
			# The first night makes its point with the same three words said twice.
			var told: Array = Data.OPENING[b][i] if night == 1 else []
			var need: String = told[0] if told else deck.need(who[i])
			var line: String = told[1] if told else deck.line(need)
			var picks := rng.int(100000)
			p.pax.append(Passenger.new(who[i], need, line, picks, who[i] != "person" and trust.call(who[i]) >= 3 and rng.chance(0.65)))
		p.dwell = dwell_for(night, p.pax.size())
		p.gap = (26.0 if night == 1 else 22.0) if b == 0 else maxf(13.0, 20.0 - night * 0.6)
		out.append(p)
	return out


## After the introductions, the routes you know least about run most often.
static func _pick_route(night: int, rng: Rng, trust: Callable, but: String) -> String:
	var w := {}
	for id in Data.ROUTES:
		if id == but or id == "n1" or Data.ROUTES[id].night > night:
			continue
		var least := -INF
		for s in _regulars_on(Data.ROUTES[id]):
			least = maxf(least, 3 - trust.call(s))
		w[id] = 0.35 + least
	return rng.weighted(w)


static func _regulars_on(r: Data.Route) -> Array[String]:
	var out: Array[String] = []
	for s in r.mix:
		if s != "person":
			out.append(s)
	return out
