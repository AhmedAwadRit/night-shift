class_name Daytime
extends RefCounted
## What happens between six in the morning and ten at night: buying, moving, choosing.
## src/sim/day.ts in the browser version. The interface has the name Day.

## Nobody is left without change in the till.
const FLOAT := 20.0


class Forecast:
	var buses: Array[Routes.BusPlan]
	## {species, n}, most first.
	var who: Array[Dictionary] = []
	var people := 0
	## How many more will come on foot. No timetable says so.
	var on_foot := 0


## Same number, same buses: the board outside is printed before the doors open.
static func night_seed(s: Save) -> int:
	return s.seed * 31 + s.night * 977


static func forecast(s: Save) -> Forecast:
	var f := Forecast.new()
	f.buses = Routes.plan_night(s.night, Rng.new(night_seed(s)), func(sp: String) -> int: return Shop.trust_level(s, sp))
	f.on_foot = Footfall.plan(s.night, f.buses, Night.foot_rng(night_seed(s)), func(sp: String) -> int: return Shop.trust_level(s, sp)).size()
	var n: Dictionary[String, int] = {}
	for b in f.buses:
		for p in b.pax:
			n[p.species] = n.get(p.species, 0) + 1
			f.people += 1
	# Whoever is equal stays in the order they turn up.
	for sp in n:
		var at := f.who.size()
		while at and f.who[at - 1].n < n[sp]:
			at -= 1
		f.who.insert(at, {"species": sp, "n": n[sp]})
	return f


## First free position for something, trying the east side first: {x, z, rot}, or nothing.
static func auto_place(s: Save, kind: String) -> Dictionary:
	var dm := Shop.dims(s)
	if kind == "mat" and not Shop.place_problem(s, kind, 3, 0, 0):
		return {"x": 3, "z": 0, "rot": 0}
	var rows := [0, 1, 2, 3, 4, 5, 6, 7] if kind == "fridge" else [6, 4, 2, 7, 5, 3, 1, 0, 8, 9]
	for x: int in [5, 7, 6, 8, 9, 10, 4, 3, 2]:
		for z: int in rows:
			if x < dm.w and z < dm.d and not Shop.place_problem(s, kind, x, z, 0):
				return {"x": x, "z": z, "rot": 0}
	return {}


## Pay for something and stand it there. Null if it cannot be done.
static func place(s: Save, kind: String, x: int, z: int, rot: int) -> Placed:
	var f := Data.FIXTURES[kind]
	if s.money < f.price or Shop.place_problem(s, kind, x, z, rot):
		return null
	s.money -= f.price
	var p := Placed.new(s.next_uid, kind, x, z, rot)
	s.next_uid += 1
	for i in f.slots:
		p.slots.append(SlotState.new())
	# Machines only make the one thing.
	if Shop.is_machine(kind):
		p.slots[0] = SlotState.new(Shop.makes(kind), 1 if kind == "coffee" else 3)
	s.fixtures.append(p)
	return p


static func buy_fixture(s: Save, kind: String) -> Placed:
	if s.money < Data.FIXTURES[kind].price:
		return null
	var at := auto_place(s, kind)
	return place(s, kind, at.x, at.z, at.rot) if at else null


# ------------------------------------------------------------- what isn't in use, and taking things back


## Into the stockroom with it. What was on it goes back at cost.
static func store_fixture(s: Save, uid: int) -> bool:
	var f := _find(s, uid)
	if not f:
		return false
	# Sold and bought again at once: only the goods' money stays.
	sell_fixture(s, uid)
	s.money -= Data.FIXTURES[f.kind].price
	s.stored[f.kind] = s.stored.get(f.kind, 0) + 1
	return true


## Out of the stockroom and into the shop. Null if there is none or it can't stand there.
static func fetch(s: Save, kind: String, x: int, z: int, rot: int) -> Placed:
	if not s.stored.get(kind, 0):
		return null
	var price := Data.FIXTURES[kind].price
	s.money += price
	var p := place(s, kind, x, z, rot)
	if not p:
		s.money -= price
		return null
	s.stored[kind] -= 1
	if not s.stored[kind]:
		s.stored.erase(kind)
	return p


