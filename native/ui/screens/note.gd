class_name UiNote
extends UiScreen
## A pink note from Odete, over a darker shop.
##
## In: text, and if you like ps, more (there is another one under it), first (the very first one: the shop is about to
## open), signed. Out: done. Back does the same.

const WIDE := 250.0
const LEAST := 170.0


func _init() -> void:
	super()
	veil = 0.55


func build() -> void:
	var p := Paper.new()
	p.text = data.text
	p.ps = data.get("ps", "")
	p.by = data.get("signed", "Odete, days")
	p.more = data.get("more", false)
	add_child(p)
	p.lay([WIDE, 290.0, 330.0][Ui.text_size], LEAST)
	p.position = Vector2(floorf((size.x - p.size.x) / 2.0), maxf(8.0, floorf((floor_y() - p.size.y) / 2.0)))
	if not _built:
		Ui.cue("ui_page")
		Ui.shove(p, Vector2(0, -10), 0.09, 2)
	var r := foot()
	var words := "Pick up the mop" if data.get("first", false) else "There’s another one" if data.get("more", false) else "Got it"
	var t: UiTicket = r.add(UiTicket.new(words, func() -> void: act("done")))
	t.key = "act"
	t.role = "strong"
	t.look = "go"
	t.named("go")


func back() -> void:
	act("done")


class Paper:
	extends Control
	var text := ""
	var ps := ""
	var by := ""
	var more := false
	## How many letters there are room for is up to whoever lays it out.
	var _a: UiInk
	var _b: UiInk

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	## No wider than its words, down to `least`. Without that it is as wide as it is told to be.
	func lay(wide: float, least := 0.0) -> void:
		if least:
			_a = UiInk.even(text, "hand", wide - 30.0)
			_b = UiInk.even(ps, "hand", wide - 30.0) if ps else null
			wide = maxf(least, ceilf(maxf(_a.size.x, _b.size.x if _b else 0.0)) + 30.0)
		else:
			_a = UiInk.lay(text, "hand", wide - 30.0)
			_b = UiInk.lay(ps, "hand", wide - 30.0) if ps else null
		size = Vector2(wide, 18.0 + _a.size.y + (12.0 + _b.size.y if _b else 0.0) + (Ui.face("signed").line + 12.0 if by else 12.0))
		custom_minimum_size = size
		queue_redraw()

	func _draw() -> void:
		if more:
			Ui.nine(self, "pink", Rect2(Vector2(5, 5), size), Color(0.8, 0.74, 0.78))
		Ui.nine(self, "pink", Rect2(Vector2.ZERO, size))
		_a.draw(self, Vector2(15, 17), Ui.PEN)
		if _b:
			_b.draw(self, Vector2(15, 17.0 + _a.size.y + 12.0), Color("#5b2e55"))
		if by:
			var f := Ui.face("signed")
			Ui.text(self, "signed", Vector2(0, size.y - f.cap - 13.0), by, Ui.PEN, 2, size.x - 18.0)
