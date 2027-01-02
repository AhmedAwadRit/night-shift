class_name Night
extends RefCounted
## One night, from the first bus to dawn. No drawing in here: the view and the sound read this,
## and so does the bot that checks whether the money works.
##
## What happens is written into `events` as it happens, for whoever reads and empties it. Each is
## a Dictionary with its name under "e":
## {"e": "earned", "g": guest, "secs": 8.0, "why": "right" | "fast" | "change"}: the bus waits so much longer
## {"e": "serve", "g": guest, "id": "sandwich", "price": 4.0, "tip": 1.5, "streak": 2, "perfect": true}
##
## bus-coming (i), bus-stop, bus-honk, bus-shut, bus-gone, last-bus, dawn, over
## punch, clock-in, arrive (g), at-counter (g), hail (g), bell (g)
## alight (g), ask (g), talk (g, first), refuse (g, id), serve (above), harm (g, id), strand (g), walkout (g)
## incident (g, species, x, z), help (g), impulse (g, id, ref, price), coin (g, x, z, amount)
## met (species), learned (species, need), trust (species, level, g), keepsake (species, g)
## take (id, ref), putback (id, ref or null), empty (ref), restock (ref, cost), broke, ready (ref)
## crate (on), tube (i, on), power (on), knock (id, ref), salted, streak-lost (was), board, stay
##
## With the rule ask_first: at-counter when somebody stands there wanting to be spoken to, hail when they raise a
## hand, bell when they ring it, talk with first when the clerk speaks to them, and ask when they have said it.
## spill (g, x, z) is a drink that did not make it to the door.
## arrive is somebody coming into sight on foot, punch the clerk at the clock with the question still open.
##
## With the rules of the third brief: hand (g, id) over the counter before it is paid for, pays (g, price, given, due),
## till (g), change (g, right, short, over), unpaid (g), mop-taken, repair (kind), card. The rest is where it happens:
## Danger, Lodger, Inspector, House, Faults and Quirks.
##
## g is a Guest, ref a SlotRef, id a product, i a bus of the plan or a tube.
##
## Two mistakes that nothing would warn about. While a night runs, what belongs on each shelf and
## where things stand must not change: the lists of shelves and the routes are made once, at the
## start. And nothing in this folder may run on two threads at the same time: JsMath has one
## buffer for everybody.

const BUS := {"off": 4.4, "on": 7.85, "side": -3.15, "coming": 3.4, "leaving": 3.2}
const DAWN := 16.0
## How much of the floor has to shine by morning.
const CLEAN_GOAL := 0.75
## The same where dirt has to have a reason.
const CLEAN_NOW := 0.9
## How long each kind of trouble takes.
const _TROUBLE := {"person": 1.0, "moth": 3.6, "reservoir": 4.6, "beetroot": 5.2, "pigeons": 6.4, "frost": 3.2, "statue": 15.0, "fossil": 2.6, "signal": 3.0}
## How far a drying fan reaches, and how much dirt it takes off twice a second.
const _FAN_REACH := 1.9
const _FAN_TAKES := 0.012
## Where the clock that begins the night hangs, counted from the back wall, and what it says until then.
const CLOCK_IN := 3.62
## Where it hung in the browser version: a hand's breadth from the curtain.
const _CLOCK_WAS := 1.72
## The old computer on its board behind the counter, the same way.
const COMPUTER := 2.72
## So many boxes on top of each other.
const STACK := 3
## Seconds for one piece from the box to the shelf.
const PIECE := 0.17
const EARLY := 21 * 60 + 40.0
## Where the pavement goes out of sight at either end, and how far from the shopfront people walk on it.
const FAR := {"west": -6.0, "east": 15.0, "path": -1.6}
## The telephone on the far end of the counter, and Odete's card between the clock and the computer, from the back wall.
const PHONE_X := 1.45
const CARD := 2.22
## Seconds before somebody with no bus to catch has had enough, once they have been spoken to. Until then it goes slower.
const LOCAL := 95.0
const UNASKED := 0.4
## Seconds the bus waits longer for the right thing at the first try, more if it was quick, and for the right change.
const EARNS := {"right": 5.0, "fast": 3.0, "change": 2.0}
## Quick is so many seconds from when they said it, and so many more for each further thing they want.
const FAST := 15.0
const FAST_MORE := 7.0
## So many nights to get used to it, with so much more time.
const CALM := 4
const CALMER := 1.2
## And somebody who has been served already and would only like a word.
const LINGERS := 16.0
## Seconds at the counter before a hand goes up, before they ring, and between two rings.
const HAIL := 8.0
const BELL := 18.0
const AGAIN := 15.0
## Seconds until a mopped floor is dry, by mop.
const DRY: Array[float] = [62.0, 72.0, 90.0]
const _DRINKS: Array[String] = ["coffee", "water", "fizz", "milk"]
const _SIDES: Array[Vector2i] = [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]


class Bus:
	var i := 0
	## away, coming, open, shut, leaving or done.
	var phase := "away"
	var t := 0.0
	var left := 0.0
	var dwell := 1.0
	var honked := false
	var wait := 0.0


class Seat:
	var x: float
	var z: float
	var h: float
	var by: Guest


## A machine that takes coins from people going past.
class Coin:
	var uid: int
	var x: float
	var z: float
	var p: float
	var pay: float


class Goal:
	## nobody-left, first-time or clean-floor.
	var id: String
	var name: String
	## What happened instead, for the receipt.
	var missed: String
	var done: bool
	var pay: float

	func _init(id_: String, name_: String, missed_: String, done_: bool, pay_: float) -> void:
		id = id_
		name = name_
		missed = missed_
		done = done_
		pay = pay_


class Result:
	var night: int
	var tally: Tally
	var goals: Array[Goal]
	var clean: float
	## Everything taken, before stock.
	var takings: float
	var bonus: float


var save: Save
var rng: Rng
var dm: Shop.Dims
var nav: Nav
var grime: Grime
var plan: Array[Routes.BusPlan]
var slots: Array[SlotRef]
var guests: Array[Guest] = []
## Who is at each place along the counter, or null.
var spots: Array[Guest] = []
## Each ceiling tube: 1 lit, 0 out.
var tubes := PackedFloat64Array()
var tube_at: Array[PackedFloat64Array]
var zones: Array[Zone] = []
var events: Array[Dictionary] = []
var clerk := Clerk.new()
var gloss: float
var tally := Tally.new()
var bus := Bus.new()
## prep (before opening time, see clock_in()), shift, dawn, last, over, or doom: somebody has had enough of the clerk.
var phase := "shift"
var rules: Rules
## Who comes on foot, in order.
var visits: Array[Footfall.Visit] = []
## Those with a story, or null by the old rules.
var callers: Callers
var t := 0.0
## Minutes since midnight, running from 22:00 to 06:00.
var clock := 22 * 60.0
var power := 1.0
var dawn := DAWN
var streak := 0
## True while a cut-scene or menu wants the world to hold still.
var frozen := false
## Somebody is being shown something: no bus, no patience and nobody new until they have got it.
var teaching := false
## How often the player has looked closer at something.
var looked := 0
## What is being made by hand at this moment: {ref, id, order, g}, or nothing. Nobody runs out of patience over it and no
## bus leaves. Whoever shows it ends it with made() or by emptying this.
var bench := {}
## Somebody is behind the curtain, looking for a box. Ends with fetch_box() or by setting this to false.
var rummaging := false
## Boxes standing about the shop.
var boxes: Array[GoodsBox] = []
## {t, cart}: seconds until the van is here, and what of it has not been set down yet, as {id: pieces}. See Delivery.
var van := {}
var porter: Delivery
## What can go wrong besides customers. Each is null where the rules do without.
var danger: Danger
var lodger: Lodger
var inspector: Inspector
var house: House
var faults: Faults
## Made although nobody asked for it, and how: {product: order}. See Lessons.
var practice := {}
## What customers make of the floor. Not on the first night.
var mess: Mess
var quirks: Quirks
var orders: Orders
## Where the mop still leans, as [x, z], or empty once the clerk has it.
var mop_at := PackedFloat64Array()
## What is on tonight: convention, moon or nothing.
var special := ""
var _piece := 0.0
var carry: int:
	get:
		return orders.carry() if orders else 1 + save.up.get("basket", 0) + int(Shop.has(save, "frost"))
var pace: float:
	get:
		return 4.2 * (1.14 if Shop.has(save, "beetroot") else 1.0)
var planned_bus: Routes.BusPlan:
	get:
		return plan[bus.i] if bus.i < plan.size() else null

var _dark := 0.0
var _seq := 1
var _brew: Dictionary[SlotRef, float] = {}
## How those were made that stand at a machine, the last one last.
var _standing: Dictionary[SlotRef, Array] = {}
## What each guest has already been tempted by.
var _rolled: Dictionary[int, Dictionary] = {}
var _mult: float
var _fans: Array[PackedFloat64Array] = []
var _seats: Array[Seat] = []
var _coins: Array[Coin] = []
var _mud_in: float
## The machines, whatever people pick up in passing, and the pickles.
var _makers: Array[SlotRef] = []
## Somebody makes sandwiches here.
var _board := false
## Machines in the shop for what people only ask for where there is one.
var _craved: Array[String] = []
var _tempting: Array[SlotRef] = []
var _tempting_x := PackedFloat64Array()
var _tempting_z := PackedFloat64Array()
var _sour: Array[SlotRef] = []
## Somebody has come too close to the pickles tonight, and it has been said.
var _vinegar := false
## Product places a clerk standing on each tile could reach, in the usual order.
var _in_reach: Array[Array] = []
## How good the best thing to press the button on is so far, and where the clerk is and faces.
var _score: float
var _cx: float
var _cz: float
var _fx: float
var _fz: float
var _facing := NAN
## Shares of the way to somewhere, by how much time has been spent on it.
var _eased: Dictionary[float, float] = {}
## What people have in their purses tonight.
var _purse := RandomNumberGenerator.new()
## Tiles somebody coming in by the door can get to.
var _inside := PackedByteArray()
## Seconds of mopping without a mop.
var _empty_handed := 0.0


func _init(save_: Save, seed_: int, patient := false, rules_: Rules = null) -> void:
	save = save_
	rules = rules_ if rules_ else Rules.old()
	rng = Rng.new(seed_)
	if rules.finite:
		Stockroom.open_up(save)
		save.loose.clear()
	dm = Shop.dims(save)
	nav = Nav.new(Shop.build_grid(save))
	grime = Grime.new(dm.w, dm.d)
	grime.light = rules.dirt
	plan = Routes.plan_night(save.night, rng, func(s: String) -> int: return Shop.trust_level(save, s))
	if rules.walk_ins:
		visits = Footfall.plan(save.night, plan, foot_rng(seed_), func(s: String) -> int: return Shop.trust_level(save, s))
		if rules.stories:
			callers = Callers.new(self, seed_)
			Callers.plan(save, plan, visits)
		if rules.quirks:
			Newcomers.plan(save.night, plan, visits, seed_)
		if rules.specials:
			special = Specials.of(save.night)
			Specials.plan(special, save.night, plan, visits, seed_)
		if rules.inspector:
			Inspector.plan(save.night, plan, visits)
	if rules.ask_first:
		# Going up to each of them takes a moment.
		for b in plan:
			b.dwell += 3.0 * b.pax.size()
	if rules.orders:
		orders = Orders.new(self, seed_)
		if save.night >= Orders.FROM:
			for b in plan:
				b.dwell += 2.5 * b.pax.size()
	if rules.change:
		# And so does counting out what they get back.
		for b in plan:
			b.dwell += 2.0 * b.pax.size()
	if rules.earned and save.night <= CALM:
		for b in plan:
			b.dwell = JsMath.round(b.dwell * CALMER)
	if patient:
		for b in plan:
			b.dwell = JsMath.round(b.dwell * 1.5)
	slots = Shop.all_slots(save)
	for i in dm.w * dm.d:
		_in_reach.append([])
	for s in slots:
		if Shop.is_machine(s.kind):
			_makers.append(s)
			_board = _board or s.kind == "deli"
			if Data.CRAVINGS.has(s.state.product) and not _craved.has(s.state.product):
				_craved.append(s.state.product)
			if rules.by_hand:
				s.state.qty = 0
		if Data.IMPULSE.has(s.state.product):
			_tempting.append(s)
			_tempting_x.append(s.x)
			_tempting_z.append(s.z)
		if s.state.product == "pickles":
			_sour.append(s)
		for z in range(maxi(0, floori(s.z - 1.3)), mini(dm.d - 1, floori(s.z + 1.3)) + 1):
			for x in range(maxi(0, floori(s.x - 1.3)), mini(dm.w - 1, floori(s.x + 1.3)) + 1):
				_in_reach[z * dm.w + x].append(s)
	if rules.finite:
		porter = Delivery.new(self)
		if save.ordered:
			# Ordered by day. It turns up once there is somebody to let it in.
			van = {"t": Delivery.AFTER, "cart": save.ordered.duplicate()}
			save.ordered.clear()
			_count_loose()
	spots.resize(dm.spots)
	tube_at = Shop.tube_spots(dm.w, dm.d)
	tubes.resize(tube_at.size())
	tubes.fill(1.0)
	gloss = Data.FLOOR_GLOSS[save.up.get("floor", 0)]
	_mult = (1.0 + minf(70.0, Shop.charm(save)) * 0.012) * (1.3 if Shop.has(save, "moth") else 1.0)
	var by_door := false
	for f in save.fixtures:
		if f.kind == "heater":
			_fans.append(PackedFloat64Array([f.x + 0.5, f.z + 0.5]))
			grime.expect_fade(f.x + 0.5, f.z + 0.5, _FAN_REACH, _FAN_TAKES)
		elif (f.kind == "umbrellas" or f.kind == "mat") and JsMath.hypot(f.x + 0.5 - DOOR_X, f.z + 0.5) < 3.0:
			by_door = true
		var fp := Shop.footprint(f.kind, f.rot)
		var cx := f.x + fp.w / 2.0
		var cz := f.z + fp.d / 2.0
		if f.kind == "bench":
			for o: float in [-0.45, 0.45]:
				var s := Seat.new()
				s.x = cx + (0.0 if f.rot % 2 else o)
				s.z = cz + (o if f.rot % 2 else 0.0)
				s.h = f.rot * PI / 2.0
				_seats.append(s)
		var pay: Array = {"gumball": [0.3, 1.0], "claw": [0.26, 2.0], "photobooth": [0.22, 3.5]}.get(f.kind, [])
		if pay:
			var c := Coin.new()
			c.uid = f.uid
			c.x = cx
			c.z = cz
			c.p = pay[0]
			c.pay = pay[1]
			_coins.append(c)
	_mud_in = [1.0, 0.55, 0.28][save.up.get("mat", 0)] * (0.75 if by_door else 1.0) * (0.65 if Shop.has(save, "reservoir") else 1.0)
	for b in plan:
		tally.total += b.pax.size()
	tally.total += visits.filter(func(v: Footfall.Visit) -> bool: return not v.pax.duty).size()
	bus.wait = plan[0].gap
	if rules.prep:
		phase = "prep"
		clock = EARLY
	_purse.seed = hash([seed_, "purse"])
	if rules.danger:
		danger = Danger.new(self)
	if rules.quirks and danger:
		quirks = Quirks.new(self)
	if rules.lodger and danger:
		lodger = Lodger.new(self, seed_)
	if rules.inspector and danger:
		inspector = Inspector.new(self, seed_)
	if rules.house and danger and save.night > 1:
		house = House.new(self, seed_)
	if rules.faults and danger:
		faults = Faults.new(self, seed_)
	if rules.picky and danger and save.night > 1:
		mess = Mess.new(self, seed_)
	if rules.fetch_mop and rules.prep and save.night == 1 and not save.taught.has("mop"):
		mop_at = PackedFloat64Array([2.3, 0.36])

	var fronts: Array[PackedFloat64Array] = []
	for s in slots:
		if s.uid >= 0:
			fronts.append(PackedFloat64Array([s.x, s.z]))
	for i in dm.spots:
		var at := PackedFloat64Array([Shop.SPOT_X, Shop.spot_z(i, dm)])
		fronts.append(at)
		fronts.append(at)
	var day := 1.0 if save.night == 1 else 0.62 * (0.8 if Shop.has(save, "reservoir") else 1.0)
	if rules.dirt:
		day *= 0.85 if save.night == 1 else 0.68
	grime.day_traffic(rng, day, fronts, PackedFloat64Array([DOOR_X, 0.2]))

	# Start in the middle of the floor, or wherever is nearest to it with room to stand.
	var near := nav.nearest(3.1, dm.d - 1.5, true)
	var clear := near == Vector2i(3, dm.d - 2)
	clerk.x = 3.1 if clear else near.x + 0.5
	clerk.z = dm.d - 1.5 if clear else near.y + 0.5


