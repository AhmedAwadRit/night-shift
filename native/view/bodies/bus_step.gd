extends RefCounted
# On and off the bus: where somebody is drawn while the rules have them at its side.
#
# The rules know a point beside the bus and a straight line to the shop's door. The bus has a
# doorway 1.30 wide, leaves that stick out 0.64 when they are open and leave 0.88 between them, and
# two steps. So whoever gets on or off is drawn a little away from where the rules have them:
# straight through the middle between the leaves, up or down real steps, and well inside by the
# time the rules let the doors shut. Nobody is later or earlier anywhere for it, and from the
# shop's door on they are where the rules say.
#
#   if BusStep.near(guest):
#       var on := BusStep.of(guest, place, in_)      in_: 0 to 1, how far they are gone from the rules
#       place = on.place
#       body.lead(on.way, on.fast, floor)            floor: a Callable, how high it is at a place
#
# Nothing here changes a guest.

const Street := preload("res://view/street/street.gd")

## The bus's side with its doors, and the edges of its two steps, going in.
const SIDE := Street.STOP.z + 1.25
const EDGES: Array[float] = [SIDE, Street.STOP.z + 0.8]
const HIGH: Array[float] = [0.33, 0.52]
## Where the shop has them back: beyond this they are drawn where the rules have them.
const SHOP := -0.9
## Getting off: how far inside they start.
const INSIDE := 0.85
## Getting on: from here to there they go straight in, and how far in they are when the rules are done.
const STRAIGHT := -2.5
const GONE := -3.72
## Where a hand goes out for the pole.
const POLE := -2.75
## And from there until they are out of sight.
const FURTHER := 0.55

static var _way: PackedVector2Array
static var _far: PackedFloat32Array


## Is this somebody the bus has to do with?
static func near(g: Guest) -> bool:
	if g.z >= SHOP:
		return false
	return g.state == "entering" and not g.get("side") or _gets_on(g)        # `side`: came along the pavement


static func _gets_on(g: Guest) -> bool:
	if g.state == "gone":
		return true
	if g.state != "leaving":
		return false
	if not g.path:
		return g.x > Night.BUS.on - 0.9 and g.z < -2.6
	return g.path[-1][0] == Night.BUS.on and g.path[-1][1] == Night.BUS.side


## Where they are drawn, which way they face, and how fast they go there. `kneel` is how far down
## the bus is.
static func of(g: Guest, at: Vector3, in_ := 0.0, kneel := 0.0) -> Dictionary:
	var p := Vector2(at.x, at.z)
	var q: Vector2
	var ahead: Vector2
	if g.state == "entering":
		q = _off(p)
		var to := Vector2(g.path[0][0], g.path[0][1]) if g.path else p + Vector2(0, 1)
		ahead = _off(p + (to - p).limit_length(0.05))
	else:
		var s := _along(p)
		q = _on(s)
		ahead = _on(s + 0.05)
		if s >= _whole() - 0.001:
			q.y = GONE - FURTHER * in_
			ahead = q + Vector2(0, -0.06)
	var go := ahead - q
	return {
		place = Vector3(q.x, body(q.y, kneel), q.y),
		way = atan2(go.x, go.y) if go.length() > 0.001 else g.heading,
		fast = go.length() / 0.05 * maxf(g.speed, 1.2 if g.state == "gone" else 0.0),
	}


## How high the floor is under a foot: pavement, step, step.
static func floor_at(z: float, kneel: float) -> float:
	for i in range(EDGES.size() - 1, -1, -1):
		if z < EDGES[i]:
			return HIGH[i] - kneel
	return 0.0


## And how high the body is carried over it: no jumps.
static func body(z: float, kneel: float) -> float:
	var y := 0.0
	var before := 0.0
	for i in EDGES.size():
		y += (HIGH[i] - kneel * (1.0 if i == 0 else 0.0) - before) * smoothstep(EDGES[i] + 0.22, EDGES[i] - 0.22, z)
		before = HIGH[i]
	return y


# ---------------------------------------------------------------- off

## They start inside, and by the shop's door they have caught up. In the middle until the leaves
## are behind them.
static func _off(p: Vector2) -> Vector2:
	var u := clampf((p.y - Night.BUS.side) / (SHOP - Night.BUS.side), 0.0, 1.0)
	var z := p.y - INSIDE * pow(1.0 - u, 1.3)
	return Vector2(lerpf(Night.BUS.off, p.x, smoothstep(STRAIGHT, SHOP, z)), z)


# ---------------------------------------------------------------- on

## How far they have come on the rules' way from the shop's door to the bus.
static func _along(p: Vector2) -> float:
	var a := _from()
	var b := Vector2(Night.BUS.on, -2.85)
	if p.y <= b.y:
		return a.distance_to(b) + minf(b.y - p.y, b.y - Night.BUS.side)
	return clampf((p - a).dot((b - a).normalized()), 0.0, a.distance_to(b))


static func _from() -> Vector2:
	return Vector2(Night.DOOR_X + 0.34, SHOP)


static func _whole() -> float:
	return _from().distance_to(Vector2(Night.BUS.on, -2.85)) + (-2.85 - Night.BUS.side)


## The same share of their own way: a bend that comes out straight in front of the doorway.
static func _on(s: float) -> Vector2:
	if not _way:
		var a := _from()
		var d := Vector2(Night.BUS.on, STRAIGHT)
		var b := a + (Vector2(Night.BUS.on, -2.85) - a).normalized() * 2.2
		var c := d + Vector2(0, 0.7)
		for i in 49:
			_way.append(a.bezier_interpolate(b, c, d, i / 48.0))
		_way.append(Vector2(Night.BUS.on, GONE))
		_far.append(0.0)
		for i in range(1, _way.size()):
			_far.append(_far[i - 1] + _way[i].distance_to(_way[i - 1]))
	var whole := _whole()
	var k := clampf(s / whole, 0.0, 1.0)
	var f := whole * k + (_far[-1] - whole) * pow(k, 1.2)
	for i in range(1, _way.size()):
		if f <= _far[i]:
			return _way[i - 1].lerp(_way[i], (f - _far[i - 1]) / (_far[i] - _far[i - 1]))
	return _way[-1]
