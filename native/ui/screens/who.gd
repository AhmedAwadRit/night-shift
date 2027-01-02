class_name UiWho
extends UiScreen
## Odete's notes. Every regular has a strip of till roll on the rail, filled in as you serve them: their face, what
## answers each need, and at the bottom the nail where the thing they brought back hangs. Beside them, whoever is under
## your hand in full: how to tell them, and what they like, in her words until you have given them the right thing once.
##
## In front of it the card for tonight, and behind it three more pages, once there is something to put on them: those who
## have only begun to come since you have been here, the people who come back, and how things are made.
##
## In: save, start (a species to open at), page ("tonight", "who", "new", "back" or "made"), tonight (what UiHouse takes, if
## there is a card), and night (the one that goes on while you read, for the board). Out: back.

const NEEDS: Array[String] = ["hungry", "thirsty", "freezing", "sore", "bored"]
const STRIP := 36.0
const CELL := 28.0
const CARD := 232.0
const SHORT := {"who": "Regulars", "new": "New", "back": "Who’s back", "made": "Recipes"}

var who := ""
var page := "who"
## Where the notes were closed during this night, so that they open there again.
static var _left := {}
var _board: UiBoard
## Large letters can leave none for it, on the page for tonight.
var _room := true
var _card: ScrollContainer
var _names := 58.0


func _init() -> void:
	super()
	veil = 0.78


static func knows(s: Save, sp: String) -> bool:
	return s.met.has(sp) or s.burned.has(sp) or Shop.has(s, sp)


## Everybody known, and everybody the buses have started to bring.
static func listed(s: Save, newer := false) -> Array[String]:
	var out: Array[String] = []
	for sp in Data.NEWCOMERS if newer else Data.SPECIES_IDS:
		if knows(s, sp) or Data.SPECIES[sp].night <= s.night:
			out.append(sp)
	return out


func open(d: Dictionary) -> void:
	who = d.get("start", "") if d.get("start") else ""
	page = d.get("page", "new" if Data.NEWCOMERS.has(who) else "who")
	if d.get("night"):
		# The shop goes on, and can be seen going on.
		veil = 0.6
		if not who and not d.has("page") and _left.get("night") == d.night.get_instance_id():
			who = _left.who
			page = _left.page
	super(d)


func _exit_tree() -> void:
	if data.get("night"):
		_left = {"night": data.night.get_instance_id(), "who": who, "page": page if page != "tonight" else "who"}


func _process(_dt: float) -> void:
	if is_instance_valid(_board):
		_board.visible = _room and data.night.phase == "shift"
		_board.refresh(data.night)


func _pages() -> Dictionary:
	var out := {}
	if data.get("tonight"):
		out.tonight = "Tonight"
	out.merge(pages(data.save))
	if out.size() > 4 or out.size() > 3 and Ui.text_size:
		# All of them side by side.
		for k: String in SHORT:
			if out.has(k):
				out[k] = SHORT[k]
	return out


## {page: what is written on its tab}, as far as there is anything to read there.
static func pages(s: Save) -> Dictionary:
	var out := {"who": "Who wants what"}
	if listed(s, true):
		out["new"] = "Who’s new"
	if Folk.known(s):
		out.back = "Who comes back"
	if UiRecipe.known(s):
		out.made = "How it’s made"
	return out