const DOOR_X := 4.2


## The luck of those who come on foot is their own, so that the buses stay what the timetable says.
static func foot_rng(seed_: int) -> Rng:
	return Rng.new(seed_ ^ 0x2F6E2B1)


func _emit(e: Dictionary) -> void:
	events.append(e)


func _damp(a: float, b: float, k: float, dt: float) -> float:
	return a if a == b else a + (b - a) * _ease(k * dt)


## The same few come up on every step, and an exponential is dear.
func _ease(x: float) -> float:
	if not _eased.has(x):
		if _eased.size() > 60:
			_eased.clear()
		_eased[x] = 1.0 - JsMath.exp(-x)
	return _eased[x]


## Which way the clerk faces, as a direction.
func _look_ahead() -> void:
	if _facing != clerk.heading:
		_facing = clerk.heading
		_fx = JsMath.sin(_facing)
		_fz = JsMath.cos(_facing)


## To the nearest fifty cents.
static func _half(v: float) -> float:
	return JsMath.round(v * 2.0) / 2.0


static func _turn(a: float, b: float, most: float) -> float:
	var d := fmod(b - a, TAU)
	if d > PI:
		d -= TAU
	if d < -PI:
		d += TAU
	return a + maxf(-most, minf(most, d))


# ------------------------------------------------------------- helpers


## Light on the floor here, 0..1. No light, no reflection.
func light_at(x: float, z: float) -> float:
	var s := 0.0
	var n := 0.0
	for i in tubes.size():
		var k := maxf(0.0, 1.0 - JsMath.hypot(x - tube_at[i][0], z - tube_at[i][1]) / 4.4)
		s += k * tubes[i]
		n += k
	return (s / n if n else 1.0) * power


## How plainly the floor shows what a guest really is, 0..1.
func sight(g: Guest) -> float:
	var s := 0.0
	# The reflection runs from the feet towards the viewer, who looks from the south-south-east.
	for d: float in [0.5, 0.9, 1.3, 1.7]:
		s += grime.clarity_at(g.x + 0.47 * d, g.z + 0.88 * d, gloss) * light_at(g.x, g.z + d)
	return s / 4.0


func _staff_side() -> bool:
	return clerk.x < 1.2 and clerk.z > 0.6 and clerk.z < 1 + dm.counter + 0.4


func _slippery(x: float, z: float) -> Zone:
	for o in zones:
		if JsMath.hypot(x - o.x, z - o.z) < o.r:
			return o
	return null


## A way there, or an empty one if there is none.
func _way(ax: float, az: float, bx: float, bz: float, staff := false) -> Array[PackedFloat64Array]:
	var p: Variant = nav.find(ax, az, bx, bz, staff)
	if p == null:
		return []
	return p


## Somebody coming in by the door can walk to this tile.
func frontage_from_door(x: int, z: int) -> bool:
	if not _inside:
		_inside = Shop.flood(Shop.build_grid(save), 4, 0)
	return _inside[z * dm.w + x] == 1


## Every lamp goes out for so long. Said once, unlike a blink.
func dark(secs: float) -> void:
	_dark = maxf(_dark, secs)
	_emit({"e": "power", "on": false})


func blink(secs: float) -> void:
	_dark = maxf(_dark, secs)
	_emit({"e": "blink"})


## Where the telephone stands, as [x, z].
func phone() -> PackedFloat64Array:
	return [PHONE_X, dm.counter + 0.62]


# ------------------------------------------------------------- before opening time


## The shop opens. Nothing on the timetable moves before this.
func clock_in() -> void:
	if phase != "prep":
		return
	phase = "shift"
	clerk.path = []
	clerk.then = null
	clerk.heading = PI / -2.0
	_emit({"e": "clock-in"})


## Back from rearranging the shop: what was mopped is still mopped, as long as the room is the size it was.
func resume(from: Night) -> void:
	if from.grime.w == grime.w and from.grime.h == grime.h:
		grime = from.grime
		grime.changed = true
		if nav.open(floori(from.clerk.x), floori(from.clerk.z), true):
			clerk.x = from.clerk.x
			clerk.z = from.clerk.z
			clerk.heading = from.clerk.heading
	tally.stock = from.tally.stock
	tally.mopped = from.tally.mopped
	tally.van = from.tally.van
	mop_at = from.mop_at
	if from.van:
		var cart: Dictionary = from.van.cart.duplicate()
		for id: String in van.get("cart", {}):
			cart[id] = cart.get(id, 0) + van.cart[id]
		van = {"t": Delivery.AFTER, "cart": cart}
	# Boxes stand where they stood, unless something else does by now.
	for b in from.boxes:
		if nav.open(floori(b.x), floori(b.z), true):
			boxes.append(b)
	for b in from.boxes:
		if boxes.has(b):
			continue
		var at := Delivery.place(self) if b.n else {}
		if at:
			boxes.append(GoodsBox.new(b.id, b.n, at.x, at.z, at.level))
		else:
			Stockroom.put(save, b.id, b.n)
	_count_loose()


## The shop is going to be rearranged, and nothing in it is put away for that: whatever is in the clerk's arms is set
## down, and if the driver is at it already, all of it stands by the door. A van that is not here yet comes afterwards.
func leave_as_it_is() -> void:
	if orders:
		orders.put_away()
	_empty_hands()
	set_down()
	if porter and porter.walks():
		porter.hurry()
	rummaging = false


## Where the clock that begins the night hangs, as [x, z].
func punch_clock() -> PackedFloat64Array:
	return [0.1, dm.d - (CLOCK_IN if rules.orders else _CLOCK_WAS)]


## Everybody who will come tonight, by bus and on foot.
func everybody() -> Array[Routes.Passenger]:
	var out: Array[Routes.Passenger] = []
	for b in plan:
		out.append_array(b.pax)
	for v in visits:
		out.append(v.pax)
	return out


# ------------------------------------------------------------- the night


func update(dt: float, inp: NightInput) -> void:
	if phase == "over" or phase == "doom" or frozen:
		return
	t += dt
	_dark = maxf(0.0, _dark - dt)
	var was := power
	power = _damp(power, 0.0 if _dark > 0.0 else 1.0, 14.0 if _dark > 0.0 else 5.0, dt)
	if was < 0.5 and power >= 0.5:
		_emit({"e": "power", "on": true})
	for i in range(zones.size() - 1, -1, -1):
		var o := zones[i]
		o.t -= dt
		for f in _fans:
			if JsMath.hypot(f[0] - o.x, f[1] - o.z) < 2.4:
				o.t -= dt * 2.0
				break
		if o.t <= 0.0:
			zones.remove_at(i)
	grime.dry(dt, DRY[save.up.get("mop", 0)] if rules.dirt else Data.MOP[save.up.get("mop", 0)].shine)
	if _fans and floori(t * 2.0) != floori((t - dt) * 2.0):
		for f in _fans:
			grime.fade(f[0], f[1], _FAN_REACH, _FAN_TAKES)

	_machines(dt)
	if phase != "prep":
		_run_bus(dt, inp.skip)
	for g in guests:
		_guest(g, dt)
	if danger:
		_trouble(dt)
		if phase == "doom":
			return
	_shuffle(dt)
	_move_clerk(dt, inp)
	clerk.target = _pick_target()
	if rules.finite:
		_goods(dt)
		if inp.cycle and (clerk.crate or clerk.empty):
			set_down()
	if orders:
		orders.step(dt)
	if mess:
		mess.step(dt)
		if inp.cycle:
			orders.turn(inp.cycle)
		if inp.sorry and clerk.target and clerk.target.kind == "guest":
			orders.sorry(clerk.target.guest)
	if inp.sorry:
		put_back(clerk.target)
	if inp.cycle and clerk.hands.size() > 1:
		var h := clerk.hands
		if inp.cycle > 0:
			h.push_front(h.pop_back())
		else:
			h.push_back(h.pop_front())
	if inp.act:
		interact(clerk.target)
	for i in range(guests.size() - 1, -1, -1):
		if guests[i].state == "gone":
			guests.remove_at(i)
	_tick(dt)


## Everything that goes wrong by itself.
func _trouble(dt: float) -> void:
	for o: Variant in [faults, house, lodger]:
		if o and phase != "prep" and phase != "doom":
			o.step(dt)


func _tick(dt: float) -> void:
	if phase == "prep":
		return
	var n := plan.size() + 0.3
	var f := float(bus.i)
	match bus.phase:
		"away":
			var p := planned_bus
			f += 0.3 * (1.0 - bus.wait / maxf(1.0, p.gap if p else 1.0))
		"coming":
			f += 0.3
		"open":
			f += 0.35 + 0.55 * (1.0 - maxf(0.0, bus.left) / bus.dwell)
		"shut", "leaving":
			f += 0.95
	if phase != "shift":
		f = plan.size() + 0.3 * (1.0 - dawn / DAWN)
	var goal := 22 * 60 + (minf(f, n) / n) * 480.0
	if goal > clock:
		clock = minf(goal, clock + maxf(0.4, (goal - clock) * 1.2) * dt * 3.0)


func _brew_time(kind: String) -> float:
	return (2.8 if save.up.get("brew", 0) else 4.2) if kind == "coffee" else 7.0


func _machines(dt: float) -> void:
	if rules.by_hand:
		return
	for s in _makers:
		if s.state.qty >= Shop.cap_of(save, s.kind):
			continue
		var v: float = _brew.get(s, 0.0) + dt * power
		if v >= _brew_time(s.kind):
			s.state.qty += 1
			_brew[s] = 0.0
			_emit({"e": "ready", "ref": s})
		else:
			_brew[s] = v


## How far along a machine is with the next one, 0..1.
func brewing(s: SlotRef) -> float:
	return _brew.get(s, 0.0) / _brew_time(s.kind)


func _run_bus(dt: float, skip: bool) -> void:
	var b := bus
	b.t += dt
	var slow := 0.0 if teaching else dt
	if phase == "dawn":
		dawn -= dt
		if skip:
			dawn = minf(dawn, 0.0)
		if rules.walk_ins and guests.any(func(g: Guest) -> bool: return g.state in ["coming", "entering", "doorstep", "browsing", "waiting", "thanking", "acting", "paying", "inspecting"]):
			# Nobody is locked up in here for the sake of closing on time.
			dawn = maxf(dawn, 3.0)
		if dawn <= 0.0:
			if save.found.size() >= 8 and not save.ended and save.taught.has("last"):
				_last_bus()
			else:
				phase = "over"
				_emit({"e": "over"})
		return
	if phase == "last":
		if b.phase == "coming" and b.t > BUS.coming:
			b.phase = "open"
			b.t = 0.0
			_emit({"e": "bus-stop"})
		return
	match b.phase:
		"away":
			b.wait -= slow
			if porter and porter.in_the_way():
				b.wait = maxf(b.wait, 1.3)
			if skip and b.wait > 1.2 and (quiet() or not rules.walk_ins):
				b.wait = maxf(1.2, _next_visit())
			_send_visits()
			if b.wait <= 0.0:
				b.phase = "coming"
				b.t = 0.0
				_emit({"e": "bus-coming", "i": b.i})
		"coming":
			if b.t >= BUS.coming:
				b.phase = "open"
				b.t = 0.0
				b.dwell = planned_bus.dwell + (12.0 if Shop.has(save, "statue") else 0.0)
				b.left = b.dwell
				b.honked = false
				_emit({"e": "bus-stop"})
				if house and not teaching:
					house.bus_in()
				_fill_bus()
				for g in guests:
					if g.state == "idling" and g.bus == b.i:
						_leave_seat(g)
						_depart(g)
		"open":
			_wait_at_stop(slow)
		"shut":
			if b.t > 1.0:
				b.phase = "leaving"
				b.t = 0.0
				_emit({"e": "bus-gone"})
				for g in guests:
					if g.bus == b.i and g.state == "acting" and g.act:
						g.act.then = "leave"
		"leaving":
			if b.t > BUS.leaving:
				b.i += 1
				b.t = 0.0
				if b.i >= plan.size():
					b.phase = "done"
					phase = "dawn"
					_emit({"e": "dawn"})
					if faults:
						faults.over()
					for g in guests:
						if g.state == "helping" or g.state == "stranded":
							_go_home(g, Data.HOME["helped" if g.state == "helping" else "stranded"])
				else:
					b.phase = "away"
					b.wait = plan[b.i].gap


