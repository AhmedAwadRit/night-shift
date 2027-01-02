extends Node
# What each of the rules' events sounds like.
#
# Everything the browser version played it still plays, at the same moment and the same height.
# Round it, more quietly, is what is really happening: the tin leaves the shelf, the drawer
# comes out, the coins go in.

const Shelf := preload("res://audio/shelf.gd")
const Players := preload("res://audio/players.gd")
const Throats := preload("res://audio/throats.gd")

const COUNTER := Vector3(1.6, 1.1, 0.0)
const TILL := Vector3(1.3, 1.1, 0.0)
const TERMINAL := Vector3(1.7, 1.1, 0.0)
const DOOR := Vector3(4.2, 1.0, 0.0)
const STOP := Vector3(4.4, 1.0, -3.2)
const BUS := Vector3(5.6, 1.0, -4.5)
const VAN := Vector3(1.6, 1.0, -4.0)

## What each thing for sale is, in the hand.
const GOODS := {
	"sandwich": "wrap", "water": "bottle", "newspaper": "paper", "painkillers": "pills",
	"socks": "soft", "bulb": "box", "coffee": "cup", "crisps": "packet", "candles": "box",
	"fizz": "can", "fishflakes": "pills", "salt": "salt", "plantfood": "bottle",
	"pickles": "jar", "birdseed": "seeds", "biscuits": "packet", "ice": "ice", "peas": "peas",
	"lolly": "wrap", "chocolate": "foil", "glue": "small", "milk": "bottle", "hotdog": "paper",
	"batteries": "small", "foil": "box",
	"meal": "box", "noodles": "cup", "slush": "cup", "waffle": "paper",
}
const PANE := Vector3(6.35, 1.4, -0.1)
const LAMPS := Vector3(0.5, 2.2, 2.4)

## Says everything with a knuckle (data/talk.json).
const KNOCKS := "headland"

## What a moment in somebody's movement sounds like (Body.mark). Feet are in feet.gd.
const MARKS := {"beep": "scan", "key": "till_key", "drawer": "till_open", "shut": "till_shut", "pocket": "pocket"}

## The clerk's hands are seen on the till, and their movement says when a key goes down.
var till_by_mark := false
## The last piece has just gone out of the box in the clerk's arms.
var _emptied := false

var _players: Players
var _shelf: Shelf
var _throats: Throats
var _queue: Array = []
var _now := 0.0
var _sales := 0
## Somebody taps at the window for as long as this is not 0.
var _tapping := 0

## Something was asked for by this name and started.
signal played(name_: String)


func _init(players: Players, shelf: Shelf, throats: Throats) -> void:
	name = "Answers"
	_players = players
	_shelf = shelf
	_throats = throats


func play(name_: String, at: Variant = null, o := {}) -> int:
	var wait: float = o.get("delay", 0.0)
	if wait > 0.0:
		var later := o.duplicate()
		later.erase("delay")
		_queue.append([_now + wait, name_, weakref(at) if at is Object else at, later])
		return 0
	var k := _shelf.find(name_)
	if k == null:
		push_warning("no sound called " + name_)
		return 0
	var id := _players.start(k, _shelf.pick(k, int(o.get("step", -1))), at, o)
	if id:
		played.emit(k.name)
	return id


func change() -> void:
	_queue.clear()
	_taps(false)


func _taps(on: bool) -> void:
	if _tapping:
		_players.stop(_tapping, 0.1)
	_tapping = 0
	if on:
		_tapping = play("glass_tap", PANE)


## The clock on the wall strikes.
func _strike(times: int, apart: float) -> void:
	for i in times:
		play("hour", null, {"delay": i * apart})


func tick(now: float) -> void:
	_now = now
	for i in range(_queue.size() - 1, -1, -1):
		var q: Array = _queue[i]
		if now >= q[0]:
			_queue.remove_at(i)
			var at: Variant = q[2]
			if at is WeakRef:
				at = (at as WeakRef).get_ref()
				if at == null:
					continue
			play(q[1], at, q[3])


