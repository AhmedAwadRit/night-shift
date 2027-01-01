class_name UiSlip
extends Control
## What somebody says, as a passenger's bus ticket: on the stub what kind of thing they are after, beside it their words.
## Somebody who has not been asked yet only shows a stub with three dots on it.

const SIGNS := {"hint": "…", "thanks": "tick", "upset": "!", "note": "…", "ready": "…", "chat": "…", "pay": "€"}
const SPEED := 75.0

var id := 0
var tone := ""
var text := ""
var need := ""
## What somebody who is paying has put on the counter, each coin and note, biggest first: 5, 1, 0.5.
var pieces: Array = []
## What they want to take along besides, and have said so: what is still missing of it. And whether what they came in for is
## still missing too. That is never shown, only that there is something.
var also: Array[String] = []
var main := false
## 0 to 1 while somebody who missed their bus is still willing to wait, or -1.
var patience := -1.0
var icons := true
var printed := 0.0
var shake := 0.0
## Offset from the speaker's head, and where that is going.
var off := Vector2.INF
var goal := Vector2.INF
var head := Vector2.ZERO
## Whoever says it, {guest, head, body}, as of this frame.
var who := {}
var look_again := 0.0
var _ink: UiInk
var _stub := 22.0


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE


func say(t: String, tone_: String, need_: String, icons_: bool) -> void:
	text = t
	tone = tone_
	need = need_
	icons = icons_
	printed = 0.0 if Ui.motion else 1e6
	shake = 0.36 if tone == "upset" and Ui.motion else 0.0
	lay()


func lay() -> void:
	if tone == "ready":
		size = Vector2(_stub, 20.0)
		queue_redraw()
		return
	if pieces:
		var w := -3.0
		for p: float in pieces:
			w += Ui.size_of(coin(p)).x + 3.0
		size = Vector2(_stub + w + 15.0, 26.0)
		queue_redraw()
		return
	_ink = UiInk.even(text, "read", [146.0, 176.0, 212.0][Ui.text_size])
	var h := _ink.size.y + 15.0 + (5.0 if patience >= 0.0 else 0.0) + (ROW if also else 0.0)
	size = Vector2(_stub + maxf(ceilf(_ink.size.x), _along()) + 15.0, maxf(24.0, h))
	queue_redraw()


## How high and how wide the pictures of what they take along are.
const ROW := 24.0


func _along() -> float:
	return also.size() * 24.0 + (21.0 if main else 0.0) if also else 0.0


## The small picture of a coin or a note.
static func coin(p: float) -> String:
	return "small_" + ("coin_50" if p < 1.0 else "coin_%d" % p if p < 5.0 else "note_%d" % p)


func _process(dt: float) -> void:
	if printed < maxi(text.length(), pieces.size() * 6) + 4:
		printed += dt * SPEED
		queue_redraw()
	if shake > 0.0:
		shake = maxf(0.0, shake - dt)
		queue_redraw()


## How far it trembles sideways, in whole pixels.
func tremble() -> float:
	return [0.0, 2.0, 0.0, -2.0][floori(shake * 30.0) % 4] if shake > 0.0 else 0.0


