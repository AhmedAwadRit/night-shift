class_name UiShopStandIn
extends RefCounted
# The browser version's camera, worked out from the pictures behind the gallery, and nights made up to look like them.

const VIEWS := {
	"start": [4.093, 3.838, 8.331], "first": [4.093, 3.838, 8.331], "moth": [3.001, 3.861, 5.414], "busy": [4.678, 4.285, 9.665],
}


class Eye:
	extends RefCounted
	var pos: Vector3
	var f: Vector3
	var r: Vector3
	var u: Vector3
	var px: Vector2
	var k: float

	func _init(size: Vector2, tx: float, tz: float, view: float) -> void:
		var yaw := deg_to_rad(28.0)
		var pitch := deg_to_rad(35.0)
		var d := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch))
		pos = Vector3(tx, 0.6, tz) + d * (view / 2.0 / tan(deg_to_rad(12.0)))
		f = -d
		r = f.cross(Vector3.UP).normalized()
		u = r.cross(f)
		px = size
		k = size.y / 2.0 / tan(deg_to_rad(12.0))

	func see(p: Vector3) -> Vector2:
		var v := p - pos
		var c := v.dot(f)
		return Vector2(px.x / 2.0 + v.dot(r) * k / c, px.y / 2.0 - v.dot(u) * k / c)

	## The place on the floor behind a pixel.
	func floor_at(q: Vector2) -> Vector2:
		var d := f + r * ((q.x - px.x / 2.0) / k) + u * ((px.y / 2.0 - q.y) / k)
		var p := pos - d * (pos.y / d.y)
		return Vector2(p.x, p.z)


static func eye(plate: String, size: Vector2) -> Eye:
	var v: Array = VIEWS[plate]
	return Eye.new(size, v[0], v[1], v[2])


static func shop_on(night: int) -> Save:
	var s := Shop.new_save(7)
	s.night = night
	s.money = 128.5
	s.taught.append_array(["basics", "late", "empty", "wrong", UiTour.KNOWN])
	if night > 4:
		s.up.assign({"room": 2, "basket": 2, "floor": 2, "mop": 1, "deep": 1})
	for sp in Data.SPECIES_IDS:
		if Data.SPECIES[sp].night < night:
			s.met.append(sp)
			s.trust[sp] = 5.0 if Data.SPECIES[sp].night < night - 3 else 2.5
	return s


## The people in a picture, standing where they stand in it. `says` is their words by species: [text, tone].
static func people(n: Night, plate: String, says := {}) -> void:
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tests/ui/standins/plates/%s.json" % plate))
	var e := eye(plate, Vector2(1920, 1080))
	for d: Dictionary in j.guests:
		var g := Guest.new()
		g.id = int(d.id)
		g.species = d.species
		g.state = d.state
		g.need = d.need
		var at := e.floor_at(Vector2(d.feet[0], d.feet[1]))
		g.x = at.x
		g.z = at.y
		if g.state == "waiting":
			for i in n.dm.spots:
				if absf(Shop.spot_z(i, n.dm) - g.z) < 0.6:
					g.spot = i
		var w: Array = says.get(d.species, [d.says.text, d.says.tone] if d.says else [])
		if w:
			g.says = Guest.Says.new(w[0], w[1])
		n.guests.append(g)
	if j.clerk:
		var c := e.floor_at(Vector2(j.clerk.feet[0], j.clerk.feet[1]))
		n.clerk.x = c.x
		n.clerk.z = c.y


## A shop some nights in, with things found out, things that went wrong, and things handed back.
static func lived_in(night: int, back: Array[String] = ["moth", "pigeons"]) -> Save:
	var s := shop_on(night)
	s.money = 128.5
	s.found.assign(back)
	for sp in back:
		s.trust[sp] = 8.0
	for sp in Data.SPECIES_IDS:
		if not s.met.has(sp):
			continue
		var k := 0
		for need: String in Data.SPECIES[sp].wants:
			if k % 3 != 2:
				s.learned.append(Shop.learned_key(sp, need))
			k += 1
	if s.met.has("moth"):
		s.burned.append("moth")
	for i in night - 1:
		s.history.append({"night": i + 1, "served": 6 + i * 2 - i % 3, "total": 7 + i * 2, "takings": 38.5 + i * 21.0 - (i % 2) * 6.5, "goals": [3, 2, 1, 3, 2, 0][i % 6]})
	return s


## The same with money spent in every corner of the shop, and a few things given.
static func bought_from(night: int) -> Save:
	var s := lived_in(night, ["moth", "pigeons", "frost"])
	s.owned.assign(["hat.beanie", "hair.bun", "glasses.half", "decor.ferns", "decor.radio", "decor.flip"])
	s.look.merge({"hat": "beanie", "hair": "bun"}, true)
	s.hung.merge({"poster_0": "ferns", "counter": "radio"}, true)
	s.fixtures.append(Placed.new(30, "rack", 2, 5, 0, [SlotState.new("bulb", 2), SlotState.new("socks", 2)]))
	s.stored.merge({"rug": 1, "bin": 2}, true)
	s.up.merge({"floor": 2, "mop": 1, "basket": 1}, true)
	return s


## What a morning has to show: something to eat, something for the shop, something for the clerk and a tool.
static func unlocked(n := 4) -> Array[Dictionary]:
	var all: Array[Dictionary] = []
	for id: String in ["product.hotdog", "fixture.table", "hat.beanie", "upgrade.mop.1"].slice(0, n):
		all.append(Unlocks.one(id))
	return all


## The card by the clock on a night with this many lines on it.
static func card(ids: Array[String]) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for id in ids:
		out.append({"id": id, "text": Data.HOUSE[id].card, "new": id == ids[-1]})
	return out


static func result(night: int, met := ["moth"]) -> Dictionary:
	var s := lived_in(night)
	var n := Night.new(s, 5)
	var t := n.tally
	t.total = n.plan.reduce(func(a: int, b: Routes.BusPlan) -> int: return a + b.pax.size(), 0)
	t.served = t.total - 1
	t.perfect = t.total - 3
	t.refused = 2
	t.best = 9
	t.sales = 84.5
	t.tips = 12.5
	t.impulse = 9.0
	t.coins = 6.5
	t.stock = 31.5
	t.stranded = 1
	t.helped = 1
	return {"result": n.finish(), "save": s, "met": met}


## Five time cards: somebody who has been through it all, somebody at the start, one that cannot be read, two empty.
static func cards() -> Array:
	var out := []
	for i in 5:
		var c := SaveIo.Card.new()
		c.slot = i + 1
		out.append(c)
	var set_ := func(i: int, d: Dictionary) -> void:
		for k: String in d:
			out[i].set(k, d[k])
	set_.call(0, {"state": "good", "night": 14, "money": 412.5, "met": 8, "found": 8, "name": "Ines", "ended": "stayed", "saved": "2026-12-28T23:12:05", "minutes": 312.0})
	set_.call(1, {"state": "good", "night": 5, "money": 88.0, "met": 4, "found": 1, "saved": "2026-12-30T01:42:05", "minutes": 74.0})
	set_.call(3, {"state": "damaged", "saved": "2026-11-02T20:00:00", "problem": "This one can’t be read any more."})
	return out
