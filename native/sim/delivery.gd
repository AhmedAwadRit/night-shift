class_name Delivery
extends RefCounted
## The wholesaler's van and whoever drives it. It pulls up in front of the shop a few seconds after it was sent for, the
## driver gets out, carries the boxes in and sets them down beside each other by the door, and drives off. From there on
## they are the clerk's business.
##
## The van needs the place where the buses stop, so each waits for the other. What has not been set down yet stays in
## Night.van: if the night ends first, it is behind the curtain like everything else.
##
## Tells: {e: "van-here"}, {e: "delivered", id, n, x, z, level} for each box, {e: "van", on: false, n} once the last one
## is down, {e: "van-goes"}.

## Seconds from sending for it until it stands outside, and how much of that it can be seen for.
const AFTER := 6.5
const COMES := 2.8
const GOES := 2.6
## Where it stands, the cab where the driver gets out, and the back where the boxes come from.
const STOP := Vector2(6.9, -4.05)
const CAB := Vector2(8.15, -2.9)
const BACK := Vector2(4.35, -3.55)
const PACE := 2.7
## Boxes in the driver's arms at a time, and seconds for picking them up and for setting one down.
const ARMS := 3
const LOADS := 0.8
const SETS := 0.5
## Beside the door, along the window: from the west wall, in this order. So far from the glass.
const PLACES: Array[float] = [3.06, 2.5, 5.36, 5.92, 6.48, 1.94]
const FROM_GLASS := 0.34
## How far from the boxes the driver stands.
const REACH := 0.62

## Nothing, "comes", "out", "loads", "in", "sets", "back", "off" (to the cab) or "goes".
var phase := ""
var t := 0.0
## The driver.
var x := 0.0
var z := 0.0
var heading := 0.0
var speed := 0.0
var dist := 0.0
## In their arms, the bottom one first, as {id, n}.
var arms: Array[Dictionary] = []
## So many have been taken out of the van so far.
var taken := 0
var _path: Array[Vector2] = []
var _left: Array[Dictionary] = []
var _place := {}
var _n: Night


func _init(n: Night) -> void:
	_n = n


## The van can be seen.
func there() -> bool:
	return phase != ""


## So can the driver.
func walks() -> bool:
	return phase in ["out", "loads", "in", "sets", "back", "off"]


## There are still some in the van.
func more() -> bool:
	return not _left.is_empty()


## Where the box goes that is being set down, as place() has it.
func at() -> Dictionary:
	return _place


## Far along with driving up or away, 0 to 1.
func way() -> float:
	return clampf(1.0 - t / COMES if phase == "comes" else t / GOES if phase == "goes" else 1.0, 0.0, 1.0)


## The back of the van is open.
func open() -> bool:
	return phase in ["loads", "in", "sets", "back"]


func step(dt: float) -> void:
	match phase:
		"":
			if _n.van:
				_wait(dt)
		"comes":
			_n.van.t -= dt
			t -= dt
			if t <= 0.0:
				_n.van.t = 0.0
				x = CAB.x
				z = CAB.y
				heading = 0.0
				_left = _boxes(_n.van.cart)
				_to("out", [Vector2(BACK.x, CAB.y), BACK])
				_n._emit({"e": "van-here"})
		"out", "back":
			if _walk(dt):
				heading = PI / 2.0
				_to("loads" if _left else "off", [] as Array[Vector2])
				if phase == "off":
					_path = [Vector2(BACK.x, CAB.y), CAB]
		"loads":
			heading = Night._turn(heading, PI / 2.0, dt * 9.0)
			t += dt
			if t >= LOADS:
				for i in mini(ARMS, _left.size()):
					arms.append(_left.pop_front())
					taken += 1
				_to("in", [Vector2(Night.DOOR_X, -1.0), Vector2(Night.DOOR_X, 0.62)])
				_next()
		"in":
			if _walk(dt):
				_to("sets", [] as Array[Vector2])
		"sets":
			heading = Night._turn(heading, PI, dt * 9.0)
			t += dt
			if t >= SETS:
				_set_down()
		"off":
			if _walk(dt):
				phase = "goes"
				t = 0.0
				_n._emit({"e": "van-goes"})
		"goes":
			t += dt
			if t >= GOES:
				phase = ""


