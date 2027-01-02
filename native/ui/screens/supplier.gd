class_name UiSupplier
extends UiScreen
## The wholesaler's list on the old computer: what there is, what it costs by the box, what one has already, and a list
## that comes out of the printer. By day the van is told to come in the evening; once the clerk is in, it comes at once.
##
## In: save, night (true: with the van), coming (a van is on its way).
## Out: order {cart: {id: boxes}}, send_back {id} (by day: a box of it goes back, at once), cancel (what has been ordered and not come yet), back.

const LOW := "Running low"
## Not a sheet of theirs: what one has that could go back.
const BACK := "Send back"
const CASE := Color("#b9b297")
const CASE_DARK := Color("#857f68")
const GLASS := Color("#0b211b")
const GLOW := Color("#8ff0b4")
const DIM := Color("#4f9a78")
const MOST := 9

var cart := {}
var sheet := LOW
var _list: UiBay.List
var _paper: Paper
var _go: UiTicket
## Something went back: what was on the list stays there.
var _keep := false


func _init() -> void:
	super()
	veil = 0.6


func open(d: Dictionary) -> void:
	cart = {}
	sheet = LOW if _on(LOW, d.save) else _sheets(d.save)[0]
	super(d)
	Ui.cue("computer_on")


func _exit_tree() -> void:
	Ui.cue("computer_off")


static func _sheets(s: Save) -> Array[String]:
	var out: Array[String] = []
	for k: String in [LOW] + Stockroom.SHEETS.keys():
		if _on(k, s):
			out.append(k)
	return out


## What is on one page.
static func _on(k: String, s: Save) -> Array[String]:
	if k == BACK:
		return Stockroom.sold(s).filter(func(id: String) -> bool: return Stockroom.spare(s, id) > 0)
	if k != LOW:
		return Stockroom.sold(s).filter(func(id: String) -> bool: return Stockroom.SHEETS[k].has(id))
	var left := {}
	for id in Stockroom.sold(s):
		var q := Stockroom.shelves(s, id)
		var n: int = q.out + Stockroom.has(s, id) + s.ordered.get(id, 0) + s.loose.get(id, 0)
		if n < q.room:
			left[id] = float(n) / q.room
	var out: Array[String] = []
	out.assign(left.keys())
	out.sort_custom(func(a: String, b: String) -> bool: return left[a] < left[b])
	return out


