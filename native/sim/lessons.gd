class_name Lessons
extends RefCounted
## The ropes, shown once, on the first evening. Twelve stages, each a few short lines, and a line stays until what it
## asks for has been done. While somebody stands there and something is being explained, the clocks wait
## (Night.teaching). What has been learned is kept in the save's `taught`, as way-<stage>.

const STAGES: Array[String] = ["welcome", "goods", "making", "stock", "order", "floor", "lamps", "clock", "first", "coffee", "them", "morning"]
## These belong to the time before opening.
const _EARLY: Array[String] = ["welcome", "goods", "making", "stock", "order", "floor", "lamps", "clock"]
## Being shown them a second time.
const AGAIN := "ropes"
## The cup made before anybody waits for one. A bit of everything.
const CUP := {"cup": "small", "milk": true, "sugar": 1}


class Step:
	## Which line of Data.LESSONS. Empty: a pause without one.
	var say: String
	var done: Callable
	## Where the arrow points: {at, side}, or {} for nowhere.
	var at := Callable()
	## The clocks wait meanwhile.
	var still := false
	## At least so long, for what may already be true while it is being read.
	var least := 0.0
	## What happens when it begins.
	var first := Callable()
	## Where the camera looks meanwhile, {at, view}, or {} for where it always is. Nobody walks about while it does.
	var look := Callable()

	func _init(say_: String, done_: Callable) -> void:
		say = say_
		done = done_


## The floor gives somebody away for the first time.
signal reveal(guest: Guest)
## All of it has been seen, not put aside.
signal finished

var stage := ""
## Nobody wants to hear it (the setting for Odete's hints is off).
var mute := false
## What she says now, and where that is.
var words := ""
var mark := {}
var look := {}

var _n: Night
var _save: Save
var _steps: Array[Step] = []
var _i := 0
var _t := 0.0
var _true := false
## Whoever it is about.
var _g: Guest
## Something that went wrong in between, and how long it is said for.
var _aside := ""
var _aside_t := 0.0
var _mopped := 0.0
var _mop_t := 0.0
var _still_t := 0.0
var _at := Vector2.ZERO
var _walked := 0.0
## The shelf that is empty for this, and how much was on it, if it was made so.
var _gone: SlotRef
var _had := 0
var _put_aside := false


func _init(n: Night, save: Save) -> void:
	_n = n
	_save = save


## Whether there is anything left to show in this game.
static func wanted(s: Save) -> bool:
	return not s.taught.has("basics") and (s.night == 1 or s.taught.has(AGAIN))


## From the start once more.
static func again(s: Save) -> void:
	forget(s)
	s.taught.append(AGAIN)


static func forget(s: Save) -> void:
	for id: String in STAGES:
		s.taught.erase("way-" + id)
	s.taught.erase("basics")
	s.taught.erase(AGAIN)


## Enough. Nothing of it comes back by itself.
static func drop(s: Save) -> void:
	for id: String in STAGES:
		_learn(s, "way-" + id)
	_learn(s, "basics")
	_learn(s, "look")
	s.taught.erase(AGAIN)


static func _learn(s: Save, id: String) -> void:
	if not s.taught.has(id):
		s.taught.append(id)


static func knows(s: Save, id: String) -> bool:
	return s.taught.has("way-" + id)


# ------------------------------------------------------------- one after another

func update(dt: float) -> void:
	_n.teaching = false
	words = ""
	mark = {}
	look = {}
	if mute:
		return
	if not _gone and _n.phase == "prep" and not knows(_save, "stock"):
		_run_out()
	if stage and _EARLY.has(stage) and _n.phase != "prep":
		# Whoever has found the clock has found everything on the way to it.
		_end()
	if not stage:
		_pick()
	if not stage:
		return
	_watch(dt)
	_t += dt
	while stage and _i < _steps.size():
		var s := _steps[_i]
		_true = _true or s.done.call()
		if not _true or _t < s.least:
			break
		_next()
	if not stage:
		return
	var s := _steps[_i]
	_n.teaching = s.still
	if _aside_t > 0.0:
		_aside_t -= dt
		words = _aside
	elif s.say:
		words = say(s.say)
	if s.at.is_valid():
		mark = s.at.call()
	if s.look.is_valid():
		look = s.look.call()


