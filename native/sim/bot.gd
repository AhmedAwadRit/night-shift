class_name Bot
extends RefCounted
## A stand-in player. Reads the floor the way a person would, walks at the same speed, and makes
## mistakes. Used to check the money and the timing, and to play the native game through.


class Skill:
	## Chance of reading a clear reflection correctly.
	var eye: float
	## Seconds to make up its mind.
	var react: float
	## Knows the answers already, rather than learning them from hints.
	var wise: float

	func _init(eye_: float, react_: float, wise_: float) -> void:
		eye = eye_
		react = react_
		wise = wise_


static var NOVICE := Skill.new(0.7, 1.5, 0.35)
static var DECENT := Skill.new(0.88, 0.9, 0.7)
static var EXPERT := Skill.new(0.98, 0.4, 1.0)

const _WISH: Array[String] = ["mop", "basket", "mat", "floor", "backbar", "flap", "deep", "brew", "floor", "backbar", "room", "basket", "mop", "mat", "backbar", "trolley", "floor", "room"]

var _n: Night
var _s: Skill
var _rng: Rng
var _hurry: bool
var _think := 1.0
var _sees: Dictionary[int, String] = {}
var _picks: Dictionary[int, String] = {}
var _route: Array[PackedFloat64Array] = []
var _was: Array[PackedFloat64Array] = []
var _stuck := 0.0
## At the machine, for so long already.
var _busy := 0.0
## What it has gone behind the curtain for.
var _fetch := ""
var _inp := NightInput.new()


func _init(n: Night, skill: Skill, rng: Rng, hurry := true) -> void:
	_n = n
	_s = skill
	_rng = rng
	_hurry = hurry


func step(dt: float) -> NightInput:
	var i := _inp
	i.mop = false
	i.skip = false
	var c := _n.clerk
	if _n.bench.has("till") or _n.bench.has("mend"):
		_busy += dt
		if _busy > (3.0 if _n.bench.has("till") else 6.0) * (0.6 + _s.react * 0.6):
			_busy = 0.0
			if _n.bench.has("mend"):
				_n.bench = {}
				_n.faults.mended()
			else:
				_count(_n.bench.till)
		return i
	if _n.house and _n.house._dark > 0.0:
		# Not a step.
		c.path = []
		_route.clear()
		return i
	if _n.lodger and _n.lodger.state == "under" and not c.path:
		_route.clear()
		if _rng.chance(_s.eye):
			_n.walk_to(clampf(c.x + (1.3 if c.x < 1.5 or c.x > 3.5 else -1.3), 0.5, _n.dm.w - 0.5), clampf(c.z + (1.4 if c.z < 4.0 else -1.4), 0.6, _n.dm.d - 0.6))
		return i
	if _n.bench.has("warm"):
		_busy += dt
		if _busy > 5.0:
			_busy = 0.0
			_n.warmed(_n.bench.warm, Warmth.secs(_n.bench.warm) + (0.0 if _rng.chance(0.9) else 30.0))
		return i
	if _n.bench:
		_busy += dt
		if _busy > 6.0:
			_busy = 0.0
			var b := _n.bench
			_n.made(b.ref, b.id, Handmade.rightly(b.id, b.order))
		return i
	if _n.rummaging:
		_busy += dt
		if _busy > 1.5:
			_busy = 0.0
			_n.fetch_box(_fetch)
		return i
	if c.filling:
		return i
	# Following a mopping route.
	if _route:
		i.mop = true
		if not c.path and not _n.walk_to(_route[0][0], _route[0][1]):
			_route.remove_at(0)
		if _n.rules.finite:
			# What is behind something stays as it is.
			if _route != _was:
				_was = _route.duplicate()
				_stuck = 0.0
			_stuck += dt
		if _route and (JsMath.hypot(c.x - _route[0][0], c.z - _route[0][1]) < 0.3 or _stuck > 5.0):
			_route.remove_at(0)
			_stuck = 0.0
		if _route.size() > 6 and _urgent():
			_route.clear()
		return i
	if c.path:
		if _n.quirks and not c.crate:
			# Whoever has read the note goes past these slowly. A mop in front of you does that.
			for g in _n.guests:
				if g.state == "waiting" and not g.minded and _n.quirks.of(g) == "rush" and _n.quirks.knows(g.species) and JsMath.hypot(c.x - g.x, c.z - g.z) < 1.5:
					i.mop = true
		_stuck += dt
		if _stuck > 6.0:
			c.path = []
			_stuck = 0.0
		return i
	_stuck = 0.0
	_think -= dt
	if _think > 0.0:
		return i
	_think = _s.react * _rng.range(0.5, 1.1)
	_decide(i)
	return i


