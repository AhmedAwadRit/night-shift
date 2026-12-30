class_name UiBay
extends Container
## One bay of shop shelving: a back panel between two slotted posts. Its one child fills the space between them.

const POST := 10.0

var pad := Vector4(5, 6, 5, 6)


class List:
	extends ScrollContainer
	## More than fits between the posts: what is under your hand is always scrolled to. Its edges keep clear of the cut
	## on the left and of the bar on the right.
	var rows := VBoxContainer.new()

	func _init(between := 4) -> void:
		horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		follow_focus = true
		size_flags_vertical = SIZE_EXPAND_FILL
		var m := MarginContainer.new()
		m.size_flags_horizontal = SIZE_EXPAND_FILL
		m.mouse_filter = MOUSE_FILTER_IGNORE
		for q: Array in [["left", 2], ["right", 5], ["top", 1], ["bottom", 1]]:
			m.add_theme_constant_override("margin_" + q[0], q[1])
		rows.size_flags_horizontal = SIZE_EXPAND_FILL
		rows.mouse_filter = MOUSE_FILTER_IGNORE
		rows.add_theme_constant_override("separation", between)
		m.add_child(rows)
		add_child(m)


func _init() -> void:
	mouse_filter = MOUSE_FILTER_STOP


func _get_minimum_size() -> Vector2:
	var m := Vector2.ZERO
	for c in get_children():
		if c is Control and c.visible:
			m = m.max(c.get_combined_minimum_size())
	return m + Vector2(POST * 2.0 + pad.x + pad.z, pad.y + pad.w)


func _notification(what: int) -> void:
	if what == NOTIFICATION_SORT_CHILDREN:
		for c in get_children():
			if c is Control:
				fit_child_in_rect(c, Rect2(POST + pad.x, pad.y, size.x - POST * 2.0 - pad.x - pad.z, size.y - pad.y - pad.w))
		queue_redraw()


func _draw() -> void:
	Ui.tile(self, "back", Rect2(POST - 1.0, 1, size.x - POST * 2.0 + 2.0, size.y - 1.0))
	draw_rect(Rect2(POST - 1.0, 0, size.x - POST * 2.0 + 2.0, 1), Ui.INK)
	draw_rect(Rect2(POST, 1, 3, size.y - 1.0), Color(Ui.NIGHT, 0.35))
	for x: float in [0.0, size.x - POST]:
		Ui.tile(self, "post", Rect2(x, 0, POST, size.y))
		Ui.piece(self, "post_cap", Vector2(x, 0))
