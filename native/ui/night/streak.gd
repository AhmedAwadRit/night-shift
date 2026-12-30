class_name UiStreak
extends Control
## Right first time: one ticket, punched once for each, up to the seven that count.

const COUNT := 7

var _n := 0
var _gone := 0.0


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	visible = false


static func words(n: int) -> String:
	return "%d right first time" % n


static func extra(n: int) -> float:
	return minf(6.0, n - 1) * 0.5


func hold(n: int) -> void:
	n = n if n >= 2 else 0
	if n == _n:
		return
	var had := _n
	_n = n
	if not n:
		_gone = 0.12 if had else 0.0
		visible = Ui.motion and _gone > 0.0
		queue_redraw()
		return
	_gone = 0.0
	lay()
	visible = true
	if not had:
		Ui.shove(self, Vector2(0, 14), 0.1)


func lay() -> void:
	var f := Ui.face("tiny")
	size = Vector2(maxf(f.wide(words(maxi(_n, 2))) + f.wide("+" + Ui.euro(extra(maxi(_n, 2)))) + 22.0, COUNT * 9.0 + 14.0), f.cap + 24.0)
	queue_redraw()


func _process(dt: float) -> void:
	if _gone > 0.0:
		_gone -= dt
		queue_redraw()
		if _gone <= 0.0:
			visible = false


func _draw() -> void:
	# Torn across when it ends.
	var tear := 3.0 if _gone > 0.0 else 0.0
	Ui.nine(self, "ticket", Rect2(Vector2(-tear, tear), size))
	if not _n:
		draw_rect(Rect2(size.x * 0.4, 0, 3 + tear, size.y), Ui.NIGHT)
		return
	Ui.text(self, "tiny", Vector2(6, 5), words(_n), Ui.TEXT)
	Ui.text(self, "tiny", Vector2(0, 5), "+" + Ui.euro(extra(_n)), Ui.green(), 2, size.x - 6.0)
	var y := 5.0 + Ui.face("tiny").cap + 3.0
	var step := floorf((size.x - 12.0) / COUNT)
	for i in COUNT:
		var p := Vector2(6 + i * step + floorf((step - 5.0) / 2.0), y)
		Ui.piece(self, "punch", p, Ui.INK if i < _n else Color("#d8cdb0"))