func _urgent() -> bool:
	return _n.guests.any(func(g: Guest) -> bool: return g.state == "waiting" or g.state == "stranded" or g.state == "paying")


## The change, now and then a coin out.
func _count(g: Guest) -> void:
	var due: float = g.bill.get("due", 0.0)
	_n.settle(g, due if _rng.chance(0.94 + _s.eye * 0.06) else maxf(0.0, due + [-1.0, -0.5, 0.5, 1.0][_rng.int(4)]))


## What is not about a customer, and cannot wait for one. True if it is being seen to.
func _trouble(busy: bool) -> bool:
	var n := _n
	var c := n.clerk
	if n.mop_at:
		n.walk_to(0.0, 0.0, {"kind": "mop"})
		return true
	for g in n.guests:
		if g.state == "doorstep":
			n.walk_to(0.0, 0.0, {"kind": "invite", "guest": g})
			return true
	if n.house:
		if n.house.ringing and n.house.tonight.has("phone"):
			if n.house.ringing == 3:
				n.walk_to(0.0, 0.0, {"kind": "phone"})
			elif JsMath.hypot(c.x - 0.55, c.z - n.dm.counter - 0.4) > 0.4:
				n.walk_to(0.55, n.dm.counter + 0.4)
			return true
		if n.house.punch:
			n.walk_to(0.0, 0.0, {"kind": "punch"})
			return true
		if n.house.tonight.has("three") and n.clock > House.THREE - 6.0 and n.clock < House.THREE + 12.0 and n._staff_side():
			n.walk_to(2.6, n.dm.d - 1.2)
			return true
	if n.faults and n.faults.now and (n.faults.now.kind == "fuse" or not busy or n.faults.now.t > 12.0):
		n.walk_to(0.0, 0.0, {"kind": "fault"})
		return true
	var l := n.lodger
	if l and l.state == "here" and (not busy or l.t < 9.0 or l.close > 0.4):
		for p: Vector2 in [Vector2(0, 0), Vector2(0.4, 0.2), Vector2(-0.4, 0.3), Vector2(0.1, -0.4), Vector2(0, 0.5), Vector2(0, 0)]:
			_route.append(PackedFloat64Array([clampf(l.x + p.x, 2.2, n.dm.w - 0.4), clampf(l.z + p.y, 0.5, n.dm.d - 0.4)]))
		return true
	return false


func _target(g: Guest) -> String:
	if _picks.has(g.id):
		return _picks[g.id]
	var seen: String = _sees.get(g.id, "person")
	var want: Data.Want = Data.SPECIES[seen].wants.get(g.need)
	var id := want.item if want else "sandwich"
	if want and not _n.save.learned.has(seen + "." + g.need) and not _rng.chance(_s.wise):
		var stock: Array[String] = []
		for s in _n.slots:
			if s.state.product and not stock.has(s.state.product):
				stock.append(s.state.product)
		id = _rng.pick(stock)
	_picks[g.id] = id
	return id


