class_name UiShutter
extends Control
## The shop's own shutter, between a night and the day after it. It comes down slat by slat over everything, waits
## while whatever is behind it changes, and goes up again.
##
##   await shutter.down("Night 5")
##   ...load...
##   await shutter.up()

signal stopped(is_down: bool)

const SLAT := 12.0
const DOWN := 0.55
## A chain takes longer than a fall, and this one is worth hearing.
const UP := 0.95

## Slats out of the box.
var _n := 0
var _to := 0
var _t := 0.0
## Which journey this is.
var _run := 0
var _word := ""


func _init() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	process_mode = PROCESS_MODE_ALWAYS
	visible = false


func _all() -> int:
	return ceili(size.y / SLAT) + 1


## `word` is painted on it, for as long as it is down.
func down(word := "") -> void:
	_word = word
	visible = true
	mouse_filter = MOUSE_FILTER_STOP
	Ui.cue("shutter_down")
	await _go(_all())


func up() -> void:
	Ui.cue("shutter_up")
	# Somebody quick can have it come down again before it was all the way up.
	if await _go(0):
		visible = false
		mouse_filter = MOUSE_FILTER_IGNORE


func is_down() -> bool:
	return visible and _n >= _all()


## True once it is there, false if it was sent the other way in the meantime.
func _go(to: int) -> bool:
	_run += 1
	var mine := _run
	_to = to
	_t = 0.0
	if not Ui.motion or not is_inside_tree() or _n == to:
		_n = to
		queue_redraw()
		if is_inside_tree():
			await get_tree().process_frame
		if mine == _run:
			stopped.emit(to > 0)
		return mine == _run
	await stopped
	return mine == _run


func _process(dt: float) -> void:
	if _n == _to or not visible:
		return
	_t += dt
	var each := (DOWN if _to else UP) / _all()
	while _t >= each and _n != _to:
		_t -= each
		_n += signi(_to - _n)
	queue_redraw()
	if _n == _to:
		stopped.emit(_to > 0)


func _draw() -> void:
	if not _n:
		return
	var foot := _n * SLAT
	var y := foot - SLAT
	while y > -SLAT:
		Ui.tile(self, "slat", Rect2(0, y, size.x, SLAT))
		y -= SLAT
	Ui.tile(self, "slat_foot", Rect2(0, foot, size.x, 14))
	Ui.piece(self, "slat_grip", Vector2(floorf(size.x / 2.0) - 12.0, foot + 3.0))
	if _word:
		var at := Vector2(0, foot - _all() * SLAT + floorf(size.y / 2.0) - 12.0)
		var w := Ui.face("head").wide(_word) + 28.0
		Ui.nine(self, "ticket", Rect2(floorf((size.x - w) / 2.0), at.y, w, 30))
		Ui.text(self, "head", at + Vector2(0, 8), _word, Ui.TEXT, 1, size.x)
