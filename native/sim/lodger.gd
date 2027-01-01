class_name Lodger
extends RefCounted
## Something that lives in the dirt nobody mops. It settles in the farthest corner, in a stain of its own, and the lamp
## over it starts to flicker. Only a clean floor beside the stain shows it. Mop the stain and it is gone for a while. Leave
## it, and every so often all the lamps blink and it is nearer, until it is under your feet.
##
## Night emits {e: "lodger", what, x, z, lamp}: comes, blink (nearer), under (right below you: step away), gone (mopped),
## missed (you stepped away in time) and takes.

## Blinks until it is under your feet.
const STEPS := 4
## The size of its stain, and how dirty that has to stay for it to live there.
const R := 0.75
const CLEAN := 0.13
## Seconds it stays below you before it reaches up.
const REACH := 2.2

## away, here or under.
var state := "away"
var x := 0.0
var z := 0.0
var r := R
## The lamp that flickers over it, or -1.
var lamp := -1
## 0 far off, 1 under your feet.
var close := 0.0
## How often it still comes tonight.
var left := 0
## Seconds until it does the next thing.
var t := 0.0
var _n: Night
var _step := 0
var _luck := RandomNumberGenerator.new()


func _init(n: Night, seed_: int) -> void:
	_n = n
	_luck.seed = hash([seed_, "lodger"])
	left = visits(n.save.night)
	t = _luck.randf_range(24.0, 46.0)


static func visits(night: int) -> int:
	return 0 if night < 2 else 1 if night < 4 else 2 if night < 7 else 3


## Seconds between two blinks.
static func patience(night: int) -> float:
	return maxf(17.0, 31.0 - night * 1.4)


func step(dt: float) -> void:
	if _n.teaching or _n.phase != "shift" and state == "away":
		return
	if _n.phase != "shift":
		if state != "away":
			_go("gone")
		return
	match state:
		"away":
			t -= dt
			if t <= 0.0 and left > 0:
				_come()
		"here":
			if _mopped():
				_n.tally.lodgers += 1
				_go("gone")
				return
			# With the mop on its stain it has other things to do.
			if _n.clerk.mopping and JsMath.hypot(_n.clerk.x - x, _n.clerk.z - z) < 1.5:
				return
			# In the dark it does not have to wait for a blink.
			t -= dt * (1.6 if _n.power < 0.5 else 1.0)
			if t <= 0.0:
				_nearer()
		"under":
			t -= dt
			if JsMath.hypot(_n.clerk.x - x, _n.clerk.z - z) > 0.85:
				_go("missed")
				_n.danger.slip("lodger")
			elif t <= 0.0:
				_say("takes")
				_n.danger.doom("lodger", null, "lodger")


func _come() -> void:
	var at := far_corner(_n, _luck)
	if not at:
		t = 10.0
		return
	left -= 1
	_step = 0
	close = 0.0
	state = "here"
	_settle(at[0], at[1])
	t = patience(_n.save.night) * 1.25
	_say("comes")


func _nearer() -> void:
	_step += 1
	close = float(_step) / STEPS
	_n.blink(0.7)
	var c := _n.clerk
	if _step >= STEPS:
		state = "under"
		x = c.x
		z = c.z
		_n.grime.splash(x, z, R, 0.75, 0.0, _n.rng)
		lamp = _lamp_over()
		t = REACH
		_say("under")
		return
	var k := 1.0 / (STEPS - _step + 1)
	var to := _n.nav.nearest(lerpf(x, c.x, k), lerpf(z, c.z, k), false)
	_settle(to.x + 0.5, to.y + 0.5)
	t = patience(_n.save.night)
	_say("blink")


func _settle(x_: float, z_: float) -> void:
	x = x_
	z = z_
	_n.grime.splash(x, z, R, 0.95, 0.0, _n.rng)
	_n.grime.splash(x, z, R * 0.6, 0.6, 0.0, _n.rng)
	lamp = _lamp_over()


func _lamp_over() -> int:
	var best := -1
	var bd := 1e9
	for i in _n.tube_at.size():
		var d := JsMath.hypot(_n.tube_at[i][0] - x, _n.tube_at[i][1] - z)
		if d < bd:
			bd = d
			best = i
	return best


func _mopped() -> bool:
	return _n.grime.dirt_near(x, z, 0.5) < CLEAN


func _go(what: String) -> void:
	_say(what)
	state = "away"
	lamp = -1
	close = 0.0
	t = _luck.randf_range(35.0, 60.0)


func _say(what: String) -> void:
	_n._emit({"e": "lodger", "what": what, "x": x, "z": z, "lamp": lamp})


## Somewhere open, and as far from the counter as the shop allows, as [x, z].
static func far_corner(n: Night, luck: RandomNumberGenerator) -> PackedFloat64Array:
	var all: Array = []
	for z_ in n.dm.d:
		for x_ in range(3, n.dm.w):
			if z_ > 0 and n.nav.open(x_, z_, false) and n.frontage_from_door(x_, z_):
				all.append([JsMath.hypot(x_ + 0.5 - 1.8, z_ + 0.5 - 3.5) + luck.randf() * 2.2, x_, z_])
	if not all:
		return PackedFloat64Array()
	all.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	return PackedFloat64Array([all[0][1] + 0.5, all[0][2] + 0.5])
