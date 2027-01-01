class_name Unlocks
extends RefCounted
## What can be had for the first time before which night: data/unlocks.json. Four things at most, so that there is time to
## look at each of them. What is not in there has been for sale since the first day.

const MOST := 4


## [{kind, id, name, blurb, sort, price, free}], for the night this save is at. `sort`: food, shelf (to sell), shop or you.
static func of(s: Save) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for id: String in Data.UNLOCKS.get(s.night, []):
		out.append(one(id))
	return out


## By its name in the table: product.ice, fixture.cat, upgrade.mop.1, decor.radio, hat.beanie.
static func one(id: String) -> Dictionary:
	var at := id.split(".")
	var out := {"kind": at[0], "id": at[1], "name": "", "blurb": "", "sort": "shop", "price": 0.0, "free": Data.UNLOCKS_FREE.has(id)}
	match at[0]:
		"product":
			var p := Data.PRODUCTS[at[1]]
			out.merge({"name": p.name, "blurb": p.blurb, "price": p.cost, "sort": "food" if p.keep != "shelf" or p.tags.has("food") or _EATEN.has(p.id) else "shelf"}, true)
		"fixture":
			var f := Data.FIXTURES[at[1]]
			out.merge({"name": f.name, "blurb": f.blurb, "price": f.price, "sort": "food" if Shop.is_machine(f.kind) else "shop"}, true)
		"upgrade":
			var step := Data.UPGRADES[at[1]].steps[int(at[2]) - 1]
			out.merge({"name": step.name, "blurb": step.blurb, "price": step.price, "level": int(at[2])}, true)
		"decor":
			var d := Data.DECOR[at[1]]
			out.merge({"name": d.name, "blurb": d.blurb, "price": d.price}, true)
		_:
			var it: Dictionary = Wardrobe.parts()[at[0]].of[at[1]]
			out.merge({"kind": "look", "part": at[0], "name": it.name, "blurb": it.get("blurb", ""), "price": float(it.get("price", 0)), "sort": "you"}, true)
	return out


## Shelf goods that somebody puts in their mouth. Plant food is not for people, whatever the plant says.
const _EATEN: Array[String] = ["crisps", "biscuits", "chocolate", "fizz", "pickles"]


## Things that come with the job: they are simply there one day. Returns what was put up just now.
static func give(s: Save) -> Array[String]:
	var out: Array[String] = []
	for id: String in Data.UNLOCKS_FREE:
		var kind := id.get_slice(".", 1)
		if s.night < Data.FIXTURES[kind].night or s.taught.has("free-" + kind):
			continue
		s.taught.append("free-" + kind)
		if Shop.count(s, kind) or s.stored.get(kind, 0):
			continue
		var at := _room(s, kind)
		s.stored[kind] = 1
		if at and Daytime.fetch(s, kind, at.x, at.z, at.rot):
			out.append(kind)
	return out


## Near the counter if there is room.
static func _room(s: Save, kind: String) -> Dictionary:
	for at: Array in [[1, 0], [2, 0], [5, 0], [6, 0]]:
		if not Shop.place_problem(s, kind, at[0], at[1], 0):
			return {"x": at[0], "z": at[1], "rot": 0}
	return Daytime.auto_place(s, kind)