func _decide(i: NightInput) -> void:
	var n := _n
	var c := n.clerk
	var live: Array[Guest] = []
	for g in n.guests:
		if g.state == "waiting" or g.state == "stranded":
			live.append(g)
	if n.danger:
		for g in n.guests:
			if g.state == "paying":
				n.walk_to(0.0, 0.0, {"kind": "till", "guest": g})
				return
		if _trouble(not live.is_empty()):
			return
	if n.rules.finite and (not live or c.crate or c.empty):
		var job := _errand(0.99 if n.phase == "prep" else 0.45)
		if job:
			n.walk_to(0.0, 0.0, job)
			return
	if n.phase == "prep" and not n.clerk.crate and _zone_dirt() <= 0.09 and (n.rules.finite or not (n.save.money > 14.0 and _low(0.7))):
		# Everything is as it should be. Over to the clock.
		if JsMath.hypot(c.x - 0.62, c.z - n.punch_clock()[1]) > 0.5:
			n.walk_to(0.62, n.punch_clock()[1])
		else:
			n.clock_in()
		return
	for g in live:
		if n.orders and not g.ready and not g.tale and not g.laid:
			if n.orders.wanted(g).any(func(id: String) -> bool: return not n.orders.in_shop(id)):
				if JsMath.hypot(c.x - 0.52, c.z - g.z) < 0.5 or c.target and c.target.kind == "guest" and c.target.guest == g:
					n.orders.sorry(g)
				else:
					n.walk_to(0.52, g.z)
				return
		if g.tale:
			n.callers.by_itself(g, _rng)
			return
		if g.wish:
			# They have said it in so many words.
			_picks[g.id] = g.wish.item
			_sees[g.id] = "person"
		if g.main and g.also:
			_picks[g.id] = g.also[0]
		var way := n.quirks.of(g) if n.quirks else ""
		var knows := way and (n.quirks.knows(g.species) or _rng.chance(_s.wise * 0.1))
		if g.ready and way == "asleep" and knows:
			# Said in their sleep sooner or later.
			if live.size() == 1:
				return
			continue
		if way == "wind" and g.wound < 0.05 and not g.ready or way == "wind" and g.wound < 1.0 and g.ready:
			n.walk_to(0.0, 0.0, {"kind": "guest", "guest": g, "front": true})
			return
		if g.laid:
			# Not while anybody is looking.
			c.path = []
			c.heading = PI / -2.0
			n.walk_to(0.45, c.z + (0.6 if c.z < 3.0 else -0.6))
			return
		if g.ready:
			if not g.answer:
				n.walk_to(0.0, 0.0, {"kind": "guest", "guest": g})
			return
	for g in live:
		# A refusal comes with a hint, and the hint is as good as an answer.
		if g.says and g.says.tone == "hint":
			_sees[g.id] = g.species
			# Somebody with a list may have the first of it already, and the hint is about what is left.
			_picks[g.id] = g.also[0] if g.main and g.also else g.want().item
		elif not _sees.has(g.id) and (g.open or n.sight(g) > 0.3):
			_sees[g.id] = g.species if g.open or _rng.chance(_s.eye) else "person"
	# Hand over anything already carried.
	for g in live:
		var k := c.hands.find(_picks.get(g.id, ""))
		if k < 0:
			continue
		c.hands.append(c.hands.pop_at(k))
		if g.warm == "hot" and Warmth.holds(n) and Warmth.stands(n):
			n.walk_to(0.0, 0.0, {"kind": "oven"})
			return
		n.walk_to(0.0, 0.0, {"kind": "guest", "guest": g, "front": n.quirks != null and n.quirks.of(g) == "short" and n.quirks.knows(g.species)})
		return
	# Whatever is in hand is for nobody here, so everybody still needs fetching for. Holding
	# something nobody wants is as good as empty hands: it goes back by itself.
	if live:
		var g := live[0]
		if not _sees.has(g.id) and not _picks.has(g.id):
			# Can't tell. Clean the floor in front of them, unless the bus is about to go.
			if n.bus.left > 16.0:
				for p: Array in [[g.x + 0.45, g.z + 0.3], [g.x + 0.9, g.z + 1.5], [g.x + 0.3, g.z + 1.4], [g.x + 0.5, g.z + 0.4]]:
					_route.append(PackedFloat64Array([maxf(2.3, p[0]), minf(n.dm.d - 0.4, p[1])]))
				return
			_sees[g.id] = "person"
		var id := _target(g)
		var full: SlotRef = null
		var empty: SlotRef = null
		var bd := INF
		for s in n.slots:
			if s.state.product != id:
				continue
			if not empty:
				empty = s
			var d := JsMath.hypot(s.x - c.x, s.z - c.z)
			if (s.state.qty > 0 or n.rules.by_hand and Shop.is_machine(s.kind)) and d < bd:
				bd = d
				full = s
		if full:
			n.walk_to(0.0, 0.0, {"kind": "slot", "ref": full})
			return
		if not empty:
			_picks[g.id] = "sandwich"
			return
		if Shop.is_machine(empty.kind):
			return
		if n.rules.finite:
			if Stockroom.has(n.save, id):
				_fetch = id
				n.walk_to(0.0, 0.0, {"kind": "stock"})
			else:
				_picks[g.id] = "sandwich" if id != "sandwich" else "water"
			return
		if n.save.money < Data.PRODUCTS[id].cost:
			_picks[g.id] = "sandwich"
			return
		if c.crate:
			n.walk_to(0.0, 0.0, {"kind": "slot", "ref": empty})
		else:
			n.walk_to(0.0, 0.0, {"kind": "stock"})
		return
	# Quiet. Tidy up, then stand at the till.
	if c.crate and not n.rules.finite:
		var low := _low(0.99)
		if low and n.save.money >= Data.PRODUCTS[low.state.product].cost:
			n.walk_to(0.0, 0.0, {"kind": "slot", "ref": low})
		else:
			n.walk_to(0.0, 0.0, {"kind": "stock"})
		return
	if n.phase == "dawn" or _zone_dirt() > 0.09:
		_route = _lanes(n.phase == "dawn")
		if _route:
			return
	if not n.rules.finite and n.save.money > (14.0 if n.phase == "prep" else 4.0) and _low(0.7 if n.phase == "prep" else 0.45):
		n.walk_to(0.0, 0.0, {"kind": "stock"})
		return
	if JsMath.hypot(c.x - 0.5, c.z - 3.3) > 0.6:
		n.walk_to(0.5, 3.3)
	elif _hurry and n.bus.phase == "away":
		i.skip = true