## Everything buying and arranging can change, so that the last step can be taken back.
const ARRANGED: Array[String] = ["money", "fixtures", "backbar", "up", "style", "nextUid", "stored", "hung", "owned", "look", "stock", "ordered", "owed"]


static func mark(s: Save) -> Dictionary:
	var d := s.to_data()
	var out := {}
	for k in ARRANGED:
		out[k] = d.get(k)
	return out


## As it was then. Everything else that has happened since stays.
static func back_to(s: Save, was: Dictionary) -> void:
	var d := s.to_data()
	for k in ARRANGED:
		if was[k] == null:
			d.erase(k)
		else:
			d[k] = was[k]
	var t := Save.from_data(d)
	s.money = t.money
	s.fixtures = t.fixtures
	s.backbar = t.backbar
	s.up = t.up
	s.style = t.style
	s.next_uid = t.next_uid
	s.stored = t.stored
	s.hung = t.hung
	s.owned = t.owned
	s.look = t.look
	s.stock = t.stock
	s.ordered = t.ordered
	s.owed = t.owed


# ------------------------------------------------------------- a night that is lost

## The save as it was before a night that somebody did not get through, except for what they have learned from it.
## `was`: to_data() of that time.
static func rewind(s: Save, was: Dictionary) -> Save:
	var t := Save.from_data(was)
	for k: String in ["learned", "burned", "met"]:
		t.get(k).assign(s.get(k))
	# What somebody gave them that night they will be given again.
	var given: Array = Data.DECOR.values().map(func(d: Variant) -> String: return d.has)
	t.taught.assign(s.taught.filter(func(id: String) -> bool: return t.taught.has(id) or not given.has(id)))
	return t


# ------------------------------------------------------------- small things


## Paid for, or given.
static func has_decor(s: Save, id: String) -> bool:
	var d := Data.DECOR[id]
	return s.taught.has(d.has) if d.has else s.owned.has("decor." + id)


## Hang it, paying for it the first time. "" puts back what was there when you came. Each thing exists once.
static func hang(s: Save, hook: String, id: String) -> bool:
	if not id:
		return s.hung.erase(hook)
	var d := Data.DECOR[id]
	if d.takes != Data.HOOKS[hook].takes or hook.begins_with("poster_") and int(hook) < s.backbar.size():
		return false
	if not has_decor(s, id):
		if d.has or d.night > s.night or s.money < d.price:
			return false
		s.money -= d.price
		s.owned.append("decor." + id)
	for k: String in s.hung.keys():
		if s.hung[k] == id:
			s.hung.erase(k)
	s.hung[hook] = id
	return true


static func _find(s: Save, uid: int) -> Placed:
	for f in s.fixtures:
		if f.uid == uid:
			return f
	return null


## Everything goes back for what it cost. Changing your mind should be free.
static func sell_fixture(s: Save, uid: int) -> float:
	var f := _find(s, uid)
	if not f:
		return 0.0
	var back := Data.FIXTURES[f.kind].price
	if not Shop.is_machine(f.kind):
		for q in f.slots:
			if q.product and s.finite:
				Stockroom.put(s, q.product, q.qty)
			elif q.product:
				back += q.qty * Data.PRODUCTS[q.product].cost
	s.fixtures.erase(f)
	s.money += back
	return back


static func move_fixture(s: Save, uid: int, x: int, z: int, rot: int) -> bool:
	var f := _find(s, uid)
	if not f or Shop.place_problem(s, f.kind, x, z, rot, uid):
		return false
	f.x = x
	f.z = z
	f.rot = rot
	return true


## After the walls move, shift anything left standing in the way.
static func settle(s: Save) -> void:
	for f: Placed in s.fixtures.duplicate():
		if not Shop.place_problem(s, f.kind, f.x, f.z, f.rot, f.uid):
			continue
		var dm := Shop.dims(s)
		var best := {}
		var bd := 1e9
		for rot: int in [f.rot, (f.rot + 1) % 4]:
			for z in dm.d:
				for x in dm.w:
					var q := JsMath.hypot(x - f.x, z - f.z) + (0.0 if rot == f.rot else 1.5)
					if q < bd and not Shop.place_problem(s, f.kind, x, z, rot, f.uid):
						bd = q
						best = {"x": x, "z": z, "rot": rot}
		if best:
			f.x = best.x
			f.z = best.z
			f.rot = best.rot
		else:
			sell_fixture(s, f.uid)