## A product leaving its shelf, being put down, or changing hands.
func handle(what: String, product: String, at: Variant, o := {}) -> int:
	return play("%s_%s" % [what, GOODS.get(product, "box")], at, o)


static func field(e: Variant, key: String, other: Variant = null) -> Variant:
	if e is Dictionary:
		return (e as Dictionary).get(key, other)
	var v: Variant = (e as Object).get(key)
	return other if v == null else v


static func _spot(o: Variant, y := 1.0) -> Variant:
	if o == null:
		return null
	return Vector3(field(o, "x", 0.0), y, field(o, "z", 0.0))


func _say(g: Variant, mood := "plain", wait := 0.0) -> void:
	var says: Variant = field(g, "says")
	if says == null or field(says, "tone", "") == "note":
		return
	speak(g, field(says, "text", ""), mood, wait)


## A guest says this. Who comes back with a story has a voice of their own; whoever knocks has none at all, and what
## stands on the slip then is what one sees them do.
func speak(g: Variant, text: String, mood := "plain", wait := 0.0) -> void:
	var who: String = field(g, "folk", "")
	if who == KNOCKS:
		return
	if not Throats.FOLK.has(who):
		who = field(g, "species", "person")
	_throats.say(who, text, g if g is Object else _spot(g), mood, wait, int(field(g, "seed", 1)))


## They knock this: Morse.beats(), or nothing to leave off.
func knock(g: Variant, beats: Array, wait := 0.0) -> void:
	var dot := _shelf.find("knock")
	var dash := _shelf.find("knock_long")
	_shelf.fetch(dot)
	_shelf.fetch(dash)
	_throats.knock(beats, g if g is Object else _spot(g), wait, dot, dash)


## Something the hands do.
func mark(what: String, at: Variant) -> void:
	if MARKS.has(what):
		play(MARKS[what], at)