## Where goods are counted: what there is to carry, as a thing to walk to, or nothing.
func _errand(under: float) -> Dictionary:
	var n := _n
	var c := n.clerk
	if c.empty:
		return {"kind": "stock"}
	if c.crate:
		for s in n.slots:
			if s.state.product == c.box and not Shop.is_machine(s.kind) and s.state.qty < Shop.cap_of(n.save, s.kind) and n.frontage(s, c.x, c.z):
				return {"kind": "slot", "ref": s}
		return {"kind": "stock"}
	for b in n.boxes:
		if n._on_top(b):
			return {"kind": "box", "box": b}
	var best: SlotRef = null
	for s in n.slots:
		if s.state.product and not Shop.is_machine(s.kind) and Stockroom.has(n.save, s.state.product) and float(s.state.qty) / Shop.cap_of(n.save, s.kind) < under and (not best or s.state.qty < best.state.qty):
			best = s
	if not best:
		return {}
	_fetch = best.state.product
	return {"kind": "stock"}


## The place with fewest left, of those less full than this.
func _low(under: float) -> SlotRef:
	var best: SlotRef = null
	for s in _n.slots:
		if s.state.product and not Shop.is_machine(s.kind) and float(s.state.qty) / Shop.cap_of(_n.save, s.kind) < under and (not best or s.state.qty < best.state.qty):
			best = s
	return best


func _zone_dirt() -> float:
	var s := 0.0
	var k := 0
	var z := 1.6
	while z < 6.8:
		var x := 2.4
		while x < 4.2:
			# Under a freezer it may be as it likes.
			if not _n.rules.finite or _n.nav.clear(x, z, x, z, false):
				s += _n.grime.dirt_at(x, z)
				k += 1
			x += 0.4
		z += 0.4
	return s / maxi(1, k)


func _lanes(everywhere: bool) -> Array[PackedFloat64Array]:
	var out: Array[PackedFloat64Array] = []
	var x1 := _n.dm.w - 0.5 if everywhere else 4.3
	var z1 := minf(_n.dm.d - 0.5 if everywhere else 7.0, _n.dm.d - 0.4)
	var down := true
	var x := 2.45
	while x <= x1:
		var col: Array[PackedFloat64Array] = []
		var z := 0.7
		while z <= z1:
			if _n.nav.open(floori(x), floori(z), true) and _n.grime.dirt_near(x, z, 0.4) > 0.07:
				col.append(PackedFloat64Array([x, z]))
			z += 0.8
		if not down:
			col.reverse()
		out.append_array(col)
		down = not down
		x += 0.8
	return out


# ------------------------------------------------------------- daytime


## Spend the day the way a sensible person might. Returns what it could not stock.
static func day_shift(s: Save, keep := 12.0) -> Array[String]:
	if s.finite:
		Unlocks.give(s)
	for guard in 30:
		var need := Shop.missing_stock(s)
		if not need:
			break
		var id := need[0]
		var free := Daytime.free_place(s, id)
		if free:
			Shop.assign(s, free, id)
			continue
		var kind := Data.PRODUCTS[id].keep
		if kind == "shelf":
			var shelved := need.filter(func(p: String) -> bool: return Data.PRODUCTS[p].keep == "shelf")
			kind = "rack" if shelved.size() > 1 and s.money > 62.0 else "stand"
		if not Daytime.buy_fixture(s, kind):
			break
	var extra: Array[String] = ["crisps", "chocolate", "fizz"]
	for p in extra.filter(func(q: String) -> bool: return Data.PRODUCTS[q].night <= s.night and not Shop.is_stocked(s, q)):
		var free := Daytime.free_place(s, p)
		if free:
			Shop.assign(s, free, p)
	if s.finite:
		# Goods first: a wider mop sells nothing.
		Stockroom.order(s, Stockroom.usual(s, 4.0))
	for u in _WISH:
		var lv: int = s.up.get(u, 0)
		var steps := Data.UPGRADES[u].steps
		if lv < steps.size() and s.money - keep >= steps[lv].price:
			Daytime.buy_upgrade(s, u)
	if s.finite:
		for id: String in Data.CRAVINGS:
			var kind := Daytime.holder_for(id)
			if Data.FIXTURES[kind].night <= s.night and not Shop.count(s, kind) and s.money - keep >= Data.FIXTURES[kind].price:
				Daytime.buy_fixture(s, kind)
	if s.night >= 3 and s.money > 260.0 and not Shop.count(s, "plant"):
		Daytime.buy_fixture(s, "plant")
	if not s.finite:
		Shop.deliver(s)
	return Shop.missing_stock(s)
