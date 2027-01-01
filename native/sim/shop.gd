class_name Shop
extends RefCounted
## The building and what is in it: sizes, shelves, stock, and who trusts you. The save itself is
## in save.gd; these are the questions everybody asks of it.

const START_MONEY := 40.0
const SPOT_X := 2.55
const DOOR := {"x": 4.2, "half": 0.8}
## Where the stockroom door is, east to west.
const STOCK_X := 0.35
const TRUST_STEPS: Array[float] = [2.0, 4.0, 7.0]


class Dims:
	var w: int
	var d: int
	## Counter length in tiles, starting at z = 1.
	var counter: int
	## Places to stand at it.
	var spots: int


class Size:
	var w: int
	var d: int

	func _init(w_: int, d_: int) -> void:
		w = w_
		d = d_


static func new_save(seed_ := 1) -> Save:
	var s := Save.new()
	s.fixtures = [
		Placed.new(1, "coffee", 0, 0, 0, [SlotState.new("coffee", 1)]),
		Placed.new(2, "fridge", 7, 0, 0, [SlotState.new("sandwich", 5)]),
		Placed.new(3, "fridge", 8, 0, 0, [SlotState.new("water", 5)]),
		Placed.new(4, "rack", 5, 2, 0, [SlotState.new("socks", 5), SlotState.new("bulb", 5)]),
		Placed.new(5, "rack", 5, 4, 0, [SlotState.new("newspaper", 5), SlotState.new("painkillers", 5)]),
	]
	s.seed = seed_
	return s


# ------------------------------------------------------------- building


static func dims(s: Save) -> Dims:
	var r: int = s.up.get("room", 0)
	var o := Dims.new()
	o.w = 11 if r >= 1 else 9
	o.d = 10 if r >= 2 else 8
	o.counter = o.d - 3
	o.spots = 4 if o.d >= 10 else 3
	return o


static func spot_z(i: int, dm: Dims) -> float:
	return 1.8 + float(i * (dm.counter - 2)) / maxi(1, dm.spots - 1)


## Where the stockroom door is, north to south.
static func stock_z(d: int) -> float:
	return d - 0.85


static func footprint(kind: String, rot: int) -> Size:
	var f := Data.FIXTURES[kind]
	return Size.new(f.d, f.w) if rot % 2 else Size.new(f.w, f.d)


## Tile that each product place opens onto, in the same order as its slots. x is x, y is z.
static func slot_tiles(p: Placed) -> Array[Vector2i]:
	var f := Data.FIXTURES[p.kind]
	var out: Array[Vector2i] = []
	for i in f.slots:
		if f.w == 1:
			out.append(Vector2i(p.x, p.z))
		elif p.rot == 0:
			out.append(Vector2i(p.x + i, p.z))
		elif p.rot == 2:
			out.append(Vector2i(p.x + f.w - 1 - i, p.z))
		elif p.rot == 1:
			out.append(Vector2i(p.x, p.z + f.w - 1 - i))
		else:
			out.append(Vector2i(p.x, p.z + i))
	return out


static func backbar_z(i: int) -> float:
	return 1.6 + i * 1.12


static func all_slots(s: Save) -> Array[SlotRef]:
	var out: Array[SlotRef] = []
	for f in s.fixtures:
		var tiles := slot_tiles(f)
		for i in tiles.size():
			out.append(SlotRef.new(f.uid, i, f.slots[i], f.kind, tiles[i].x + 0.5, tiles[i].y + 0.5))
	for i in s.backbar.size():
		out.append(SlotRef.new(-1, i, s.backbar[i], "backbar", 0.12, backbar_z(i)))
	return out


## 1 = blocked for everyone, 2 = staff only.
static func build_grid(s: Save, skip := -1) -> Nav.Grid:
	var dm := dims(s)
	var g := Nav.Grid.new(dm.w, dm.d)
	for z in dm.d:
		g.put(0, z, 2)
	for i in dm.counter:
		g.put(1, 1 + i, 1)
	g.put(1, dm.d - 2, 2)
	g.put(1, dm.d - 1, 2)
	if s.up.get("flap", 0):
		g.put(1, 1, 2)
	for f in s.fixtures:
		if f.uid == skip or Data.FIXTURES[f.kind].flat:
			continue
		var fp := footprint(f.kind, f.rot)
		for z in fp.d:
			for x in fp.w:
				g.put(f.x + x, f.z + z, 1)
	return g