func build() -> void:
	var s: Save = data.save
	var all_pages := _pages()
	_board = null
	if not all_pages.has(page):
		page = "who"
	if all_pages.size() > 1:
		var tabs := UiRail.new()
		tabs.gap = 3.0
		tabs.side = 4.0
		add_child(tabs)
		tabs.position = Vector2(4, 4)
		for k: String in all_pages:
			var t: UiTicket = tabs.add(UiTicket.new(all_pages[k], _turn.bind(k)))
			t.toggle_mode = true
			t.button_pressed = k == page
			t.stays = true
			t.sound = ""
			t.focus_mode = FOCUS_NONE
			t.named("p." + k)
		tabs.size = Vector2(size.x - (CARD if not page in ["made", "tonight"] else 0.0) - 14.0, tabs.get_combined_minimum_size().y)
	match page:
		"tonight":
			_tonight(data.tonight)
		"back":
			_back_again(s)
		"made":
			_made(s)
		_:
			_wants(s, all_pages.size() > 1)
	var r := foot()
	var close: UiTicket = r.add(UiTicket.new("Close", back))
	close.key = "notes"
	close.role = "strong"
	close.focus_mode = FOCUS_NONE
	if data.get("night"):
		_board = UiBoard.new()
		add_child(_board)
		# Its wires go up behind the paper.
		move_child(_board, 0)
		_board.position = Vector2(size.x - _board.size.x - 6.0, floor_y() - _board.size.y - 2.0)
		_room = not get_children().any(func(c: Node) -> bool: return c is UiNote.Paper and Rect2(c.position, c.size).intersects(Rect2(_board.position, _board.size)))
		_board.visible = _room and data.night.phase == "shift"
		_board.refresh(data.night, true)


func _turn(to: String) -> void:
	page = to
	who = ""
	Ui.cue("ui_page")
	_make()
	hand_on(who)


func _beside() -> void:
	_card = ScrollContainer.new()
	_card.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(_card)
	_card.position = Vector2(size.x - CARD - 6.0, 6)
	_card.size = Vector2(CARD, floor_y() - 10.0)
	if data.get("night") and data.night.phase == "shift":
		# The bus board hangs below it.
		_card.size.y -= ceilf(20.0 * 4.0 / 3.0) + 18.0


## The card by the clock, and what is on tonight.
func _tonight(d: Dictionary) -> void:
	var special: UiHouse.Special = null
	var wide := 0.0
	var w: float = [286.0, 306.0, 330.0][Ui.text_size]
	if d.get("special"):
		special = UiHouse.Special.new()
		special.lay(d.special, [238.0, 250.0, 276.0][Ui.text_size])
		add_child(special)
		wide = special.size.x + 10.0
	var x := floorf((size.x - w - wide) / 2.0)
	if special:
		special.position = Vector2(x, 44)
	var y := 44.0
	if d.get("rules"):
		var c := UiHouse.Card.new()
		c.lay(d.rules, w)
		c.written = 1e6
		add_child(c)
		c.position = Vector2(x + wide, y)
		y += c.size.y - 8.0
	if d.get("inspector"):
		var note := UiNote.Paper.new()
		note.text = d.inspector
		add_child(note)
		note.lay([196.0, 226.0, 270.0][Ui.text_size], 120.0)
		note.position = Vector2(x + wide + 10.0, y)


func _back_again(s: Save) -> void:
	var all := Folk.known(s)
	if not all.has(who):
		who = all[-1]
		for f in all:
			if Folk.of(s, f).last > Folk.of(s, who).last:
				who = f
	const WIDE := 66.0
	var room := size.x - CARD - 12.0
	var x := maxf(8.0, floorf((room - all.size() * (WIDE + 3.0)) / 2.0))
	for i in all.size():
		var t := UiFolkPage.Strip.new()
		t.who = all[i]
		t.save = s
		t.set_meta("spot", all[i])
		Ui.say(t, Folk.book().FOLK[all[i]].name)
		t.focus_entered.connect(_person.bind(all[i]))
		t.pressed.connect(_person.bind(all[i]))
		add_child(t)
		t.position = Vector2(x + i * (WIDE + 3.0), 40)
		t.size = Vector2(WIDE, 112)
	var rail := Control.new()
	rail.mouse_filter = MOUSE_FILTER_IGNORE
	rail.draw.connect(func() -> void: Ui.nine(rail, "rail_lip", Rect2(0, 0, all.size() * (WIDE + 3.0) + 9.0, 9)))
	add_child(rail)
	rail.position = Vector2(x - 6.0, 36)
	_beside()
	_person(who)


