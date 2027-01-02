class_name UiStart
extends UiScreen
## Before the very first night: who is going to stand there. A man or a woman, a haircut and two colours, and no more than
## that; the rest hangs in the wardrobe by day. The clerk stands beside it and is whoever has just been chosen.
##
## In: save. Out: wear {part, id}, dye {part, colour}, spin {by}, done. Back does the same as done: there is always somebody.

var _bay: UiBay
## Held with the mouse or a finger: what is dragged is the clerk, round and round.
var _from := INF


func _init() -> void:
	super()
	veil = 0.0


func build() -> void:
	var s: Save = data.save
	var w: float = [268.0, 276.0, 316.0][Ui.text_size]
	var head := UiWords.new("Who’s on tonight?", "head", Ui.LIGHT)
	_bay = UiBay.new()
	add_child(_bay)
	_bay.pad = Vector4(10, 10, 8, 8)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 7)
	_bay.add_child(col)
	col.add_child(head)
	var who := UiRail.new()
	who.side = 2.0
	who.gap = 3.0
	col.add_child(who)
	for id: String in Wardrobe.parts().body.of:
		var t: UiTicket = who.add(UiTicket.new(Wardrobe.parts().body.of[id].name, func() -> void: act("wear", {"part": "body", "id": id})))
		t.least = floorf((w - UiBay.POST * 2.0 - 18.0 - 7.0) / 2.0)
		t.toggle_mode = true
		t.button_pressed = Wardrobe.worn(s, "body") == id
		t.stays = true
		t.role = "strong"
		t.align = 1
		t.named("b." + id)
	var cuts: Array = []
	for id: String in Wardrobe.parts().hair.of:
		cuts.append([id, Wardrobe.parts().hair.of[id].name])
	var hair := UiChoice.new("Hair", Wardrobe.worn(s, "hair"), cuts)
	hair.round_ = true
	hair.changed.connect(func(id: String) -> void: act("wear", {"part": "hair", "id": id}))
	col.add_child(hair.named("hair"))
	_dots(col, "hair", "Hair", s)
	var skin := MarginContainer.new()
	skin.mouse_filter = MOUSE_FILTER_IGNORE
	skin.add_theme_constant_override("margin_left", 8)
	skin.add_child(UiWords.new("Skin", "read", Ui.LIGHT))
	col.add_child(skin)
	_dots(col, "skin", "Skin", s)
	var more := UiWords.new("The visor comes with the job. You can change all of this by day.", "small", Ui.MINT, w - 24.0)
	col.add_child(more)
	_bay.size = Vector2(w, _bay.get_combined_minimum_size().y)
	if size.x > size.y:
		_bay.position = Vector2(floorf(size.x - w - maxf(10.0, (size.x - w) * 0.09)), floorf(maxf(6.0, (floor_y() - _bay.size.y) / 2.0)))
	else:
		_bay.position = Vector2(floorf((size.x - w) / 2.0), floorf(floor_y() - _bay.size.y - 6.0))
	var r := foot()
	var round_: UiTicket = r.add(UiTicket.new("Turn round", func() -> void: act("spin", {"by": PI / 4.0})))
	round_.key = "turn"
	round_.named("spin")
	var t: UiTicket = r.add(UiTicket.new("That’s me", func() -> void: act("done")))
	t.key = "open"
	t.role = "strong"
	t.look = "go"
	t.named("go")
	if not _built:
		Ui.cue("ui_page")


func _dots(col: VBoxContainer, part: String, what: String, s: Save) -> void:
	var r := UiRail.new()
	r.gap = 1.0
	r.side = 2.0
	col.add_child(r)
	for c: String in Wardrobe.colours(part):
		var t: UiSample = r.add(UiSample.new([Color(c)] as Array[Color], func() -> void: act("dye", {"part": part, "colour": c})))
		t.size_flags_horizontal = SIZE_EXPAND_FILL
		t.button_pressed = Wardrobe.colour(s, part) == c
		t.named("%s.%s" % [part, c])
		Ui.say(t, "%s, %s" % [what, Wardrobe.colour_name(c).to_lower()])


## How much of the screen it takes, from the right and from below, 0 to 1: the clerk stands in the middle of the rest.
func takes() -> Vector2:
	if not _bay or size.x <= 0.0:
		return Vector2.ZERO
	return Vector2(1.0 - _bay.position.x / size.x, 0.0) if size.x > size.y else Vector2(0.0, 1.0 - _bay.position.y / size.y)


func first() -> Control:
	return UiScreen._named(self, "b." + Wardrobe.worn(data.save, "body"))


func press(a: String) -> bool:
	match a:
		"turn", "next":
			act("spin", {"by": PI / 4.0})
		"prev":
			act("spin", {"by": -PI / 4.0})
		"open":
			Ui.cue("ui_press")
			act("done")
		"back", "pause":
			act("done")
		_:
			return false
	return true


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		_from = e.position.x if e.pressed else INF
		accept_event()
	elif e is InputEventMouseMotion and _from < INF:
		act("spin", {"by": (e.position.x - _from) * 0.02})
		_from = e.position.x
		accept_event()
