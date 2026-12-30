class_name UiTill
extends Control
## The till at your right hand: what is in it, in green lamps that roll when it changes, and above that the last thing
## it rang up. News comes out of the slot on top as till roll.

const GREEN := Color("#b9f2cf")
const DIM := Color("#5fa582")
const UP := Color("#e9ffd0")
const DOWN := Color("#ffb27a")
const HOLD := 2.6

var lamps := UiLamps.new(92, 23, Color("#0b1b14"))
var _money := 0.0
var _shown := 0.0
var _step := 0.0
var _last := ""
var _tone := DIM
var _for := 0.0
var _idle := ""
var _was := ""


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	add_child(lamps)


func _ready() -> void:
	refit()


func refit() -> void:
	lamps.fit()
	lamps.position = Vector2(8, 13)
	size = (lamps.size + Vector2(16, 24)).ceil()
	custom_minimum_size = size
	queue_redraw()


func _draw() -> void:
	Ui.nine(self, "case_till", Rect2(0, 5, size.x, size.y - 5))
	Ui.nine(self, "slot", Rect2(5, 0, size.x - 10, 7))


## Where paper comes out, from the top left corner of the till.
func slot() -> Rect2:
	return Rect2(9, 3, size.x - 18, 0)


## What is in it now. The figures roll there unless `now`.
func hold(money: float, now := false) -> void:
	if is_equal_approx(money, _money) and not now:
		return
	_money = money
	_step = maxf(0.05, absf(_money - _shown) / 16.0)
	if now or not Ui.motion:
		_shown = _money
	_paint(now)


## Ring something up: its name, and what came in or went out.
func ring(what: String, amount: float) -> void:
	_last = "%s %s" % [what, ("+" if amount > 0.0 else "") + Ui.euro(amount)]
	_tone = UP if amount > 0.0 else DOWN
	_for = HOLD
	_paint()


## What the small line says the rest of the time.
func idle(s: String) -> void:
	if s != _idle:
		_idle = s
		_paint()


func _process(dt: float) -> void:
	if _for > 0.0:
		_for -= dt
		if _for <= 0.0:
			_paint()
	if not is_equal_approx(_shown, _money):
		_shown = move_toward(_shown, _money, _step * dt * 60.0)
		_paint()


func _paint(now := false) -> void:
	var top := _last if _for > 0.0 else _idle
	var sum := Ui.euro2(snappedf(_shown, 0.05) if not is_equal_approx(_shown, _money) else _money)
	var key := top + "|" + sum
	if key == _was:
		return
	_was = key
	var l := lamps
	l.clear()
	while UiLamps.wide(top) > 90:
		# The amount matters more than the end of the name.
		var cut := top.rfind(" ")
		top = top.left(cut - 1).strip_edges() + top.substr(cut) if cut > 1 else top.left(-1)
	l.write(top, 1, 1, _tone if _for > 0.0 else DIM)
	l.write_big(sum, 91 - UiLamps.big_wide(sum), 9, GREEN)
	l.turn(now or not is_equal_approx(_shown, _money))