func _person(f: String) -> void:
	if who == f and _card.get_child_count() > 0 and _card.get_child(0) is UiFolkPage and (_card.get_child(0) as UiFolkPage).who == f:
		return
	who = f
	for c in _card.get_children():
		_card.remove_child(c)
		c.queue_free()
	var p := UiFolkPage.new(f, data.save)
	_card.add_child(p)
	p.lay(CARD, 176.0)
	_card.scroll_vertical = 0


func _made(s: Save) -> void:
	_card = ScrollContainer.new()
	_card.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	_card.follow_focus = true
	add_child(_card)
	_card.position = Vector2(8, 40)
	_card.size = Vector2(size.x - 16.0, floor_y() - 46.0)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	_card.add_child(row)
	var all := UiRecipe.known(s)
	var wide := clampf(floorf((size.x - 16.0 - 10.0 * (all.size() - 1)) / all.size()), 150.0, 196.0)
	for id in all:
		var c := UiRecipe.new(id)
		c.set_meta("spot", id)
		c.size_flags_vertical = SIZE_SHRINK_BEGIN
		Ui.say(c, "%s. %s" % [UiRecipe.ALL[id][0], " ".join(UiRecipe.ALL[id][2])])
		row.add_child(c)
		c.lay(wide)


func _wants(s: Save, tabbed: bool) -> void:
	var all := listed(s, page == "new")
	if not all.has(who):
		who = all[0]
		for sp in all:
			if knows(s, sp):
				who = sp
	var big := Ui.text_size > 0
	_names = 18.0 if big else 58.0
	var wide := _names + all.size() * (STRIP + 1.0)
	var room := size.x - CARD - 12.0
	var x := maxf(6.0, floorf((room - wide) / 2.0))
	var top := 40.0
	if not tabbed:
		var head := UiWords.new("Odete’s notes", "head", Ui.LIGHT)
		add_child(head)
		head.position = Vector2(x + 4.0, 9)
	var rows := Control.new()
	rows.mouse_filter = MOUSE_FILTER_IGNORE
	rows.position = Vector2(x, top)
	rows.draw.connect(func() -> void:
		for i in NEEDS.size():
			var y := 41.0 + i * CELL
			Ui.piece(rows, "need_" + NEEDS[i], Vector2(0, y + 5.0), Ui.MINT)
			if not big:
				Ui.text(rows, "tiny", Vector2(17, y + 8.0), Data.NEED_LABEL[NEEDS[i]], Ui.LIGHT))
	add_child(rows)
	var rail := Control.new()
	rail.mouse_filter = MOUSE_FILTER_IGNORE
	rail.draw.connect(func() -> void: Ui.nine(rail, "rail_lip", Rect2(0, 0, all.size() * (STRIP + 1.0) + 11.0, 9)))
	for i in all.size():
		var t := Strip.new()
		t.species = all[i]
		t.save = s
		t.set_meta("spot", all[i])
		Ui.say(t, Data.SPECIES[all[i]].name if knows(s, all[i]) else "%s. Not served yet" % Data.SPECIES[all[i]].nick)
		t.focus_entered.connect(func() -> void: _show(t.species))
		t.pressed.connect(func() -> void: _show(t.species))
		add_child(t)
		t.position = Vector2(x + _names + i * (STRIP + 1.0), top)
		# Newcomers have brought nothing back, so there is no nail.
		t.size = Vector2(STRIP, minf(41.0 + NEEDS.size() * CELL + (10.0 if page == "new" else 42.0), floor_y() - top - 4.0))
	add_child(rail)
	rail.position = Vector2(x + _names - 6.0, top - 4.0)
	_beside()
	_show(who)


func first() -> Control:
	return UiScreen._named(self, who) if who and not page in ["made", "tonight"] else super()


