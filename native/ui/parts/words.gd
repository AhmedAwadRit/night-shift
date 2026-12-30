class_name UiWords
extends Control
## Words on their own, wrapped to whatever width they are given.

@export_multiline var text := "":
	set(v):
		text = v
		_ink = null
		update_minimum_size()
		queue_redraw()
@export var role := "read"
@export var strong := ""
@export var align := 0
var color := Ui.LIGHT:
	set(v):
		color = v
		queue_redraw()
## Wrap here, or 0 for one line however long.
var wide := 0.0
## Room above and below.
var lead := 0.0
## Letters shown, or all of them.
var upto := -1:
	set(v):
		upto = v
		queue_redraw()

var _ink: UiInk
var _for := -1.0


func _init(s := "", r := "read", c := Ui.LIGHT, w := 0.0) -> void:
	text = s
	role = r
	color = c
	wide = w
	mouse_filter = MOUSE_FILTER_IGNORE


func ink() -> UiInk:
	var w := size.x if size.x > 1.0 and wide > 0.0 and size_flags_horizontal & SIZE_EXPAND else wide
	if not _ink or _for != w:
		_for = w
		_ink = UiInk.lay(text, role, w if w > 0.0 else 1e6, strong, align)
	return _ink


func _get_minimum_size() -> Vector2:
	if not text:
		return Vector2.ZERO
	var i := ink()
	return Vector2(1.0 if wide > 0.0 and size_flags_horizontal & SIZE_EXPAND else ceilf(i.size.x), ceilf(i.size.y) + 3.0 + lead * 2.0)


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED and wide > 0.0 and _for != size.x:
		_ink = null
		update_minimum_size()
		queue_redraw()


func _draw() -> void:
	if not text:
		return
	var i := ink()
	i.draw(self, Vector2(0.0 if align != 1 or wide > 0.0 else floorf((size.x - i.size.x) / 2.0), lead + 1.0), color, upto)
