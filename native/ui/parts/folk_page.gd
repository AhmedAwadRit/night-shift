class_name UiFolkPage
extends Control
## One of the people who come back, as the clerk has them written down: what they look like, what the floor said if it was
## clean enough, what happened, and what is still open. Nothing in here that the player has not been told or shown.

## For reading what Taps says, once Odete's card has come.
const LETTERS := "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

var who := ""
var save: Save
var _inks: Array = []
var _marks: Array[Dictionary] = []


func _init(id := "", s: Save = null) -> void:
	who = id
	save = s
	mouse_filter = MOUSE_FILTER_IGNORE


func _say(t: String, role: String, y: float, x: float, w: float, c := Ui.TEXT) -> float:
	var i := UiInk.lay(t, role, w)
	_inks.append([i, Vector2(x, y), c])
	return y + i.size.y


func lay(wide: float, least: float) -> void:
	var b: Dictionary = Folk.book().FOLK[who]
	var m := Folk.of(save, who)
	var seen: bool = m.get("seen", false)
	var w := wide - 24.0
	var y := _say(b.name, "head", 11.0, 12, w) + 10.0
	_marks.append({"figure": Vector2(12, y), "seen": seen})
	var q := _say(b.what + "." if seen else "The floor wasn’t clean enough to tell.", "small", y + 1.0, 66, w - 54.0, Ui.TEXT if seen else Ui.SOFT) + 9.0
	q = _say(["Came once", "Came twice"][m.visits - 1] if m.visits < 3 else "Came %d times" % m.visits, "label", q, 66, w - 54.0) + 3.0
	q = _say("Last on night %d" % m.last, "small", q, 66, w - 54.0, Ui.SOFT) + 9.0
	var still := Folk.open_with(save, who)
	if still:
		_marks.append({"box": Vector2(66, q)})
		q = _say(still, "small", q, 79, w - 67.0)
	elif m.done:
		q = _say("Nothing more wanted.", "small", q, 66, w - 54.0, Ui.SOFT)
	y = maxf(y + UiFigure.H * 2.0 + 1.0, q) + 10.0
	for n in Folk.noted(save, who):
		y = _say(n, "small", y, 12, w) + 7.0
	if who == "headland" and Folk.letter_came(save, "card"):
		y += 3.0
		_marks.append({"rule": y, "w": w})
		y += 7.0
		var high := Ui.face("small").cap + 5.0
		for i in LETTERS.length():
			var at := Vector2(12.0 + (i % 3) * floorf(w / 3.0), y + (i / 3) * high)
			_say(LETTERS[i], "label", at.y, at.x, 12.0)
			_marks.append({"code": Morse.CODE[LETTERS[i]], "at": at + Vector2(14, floorf(Ui.face("label").cap / 2.0) + 1.0)})
		y += ceilf(LETTERS.length() / 3.0) * high
	custom_minimum_size = Vector2(wide, maxf(y + 8.0, least))
	size = custom_minimum_size
	queue_redraw()


func _draw() -> void:
	Ui.paper(self, Rect2(Vector2.ZERO, size), true, true)
	for k in _marks:
		if k.has("figure"):
			UiFigure.paint(self, k.figure, who, true, k.seen)
		elif k.has("box"):
			draw_rect(Rect2(k.box + Vector2(0.5, 0.5), Vector2(7, 7)), Ui.INK, false, 1.0)
		elif k.has("rule"):
			draw_rect(Rect2(12, k.rule, k.w, 1), Color("#d8cdb0"))
		else:
			# Drawn, not written: a dot and a dash have to be told apart at a glance.
			var x := 0.0
			for c: String in k.code:
				var long := 2.0 if c == "." else 6.0
				draw_rect(Rect2(k.at + Vector2(x, 0), Vector2(long, 2)), Ui.INK)
				x += long + 2.0
	for i: Array in _inks:
		(i[0] as UiInk).draw(self, i[1], i[2])


## Their strip on the rail: a face, and a knot in it for everything that is still open.
class Strip:
	extends BaseButton
	var who := ""
	var save: Save

	func _init() -> void:
		focus_mode = FOCUS_ALL
		Ui.press(self)

	func _ready() -> void:
		mouse_entered.connect(func() -> void:
			if not has_focus():
				grab_focus()
				Ui.cue("ui_move"))
		focus_entered.connect(queue_redraw)
		focus_exited.connect(queue_redraw)

	func push() -> void:
		pressed.emit()

	func _draw() -> void:
		var mine := has_focus()
		var y := 5.0 if mine else 0.0
		Ui.paper(self, Rect2(0, y, size.x, size.y - y), false, true)
		if mine:
			for q: Rect2 in [Rect2(-1, y, 2, size.y - y - 3.0), Rect2(size.x - 1.0, y, 2, size.y - y - 3.0), Rect2(-1, size.y - 4.0, size.x + 2.0, 2)]:
				draw_rect(q, Ui.ORANGE)
		Ui.stand(self, UiPhotos.or_piece("coat_" + who, "nobody"), Rect2(floorf((size.x - 44.0) / 2.0), y + 7.0, 44, 60))
		draw_rect(Rect2(6, y + 71.0, size.x - 12.0, 1), Color("#d8cdb0"))
		Ui.text(self, "label", Vector2(0, y + 77.0), Folk.book().FOLK[who].name, Ui.INK, 1, size.x)
		if Folk.open_with(save, who):
			draw_rect(Rect2(floorf(size.x / 2.0) - 3.5, y + 93.5, 7, 7), Ui.INK, false, 1.0)