func _show(sp: String) -> void:
	if who == sp and _card.get_child_count() > 0 and _card.get_child(0) is Page and (_card.get_child(0) as Page).species == sp:
		return
	who = sp
	for c in _card.get_children():
		_card.remove_child(c)
		c.queue_free()
	var p := Page.new()
	p.species = sp
	p.save = data.save
	_card.add_child(p)
	p.lay(CARD, 176.0)
	_card.scroll_vertical = 0


func press(a: String) -> bool:
	if a == "notes":
		back()
		return true
	if a == "next" or a == "prev":
		var all := _pages().keys()
		if all.size() > 1:
			_turn(all[posmod(all.find(page) + (1 if a == "next" else -1), all.size())])
		return true
	if (a == "up" or a == "down") and is_instance_valid(_card):
		_card.scroll_vertical += -30 if a == "up" else 30
		return true
	return super(a)


class Strip:
	extends BaseButton
	var species := ""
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
		var known := UiWho.knows(save, species)
		var nailed := species != "person" and not Data.NEWCOMERS.has(species)
		Ui.paper(self, Rect2(0, y, size.x, size.y - y), false, true)
		if mine:
			for q: Rect2 in [Rect2(-1, y, 2, size.y - y - 3.0), Rect2(size.x - 1.0, y, 2, size.y - y - 3.0), Rect2(-1, size.y - 4.0, size.x + 2.0, 2)]:
				draw_rect(q, Ui.ORANGE)
		if known and UiFigure.NOTHING.has(species):
			# A mopped tile, and nobody in it.
			var tile := Rect2(5, y + 9.0, 26, 26)
			draw_rect(tile, Color("#12363a"))
			draw_rect(Rect2(tile.position, Vector2(26, 1)), Ui.MINT)
			for i in 3:
				draw_rect(Rect2(tile.position + Vector2(4.0 + i * 3.0, 16.0 - i * 4.0), Vector2(6, 1)), Color(Ui.MINT, 0.45))
		else:
			Ui.stand(self, UiPhotos.or_piece("face_" + species, "nobody_face") if known else UiPhotos.shape(species, true), Rect2(3, y + 7.0, 30, 30))
		var can := Routes.needs_of(species, save.night)
		for i in UiWho.NEEDS.size():
			var n := UiWho.NEEDS[i]
			var b := Rect2(4, 41.0 + y + i * UiWho.CELL, size.x - 8.0, UiWho.CELL)
			draw_rect(Rect2(b.position, Vector2(b.size.x, 1)), Color("#d8cdb0"))
			if not Data.SPECIES[species].wants.has(n) or not can.has(n):
				# They never ask for this.
				draw_rect(Rect2(b.get_center() - Vector2(3, 0), Vector2(6, 1)), Color("#cbbb97"))
			elif save.learned.has(Shop.learned_key(species, n)):
				Ui.piece(self, "item_" + Data.SPECIES[species].wants[n].item, b.position + Vector2(2, 3))
			else:
				Ui.text(self, "strong", b.position + Vector2(0, 9), "?", Ui.FAINT, 1, b.size.x)
		# A nail, with whatever they brought back on it.
		var foot := 41.0 + y + UiWho.NEEDS.size() * UiWho.CELL
		if size.y - foot > 30.0 and nailed:
			draw_rect(Rect2(4, foot, size.x - 8.0, 1), Color("#d8cdb0"))
			Ui.piece(self, "nail", Vector2(floorf(size.x / 2.0) - 3.0, foot + 5.0))
			if Shop.has(save, species):
				Ui.piece(self, "kept_" + species, Vector2(floorf((size.x - 24.0) / 2.0), foot + 6.0))