func _fill_bus() -> void:
	var k := 0
	for q in planned_bus.pax:
		var g := Guest.new()
		g.id = _seq
		_seq += 1
		g.species = q.species
		g.need = q.need
		g.line = q.line
		g.seed = q.seed
		g.open = q.open
		g.costume = q.costume
		g.x = BUS.off
		g.z = BUS.side
		g.bus = -1 if q.stays else bus.i
		g.delay = 0.7 + k * 1.05
		_plan_visit(g)
		guests.append(g)
		k += 1


## How they go about it, now that nobody runs straight to the counter.
func _plan_visit(g: Guest) -> void:
	if rules.ask_first:
		g.looks = 1 + int(rng.chance(0.35))
	g.patience = LOCAL if g.bus < 0 else 0.0
	if rules.quirks:
		Newcomers.crave(g, _craved)
	if rules.by_hand and not g.folk:
		g.order = Handmade.order(g, save.night == 1, _board)
	Warmth.plan(self, g)
	if g.folk:
		g.looks = 0
		g.patience = Callers.WAITS
	if g.duty:
		g.looks = 0


## Whoever is due by now comes round the corner.
func _send_visits() -> void:
	var gone := plan[bus.i].gap - bus.wait
	for v in visits:
		if v.gap != bus.i or v.at > gone:
			continue
		v.gap = -1
		var g := Guest.new()
		g.id = _seq
		_seq += 1
		g.species = v.pax.species
		g.need = v.pax.need
		g.line = v.pax.line
		g.seed = v.pax.seed
		g.open = v.pax.open
		g.costume = v.pax.costume
		g.folk = v.pax.folk
		g.duty = v.pax.duty
		g.side = 1 if v.east else -1
		g.bus = bus.i if v.bus else -1
		g.x = FAR.east if v.east else FAR.west
		g.z = FAR.path
		g.delay = 0.6
		g.heading = PI / -2.0 if v.east else PI / 2.0
		_plan_visit(g)
		guests.append(g)


## What the time to the bus will be when the next one on foot is due, or nothing if there is none before it.
func _next_visit() -> float:
	var at := INF
	for v in visits:
		if v.gap == bus.i:
			at = minf(at, v.at)
	return minf(bus.wait, plan[bus.i].gap - at - 0.01) if at < INF else 0.0


## Nothing to do until the next one comes.
func quiet() -> bool:
	return phase == "shift" and bus.phase == "away" and bus.wait > 3.0 and not guests.any(func(g: Guest) -> bool: return not g.state in ["helping", "leaving", "idling"])


func _wait_at_stop(dt: float) -> void:
	var b := bus
	# The driver is in no hurry while nobody has been asked anything yet.
	var asked := not rules.ask_first or guests.any(func(g: Guest) -> bool: return g.bus == b.i and not g.ready and g.state in ["waiting", "thanking", "leaving", "acting"])
	var had := b.left
	b.left -= dt * (1.0 if asked else 0.5)
	if bench:
		b.left = maxf(b.left, minf(had, 4.0))
	# Whoever lives here still has to get off.
	var aboard := rules.walk_ins and guests.any(func(g: Guest) -> bool: return g.state == "riding" and not g.side)
	var pending: Array[Guest] = []
	var running := false
	var unserved := false
	for g in guests:
		if g.bus != b.i:
			continue
		if g.state == "leaving" or g.state == "thanking" or g.state == "paying":
			running = true
		if g.state == "leaving" or g.state == "helping" or g.state == "stranded" or (g.state == "acting" and g.act and g.act.then == "leave"):
			continue
		pending.append(g)
		if g.state != "thanking":
			unserved = true
	if not b.honked and b.left < 10.0 and unserved:
		b.honked = true
		_emit({"e": "bus-honk"})
	if b.t > 1.0 and not pending and not running and not aboard:
		_shut()
	elif b.left <= 0.0:
		for g in pending:
			if g.state == "paying":
				# They can be seen counting. The driver gives them a moment.
				if b.left < -7.0:
					_unpaid(g)
			elif g.state != "thanking" and g.state != "acting":
				_strand(g)
		# The driver waits for anyone he can see running, but not for ever.
		if not running or b.left < -14.0:
			_shut()


func _shut() -> void:
	bus.phase = "shut"
	bus.t = 0.0
	_emit({"e": "bus-shut"})


func _last_bus() -> void:
	phase = "last"
	dawn = 0.0
	bus.phase = "coming"
	bus.t = 0.0
	clerk.outside = true
	_emit({"e": "last-bus"})


# ------------------------------------------------------------- guests


func _guest(g: Guest, dt: float) -> void:
	g.t += dt
	g.since += dt
	if g.says:
		g.says.t += dt
		if g.ready and g.says.tone == "chat" and g.answer <= 0.0 and g.says.t > 3.4:
			# Said in passing. They are still waiting to be asked.
			g.says = null
	var patience := dt
	if teaching:
		patience = 0.0
		if g.ready:
			# They do not start calling either.
			g.t -= dt
	elif bench and g.patience < 4.0:
		patience = 0.0
	var sp := Data.SPECIES[g.species]
	match g.state:
		"riding":
			if g.t > g.delay and g.side:
				g.state = "coming"
				g.t = 0.0
				g.path = [PackedFloat64Array([DOOR_X + g.side * 0.8, FAR.path]), PackedFloat64Array([DOOR_X - 0.1 + g.side * 0.12, -0.85])]
				_emit({"e": "arrive", "g": g})
			elif g.t > g.delay:
				g.state = "entering"
				g.t = 0.0
				var ox := rng.range(-0.3, 0.05)
				g.path = [PackedFloat64Array([DOOR_X + ox, -0.9]), PackedFloat64Array([DOOR_X + ox, 0.45])]
				_emit({"e": "alight", "g": g})
		"coming":
			if _walk(g, dt, sp.pace):
				g.state = "entering"
				g.t = 0.0
				g.path = [PackedFloat64Array([g.x, 0.45])]
		"doorstep":
			quirks.wait_outside(g, dt)
			if g.bus < 0:
				g.patience -= patience * UNASKED
				if g.patience <= 0.0:
					_give_up(g)
		"entering":
			if quirks and quirks.kept_out(g):
				return
			_browse_buys(g)
			if _walk(g, dt, sp.pace):
				if mess and not g.has_looked:
					g.has_looked = true
					if mess.sees(g):
						return
				if g.duty:
					inspector.begin(g)
				elif g.spot < 0:
					if g.looks > 0 or not _claim(g):
						_browse(g)
				elif JsMath.hypot(g.x - Shop.SPOT_X, g.z - Shop.spot_z(g.spot, dm)) < 0.12:
					_arrive(g)
				else:
					_send_to_spot(g)
		"browsing":
			_browse_buys(g)
			if g.looks <= 0 and _claim(g):
				return
			if _walk(g, dt, sp.pace * 0.8):
				g.heading = _turn(g.heading, g.face, dt * 6.0)
				if g.looks > 0:
					# Counted from when they stand there.
					g.looking += dt
					if g.looking > 2.2:
						g.looks -= 1
						if g.looks or not _claim(g):
							_browse(g)
				elif g.t > 5.5:
					_browse(g)
		"waiting":
			if quirks:
				quirks.step(g, dt)
				if g.state != "waiting":
					return
			if g.tale:
				# In the middle of something. Nobody looks at the clock.
				g.patience += dt
			if g.answer > 0.0:
				_answer(g, dt)
			elif g.stays:
				if g.ready and g.t > LINGERS:
					g.ready = false
					_depart(g)
					return
			elif g.ready:
				_call(g)
			if g.bus < 0 and rules.walk_ins and not g.stays:
				g.patience -= patience * (UNASKED if g.ready else 1.0)
				if g.patience <= 0.0:
					_give_up(g)
					return
			_walk(g, dt, sp.pace)
			g.heading = _turn(g.heading, -0.78, dt * 5.0)
			var at := _staff_side() and absf(clerk.z - g.z) < 1.4
			g.look = _damp(g.look, maxf(-0.9, minf(0.2, JsMath.atan2(clerk.x - g.x, clerk.z - g.z) - g.heading)) if at else -0.25, 5.0, dt)
			if not g.flinched:
				_flinch(g, 2.5)
		"paying":
			g.heading = _turn(g.heading, -0.78, dt * 5.0)
			g.look = _damp(g.look, maxf(-0.9, minf(0.2, JsMath.atan2(clerk.x - g.x, clerk.z - g.z) - g.heading)), 5.0, dt)
			if g.says and g.says.t > 4.0:
				g.says = null
			if g.bus < 0:
				g.patience -= patience * 0.6
				if g.patience <= 0.0:
					_unpaid(g)
		"inspecting":
			inspector.step(dt)
		"thanking":
			if g.t > 1.15:
				_spill(g)
				if callers and callers.last_words(g):
					return
				_depart(g)
				if callers:
					callers.parting(g)
		"idling":
			if _walk(g, dt, sp.pace * 0.8):
				g.heading = _turn(g.heading, g.face, dt * 5.0)
		"leaving":
			_browse_buys(g)
			if _walk(g, dt, sp.pace * (1.7 if bus.left < 6.0 and g.bus == bus.i else 1.15)):
				g.state = "gone"
		"stranded":
			if g.answer > 0.0:
				_answer(g, dt)
			if _walk(g, dt, sp.pace):
				g.heading = _turn(g.heading, g.face, dt * 5.0)
				g.patience -= patience * (0.5 if g.seat else 1.0)
				if g.patience <= 0.0:
					tally.walkouts += 1
					_lose_sale(g)
					_trust(g, -1.0)
					_emit({"e": "walkout", "g": g})
					if Data.SPECIES[g.species].human or not _TROUBLE.has(g.species):
						_go_home(g, Data.HOME.fed_up)
					else:
						_act(g, "leave", "")
					if danger:
						danger.slip("walkout", g)
		"helping":
			_help(g, dt)
		"acting":
			_scene(g, dt)


## Follow the path. True once there is nowhere left to go.
func _walk(g: Guest, dt: float, at_pace: float) -> bool:
	if not g.path:
		g.speed = maxf(0.0, g.speed - dt * 12.0)
		return true
	var to := g.path[0]
	var dx := to[0] - g.x
	var dz := to[1] - g.z
	var d := JsMath.hypot(dx, dz)
	g.speed = minf(at_pace, g.speed + dt * 9.0)
	var m := minf(d, g.speed * dt)
	if d > 0.001:
		var z_was := g.z
		g.x += (dx / d) * m
		g.z += (dz / d) * m
		g.heading = _turn(g.heading, JsMath.atan2(dx, dz) + (PI if g.species == "backwards" else 0.0), dt * 11.0)
		if z_was <= 0.5 and g.z > 0.5 and g.state == "entering":
			g.mud *= _mud_in
	g.dist += m
	if d - m < 0.03:
		g.path.remove_at(0)
	_tread(g)
	return not g.path


func _tread(g: Guest) -> void:
	if g.dist < g.step_at:
		return
	var kind := Data.SPECIES[g.species].print
	g.step_at = g.dist + Data.GAIT[kind].step
	g.foot = not g.foot
	if g.z < 0.05:
		return
	var own := g.mud
	match kind:
		"wet", "frost":
			own = 1.0
		"dust":
			own = 0.35 + g.mud * 0.6
		"soil":
			own = 0.45 + g.mud * 0.6
	if rules.dirt:
		_soft_tread(g, kind, own)
		return
	grime.stamp(kind, g.x, g.z, g.heading, g.foot, own)
	if kind == "birds":
		var x := g.x + rng.range(-0.25, 0.25)
		var z := g.z + rng.range(-0.25, 0.25)
		grime.stamp(kind, x, z, g.heading + rng.range(-0.5, 0.5), not g.foot, own)
	g.mud = maxf(0.1, g.mud * 0.962)
	# Boots pick up what is already on the floor.
	g.mud = minf(1.0, g.mud + grime.dirt_at(g.x, g.z) * 0.02)


## Most of what comes in off the street is left within a few steps of the door. After that people leave faint prints,
## except those who carry their own ground about with them.
func _soft_tread(g: Guest, kind: String, own: float) -> void:
	grime.stamp(kind, g.x, g.z, g.heading, g.foot, own, g.damp * 0.8 if g.damp > 0.12 else 0.0)
	if kind == "birds":
		grime.stamp(kind, g.x + rng.range(-0.25, 0.25), g.z + rng.range(-0.25, 0.25), g.heading + rng.range(-0.5, 0.5), not g.foot, own)
	g.damp *= 0.8
	g.mud = maxf(0.12, g.mud * (0.95 if kind == "soil" else 0.91))
	g.mud = minf(1.0, g.mud + grime.dirt_at(g.x, g.z) * 0.02)


