class_name UiRecipe
extends Control
## How one thing is made, on a card, once it has been made.

const ALL := {
	"coffee": ["Coffee", "item_coffee", ["Cup. Small or large.", "Coffee, past the first line. Over the brim it runs.", "Milk takes the other half, if they want it.", "Sugar, one at a time.", "Lid."]],
	"tea": ["Tea", "item_coffee", ["Cup. Small or large.", "Bag first, then hot water on it.", "Let it stand.", "Milk last. Always last.", "Lid."]],
	"hotdog": ["Hot dog", "item_hotdog", ["Bun.", "A golden one, unless they say dark. They go on turning.", "Sauce from end to end, once.", "Onions, if they said so.", "Paper."]],
	"sandwich": ["Sandwich", "item_sandwich", ["White bread or brown.", "What they asked for, one on top of the other.", "A second slice.", "Crusts off, if they said so.", "Paper."]],
}

var id := ""
var _inks: Array = []


static func known(s: Save) -> Array[String]:
	var out: Array[String] = []
	if s.taught.has("made-coffee"):
		out.append("coffee")
	if Folk.letter_came(s, "tea"):
		out.append("tea")
	if s.taught.has("made-hotdog"):
		out.append("hotdog")
	if s.taught.has("made-sandwich"):
		out.append("sandwich")
	return out


func _init(what := "") -> void:
	id = what
	focus_mode = FOCUS_ALL
	mouse_filter = MOUSE_FILTER_PASS


func lay(wide: float) -> void:
	var r: Array = ALL[id]
	var y := 42.0
	var h := UiInk.lay(r[0], "head", wide - 52.0)
	_inks.append([h, Vector2(40, 15)])
	for line: String in r[2]:
		var i := UiInk.lay(line, "small", wide - 32.0)
		_inks.append([i, Vector2(22, y)])
		y += i.size.y + 7.0
	custom_minimum_size = Vector2(wide, y + 8.0)
	size = custom_minimum_size


func _draw() -> void:
	Ui.paper(self, Rect2(Vector2.ZERO, size), true, true)
	Ui.piece(self, ALL[id][1], Vector2(10, 9))
	for k in _inks.size():
		(_inks[k][0] as UiInk).draw(self, _inks[k][1], Ui.TEXT)
		if k:
			draw_rect(Rect2(12, _inks[k][1].y + 3.0, 4, 2), Ui.ORANGE)