## May be put aside with a key. The way to the clock, and out in the morning, keep that key for what it does there.
func can_skip() -> bool:
	return stage != "" and words != "" and stage != "clock" and stage != "morning"


## This stage is known already.
func skip() -> void:
	if not can_skip():
		return
	_put_aside = true
	if stage == "stock":
		give_back()
	_end()


## One shelf has run out before the evening begins, so that there is one to see: what was on it is behind the curtain,
## or what it costs to put back is in the till.
func _run_out() -> void:
	for r in _n.slots:
		if r.uid >= 0 and r.state.product and not Shop.is_machine(r.kind) and not r.state.qty:
			# There is one already.
			_gone = r
			return
	var r := _place(func(q: SlotRef) -> bool: return q.state.product == "newspaper" and q.uid >= 0)
	if not r:
		r = _place(func(q: SlotRef) -> bool: return q.uid >= 0 and not Shop.is_machine(q.kind))
	if not r:
		return
	_gone = r
	_had = r.state.qty
	if _save.finite:
		Stockroom.put(_save, r.state.product, _had)
	else:
		_save.money += _had * Data.PRODUCTS[r.state.product].cost
	r.state.qty = 0
	_n._emit({"e": "sold-out", "id": r.state.product, "ref": r})


## Nobody wants to be shown how to fill it: then it is as it was. The lamps burn again, too.
func give_back() -> void:
	if stage == "lamps":
		_light(Danger.ALL)
	_n.practice = {}
	if not _gone or not _had or _gone.state.qty:
		return
	if _save.finite:
		_gone.state.qty = Stockroom.fetch(_save, _gone.state.product, _had)
	else:
		_gone.state.qty = _had
		_save.money -= _had * Data.PRODUCTS[_gone.state.product].cost
	_had = 0
	_n._emit({"e": "sold-out", "id": _gone.state.product, "ref": _gone})


func hear(e: Dictionary) -> void:
	match e.e:
		"van":
			if stage == "order" and e.on:
				# The first box is hers, and so is the van.
				var cost := Stockroom.EXPRESS
				for id: String in _n.van.cart:
					cost += Data.PRODUCTS[id].cost * Stockroom.BOX
					break
				_save.money += cost
				_n.tally.van = maxf(0.0, _n.tally.van - Stockroom.EXPRESS)
		"take":
			if stage == "making" and e.id == "coffee":
				_save.money += Data.PRODUCTS.coffee.cost
				_n.tally.stock -= Data.PRODUCTS.coffee.cost
		"refuse":
			if stage == "first" or stage == "coffee" or stage == "them":
				_learn(_save, "wrong")
				_aside = Data.TIPS.wrong.text
				_aside_t = 6.0
		"dawn":
			if _n.phase == "dawn":
				for id: String in STAGES:
					if id != "morning":
						_learn(_save, "way-" + id)
				stage = ""
				_over()


static var touch := false


static func say(id: String) -> String:
	var o: Variant = Data.LESSONS[id]
	return o["touch" if touch else "keys"] if o is Dictionary else o


func _pick() -> void:
	if _n.phase == "prep":
		for id: String in _EARLY:
			if not knows(_save, id):
				_begin(id)
				return
	elif _n.phase == "dawn":
		if not knows(_save, "morning"):
			_begin("morning")
	elif _n.phase == "shift":
		if not knows(_save, "stock"):
			give_back()
		for id: String in _EARLY:
			_learn(_save, "way-" + id)
		if not knows(_save, "first"):
			_g = _somebody(func(g: Guest) -> bool: return g.species == "person" and (g.ready or g.state in ["coming", "entering", "browsing"]) and g.need != "freezing")
			if _g:
				_begin("first")
			return
		if not knows(_save, "coffee"):
			_g = _somebody(func(g: Guest) -> bool: return _asked(g) and _wish(g) == "coffee")
			if _g:
				_begin("coffee")
				return
		if not knows(_save, "them"):
			_g = _somebody(func(g: Guest) -> bool: return _asked(g) and g.species != "person")
			if _g:
				_begin("them")


func _begin(id: String) -> void:
	stage = id
	_i = 0
	_steps = _them_steps() if id == "them" else call("_" + id)
	if _steps:
		_reset()
	else:
		_end()


func _next() -> void:
	_i += 1
	if _i >= _steps.size():
		_end()
	else:
		_reset()