## Now and then a cup is fuller than it looked.
func _spill(g: Guest) -> void:
	if not rules.dirt or not _DRINKS.has(g.got) or not rng.chance(0.09):
		return
	grime.splash(g.x, g.z, 0.5, 0.3, 0.8, rng)
	_emit({"e": "spill", "g": g, "x": g.x, "z": g.z})


func _spot_order() -> Array:
	var o := [1, 2, 0, 3] if dm.spots == 4 else [1, 0, 2]
	return o if rng.chance(0.55) else rng.shuffle(o)


func _claim(g: Guest) -> bool:
	# First come, first served.
	for o in guests:
		if o.state == "browsing" and o != g and o.id < g.id and o.looks <= 0:
			return false
	for i: int in _spot_order():
		if spots[i]:
			continue
		spots[i] = g
		g.spot = i
		g.state = "entering"
		g.t = 0.0
		_send_to_spot(g)
		return true
	return false


func _send_to_spot(g: Guest) -> void:
	var z := Shop.spot_z(g.spot, dm)
	var p: Variant = nav.find(g.x, g.z, Shop.SPOT_X, z)
	if p == null:
		g.path = [PackedFloat64Array([Shop.SPOT_X, z])]
	else:
		g.path = p


func _arrive(g: Guest) -> void:
	g.state = "waiting"
	g.t = 0.0
	g.x = Shop.SPOT_X
	g.z = Shop.spot_z(g.spot, dm)
	var told := g.says and g.says.tone == "hint"
	if rules.ask_first and not told:
		g.says = null
		g.ready = true
		_emit({"e": "at-counter", "g": g})
		return
	if not told:
		g.says = Guest.Says.new(g.line, "ask")
	_emit({"e": "ask", "g": g})


# ------------------------------------------------------------- asking them


## Nobody has asked yet. They let it be known, politely at first.
func _call(g: Guest) -> void:
	if g.t < [HAIL, BELL][g.calls] if g.calls < 2 else g.t < BELL + AGAIN * (g.calls - 1):
		return
	_emit({"e": "hail" if g.calls == 0 else "bell", "g": g})
	g.calls += 1


## The clerk speaks to them. They look up, and a moment later out it comes.
func _talk(g: Guest) -> void:
	if quirks and quirks.spoken_to(g):
		return
	if g.answer > 0.0:
		if g.says and g.says.tone == "chat" and g.says.t > 0.4:
			# Heard you. And?
			g.answer = 0.01
		return
	g.answer = 0.6
	_emit({"e": "talk", "g": g, "first": true})


func _answer(g: Guest, dt: float) -> void:
	g.answer -= dt
	if g.answer > 0.0:
		return
	g.answer = 0.0
	if callers and callers.first_words(g):
		return
	_ask(g)


## Out with it.
func _ask(g: Guest) -> void:
	g.ready = false
	g.t = 0.0
	g.since = 0.0
	g.says = Guest.Says.new(quirks.put(g) if quirks and not g.folk else g.line, "ask")
	if orders:
		orders.more(g)
		g.says.text = orders.words(g, g.says.text)
	if g.warm == "hot" and not save.taught.has("hot-asked"):
		save.taught.append("hot-asked")
	g.things = 1 + g.also.size() + int(quirks != null and quirks.of(g) == "pair")
	_emit({"e": "ask", "g": g})


## No bus to miss and nobody to blame: a shrug, and off they go.
func _give_up(g: Guest) -> void:
	tally.walkouts += 1
	_lose_sale(g)
	g.ready = false
	_emit({"e": "walkout", "g": g})
	_walk_off(g)
	g.says = Guest.Says.new(Data.NO_MORE[g.id % Data.NO_MORE.size()], "note")
	if danger:
		danger.slip("walkout", g)


## One look at the floor, and they go.
func put_off(g: Guest, words: String) -> void:
	tally.put_off += 1
	_lose_sale(g)
	g.ready = false
	_walk_off(g)
	g.says = Guest.Says.new(words, "note")


func _browse(g: Guest) -> void:
	g.state = "browsing"
	g.t = 0.0
	g.looking = 0.0
	var cands: Array[PackedFloat64Array] = []
	for s in slots:
		if s.uid < 0 or not s.state.product:
			continue
		var tx := floori(s.x)
		var tz := floori(s.z)
		for side in _SIDES:
			if not nav.open(tx + side.x, tz + side.y, false):
				continue
			var x := tx + side.x + 0.5
			var z := tz + side.y + 0.5
			if _crowded(g, x, z, 0.8):
				continue
			cands.append(PackedFloat64Array([x + side.x * -0.12, z + side.y * -0.12, JsMath.atan2(-float(side.x), -float(side.y))]))
	if not cands:
		return
	var c: PackedFloat64Array = rng.pick(cands)
	g.path = _way(g.x, g.z, c[0], c[1])
	g.face = c[2]


## Somebody else is there, or on their way there.
func _crowded(g: Guest, x: float, z: float, room: float) -> bool:
	for o in guests:
		if o != g and JsMath.hypot(o.bound_x() - x, o.bound_z() - z) < room:
			return true
	return false


## Small things people pick up because they are standing next to them.
func _browse_buys(g: Guest) -> void:
	if g.z < 0.2:
		return
	if not _rolled.has(g.id):
		_rolled[g.id] = {}
	var seen := _rolled[g.id]
	if not g.flinched:
		_flinch(g, 1.4)
	if g.state == "acting":
		return
	# Asking an object for something is slow, and nearly everything is too far away.
	var gx := g.x
	var gz := g.z
	for i in _tempting.size():
		var dx := _tempting_x[i] - gx
		var dz := _tempting_z[i] - gz
		if dx > 1.55 or dx < -1.55 or dz > 1.55 or dz < -1.55:
			continue
		var s := _tempting[i]
		if g.bought >= 2 or not s.state.qty or JsMath.hypot(dx, dz) > 1.55 or seen.has(s):
			continue
		var p := s.state.product
		seen[s] = true
		if _upsets(p, g.species):
			continue
		if not rng.chance((0.62 if Shop.has(save, "fossil") else 0.4) + (0.2 if s.kind == "bin" else 0.0)):
			continue
		s.state.qty -= 1
		g.bought += 1
		var price := Data.PRODUCTS[p].price
		save.money += price
		tally.impulse += price
		tally.cost += Data.PRODUCTS[p].cost
		_emit({"e": "impulse", "g": g, "id": p, "ref": s, "price": price})
	for c in _coins:
		if seen.has(c) or JsMath.hypot(c.x - g.x, c.z - g.z) > 1.9:
			continue
		seen[c] = true
		if not rng.chance(c.p):
			continue
		save.money += c.pay
		tally.coins += c.pay
		_emit({"e": "coin", "g": g, "x": c.x, "z": c.z, "amount": c.pay})


static func _upsets(product: String, species: String) -> bool:
	for tag in Data.PRODUCTS[product].tags:
		if Data.SPECIES[species].harm.has(tag):
			return true
	return false


## Beetroots and marble both know what vinegar is for.
func _flinch(g: Guest, r: float) -> void:
	if not Data.SPECIES[g.species].harm.has("sour"):
		return
	for s in _sour:
		if not s.state.qty or JsMath.hypot(s.x - g.x, s.z - g.z) > r:
			continue
		g.flinched = true
		_harm(g, "pickles", false)
		return


func _depart(g: Guest) -> void:
	_leave_spot(g)
	g.says = null
	g.mood = "neutral"
	if g.bus < 0 and rules.walk_ins:
		_walk_off(g)
		return
	if g.bus == bus.i and bus.phase == "away" and phase == "shift":
		_idle(g)
		return
	if g.bus != bus.i or (bus.phase != "open" and bus.phase != "coming"):
		if rules.missed:
			_miss(g)
			return
		_start_helping(g)
		return
	g.state = "leaving"
	g.t = 0.0
	g.path = _way(g.x, g.z, DOOR_X + 0.32, 0.4)
	g.path.append_array([PackedFloat64Array([DOOR_X + 0.34, -0.9]), PackedFloat64Array([BUS.on, -2.85]), PackedFloat64Array([BUS.on, BUS.side])])


## Whoever has not come in yet has no way out to look for.
func _to_door(g: Guest) -> Array[PackedFloat64Array]:
	var none: Array[PackedFloat64Array] = []
	return none if g.state == "doorstep" or g.z < -0.3 else _way(g.x, g.z, DOOR_X + 0.3, 0.4)


## Home, one way or the other along the pavement.
func _walk_off(g: Guest) -> void:
	_leave_spot(g)
	g.state = "leaving"
	g.t = 0.0
	g.path = _to_door(g)
	g.path.append_array([PackedFloat64Array([DOOR_X + 0.3, -0.9]), PackedFloat64Array([FAR.west if rng.chance(0.5) else FAR.east, FAR.path])])


## Has what they came for, and time until the bus. A seat if there is one, else the window.
func _idle(g: Guest) -> void:
	g.state = "idling"
	g.t = 0.0
	if not _sit(g):
		_stand_somewhere(g)
		g.face = PI if g.path and g.bound_z() < 2.0 else -0.4


func _leave_spot(g: Guest) -> void:
	if g.spot >= 0:
		spots[g.spot] = null
	g.spot = -1


func _leave_seat(g: Guest) -> void:
	for s in _seats:
		if s.by == g:
			s.by = null
	g.seat = false


func _go_home(g: Guest, text: String) -> void:
	_leave_spot(g)
	_leave_seat(g)
	g.says = Guest.Says.new(text, "note")
	g.state = "leaving"
	g.t = 0.0
	g.bus = -1
	g.path = _to_door(g)
	g.path.append_array([PackedFloat64Array([DOOR_X + 0.3, -0.9]), PackedFloat64Array([-5.0 if rng.chance(0.5) else 14.0, -1.6])])


## What somebody wants back for the taxi, and for having stood there.
const TAXI := 4.0
## The bus somebody has missed already. The lamp is for the bus, the money for each of them.
var _missed := -1


## The bus has gone without them. They say what they think of that and walk out.
func _miss(g: Guest) -> void:
	tally.stranded += 1
	_lose_streak()
	_trust(g, -1.0)
	var fee := minf(TAXI, save.money)
	save.money -= fee
	tally.fined += fee
	g.ready = false
	g.mood = "upset"
	var all: Array = Data.MISSED.get(g.species, Data.MISSED.person)
	_go_home(g, "")
	g.says = Guest.Says.new(all[(g.id + save.night) % all.size()], "upset")
	_emit({"e": "strand", "g": g, "fee": fee})
	if danger and _missed != bus.i:
		_missed = bus.i
		danger.slip("missed", g)


func _strand(g: Guest) -> void:
	if rules.missed:
		_miss(g)
		return
	_leave_spot(g)
	g.state = "stranded"
	g.t = 0.0
	g.mood = "upset"
	g.patience = 48.0
	tally.stranded += 1
	_lose_streak()
	if rules.ask_first and (g.ready or not g.says):
		g.ready = true
		g.answer = 0.0
		g.says = null
	elif not g.says or g.says.tone == "thanks":
		g.says = Guest.Says.new(g.line, "ask")
	if not _sit(g):
		var z := _stand_somewhere(g)
		g.face = 0.3 if z < 2.0 else -0.4
	_emit({"e": "strand", "g": g})


## On the bench, if there is a place on it.
func _sit(g: Guest) -> bool:
	for s in _seats:
		if s.by:
			continue
		s.by = g
		g.seat = true
		g.path = _way(g.x, g.z, s.x, s.z)
		g.path.append(PackedFloat64Array([s.x, s.z]))
		g.face = s.h
		return true
	return false


## Out of everybody's way. Returns how far from the window that is.
func _stand_somewhere(g: Guest) -> float:
	var x := 3.5
	var z := 1.5
	for p: Array in [[2.5, 0.55], [5.5, 0.55], [6.5, 1.5], [3.4, dm.d - 0.6], [4.5, dm.d - 0.6], [2.4, dm.d - 0.6]]:
		if nav.open(floori(p[0]), floori(p[1]), false) and not _crowded(g, p[0], p[1], 0.7):
			x = p[0]
			z = p[1]
			break
	g.path = _way(g.x, g.z, x, z)
	return z


# ------------------------------------------------------------- helping out


func _start_helping(g: Guest) -> void:
	_leave_seat(g)
	g.state = "helping"
	g.t = 0.0
	g.got = ""
	g.mood = "neutral"
	g.says = Guest.Says.new(Data.SPECIES[g.species].job_line, "note")
	g.chore = Guest.Chore.new()
	tally.helped += 1
	_emit({"e": "help", "g": g})


func _help(g: Guest, dt: float) -> void:
	var c := g.chore
	if g.says and g.says.t > 5.0:
		g.says = null
	var at_pace := Data.SPECIES[g.species].pace * 1.1
	c.t -= dt
	match c.step:
		"idle":
			_walk(g, dt, at_pace)
			if c.t > 0.0:
				return
			var low := _lowest(0.65) if Data.SPECIES[g.species].job == "stock" else null
			c.ref = low
			if low:
				c.step = "fetch"
				g.path = _way(g.x, g.z, 0.8, Shop.stock_z(dm.d), true)
			else:
				var p := _dirtiest()
				if not p:
					c.t = 1.5
					return
				g.path = _way(g.x, g.z, p[0], p[1])
				c.step = "go"
		"fetch":
			if not _walk(g, dt, at_pace):
				return
			g.got = c.ref.state.product
			var at := frontage(c.ref, g.x, g.z, c.ref.uid < 0)
			if at:
				g.path = _way(g.x, g.z, at[0], at[1], true)
			else:
				g.path = []
			c.step = "go"
		"go":
			if not _walk(g, dt, at_pace):
				return
			c.step = "do"
			c.t = 0.5 if c.ref else 2.4
		_:
			if not c.ref:
				var a := g.t * 4.5
				grime.mop(maxf(0.3, g.x + JsMath.sin(a) * 0.4), maxf(0.3, g.z + JsMath.cos(a * 0.7) * 0.4), 0.46, dt, 0.8)
				g.speed = 0.0
			if c.t > 0.0:
				return
			if c.ref:
				_fill(c.ref)
				g.got = ""
			c.ref = null
			c.step = "idle"
			c.t = 0.5


