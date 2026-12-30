class_name UiSample
extends UiTicket
## A paint sample: a ticket that is nothing but its colour, or its three colours.

var colors: Array[Color] = []


func _init(c: Array[Color] = [], then := Callable()) -> void:
	super("", then)
	colors = c
	toggle_mode = true


func _get_minimum_size() -> Vector2:
	return Vector2(maxf(24.0, least), 20.0 + foot)


func _draw() -> void:
	var mine := has_focus()
	var y := -2.0 if mine or button_pressed else 1.0
	var box := Rect2(0, y, size.x, size.y - y)
	Ui.nine(self, "ticket", box)
	var in_ := Rect2(box.position + Vector2(3, 3), box.size - Vector2(6, 3))
	draw_rect(in_, Ui.INK)
	var w := (in_.size.x - 2.0) / maxf(1.0, colors.size())
	for i in colors.size():
		var x := floorf(in_.position.x + 1.0 + i * w)
		draw_rect(Rect2(x, in_.position.y + 1.0, floorf(in_.position.x + 1.0 + (i + 1) * w) - x, in_.size.y - 1.0), colors[i])
	if button_pressed:
		# Chosen: ticked, on a scrap of white so that it shows on any colour.
		var s := Ui.size_of("tick")
		var p := Vector2(floorf((size.x - s.x) / 2.0), box.position.y + 5.0)
		draw_rect(Rect2(p - Vector2(2, 2), s + Vector2(4, 4)), Ui.INK)
		draw_rect(Rect2(p - Vector2.ONE, s + Vector2(2, 2)), Ui.LIGHT)
		Ui.piece(self, "tick", p, Ui.INK)
	if mine:
		_edge(box, Ui.ORANGE)
