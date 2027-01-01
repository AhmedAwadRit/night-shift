class_name UiWheels
extends Control
## Letters on wheels, twelve of them, as on a price gun. Type, or turn each wheel up and down and move along, so a pad
## can write a name too.

signal changed(value: String)
signal done

const CELL := 14.0
const MOST := 12

var value := ""
## Capitals and figures only, as on a sign.
var capitals := false
## Said in the empty boxes.
var asks := ""
var ink := Ui.TEXT
var _at := 0


func _init(v := "", c := false, a := "") -> void:
	value = v.left(MOST)
	capitals = c
	asks = a
	focus_mode = FOCUS_ALL
	_at = mini(value.length(), MOST - 1)
	Ui.say(self, asks, value)


func _ready() -> void:
	focus_entered.connect(queue_redraw)
	focus_exited.connect(queue_redraw)


func named(id: String) -> UiWheels:
	set_meta("spot", id)
	return self


func _get_minimum_size() -> Vector2:
	return Vector2(CELL * MOST + 6.0, Ui.face("strong").cap + 25.0)


func _put(v: String, at: int) -> void:
	var was := value
	value = v.left(MOST)
	_at = clampi(at, 0, MOST - 1)
	queue_redraw()
	if value != was:
		Ui.cue("ui_pencil")
		Ui.say(self, asks, value)
		changed.emit(value.strip_edges())


## A key on a keyboard. True if it was for writing.
func typed(e: InputEventKey) -> bool:
	var k: int = e.keycode
	if e.is_command_or_control_pressed() and not e.alt_pressed:
		if k == KEY_V:
			for ch in DisplayServer.clipboard_get().strip_edges().left(MOST):
				_letter(ch)
			return true
		return false
	match k:
		KEY_BACKSPACE:
			if _at < value.length():
				if _at > 0:
					_put(value.erase(_at - 1), _at - 1)
			else:
				_put(value.left(-1) if value else "", maxi(0, value.length() - 1))
			return true
		KEY_DELETE:
			if _at < value.length():
				_put(value.erase(_at), _at)
			return true
		KEY_HOME:
			_put(value, 0)
			return true
		KEY_END:
			_put(value, value.length())
			return true
	if e.unicode >= 32 and e.unicode != 127:
		_letter(String.chr(e.unicode))
		return true
	return false


func _letter(ch: String) -> void:
	if capitals:
		ch = ch.to_upper()
	if not Ui.face("strong").font.has_char(ch.unicode_at(0)):
		Ui.cue("ui_no")
		return
	if value.length() < _at:
		value = value.rpad(_at)
	if value.length() >= MOST and _at < value.length():
		_put(value.left(_at) + ch + value.substr(_at + 1), _at + 1)
	else:
		_put(value.insert(_at, ch), _at + 1)


## What a wheel can say, in order. After a letter come small ones, unless it is all capitals.
func _wheel() -> String:
	var big := capitals or _at == 0 or (_at <= value.length() and value[_at - 1] == " ")
	var abc := "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
	return " " + (abc if big else abc.to_lower()) + ("0123456789’&-." if capitals else "’-.")


func nudge(d: String) -> bool:
	if d == "left" or d == "right":
		var to := _at + (1 if d == "right" else -1)
		if to < 0 or to >= MOST or to > value.length():
			return true
		_at = to
		Ui.cue("ui_move")
		queue_redraw()
		return true
	# On a keyboard the arrows leave the box; on a pad they turn the wheel.
	if UiKeys.device == "keys":
		return false
	var w := _wheel()
	var now := w.findn(value[_at]) if _at < value.length() else 0
	var ch := w[posmod(maxi(0, now) + (1 if d == "up" else -1), w.length())]
	var v := value.rpad(_at + 1)
	_put((v.left(_at) + ch + v.substr(_at + 1)).strip_edges(false, true) if ch == " " else v.left(_at) + ch + v.substr(_at + 1), _at)
	return true


func push() -> void:
	done.emit()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		grab_focus()
		_at = clampi(int((e.position.x - 3.0) / CELL), 0, mini(value.length(), MOST - 1))
		queue_redraw()
		accept_event()


func _draw() -> void:
	var f := Ui.face("strong")
	var h := f.cap + 11.0
	var y := 7.0
	Ui.nine(self, "groove", Rect2(0, y, CELL * MOST + 6.0, h + 4.0))
	for i in MOST:
		var b := Rect2(3.0 + i * CELL, y + 2.0, CELL - 1.0, h)
		var ch := value[i] if i < value.length() else ""
		draw_rect(b, Ui.LIGHT if ch else Color("#d8cdb0"))
		draw_rect(Rect2(b.position.x, b.end.y - 2, b.size.x, 2), Color("#b3a68a"))
		if ch:
			Ui.text(self, "strong", b.position + Vector2(0, floorf((h - 2.0 - f.cap) / 2.0)), ch, ink, 1, b.size.x)
		if has_focus() and i == _at:
			var e := b.grow(1.0)
			for q: Rect2 in [Rect2(e.position, Vector2(e.size.x, 2)), Rect2(e.position.x, e.end.y - 2, e.size.x, 2), Rect2(e.position, Vector2(2, e.size.y)), Rect2(e.end.x - 2, e.position.y, 2, e.size.y)]:
				draw_rect(q, Ui.ORANGE)
			if UiKeys.pads():
				Ui.piece(self, "arrow_up", Vector2(b.position.x + 3, 0), Ui.ORANGE)
				Ui.piece(self, "arrow_down", Vector2(b.position.x + 3, y + h + 6.0), Ui.ORANGE)
	if not value and asks:
		Ui.text(self, "label", Vector2(3.0 + CELL * (1.4 if has_focus() else 0.4), y + 2.0 + floorf((h - Ui.face("label").cap) / 2.0) - 1.0), asks, Ui.SOFT)
