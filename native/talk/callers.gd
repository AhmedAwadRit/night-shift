class_name Callers
extends RefCounted
## The people with a story of their own, in the rules of a night: when they come, and what follows from what was said at
## the counter. And what the regulars come out with once they have been served.
##
## Night emits {e: "story", g} when somebody begins to talk. Whoever shows it takes g.tale (Talk) through to its end and
## then calls told(g). Without anybody to show it, by_itself(g, rng) answers something.

## Seconds somebody with a story waits. They have waited longer.
const WAITS := 170.0
## What they wear: the same every time. Until they have a body of their own it is one of the strangers.
const SEEDS := {"oldman": 40, "headland": 51, "biscuit": 62, "ditto": 73}

var night: Night
var luck := RandomNumberGenerator.new()
## What a regular said before the order: {say} or {talk, id}, by guest.
var _small := {}
## Who has had something to say about the mop already.
var _minded := {}


func _init(n: Night, seed_: int) -> void:
	night = n
	luck.seed = hash([seed_, "stories"])


## They come on foot, while nothing else is going on: the first of them in the longest quiet of the night.
static func plan(s: Save, buses: Array[Routes.BusPlan], visits: Array[Footfall.Visit]) -> void:
	var taken: Array[int] = []
	for who in Folk.tonight(s):
		var best := -1
		var least := 99.0
		for g in range(1, buses.size()):
			if taken.has(g):
				continue
			var many := visits.filter(func(v: Footfall.Visit) -> bool: return v.gap == g).size()
			var score := many - buses[g].gap / 100.0
			if score < least:
				least = score
				best = g
		if best < 0:
			return
		taken.append(best)
		var v := Footfall.Visit.new()
		v.gap = best
		v.at = 6.0
		for o in visits:
			if o.gap == best:
				v.at = maxf(v.at, o.at + 9.0)
		v.east = who in ["headland", "biscuit"]
		v.pax = Routes.Passenger.new("person", "freezing", "", SEEDS.get(who, 1))
		v.pax.folk = who
		visits.append(v)
		buses[best].gap = maxf(buses[best].gap, v.at + 30.0)


## Spoken to. True if they begin with something other than an order. Nothing here may give away what somebody is: that is
## for the floor to say.
func first_words(g: Guest) -> bool:
	if g.stays:
		g.tale = _small[g.id].talk
		_begin(g)
		return true
	if g.chatted:
		return false
	g.chatted = true
	if g.folk:
		g.tale = Folk.talk(night.save, g.folk, facts(g))
		_begin(g)
		return true
	if night.teaching or _others_wait(g):
		return false
	var b := Folk.book()
	var says := ""
	var dice := luck.randf()
	if g.open and dice < 0.6 and b.REGULARS.has(g.species):
		says = _one_of(b.REGULARS[g.species].hello)
	elif dice < 0.1 and night.slots.any(func(s: SlotRef) -> bool: return s.state.product != "" and s.state.qty == 0 and not Shop.is_machine(s.kind)):
		says = _one_of(b.EMPTY)
	elif dice > 0.94 and night.save.night > 3:
		says = _one_of(b.AGAIN)
	if not says:
		return false
	g.says = Guest.Says.new(says, "chat")
	g.answer = clampf(says.length() / 18.0, 1.4, 3.2)
	night._emit({"e": "chat", "g": g})
	return true


## Served. Something for the way out, or, from somebody with no bus to catch, something to talk about: true if they stay
## at the counter for that. Nobody has to listen.
func last_words(g: Guest) -> bool:
	if g.stays or g.folk or g.says and g.says.tone == "upset" or night.teaching or luck.randf() > (0.2 if g.species == "person" else 0.45):
		return false
	var what := Folk.small_talk(night.save, g.species, facts(g), luck)
	if what.has("talk"):
		if g.bus >= 0 or g.spot < 0 or _others_wait(g):
			return false
		_small[g.id] = what
		g.stays = true
		g.ready = true
		g.says = null
		g.state = "waiting"
		g.t = 0.0
		night._emit({"e": "at-counter", "g": g})
		return true
	if what.has("say"):
		_small[g.id] = what
	return false


## Somebody is mopping the piece of floor they stand on. Everybody has one thing to say about that, and only while there
## is nothing better to talk about.
func mopped(x: float, z: float) -> void:
	for g in night.guests:
		if g.state != "waiting" or not g.ready or g.says or g.answer > 0.0 or g.folk or g.tale or g.stays or g.t < 0.8 or _minded.has(g.id) or JsMath.hypot(x - g.x, z - g.z) > 0.6:
			continue
		_minded[g.id] = true
		if g.species == "person" and g.id % 3:
			continue
		if not Folk.book().MOPPED.has(g.species):
			continue
		g.says = Guest.Says.new(_one_of(Folk.book().MOPPED[g.species]), "chat")
		night._emit({"e": "chat", "g": g})


