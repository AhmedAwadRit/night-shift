class_name Handmade
extends RefCounted
## What the clerk makes by hand, seen from the rules of the night: who wants it how, whether it came out that way, and
## how somebody makes it who never gets it wrong. The work itself is in native/prep.

## What somebody's words could mean, for each thing that is made by hand: the needs it is an answer to.
static var _for: Dictionary[String, Array] = {}
## What one made while they watch brings on top of one out of the fridge.
const FRESH := {"sandwich": 1.0}


## Each has its work in prep/<id>.gd and what one works with in prep/<id>_bench.gd.
const KINDS: Array[String] = ["coffee", "hotdog", "sandwich", "noodles", "slush", "waffle", "meal"]
const _TITLES := {"hotdog": "Hot dog", "sandwich": "Sandwich", "noodles": "Noodles", "slush": "Slush", "waffle": "Waffle", "meal": "Hot meal"}


static func makes(id: String) -> bool:
	return KINDS.has(id)


static func _work(id: String) -> GDScript:
	return load("res://prep/%s.gd" % id)


## The word for it when it is made here.
static func word(id: String) -> String:
	return _TITLES[id].to_lower() if id in ["sandwich", "noodles"] else Data.PRODUCTS[id].name.to_lower()


## Somebody at work on it. `by_itself`: with the better machine.
static func prep(id: String, order: Dictionary, by_itself := false) -> Prep:
	return _work(id).new(order, by_itself)


static func said(id: String, order: Dictionary) -> String:
	return _work(id).call("said", order)


## What it says at the top of the slip.
static func title(id: String, order: Dictionary) -> String:
	return _TITLES[id] if _TITLES.has(id) else CoffeePrep.said(order).get_slice(",", 0) if order else "Coffee"


## What of this somebody has a way of taking, or "". Whoever is not what they seem says what people say, so that a
## machine is no way round looking at the floor; people only order what they want.
static func of(g: Guest) -> String:
	if g.wish:
		return g.wish.item if makes(g.wish.item) else ""
	return _would(g, false) if g.order_for == "?" else g.order_for


## The same before anybody has been asked. `board`: somebody makes sandwiches here; else they come out of the fridge and
## there is nothing to say about them.
static func _would(g: Guest, board: bool) -> String:
	var item := g.want().item
	if makes(item):
		return item if item != "sandwich" or board else ""
	if g.species != "person":
		if board and _needs("sandwich").has(g.need):
			return "sandwich"
		for id: String in ["coffee", "hotdog"]:
			if _needs(id).has(g.need):
				return id
	return ""


static func _needs(id: String) -> Array:
	if not _for.has(id):
		var out := []
		for sp: String in Data.SPECIES:
			for need: String in Data.SPECIES[sp].wants:
				if Data.SPECIES[sp].wants[need].item == id and not out.has(need):
					out.append(need)
		_for[id] = out
	return _for[id]


## How they take it. Their own luck, so that nothing else of the night changes. `plain`: on the first night.
static func order(g: Guest, plain: bool, board := false) -> Dictionary:
	var id := g.wish.item if g.wish and makes(g.wish.item) else "" if g.wish else _would(g, board)
	g.order_for = id
	if not id:
		return {}
	var luck := RandomNumberGenerator.new()
	luck.seed = g.seed * 7919 + 13
	return _work(id).call("ask", luck, plain)


## Something made, perhaps for somebody else, held against what this one asked for.
static func judge(id: String, asked: Dictionary, how: Dictionary) -> Dictionary:
	if not asked or not how:
		return {"grade": "right", "faults": [] as Array[String], "made": how.get("made", {})}
	var p := prep(id, asked)
	p.made = (how.made as Dictionary).duplicate()
	p.made.erase("odd")
	return p.done()


## Made the way it was asked for, as the better machine and a steady hand would.
static func rightly(id: String, asked: Dictionary) -> Dictionary:
	var p := prep(id, asked, true)
	for i in 60 * 30:
		if p.finished:
			break
		if not p.held:
			var next := p.next()
			if next:
				p.press(next)
		p.tick(1.0 / 60.0)
	return p.done()
