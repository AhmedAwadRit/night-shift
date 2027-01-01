class_name UiHint
extends Control
## A small pink note, stuck to the till: one hint at a time, in Odete's hand, because she would.

## Clicked, where there is something to put aside.
signal skipped

var text := ""
## Can be put aside: the key that does it stands in the corner.
var can_skip := false:
	set(v):
		if v == can_skip:
			return
		can_skip = v
		mouse_filter = MOUSE_FILTER_STOP if v else MOUSE_FILTER_IGNORE
		lay()
## Which key that is.
var key := "skip"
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


## On the screen from edge to edge, and staying: whatever belongs to it may show itself now.
func there() -> bool:
	return visible and text != "" and _gone <= 0.0 and not (has_meta("shove") and (get_meta("shove") as Tween).is_running())


func lay() -> void:
	if not text:
		return
	_ink = UiInk.even(text, "hand", size.x - 17.0)
	size.y = _ink.size.y + 24.0 + (14.0 if can_skip else 0.0)
	queue_redraw()


func _gui_input(e: InputEvent) -> void:
	if can_skip and e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		skipped.emit()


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
	if can_skip:
		var f := Ui.face("label")
		var cap := UiKeys.cap(key)
		var y := size.y - 24.0
		var x := size.x - 10.0 - f.wide("Skip")
		Ui.text(self, "label", Vector2(x, y + floorf((UiKeys.HIGH - f.cap) / 2.0)), "Skip", Color(Ui.PEN, 0.75))
		if cap:
			UiKeys.draw(self, cap, Vector2(x - UiKeys.wide(cap) - 4.0, y), "your")