func _reset() -> void:
	_t = 0.0
	_true = false
	_aside_t = 0.0
	_mopped = _n.tally.mopped
	_mop_t = 0.0
	_still_t = 0.0
	_walked = _n.clerk.dist
	if _steps[_i].first.is_valid():
		_steps[_i].first.call()


func _end() -> void:
	_learn(_save, "way-" + stage)
	if stage == "lamps":
		_light(Danger.ALL)
	_n.practice = {}
	var was := stage
	stage = ""
	if was == "them" or (knows(_save, "them") and knows(_save, "coffee") and knows(_save, "first")):
		_over()


## They know how it goes: the bell for the next one works from now on.
func _over() -> void:
	_learn(_save, "basics")
	_learn(_save, "look")
	_save.taught.erase(AGAIN)
	if not _put_aside:
		finished.emit()


func _watch(dt: float) -> void:
	var c := _n.clerk
	if c.mopping and c.speed > 0.3:
		_mop_t += dt
		_at = Vector2(c.x + sin(c.heading) * 0.42, c.z + cos(c.heading) * 0.42)
	_still_t = _still_t + dt if c.speed < 0.25 and not c.mopping else 0.0


# ------------------------------------------------------------- before opening time

func _step(id: String, done: Callable, at := Callable(), least := 0.0) -> Step:
	var s := Step.new(id, done)
	s.at = at
	s.least = least
	return s


func _welcome() -> Array[Step]:
	return [
		_step("walk", func() -> bool: return _n.clerk.dist - _walked > 2.5),
		_step("corner", func() -> bool: return not _n.mop_at, func() -> Dictionary: return _spot(Vector3(_n.mop_at[0], 1.35, _n.mop_at[1])) if _n.mop_at else {}),
		_step("counter", _n._staff_side, _spot.bind(Vector3(0.75, 0.3, _n.dm.counter * 0.5 + 0.8)), 2.2),
		_step("curtain", func() -> bool: return Vector2(_n.clerk.x - 0.6, _n.clerk.z - Shop.stock_z(_n.dm.d)).length() < 1.15, _stockroom, 1.6),
	]


func _goods() -> Array[Step]:
	var out: Array[Step] = []
	var shelf := _place(func(r: SlotRef) -> bool: return not Shop.is_machine(r.kind) and r.kind != "fridge" and r.kind != "freezer" and r.uid >= 0 and r.state.qty > 0)
	var cold := _place(func(r: SlotRef) -> bool: return r.kind == "fridge")
	var hot := _place(func(r: SlotRef) -> bool: return Shop.is_machine(r.kind))
	if shelf:
		out.append(_step("label", func() -> bool: return _n.looked > 0, _over_shelf.bind(shelf), 1.6))
	if cold:
		out.append(_step("cold", _at_one.bind(func(r: SlotRef) -> bool: return r.kind == "fridge"), _over_shelf.bind(cold), 1.6))
	if hot:
		out.append(_step("hot", _at_one.bind(func(r: SlotRef) -> bool: return Shop.is_machine(r.kind)), _over_shelf.bind(hot), 1.6))
	if shelf:
		out.append(_step("take", func() -> bool: return not _n.clerk.hands.is_empty(), _over_shelf.bind(shelf)))
		# With room for two in your hands the same key takes another one instead.
		if _n.carry == 1:
			out.append(_step("back", func() -> bool: return _n.clerk.hands.is_empty(), _home_of_it))
	return out


func _stock() -> Array[Step]:
	var low := _gone
	if not low:
		return []
	var out: Array[Step] = [
		_step("gone", func() -> bool: return _at_one(func(r: SlotRef) -> bool: return r == low) or _n.clerk.crate > 0 or low.state.qty > 1, _over_shelf.bind(low), 2.4),
		_step("crate", func() -> bool: return _n.clerk.crate > 0 and (not _save.finite or _n.clerk.box == low.state.product) or low.state.qty > 1, _stockroom),
		_step("fill", func() -> bool: return low.state.qty > 1 and not _n.clerk.filling, _over_shelf.bind(low)),
	]
	if _n.orders:
		out.append(_step("empty", func() -> bool: return not _n.clerk.empty and not _n.clerk.crate and not _n.basket_out(), _stockroom))
	return out