func _draw() -> void:
	var o := Vector2(tremble(), 0)
	var open := printed > 3.0
	Ui.nine(self, "stub_" + ({"ready": "note", "chat": "note", "pay": "ask"}.get(tone, tone) as String), Rect2(o, Vector2(_stub, size.y)), Color(0.72, 0.84, 1.9) if tone == "thanks" and Ui.colours else Color.WHITE)
	var ink := Ui.INK
	var what: String = SIGNS.get(tone, "")
	if tone == "ask":
		what = "need_" + need if icons else "…"
	if Ui.At.AT.has(what):
		var s := Ui.size_of(what)
		Ui.piece(self, what, o + Vector2(ceilf((_stub - s.x) / 2.0), floorf((size.y - s.y) / 2.0)), ink)
	else:
		Ui.text(self, "strong", o + Vector2(0, floorf((size.y - 11.0) / 2.0)), what, ink, 1, _stub + 1)
	if not open or tone == "ready":
		return
	var b := Rect2(o + Vector2(_stub, 0), size - Vector2(_stub, 0))
	Ui.nine(self, "slip", b)
	if pieces:
		# One after the other, as they are put down.
		var x := b.position.x + 7.0
		for i in mini(pieces.size(), int((printed - 3.0) / 6.0) + 1):
			var s := Ui.size_of(coin(pieces[i]))
			Ui.piece(self, coin(pieces[i]), Vector2(x, b.position.y + floorf((size.y - s.y) / 2.0)))
			x += s.x + 3.0
		return
	var words := size.y - (5.0 if patience >= 0.0 else 0.0) - (ROW if also else 0.0)
	_ink.draw(self, b.position + Vector2(7, floorf((words - _ink.size.y) / 2.0)), Ui.TEXT if tone != "note" else Ui.SOFT, int(printed - 3.0))
	if also and printed - 3.0 > text.length() * 0.6:
		var x := b.position.x + 7.0
		var y := b.position.y + words - 3.0
		Ui.dashes(self, Vector2(x, y - 1.0), b.size.x - 14.0)
		if main:
			# One more, and which is for whoever serves them to work out.
			var q := Rect2(x, y + 4.0, 17, 17)
			for i in 9:
				for c: Color in [Ui.SOFT]:
					if i % 2 == 0:
						draw_rect(Rect2(q.position.x + i * 2.0 - 0.0, q.position.y, 2, 1), c)
						draw_rect(Rect2(q.position.x + i * 2.0 - 0.0, q.end.y - 1.0, 2, 1), c)
						draw_rect(Rect2(q.position.x, q.position.y + i * 2.0, 1, 2), c)
						draw_rect(Rect2(q.end.x, q.position.y + i * 2.0, 1, 2), c)
			Ui.text(self, "strong", q.position + Vector2(1, floorf((17.0 - Ui.face("strong").cap) / 2.0)), "?", Ui.SOFT, 1, 17.0)
			x += 21.0
		for id_ in also:
			Ui.piece(self, "item_" + id_, Vector2(x, y + 1.0))
			x += 24.0
	if patience >= 0.0:
		var w := b.size.x - 12.0
		draw_rect(Rect2(b.position.x + 6, b.end.y - 8, w, 4), Ui.INK)
		var c := Color("#e88a80") if patience < 0.33 else Ui.AMBER if patience < 0.66 else Color("#86c25b") if not Ui.colours else Color("#7fb8ee")
		draw_rect(Rect2(b.position.x + 7, b.end.y - 7, floorf((w - 2.0) * patience), 2), c)


## Where the line back to whoever said it begins, on the nearest edge of a ticket lying at `r`.
static func edge_of(r: Rect2, to: Vector2) -> Vector2:
	var from := Vector2(clampf(to.x, r.position.x + 6.0, r.end.x - 6.0), clampf(to.y, r.position.y + 4.0, r.end.y - 4.0))
	if absf(to.y - from.y) > absf(to.x - from.x):
		from.y = r.position.y if to.y < from.y else r.end.y - 1.0
	else:
		from.x = r.position.x if to.x < from.x else r.end.x - 1.0
	return from.round()


## The line itself, on something that lies under all the tickets.
func thread(on: CanvasItem) -> void:
	var from := edge_of(Rect2(position + Vector2(tremble(), 0), size), head)
	var to := head.round()
	var n := int(maxf(absf(to.x - from.x), absf(to.y - from.y)))
	if n < 3:
		return
	for w: Array in [[3.0, Ui.INK], [1.0, Color("#f8f4e8")]]:
		for i in n - 1:
			var p := from.lerp(to, float(i) / n).round()
			on.draw_rect(Rect2(p - Vector2.ONE * floorf(w[0] / 2.0), Vector2.ONE * w[0]), w[1])
