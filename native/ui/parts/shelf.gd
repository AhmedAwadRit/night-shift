class_name UiShelf
extends Container
## Shelves with things standing on them, so many to a row, each row with its price rail. Everything on one row has
## tickets of the same height.

const BOARD := 4.0
const LIP := 3.0

var columns := 4
var gap := 2.0
var between := 5.0
var _rows: Array[Rect2] = []


func _init(n := 4) -> void:
	columns = n
	mouse_filter = MOUSE_FILTER_IGNORE
	size_flags_horizontal = SIZE_EXPAND_FILL


func add(g: Control) -> Control:
	add_child(g)
	return g


func _all() -> Array[Control]:
	var out: Array[Control] = []
	for c in get_children():
		if c is Control and c.visible:
			out.append(c)
	return out


func _cell(w: float) -> float:
	return floorf((w - gap * (columns - 1)) / columns)


## Give every row its ticket height and return how high each is.
func _measure(w: float) -> PackedFloat64Array:
	var out := PackedFloat64Array()
	var all := _all()
	var cell := _cell(w)
	for i in range(0, all.size(), columns):
		var t := 12.0
		var pic := 0.0
		for c in all.slice(i, i + columns):
			if c is UiGood:
				t = maxf(t, c.needs(cell))
				pic = maxf(pic, c.room.y)
		for c in all.slice(i, i + columns):
			if c is UiGood:
				# Whatever is too wide for its place is drawn smaller, not over the edge.
				var room := Vector2(minf(c.room.x, cell), pic)
				if c.high != t or c.room != room:
					c.high = t
					c.room = room
					c.update_minimum_size()
		out.append(pic + BOARD + t + LIP)
	return out


func _get_minimum_size() -> Vector2:
	var h := 0.0
	for r in _measure(size.x if size.x > 1.0 else 200.0):
		h += r + between
	return Vector2(columns * 30.0, maxf(0.0, h - between))


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		update_minimum_size()
	if what != NOTIFICATION_SORT_CHILDREN:
		return
	_rows.clear()
	var all := _all()
	var high := _measure(size.x)
	var cell := _cell(size.x)
	var y := 0.0
	for r in high.size():
		for k in columns:
			var i := r * columns + k
			if i >= all.size():
				break
			fit_child_in_rect(all[i], Rect2(k * (cell + gap), y, cell, high[r] - LIP))
		var pic := (all[r * columns] as UiGood).room.y if all[r * columns] is UiGood else 0.0
		_rows.append(Rect2(0, y + pic, size.x, high[r] - pic))
		y += high[r] + between
	queue_redraw()


func _draw() -> void:
	for r in _rows:
		Ui.nine(self, "shelf", Rect2(r.position, Vector2(r.size.x, BOARD)))
		draw_rect(Rect2(r.position.x, r.position.y + BOARD, r.size.x, r.size.y - BOARD), Color("#0a1918"))
		draw_rect(Rect2(r.position.x, r.end.y - LIP, r.size.x, LIP), Color("#1b5549"))
		draw_rect(Rect2(r.position.x, r.end.y - LIP, r.size.x, 1), Color("#4a9e88"))