func build() -> void:
	var s: Save = data.save
	var big: float = [0.0, 20.0, 40.0][Ui.text_size]
	var w := minf(size.x - 16.0, 596.0 + big * 2.0)
	var x := floorf((size.x - w) / 2.0)
	var h := floor_y() - 10.0
	var paper_w := 176.0 + big
	var set_ := Case.new()
	add_child(set_)
	set_.position = Vector2(x, 6)
	set_.size = Vector2(w - paper_w + 14.0, h)
	var tabs := UiRail.new()
	tabs.gap = 2.0
	tabs.side = 2.0
	tabs.bare_strip()
	add_child(tabs)
	for k in _sheets(s):
		var t: UiTicket = tabs.add(UiTicket.new(k, _turn_to.bind(k)))
		t.toggle_mode = true
		t.button_pressed = k == sheet
		t.stays = true
		t.role = "small"
		t.named("t." + k)
	tabs.position = set_.position + Vector2(15, 15)
	tabs.size = Vector2(set_.size.x - 30.0, tabs.get_combined_minimum_size().y)
	_list = UiBay.List.new(1)
	add_child(_list)
	_list.position = Vector2(set_.position.x + 15.0, tabs.position.y + tabs.size.y + 3.0)
	_list.size = Vector2(set_.size.x - 30.0, set_.position.y + set_.size.y - 26.0 - _list.position.y)
	for id in _on(sheet, s):
		var l := Line.new(id, s, cart.get(id, 0), sheet == BACK)
		l.changed.connect(_put.bind(id))
		l.back.connect(_send.bind(id))
		_list.rows.add_child(l)
	if not _list.rows.get_child_count():
		_list.rows.add_child(UiWords.new("There is nothing to send back." if sheet == BACK else "Every shelf is covered.", "read", GLOW))
	_paper = Paper.new()
	add_child(_paper)
	_paper.position = Vector2(x + w - paper_w, 10)
	_paper.size = Vector2(paper_w, h - 12.0)
	_paper.night = data.get("night", false)
	_paper.coming = data.get("coming", false)
	_paper.show_it(s, cart)
	var r := foot()
	r.align = 0
	var b: UiTicket = r.add(UiTicket.new("Switch off" if data.get("night", false) else "Back", back))
	b.key = "back"
	b.named("back")
	if s.ordered and not data.get("night", false):
		r.add(UiTicket.new("Cancel what’s ordered", func() -> void: act("cancel")).named("cancel"))
	if not data.get("night", false):
		var out: UiTicket = r.add(UiTicket.new("Send something back" if Ui.text_size < 2 else "Send back", func() -> void: _turn_to(BACK if sheet != BACK else _sheets(data.save)[0])))
		out.toggle_mode = true
		out.button_pressed = sheet == BACK
		out.stays = true
		out.sound = ""
		out.named("sendback")
	var usual: UiTicket = r.add(UiTicket.new("The usual order", _usual).named("usual"))
	var gap := Control.new()
	gap.size_flags_horizontal = SIZE_EXPAND_FILL
	gap.mouse_filter = MOUSE_FILTER_IGNORE
	r.add_child(gap)
	_go = r.add(UiTicket.new("", _order))
	_go.key = "open"
	_go.look = "go"
	_go.role = "strong"
	_go.named("order")
	# The sheets are nearer, but this is what comes next.
	usual.focus_neighbor_right = usual.get_path_to(_go)
	_go.focus_neighbor_left = _go.get_path_to(usual)
	_price()


func first() -> Control:
	return _list.rows.get_child(0) if _list.rows.get_child(0) is Line else _go


func _cost() -> float:
	var c := Stockroom.total(cart)
	return c + (Stockroom.EXPRESS if c and data.get("night", false) else 0.0)


func _price() -> void:
	var c := _cost()
	_go.text = ("Send for the van" if data.get("night", false) else "Order") + (", %s" % Ui.euro(c) if c else "")
	_go.disabled = not c or c > data.save.money + 0.001 or data.get("coming", false)


func _put(n: int, id: String) -> void:
	if n:
		cart[id] = n
	else:
		cart.erase(id)
	_paper.show_it(data.save, cart)
	_price()


func _usual() -> void:
	var was := cart
	cart = Stockroom.usual(data.save, Stockroom.EXPRESS if data.get("night", false) else 0.0)
	if not cart:
		cart = was
		Ui.cue("ui_no")
	_make()


func _order() -> void:
	if _go.disabled:
		Ui.cue("ui_no")
		return
	Ui.cue("computer_send")
	act("order", {"cart": cart.duplicate()})


func _turn_to(k: String) -> void:
	sheet = k
	Ui.cue("computer_page")
	_make()
	(func() -> void:
		if is_inside_tree() and first():
			first().grab_focus()).call_deferred()


## A box of it goes, and the money comes at once.
func _send(id: String) -> void:
	_keep = true
	act("send_back", {"id": id})


func refresh(d: Dictionary) -> void:
	if not _keep:
		cart = {}
	_keep = false
	super(d)


func press(a: String) -> bool:
	var on := get_viewport().gui_get_focus_owner()
	match a:
		"left", "right":
			if on is Line:
				if not on.out:
					on.add(1 if a == "right" else -1)
				return true
		"act":
			if on is Line:
				if on.out:
					on.back.emit()
				else:
					on.add(1)
				return true
		"open":
			_order()
			return true
		"next", "prev":
			var all := _sheets(data.save)
			_turn_to(all[posmod(maxi(0, all.find(sheet)) + (1 if a == "next" else -1), all.size())])
			return true
	return super(a)