func _lowest(under: float) -> SlotRef:
	var best: SlotRef = null
	for s in slots:
		if not s.state.product or Shop.is_machine(s.kind) or rules.finite and not Stockroom.has(save, s.state.product):
			continue
		var f := float(s.state.qty) / Shop.cap_of(save, s.kind)
		if f < under:
			under = f
			best = s
	return best


## [x, z], or empty if nowhere is worth it.
func _dirtiest() -> PackedFloat64Array:
	var best := PackedFloat64Array()
	var v := 0.1
	for i in 22:
		# Half the guesses go where the clerk needs to see.
		var near := rng.chance(0.5)
		var x := rng.range(2.2, 4.3) if near else rng.range(2.0, dm.w - 0.4)
		var z := rng.range(1.4, minf(7.0, dm.d - 0.5)) if near else rng.range(0.4, dm.d - 0.4)
		if not nav.open(floori(x), floori(z), false):
			continue
		var d := grime.dirt_near(x, z, 0.5) * (1.3 if near else 1.0)
		if d > v:
			v = d
			best = PackedFloat64Array([x, z])
	return best


## Where to stand to use a product place, nearest to (x, z), as [x, z]. Empty if there is no way to it.
func frontage(s: SlotRef, x: float, z: float, staff := true) -> PackedFloat64Array:
	if s.uid < 0:
		return PackedFloat64Array([0.62, s.z])
	var tx := floori(s.x)
	var tz := floori(s.z)
	var best := PackedFloat64Array()
	var bd := 1e9
	for side in _SIDES:
		if not nav.open(tx + side.x, tz + side.y, staff):
			continue
		var p := PackedFloat64Array([tx + side.x + 0.5 - side.x * 0.1, tz + side.y + 0.5 - side.y * 0.1])
		var path: Variant = nav.find(x, z, p[0], p[1], staff)
		if path == null:
			continue
		var far := 0.0
		var ax := x
		var az := z
		for q: PackedFloat64Array in path:
			far += JsMath.hypot(q[0] - ax, q[1] - az)
			ax = q[0]
			az = q[1]
		if far < bd:
			bd = far
			best = p
	return best


func _fill(s: SlotRef) -> int:
	if rules.finite:
		# A helper has been behind the curtain for it.
		var got := Stockroom.fetch(save, s.state.product, Shop.cap_of(save, s.kind) - s.state.qty)
		s.state.qty += got
		if got:
			_emit({"e": "restock", "ref": s, "cost": 0.0})
		return got
	var cost := Data.PRODUCTS[s.state.product].cost
	var cap := Shop.cap_of(save, s.kind)
	var n := 0
	while s.state.qty < cap and save.money >= cost:
		s.state.qty += 1
		save.money -= cost
		n += 1
	if not n:
		_emit({"e": "broke"})
		return 0
	tally.stock += n * cost
	_emit({"e": "restock", "ref": s, "cost": n * cost})
	return n


# ------------------------------------------------------------- boxes, the stockroom and the van


func _goods(dt: float) -> void:
	porter.step(dt)
	var c := clerk
	var s := c.filling
	if not s:
		return
	if not c.crate or c.box != s.state.product or s.state.qty >= Shop.cap_of(save, s.kind) or JsMath.hypot(s.x - c.x, s.z - c.z) > 1.7:
		c.filling = null
		return
	_piece -= dt
	if _piece > 0.0:
		return
	_piece = PIECE
	c.crate -= 1
	s.state.qty += 1
	_emit({"e": "stocked", "id": c.box, "ref": s, "left": c.crate})
	if not c.crate:
		if rules.orders:
			c.empty = true
			c.box = ""
			c.filling = null
			_emit({"e": "emptied"})
		else:
			_arms_free()
	_count_loose()


## The basket that goes back and forth is standing about somewhere, empty.
func basket_out() -> bool:
	return boxes.any(func(b: GoodsBox) -> bool: return not b.n)


## Pieces that fit in a box, or on the trolley.
func box_size() -> int:
	return Stockroom.BOX * (2 if save.up.get("trolley", 0) else 1)


## Out from behind the curtain with a box of this. False if there is none.
func fetch_box(id: String) -> bool:
	rummaging = false
	var n := Stockroom.fetch(save, id, box_size())
	if not n:
		return false
	_take_up(id, n)
	return true


func _lift(b: GoodsBox) -> void:
	boxes.erase(b)
	for o in boxes:
		if o.x == b.x and o.z == b.z and o.level > b.level:
			o.level -= 1
	_take_up(b.id, b.n)


func _take_up(id: String, n: int) -> void:
	_empty_hands()
	clerk.box = id
	clerk.crate = n
	clerk.empty = not n
	_count_loose()
	_emit({"e": "crate", "on": true})


func _arms_free() -> void:
	clerk.crate = 0
	clerk.empty = false
	clerk.box = ""
	clerk.filling = null
	_count_loose()
	_emit({"e": "crate", "on": false})


## The box goes on the floor beside you, out of the way.
func set_down() -> void:
	var c := clerk
	if not c.crate and not c.empty:
		return
	if rules.finite:
		var b := GoodsBox.new(c.box, c.crate, 0.27, clampf(c.z + 0.62, 0.9, dm.d - 1.3))
		if not _staff_side():
			var n := nav.nearest(c.x + _fx * 0.55, c.z + _fz * 0.55, true)
			b.x = clampf(c.x + _fx * 0.55, n.x + 0.28, n.x + 0.72)
			b.z = clampf(c.z + _fz * 0.55, n.y + 0.28, n.y + 0.72)
		for o in boxes:
			if JsMath.hypot(o.x - b.x, o.z - b.z) < 0.3:
				b.x = o.x
				b.z = o.z
				b.level = maxi(b.level, o.level + 1)
		boxes.append(b)
	_arms_free()


func _on_top(b: GoodsBox) -> bool:
	return not boxes.any(func(o: GoodsBox) -> bool: return o.x == b.x and o.z == b.z and o.level > b.level)


## Whatever its shelf needs most comes last.
func by_need(cart: Dictionary) -> Array:
	var ids := cart.keys()
	var full := func(id: String) -> float:
		var s := Stockroom.shelves(save, id)
		return float(s.out) / s.room if s.room else 2.0
	ids.sort_custom(func(a: String, b: String) -> bool: return full.call(a) > full.call(b))
	return ids


## {id: pieces} as boxes by the door, without anybody bringing them. What finds no room there goes behind the curtain.
func unload(cart: Dictionary) -> void:
	van = {"t": 0.0, "cart": cart.duplicate()}
	porter.hurry()


## Pays for {id: boxes} and sends for it. False if there is not enough money, or the van is out already.
func send_van(cart: Dictionary) -> bool:
	if van or not Stockroom.order(save, cart, true):
		return false
	tally.van += Stockroom.EXPRESS
	var pieces := {}
	for id: String in cart:
		pieces[id] = cart[id] * Stockroom.BOX
	van = {"t": Delivery.AFTER, "cart": pieces}
	_count_loose()
	_emit({"e": "van", "on": true})
	return true


## Every box goes behind the curtain.
func _clear_away() -> void:
	_count_loose()
	for id in save.loose:
		Stockroom.put(save, id, save.loose[id])
	boxes.clear()
	van = {}
	porter = Delivery.new(self)
	rummaging = false
	clerk.crate = 0
	clerk.empty = false
	clerk.box = ""
	clerk.filling = null
	_count_loose()


func _count_loose() -> void:
	var all := save.loose
	all.clear()
	for b in boxes:
		if b.n:
			all[b.id] = all.get(b.id, 0) + b.n
	if clerk.crate:
		all[clerk.box] = all.get(clerk.box, 0) + clerk.crate
	for id: String in van.get("cart", {}):
		all[id] = all.get(id, 0) + van.cart[id]


func _lose_sale(g: Guest) -> void:
	tally.lost += Data.PRODUCTS[g.want().item].price


# ------------------------------------------------------------- when it goes wrong


func _lose_streak() -> void:
	if streak >= 3:
		_emit({"e": "streak-lost", "was": streak})
	streak = 0


func _harm(g: Guest, id: String, handed: bool) -> void:
	g.harmed = true
	g.tries += 1
	tally.harmed += 1
	if handed or not danger:
		_lose_streak()
	var knew := save.burned.has(g.species)
	if not knew:
		save.burned.append(g.species)
	_trust(g, -0.5 if handed else 0.0)
	_emit({"e": "harm", "g": g, "id": id})
	_act(g, "back", id)
	if danger and handed:
		danger.slip("harm", g)
	elif danger and knew and not _vinegar:
		# A jar left where they walk past. Nobody can know that the first time, and once a night is enough to say so.
		_vinegar = true
		danger.slip("wrong", g)


func _act(g: Guest, then: String, id: String) -> void:
	var a := Guest.Act.new()
	a.dur = _TROUBLE.get(g.species, 2.4)
	a.x = g.x
	a.z = g.z
	a.then = then
	if g.species == "moth":
		var bd := 1e9
		for i in tubes.size():
			var d := JsMath.hypot(tube_at[i][0] - g.x, tube_at[i][1] - g.z)
			if tubes[i] > 0.5 and d < bd:
				bd = d
				a.tube = i
	g.state = "acting"
	g.t = 0.0
	g.path = []
	g.ready = false
	g.answer = 0.0
	g.looks = 0
	g.act = a
	g.mood = "worried"
	if id:
		g.says = Guest.Says.new(Data.SPECIES[g.species].harm_line, "upset")
	_emit({"e": "incident", "g": g, "species": g.species, "x": g.x, "z": g.z})


## Once per scene, when it is this far in.
static func _cue(a: Guest.Act, at: float) -> bool:
	if a.fired or a.t < at:
		return false
	a.fired = true
	return true


func _scene(g: Guest, dt: float) -> void:
	var a := g.act
	a.t += dt
	match g.species:
		"moth":
			if _cue(a, 1.2) and a.tube >= 0:
				tubes[a.tube] = 0.0
				grime.splash(tube_at[a.tube][0], tube_at[a.tube][1], 0.6, 0.35, 0.0, rng)
				_emit({"e": "tube", "i": a.tube, "on": false})
		"reservoir":
			if _cue(a, 0.5):
				# Ruins the visit, and leaves the best floor you have ever seen.
				grime.splash(g.x, g.z, 2.3, -0.9, 1.0, rng)
				zones.append(Zone.new("puddle", g.x, g.z, 1.7, 15.0))
		"beetroot":
			if not g.path:
				var x := rng.range(2.2, dm.w - 0.5)
				var z := rng.range(0.6, dm.d - 0.5)
				if nav.open(floori(x), floori(z), false):
					g.path = _way(g.x, g.z, x, z)
			g.mud = 1.0
			_walk(g, dt, 4.4)
			if rng.chance(dt * 7.0):
				grime.splash(g.x, g.z, 0.42, 0.5, 0.0, rng)
		"pigeons":
			if _cue(a, 0.1):
				_knock(4)
				for i in 9:
					var x := rng.range(2.0, dm.w)
					grime.splash(x, rng.range(0.3, dm.d), 0.35, 0.3, 0.0, rng)
		"frost":
			if _cue(a, 0.6):
				zones.append(Zone.new("ice", g.x + 0.4, g.z + 0.3, 1.7, 34.0))
				grime.splash(g.x + 0.4, g.z + 0.3, 1.7, -0.5, 1.0, rng)
		"fossil":
			if _cue(a, 0.5):
				_knock(3)
				# The driver heard that.
				if bus.phase == "open" and bus.left > 14.0:
					bus.left -= 8.0
				for o in guests:
					if o != g and o.state == "waiting":
						o.mood = "worried"
		"signal":
			if _cue(a, 0.4):
				_dark = 9.0
				_emit({"e": "power", "on": false})
	if a.t < a.dur:
		return
	g.act = null
	if a.then == "leave" or (g.bus != bus.i and g.tries > 0 and g.spot < 0):
		_go_home(g, Data.HOME.after)
		return
	g.mood = "neutral"
	g.says = Guest.Says.new(g.want().hint, "hint")
	g.state = "entering"
	g.t = 0.0
	if g.spot >= 0:
		_send_to_spot(g)
	elif bus.left <= 0.0 and g.bus == bus.i:
		_strand(g)


func _knock(n: int) -> void:
	var full: Array[SlotRef] = []
	for s in slots:
		if s.uid >= 0 and s.state.qty > 0 and not Shop.is_machine(s.kind) and s.kind != "fridge":
			full.append(s)
	if not full:
		return
	for i in n:
		var s: SlotRef = rng.pick(full)
		if not s.state.qty:
			continue
		s.state.qty -= 1
		tally.waste += Data.PRODUCTS[s.state.product].cost
		var x := s.x + rng.range(-0.6, 0.6)
		grime.splash(x, s.z + rng.range(0.4, 0.8), 0.3, 0.35, 0.0, rng)
		_emit({"e": "knock", "id": s.state.product, "ref": s})


# ------------------------------------------------------------- serving


