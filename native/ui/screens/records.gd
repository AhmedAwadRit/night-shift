class_name UiRecords
extends UiScreen
## One time card, one stamped line for every night worked.
##
## In: save (its history, name and night). Out: back.

const WIDE := 330.0

var _scroll: ScrollContainer


func _init() -> void:
	super()
	veil = 0.72


func build() -> void:
	var save: Save = data.save
	var card := Control.new()
	card.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(card)
	card.size = Vector2(WIDE, floor_y() - 14.0)
	card.position = Vector2(floorf((size.x - WIDE) / 2.0), 10)
	var ink := Color("#3a2f1c")
	var soft := Color("#6a583a")
	var line := 36.0 + Ui.face("label").line
	card.draw.connect(func() -> void:
		Ui.nine(card, "card", Rect2(Vector2.ZERO, card.size))
		Ui.text(card, "head", Vector2(14, 12), "Shift records", ink)
		if save.name:
			Ui.text(card, "strong", Vector2(0, 14), save.name, ink, 2, WIDE - 14.0)
		else:
			card.draw_rect(Rect2(WIDE - 104.0, 25, 90, 1), soft)
		for i in 4:
			Ui.text(card, "label", Vector2(COLUMNS[i], 36), ["Night", "Served", "Taken", "Bonuses"][i], soft)
		card.draw_rect(Rect2(14, line, WIDE - 28.0, 1), soft))
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.follow_focus = true
	card.add_child(_scroll)
	_scroll.position = Vector2(8, line + 3.0)
	_scroll.size = card.size - Vector2(16, line + 11.0)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 0)
	list.size_flags_horizontal = SIZE_EXPAND_FILL
	_scroll.add_child(list)
	var all := save.history.duplicate()
	all.reverse()
	for h: Dictionary in all:
		var row := Row.new()
		row.of = h
		list.add_child(row)
	# Room for the nights to come.
	if all:
		for i in floori(_scroll.size.y / (Ui.face("label").line + 4.0)) - all.size():
			list.add_child(Row.new())
	else:
		var w := UiWords.new("Nothing stamped yet.", "read", ink)
		w.lead = 10.0
		list.add_child(w)
	var r := foot()
	var t: UiTicket = r.add(UiTicket.new("Back", back))
	t.key = "back"
	t.role = "strong"


const COLUMNS := [14.0, 76.0, 156.0, 244.0]


## Up and down move the card, not the hand: there is only one ticket.
func press(a: String) -> bool:
	if a == "up" or a == "down":
		_scroll.scroll_vertical += -40 if a == "up" else 40
		return true
	return super(a)


class Row:
	extends Control
	var of: Dictionary

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		custom_minimum_size = Vector2(300, Ui.face("label").line + 4.0)

	func _draw() -> void:
		var ink := Color("#2c3f8f")
		var y := 3.0
		draw_rect(Rect2(6, size.y - 1.0, size.x - 12.0, 1), Color("#cfb87e"))
		if not of:
			return
		Ui.text(self, "label", Vector2(COLUMNS[0] - 8.0, y), str(of.night), ink)
		Ui.text(self, "label", Vector2(COLUMNS[1] - 8.0, y), "%d of %d" % [of.served, of.total], ink)
		Ui.text(self, "label", Vector2(COLUMNS[2] - 8.0, y), Ui.euro2(of.takings), ink)
		for i in 3:
			var at := Vector2(COLUMNS[3] - 8.0 + i * 13.0, y)
			draw_rect(Rect2(at, Vector2(10, 10)), Color("#6a583a"))
			draw_rect(Rect2(at + Vector2.ONE, Vector2(8, 8)), ink if i < of.goals else Color("#f0dfb4"))
