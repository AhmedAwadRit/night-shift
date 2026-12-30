class_name UiRail
extends Container
## A strip of shelf edge with tickets standing in it. Whatever is put in it stands in a row with its feet behind the lip.

const LIP := 9.0
const HIDES := 4.0

## Between tickets.
var gap := 4.0
## Before the first and after the last.
var side := 6.0
## 0 from the left, 1 in the middle, 2 from the right.
var align := 0
var _bare := false

var _lip := Control.new()


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	_lip.mouse_filter = MOUSE_FILTER_IGNORE
	_lip.draw.connect(func() -> void: Ui.nine(_lip, "rail_lip", Rect2(Vector2.ZERO, _lip.size)))
	add_child(_lip, false, INTERNAL_MODE_BACK)


## Only stand the tickets up: somebody else draws the strip.
func bare_strip() -> void:
	_bare = true
	_lip.visible = false


func add(c: Control) -> Control:
	if c is UiTicket:
		c.foot = HIDES
	add_child(c)
	return c


func _get_minimum_size() -> Vector2:
	var w := side * 2.0 - gap
	var h := 0.0
	for c in get_children():
		if c is Control and c.visible:
			var m: Vector2 = c.get_combined_minimum_size()
			w += m.x + gap
			h = maxf(h, m.y)
	return Vector2(maxf(w, side * 2.0), 2.0 + h - HIDES + LIP)


func _notification(what: int) -> void:
	if what != NOTIFICATION_SORT_CHILDREN:
		return
	var all: Array[Control] = []
	var w := side * 2.0 - gap
	var share := 0.0
	for c in get_children():
		if c is Control and c.visible:
			all.append(c)
			w += c.get_combined_minimum_size().x + gap
			if c.size_flags_horizontal & SIZE_EXPAND:
				share += c.size_flags_stretch_ratio
	var spare := maxf(0.0, size.x - w)
	var x := side
	if share == 0.0 and align:
		x += floorf(spare / (2.0 if align == 1 else 1.0))
	var foot := size.y - LIP + HIDES
	for i in all.size():
		var c := all[i]
		var m := c.get_combined_minimum_size()
		if share and c.size_flags_horizontal & SIZE_EXPAND:
			m.x += floorf(spare * c.size_flags_stretch_ratio / share)
		fit_child_in_rect(c, Rect2(x, foot - m.y, m.x, m.y))
		x += m.x + gap
	_lip.position = Vector2(0, size.y - LIP)
	_lip.size = Vector2(size.x, LIP)


func _draw() -> void:
	if _bare:
		return
	Ui.nine(self, "rail_back", Rect2(0, size.y - LIP - 4, size.x, 5))