static func buy_upgrade(s: Save, id: String) -> bool:
	var lv: int = s.up.get(id, 0)
	if lv >= Data.UPGRADES[id].steps.size():
		return false
	var step := Data.UPGRADES[id].steps[lv]
	if s.money < step.price or step.night > s.night:
		return false
	s.money -= step.price
	s.up[id] = lv + 1
	if id == "backbar":
		s.backbar.append(SlotState.new())
	if id == "floor":
		# Lay it straight away. It can be changed for another of the same quality.
		for f in Data.FLOORS:
			if f.tier == lv + 1:
				s.style.floor = f.kind
				s.style.floor_pal = 0
				break
	if id == "room" or id == "flap":
		settle(s)
	return true


## An empty place where this could go, or null.
static func free_place(s: Save, id: String) -> SlotRef:
	for r in Shop.all_slots(s):
		if not r.state.product and Shop.keeps_in(r.kind, id):
			return r
	return null


## The cheapest thing that would hold it.
static func holder_for(id: String) -> String:
	var keep := Data.PRODUCTS[id].keep
	if keep == "shelf":
		return "stand"
	return keep if Data.FIXTURES.has(keep) else Data.FIXTURES.keys().filter(func(k: String) -> bool: return Data.FIXTURES[k].keep.has(keep))[0]


## Put a product out, buying somewhere to keep it if there is nowhere.
## {ref, bought}, where bought may be null, or nothing if it could not be done.
static func put_out(s: Save, id: String) -> Dictionary:
	var ref := free_place(s, id)
	var bought: Placed = null
	if not ref:
		bought = buy_fixture(s, holder_for(id))
		if not bought:
			return {}
		ref = free_place(s, id)
		if not ref:
			# A machine comes with its one place taken.
			for r in Shop.all_slots(s):
				if r.uid == bought.uid:
					ref = r
					break
	Shop.assign(s, ref, id)
	return {"ref": ref, "bought": bought}


# ------------------------------------------------------------- not enough money

## The most Odete puts into the till at a time.
const LENDS := 60.0


## What it would cost to have everything that will be asked for tonight: a box of whatever is nowhere, and something to
## put it on where there is no room.
static func need(s: Save) -> float:
	var sum := 0.0
	var short := {}
	for id in Shop.missing_stock(s):
		if not Data.PRODUCTS[id]:
			continue
		if not free_place(s, id):
			short[holder_for(id)] = short.get(holder_for(id), 0) + 1
		if not Shop.is_machine(holder_for(id)) and not Stockroom.has(s, id) and not s.ordered.get(id, 0):
			sum += Stockroom.box_price(id)
	for id in Stockroom.gone(s):
		if Shop.wanted_by(s.night, true).has(id):
			sum += Stockroom.box_price(id)
	for kind: String in short:
		sum += Data.FIXTURES[kind].price * ceilf(float(short[kind]) / Data.FIXTURES[kind].slots)
	return sum


## What she would lend now: nothing to somebody who can manage, or who still owes her.
static func lends(s: Save) -> float:
	var short := need(s) - s.money
	return minf(LENDS, ceilf(short / 5.0) * 5.0) if short > 0.01 and s.owed <= 0.0 else 0.0


static func borrow(s: Save) -> float:
	var sum := lends(s)
	s.money += sum
	s.owed += sum
	return sum


## In the morning she takes back half of what is in the till over twenty, until they are even. Returns how much that was.
static func pay_back(s: Save) -> float:
	var sum := minf(s.owed, maxf(0.0, floorf((s.money - FLOAT) * 0.5)))
	s.money -= sum
	s.owed -= sum
	return sum


static func top_up(s: Save) -> bool:
	if s.money >= 12.0:
		return false
	s.money = FLOAT
	return true


# ------------------------------------------------------------- what is new

## Everything that can be had for the first time today, by name.
static func news(s: Save) -> Array[String]:
	var out: Array[String] = []
	for o in Unlocks.of(s):
		out.append(o.name)
	return out
