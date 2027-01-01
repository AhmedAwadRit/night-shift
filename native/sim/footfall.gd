class_name Footfall
extends RefCounted
## Who comes along the pavement tonight, and when. Every quiet between two buses is one of four kinds: hardly anything,
## the usual, a rush, and once a night nothing at all for longer than is comfortable.

## Seconds from the end of the street to the counter, more or less. Nobody sets out later than this before a bus.
const _CLEAR := 13.0


class Visit:
	var pax: Routes.Passenger
	## In the quiet before this bus, and so many seconds into it.
	var gap: int
	var at: float
	## From the far end of the street rather than the near one.
	var east: bool
	## Wants that bus. Everybody else goes home the way they came, or the other way.
	var bus: bool


## Changes the gaps of the plan, and some of its passengers: they live round the corner and need no bus after this one.
static func plan(night: int, buses: Array[Routes.BusPlan], rng: Rng, trust: Callable) -> Array[Visit]:
	var out: Array[Visit] = []
	if night == 1:
		_first_night(buses, out)
		return out
	var deck := Routes.Deck.new(rng, night)
	var n := buses.size()
	var people := 0
	for b in buses:
		people += b.pax.size()
	var more := mini(roundi(people * rng.range(0.28, 0.46)), people / 2)
	var silent := 1 + rng.int(n - 1)
	var rush := rng.int(n)
	while rush == silent:
		rush = rng.int(n)
	var many: Array[int] = []
	many.resize(n)
	many[rush] = mini(more, 2 if night == 2 else 3)
	for i in more - many[rush]:
		var g := rng.int(n)
		for k in n:
			# Two in one quiet are plenty outside a rush.
			if g != silent and g != rush and many[g] < 2:
				break
			g = (g + 1) % n
		many[g] += 1
	for g in n:
		var at := rng.range(1.5, 5.0)
		var pair := many[g] == 2 and g != rush and rng.chance(0.3)
		var east := rng.chance(0.5)
		for k in many[g]:
			var v := Visit.new()
			v.gap = g
			v.at = at
			v.east = east
			v.bus = rng.chance(0.4)
			v.pax = _somebody(night, buses[g], v.bus, deck, rng, trust)
			out.append(v)
			if pair:
				at += 0.9
			else:
				at += rng.range(2.0, 4.5) if g == rush else rng.range(9.0, 15.0)
				east = rng.chance(0.5)
		if g == silent:
			buses[g].gap = rng.range(34.0, 44.0)
		elif many[g]:
			buses[g].gap = maxf(buses[g].gap, out[-1].at + _CLEAR + rng.range(0.0, 7.0))
		elif g:
			buses[g].gap = rng.range(11.0, 19.0)
	# Some of those on the bus have arrived. Never all of them, or the driver would have nobody to wait for.
	for b in buses:
		for i in range(1, b.pax.size()):
			b.pax[i].stays = rng.chance(0.24)
	return out


static func _somebody(night: int, bus: Routes.BusPlan, waits: bool, deck: Routes.Deck, rng: Rng, trust: Callable) -> Routes.Passenger:
	var sp := "person"
	if waits:
		sp = rng.weighted(bus.route.mix)
	elif rng.chance(0.42):
		var about: Array[String] = Data.SPECIES_IDS.filter(func(s: String) -> bool: return s != "person" and Data.SPECIES[s].night <= night)
		sp = rng.pick(about)
	var need := deck.need(sp)
	return Routes.Passenger.new(sp, need, deck.line(need), rng.int(100000), sp != "person" and trust.call(sp) >= 3 and rng.chance(0.65))


## Two neighbours with all the time in the world, before anybody is in a hurry: something off a shelf, and a coffee.
static func _first_night(buses: Array[Routes.BusPlan], out: Array[Visit]) -> void:
	for o: Array in [[0, 2.0, "sore", "Rough day. It hurts here.", 40417, true], [1, 3.0, "freezing", "It's freezing out there.", 7731, false]]:
		var v := Visit.new()
		v.gap = o[0]
		v.at = o[1]
		v.pax = Routes.Passenger.new("person", o[2], o[3], o[4])
		v.east = o[5]
		out.append(v)
	buses[0].gap = 34.0
	buses[1].gap = 32.0
	buses[2].gap = 24.0
	buses[3].gap = 15.0
	buses[3].pax[2].stays = true