## One event of the rules, a dictionary or anything with the same fields. Some make no sound of
## their own, and tests/audio/check.gd says of each of them why.
func event(e: Variant) -> void:
	var g: Variant = field(e, "g")
	var ref: Variant = field(e, "ref")
	var at: Variant = _spot(ref)
	match String(field(e, "e", "")).replace("_", "-"):
		"bus-coming", "last-bus":
			play("bus_in", BUS)
		"bus-stop":
			play("bus_stop", STOP)
		"bus-honk":
			play("bus_honk", BUS)
		"bus-shut":
			play("bus_shut", STOP)
		"bus-gone":
			play("bus_out", BUS)
		"alight":
			play("chime", null, {"gain": 0.8})
		"ask", "talk", "chat":
			_say(g)
		"hail":
			# A hand goes up. Nobody here would call out.
			if field(g, "folk", "") == KNOCKS:
				knock(g, [PackedFloat64Array([0.0, 0.1])], 0.25)
			else:
				play("throat", g, {"delay": 0.2})
		"spill":
			play("put_cup", _spot(e, 0.1), {"pitch": 0.92})
			play("splash", _spot(e, 0.1), {"gain": 0.5, "pitch": 1.25, "delay": 0.03})
		"clock-in":
			# The card is down half a second after the clerk has reached for it, see World.
			play("punch_clock", field(e, "at"), {"delay": 0.5})
			play("unlock", DOOR, {"delay": 2.1})
		"van":
			if not field(e, "on", false):
				_unload(int(field(e, "n", 5)), field(e, "at"))
		"take":
			_from_shelf(ref, at)
			handle("pick", field(e, "id", ""), at)
		"putback":
			handle("put", field(e, "id", ""), at if at != null else COUNTER)
		"empty", "full", "broke", "no-mop":
			play("no")
		"lamp":
			var now: float = field(e, "lamps", 0.0)
			var was: float = field(e, "was", now)
			play("lamp_up" if now > was else "lamp_out" if ceilf(now) < ceilf(was) else "lamp_low", LAMPS)
		"candle":
			play("bench_air", Vector3(1.0, 1.1, 2.4), {"pitch": 2.1, "gain": 0.8})
		"lodger":
			play("lodger_under" if field(e, "what", "") in ["under", "takes"] else "lodger_there", _spot(e, 0.4) if field(e, "x") != null else null)
		"phone":
			play("phone_ring", _spot(e, 1.1))
		"phone-answer":
			var phone: Vector3 = _spot(e, 1.1)
			play("phone_up", phone)
			if field(e, "right", false):
				play("phone_down", phone, {"delay": 1.6})
			else:
				play("phone_line", phone, {"delay": 0.25})
				play("phone_down", phone, {"delay": 2.9})
		"glass":
			_taps(field(e, "on", false))
		"fault":
			match [field(e, "kind", ""), field(e, "on", false)]:
				["fuse", true]:
					play("fault_fuse", _spot(e, 1.2))
				["fuse", false]:
					play("power_on")
				["fridge", true]:
					play("fridge_stop", _spot(e, 0.6))
				["drain", true]:
					play("fault_drain", _spot(e, 0.1))
				["drain", false]:
					play("drain_away", _spot(e, 0.1))
		"spoilt":
			play("slip", at)
		"rule":
			play("rule")
		"midnight":
			_strike(12, 0.62)
		"three":
			_strike(3, 1.1)
		"inspector":
			play("case_latch", DOOR, {"delay": 0.9})
		"inspected":
			play("ui_stamp", null, {"delay": 0.2})
		"doorstep":
			play("knock", DOOR)
			play("knock", DOOR, {"delay": 0.34})
		"invited":
			play("chime")
		"woke":
			play("throat", g)
		"wind":
			for i in 3:
				play("bench_fuse_in", _spot(g), {"pitch": 0.62 + 0.05 * i, "delay": i * 0.3})
		"stopped":
			play("clock_tock", _spot(g), {"gain": 1.0})
		"half", "hand":
			handle("give", field(e, "id", ""), Vector3(COUNTER.x, 1.1, field(g, "z", 3.0)))
		"laid":
			handle("put", field(e, "id", ""), Vector3(COUNTER.x, 1.1, field(g, "z", 3.0)))
		"pays":
			play("pick_paper", Vector3(COUNTER.x, 1.1, field(g, "z", 3.0)), {"gain": 0.7})
			play("coin_counter", Vector3(COUNTER.x, 1.1, field(g, "z", 3.0)), {"delay": 0.16})
		"change":
			play("coins_in" if field(e, "right", false) else "no", Vector3(TILL.x, 1.1, field(g, "z", 3.0)))
		"unpaid":
			play("streak_lost")
		"sorry":
			if not field(e, "right", false):
				play("no")
		"emptied":
			# It stays in their arms, and is set down like any other.
			_emptied = false
		"basket":
			play("crate_set", null, {"gain": 0.55, "pitch": 1.45})
		"basket-full", "no-basket":
			play("no")
		"crate":
			if field(e, "on", false):
				play("cardboard", null, {"gain": 0.8})
				play("crate_lift", null, {"delay": 0.09})
				if field(e, "id", ""):
					handle("pick", field(e, "id", ""), null, {"delay": 0.22, "gain": 0.5})
			elif _emptied:
				play("crate_fold", null, {"delay": 0.3})
			else:
				# A full one comes down harder than one with two packets in it.
				var n := clampf(field(e, "n", 5) / 5.0, 0.2, 2.0)
				play("crate_set", null, {"gain": 0.7 + 0.3 * minf(1.0, n), "pitch": 1.12 - 0.12 * minf(1.0, n)})
				if field(e, "id", ""):
					handle("put", field(e, "id", ""), null, {"delay": 0.03, "gain": 0.45})
			_emptied = false
		"restock":
			play("restock", at)
			handle("put", field(field(ref, "state"), "product", ""), at, {"delay": 0.16, "gain": 0.8})
		"stocked":
			handle("put", field(e, "id", ""), at, {"delay": 0.16, "gain": 0.7})
			_emptied = int(field(e, "left", 1)) == 0
		"ready":
			play("ready", at)
		"earned":
			# What the driver's machine says when a ticket is good.
			play("card_ok", null, {"gain": 0.6, "pitch": 1.1 if field(e, "why", "") == "fast" else 1.0})
		"serve":
			_serve(e, g)
		"refuse":
			play("refuse")
			_say(g, "upset")
		"impulse":
			handle("pick", field(e, "id", ""), at)
			play("coin", at, {"delay": 0.12})
		"coin":
			var p: Variant = _spot(e)
			play("coin", p)
			var machine: String = {100: "gumball", 200: "claw", 350: "photo_flash"}.get(roundi(float(field(e, "amount", 0.0)) * 100.0), "")
			if machine != "":
				play(machine, p, {"delay": 0.35})
		"streak-lost":
			play("streak_lost")
		"harm":
			play("harm")
			_say(g, "upset")
		"incident":
			play("incident_" + String(field(e, "species", "person")), _spot(e))
		"tube":
			var lamp: Variant = field(e, "at")
			play("tube_on" if field(e, "on", false) else "tube_off", lamp)
		"knock":
			play("fall", at, {"delay": 0.42})
			handle("put", field(e, "id", ""), at, {"delay": 0.45})
		"power":
			play("power_on" if field(e, "on", false) else "power_off")
		"salted":
			play("salt", field(e, "at"))
		"strand":
			play("strand")
		"help":
			play("help")
		"walkout":
			play("no")
		"learned":
			play("learned")
		"trust":
			if int(field(e, "level", 1)) <= 2:
				play("trust")
		"dawn":
			play("dawn")


