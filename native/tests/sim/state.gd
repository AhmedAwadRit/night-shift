extends RefCounted
## Everything a night knows, as one long row of numbers. The browser's side of it is
## tools/native/parity/state.ts, which lists the same things in the same order and names them.

const STATES := {"riding": 0, "entering": 1, "browsing": 2, "waiting": 3, "thanking": 4, "leaving": 5, "stranded": 6, "helping": 7, "acting": 8, "gone": 9}
const MOODS := {"neutral": 0, "happy": 1, "upset": 2, "worried": 3}
const TONES := {"ask": 0, "hint": 1, "thanks": 2, "upset": 3, "note": 4}
const CHORES := {"idle": 0, "go": 1, "fetch": 2, "do": 3}
const PHASES := {"shift": 0, "dawn": 1, "last": 2, "over": 3}
const BUSES := {"away": 0, "coming": 1, "open": 2, "shut": 3, "leaving": 4, "done": 5}
const KINDS := {"guest": 0, "slot": 1, "stock": 2, "tube": 3, "ice": 4, "board": 5, "stay": 6}

static var _said: Dictionary[String, int] = {}
static var _products: Dictionary[String, int] = {"": -1}


## A sentence as a number: the first 48 bits of its MD5.
static func _voice(text: String) -> int:
	if not _said.has(text):
		_said[text] = text.md5_text().substr(0, 12).hex_to_int()
	return _said[text]


static func _way(v: PackedFloat64Array, path: Array[PackedFloat64Array]) -> void:
	v.append(path.size())
	for q in path:
		v.append_array(q)


static func _thing(n: Night, t: Variant) -> PackedFloat64Array:
	if not t:
		return [-1, 0]
	var which: float = 0.0
	match t.kind:
		"guest":
			which = t.guest.id
		"slot":
			which = n.slots.find(t.ref)
		"tube":
			which = t.i
		"ice":
			which = n.zones.find(t.zone)
		"board":
			which = t.x
	return [KINDS[t.kind], which]


static func row(n: Night, b: Bot) -> PackedFloat64Array:
	if _products.size() == 1:
		for i in Data.PRODUCT_IDS.size():
			_products[Data.PRODUCT_IDS[i]] = i
	var v := PackedFloat64Array()
	var u := n.bus
	var c := n.clerk
	var t := n.tally
	v.append_array(PackedFloat64Array([
		n.t, n.clock, n.power, n._dark, n.dawn, PHASES[n.phase], n.streak, n._seq, n.rng.s, n.save.money,
		u.i, BUSES[u.phase], u.t, u.left, u.dwell, u.honked, u.wait,
		c.x, c.z, c.vx, c.vz, c.heading, c.speed, c.dist, c.mopping, c.crate, c.shoes, c.step_at, c.foot, c.slide, c.outside, c.stall, c.hands.size(),
	]))
	for id in c.hands:
		v.append(_products[id])
	v.append(c.path.size())
	for q in c.path:
		v.append_array(q)
	v.append_array(_thing(n, c.then))
	v.append_array(_thing(n, c.target))
	v.append_array(PackedFloat64Array([
		t.sales, t.tips, t.impulse, t.coins, t.stock, t.served, t.total, t.perfect, t.refused, t.harmed, t.stranded, t.helped, t.walkouts, t.best, t.mopped,
	]))
	v.append_array(n.tubes)
	for g in n.spots:
		v.append(g.id if g else 0)
	for s in n._seats:
		v.append(s.by.id if s.by else 0)
	v.append(n.zones.size())
	for o in n.zones:
		v.append_array(PackedFloat64Array([o.kind == "ice", o.x, o.z, o.r, o.t]))
	for s in n.slots:
		v.append(_products[s.state.product])
		v.append(s.state.qty)
		v.append(n._brew.get(s, 0.0))
	v.append(n.guests.size())
	for g in n.guests:
		v.append_array(PackedFloat64Array([
			g.id, Data.SPECIES_IDS.find(g.species), STATES[g.state], g.t, g.x, g.z, g.heading, g.face, g.speed, g.dist, g.spot,
			TONES[g.says.tone] if g.says else -1, g.says.t if g.says else 0.0, _voice(g.says.text) if g.says else 0,
			g.tries, g.harmed, g.mud, g.step_at, g.foot, _products[g.got], MOODS[g.mood], g.bus, g.delay, g.patience, g.look, g.seat, g.open, g.bought, g.flinched,
			n._rolled[g.id].size() if n._rolled.has(g.id) else 0, g.path.size(),
		]))
		for q in g.path:
			v.append_array(q)
		v.append(1.0 if g.act else 0.0)
		if g.act:
			v.append_array(PackedFloat64Array([g.act.t, g.act.dur, g.act.x, g.act.z, g.act.tube, g.act.then == "leave", g.act.fired]))
		v.append(CHORES[g.chore.step] if g.chore else -1)
		if g.chore:
			v.append(g.chore.t)
			v.append(n.slots.find(g.chore.ref))
	if b:
		v.append_array(PackedFloat64Array([b._rng.s, b._think, b._stuck, b._sees.size(), b._picks.size(), b._route.size()]))
		for q in b._route:
			v.append_array(q)
	return v
