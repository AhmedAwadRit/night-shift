class_name UiBay
extends Container
## One bay of shop shelving: a back panel between two slotted posts. Its one child fills the space between them.

const POST := 10.0

var pad := Vector4(5, 6, 5, 6)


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