class Page:
	extends Control
	## One customer in full.
	var species := ""
	var save: Save
	var _bits: Array[Dictionary] = []

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func _say(s: String, role: String, y: float, x: float, w: float, c := Ui.TEXT) -> float:
		var i := UiInk.lay(s, role, w)
		_bits.append({"ink": i, "at": Vector2(x, y), "c": c})
		return y + i.size.y

	func lay(wide: float, least: float) -> void:
		var d := Data.SPECIES[species]
		var known := UiWho.knows(save, species)
		var lv := 0 if species == "person" else Shop.trust_level(save, species)
		var y := 11.0
		var w := wide - 24.0
		# What she calls them, until you have found out what they are.
		var name_ := d.nick if not known else "%s, or “%s”" % [d.name, d.nick] if lv > 0 else d.name
		y = _say(name_, "head" if Ui.face("head").wide(name_) <= w else "strong", y, 12, w) + 10.0
		_bits.append({"figure": Vector2(12, y)})
		var q := _say(d.tell, "small", y + 1.0, 66, w - 54.0) + 12.0
		var can := Routes.needs_of(species, save.night)
		for n in UiWho.NEEDS:
			if d.wants.has(n) and can.has(n):
				# In her words, until you have given them the right thing once.
				var got: bool = save.learned.has(Shop.learned_key(species, n))
				_bits.append({"piece": "need_" + n, "at": Vector2(66, q - 2.0), "c": Ui.INK})
				q = _say(Data.PRODUCTS[d.wants[n].item].name if got else d.wants[n].clue, "label" if got else "hand" if Ui.text_size < 2 else "small", q, 83, w - 71.0, Ui.TEXT if got else Ui.PEN) + 7.0
		y = maxf(y + UiFigure.H * 2.0 + 1.0, q) + 8.0
		if known:
			var last: int = Folk.of(save, species).last
			if last and species != "person":
				y = _say("Last in on night %d" % last, "small", y, 12, w, Ui.SOFT) + 7.0
			if species != "person":
				_bits.append({"trust": lv, "at": Vector2(12, y)})
				y = _say(["Hardly knows you", "Remembers you", "Likes it here", "Trusts you"][lv], "label", y, 58, w - 46.0) + 8.0
		if d.harm:
			_bits.append({"piece": "eye", "at": Vector2(12, y), "c": Ui.RED, "warn": true})
			y = _say(d.harm_note, "small", y, 26, w - 14.0, Ui.RED) + 8.0
		if known:
			# How to go about them, which took some finding out.
			if save.taught.has("quirk-" + species) and Data.SPECIES[species].quirk:
				_bits.append({"piece": "tick", "at": Vector2(12, y), "c": Ui.green()})
				y = _say("[b]%s[/b]" % Data.SPECIES[species].quirk.note, "small", y, 26, w - 14.0) + 8.0
			for i in (1 if species == "person" else lv):
				y = _say(d.notes[i], "small", y, 12, w) + 7.0
			if d.keepsake and Shop.has(save, species):
				_bits.append({"piece": "kept_" + species, "at": Vector2(10, y - 1.0), "c": Color.WHITE})
				y = maxf(y + 24.0, _say("[b]%s.[/b] %s." % [d.keepsake.item, d.keepsake.perk], "small", y + 4.0, 40, w - 28.0)) + 6.0
		custom_minimum_size = Vector2(wide, maxf(y + 10.0, least))
		size = custom_minimum_size
		queue_redraw()

	func _draw() -> void:
		Ui.paper(self, Rect2(Vector2.ZERO, size), true, true)
		for b in _bits:
			if b.has("ink"):
				(b.ink as UiInk).draw(self, b.at, b.c)
			elif b.has("figure"):
				UiFigure.paint(self, b.figure, species, UiWho.knows(save, species))
			elif b.has("trust"):
				for i in 3:
					Ui.piece(self, "punch", b.at + Vector2(i * 13.0, 1.0), Ui.INK if i < b.trust else Color("#d8cdb0"))
			elif b.has("warn"):
				draw_rect(Rect2(b.at, Vector2(10, 10)), Ui.RED)
				Ui.text(self, "label", b.at + Vector2(0, 1), "!", Color.WHITE, 1, 11)
			else:
				Ui.piece(self, b.piece, b.at, b.c)