## On the way to the door.
func parting(g: Guest) -> void:
	var what: Dictionary = _small.get(g.id, {})
	if what.has("say"):
		_small.erase(g.id)
		g.says = Guest.Says.new(what.say, "chat")
		Folk.heard(night.save, g.species, what)
		night._emit({"e": "chat", "g": g})
	elif not g.folk:
		Folk.of(night.save, g.species, true).last = night.save.night


func _others_wait(g: Guest) -> bool:
	return night.guests.any(func(o: Guest) -> bool: return o != g and (o.state == "waiting" or o.state == "stranded"))


func _one_of(all: Array) -> String:
	return all[luck.randi() % all.size()]


func facts(g: Guest) -> Dictionary:
	return Folk.facts(night.save, night.sight(g) > 0.45)


func _begin(g: Guest) -> void:
	g.says = null
	g.ready = false
	g.t = 0.0
	night._emit({"e": "story", "g": g})


## It is over: they order, or they go.
func told(g: Guest) -> void:
	var t := g.tale
	g.tale = null
	if not t or g.state != "waiting" and g.state != "stranded":
		return
	if not g.folk:
		Folk.heard(night.save, g.species, _small.get(g.id, {}))
		_small.erase(g.id)
		# Somebody listened.
		night._trust(g, 0.5 * t.done_of("trust").size())
		night._depart(g)
		return
	g.told = t
	for p in t.done_of("pay"):
		g.pays += p[0].to_float()
	var orders := t.done_of("order")
	if orders and _order(g, orders[-1]):
		night._ask(g)
		return
	settle(g)
	if g.pays:
		night.save.money += g.pays
		night.tally.tips += g.pays
		night._emit({"e": "coin", "g": g, "x": g.x - 0.6, "z": g.z, "amount": g.pays})
	# They never meant to buy anything, so nobody was turned away.
	night.tally.total -= 1
	night._emit({"e": "farewell", "g": g})
	night._walk_off(g)


## What is remembered of it, once they have what they asked for, or go without having asked.
func settle(g: Guest) -> void:
	if g.told:
		Folk.remember(night.save, g.folk, g.told)
		g.told = null


## Whether anybody who asks for it tonight can have it: on a shelf, behind the curtain, or out of a machine.
func _there_is(id: String) -> bool:
	return night.slots.any(func(s: SlotRef) -> bool:
		return s.state.product == id and (not night.rules.finite or Shop.is_machine(s.kind) or s.state.qty > 0 or Stockroom.has(night.save, id) > 0))


func _order(g: Guest, words: PackedStringArray) -> bool:
	var id := words[0]
	var tea := id == "tea"
	if tea:
		id = "coffee"
	if not _there_is(id):
		# Not in this shop, or not any more. Water will do, or nothing.
		if id == "coffee" or not _there_is("water"):
			return false
		id = "water"
	var b: Dictionary = Folk.book().FOLK[g.folk]
	var w := Data.Want.new({"item": id, "hint": "", "thanks": ""})
	for p: Data.Want in Data.SPECIES["person"].wants.values():
		if p.item == id:
			w.hint = p.hint
			w.thanks = p.thanks
	g.line = {"water": "Something to drink, please.", "sandwich": "Something with bread, please."}.get(id, "")
	if id == "coffee":
		g.order = {"cup": "large" if words.has("large") else "small", "milk": words.has("milk"), "sugar": 0, "extra": "can" if words.has("can") else ""}
		if tea:
			g.order.drink = "tea"
		g.line = CoffeePrep.said(g.order) + "."
	for k: String in ["ask", "hint", "thanks"]:
		var said: Variant = b.get(k)
		if said is Dictionary:
			said = said.get(words[0], said.get(id, ""))
		if said:
			if k == "ask":
				g.line = said
			else:
				w.set(k, said)
	g.wish = w
	for k: String in Data.SPECIES["person"].wants:
		if Data.SPECIES["person"].wants[k].item == id:
			g.need = k
	return true


## Nobody is there to read it: any answer will do.
func by_itself(g: Guest, rng: Rng) -> void:
	for i in 60:
		if not g.tale or g.tale.over:
			break
		var all := g.tale.choices()
		if all:
			g.tale.answer(rng.int(all.size()))
		else:
			g.tale.next()
	told(g)