# ------------------------------------------------------------- what it is made of

class Case:
	extends Control
	## The set itself: a yellowed case, a thick glass, and a light that says it is on.

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_STOP

	func _draw() -> void:
		var b := Rect2(Vector2.ZERO, size)
		draw_rect(b.grow(1.0), Ui.INK)
		draw_rect(b, CASE)
		draw_rect(Rect2(0, 0, size.x, 2), Color("#d6d0b6"))
		draw_rect(Rect2(0, size.y - 3.0, size.x, 3), CASE_DARK)
		draw_rect(Rect2(size.x - 3.0, 0, 3, size.y), CASE_DARK)
		var g := Rect2(9, 9, size.x - 18.0, size.y - 30.0)
		draw_rect(g.grow(2.0), CASE_DARK)
		draw_rect(g.grow(1.0), Ui.INK)
		draw_rect(g, GLASS)
		var y := g.position.y
		while y < g.end.y:
			draw_rect(Rect2(g.position.x, y, g.size.x, 1), Color(0, 0, 0, 0.16))
			y += 2.0
		draw_rect(Rect2(g.position, Vector2(g.size.x, 1)), Color(GLOW, 0.16))
		Ui.text(self, "tiny", Vector2(14, size.y - 14.0), "TERMINUS WHOLESALE    EVERYTHING IN BOXES OF %d" % Stockroom.BOX, CASE_DARK.darkened(0.25))
		for i in 7:
			draw_rect(Rect2(size.x - 62.0 + i * 5.0, size.y - 15.0, 2, 8), CASE_DARK)
		draw_rect(Rect2(size.x - 20.0, size.y - 14.0, 6, 5), Ui.INK)
		draw_rect(Rect2(size.x - 19.0, size.y - 13.0, 4, 3), Ui.AMBER)


