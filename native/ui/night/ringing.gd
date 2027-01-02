class_name UiRinging
extends Control
## The telephone is ringing. Over it stands a ticket with a telephone on it, for as long as it does, and with every ring
## it rattles and the sound goes out of it to both sides. For whoever plays without sound, and for whoever never noticed
## that there is a telephone. How often it has rung it doesn't say: counting is up to them.

## The bell in one ring, like the recording (phone_ring).
const BELL := 1.2
const WAVES := 3
## What the sound takes up on either side of the ticket.
const ROOM := 26.0

## Seconds since the last ring began.
var _t := 99.0
var _box := Rect2()
var _tip := Vector2.ZERO


func _init() -> void:
	visible = false
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)


func ring() -> void:
	_t = 0.0


func sounding() -> bool:
	return _t < BELL


## `tip` is the top of the telephone, in interface pixels.
func show_at(tip: Vector2, inside: Rect2, dt: float) -> void:
	_t += dt
	visible = true
	_tip = tip
	var s := Vector2(ceilf(Ui.face("strong").wide("Ring")) + 25.0, 19.0)
	var room := inside.grow_individual(-ROOM, 0, -ROOM, 0)
	_box = Rect2((tip - Vector2(s.x / 2.0, s.y + 8.0)).clamp(room.position, (room.end - s).max(room.position)).round(), s)
	queue_redraw()


## All of it, with the sound, for whoever has to keep clear.
func rect() -> Rect2:
	return _box.grow_individual(ROOM, 2, ROOM, 8)


## How many of the waves are out.
func waves() -> int:
	if not sounding():
		return 0
	return 1 + floori(_t * 9.0) % WAVES if Ui.motion else WAVES


func _draw() -> void:
	var on := sounding()
	var b := _box
	if on and Ui.motion:
		b.position += [Vector2(-1, 0), Vector2(0, -1), Vector2(1, 0), Vector2(0, 0)][floori(_t * 26.0) % 4]
	for edge: bool in [true, false]:
		for i in waves():
			_wave(b.get_center(), b.size.x / 2.0 + 5.0 + i * 7.0, 6.0 + i * 3.0, edge)
	# Where it points, unless that is somewhere else entirely.
	var x := clampf(_tip.x, b.position.x + 7.0, b.end.x - 7.0)
	for i in 6:
		draw_rect(Rect2(floorf(x) - 6.0 + i, b.end.y - 1.0 + i, 13.0 - i * 2.0, 1), Ui.INK)
	Ui.nine(self, "ticket", b, Ui.AMBER if on else Color.WHITE)
	for i in 5:
		draw_rect(Rect2(floorf(x) - 5.0 + i, b.end.y - 2.0 + i, 11.0 - i * 2.0, 1), Color("#f3ebd5") * (Ui.AMBER if on else Color.WHITE))
	Ui.piece(self, "small_phone", b.position + Vector2(6, 5), Ui.RED)
	var f := Ui.face("strong")
	Ui.text(self, "strong", b.position + Vector2(19, floorf((b.size.y - f.cap) / 2.0)), "Ring", Ui.TEXT if on else Ui.FAINT)


## One curve of it on each side, a step thicker where it is furthest out.
func _wave(mid: Vector2, out: float, tall: float, edge: bool) -> void:
	for y in range(int(-tall), int(tall) + 1):
		var k := absf(y) / tall
		var x := out - floorf(k * k * 4.0)
		for side: float in [-1.0, 1.0]:
			var p := (mid + Vector2(x * side - (1.0 if side < 0.0 else 0.0), y)).floor()
			if edge:
				draw_rect(Rect2(p - Vector2(1, 1), Vector2(4, 3)), Ui.INK)
			else:
				draw_rect(Rect2(p, Vector2(2, 1)), Ui.AMBER)