## The hand-over. Everything in the game comes down to this.
func offer(g: Guest) -> void:
	var c := clerk
	if g.ready:
		_talk(g)
		return
	if g.tale or g.laid:
		return
	if quirks and quirks.of(g) == "wind" and g.wound <= 0.0:
		quirks.wind(g)
		return
	if not c.hands:
		_emit({"e": "talk", "g": g})
		return
	if g.state != "waiting" and g.state != "stranded":
		return
	var id: String = c.hands[-1]
	var want := g.want()
	if orders and orders.takes_along(g, id):
		return
	if id != want.item or g.main:
		if _upsets(id, g.species):
			_harm(g, id, true)
			return
		g.tries += 1
		g.t = 0.0
		tally.refused += 1
		_lose_streak()
		var shrug: String = Data.SHRUGS.get(g.species, {}).get(id, "")
		g.says = Guest.Says.new(shrug + " " + want.hint if shrug and g.tries == 1 else want.hint, "hint")
		if g.main:
			g.says.text = orders.words(g, "")
		else:
			g.says.text += Warmth.again(g)
		var free := _first_guess(g)
		_emit({"e": "refuse", "g": g, "id": id, "free": free} if free else {"e": "refuse", "g": g, "id": id})
		if danger and not free:
			danger.slip("wrong", g)
		return
	if quirks and quirks.held_out(g, id):
		return
	c.hands.pop_back()
	var how := {"grade": "", "faults": []}
	var fresh := false
	var m := {"id": id, "how": {}}
	if rules.warm and Warmth.can(id) or rules.by_hand and Handmade.makes(id):
		var i := _right_one(g, c.made, id)
		# One that has not been in the microwave is there as well, and is what they want.
		var plain := i < 0 and g.warm != "hot" and Warmth.hot(c.made, id) > 0 and c.made.filter(func(o: Dictionary) -> bool: return o.id == id).size() <= c.hands.count(id)
		if i >= 0:
			m = c.made.pop_at(i)
		elif not plain:
			m = _how_of(id)
	if rules.by_hand and Handmade.makes(id):
		if g.order and m.how:
			how = Handmade.judge(id, g.order, m.how)
		elif g.order and g.ordered and id == "sandwich":
			# They have said how they like it, and get the one out of the fridge.
			how = Handmade.judge(id, g.order, {"made": SandwichPrep.PACKET})
		fresh = not m.how.is_empty() and how.grade != "wrong"
		if orders and Orders.cold(m) and how.grade != "wrong":
			how = {"grade": "nearly", "faults": [Data.ALSO.cold]}
			fresh = false
	how = Warmth.judge(g, id, m, how)
	g.warmed = g.warm == "hot" and Warmth.can(id) and Warmth.right(g, m)
	if quirks and quirks.of(g) == "pair" and not g.so_far:
		# One for these hands. There are others.
		g.so_far = _price(g, id, fresh)
		tally.cost += Data.PRODUCTS[id].cost
		quirks.learn(g)
		g.t = 0.0
		g.says = Guest.Says.new(Data.NEWCOMER_WORDS.pair, "ask")
		_emit({"e": "half", "g": g, "id": id})
		return
	if orders and orders.keeps(g, id, how, fresh):
		return
	if g.last:
		# They had something from the list before. This is what goes over the counter now.
		g.last = id
	_takes(g, id, how, fresh)


## Nobody can know what somebody wants whom they have never served. Once with each kind it costs the tip and the time, and
## no light.
func _first_guess(g: Guest) -> bool:
	if not danger or teaching or not rules.first_guess or g.main or save.taught.has("guess-" + g.species):
		return false
	save.taught.append("guess-" + g.species)
	return true


## The driver has seen it, and waits a little longer. Never longer than they would have for a full shop.
func _earn(g: Guest, why: String, secs: float) -> void:
	if not rules.earned or bus.phase != "open" or bus.left <= 0.0:
		return
	var more := roundf(minf(secs, bus.dwell - bus.left))
	if more < 1.0:
		return
	bus.left += more
	tally.earned += more
	_emit({"e": "earned", "g": g, "secs": more, "why": why})


## Everything they came for is in their hands.
func _well(g: Guest, how: Dictionary) -> void:
	if g.tries or how.grade == "wrong" or g.state == "stranded":
		return
	var quick := g.since <= FAST + FAST_MORE * (g.things - 1)
	_earn(g, "fast" if quick else "right", EARNS.right + (EARNS.fast if quick else 0.0))


func _price(g: Guest, id: String, fresh: bool) -> float:
	return g.pays if g.pays else Data.PRODUCTS[id].price + (Handmade.FRESH.get(id, 0.0) if fresh else 0.0) + (Warmth.EXTRA if g.warmed and id == g.want().item else 0.0)


## It is theirs. Most people then put money on the counter and wait for what they are owed.
func _takes(g: Guest, id: String, how := {"grade": "", "faults": []}, fresh := false) -> void:
	var late := g.state == "stranded"
	var price := _price(g, id, fresh) + g.so_far
	_well(g, how)
	if rules.change and not late and not g.pays:
		var b := Bill.of(price, _purse, save.night, save.night == 1 and tally.served < 2)
		if b.due > 0.001:
			b.sale = {"id": id, "how": how, "price": price}
			g.bill = b
			g.state = "paying"
			g.t = 0.0
			g.got = id
			g.says = null
			_emit({"e": "hand", "g": g, "id": g.last if g.last else id})
			_emit({"e": "pays", "g": g, "price": price, "given": b.given, "due": b.due})
			return
	_sold(g, id, how, price, late)


## So much goes back to them over the counter. Too little, and they say so. Too much, and some of them do.
func settle(g: Guest, back: float) -> void:
	bench = {}
	if g.state != "paying" or not g.bill:
		return
	var off: float = back - g.bill.due
	g.t = 0.0
	if off < -0.01:
		g.short += 1
		tally.miscounted += 1
		_lose_streak()
		g.says = Guest.Says.new(Data.NEWCOMER_WORDS.short % _said(-off), "upset")
		_emit({"e": "change", "g": g, "right": false, "short": -off, "over": 0.0})
		danger.slip("change", g)
		return
	var sale: Dictionary = g.bill.sale
	g.bill = {}
	var honest := off > 0.01 and _purse.randf() < 0.4
	if off > 0.01:
		tally.miscounted += 1
		if not honest:
			tally.over += off
			save.money = maxf(0.0, save.money - off)
	_emit({"e": "change", "g": g, "right": off <= 0.01, "short": 0.0, "over": 0.0 if honest else maxf(0.0, off)})
	if off <= 0.01 and not g.short:
		_earn(g, "change", EARNS.change)
	_sold(g, sale.id, sale.how, sale.price, false, true, off > 0.01 or g.short > 0)
	if honest:
		g.says.text = "%s %s" % [Data.NEWCOMER_WORDS.over, g.says.text]


static func _said(sum: float) -> String:
	return "€%d" % roundi(sum) if is_equal_approx(sum, roundf(sum)) else "€%.2f" % sum


## They had to run, with what they came for and the money still in their hand.
func _unpaid(g: Guest) -> void:
	if bench.get("till") == g:
		bench = {}
	tally.unpaid += g.bill.price
	tally.cost += Data.PRODUCTS[g.bill.sale.id].cost
	g.bill = {}
	_lose_streak()
	_emit({"e": "unpaid", "g": g})
	_depart(g)
	g.says = Guest.Says.new(Data.NEWCOMER_WORDS.unpaid, "note")
	if danger:
		danger.slip("change", g)


## Paid for. `handed`: they have had it in their hands since they put the money down.
func _sold(g: Guest, id: String, how: Dictionary, price: float, late: bool, handed := false, slipped := false) -> void:
	var want := g.want()
	var perfect: bool = g.tries == 0 and not late and how.grade != "wrong" and not slipped
	var hurry := 0.0 if late else maxf(0.0, bus.left / bus.dwell)
	if rules.walk_ins and not late and (g.bus < 0 or bus.phase == "away"):
		# Nobody is running for anything. A decent tip for not being kept waiting.
		hurry = 0.6 * (minf(1.0, g.patience / LOCAL) if g.bus < 0 else 1.0)
	if perfect:
		streak += 1
		if danger:
			danger.right()
	elif g.tries or slipped or how.grade == "wrong":
		streak = 0
	tally.best = maxi(tally.best, streak)
	var lamp := 1.0 if g.species == "moth" and Shop.count(save, "lamp") else 0.0
	var tip := 0.0
	if not late and how.grade != "wrong":
		tip = (0.5 if how.grade == "right" else 0.0) + _half((price * 0.32 * hurry + (0.6 if perfect else 0.0) + lamp) * _mult + (mini(6, streak - 1) * 0.5 if perfect else 0.0))
	if special == "moon":
		tip = _half(tip * Specials.GENEROUS)
	save.money += price + tip
	tally.sales += price
	tally.cost += Data.PRODUCTS[id].cost
	tally.botched += int(how.grade == "wrong")
	tally.tips += tip
	tally.served += 1
	if perfect:
		tally.perfect += 1
	g.got = id
	g.mood = "happy"
	g.state = "thanking"
	g.t = 0.0
	g.says = Guest.Says.new(want.thanks, "thanks")
	if how.grade == "nearly":
		g.says.text = "%s %s" % [how.faults[0], want.thanks]
	elif how.grade == "wrong":
		# They drink it all the same.
		g.says = Guest.Says.new(" ".join(how.faults.slice(0, 2)), "note")
		g.mood = "neutral"
	var e := {"e": "serve", "g": g, "id": id, "price": price, "tip": tip, "streak": streak, "perfect": perfect, "grade": how.grade}
	if handed:
		e.handed = true
	elif g.last:
		e.given = g.last
	_emit(e)
	if house:
		house.sold(id)
	if g.folk:
		callers.settle(g)
		return
	if not save.met.has(g.species):
		save.met.append(g.species)
		_emit({"e": "met", "species": g.species})
	var k := Shop.learned_key(g.species, g.need)
	if not save.learned.has(k) and not g.wish:
		save.learned.append(k)
		_emit({"e": "learned", "species": g.species, "need": g.need})
	_trust(g, -0.25 if how.grade == "wrong" else (1.0 if perfect else 0.5) + (0.25 if how.grade == "right" else 0.0))


func _trust(g: Guest, d: float) -> void:
	if g.species == "person" or not d:
		return
	var was := Shop.trust_level(save, g.species)
	save.trust[g.species] = maxf(0.0, save.trust.get(g.species, 0.0) + d)
	var now := Shop.trust_level(save, g.species)
	if now <= was:
		return
	_emit({"e": "trust", "species": g.species, "level": now, "g": g})
	if now == 3 and not Shop.has(save, g.species) and not Data.SPECIES[g.species].extra:
		save.found.append(g.species)
		g.open = true
		g.says = null
		_emit({"e": "keepsake", "species": g.species, "g": g})


# ------------------------------------------------------------- the clerk


## People who walk into each other step aside.
func _shuffle(dt: float) -> void:
	var shove := minf(1.0, dt * 8.0)
	var many := guests.size()
	var xs := PackedFloat64Array()
	var zs := PackedFloat64Array()
	for g in guests:
		xs.append(g.x)
		# Whoever is still on the bus is as good as outside.
		zs.append(g.z if g.state != "riding" else -9.0)
	for i in many:
		if zs[i] < 0.2:
			continue
		for j in range(i + 1, many):
			var dx := xs[j] - xs[i]
			var dz := zs[j] - zs[i]
			if dx > 0.5 or dx < -0.5 or dz > 0.5 or dz < -0.5 or zs[i] < 0.2 or zs[j] < 0.2:
				continue
			var d := JsMath.hypot(dx, dz)
			if d > 0.5 or d < 1e-4:
				continue
			var a := guests[i]
			var b := guests[j]
			var k := ((0.5 - d) / d) * shove * 0.5
			_nudge(a, dx * k * -1.0, dz * k * -1.0)
			_nudge(b, dx * k, dz * k)
			xs[i] = a.x
			zs[i] = a.z
			xs[j] = b.x
			zs[j] = b.z


func _nudge(g: Guest, dx: float, dz: float) -> void:
	if g.path and nav.open(floori(g.x + dx), floori(g.z + dz), g.state == "helping"):
		g.x += dx
		g.z += dz


## Is the stick far enough over to mean it?
static func _pushed(mx: float, mz: float) -> bool:
	return (mx or mz) and JsMath.hypot(mx, mz) > 0.15


func _move_clerk(dt: float, inp: NightInput) -> void:
	var c := clerk
	var mx := inp.mx
	var mz := inp.mz
	if _pushed(mx, mz):
		c.path = []
		c.then = null
	elif c.path:
		var dx := c.path[0][0] - c.x
		var dz := c.path[0][1] - c.z
		var d := JsMath.hypot(dx, dz)
		c.stall = c.stall + dt if c.speed < 0.25 else 0.0
		if rules.finite:
			# Brushing a corner to and fro is not standing still, and gets nobody anywhere either.
			if c.aim != c.path[0]:
				c.aim = c.path[0].duplicate()
				c.nearest = INF
			if d < c.nearest - 0.01:
				c.nearest = d
				c.held = 0.0
			else:
				c.held += dt
		if d < 0.09 or c.stall > 0.4 or c.held > 0.7:
			c.path.remove_at(0)
			c.stall = 0.0
			c.held = 0.0
			c.nearest = INF
		else:
			var slow := minf(1.0, 0.35 + d * 1.8) if c.path.size() == 1 else 1.0
			mx = (dx / d) * slow
			mz = (dz / d) * slow
		if not c.path:
			mx = 0.0
			mz = 0.0
			var then: Variant = c.then
			c.then = null
			if then:
				_face(then)
				interact(then)
	var mop := Data.MOP[save.up.get("mop", 0)]
	if inp.mop and c.empty:
		set_down()
	c.mopping = inp.mop and not c.crate and c.z > 0.0 and not mop_at
	if inp.mop and mop_at:
		_empty_handed += dt
		if _empty_handed > 0.35:
			_empty_handed = -6.0
			_emit({"e": "no-mop"})
	var zone := _slippery(c.x, c.z)
	var slip := (2.2 if zone.kind == "ice" else 5.0) if zone and not Shop.has(save, "beetroot") else 34.0
	var top := pace * (mop.pace if c.mopping else 1.0) * (0.86 if c.crate else 1.0) * (0.8 if zone and zone.kind == "puddle" and slip < 30.0 else 1.0)
	c.vx = _damp(c.vx, mx * top, slip, dt)
	c.vz = _damp(c.vz, mz * top, slip, dt)
	c.slide = 1.0 if slip < 30.0 and c.speed > 2.0 else 0.0
	var px := c.x
	var pz := c.z
	_collide(c.vx * dt, c.vz * dt)
	var moved := JsMath.hypot(c.x - px, c.z - pz)
	c.speed = _damp(c.speed, moved / maxf(dt, 1e-4), 18.0, dt)
	c.dist += moved
	if _pushed(mx, mz):
		c.heading = _turn(c.heading, JsMath.atan2(mx, mz), dt * 15.0)
	_look_ahead()

	if c.mopping:
		var s := JsMath.sin(t * 9.0) * 0.22
		var x := c.x + _fx * 0.42 + _fz * s
		var z := c.z + _fz * 0.42 - _fx * s
		tally.mopped += grime.mop(x, z, mop.r, dt)
		if callers:
			callers.mopped(x, z)
		var o := _slippery(x, z)
		if o:
			o.t -= dt * (6.0 if o.kind == "puddle" else 3.0)
	if c.dist > c.step_at:
		c.step_at = c.dist + 0.5
		c.foot = not c.foot
		if c.z > 0.0 and rules.dirt:
			_own_steps()
		elif c.z > 0.0:
			c.shoes = maxf(0.0, minf(0.5, c.shoes * 0.9 + grime.dirt_at(c.x, c.z) * 0.12))
			if c.shoes > 0.06 and not c.mopping:
				grime.stamp("shoe", c.x, c.z, c.heading, c.foot, c.shoes * 0.55)
		else:
			c.shoes = 0.4


