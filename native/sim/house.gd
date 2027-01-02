class_name House
extends RefCounted
## Odete's card by the clock: what nobody does in here at night, and why would she say so. Each night from the second on
## there is one more of them in the book, and at most three on the card. Breaking one is a mistake like any other.
##
## The rules, by id (the words are in data/house.json):
##   phone       pick it up on the third ring, not before, not after
##   phone_not   let it ring
##   still       when the lights go out, stand still until they are back
##   boxes       no box on the shop floor when a bus pulls in
##   glass       when something taps at the window, keep away from it
##   three       nobody behind the counter at three
##   paper       never sell the last newspaper
##   midnight    punch the clock again at midnight
##
## Night emits {e: "rule", id} for a broken one, {e: "kept", id} for one that had its moment and was kept, {e: "phone", n}
## for each ring, {e: "phone-stop"}, {e: "phone-answer", right} (both with where it stands), {e: "glass", on}, {e: "still"} when the lights go, and
## {e: "midnight"} and {e: "three"} when it is time for those.

const RINGS := 6
const RING := 3.1
const DARK := 5.0
const TAPS := 8.0
## As minutes since midnight of the day before, like Night.clock.
const MIDNIGHT := 24 * 60.0
const THREE := 27 * 60.0

var tonight: Array[String] = []
## How often each was broken.
var broken := {}
## Which ring it is on, 0 while it does not ring.
var ringing := 0
## Something taps at the glass.
var tapping := 0.0
## Waiting to be punched again.
var punch := false

var _n: Night
var _luck := RandomNumberGenerator.new()
## {id: minute of the clock} for what has a moment of its own.
var _at := {}
var _t := 0.0
var _near := 0.0
var _moved := 0.0
var _dark := 0.0
var _behind := 0.0


func _init(n: Night, seed_: int) -> void:
	_n = n
	_luck.seed = hash([seed_, "house"])
	tonight = pick(n.save.night, seed_)
	for id in tonight:
		match id:
			"phone", "phone_not":
				_at[id] = _luck.randf_range(23 * 60.0, 28 * 60.0)
			"still":
				_at[id] = _luck.randf_range(23 * 60.0, 28.5 * 60.0)
			"glass":
				_at[id] = _luck.randf_range(23.5 * 60.0, 28.5 * 60.0)


## The newest one, and two out of those before it.
static func pick(night: int, seed_: int) -> Array[String]:
	var luck := RandomNumberGenerator.new()
	luck.seed = hash([seed_, "card"])
	var known: Array[String] = []
	var new_ := ""
	for id: String in Data.HOUSE:
		if Data.HOUSE[id].night < night:
			known.append(id)
		elif Data.HOUSE[id].night == night:
			new_ = id
	var out: Array[String] = []
	if new_:
		out.append(new_)
	while known and out.size() < mini(3, maxi(1, night - 1)):
		var id: String = known.pop_at(luck.randi() % known.size())
		# The telephone is either to be answered or it isn't.
		if id.begins_with("phone") and out.any(func(o: String) -> bool: return o.begins_with("phone")):
			continue
		out.append(id)
	out.reverse()
	return out


## As the card has them: [{id, text, new}].
func card() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for id in tonight:
		out.append({"id": id, "text": Data.HOUSE[id].card, "new": int(Data.HOUSE[id].night) == _n.save.night})
	return out


func _break(id: String) -> void:
	broken[id] = broken.get(id, 0) + 1
	_n.tally.rules += 1
	_n._emit({"e": "rule", "id": id})
	_n.danger.slip("rule")


func _kept(id: String) -> void:
	_n._emit({"e": "kept", "id": id})


func step(dt: float) -> void:
	if _n.teaching or _n.phase != "shift":
		_hush()
		return
	for id: String in _at.keys():
		if _n.clock >= _at[id] and _free(id):
			_at.erase(id)
			match id:
				"phone", "phone_not":
					_ring(1)
					_t = RING
				"still":
					_dark = DARK
					_moved = 0.0
					_n._emit({"e": "still"})
					_n.dark(DARK)
				"glass":
					tapping = TAPS
					_near = 0.0
					_n._emit({"e": "glass", "on": true})
	_phone(dt)
	_still(dt)
	_glass(dt)
	_clock(dt)


