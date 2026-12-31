class_name UiPays
extends Control
## Money changing hands, where it happens: a small ticket goes up from the counter with what was paid, and the tip under it.

const LASTS := 1.25
## How far it goes up, and how far up it hangs if nothing is to move.
const RISES := 24.0
const STILL := 14.0

var project: Callable
var _all: Array[Dictionary] = []


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)


## `hang` is how much of its width lies left of the place: a sale hangs all the way, because thanks go up on the right.
func pay(at: Vector3, amount: float, extra := "", hang := 0.5) -> void:
	_all.append({"at": at, "text": Ui.euro(amount), "extra": extra, "cost": amount < 0.0, "t": 0.0, "hang": hang})


func forget() -> void:
	_all.clear()
	queue_redraw()


## Where each of them is and will be, for whoever has to keep clear.
func rects() -> Array[Rect2]:
	var out: Array[Rect2] = []
	for p in _all:
		out.append(_box(p, 0.0).merge(_box(p, RISES)) if Ui.motion else _box(p, STILL))
	return out


func _process(dt: float) -> void:
	if not _all:
		return
	for i in range(_all.size() - 1, -1, -1):
		_all[i].t += dt
		if _all[i].t >= LASTS:
			_all.remove_at(i)
	queue_redraw()


func _box(p: Dictionary, up: float) -> Rect2:
	var f := Ui.face("strong")
	var w: float = maxf(f.wide(p.text), Ui.face("tiny").wide(p.extra)) + 11.0
	var h: float = f.cap + 9.0 + (Ui.face("tiny").line if p.extra else 0.0)
	var at: Vector2 = project.call(p.at)
	var b := Rect2((at - Vector2(w * p.hang, up + h)).round(), Vector2(ceilf(w), h))
	b.position = b.position.clamp(Vector2(3, 3), (size - b.size - Vector2(3, 3)).max(Vector2(3, 3)))
	return b


func _draw() -> void:
	var f := Ui.face("strong")
	for p in _all:
		var k: float = p.t / LASTS
		var b := _box(p, floorf((1.0 - pow(1.0 - minf(1.0, k * 1.6), 3.0)) * RISES / 2.0) * 2.0 if Ui.motion else STILL)
		Ui.nine(self, "ticket" if p.cost else "ticket_mint", b)
		Ui.text(self, "strong", b.position + Vector2(0, 4), p.text, Ui.RED if p.cost else Ui.TEXT, 1, b.size.x)
		if p.extra:
			Ui.text(self, "tiny", b.position + Vector2(0, 6 + f.cap), p.extra, Color("#1b5549"), 1, b.size.x)
