class_name UiUnder
extends Control
## Something is right below the clerk. Round their feet the floor is taped off, yellow and black like any wet floor: out
## of this ring and it has missed. The tape runs out at the speed at which it comes, and the sign above says the rest.

const YELLOW := Color("#ffc928")
const PIECES := 24
## How far one has to get away, in tiles: see Lodger.
const WIDE := 0.85

var text := ""
var _ring: PackedVector2Array = []
var _left := 1.0
var _tip := Vector2.ZERO
var _sign := Rect2()
var _t := 0.0


func _init() -> void:
	visible = false
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)


## `see` turns a place in the shop into one on the screen, `left` is what is left of the time, 1 to 0.
func show_at(x: float, z: float, head: Vector3, left: float, see: Callable, inside: Rect2, dt: float) -> void:
	_t = _t + dt if visible else 0.0
	visible = true
	_left = left
	_ring.clear()
	for i in PIECES * 2:
		var a := TAU * i / (PIECES * 2.0) - PI / 2.0
		_ring.append(see.call(Vector3(x + cos(a) * WIDE, 0.02, z + sin(a) * WIDE)))
	_tip = see.call(head)
	var f := Ui.face("head")
	var s := Vector2(ceilf(f.wide(text)) + 44.0, f.cap + 19.0)
	_sign = Rect2((_tip - Vector2(s.x / 2.0, s.y + 9.0)).clamp(inside.position, (inside.end - s).max(inside.position)).round(), s)
	if Ui.motion:
		_sign.position.x += [0.0, 2.0, 0.0, -2.0][floori(_t * 24.0) % 4] if _t < 0.5 else 0.0
	queue_redraw()


func rect() -> Rect2:
	return _sign


func _draw() -> void:
	if _ring.size() < PIECES * 2:
		return
	for pass_: Array in [[7.0, Ui.INK], [3.0, YELLOW]]:
		for i in PIECES:
			# What has run out is gone, and the black under it stays as a thin line.
			var there := float(i) / PIECES < _left
			if there or pass_[1] == Ui.INK:
				_bar(_ring[i * 2], _ring[(i * 2 + 1) % _ring.size()], pass_[0] if there else 1.0, pass_[1])
	var r := _sign
	draw_rect(Rect2(r.position + Vector2(3, 3), r.size), Color(Ui.NIGHT, 0.5))
	draw_rect(r, Ui.INK)
	draw_rect(r.grow(-1.0), YELLOW)
	for side: float in [0.0, 1.0]:
		var x := r.position.x + 1.0 + side * (r.size.x - 17.0)
		for y in int(r.size.y) - 2:
			for k in 15:
				if (k + y) % 10 < 5:
					draw_rect(Rect2(x + k, r.position.y + 1.0 + y, 1, 1), Ui.INK)
	var f := Ui.face("head")
	Ui.text(self, "head", r.position + Vector2(0, floorf((r.size.y - f.cap) / 2.0)), text, Ui.INK, 1, r.size.x)
	for i in 7:
		draw_rect(Rect2(clampf(_tip.x, r.position.x + 10.0, r.end.x - 10.0) - 6.0 + i, r.end.y - 1.0 + i, 13.0 - i * 2.0, 1), Ui.INK if i > 5 else YELLOW)


## A thick line of whole pixels.
func _bar(a: Vector2, b: Vector2, thick: float, c: Color) -> void:
	var n := maxi(1, int(maxf(absf(b.x - a.x), absf(b.y - a.y))))
	for i in n + 1:
		var p := a.lerp(b, float(i) / n).round() - Vector2.ONE * floorf(thick / 2.0)
		draw_rect(Rect2(p, Vector2.ONE * thick), c)