## One thing at a time.
func _free(_id: String) -> bool:
	return not ringing and tapping <= 0.0 and _dark <= 0.0 and not _n.bench and not _n.rummaging and (not _n.faults or not _n.faults.now)


## Whether tonight's card says anything about the telephone.
func phoned() -> bool:
	return tonight.has("phone") or tonight.has("phone_not")


func _ring(n: int) -> void:
	ringing = n
	var at := _n.phone()
	_n._emit({"e": "phone", "n": n, "x": at[0], "z": at[1]})


func _phone(dt: float) -> void:
	if not ringing:
		return
	_t -= dt
	if _t > 0.0:
		return
	_t = RING
	ringing += 1
	if ringing <= RINGS and not (tonight.has("phone") and ringing > 3):
		_ring(ringing)
		return
	ringing = 0
	_n._emit({"e": "phone-stop"})
	if tonight.has("phone"):
		_break("phone")
	else:
		_kept("phone_not")


func answer() -> void:
	if not ringing:
		return
	var right := tonight.has("phone") and ringing == 3
	ringing = 0
	var at := _n.phone()
	_n._emit({"e": "phone-answer", "right": right, "x": at[0], "z": at[1]})
	if right:
		_kept("phone")
	else:
		_break("phone" if tonight.has("phone") else "phone_not")


func _still(dt: float) -> void:
	if _dark <= 0.0:
		return
	_dark -= dt
	# Nobody stops dead.
	if DARK - _dark > 0.9 and _n.clerk.speed > 0.5:
		_moved += dt
	if _moved > 0.25:
		_dark = 0.0
		_break("still")
	elif _dark <= 0.0:
		_kept("still")


func _glass(dt: float) -> void:
	if tapping <= 0.0:
		return
	tapping -= dt
	if TAPS - tapping > 1.6 and _n.clerk.z < 2.0:
		_near += dt
	var caught := _near > 0.5
	if caught or tapping <= 0.0:
		tapping = 0.0
		_n._emit({"e": "glass", "on": false})
		if caught:
			_break("glass")
		else:
			_kept("glass")


func _clock(dt: float) -> void:
	var c := _n.clock
	if tonight.has("midnight") and not _at.has("midnight!"):
		if c >= MIDNIGHT and c < MIDNIGHT + 45.0:
			if not punch:
				_n._emit({"e": "midnight"})
			punch = true
		elif punch:
			punch = false
			_at["midnight!"] = INF
			_break("midnight")
	if tonight.has("three") and not _at.has("soon!") and c >= THREE - 14.0:
		_at["soon!"] = INF
		_n._emit({"e": "three"})
	if tonight.has("three") and not _at.has("three!"):
		if c >= THREE and c < THREE + 12.0:
			if _n._staff_side():
				_behind += dt
			if _behind > 1.6:
				_at["three!"] = INF
				_break("three")
		elif c >= THREE + 12.0:
			_at["three!"] = INF
			_kept("three")


## The card is stamped once more.
func punched() -> void:
	if punch:
		punch = false
		_at["midnight!"] = INF
		_n._emit({"e": "punched-again"})
		_kept("midnight")


## A bus has pulled in.
func bus_in() -> void:
	if tonight.has("boxes") and _n.boxes.any(func(b: GoodsBox) -> bool: return not Night.PILES.any(func(p: Vector2) -> bool: return b.x == p.x and b.z == _n.dm.d - p.y)):
		_break("boxes")


func sold(id: String) -> void:
	if id != "newspaper" or not tonight.has("paper"):
		return
	for s in _n.slots:
		if s.state.product == id and s.state.qty > 0:
			return
	if not _n.clerk.hands.has(id):
		_break("paper")


func _hush() -> void:
	if ringing:
		ringing = 0
		_n._emit({"e": "phone-stop"})
	if tapping > 0.0:
		tapping = 0.0
		_n._emit({"e": "glass", "on": false})
	_dark = 0.0
