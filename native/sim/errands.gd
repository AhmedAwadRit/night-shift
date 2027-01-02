class_name Errands
extends RefCounted
## What will be asked for tonight and is nowhere in the shop, what it costs to put each of them right (somewhere to stand,
## and a box of it), and doing that. The day's panel prints it; the game runs it when "put_right" comes out of the panel.
##
## Furniture is the last thing to be bought: first an empty place will do, then one where something stands that is out
## somewhere else as well, or that nobody will ask for tonight.


## Not out anywhere, or out and with not one left, behind the curtain or on its way.
static func missing(s: Save) -> Array[String]:
	var out: Array[String] = []
	for id in Shop.missing_stock(s):
		if Data.PRODUCTS.has(id):
			out.append(id)
	if s.finite:
		var wanted := Shop.wanted_by(s.night, true)
		for id in Stockroom.gone(s):
			if wanted.has(id) and not out.has(id):
				out.append(id)
	return out


## [{id, cost, holder (what has to be bought for it to stand on, or ""), instead (what makes room for it, or ""), place,
## box, room (false: there is none)}], the cheapest first. Each is what it costs once those before it have been done.
static func of(s: Save) -> Array[Dictionary]:
	var todo := missing(s)
	if not todo:
		return []
	var alone := {}
	for id in todo:
		alone[id] = _do(_rich(s), id).cost
	todo.sort_custom(func(a: String, b: String) -> bool: return alone[a] < alone[b])
	var on := _rich(s)
	var out: Array[Dictionary] = []
	for id in todo:
		out.append(_do(on, id))
	return out


## Puts them right as far as the money goes, and never by halves: no empty shelf without the box for it. Returns which.
static func run(s: Save, ids: Array) -> Array[String]:
	var done: Array[String] = []
	for e in of(s):
		if not ids.has(e.id):
			continue
		# What it costs now, with whatever has been bought for the others.
		var now := _do(_rich(s), e.id)
		if now.room and now.cost <= s.money + 0.001:
			_do(s, e.id)
			done.append(e.id)
	return done


## The same on paper: {n, cost} of what there is money for.
static func afford(s: Save) -> Dictionary:
	var on := Save.from_data(s.to_data())
	var n := run(on, missing(on)).size()
	return {"n": n, "cost": s.money - on.money}


static func _rich(s: Save) -> Save:
	var on := Save.from_data(s.to_data())
	on.money = 1e6
	return on


static func _do(s: Save, id: String) -> Dictionary:
	var holder := Daytime.holder_for(id)
	var o := {"id": id, "cost": 0.0, "holder": "", "instead": "", "place": 0.0, "box": 0.0, "room": true}
	var had := s.money
	if not Shop.is_stocked(s, id):
		var at: SlotRef = null if Daytime.free_place(s, id) else _makes_room(s, id)
		if at:
			o.instead = at.state.product
			Shop.assign(s, at, id)
		else:
			if not Daytime.free_place(s, id):
				o.holder = holder
			if not Daytime.put_out(s, id):
				o.room = false
				return o
	o.place = snappedf(had - s.money, 0.01)
	if s.finite and not Shop.is_machine(holder) and not Stockroom.shelves(s, id).out and not Stockroom.has(s, id) and not s.ordered.get(id, 0) and not s.loose.get(id, 0):
		Stockroom.order(s, {id: 1})
	o.cost = snappedf(had - s.money, 0.01)
	o.box = o.cost - o.place
	return o


## The place whose goods are missed least, where this could stand: they are out somewhere else too, or nobody will ask for
## them tonight. What people only take in passing goes last. Null if everything there is wanted.
static func _makes_room(s: Save, id: String) -> SlotRef:
	if not s.finite:
		return null
	var need := Shop.wanted_by(s.night, true)
	var often := {}
	for r in Shop.all_slots(s):
		often[r.state.product] = often.get(r.state.product, 0) + 1
	var best: SlotRef = null
	var least := INF
	for r in Shop.all_slots(s):
		var there := r.state.product
		if not there or Shop.is_machine(r.kind) or not Shop.keeps_in(r.kind, id) or need.has(there) and often[there] < 2:
			continue
		var missed := float(r.state.qty) + (20.0 if often[there] < 2 else 0.0) + (20.0 if Data.IMPULSE.has(there) else 0.0)
		if missed < least:
			least = missed
			best = r
	return best


## What all of that comes to, in a sentence or two: what is bought, and what moves for it.
static func in_words(todo: Array[Dictionary]) -> String:
	var buys: Array[String] = []
	var boxes := 0
	var moved: Array[String] = []
	var holders := {}
	for e in todo:
		if e.holder:
			holders[e.holder] = holders.get(e.holder, 0) + 1
		if e.box:
			boxes += 1
		if e.instead and not moved.has(e.instead):
			moved.append(e.instead)
	for k: String in holders:
		var what := Data.FIXTURES[k].name.to_lower()
		buys.append("%s %s" % ["an" if what[0] in "aeiou" else "a", what] if holders[k] == 1 else "%d %ss" % [holders[k], what])
	if boxes:
		buys.append("a box of %d" % Stockroom.BOX if boxes == 1 else "%d boxes of %d" % [boxes, Stockroom.BOX])
	var out := ""
	if buys:
		out = "That buys %s." % _and(buys)
	if moved:
		var names := moved.map(func(id: String) -> String: return Data.PRODUCTS[id].name.to_lower())
		out += (" " if out else "") + "The %s behind the curtain to make room." % (_and(names) + (" goes" if names.size() == 1 else " go"))
	return out if out else "There is some behind the curtain. It only has to go out."


static func _and(words: Array) -> String:
	return words[0] if words.size() == 1 else ", ".join(words.slice(0, -1)) + " and " + words[-1]
