class_name UiBind
extends UiRow
## One action, and what it is on: two keys, then two buttons of a pad. Left and right go along the four; pressing one
## makes it wait for whatever is pressed next.

## Something was given another key, taken from `from` if anything had it.
signal bound(action: String, from: String)

const PLACES := 4
const WAITS := 6.0

var action := ""
## Which of the four is under your hand.
var at := 0
var waiting := false
var _left := 0.0


func _init(a := "") -> void:
	super(UiKeys.NAMES.get(a, a), null)
	action = a
	share = 0.56


func _codes(i: int) -> Variant:
	var mine: Array = UiKeys.bound[action][0 if i < 2 else 1]
	var k := i % 2
	return mine[k] if k < mine.size() else null


func _box(i: int, r: Rect2) -> Rect2:
	var w := floorf((r.size.x - 18.0) / PLACES)
	return Rect2(r.position.x + i * (w + 3.0) + (9.0 if i > 1 else 0.0), floorf((r.size.y - 21.0) / 2.0), w, 21)


func spoken() -> String:
	var all := (UiKeys.bound[action][0] as Array) + (UiKeys.bound[action][1] as Array)
	return ", ".join(all.map(UiKeys.called)) if all else "nothing"


func paint(r: Rect2) -> void:
	# Whoever has no key at all for something had better see it.
	var none: bool = (UiKeys.bound[action][0] as Array).is_empty() and (UiKeys.bound[action][1] as Array).is_empty()
	for i in PLACES:
		var b := _box(i, r)
		var here := has_focus() and i == at
		Ui.nine(self, "groove", b)
		if waiting and here:
			draw_rect(b.grow(-2.0), Ui.ORANGE)
			Ui.text(self, "label", Vector2(b.position.x, b.position.y + floorf((b.size.y - Ui.face("label").cap) / 2.0)), "Press", Ui.TEXT, 1, b.size.x)
			continue
		var c: Variant = _codes(i)
		if c != null:
			var cap := UiKeys.cap_for(c)
			UiKeys.draw(self, cap, Vector2(b.position.x + floorf((b.size.x - UiKeys.wide(cap)) / 2.0), b.position.y + 2.0))
		else:
			draw_rect(Rect2(b.get_center().floor() - Vector2(3, 0), Vector2(7, 1)), Ui.RED_LIGHT if none else Color(Ui.TEAL, 0.8))
		if here:
			edge(b)


func nudge(d: String) -> bool:
	if d != "left" and d != "right":
		return false
	at = clampi(at + (1 if d == "right" else -1), 0, PLACES - 1)
	Ui.cue("ui_move")
	queue_redraw()
	return true


func push() -> void:
	waiting = true
	_left = WAITS
	Ui.cue("ui_press")
	queue_redraw()


func leave() -> void:
	waiting = false
	queue_redraw()


func _process(dt: float) -> void:
	if waiting:
		_left -= dt
		if _left <= 0.0 or not has_focus():
			leave()


## Anything pressed while it waits. True if that was meant for here.
func hears(e: InputEvent) -> bool:
	if not waiting:
		return false
	if e is InputEventMouseButton:
		if e.pressed:
			leave()
		return true
	if e is InputEventKey and (not e.pressed or e.echo):
		return true
	if e is InputEventKey and e.keycode == KEY_ESCAPE:
		Ui.cue("ui_back")
		leave()
		return true
	if e is InputEventKey and (e.keycode == KEY_DELETE or e.keycode == KEY_BACKSPACE):
		UiKeys.unbind(action, at > 1, at % 2)
		_done("")
		return true
	var c: Variant = UiKeys.code_of(e)
	if c == null:
		return e is InputEventKey or e is InputEventJoypadButton
	if (c is String) != (at > 1):
		# A button for a key's place, or the other way round.
		Ui.cue("ui_no")
		return true
	_done(UiKeys.bind(action, c, at % 2))
	return true


func _done(from: String) -> void:
	leave()
	Ui.cue("ui_stamp")
	bound.emit(action, from)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
		accept_event()
		for i in PLACES:
			if _box(i, right()).has_point(e.position):
				at = i
				push()
				return
