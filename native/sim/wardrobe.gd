class_name Wardrobe
extends RefCounted
## What the clerk can wear and what it costs: data/looks.json. What is worn is in the save's `look`, by part, and only
## where it differs from how the clerk was when you came; what has been paid for is in `owned`, as "hat.cap".
## The colour of something is under its part's name with _colour behind it.

## How each of them comes: put on together with the body by whoever has chosen nothing else for it yet, and for nothing.
const USUAL := {"man": {"hair": "short", "face": "plain"}, "woman": {"hair": "bob", "face": "lashes"}}

static var _book := {}


static func book() -> Dictionary:
	if not _book:
		const AT := "res://data/looks.json"
		_book = (load(AT) as JSON).data if ResourceLoader.exists(AT) else {"PARTS": {}, "COLOURS": {}}
		for night: int in Data.UNLOCKS:
			for id: String in Data.UNLOCKS[night]:
				var part := id.get_slice(".", 0)
				if (_book.PARTS as Dictionary).has(part):
					_book.PARTS[part].of[id.get_slice(".", 1)].night = night
	return _book


static func parts() -> Dictionary:
	return book().PARTS


static func colours(part: String) -> Array:
	return book().COLOURS.get(part, [])


## "Ginger". Anything that can be dyed or painted has a name for it.
static func colour_name(hex: String) -> String:
	return book().COLOUR_NAMES.get(hex, Data.COLOUR_NAMES.get(hex, ""))


static func first(part: String) -> String:
	return (parts()[part].of as Dictionary).keys()[0]


static func worn(s: Save, part: String) -> String:
	var id: String = str(s.look.get(part, ""))
	return id if (parts()[part].of as Dictionary).has(id) else first(part)


static func colour(s: Save, part: String) -> String:
	var of := colours(part)
	var c: String = str(s.look.get(part + "_colour", ""))
	return c if of.has(c) else own_colour(s, part)


## What a part looks like when nobody has chosen a colour for it: some things have one of their own.
static func own_colour(s: Save, part: String) -> String:
	var of := colours(part)
	return parts()[part].of[worn(s, part)].get("colour", of[0]) if of and parts().has(part) else of[0] if of else ""


static func owns(s: Save, part: String, id: String) -> bool:
	return not parts()[part].of[id].get("price", 0) or s.owned.has("%s.%s" % [part, id])


## Put it on, paying for it the first time. What can't be worn with it comes off.
static func wear(s: Save, part: String, id: String) -> bool:
	if part == "body":
		_be(s, id)
		return true
	var it: Dictionary = parts()[part].of[id]
	if not owns(s, part, id):
		if it.get("night", 1) > s.night or s.money < it.price:
			return false
		s.money -= it.price
		s.owned.append("%s.%s" % [part, id])
	_put(s, part, id)
	for other: String in parts():
		if other != part and _clash(part, id, other, worn(s, other)):
			_put(s, other, _next_best(s, other, part, id))
	return true


static func _be(s: Save, id: String) -> void:
	var was := worn(s, "body")
	if id == was:
		return
	_put(s, "body", id)
	for part: String in USUAL[was]:
		if worn(s, part) == USUAL[was][part]:
			have(s, part, USUAL[id][part])


## This one is yours: how somebody looks on the evening they start is not sold to them.
static func have(s: Save, part: String, id: String) -> void:
	if not owns(s, part, id):
		s.owned.append("%s.%s" % [part, id])
	wear(s, part, id)


static func dye(s: Save, part: String, c: String) -> bool:
	var of := colours(part)
	if not of.has(c):
		return false
	if c == own_colour(s, part):
		s.look.erase(part + "_colour")
	else:
		s.look[part + "_colour"] = c
	return true


static func _put(s: Save, part: String, id: String) -> void:
	if id == first(part):
		s.look.erase(part)
	else:
		s.look[part] = id


static func _clash(a: String, ia: String, b: String, ib: String) -> bool:
	return (parts()[a].of[ia].get("not", []) as Array).has("%s.%s" % [b, ib]) or (parts()[b].of[ib].get("not", []) as Array).has("%s.%s" % [a, ia])


## The first thing of a kind that goes with something else and costs nothing more.
static func _next_best(s: Save, part: String, with: String, id: String) -> String:
	for o: String in parts()[part].of:
		if owns(s, part, o) and not _clash(part, o, with, id):
			return o
	return first(part)
