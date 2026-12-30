class_name UiFlip
extends UiRow
## A ticket with two sides. Press it and it turns over.

var words := ["Off", "On"]
var _turn := 0.0


func _init(name_ := "", v: Variant = null, sub := "") -> void:
	super(name_, v)
	under = sub
	share = 0.26


func paint(r: Rect2) -> void:
	var on: bool = value
	var f := Ui.face("label")
	var w := maxf(f.wide(words[0]), f.wide(words[1])) + 22.0
	var b := Rect2(r.end.x - w, floorf((r.size.y - f.cap - 9.0) / 2.0), w, f.cap + 9.0)
	Ui.nine(self, "groove", Rect2(b.position.x - 4, b.position.y + 2.0, b.size.x + 4, b.size.y - 2.0))
	if _turn > 0.0:
		# Edge on, for a moment.
		b.position.y += floorf(b.size.y / 2.0) - 2.0
		b.size.y = 5.0
	Ui.nine(self, "ticket_mint" if on else "ticket_behind", b)
	if has_focus():
		edge(b)
	if _turn <= 0.0:
		var y := b.position.y + floorf((b.size.y - f.cap) / 2.0)
		if on:
			Ui.piece(self, "tick", Vector2(b.position.x + 5, y + 1.0), Ui.green())
		Ui.text(self, "label", Vector2(b.position.x + (15.0 if on else 4.0), y), words[int(on)], Ui.TEXT, 1, b.size.x - (18.0 if on else 8.0))


func _process(dt: float) -> void:
	if _turn > 0.0:
		_turn -= dt
		if _turn <= 0.0:
			queue_redraw()


func spoken() -> String:
	return words[int(value == true)]


func push() -> void:
	_turn = 0.05 if Ui.motion else 0.0
	Ui.cue("ui_off" if value else "ui_on")
	set_to(not value)
	queue_redraw()


func nudge(d: String) -> bool:
	if d == "left" and value or d == "right" and not value:
		push()
	return d == "left" or d == "right"


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
		accept_event()
		push()
