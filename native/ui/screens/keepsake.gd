class_name UiKeepsake
extends UiScreen
## Somebody hands back something that was yours. It comes on a lost-property tag. The last one is a badge with a name on
## it, and you say what it says.
##
## In: species, name (whatever is on the badge so far). Out: taken {name}.

var _wheels: UiWheels


func _init() -> void:
	super()
	dismiss = false
	veil = 0.6


func badge() -> bool:
	return data.species == "signal"


func build() -> void:
	var d := Data.SPECIES[data.species]
	var words: float = [186.0, 214.0, 250.0][Ui.text_size]
	var card := Tag.new()
	card.species = data.species
	card.line = UiInk.even(d.keepsake.line, "read", words)
	card.item = d.keepsake.item
	card.perk = UiInk.even("The badge has a name on it. You can read it now." if badge() else d.keepsake.perk + ".", "read" if badge() else "small", words)
	add_child(card)
	var h := card.words_high() + (Ui.face("strong").cap + 36.0 if badge() else 0.0)
	var w := maxf(maxf(card.line.size.x, card.perk.size.x), 38.0 + Ui.face("strong").wide(card.item))
	if badge():
		w = maxf(w, UiWheels.CELL * UiWheels.MOST + 6.0)
	card.size = Vector2(ceilf(w) + 100.0, maxf(158.0, h + 40.0))
	card.position = Vector2(floorf((size.x - card.size.x) / 2.0), floorf(maxf(24.0, (floor_y() - card.size.y) / 2.0 + 6.0)))
	if badge():
		_wheels = UiWheels.new(_wheels.value if is_instance_valid(_wheels) else data.get("name", ""), false, "Your name")
		_wheels.named("name")
		_wheels.done.connect(_take)
		add_child(_wheels)
		_wheels.position = card.position + Vector2(78, 28.0 + card.words_high() + 4.0)
		_wheels.size = _wheels.get_combined_minimum_size()
	var r := foot()
	var t: UiTicket = r.add(UiTicket.new("That’s me" if badge() else "Take it", _take))
	t.key = "enter" if badge() else "act"
	t.role = "strong"
	t.look = "go"
	t.named("go")
	if not _built:
		Ui.cue("keepsake")
		Ui.shove(card, Vector2(0, -14), 0.12, 4)


func _take() -> void:
	var n := _wheels.value.strip_edges() if badge() else str(data.get("name", ""))
	if badge() and not n:
		# It has a name on it.
		_wheels.grab_focus()
		Ui.cue("ui_no")
		return
	act("taken", {"name": n})


class Tag:
	extends Control
	var species := ""
	var line: UiInk
	var item := ""
	var perk: UiInk

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func words_high() -> float:
		return line.size.y + 14.0 + maxf(26.0, Ui.face("strong").cap) + 8.0 + perk.size.y + 6.0

	func _draw() -> void:
		var mid := floorf(size.x / 2.0)
		Ui.nine(self, "tag", Rect2(Vector2.ZERO, size))
		# The string it hangs by goes through the ring.
		Ui.piece(self, "tag_ring", Vector2(mid - 5.0, 5))
		for x: float in [mid - 1.0, mid + 1.0]:
			draw_rect(Rect2(x, -position.y, 1, position.y + 11.0), Color("#e6d2a4") if x < mid else Color("#8a7443"))
		var pic := Vector2(16, floorf((size.y - UiFigure.H * 2.0 - 1.0) / 2.0) + 3.0)
		draw_rect(Rect2(pic - Vector2(4, 4), Vector2(UiFigure.W + 8.0, UiFigure.H * 2.0 + 9.0)), Color("#8a7443"))
		draw_rect(Rect2(pic - Vector2(3, 3), Vector2(UiFigure.W + 6.0, UiFigure.H * 2.0 + 7.0)), Ui.LIGHT)
		draw_rect(Rect2(pic, Vector2(UiFigure.W, UiFigure.H)), Color("#1b3a3a"))
		UiFigure.paint(self, pic, species, true)
		var x := 78.0
		var y := 28.0
		line.draw(self, Vector2(x, y), Ui.TEXT)
		y += line.size.y + 14.0
		var p: Variant = UiPhotos.or_piece("keepsake_" + species, "kept_" + species)
		var w: float = (p as Texture2D).get_size().x if p is Texture2D else 24.0
		Ui.stand(self, p, Rect2(x, y - 1.0, w, 26))
		Ui.text(self, "strong", Vector2(x + w + 7.0, y + floorf((24.0 - Ui.face("strong").cap) / 2.0)), item, Ui.TEXT)
		y += 26.0 + 8.0
		perk.draw(self, Vector2(x, y), Ui.TEXT if species == "signal" else Color("#4d4026"))
