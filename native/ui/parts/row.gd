class_name UiRow
extends Control
## One line of the settings: its name on the left and something to push, flip or choose on the right. Left and right
## change it, so a pad never has to aim.

signal changed(value: Variant)

const HIGH := 22.0

var label := ""
var under := ""
var value: Variant
## How much of the width belongs to the thing on the right.
var share := 0.5


func _init(name_ := "", v: Variant = null) -> void:
	label = name_
	value = v
	focus_mode = FOCUS_ALL
	Ui.press(self)
	size_flags_horizontal = SIZE_EXPAND_FILL


func _ready() -> void:
	mouse_entered.connect(func() -> void:
		if not has_focus():
			grab_focus()
			Ui.cue("ui_move"))
	focus_entered.connect(func() -> void:
		Ui.say(self, "%s: %s" % [label, spoken()], under)
		queue_redraw())
	focus_exited.connect(queue_redraw)


func named(id: String) -> UiRow:
	set_meta("spot", id)
	return self


func _get_minimum_size() -> Vector2:
	return Vector2(120, maxf(HIGH, Ui.face("read").line + (Ui.face("tiny").line + 1.0 if under else 0.0) + 5.0))


## A choice may hold words beside numbers, and those two are not to be compared.
static func _same(a: Variant, b: Variant) -> bool:
	return typeof(a) == typeof(b) and a == b


func set_to(v: Variant) -> void:
	if _same(v, value):
		return
	value = v
	queue_redraw()
	Ui.say(self, "%s: %s" % [label, spoken()], under)
	changed.emit(v)


func right() -> Rect2:
	var w := floorf(size.x * share)
	return Rect2(size.x - w, 0, w, size.y)


func _draw() -> void:
	var c := Color.WHITE if has_focus() else Ui.LIGHT
	var f := Ui.face("read")
	var h: float = f.cap + (Ui.face("tiny").line if under else 0.0)
	var y := floorf((size.y - h) / 2.0)
	if has_focus():
		Ui.piece(self, "arrow_right", Vector2(0, y + floorf(f.cap / 2.0) - 3.0), Ui.ORANGE)
	Ui.text(self, "bold" if has_focus() else "read", Vector2(8, y), label, c)
	if under:
		Ui.text(self, "tiny", Vector2(8, y + f.cap + 4.0), Ui.fit("tiny", under, size.x - right().size.x - 12.0), Ui.MINT)
	paint(right())


## The same in words, for whoever has it read out.
func spoken() -> String:
	return str(value)


## What is on the right.
func paint(_r: Rect2) -> void:
	pass


func edge(b: Rect2) -> void:
	b = b.grow(1.0)
	for q: Rect2 in [Rect2(b.position.x + 1, b.position.y, b.size.x - 2, 2), Rect2(b.position.x + 1, b.end.y - 2, b.size.x - 2, 2), Rect2(b.position.x, b.position.y + 1, 2, b.size.y - 2), Rect2(b.end.x - 2, b.position.y + 1, 2, b.size.y - 2)]:
		draw_rect(q, Ui.ORANGE)
