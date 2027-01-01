class_name UiBulbs
extends Control
## The three lamps beside the bus board: how many more mistakes this night forgives. Full, on its last legs, or out. One
## that changes flickers first, with a ring round it, so that it is noticed from the corner of an eye.

const EVERY := 20.0
const FLICKERS := 0.8
const RINGS := 2.2
## The last one left dips now and then, all by itself.
const DIPS := 3.6
const SHAPES: Array[String] = ["lamp_out", "lamp_dim", "lamp_full"]

var _now: Array[int] = [2, 2, 2]
var _was: Array[int] = [2, 2, 2]
var _t: Array[float] = [9.0, 9.0, 9.0]
var _dip := 0.0
var _key := ""


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	visible = false
	size = Vector2(12.0 + EVERY * 3.0 - 3.0, 31)


## 0 out, 1 on its last legs, 2 full: what the lamp `i` from the left shows with so many of them left.
static func state(lamps: float, i: int) -> int:
	return clampi(roundi((lamps - i) * 2.0), 0, 2)


## Which lamp has just changed.
static func changed(lamps: float, was: float) -> int:
	return clampi(ceili(maxf(lamps, was)) - 1, 0, 2)


## As it is, without any fuss.
func put(lamps: float) -> void:
	for i in 3:
		_now[i] = state(lamps, i)
		_was[i] = _now[i]
		_t[i] = 9.0
	_key = ""


func refresh(lamps: float, dt: float) -> void:
	for i in 3:
		var s := state(lamps, i)
		if s != _now[i]:
			_was[i] = _now[i]
			_now[i] = s
			_t[i] = 0.0
		_t[i] += dt
	_dip = fmod(_dip + dt, DIPS)
	var key := str(range(3).map(func(i: int) -> String: return "%d%s" % [_seen(i), _ringed(i)]))
	if key != _key:
		_key = key
		queue_redraw()


## What the lamp `i` looks like at this moment.
func _seen(i: int) -> int:
	if Ui.motion:
		if _t[i] < FLICKERS:
			return _now[i] if floori(_t[i] * 19.0) % 5 in [1, 2, 4] else maxi(_was[i], _now[i])
		if _now[1] == 0 and i == 0 and _dip < 0.14:
			return maxi(0, _now[i] - 1)
	return _now[i]


func _ringed(i: int) -> bool:
	return _t[i] < RINGS and (not Ui.motion or floori(_t[i] * 5.0) % 2 == 0)


func _draw() -> void:
	for x: float in [10.0, size.x - 14.0]:
		Ui.tile(self, "hanger", Rect2(x, -position.y, 4, position.y + 3))
	Ui.nine(self, "case_board", Rect2(Vector2.ZERO, size))
	for i in 3:
		var at := Vector2(6.0 + i * EVERY, 7)
		var s := _seen(i)
		if s == 2:
			draw_rect(Rect2(at - Vector2(1, 1), Vector2(19, 19)), Color(1.0, 0.7, 0.12, 0.2))
		Ui.piece(self, SHAPES[s], at)
		if _ringed(i):
			draw_rect(Rect2(at - Vector2(1, 1), Vector2(19, 19)), Color("#fff6dc"), false, 1.0)