## One cup before anybody waits for it. What to do is said at the machine.
func _making() -> Array[Step]:
	var at := _place(func(r: SlotRef) -> bool: return r.state.product == "coffee" and Shop.is_machine(r.kind))
	if not at or not _n.rules.by_hand:
		return []
	_n.practice = {"coffee": CUP}
	var drunk := func() -> void:
		if _n.clerk.hands.has("coffee"):
			_n.clerk.hands.erase("coffee")
			_n._how_of("coffee")
			_n._emit({"e": "drunk"})
	return [
		_step("make", func() -> bool: return _n.clerk.hands.has("coffee"), _over_shelf.bind(at)),
		_step("yours", func() -> bool: return true, Callable(), 5.0),
		_first_of(_step("", func() -> bool: return true), drunk),
	]


func _order() -> Array[Step]:
	if not _save.finite or _n.van or _save.money < Stockroom.EXPRESS + 6.0:
		return []
	var n := _n
	var here := func() -> bool: return n.boxes.any(func(b: GoodsBox) -> bool: return b.n > 0 and Delivery.by_door(b))
	var van := _step("van", func() -> bool: return here.call() and not n.van, _spot.bind(Vector3(4.2, 0.7, 0.5)))
	van.look = func() -> Dictionary: return {"at": Vector3(5.5, 0.5, -1.5), "view": 7.4} if n.porter.there() else {}
	return [
		_step("order", func() -> bool: return not n.van.is_empty(), _spot.bind(Vector3(0.2, 1.5, n.dm.d - Night.COMPUTER))),
		van,
		_step("carry", func() -> bool: return n.clerk.crate > 0 or not here.call(), func() -> Dictionary:
			for b in n.boxes:
				if b.n > 0 and Delivery.by_door(b):
					return _spot(Vector3(b.x, 0.8, b.z))
			return {}),
		_step("put", func() -> bool: return not n.clerk.crate and not n.clerk.filling, func() -> Dictionary:
			for r in n.slots:
				if n.clerk.crate and r.state.product == n.clerk.box and r.state.qty < Shop.cap_of(_save, r.kind):
					return _over_shelf(r)
			return _stockroom()),
	]


## What can go wrong, before it does: one goes out and comes back, and nobody has lost anything.
func _lamps() -> Array[Step]:
	if not _n.danger:
		return []
	var out: Array[Step] = [
		_step("lives", func() -> bool: return true, Callable(), 5.0),
		_first_of(_step("one_out", func() -> bool: return true, Callable(), 5.5), _light.bind(Danger.ALL - 1.0)),
		_step("all_out", func() -> bool: return true, Callable(), 4.5),
		_first_of(_step("lit_again", func() -> bool: return true, Callable(), 5.0), _light.bind(Danger.ALL)),
	]
	for s in out:
		s.look = func() -> Dictionary: return {"at": Vector3(0.7, 1.95, 2.85), "view": 3.1}
	return out


func _light(lamps: float) -> void:
	var was := _n.danger.lamps
	_n.danger.lamps = lamps
	if was != lamps:
		_n._emit({"e": "lamp-shown", "lamps": lamps, "was": was})


func _first_of(s: Step, what: Callable) -> Step:
	s.first = what
	return s


func _floor() -> Array[Step]:
	return [
		_step("mop", func() -> bool: return _n.tally.mopped - _mopped > 1.4 or _mop_t > 4.0),
		_step("down", func() -> bool: return _still_t > 1.0 and (_wet() > 0.15 or _t > 12.0), func() -> Dictionary: return _spot(Vector3(_at.x, 0.15, _at.y)), 1.8),
		_step("you", func() -> bool: return true, Callable(), 4.5),
		_step("front", func() -> bool: return true, _spot.bind(Vector3(3.0, 0.15, 2.5)), 7.0),
		_step("behind", func() -> bool: return true, _spot.bind(Vector3(0.6, 0.3, _n.dm.counter * 0.5 + 0.8)), 5.5),
		_step("dries", func() -> bool: return true, Callable(), 4.5),
	]


func _clock() -> Array[Step]:
	return [_step("clock", func() -> bool: return _n.phase != "prep", _spot.bind(Vector3(0.2, 1.75, _n.punch_clock()[1])))]


# ------------------------------------------------------------- once it is open