## The boxes off the van, one on the other, and it drives away. Its coming was heard already (air.gd).
func _unload(pieces: int, at: Variant) -> void:
	for i in clampi(ceili(pieces / 5.0), 1, 4):
		play("crate_set", at, {"delay": 0.1 + i * 0.36, "gain": 0.65 - 0.1 * i, "pitch": 1.0 + 0.05 * i})
	play("van_out", VAN, {"delay": 2.3})


## A glass door or a lid comes first, if there is one.
func _from_shelf(ref: Variant, at: Variant) -> void:
	match field(ref, "kind", ""):
		"fridge":
			play("fridge_open", at)
			play("fridge_shut", at, {"delay": 1.05})
		"freezer":
			play("freezer_open", at)
			play("freezer_shut", at, {"delay": 1.1})
		"rack", "stand":
			play("shelf_wire", at, {"gain": 0.7})


func _serve(e: Variant, g: Variant) -> void:
	var z: float = field(g, "z", 3.0)
	var here := Vector3(COUNTER.x, 1.1, z)
	var till := Vector3(TILL.x, 1.1, z)
	var streak := int(field(e, "streak", 0))
	_sales += 1
	# Goods and money have been heard already where there was change to count.
	var settled: bool = field(e, "given") != null
	if not settled:
		handle("give", field(e, "id", ""), here)
	if not till_by_mark:
		play("till", till)
		play("till_shut", till, {"delay": 0.95})
	play("till_bell", till, {"pitch": 1.0 + minf(8.0, streak) * 0.04})
	if field(e, "perfect", false):
		play("perfect", null, {"step": mini(12, streak)})
		if streak and streak % 5 == 0:
			play("streak")
	_say(g, "happy", 0.18)
	# How they pay is their own business. Some of it goes on after they have turned to leave.
	if settled:
		pass
	elif _sales % 3 == 1:
		play("card_tap", Vector3(TERMINAL.x, 1.1, z), {"delay": 0.3})
		play("card_ok", Vector3(TERMINAL.x, 1.1, z), {"delay": 0.55, "gain": 0.7})
	else:
		play("coin_counter", here, {"delay": 0.26})
		play("coins_in", till, {"delay": 0.62, "gain": 0.8})
	if _sales % 2:
		play("receipt_print", till, {"delay": 0.8, "gain": 0.7})
		play("receipt_tear", till, {"delay": 2.5, "gain": 0.7})
	if float(field(e, "tip", 0.0)) > 0.0:
		play("coin_counter", here, {"delay": 1.25})
