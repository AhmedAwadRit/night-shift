class_name UiGain
extends Control
## The driver has seen it: a ticket hangs from the bus board for a moment, with how much longer the bus waits and what for.

const LASTS := 2.2
const COMES := 0.14

var _secs := 0.0
var _why := ""
var _t := LASTS


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	visible = false


func show_gain(secs: float, why: String) -> void:
	# Two in one breath are one.
	_secs = secs + (_secs if _t < 0.4 else 0.0)
	_why = why
	_t = 0.0
	visible = true
	size = _room()
	queue_redraw()


func _number() -> String:
	return "+%d s" % roundi(_secs)


func _room() -> Vector2:
	var a := Ui.face("strong")
	var b := Ui.face("label")
	return Vector2(a.wide(_number()) + b.wide(_why) + 22.0, maxf(a.cap, b.cap) + 13.0)


func _process(dt: float) -> void:
	if not visible:
		return
	_t += dt
	if _t >= LASTS:
		visible = false
		return
	queue_redraw()


func _draw() -> void:
	var up := 0.0
	if Ui.motion:
		# Down from behind the board, and up again.
		up = roundf(size.y * maxf(1.0 - _t / COMES, 1.0 - (LASTS - _t) / COMES)) if _t < COMES or _t > LASTS - COMES else 0.0
	var box := Rect2(Vector2(0, -up), size)
	Ui.nine(self, "ticket_mint", box)
	var a := Ui.face("strong")
	var b := Ui.face("label")
	Ui.text(self, "strong", box.position + Vector2(8, 6), _number(), Ui.TEXT)
	Ui.text(self, "label", box.position + Vector2(14.0 + a.wide(_number()), 6.0 + a.cap - b.cap), _why, Ui.TEXT)
