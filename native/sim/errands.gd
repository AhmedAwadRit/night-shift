class_name Errands
extends RefCounted
## What will be asked for tonight and is nowhere in the shop, what it costs to put each of them right (somewhere to stand,
## and a box of it), and doing that. The day's panel prints it; the game runs it when "put_right" comes out of the panel.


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


## [{id, cost, holder (what has to be bought for it to stand on, or ""), place, box, room (false: there is none)}], the
## cheapest first. Each is what it costs once those before it have been done.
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
	var o := {"id": id, "cost": 0.0, "holder": "", "place": 0.0, "box": 0.0, "room": true}
	var had := s.money
	if not Shop.is_stocked(s, id):
		if not Daytime.free_place(s, id):
			o.holder = holder
		if not Daytime.put_out(s, id):
			o.room = false
			return o
	o.place = snappedf(had - s.money, 0.01)
	if s.finite and not Shop.is_machine(holder) and not Stockroom.shelves(s, id).out and not Stockroom.has(s, id) and not s.ordered.get(id, 0):
		Stockroom.order(s, {id: 1})
	o.cost = snappedf(had - s.money, 0.01)
	o.box = o.cost - o.place
	return o