## The clerk's own shoes: a little of whatever they walked through, and water from the mop. Nothing before opening time.
func _own_steps() -> void:
	var c := clerk
	c.damp = 1.0 if grime.wet_at(c.x, c.z) > 0.35 else c.damp * 0.78
	c.shoes = maxf(0.0, minf(0.5, c.shoes * 0.88 + grime.dirt_at(c.x, c.z) * 0.12))
	if c.mopping:
		return
	var mud := c.shoes * 0.5 if phase != "prep" and c.shoes > 0.06 else 0.0
	if mud or c.damp > 0.12 and c.damp < 1.0:
		grime.stamp("shoe", c.x, c.z, c.heading, c.foot, mud, c.damp * 0.7 if c.damp < 1.0 else 0.0)


func _solid(x: float, z: float) -> bool:
	if z < 0.24:
		# Through the door, once there is a bus to catch.
		if not clerk.outside:
			return true
		if z > -0.5:
			return absf(x - DOOR_X) > 0.8 - 0.2
		return z < -3.0 or x < -3.0 or x > 13.0
	if x < 0.24 or x > dm.w - 0.2 or z > dm.d - 0.2:
		return true
	return nav.touches_wall(x + -0.25 * 0.9, z + -0.25 * 0.9, x + 0.25 * 0.9, z + 0.25 * 0.9)


func _collide(dx: float, dz: float) -> void:
	var c := clerk
	if not _solid(c.x + dx, c.z):
		c.x += dx
	else:
		c.vx = 0.0
	if not _solid(c.x, c.z + dz):
		c.z += dz
	else:
		c.vz = 0.0
	# Corner help: brushing the end of a shelf slides you round it.
	if dx and not c.vx and absf(dz) < absf(dx) * 0.4:
		for s: float in [1.0, -1.0]:
			if not _solid(c.x + dx, c.z + s * 0.3) and not _solid(c.x, c.z + s * absf(dx) * 0.8):
				c.z += s * absf(dx) * 0.8
				break
	elif dz and not c.vz and absf(dx) < absf(dz) * 0.4:
		for s: float in [1.0, -1.0]:
			if not _solid(c.x + s * 0.3, c.z + dz) and not _solid(c.x + s * absf(dz) * 0.8, c.z):
				c.x += s * absf(dz) * 0.8
				break


func _face(target: Dictionary) -> void:
	var p := where(target)
	clerk.heading = JsMath.atan2(p[0] - clerk.x, p[1] - clerk.z)


## Where a target is, as [x, z].
func where(target: Dictionary) -> PackedFloat64Array:
	match target.kind:
		"guest":
			return [target.guest.x, target.guest.z]
		"slot":
			return [target.ref.x, target.ref.z]
		"stock":
			return [Shop.STOCK_X, Shop.stock_z(dm.d)]
		"box":
			return [target.box.x, target.box.z]
		"computer":
			return [0.1, dm.d - COMPUTER]
		"oven":
			return Warmth.place(dm)
		"tube":
			return tube_at[target.i]
		"ice":
			return [target.zone.x, target.zone.z]
		"board":
			return [target.x, BUS.side]
		"punch":
			return punch_clock()
		"till":
			return [target.guest.x, target.guest.z]
		"basket":
			return [Orders.PLACE.x, Orders.PLACE.y]
		"phone":
			return phone()
		"card":
			return [0.1, dm.d - CARD]
		"fault":
			return [faults.now.x, faults.now.z] if faults and faults.now else [clerk.x, clerk.z]
		"invite":
			return [target.guest.x - 0.1, 0.7]
		"mop":
			return mop_at if mop_at else PackedFloat64Array([clerk.x, clerk.z])
	return [1.4, 1.42]


## Is this a better thing to press the button on than the best so far?
func _nearer(x: float, z: float, reach: float, bias: float) -> bool:
	var dx := x - _cx
	var dz := z - _cz
	if absf(dx) > reach or absf(dz) > reach:
		return false
	var d := JsMath.hypot(dx, dz)
	if d > reach:
		return false
	var s := d - ((dx * _fx + dz * _fz) / maxf(0.05, d)) * 0.5 + bias
	if s >= _score:
		return false
	_score = s
	return true


## Behind the counter and turned to whoever stands there: nobody means the computer at their back.
func _facing_somebody() -> bool:
	if _fx < 0.5:
		return false
	for g in guests:
		if g.state == "waiting" and absf(g.z - _cz) < 0.9:
			return true
	return false


## At a telephone that rings and is to be answered. The computer is right behind whoever stands there, and it can wait.
func _called() -> bool:
	return house != null and house.ringing > 0 and house.tonight.has("phone") and JsMath.hypot(PHONE_X - _cx, phone()[1] - _cz) <= 1.2


## What pressing the button would do right now.
func _pick_target() -> Variant:
	var c := clerk
	_look_ahead()
	_cx = c.x
	_cz = c.z
	_score = 1e9
	var best: Variant = null
	var staff := _staff_side()
	for g in guests:
		# Speaking to somebody takes no hands, and can be done from either side of the counter.
		if g.ready and not g.answer and (staff and _nearer(1.35, g.z, 1.25, -0.9) or _nearer(g.x, g.z, 1.3, -0.6)):
			best = {"kind": "guest", "guest": g}
	if not c.crate:
		for g in guests:
			if g.ready:
				continue
			if g.state == "paying" and staff:
				if _nearer(1.35, g.z, 1.25, -1.0):
					best = {"kind": "till", "guest": g}
			elif g.state == "waiting" and staff:
				if _nearer(1.35, g.z, 1.25, -0.9 if offered() else 0.75):
					best = {"kind": "guest", "guest": g}
			elif g.state == "waiting" and quirks and quirks.of(g) in ["short", "wind"] and _nearer(g.x, g.z, 1.3, -0.6):
				best = {"kind": "guest", "guest": g}
			elif g.state == "stranded" and _nearer(g.x, g.z, 1.3, -0.6 if c.hands else 0.9):
				best = {"kind": "guest", "guest": g}
	var slot: SlotRef = null
	var at := floori(c.z) * dm.w + floori(c.x)
	for s: SlotRef in _in_reach[at] if c.z >= 0.0 and at < _in_reach.size() else slots:
		if s.uid < 0:
			if staff and _nearer(0.1, s.z, 0.95, -0.4 if c.crate else 0.1):
				slot = s
		elif _nearer(s.x, s.z, 1.28, 0.0):
			slot = s
	if slot:
		best = {"kind": "slot", "ref": slot}
	if orders and staff and not c.crate and Orders.owns(save) and (orders.stands or c.hands) and _nearer(Orders.PLACE.x, Orders.PLACE.y, 1.25, 0.3):
		best = {"kind": "basket"}
	if _nearer(Shop.STOCK_X - 0.2, Shop.stock_z(dm.d), 1.05, 0.1):
		best = {"kind": "stock"}
	if rules.finite:
		if not c.crate and not c.empty:
			for b in boxes:
				if _on_top(b) and _nearer(b.x, b.z, 1.0, 0.0):
					best = {"kind": "box", "box": b}
		if staff and not _facing_somebody() and not _called() and _nearer(0.15, dm.d - COMPUTER, 0.9, -0.1):
			best = {"kind": "computer"}
	if staff and Warmth.stands(self) and Warmth.holds(self) and _nearer(Warmth.X, Warmth.place(dm)[1] - 0.15, 1.05, -1.25 if Warmth.asked(self) else 0.0):
		best = {"kind": "oven"}
	if c.hands.has("bulb"):
		for i in tubes.size():
			if tubes[i] < 0.5 and _nearer(tube_at[i][0], tube_at[i][1], 1.5, -1.1):
				best = {"kind": "tube", "i": i}
	if c.hands.has("salt"):
		for o in zones:
			if o.kind == "ice" and _nearer(o.x, o.z, o.r + 0.4, -0.9):
				best = {"kind": "ice", "zone": o}
	if (phase == "prep" or house and house.punch) and _nearer(0.2, punch_clock()[1], 0.95, -0.2):
		best = {"kind": "punch"}
	if house:
		if house.ringing and _nearer(PHONE_X, dm.counter + 0.62, 1.2, -0.7):
			best = {"kind": "phone"}
		if (phase == "prep" or best == null) and _nearer(0.15, dm.d - CARD, 0.7, 0.15):
			best = {"kind": "card"}
	if faults and faults.now and _nearer(faults.now.x, faults.now.z, 1.15, -0.5):
		best = {"kind": "fault"}
	for g in guests:
		if g.state == "doorstep" and c.z > -1.4 and _nearer(g.x, 0.1 if c.z > 0.0 else g.z, 1.7, -0.7):
			best = {"kind": "invite", "guest": g}
	if mop_at and _nearer(mop_at[0], mop_at[1], 1.15, -0.3):
		best = {"kind": "mop"}
	if phase == "last" and bus.phase == "open":
		# Either door will do. Nobody is counting.
		if c.z < -1.4:
			for x: float in [BUS.off, BUS.on]:
				if _nearer(x, BUS.side, 1.9, -2.0):
					best = {"kind": "board", "x": x}
		if staff and _nearer(1.4, 1.42, 1.2, -2.0):
			best = {"kind": "stay"}
	return best


## Do whatever pressing the button on this would do. Null does nothing.
func interact(target: Variant) -> void:
	if not target:
		return
	var c := clerk
	match target.kind:
		"guest":
			if (c.crate or c.empty) and not target.guest.ready:
				set_down()
			var drawn: bool = orders != null and not target.guest.ready and target.guest.state in ["waiting", "stranded"] and orders.reach()
			offer(target.guest)
			if drawn:
				orders.back()
		"basket":
			if c.empty:
				set_down()
			orders.use()
		"invite":
			quirks.invite(target.guest)
		"punch" when phase == "shift":
			house.punched()
		"punch":
			_emit({"e": "punch"})
		"till":
			if c.empty:
				set_down()
			bench = {"till": target.guest}
			_emit({"e": "till", "g": target.guest})
		"phone":
			house.answer()
		"card":
			_emit({"e": "card"})
		"fault":
			if faults and faults.now:
				bench = {"mend": faults.now.kind}
				_emit({"e": "repair", "kind": faults.now.kind})
		"mop":
			mop_at = PackedFloat64Array()
			save.taught.append("mop")
			_emit({"e": "mop-taken"})
		"slot":
			_use_slot(target.ref)
		"box":
			_lift(target.box)
		"computer":
			_emit({"e": "computer"})
		"oven":
			var id := Warmth.holds(self)
			if id:
				bench = {"warm": id}
				_emit({"e": "warm-up", "id": id})
		"stock" when rules.finite:
			if c.crate or c.empty:
				Stockroom.put(save, c.box, c.crate)
				_arms_free()
			elif rules.orders and basket_out():
				_emit({"e": "no-basket"})
			else:
				rummaging = true
				_emit({"e": "stockroom"})
		"stock":
			if c.crate:
				c.crate = 0
			else:
				_empty_hands()
				c.crate = 2 if save.up.get("trolley", 0) else 1
			_emit({"e": "crate", "on": c.crate > 0})
		"tube":
			_use_up("bulb")
			tally.waste += Data.PRODUCTS.bulb.cost
			tubes[target.i] = 1.0
			_emit({"e": "tube", "i": target.i, "on": true})
		"ice":
			_use_up("salt")
			tally.waste += Data.PRODUCTS.salt.cost
			target.zone.t = 0.0
			_emit({"e": "salted"})
		"board":
			save.ended = "left"
			phase = "over"
			_emit({"e": "board"})
		"stay":
			save.ended = "stayed"
			phase = "over"
			_emit({"e": "stay"})


## Everything in your hands goes back where it lives.
func put_down() -> void:
	if orders:
		orders.put_away()
	_empty_hands()
	if rules.finite:
		_clear_away()
	clerk.crate = 0


func _empty_hands() -> void:
	var held := clerk.hands.duplicate()
	clerk.hands.clear()
	for id in held:
		_reshelve(id)


## Whatever was carried last goes instead if the thing itself has been put down on the way,
## which is what the browser does.
func _use_up(id: String) -> void:
	var i := clerk.hands.find(id)
	if i >= 0:
		clerk.hands.remove_at(i)
	else:
		clerk.hands.pop_back()