## Why a fixture cannot go somewhere, or nothing if it can:
## outside, taken, door, counter, blocks or buries.
static func place_problem(s: Save, kind: String, x: int, z: int, rot: int, skip := -1) -> String:
	var dm := dims(s)
	var w := dm.w
	var d := dm.d
	var fp := footprint(kind, rot)
	if x < 0 or z < 0 or x + fp.w > w or z + fp.d > d:
		return "outside"
	if Data.FIXTURES[kind].flat:
		return _flat_problem(s, Rect2i(x, z, fp.w, fp.d), skip, dm)
	var g := build_grid(s, skip)
	for tz in range(z, z + fp.d):
		for tx in range(x, x + fp.w):
			if g.cells[tz * w + tx] == 1:
				return "taken"
			# Keep the doorway and the places people stand to be served clear.
			if tz == 0 and tx >= 3 and tx <= 4:
				return "door"
			if tz == 1 and tx == 4:
				return "door"
			if tx == 0 and tz > 0:
				return "counter"
			if tx == 1 and (tz >= d - 2 or (tz == 1 and s.up.get("flap", 0))):
				return "counter"
			if tx == 2:
				for i in dm.spots:
					if floori(spot_z(i, dm)) == tz:
						return "counter"
	for tz in range(z, z + fp.d):
		for tx in range(x, x + fp.w):
			g.cells[tz * w + tx] = 1
	# Everything still has to be reachable.
	var seen := flood(g, 4, 0)
	for i in dm.spots:
		if not seen[floori(spot_z(i, dm)) * w + 2]:
			return "blocks"
	if not seen[2 * w] or not seen[(d - 1) * w]:
		return "blocks"
	for f in s.fixtures:
		if f.uid != skip and _buried(f, seen, w, d):
			return "buries"
	if _buried(Placed.new(-2, kind, x, z, rot), seen, w, d):
		return "buries"
	return ""


## Carpets and mats. Nothing gets stuck on those, so all that counts is what they would cover: another one, or the
## piece of floor that shows who is at the counter.
static func _flat_problem(s: Save, on: Rect2i, skip: int, dm: Dims) -> String:
	if on.position.x < 2:
		return "counter"
	if on.intersects(Rect2i(2, 1, 3, dm.d - 1)):
		return "reads"
	for f in s.fixtures:
		if f.uid != skip and Data.FIXTURES[f.kind].flat:
			var fp := footprint(f.kind, f.rot)
			if on.intersects(Rect2i(f.x, f.z, fp.w, fp.d)):
				return "taken"
	return ""


## Has a product place that nobody can stand next to.
static func _buried(f: Placed, seen: PackedByteArray, w: int, d: int) -> bool:
	for t in slot_tiles(f):
		var i := t.y * w + t.x
		if not ((t.x > 0 and seen[i - 1]) or (t.x + 1 < w and seen[i + 1]) or (t.y > 0 and seen[i - w]) or (t.y + 1 < d and seen[i + w])):
			return true
	return false


## Tiles you can walk to from a start, ignoring who is allowed where.
static func flood(g: Nav.Grid, sx: int, sz: int) -> PackedByteArray:
	var w := g.w
	var seen := PackedByteArray()
	seen.resize(g.cells.size())
	var q: PackedInt32Array = [sz * w + sx]
	seen[q[0]] = 1
	while q:
		var at := q[-1]
		q.resize(q.size() - 1)
		var x := at % w
		if x + 1 < w and not seen[at + 1] and g.cells[at + 1] != 1:
			seen[at + 1] = 1
			q.append(at + 1)
		if x > 0 and not seen[at - 1] and g.cells[at - 1] != 1:
			seen[at - 1] = 1
			q.append(at - 1)
		if at + w < seen.size() and not seen[at + w] and g.cells[at + w] != 1:
			seen[at + w] = 1
			q.append(at + w)
		if at >= w and not seen[at - w] and g.cells[at - w] != 1:
			seen[at - w] = 1
			q.append(at - w)
	return seen


## Ceiling tube positions for a shop of this size, each [x, z]. The near column stands off from
## the counter so its own reflection never lands on the people being served.
static func tube_spots(w: int, d: int) -> Array[PackedFloat64Array]:
	var out: Array[PackedFloat64Array] = []
	for j in 2:
		for x: float in ([3.0, 6.1, 9.2] if w > 10 else [3.0, 7.1]):
			out.append(PackedFloat64Array([x, ((j + 0.5) / 2.0) * d]))
	return out


# ------------------------------------------------------------- stock