func _first() -> Array[Step]:
	var g := _g
	var id := _wish(g)
	var out: Array[Step] = [
		_step("look_round", func() -> bool: return g.ready or _asked(g) or not _here(g)),
		_step("talk", func() -> bool: return _asked(g) or not _here(g), _them.bind(g)),
		_step("find", func() -> bool: return _n.clerk.hands.has(id) or not _here(g), func() -> Dictionary:
			# First they may think about it.
			return _shelf_with(id) if _t > 7.0 else {}),
		_step("give", func() -> bool: return not _here(g), _them.bind(g)),
		_step("till", func() -> bool: return g.state != "paying", _them.bind(g)),
		_step("paid", func() -> bool: return true, Callable(), 5.0),
	]
	for i in [1, 2, 3, 4]:
		out[i].still = true
	return out


func _coffee() -> Array[Step]:
	var g := _g
	var out: Array[Step] = [
		_step("coffee", func() -> bool: return _n.clerk.hands.has("coffee") or not _here(g), _shelf_with.bind("coffee")),
		_step("careful", func() -> bool: return not _here(g), _them.bind(g)),
	]
	for s in out:
		s.still = true
	return out


## The one thing nobody is told beforehand.
func _them_steps() -> Array[Step]:
	var g := _g
	# A floor that shines already gives them away without any work.
	var clear := _n.sight(g) > 0.24
	var look := _step("clear" if clear else "look", func() -> bool:
		if not _here(g):
			return true
		if _n.sight(g) <= 0.24 or _t < (1.8 if clear else 0.6):
			return false
		_learn(_save, "look")
		reveal.emit(g)
		return true, func() -> Dictionary: return _spot(Vector3(g.x + 0.47, 0.1, g.z + 0.88)))
	var beat := _step("", func() -> bool: return true, Callable(), 2.6)
	var same := _step("same" if _save.night == 1 else "odd", func() -> bool: return not _here(g))
	for s: Step in [look, beat, same]:
		s.still = true
	return [look, beat, same, _step("notes", func() -> bool: return true, Callable(), 8.0)]


func _morning() -> Array[Step]:
	return [_step("six", func() -> bool: return false)]


# ------------------------------------------------------------- who and where

func _somebody(ok: Callable) -> Guest:
	for g in _n.guests:
		if ok.call(g):
			return g
	return null


static func _asked(g: Guest) -> bool:
	return g.state == "waiting" and not g.ready and not g.tale


## Has not been served and has not gone.
static func _here(g: Guest) -> bool:
	return g.state in ["riding", "coming", "entering", "browsing", "waiting", "acting"]


static func _wish(g: Guest) -> String:
	return g.want().item


func _wet() -> float:
	var c := _n.clerk
	var most := 0.0
	for d: Vector2 in [Vector2.ZERO, Vector2(0.47, 0.88), Vector2(-0.6, 0), Vector2(0.6, 0), Vector2(0, -0.6), Vector2(0, 0.6)]:
		most = maxf(most, _n.grime.wet_at(c.x + d.x, c.z + d.y))
	return most


func _place(ok: Callable) -> SlotRef:
	for r in _n.slots:
		if r.state.product and ok.call(r):
			return r
	return null


func _at_one(ok: Callable) -> bool:
	var t: Variant = _n.clerk.target
	return t != null and t.kind == "slot" and ok.call(t.ref)


func _spot(at: Vector3) -> Dictionary:
	return {"at": at, "side": false}


func _stockroom() -> Dictionary:
	return _spot(Vector3(0.1, 1.9, Shop.stock_z(_n.dm.d)))


func _them(g: Guest) -> Dictionary:
	return {"at": Vector3(g.x, 1.0, g.z), "side": true}


func _over_shelf(r: SlotRef) -> Dictionary:
	return _spot(Vector3(r.x, 2.0 if r.uid < 0 else Data.FIXTURES[r.kind].height + 0.1, r.z))


## Where what is in your hands belongs.
func _home_of_it() -> Dictionary:
	return _shelf_with(_n.clerk.hands[-1]) if _n.clerk.hands else {}


func _shelf_with(id: String) -> Dictionary:
	var best: SlotRef = null
	for r in _n.slots:
		if r.state.product == id and (not best or r.state.qty > best.state.qty):
			best = r
	return _over_shelf(best) if best else {}
