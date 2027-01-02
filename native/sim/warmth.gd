class_name Warmth
extends RefCounted
## Hot or cold. From the second night there is a microwave on the counter, and whoever asks for something to eat or to
## drink may say how they want it. Cold is the way it comes out of the fridge. Hot takes the microwave first, for as long
## as it says on its door: too short and it is cold in the middle, too long and nobody can bite it.
##
## What has been in there has its seconds in the clerk's `made`, as {id, how, warm}. Who wants it how is Guest.warm, and
## they say so with the rest. It is no clue to what they are: those whom heat would kill never ask for it, and that is all.

const FROM := 2
## More on the price, for what was warmed the way it should be.
const EXTRA := 1.0
## So far off is still right, in seconds.
const NEAR := 5.0
## On the counter between the last place and the telephone, its door to the back of the shop: x, and how far that is from
## the counter's end.
const X := 1.37
const BEFORE_END := 0.86


static func place(dm: Shop.Dims) -> PackedFloat64Array:
	return [X, dm.counter + 1.0 - BEFORE_END]


static func stands(n: Night) -> bool:
	return n.rules.warm and n.save.night >= FROM


static func can(id: String) -> bool:
	return Data.WARM.secs.has(id)


static func secs(id: String) -> int:
	return Data.WARM.secs.get(id, 0)


## Whether they say so, and what. The very first one wants it hot, so that there is one to see.
static func plan(n: Night, g: Guest) -> void:
	if not stands(n) or g.folk or g.duty or g.wish or not g.need in Data.WARM.needs or n.quirks and not Orders.PLAIN.has(n.quirks.of(g)):
		return
	var luck := RandomNumberGenerator.new()
	luck.seed = hash([g.seed, g.id, "warm"])
	var never: bool = Data.WARM.never.has(g.species)
	if n.save.taught.has("hot-asked") or never or not can(g.want().item):
		if luck.randf() > 0.55:
			return
		g.warm = "cold" if never or luck.randf() < 0.4 else "hot"
	else:
		g.warm = "hot"
	var all: Array = Data.WARM.words[g.warm]
	g.line = "%s %s" % [g.line, all[luck.randi() % all.size()]]


## What they say when it was something else they meant.
static func again(g: Guest) -> String:
	return " " + Data.WARM.again[g.warm] if g.warm else ""


static func right(g: Guest, m: Dictionary) -> bool:
	return _fault(g, m.id, m) == ""


static func _fault(g: Guest, id: String, m: Dictionary) -> String:
	if not g.warm or not can(id):
		return ""
	var s: float = m.get("warm", 0.0)
	if g.warm == "cold":
		return "steams" if s > 0.0 else ""
	if s <= 0.0:
		return "fridge"
	return "short" if s < secs(id) - NEAR else "long" if s > secs(id) + NEAR else ""


## How it was made, and how warm it is.
static func judge(g: Guest, id: String, m: Dictionary, how: Dictionary) -> Dictionary:
	if not g.warm or not can(id):
		return how
	var f := _fault(g, id, m)
	if not f:
		return how if how.grade else {"grade": "right", "faults": []}
	var out := how.duplicate()
	out.faults = [Data.WARM.faults[f]] + how.faults
	out.grade = "wrong" if how.grade in ["nearly", "wrong"] or f == "long" else "nearly"
	return out


## One of these the clerk holds that could go in, or "": not what is hot already.
static func holds(n: Night) -> String:
	var c := n.clerk
	if not c.hands or c.crate or c.empty:
		return ""
	var id: String = c.hands[-1]
	return id if can(id) and hot(c.made, id) < c.hands.count(id) else ""


static func hot(made: Array[Dictionary], id: String) -> int:
	return made.filter(func(m: Dictionary) -> bool: return m.id == id and m.get("warm", 0.0) > 0.0).size()


## Somebody is waiting for something hot and has said so.
static func asked(n: Night) -> bool:
	return n.guests.any(func(g: Guest) -> bool: return g.warm == "hot" and g.state == "waiting" and not g.ready)