## It stays away for as long as a bus is there or about to be.
func _wait(dt: float) -> void:
	var b := _n.bus
	var free := _n.phase != "shift" or b.phase == "away" and b.wait > 1.5
	if _n.van.t > COMES:
		_n.van.t = maxf(COMES, _n.van.t - dt)
	elif free and _n.phase in ["prep", "shift"]:
		phase = "comes"
		t = _n.van.t


## A bus has to wait its turn for as long as this is in its place.
func in_the_way() -> bool:
	return there() and (phase != "goes" or t < GOES * 0.5)


func _to(what: String, by: Array[Vector2]) -> void:
	phase = what
	t = 0.0
	_path = by


## True once they are there.
func _walk(dt: float) -> bool:
	if not _path:
		speed = 0.0
		return true
	var d := _path[0] - Vector2(x, z)
	speed = minf(PACE * (0.86 if arms else 1.0), speed + dt * 9.0)
	var m := minf(d.length(), speed * dt)
	if d.length() > 0.001:
		var by := d.normalized() * m
		x += by.x
		z += by.y
		heading = Night._turn(heading, atan2(d.x, d.y), dt * 11.0)
	dist += m
	if d.length() - m < 0.03:
		_path.pop_front()
	if not _path:
		speed = 0.0
	return not _path


## Where the next box goes, and the way there from the door. With no room left by the door it is carried through to the
## back, and that is not worth watching: it is behind the curtain.
func _next() -> void:
	_place = place(_n)
	if _place:
		_path.append(Vector2(_place.x, _place.z + REACH))


func _set_down() -> void:
	var b: Dictionary = arms.pop_front()
	_put(b)
	if arms:
		_path = [] as Array[Vector2]
		_next()
		phase = "in"
		t = 0.0
		return
	if not _left:
		_n.van = {}
		_n._count_loose()
		_n._emit({"e": "van", "on": false, "n": _total})
	_to("back", [Vector2(Night.DOOR_X, 0.62), Vector2(Night.DOOR_X, -1.0), BACK])


var _total := 0


func _put(b: Dictionary) -> void:
	var at := _place if _place else place(_n)
	_total += b.n
	_n.van.cart[b.id] -= b.n
	if at:
		_n.boxes.append(GoodsBox.new(b.id, b.n, at.x, at.z, at.level))
		_n._emit({"e": "delivered", "id": b.id, "n": b.n, "x": at.x, "z": at.z, "level": at.level})
	else:
		Stockroom.put(_n.save, b.id, b.n)
	_place = {}
	_n._count_loose()


## All of it at once, for when nobody is there to watch: what is still in the van or in their arms stands by the door.
func hurry() -> void:
	if not _n.van:
		phase = ""
		return
	arms.append_array(_left if there() and phase != "comes" else _boxes(_n.van.cart))
	_left.clear()
	_place = {}
	for b in arms:
		_put(b)
	arms.clear()
	_n.van = {}
	phase = ""
	_n._count_loose()


## {id: pieces} in boxes, with what its shelf needs most last, so that it ends up on top.
func _boxes(cart: Dictionary) -> Array[Dictionary]:
	_total = 0
	taken = 0
	var out: Array[Dictionary] = []
	for id: String in _n.by_need(cart):
		var left: int = cart[id]
		while left > 0:
			out.append({"id": id, "n": mini(left, Stockroom.BOX)})
			left -= Stockroom.BOX
	return out


## The next free place by the door, {x, z, level}: beside each other first, then a second layer. {} if there is none.
static func place(n: Night) -> Dictionary:
	for high in Night.STACK:
		for at in PLACES:
			if not _clear(n, at):
				continue
			var there_ := n.boxes.filter(func(b: GoodsBox) -> bool: return absf(b.x - at) < 0.45 and absf(b.z - FROM_GLASS) < 0.45)
			if there_.size() == high and there_.all(func(b: GoodsBox) -> bool: return b.x == at and b.z == FROM_GLASS and b.n > 0):
				return {"x": at, "z": FROM_GLASS, "level": high}
	return {}


## It still stands where the driver left it.
static func by_door(b: GoodsBox) -> bool:
	return b.z == FROM_GLASS and PLACES.has(b.x)


## Nothing stands there, and the mop does not lean there.
static func _clear(n: Night, at: float) -> bool:
	return n.nav.open(floori(at - 0.2), 0, false) and n.nav.open(floori(at + 0.2), 0, false) and not (n.mop_at and absf(n.mop_at[0] - at) < 0.4)
