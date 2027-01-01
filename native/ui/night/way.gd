class_name UiWay
extends Control
## An arrow cut from the same pink paper as Odete's notes, over whatever she is talking about.

## Row by row from the top: where it starts and how wide it is, for one that points down.
const SHAPE := [[4, 5], [4, 5], [4, 5], [4, 5], [4, 5], [0, 13], [1, 11], [2, 9], [3, 7], [4, 5], [5, 3], [6, 1]]
const PINK := Color("#f4a3b8")
const DARK := Color("#c9668a")

## Where it comes from: 0 above, 1 the right, 2 below.
var _side := 0
var _t := 0.0


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	visible = false
	size = Vector2(15, 15)


## `tip` is where it points, in interface pixels.
func show_at(tip: Vector2, side: int, inside: Rect2, dt: float) -> void:
	_t = _t + dt if visible else 0.0
	visible = true
	if side != _side:
		_side = side
		queue_redraw()
	var away := 3.0 + (roundf(absf(sin(_t * 3.4)) * 4.0) if Ui.motion else 0.0)
	var p: Vector2 = tip + [Vector2(-7.0, -14.0 - away), Vector2(away, -7.0), Vector2(-7.0, away)][side]
	position = p.clamp(inside.position, inside.end - size).round()


func _draw() -> void:
	for edge: bool in [true, false]:
		for i in SHAPE.size():
			var a: int = SHAPE[i][0]
			var w: int = SHAPE[i][1]
			if edge:
				_bit(a - 1, i - 1, w + 2, 3, Vector2.ZERO, Ui.PEN)
			else:
				_bit(a, i, w, 1, Vector2.ZERO, PINK if i < 9 else DARK)
	_bit(SHAPE[0][0], 0, 1, 5, Vector2.ZERO, PINK.lightened(0.35))


## A piece of it, `along` counted from its flat end.
func _bit(across: int, along: int, w: int, h: int, by: Vector2, c: Color) -> void:
	if _side == 2:
		draw_rect(Rect2(Vector2(across + 1, 12 - along - h + 1) + by, Vector2(w, h)), c)
	elif _side == 1:
		draw_rect(Rect2(Vector2(12 - along - h + 1, across + 1) + by, Vector2(h, w)), c)
	else:
		draw_rect(Rect2(Vector2(across + 1, along + 1) + by, Vector2(w, h)), c)