class Line:
	extends Control
	## One product: its picture, its name, what one has of it, what a box costs, and how many boxes.
	signal changed(n: int)
	## Send a box of it back.
	signal back

	## This is about sending it back, not about buying it.
	var out := false
	var _n := 0
	var _sum := ""
	var id := ""
	var n := 0
	var _have := ""
	var _short := false
	var _over := 0

	func _init(id_: String, s: Save, n_: int, out_ := false) -> void:
		id = id_
		n = n_
		out = out_
		_n = Stockroom.spare(s, id)
		_sum = Ui.euro(Stockroom.worth(s, id))
		focus_mode = FOCUS_ALL
		mouse_default_cursor_shape = CURSOR_POINTING_HAND
		set_meta("spot", "l." + id)
		var q := Stockroom.shelves(s, id)
		var behind := Stockroom.has(s, id)
		_have = "Shelf %d of %d" % [q.out, q.room] if q.room else "No shelf for it yet"
		if behind:
			_have += "   Behind %d" % behind
		if s.loose.get(id, 0):
			_have += "   In boxes %d" % s.loose[id]
		if s.ordered.get(id, 0):
			_have += "   Coming %d" % s.ordered[id]
		_short = q.room > 0 and q.out + behind + s.loose.get(id, 0) + s.ordered.get(id, 0) <= q.room / 2
		size_flags_horizontal = SIZE_EXPAND_FILL
		custom_minimum_size.y = maxf(27.0, Ui.face("label").line + Ui.face("tiny").line + 5.0)
		mouse_entered.connect(func() -> void:
			if not has_focus():
				grab_focus())
		focus_entered.connect(_tell)
		focus_exited.connect(queue_redraw)

	func _tell() -> void:
		queue_redraw()
		if out:
			Ui.say(self, "Send %d of %s back for %s" % [_n, Data.PRODUCTS[id].name, _sum], _have)
			return
		Ui.say(self, "%s, %s a box of %d, sells at %s" % [Data.PRODUCTS[id].name, Ui.euro(Stockroom.box_price(id)), Stockroom.BOX, Ui.euro(Data.PRODUCTS[id].price)], "%s. %d ordered" % [_have, n])

	func add(k: int) -> void:
		var to := clampi(n + k, 0, MOST)
		if to == n:
			Ui.cue("ui_no")
			return
		n = to
		Ui.cue("computer_key")
		_tell()
		changed.emit(n)

	## Where the less and the more are.
	func _knob(more: bool) -> Rect2:
		if out:
			var w := Ui.face("label").wide("Send %d back" % Stockroom.BOX) + 14.0
			return Rect2(size.x - w - 4.0, floorf((size.y - 18.0) / 2.0), w, 18)
		return Rect2(size.x - (24.0 if more else 66.0), floorf((size.y - 18.0) / 2.0), 20, 18)

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseMotion:
			var at := 1 if _knob(true).grow(3.0).has_point(e.position) else -1 if _knob(false).grow(3.0).has_point(e.position) else 0
			if at != _over:
				_over = at
				queue_redraw()
		elif e is InputEventMouseButton and e.pressed and (e.button_index == MOUSE_BUTTON_LEFT or e.button_index == MOUSE_BUTTON_RIGHT):
			accept_event()
			grab_focus()
			if out:
				back.emit()
				return
			add(-1 if e.button_index == MOUSE_BUTTON_RIGHT or _knob(false).grow(3.0).has_point(e.position) else 1)

	func _draw() -> void:
		var on := has_focus()
		if on:
			draw_rect(Rect2(Vector2.ZERO, size), Color(GLOW, 0.13))
			draw_rect(Rect2(0, 0, 2, size.y), Ui.ORANGE)
		draw_rect(Rect2(6, size.y - 1.0, size.x - 12.0, 1), Color(GLOW, 0.1))
		Ui.stand(self, "item_" + id, Rect2(5, 1, 26, size.y - 2.0))
		var y := floorf((size.y - Ui.face("label").cap - Ui.face("tiny").cap - 5.0) / 2.0)
		Ui.text(self, "label", Vector2(37, y), Data.PRODUCTS[id].name, Color("#e9fff0") if on else GLOW)
		Ui.text(self, "tiny", Vector2(37, y + Ui.face("label").cap + 5.0), _have, Ui.AMBER if _short else DIM)
		if out:
			var k := _knob(true)
			var hot := on
			draw_rect(k, Color(Ui.ORANGE if hot else GLOW, 0.9), false, 1.0)
			Ui.text(self, "label", Vector2(k.position.x, k.position.y + floorf((k.size.y - Ui.face("label").cap) / 2.0)), "Send %d back" % _n, Color("#e9fff0") if hot else GLOW, 1, k.size.x)
			Ui.text(self, "label", Vector2(0, floorf((size.y - Ui.face("label").cap) / 2.0)), "+" + _sum, GLOW, 2, k.position.x - 8.0)
			return
		Ui.text(self, "label", Vector2(0, y), "%s a box" % Ui.euro2(Stockroom.box_price(id)), GLOW, 2, size.x - 76.0)
		Ui.text(self, "tiny", Vector2(0, y + Ui.face("label").cap + 5.0), "sells at %s" % Ui.euro2(Data.PRODUCTS[id].price), DIM, 2, size.x - 76.0)
		for more: bool in [false, true]:
			var k := _knob(more)
			var can := n < MOST if more else n > 0
			var ink := (Ui.ORANGE if on and _over == (1 if more else -1) else GLOW) if can else Color(DIM, 0.5)
			draw_rect(k, Color(ink, 0.9), false, 1.0)
			var c := k.get_center().floor()
			draw_rect(Rect2(c.x - 3.0, c.y - 1.0, 7, 2), ink)
			if more:
				draw_rect(Rect2(c.x - 0.5, c.y - 3.5, 2, 7), ink)
		Ui.text(self, "strong", Vector2(size.x - 46.0, floorf((size.y - Ui.face("strong").cap) / 2.0)), str(n), Color("#e9fff0") if n else DIM, 1, 22.0)