static func cap_of(s: Save, kind: String) -> int:
	if kind == "coffee":
		return 2 if s.up.get("brew", 0) else 1
	if is_machine(kind):
		return 3
	var deep: int = s.up.get("deep", 0)
	if kind == "backbar":
		return 6 if deep else 5
	return Data.FIXTURES[kind].cap if deep else mini(5, Data.FIXTURES[kind].cap)


static func keeps_in(kind: String, id: String) -> bool:
	return Data.PRODUCTS[id].keep == "shelf" if kind == "backbar" else Data.FIXTURES[kind].keep.has(Data.PRODUCTS[id].keep)


static func is_stocked(s: Save, id: String) -> bool:
	for r in all_slots(s):
		if r.state.product == id:
			return true
	return false


## Makes its own, and is never delivered to.
static func is_machine(kind: String) -> bool:
	return makes(kind) != ""


## What comes out of it, or "".
static func makes(kind: String) -> String:
	return {"coffee": "coffee", "grill": "hotdog", "deli": "sandwich", "noodles": "noodles", "slush": "slush", "waffle": "waffle", "microwave": "meal"}.get(kind, "")


## What a full delivery would cost right now.
static func delivery_cost(s: Save) -> float:
	var c := 0.0
	for r in all_slots(s):
		if r.state.product and not is_machine(r.kind):
			c += maxi(0, cap_of(s, r.kind) - r.state.qty) * Data.PRODUCTS[r.state.product].cost
	return c


## Fill the shelves, as far as the money goes. Returns what was spent.
static func deliver(s: Save) -> float:
	var spent := 0.0
	var shelves: Array[SlotRef] = []
	for r in all_slots(s):
		if not r.state.product:
			continue
		if is_machine(r.kind):
			r.state.qty = cap_of(s, r.kind)
		else:
			shelves.append(r)
	# One of everything before two of anything.
	for q in range(1, 9):
		for r in shelves:
			if r.state.qty >= q or cap_of(s, r.kind) < q:
				continue
			var c := Data.PRODUCTS[r.state.product].cost
			if s.money - spent < c:
				continue
			r.state.qty += 1
			spent += c
	s.money -= spent
	return spent


## Put a product in a place, or "" to clear it. What was there goes back at cost, or behind the curtain where goods are
## counted.
static func assign(s: Save, r: SlotRef, id: String) -> void:
	if r.state.product == id:
		return
	if r.state.product and not is_machine(r.kind):
		if s.finite:
			Stockroom.put(s, r.state.product, r.state.qty)
		else:
			s.money += r.state.qty * Data.PRODUCTS[r.state.product].cost
	r.state.product = id
	r.state.qty = cap_of(s, r.kind) if id and is_machine(r.kind) else 0


static func charm(s: Save) -> float:
	var n: Dictionary[String, int] = {}
	var c := 0.0
	for f in s.fixtures:
		var v := Data.FIXTURES[f.kind].charm
		if not v:
			continue
		n[f.kind] = n.get(f.kind, 0) + 1
		# A second rubber plant is not twice as charming.
		c += v / n[f.kind]
	for hook in s.hung:
		c += Data.DECOR[s.hung[hook]].charm
	return c


static func count(s: Save, kind: String) -> int:
	var n := 0
	for f in s.fixtures:
		n += int(f.kind == kind)
	return n


# ------------------------------------------------------------- people


static func trust_level(s: Save, sp: String) -> int:
	var t: float = s.trust.get(sp, 0.0)
	return 3 if t >= TRUST_STEPS[2] else 2 if t >= TRUST_STEPS[1] else 1 if t >= TRUST_STEPS[0] else 0


## Whether this regular has handed back what it found.
static func has(s: Save, sp: String) -> bool:
	return s.found.has(sp)


static func learned_key(sp: String, need: String) -> String:
	return sp + "." + need


## Products the timetable will call for tonight, and that the supplier has.
## `all_of_them`: also by those the browser version has never met.
static func wanted_by(night: int, all_of_them := false) -> Array[String]:
	var out: Array[String] = []
	for sp in Data.SPECIES_IDS + Data.NEWCOMERS if all_of_them else Data.SPECIES_IDS:
		if Data.SPECIES[sp].night > night:
			continue
		for need in Routes.needs_of(sp, night):
			var item := Data.SPECIES[sp].wants[need].item
			if not out.has(item):
				out.append(item)
	return out


static func missing_stock(s: Save) -> Array[String]:
	return wanted_by(s.night, s.finite).filter(func(p: String) -> bool: return not is_stocked(s, p))