func _use_slot(s: SlotRef) -> void:
	var c := clerk
	if c.empty:
		set_down()
	if c.crate and rules.finite:
		if Shop.is_machine(s.kind):
			set_down()
		elif s.state.product == c.box and s.state.qty < Shop.cap_of(save, s.kind):
			c.filling = s
			_piece = 0.0
			return
		else:
			_emit({"e": "full", "ref": s})
			return
	if c.crate:
		if not s.state.product:
			return
		if not Shop.is_machine(s.kind) and s.state.qty < Shop.cap_of(save, s.kind):
			if _fill(s):
				c.crate -= 1
			if not c.crate:
				_emit({"e": "crate", "on": false})
			return
		# Nothing to fill here, so the crate folds up and you take one instead.
		c.crate = 0
		_emit({"e": "crate", "on": false})
	var p := s.state.product
	if not p:
		return
	if rules.by_hand and Shop.is_machine(s.kind):
		_use_machine(s)
		return
	if c.hands.size() >= carry:
		# One made by hand has no business in the fridge: it goes back to its board further down.
		if c.hands[-1] == p and not (rules.by_hand and _by_hand(p) >= c.hands.count(p)):
			c.hands.pop_back()
			_reshelve(p, s)
			return
		if not s.state.qty:
			_emit({"e": "empty", "ref": s})
			return
		# No fuss: what you were holding goes back where it lives.
		_reshelve(c.hands.pop_back())
	if not s.state.qty:
		_emit({"e": "empty", "ref": s})
		return
	s.state.qty -= 1
	if Shop.is_machine(s.kind):
		save.money = maxf(0.0, save.money - Data.PRODUCTS[p].cost)
		tally.stock += Data.PRODUCTS[p].cost
	c.hands.append(p)
	_emit({"e": "take", "id": p, "ref": s})


# ------------------------------------------------------------- made by hand


## Whoever something is made for at this machine: the first at the counter who would have it and has nothing of the kind
## coming to them yet.
func whose(id: String) -> Guest:
	var cups := clerk.made.filter(func(m: Dictionary) -> bool: return m.id == id)
	for g in guests:
		if g.state != "waiting" and g.state != "stranded" or g.ready or g.stays or g.tale or not g.order or Handmade.of(g) != id:
			continue
		var i := _right_one(g, cups, id)
		if i < 0:
			return g
		cups.remove_at(i)
	return null


## The one of these that is just as they asked for, or -1. There may be other things among them.
func _right_one(g: Guest, cups: Array, id: String) -> int:
	for i in range(cups.size() - 1, -1, -1):
		if cups[i].id == id and Warmth.right(g, cups[i]) and Handmade.judge(id, g.order, cups[i].how).grade == "right":
			return i
	return -1


## What the button does at a machine: "make", "take" or "put".
func at_machine(s: SlotRef) -> String:
	var id := s.state.product
	var g := whose(id)
	if clerk.hands and clerk.hands[-1] == id and _by_hand(id):
		return "make" if g else "put"
	if s.state.qty and (not g or _right_one(g, _standing.get(s, []), id) >= 0):
		return "take"
	return "make"


func _use_machine(s: SlotRef) -> void:
	var c := clerk
	var id := s.state.product
	var g := whose(id)
	match at_machine(s):
		"put":
			c.hands.pop_back()
			_reshelve(id, s)
		"take":
			if c.hands.size() >= carry:
				_reshelve(c.hands.pop_back())
			var all: Array = _standing.get(s, [])
			var i := _right_one(g, all, id) if g else all.size() - 1
			s.state.qty -= 1
			c.hands.append(id)
			c.made.append(all.pop_at(i) if all else {"id": id, "how": {}})
			_emit({"e": "take", "id": id, "ref": s})
		"make":
			if g and not g.ordered:
				# They see where you are going.
				g.ordered = true
				if not g.folk and g.says:
					g.says = Guest.Says.new("%s %s." % [g.says.text, Handmade.said(id, g.order)], g.says.tone)
			bench = {"ref": s, "id": id, "order": g.order if g else practice.get(id, {}), "g": g}
			_emit({"e": "prepare", "kind": id, "ref": s, "order": bench.order, "g": g})


## It is finished and in your hand. One of the same kind that was there before is poured away.
func made(s: SlotRef, id: String, how: Dictionary) -> void:
	bench = {}
	var c := clerk
	if c.hands.size() >= carry:
		if c.hands[-1] == id and _by_hand(id):
			c.hands.pop_back()
			_how_of(id)
			tally.waste += Data.PRODUCTS[id].cost
		else:
			_reshelve(c.hands.pop_back())
	save.money = maxf(0.0, save.money - Data.PRODUCTS[id].cost)
	tally.stock += Data.PRODUCTS[id].cost
	c.hands.append(id)
	c.made.append({"id": id, "how": how})
	_emit({"e": "take", "id": id, "ref": s, "grade": how.get("grade", "")})


## How the last one of these was made, which is then no longer in your hands.
func _how_of(id: String) -> Dictionary:
	for i in range(clerk.made.size() - 1, -1, -1):
		if clerk.made[i].id == id:
			return clerk.made.pop_at(i)
	return {"id": id, "how": {}}


## How many of these in the clerk's hands were made by hand. What was only warmed up was not.
func _by_hand(id: String) -> int:
	return clerk.made.filter(func(m: Dictionary) -> bool: return m.id == id and (m.how or not m.has("warm"))).size()


## It has been in the microwave for so many seconds.
func warmed(id: String, secs: float) -> void:
	bench = {}
	if secs <= 0.0 or not clerk.hands.has(id):
		return
	var all := clerk.made.filter(func(m: Dictionary) -> bool: return m.id == id and not m.has("warm"))
	var m: Dictionary = all[-1] if all else {"id": id, "how": {}}
	m.warm = secs
	if not all:
		clerk.made.append(m)
	_emit({"e": "warmed", "id": id, "secs": secs})


## What goes back on its shelf gets cold there, and nobody asks any more how hot it was.
func _cool(id: String) -> void:
	while clerk.made.filter(func(m: Dictionary) -> bool: return m.id == id).size() > clerk.hands.count(id):
		for i in range(clerk.made.size() - 1, -1, -1):
			if clerk.made[i].id == id and not clerk.made[i].how:
				clerk.made.remove_at(i)
				break
			if i == 0:
				return


## Back to the shelf given, or to the emptiest one that keeps it. It has left the hands by now.
func _reshelve(id: String, at: SlotRef = null) -> void:
	# A sandwich comes out of the fridge or off the board, and goes back where it came from.
	var mine := rules.by_hand and _by_hand(id) > clerk.hands.count(id)
	if not at:
		for s in slots:
			if s.state.product == id and (not at or s.state.qty < at.state.qty) and (not _board or Shop.is_machine(s.kind) == mine):
				at = s
	if at and at.state.qty < (8 if at.kind == "backbar" else maxi(1, Data.FIXTURES[at.kind].cap)):
		at.state.qty += 1
	elif rules.finite and not (at and Shop.is_machine(at.kind)):
		Stockroom.put(save, id, 1)
	if rules.by_hand and at and Shop.is_machine(at.kind):
		var all: Array = _standing.get_or_add(at, [])
		all.append(_how_of(id))
		while all.size() > at.state.qty:
			all.pop_front()
	elif mine:
		_how_of(id)
	if rules.warm:
		_cool(id)
	_emit({"e": "putback", "id": id, "ref": at})


## Which of the things in the clerk's hands belongs here, or nothing: on the shelf it came off, or with everything else
## of its kind behind the curtain. What was made by hand belongs to its machine.
func goes_back(t: Variant) -> String:
	var c := clerk
	if t == null or c.crate or c.empty or not c.hands:
		return ""
	if t.kind == "stock":
		return c.hands[-1] if rules.finite and _by_hand(c.hands[-1]) < c.hands.count(c.hands[-1]) else ""
	if t.kind != "slot":
		return ""
	var id: String = t.ref.state.product
	if not id or not c.hands.has(id):
		return ""
	if rules.by_hand:
		var mine := _by_hand(id)
		return id if (mine > 0 if Shop.is_machine(t.ref.kind) else c.hands.count(id) > mine) else ""
	return id


## One of them back where it belongs, however much room is left in the hands. True if there was one.
func put_back(t: Variant) -> bool:
	var id := goes_back(t)
	if not id:
		return false
	clerk.hands.remove_at(clerk.hands.rfind(id))
	if t.kind == "stock":
		Stockroom.put(save, id, 1)
		if rules.warm:
			_cool(id)
		_emit({"e": "putback", "id": id, "ref": null})
	else:
		_reshelve(id, t.ref)
	return true


## What the next customer would be given: out of the hand, or out of the basket on the counter.
func offered() -> String:
	return orders.offered() if orders else clerk.hands[-1] if clerk.hands else ""


# ------------------------------------------------------------- walking by pointer


## Send the clerk somewhere, optionally to do something on arrival. True if there is a way.
func walk_to(x: float, z: float, then: Variant = null) -> bool:
	var c := clerk
	var p := PackedFloat64Array([x, z])
	if then:
		match then.kind:
			"guest":
				p = [0.52, then.guest.z] if then.guest.state == "waiting" and not (quirks and quirks.of(then.guest) in ["short", "wind"] and then.get("front", false)) else _beside(then.guest.x, then.guest.z)
			"till":
				p = [0.52, then.guest.z]
			"basket":
				p = [0.52, Orders.PLACE.y]
			"phone":
				p = [0.55, dm.counter + 0.4]
			"card":
				p = [0.62, dm.d - CARD]
			"fault", "mop":
				p = where(then)
				p = [maxf(0.55, p[0]), maxf(0.45, p[1])]
			"slot":
				p = frontage(then.ref, c.x, c.z)
			"stock":
				p = [0.6, Shop.stock_z(dm.d)]
			"computer":
				p = [0.62, dm.d - COMPUTER]
			"oven":
				p = [0.56, Warmth.place(dm)[1] - 0.05]
			"box":
				p = [then.box.x, then.box.z - 0.55] if then.box.z > dm.d - 0.6 else [then.box.x, then.box.z]
			"stay":
				p = [0.55, 1.5]
			"punch":
				p = [0.62, punch_clock()[1]]
			"board":
				p = [then.x, -2.4]
	if not p:
		return false
	p = _room_for(p[0], p[1])
	if p[1] < 0.2 or c.z < 0.2:
		if not c.outside:
			p[1] = maxf(0.4, p[1])
		else:
			var out := PackedFloat64Array([DOOR_X, -0.8])
			var inn := PackedFloat64Array([DOOR_X, 0.5])
			var way: Array[PackedFloat64Array] = []
			if p[1] < 0.2:
				if c.z >= 0.2:
					way = _way(c.x, c.z, inn[0], inn[1], true)
					way.append(out)
				way.append(p)
			else:
				way = [out, inn]
				way.append_array(_way(inn[0], inn[1], p[0], p[1], true))
			c.path = way
			c.then = then
			return true
	var path: Variant = nav.find(c.x, c.z, p[0], p[1], true)
	if path == null:
		return false
	c.path = path
	c.then = then
	if not c.path and then:
		_face(then)
		interact(then)
		c.then = null
	return true


## Nudge a point away from walls and shelves until a person fits there.
func _room_for(x: float, z: float) -> PackedFloat64Array:
	if z < 0.2 and clerk.outside:
		return [x, z]
	var n := nav.nearest(x, z, true)
	return [
		_fit(x, n.x, nav.open(n.x - 1, n.y, true), nav.open(n.x + 1, n.y, true)),
		_fit(z, n.y, nav.open(n.x, n.y - 1, true), nav.open(n.x, n.y + 1, true)),
	]


static func _fit(v: float, tile: int, lo: bool, hi: bool) -> float:
	return maxf(tile + (0.02 if lo else 0.29), minf(tile + 1 - (0.02 if hi else 0.29), v))


func _beside(x: float, z: float) -> PackedFloat64Array:
	var n := nav.nearest(x + 0.8, z + 0.2, true)
	return [n.x + 0.5, n.y + 0.5]


# ------------------------------------------------------------- the reckoning


static func goal_pay(night: int) -> float:
	return _half(minf(30.0, 8.0 + night * 1.5))


static func allowed_slips(people: int) -> int:
	return maxi(1, floori(people * 0.12))


func goals() -> Array[Goal]:
	var pay := goal_pay(save.night)
	var slips := allowed_slips(tally.total)
	var wrong := tally.refused + tally.harmed
	var clean := clean_share()
	var shine := CLEAN_NOW if rules.dirt else CLEAN_GOAL
	# Never being wrong is easy if you never serve anybody.
	var tried := tally.served * 2 >= tally.total
	var left: Dictionary = Data.GOALS["nobody-left"]
	var first: Dictionary = Data.GOALS["first-time"]
	var floor_: Dictionary = Data.GOALS["clean-floor"]
	return [
		Goal.new("nobody-left", left.all if visits else left.name, left.stranded % tally.stranded if tally.stranded else left.left % (tally.total - tally.served), tally.stranded == 0 and tally.served == tally.total, pay),
		Goal.new("first-time", (first.name_one if slips == 1 else first.name) % slips, first.wrong % wrong if wrong > slips else first.served % tally.served, wrong <= slips and tried, pay),
		Goal.new("clean-floor", floor_.name % roundi(shine * 100.0), floor_.clean % floori(clean * 100.0), clean >= shine, pay),
	]


func clean_share() -> float:
	return grime.clean_share(func(x: int, z: int) -> bool: return nav.open(x, z, true))


## Close up: pay the bonuses, write the record, move to the next night.
func finish() -> Result:
	var r := Result.new()
	r.goals = goals()
	var met := 0
	for g in r.goals:
		if g.done:
			met += 1
			r.bonus += g.pay
	_empty_hands()
	if rules.finite:
		_clear_away()
	save.money += r.bonus
	r.night = save.night
	r.tally = tally
	r.clean = clean_share()
	r.takings = tally.sales + tally.tips + tally.impulse + tally.coins
	save.history.append({"night": save.night, "served": tally.served, "total": tally.total, "takings": r.takings + r.bonus, "goals": met})
	save.night += 1
	save.again = 0
	return r