class Paper:
	extends Control
	## The printer beside it says what it comes to.
	var night := false
	var coming := false
	var _rows: Array[Array] = []

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	## [words, number, kind]: kind is "", dim, rule, sum or red.
	func show_it(s: Save, cart: Dictionary) -> void:
		_rows.clear()
		var many := 0
		for id: String in cart:
			_rows.append(["%d × %s" % [cart[id], Data.PRODUCTS[id].name.to_lower()], Ui.euro2(Stockroom.total({id: cart[id]})), ""])
			many += cart[id]
		# More than there is paper for.
		if _rows.size() > 9:
			var rest := _rows.slice(8)
			_rows.resize(8)
			_rows.append(["and %d more kinds" % rest.size(), "", "dim"])
		if not many:
			# An empty list says how it is filled.
			for words: String in ["+ puts a box of %d here." % Stockroom.BOX, "“Send for the van” pays" if night else "“Order” pays for it all,", "and has it brought." if night else "and a van brings it."]:
				_rows.append([words, "", "dim"])
		var goods := Stockroom.total(cart)
		var van := Stockroom.EXPRESS if night and many else 0.0
		_rows.append(["", "", "rule"])
		_rows.append(["Goods, %d box%s" % [many, "" if many == 1 else "es"], Ui.euro2(goods), ""])
		if night:
			_rows.append(["The van, tonight", Ui.euro2(van), ""])
		_rows.append(["Comes to", Ui.euro2(goods + van), "sum"])
		_rows.append(["", "", "rule"])
		_rows.append(["In the till", Ui.euro2(s.money), ""])
		_rows.append(["Left after that", Ui.euro2(s.money - goods - van), "red" if goods + van > s.money + 0.001 else "sum"])
		queue_redraw()
		_note = "The van is on its way." if coming else "Not enough in the till." if goods + van > s.money + 0.001 else "The van takes a few seconds. The boxes go by the door." if night else "Ordered already: %d boxes." % roundi(s.ordered.values().reduce(func(a: int, b: int) -> int: return a + b, 0) / float(Stockroom.BOX)) if s.ordered and not many else "The van brings it when you go in."

	var _note := ""

	func _draw() -> void:
		Ui.paper(self, Rect2(Vector2.ZERO, size), false, true)
		for y in range(8, int(size.y) - 12, 11):
			for x: float in [4.0, size.x - 7.0]:
				draw_rect(Rect2(x, y, 3, 3), Color("#cbbb97"))
		var w := size.x - 28.0
		var y := 13.0
		Ui.text(self, "strong", Vector2(14, y), "Your order", Ui.TEXT)
		y += Ui.face("strong").line + 5.0
		var f := Ui.face("small")
		for r in _rows:
			if r[2] == "rule":
				Ui.dashes(self, Vector2(14, y + 2.0), w)
				y += 8.0
				continue
			var role := "label" if r[2] == "sum" or r[2] == "red" else "small"
			var ink := Ui.RED if r[2] == "red" else Ui.SOFT if r[2] == "dim" else Ui.TEXT
			var price := Ui.text(self, role, Vector2(14, y), r[1], ink, 2, w) if r[1] else 0.0
			Ui.text(self, role, Vector2(14, y), Ui.fit(role, r[0], w - Ui.face(role).wide(r[1]) - 6.0), ink)
			y += maxf(f.line, Ui.face(role).line) + 1.0
		var i := UiInk.lay(_note, "small", w)
		i.draw(self, Vector2(14, minf(y + 8.0, size.y - i.size.y - 14.0)), Ui.RED if _note.begins_with("Not") else Ui.SOFT)
