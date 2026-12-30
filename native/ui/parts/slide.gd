class_name UiSlide
extends UiRow
## A ticket pushed along its rail. Twenty places, 0 to 1.

const STEP := 0.05

var _drag := false


func ticket() -> Vector2:
	var f := Ui.face("tiny")
	return Vector2(f.wide("100") + 11.0, f.cap + 9.0)


func paint(r: Rect2) -> void:
	var t := ticket()
	var y := floorf((r.size.y - 7.0) / 2.0)
	Ui.nine(self, "groove", Rect2(r.position.x, y, r.size.x, 7))
	var x := roundf((r.size.x - t.x) * float(value))
	if x > 2.0:
		Ui.nine(self, "groove_full", Rect2(r.position.x + 2, y + 2, x, 3))
	var b := Rect2(r.position.x + x, floorf((r.size.y - t.y) / 2.0), t.x, t.y)
	Ui.nine(self, "ticket", b)
	if has_focus():
		edge(b)
	Ui.text(self, "tiny", b.position + Vector2(0, floorf((t.y - Ui.face("tiny").cap) / 2.0)), str(roundi(float(value) * 100.0)), Ui.TEXT, 1, t.x)


func spoken() -> String:
	return str(roundi(float(value) * 100.0))


func nudge(d: String) -> bool:
	if d != "left" and d != "right":
		return false
	set_to(snappedf(clampf(float(value) + (STEP if d == "right" else -STEP), 0.0, 1.0), STEP))
	Ui.cue("ui_slider")
	return true


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		_drag = e.pressed and right().grow(4.0).has_point(e.position)
		if _drag:
			_to(e.position.x)
		accept_event()
	elif e is InputEventMouseMotion and _drag:
		_to(e.position.x)
		accept_event()


func _to(x: float) -> void:
	var r := right()
	var w := ticket().x
	var v := snappedf(clampf((x - r.position.x - w / 2.0) / (r.size.x - w), 0.0, 1.0), STEP)
	if v != value:
		set_to(v)
		Ui.cue("ui_slider")
