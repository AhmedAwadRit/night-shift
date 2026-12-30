class_name UiHint
extends Control
## A small pink note, stuck to the till: one hint at a time, in Odete's hand, because she would.

var text := ""
var _ink: UiInk
var _gone := 0.0


func _init() -> void:
	visible = false
	mouse_filter = MOUSE_FILTER_IGNORE


func say(s: String) -> void:
	if s == text:
		return
	var had := visible and text
	text = s
	if s:
		_gone = 0.0
		lay()
		visible = true
		Ui.cue("ui_page")
		Ui.shove(self, Vector2(0, -7), 0.08, 2)
	elif had:
		_gone = 0.1
		Ui.cue("ui_page")
		if not Ui.motion:
			visible = false


func lay() -> void:
	if not text:
		return
	_ink = UiInk.even(text, "hand", size.x - 17.0)
	size.y = _ink.size.y + 24.0
	queue_redraw()


func _process(dt: float) -> void:
	if _gone > 0.0:
		_gone -= dt
		position.y -= dt * 90.0
		if _gone <= 0.0:
			visible = false


func _draw() -> void:
	if not _ink:
		return
	Ui.nine(self, "pink", Rect2(Vector2.ZERO, size))
	_ink.draw(self, Vector2(8, 11), Ui.PEN)
