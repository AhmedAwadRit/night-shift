class_name UiAsk
extends UiScreen
## Are you sure? A strip of till roll with the question on it, and a ticket for each answer.
##
## In: text, yes, no, and red for something that cannot be undone. With "no" empty it is a notice, with one ticket, and
## going back is the same as taking it. Out: yes or no.

func _init() -> void:
	super()
	veil = 0.6


func build() -> void:
	var w := UiWords.new("", "read", Ui.TEXT)
	w.align = 1
	var ink := UiInk.even(data.text, "read", 236.0 + 30.0 * Ui.text_size, "", 0)
	var box := Control.new()
	box.mouse_filter = MOUSE_FILTER_IGNORE
	box.size = ink.size.ceil() + Vector2(36, 34)
	box.draw.connect(func() -> void:
		Ui.paper(box, Rect2(Vector2.ZERO, box.size), true, true)
		ink.draw(box, Vector2(18, 17), Ui.TEXT))
	add_child(box)
	box.position = ((Vector2(size.x, floor_y()) - box.size) / 2.0).floor()
	if not _built:
		Ui.cue("print_line")
		Ui.shove(box, Vector2(0, 12), 0.09, 3)
	var r := foot()
	var no: UiTicket = null
	if not _notice():
		no = r.add(UiTicket.new(data.get("no", "Never mind"), func() -> void: act("no")))
		no.key = "back"
		no.role = "strong"
		no.named("no")
	var yes: UiTicket = r.add(UiTicket.new(data.yes, func() -> void: act("yes")))
	yes.role = "strong"
	yes.look = "red" if data.get("red", false) else "go"
	yes.named("yes")
	if no:
		yes.focus_neighbor_left = yes.get_path_to(no)


func _notice() -> bool:
	return data.get("no", "Never mind") == ""


## Whatever cannot be undone does not get your hand first.
func first() -> Control:
	return UiScreen._named(self, "no" if data.get("red", false) and not _notice() else "yes")


func back() -> void:
	act("yes" if _notice() else "no")
