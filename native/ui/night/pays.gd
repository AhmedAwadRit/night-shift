class_name UiPays
extends Control
## Money changing hands, where it happens: a small ticket goes up from the counter with what was paid, and the tip under it.
## A word about a place goes up the same way: what an inspector thinks of a corner, a telephone that rings.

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
func pay(at: Vector3, amount: float, extra := "", hang := 0.5, name_ := "") -> void:
	_all.append({"name": name_, "sum": amount, "at": at, "text": Ui.euro(amount), "extra": extra, "look": "ticket" if amount < 0.0 else "ticket_mint",
			"ink": Ui.RED if amount < 0.0 else Ui.TEXT, "role": "strong", "sign": "", "t": 0.0, "hang": hang})


## More on a ticket that is up already, by its name.
func more(name_: String, amount: float) -> void:
	for p in _all:
		if p.get("name", "") == name_:
			p.sum += amount
			p.text = Ui.euro(p.sum)
			p.t = minf(p.t, 0.3)


## `good`: 1 is fine, -1 is not, 0 only says so.
func note(at: Vector3, text: String, good := 0) -> void:
	_all.append({"at": at, "text": text, "extra": "", "look": "ticket_mint" if good > 0 else "ticket", "ink": Ui.RED if good < 0 else Ui.TEXT,
			"role": "label", "sign": ["cross", "", "tick"][good + 1], "t": 0.0, "hang": 0.5})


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
	var f := Ui.face(p.role)
	var w: float = maxf(f.wide(p.text) + (14.0 if p.sign else 0.0), Ui.face("tiny").wide(p.extra)) + 11.0
	var h: float = f.cap + 9.0 + (Ui.face("tiny").line if p.extra else 0.0)
	var at: Vector2 = project.call(p.at)
	var b := Rect2((at - Vector2(w * p.hang, up + h)).round(), Vector2(ceilf(w), h))
	b.position = b.position.clamp(Vector2(3, 3), (size - b.size - Vector2(3, 3)).max(Vector2(3, 3)))
	return b


func _draw() -> void:
	for p in _all:
		var f := Ui.face(p.role)
		var k: float = p.t / LASTS
		var b := _box(p, floorf((1.0 - pow(1.0 - minf(1.0, k * 1.6), 3.0)) * RISES / 2.0) * 2.0 if Ui.motion else STILL)
		Ui.nine(self, p.look, b)
		if p.sign:
			Ui.piece(self, p.sign, b.position + Vector2(5, floorf((b.size.y - Ui.size_of(p.sign).y) / 2.0)), p.ink)
			Ui.text(self, p.role, b.position + Vector2(19, floorf((b.size.y - f.cap) / 2.0)), p.text, p.ink)
			continue
		Ui.text(self, p.role, b.position + Vector2(0, 4), p.text, p.ink, 1, b.size.x)
		if p.extra:
			Ui.text(self, "tiny", b.position + Vector2(0, 6 + f.cap), p.extra, Color("#1b5549"), 1, b.size.x)
