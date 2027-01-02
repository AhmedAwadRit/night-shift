class_name UiDay
extends UiScreen
## Between nights: one bay of the shop's shelving, standing behind the till. What is on the shelves, what can be bought
## and how everything looks. The rest of the screen is the shop itself, where the game lets things be dragged about.
##
## In: save. While something is being moved or bought: moving {kind, uid (-1: not paid for yet), why ("" or a reason
## from Shop.place_problem)}, else null. say: a sentence for the till slip, when something could not be done.
## pick(uid, index) and unpick() when something, or nothing, is clicked in the shop.
## Out: open_up, notes, menu; select {uid, index}; put_right {ids} (Errands.run), send_back {id}, borrow, toured; assign {uid, index, id ("" takes it away)}, buy {kind},
## upgrade {id}, move {uid}, turn {uid}, sell {uid}, style {what: value}, sign {text}; and while something is being
## moved step {x, z}, spin, place, cancel. Also fetch {kind} and store {uid} (the stockroom), hang {hook, id}, wear {part,
## id}, dye {part, colour}, undo, and tab {tab} whenever another page is opened. In: undo, how many steps can be taken back. The game changes the save, plays the sound of whatever came of it, and
## calls refresh(). Too dear, or not until a later night, never gets out of here.

const TABS: Array[Array] = [["shelves", "Shelves"], ["fittings", "Fittings"], ["kit", "Upgrades"], ["look", "Look"], ["you", "You"]]
const WHY := {
	"outside": "That’s through the wall", "taken": "Something is there already", "door": "The doorway has to stay clear",
	"counter": "That’s where people stand to be served", "reads": "You’d never see who’s at the counter. Not in a carpet", "blocks": "Nobody could get past that", "buries": "You couldn’t reach the shelf behind it",
}
const FLOOR_NEEDS := ["", "Needs ceramic tile", "Needs terrazzo", "Needs marble"]
const NOWHERE := -2
const NOTHING_ON_IT := "Nothing stands here yet."
## What the posts, the bar and the air beside it take of the bay.
const INNER := 43.0
## What the slip says when something could not be done: refresh({"say": "full"}). Any other words can be handed in too.
const SAYS := {
	"full": "No room left on the floor for another one. Move something first.",
	"no_room": "There’s no room for one of those. Sell or move something first.",
	"no_turn": "No room to turn it there. Move it somewhere clearer.",
}

var tab := "shelves"
## The fitting that is open, and which place on it: {uid, index}. uid -1 is the shelf behind the till. With swap: true the
## list of what could stand in that place instead is open.
var sel := {}
## Open inside a page: "hook.clock", one of the places for small things, or "part.hair", something about the clerk.
var drawer := ""
## Opening up with something missing has been asked about once.
var sure := false

var _board := UiBoard.new()
var _till := UiTill.new()
var _scroll: UiBay.List
var _slip: Slip
var _go: UiTicket
## Odete, on the first day.
var _tour: UiTour
var _top := 0
var _aim_first := false


func _init() -> void:
	super()
	veil = 0.0
	dismiss = false
	mouse_filter = MOUSE_FILTER_IGNORE


func _exit_tree() -> void:
	for c: Control in [_board, _till, _tour]:
		if c and not c.get_parent():
			c.queue_free()


func open(d: Dictionary) -> void:
	tab = d.get("tab", "shelves")
	sel = {}
	drawer = ""
	sure = false
	_top = 0
	if UiTour.wanted(d) and not _tour:
		_tour = UiTour.new(self)
		_tour.over.connect(func() -> void:
			act("toured")
			# What the note in the corner says instead.
			if is_inside_tree():
				_make.call_deferred())
	super(d)
	_till.hold(data.save.money, true)


## Newer data. Whatever was asked about opening up is forgotten, unless this is only a sentence for the slip.
func refresh(d: Dictionary) -> void:
	if not d.has("say"):
		data.erase("say")
		sure = false
	super(d)


## How wide the bay is.
func wide() -> float:
	return [250.0, 286.0, 336.0][Ui.text_size]


## How much of the window is covered on the right and along the bottom, in pixels of the viewport, so that the camera
## can put the whole shop in the rest.
func takes() -> Vector2:
	var k := get_global_transform_with_canvas().get_scale().x if is_inside_tree() else 1.0
	return Vector2(wide() + 10.0, 32.0) * k


func moving() -> bool:
	return data.get("moving") is Dictionary and not (data.moving as Dictionary).is_empty()


# ------------------------------------------------------------- putting it up

func _make() -> void:
	# The lamps and the till go on turning while everything round them is laid out anew.
	for c: Control in [_board, _till, _tour]:
		if c and c.get_parent() == self:
			remove_child(c)
	var was := spot()
	super()
	_settle.call_deferred(_top, 6, was == "" or _aim_first)
	_aim_first = false


## Containers need a few rounds to know their sizes; all of them come before anything is drawn.
func _settle(top: int, n: int, aim: bool) -> void:
	if not is_inside_tree() or not is_instance_valid(_scroll):
		return
	if n:
		_settle.call_deferred(top, n - 1, aim)
		return
	if aim and can_process() and focus_behavior_recursive != FOCUS_BEHAVIOR_DISABLED:
		var f := first()
		if f:
			f.grab_focus()
	_scroll.scroll_vertical = top
	var on := get_viewport().gui_get_focus_owner()
	if sel and on and _scroll.is_ancestor_of(on):
		_scroll.ensure_control_visible(on)


func build() -> void:
	var s: Save = data.save
	var w := wide()
	var x := size.x - w - 6.0
	# In lamps, where the bus board hangs at night: which night is coming, and what comes with it.
	add_child(_board)
	_board.position = Vector2(8, 6)
	_board.refit()
	var routes: Array[String] = []
	for b in Daytime.forecast(s).buses:
		if not routes.has(b.route.no):
			routes.append(b.route.no)
	# In front of the mirror it would hang in their hair.
	_board.visible = tab != "you" or not sel.is_empty() or moving()
	_board.lines("BEFORE NIGHT %d" % s.night, " ".join(routes))
	_rail(s, x)
	# The slip comes out of the till, and says whatever there is to say about what is under your hand.
	_slip = Slip.new()
	add_child(_slip)
	add_child(_till)
	_till.more = w - 139.0
	_till.refit()
	_till.position = Vector2(x, size.y - _till.size.y + 3.0)
	_till.set_meta("shove_to", _till.position)
	_till.hold(s.money)
	var coming := _boxes(s.ordered)
	_till.idle("%d BOX%s ORDERED" % [coming, "" if coming == 1 else "ES"] if coming else "NOTHING ORDERED", UiTill.DIM if coming or not _short(s) else UiTill.DOWN)
	_slip.size = Vector2(w - 18.0, Slip.high())
	_slip.position = Vector2(x + 9.0, _till.position.y + 4.0 - _slip.size.y)
	_slip.usual = _delivery()
	_slip.say = {"text": SAYS.get(data.say, data.say), "warn": true} if data.get("say") else {}
	# The bay, with its four tabs in the top rail.
	var bay := UiBay.new()
	add_child(bay)
	move_child(bay, _slip.get_index())
	bay.position = Vector2(x, 27)
	bay.size = Vector2(w, _slip.position.y - 25.0)
	bay.pad = Vector4(5, 7, 3, 2)
	_scroll = UiBay.List.new(6)
	_scroll.get_v_scroll_bar().value_changed.connect(func(v: float) -> void: _top = int(v))
	bay.add_child(_scroll)
	var col := _scroll.rows
	var tabs := UiRail.new()
	tabs.gap = 3.0
	tabs.side = 4.0
	add_child(tabs)
	var held := moving()
	for t in TABS:
		var k: UiTicket = tabs.add(UiTicket.new(t[1], _go_tab.bind(t[0])))
		k.toggle_mode = true
		k.button_pressed = not sel and not drawer and not held and tab == t[0]
		k.stays = true
		k.sound = ""
		k.named("t." + t[0])
	tabs.position = Vector2(x, 2)
	tabs.size = Vector2(w, tabs.get_combined_minimum_size().y)
	bay.position.y = tabs.position.y + tabs.size.y - 4.0
	bay.size.y = _slip.position.y - bay.position.y + 2.0
	move_child(tabs, bay.get_index() + 1)
	if held:
		_moving(col, s)
	elif sel and (_swap(col, s) if sel.get("swap", false) else _one(col, s)):
		pass
	elif drawer.begins_with("hook."):
		_hook(col, s, drawer.get_slice(".", 1))
	elif drawer.begins_with("part."):
		_part(col, s, drawer.get_slice(".", 1))
	else:
		match tab:
			"shelves":
				_shelves(col, s)
			"fittings":
				_fittings(col, s)
			"kit":
				_kit(col, s)
			"look":
				_look(col, s)
			"you":
				_you(col, s)
	if _tour and _tour.step != "over":
		add_child(_tour)
	elif Specials.of(s.night) and not held and not sel:
		# Right over the way in: it changes what one is going in to.
		var on: Dictionary = Data.SPECIALS[Specials.of(s.night)]
		var tip := UiHint.new()
		add_child(tip)
		tip.size.x = [176.0, 196.0, 236.0][Ui.text_size]
		tip.text = "Tonight: [b]%s[/b]. %s" % [on.name, on.short]
		tip.lay()
		tip.visible = true
		tip.position = Vector2(x - tip.size.x - 10.0, size.y - 30.0 - tip.size.y)
	elif s.night <= 3 and not held:
		var tip := UiHint.new()
		add_child(tip)
		tip.size.x = 164.0 + 26.0 * Ui.text_size
		tip.text = "Drag anything to move it. Tap a shelf to change what’s on it." if UiKeys.device == "touch" else "Drag anything to move it. Click a shelf to change what’s on it."
		tip.lay()
		tip.visible = true
		tip.position = Vector2(10, size.y - 30.0 - tip.size.y)


## Your side of the counter: what can be done as a whole on the left, the way on at the right.
func _rail(s: Save, wide_: float) -> void:
	var r := UiRail.new()
	add_child(r)
	r.position = Vector2(0, 0)
	var held := moving()
	var f := _fixture(sel.get("uid", NOWHERE)) if sel else null
	if held:
		_ticket(r, "Turn", "turn", "spin", func() -> void: act("spin"))
		_ticket(r, "Never mind", "back", "cancel", func() -> void: act("cancel"))
	elif sel and sel.get("swap", false):
		_ticket(r, "Back", "back", "back", _no_swap)
	elif sel:
		_ticket(r, "Back", "back", "back", _go_tab.bind(tab))
		if f:
			_ticket(r, "Move", "carry", "move", func() -> void: act("move", {"uid": f.uid}))
			_ticket(r, "Turn", "turn", "turn", func() -> void: act("turn", {"uid": f.uid}))
			_ticket(r, "Put away", "", "store", func() -> void: act("store", {"uid": f.uid}))
			_ticket(r, "Sell for %s" % Ui.euro(Data.FIXTURES[f.kind].price), "", "sell", func() -> void: act("sell", {"uid": f.uid}))
	elif drawer:
		_ticket(r, "Back", "back", "back", _go_tab.bind(tab))
		_undo(r)
	else:
		var o := _ticket(r, "Order", "turn", "order", func() -> void: act("order"))
		if _short(s) and not s.ordered:
			o.look = "need"
		_ticket(r, "Notes", "notes", "notes", func() -> void: act("notes"))
		_ticket(r, "Menu", "back", "menu", func() -> void: act("menu"))
		_undo(r)
	var gap := Control.new()
	gap.size_flags_horizontal = SIZE_EXPAND_FILL
	gap.mouse_filter = MOUSE_FILTER_IGNORE
	r.add_child(gap)
	if held:
		var m: Dictionary = data.moving
		var words := "Put it here for %s" % Ui.euro(Data.FIXTURES[m.kind].price) if m.uid < 0 and not m.get("stored", false) else "Put it here"
		_go = _ticket(r, words, "act", "place", _land)
		_go.disabled = m.get("why", "") != ""
	else:
		_go = _ticket(r, "To the shop", "open", "open", _open_up)
		_go.focus_entered.connect(func() -> void: _slip.info = {})
	_go.look = "go"
	_go.role = "strong"
	if sel and r.get_combined_minimum_size().x > wide_ + 2.0:
		# Too many for one row. Back is the way on from here.
		_go.visible = false
	if f and r.get_combined_minimum_size().x > wide_ + 2.0:
		var up := UiRail.new()
		add_child(up)
		for id: String in ["store", "sell"]:
			var t := UiScreen._named(r, id)
			r.remove_child(t)
			up.add(t)
		up.size = Vector2(wide_ + 2.0, up.get_combined_minimum_size().y)
		up.position = Vector2(0, size.y - r.get_combined_minimum_size().y - up.size.y)
	r.size = Vector2(wide_ + 2.0, r.get_combined_minimum_size().y)
	r.position = Vector2(0, size.y - r.size.y)


func _undo(r: UiRail) -> void:
	if data.get("undo", 0):
		_ticket(r, "Undo", "carry", "undo", func() -> void: act("undo"))


func _ticket(r: UiRail, words: String, key: String, id: String, then: Callable) -> UiTicket:
	var t: UiTicket = r.add(UiTicket.new(words, then))
	t.key = key
	t.named(id)
	return t


## What gets your hand first: who is coming tonight, else the first thing on the shelves, else the way on.
func first() -> Control:
	if moving():
		return _go if not _go.disabled else UiScreen._named(self, "spin")
	if not sel and not drawer and tab == "shelves":
		for id: String in ["errands", "borrow"]:
			var right := UiScreen._named(_scroll, id)
			if right:
				return right
	if sel:
		var here := UiScreen._named(_scroll, "swap.%d" % sel.index) if not sel.get("swap", false) else null
		var any := here if here else _first_good(_scroll, "p.")
		return any if any else UiScreen._named(self, "move" if UiScreen._named(self, "move") else "back")
	var due := UiScreen._named(_scroll, "due")
	return due if due else _next_good()


## What was under your hand may have gone out: the next thing of its kind is where it was.
func hand_on(name_: String) -> void:
	# Asked for a moment ago, and the day has been left since.
	if not is_inside_tree():
		return
	var at := UiScreen._named(self, name_)
	if at and at.get_focus_mode_with_override() != FOCUS_NONE:
		at.grab_focus()
	elif sel and first():
		first().grab_focus()
	elif name_.contains(".") and _next_good():
		_next_good().grab_focus()
	else:
		super(name_)


func _next_good() -> Control:
	var good := _first_good(_scroll)
	return good if good else _go


static func _first_good(n: Node, called := "") -> Control:
	for c in n.get_children():
		if c is UiGood and not c.shut and not c.still and str(c.get_meta("spot")).begins_with(called):
			return c
		var f := _first_good(c, called)
		if f:
			return f
	return null


# ------------------------------------------------------------- the pieces the pages are made of

func _head(col: VBoxContainer, words: String, sub := "") -> void:
	var t := UiWords.new(words, "strong", Ui.LIGHT)
	t.lead = 1.0
	col.add_child(t)
	if sub:
		# Odete is saying so herself, with an arrow that needs the room.
		var told := _tour != null and _tour.step != "over"
		var u := UiWords.new("" if told else sub, "tiny", Ui.MINT, wide() - 44.0)
		u.size_flags_horizontal = SIZE_EXPAND_FILL
		if told:
			u.custom_minimum_size.y = 14.0
		col.add_child(u)


## Something standing on a shelf. `price` below zero is no price at all.
func _good(on: UiShelf, id: String, words: String, picture: Variant, note: String, look: String, info: Dictionary, then: Callable, price := -1.0) -> UiGood:
	var s: Save = data.save
	var g := UiGood.new(words, picture)
	g.note = note
	g.look = look
	g.dear = price >= 0.0 and s.money < price
	if g.dear:
		info = info.duplicate()
		info.sum = "It costs %s. There is %s in the till." % [Ui.euro(price), Ui.euro2(s.money)]
		info.warn = true
	g.info = info
	g.named(id)
	g.told.connect(func(d: Dictionary) -> void: _slip.info = d)
	g.chosen.connect(func() -> void:
		if g.dear:
			_refuse()
		elif then.is_valid():
			then.call())
	on.add(g)
	return g


## There is not enough in the till.
func _refuse() -> void:
	Ui.cue("ui_no")
	_till.refuse()


func _fixture(uid: int) -> Placed:
	for f in (data.save as Save).fixtures:
		if f.uid == uid:
			return f
	return null


## The middle of a larger picture, at its own size.
static func crop(name_: String, to: Vector2) -> Variant:
	var t: Texture2D = UiPhotos.take(name_)
	if not t:
		return null
	var a := AtlasTexture.new()
	a.atlas = t
	var r := to.min(t.get_size())
	a.region = Rect2(((t.get_size() - r) / 2.0).floor(), r)
	return a


# ------------------------------------------------------------- shelves

func _shelves(col: VBoxContainer, s: Save) -> void:
	_wanted(col, s)
	var due := Due.new(s, wide() - INNER)
	due.told.connect(func(d: Dictionary) -> void: _slip.info = d)
	col.add_child(due)
	if s.owed > 0.0:
		var owes := UiWords.new("You owe Odete %s. She takes it back in the mornings." % Ui.euro(s.owed), "tiny", Ui.MINT, wide() - 44.0)
		owes.size_flags_horizontal = SIZE_EXPAND_FILL
		col.add_child(owes)
	_head(col, "On your shelves", "Press one to open its shelf and swap it")
	var b := UiShelf.new(4)
	col.add_child(b)
	for r in Shop.all_slots(s):
		if Shop.is_machine(r.kind):
			continue
		var id := r.state.product
		var name_ := Data.PRODUCTS[id].name if id else "Empty till shelf" if r.kind == "backbar" else "Empty %s" % Data.FIXTURES[r.kind].name.to_lower()
		var g := _good(b, "s.%d.%d" % [r.uid, r.index], name_, "item_" + id if id else "empty", "", "ticket" if id else "behind",
			_about(id, r.kind) if id else {"name": name_, "text": NOTHING_ON_IT}, pick.bind(r.uid, r.index))
		if not id:
			g.tint = Ui.TEAL


## First of all, and in yellow: what somebody will ask for tonight and there is none of, with what each comes to, one
## button that gets it, and what to do about it when the money does not reach.
func _wanted(col: VBoxContainer, s: Save) -> void:
	var todo := Errands.of(s)
	if not todo:
		return
	var t := UiWords.new("Wanted tonight, and you’re out", "strong", Color("#ffd98a"))
	t.lead = 1.0
	col.add_child(t)
	# The way out comes before the list, or a long one would push it off the page.
	var can := Errands.afford(s)
	var lends := Daytime.lends(s)
	var sum := 0.0
	for e in todo:
		sum += e.cost
	if can.n:
		var words := _get_words(todo[0]) if todo.size() == 1 else "Get both" if can.n == 2 and todo.size() == 2 else "Get all %d" % todo.size() if can.n == todo.size() else "Get %d of them" % can.n
		_wide_ticket(col, words, Ui.euro(can.cost) if can.cost else "", "errands", "need", func() -> void: act("put_right", {"ids": todo.map(func(e: Dictionary) -> String: return e.id)}),
			{"text": "What they’ll ask for tonight, with a place for it. The van brings the boxes when you go in.", "sum": "There is %s in the till." % Ui.euro2(s.money)})
		# What the sum is for, where it cannot be missed.
		if can.n == todo.size():
			var what := UiWords.new(Errands.in_words(todo), "small", Ui.LIGHT, wide() - 44.0)
			what.size_flags_horizontal = SIZE_EXPAND_FILL
			what.name = "ErrandsSay"
			col.add_child(what)
	if can.n < todo.size() and sum > s.money + 0.001:
		var short := Daytime.need(s) - s.money if lends else sum - s.money
		var say := UiWords.new("You’re %s short for tonight. %s" % [Ui.euro(snappedf(short, 0.01)),
			"Odete can lend it to you." if lends >= short - 0.001 else "Odete can lend you some of it." if lends else "Send back a box of something they don’t want, or tell them you don’t have it."], "small", Ui.LIGHT, wide() - 44.0)
		say.size_flags_horizontal = SIZE_EXPAND_FILL
		col.add_child(say)
		if lends:
			_wide_ticket(col, "Borrow from Odete", "+" + Ui.euro(lends), "borrow", "mint", func() -> void: act("borrow"),
				{"text": "She takes it back in the mornings, a bit at a time, and never your last.", "sum": "No interest. Don’t tell anyone."})
	var a := UiShelf.new(3)
	col.add_child(a)
	for e in todo:
		var p := Data.PRODUCTS[e.id]
		var parts: Array[String] = []
		if e.holder:
			parts.append("%s to keep it in, %s" % [_a(Data.FIXTURES[e.holder].name), Ui.euro(e.place)] if e.holder in ["fridge", "freezer"] else "%s, %s" % [_a(Data.FIXTURES[e.holder].name), Ui.euro(e.place)])
		if e.box:
			parts.append("a box of %d, %s" % [Stockroom.BOX, Ui.euro(e.box)])
		var info := {"name": p.name, "text": "You need %s." % " and ".join(parts) if parts else "There is some behind the curtain. It only has to go out.", "sum": "It sells for %s." % Ui.euro(p.price)}
		if e.instead:
			info.text += " It goes where the %s is now." % Data.PRODUCTS[e.instead].name.to_lower()
		if not e.room:
			info = {"name": p.name, "text": "Needs %s, and there is no room for one. Move or sell something first." % _a(Data.FIXTURES[e.holder].name), "warn": true}
		var g := _good(a, "m." + e.id, p.name, "item_" + e.id, Ui.euro(e.cost) if e.cost else "Put it out", "need", info, act.bind("put_right", {"ids": [e.id]}), e.cost if e.room and e.cost else -1.0)
		g.shut = not e.room


## For a single thing the button says what is bought, so that nobody gets a fridge who wanted a sandwich.
static func _get_words(e: Dictionary) -> String:
	if e.holder:
		var what := Data.FIXTURES[e.holder].name.to_lower()
		return "Buy %s and a box of it" % _a(what) if e.box else "Buy %s for it" % _a(what)
	return "Order a box of it" if e.box else "Put it out"


static func _a(what: String) -> String:
	what = what.to_lower()
	return ("an " if what[0] in ["a", "e", "i", "o", "u"] else "a ") + what


## A button as wide as the shelf.
func _wide_ticket(col: VBoxContainer, words: String, price: String, id: String, look: String, then: Callable, info: Dictionary) -> UiTicket:
	var t := UiTicket.new(words, then)
	t.price = price
	t.look = look
	t.sound = ""
	t.size_flags_horizontal = SIZE_EXPAND_FILL
	t.named(id)
	Ui.say(t, "%s, %s" % [words, price] if price else words, info.text)
	t.focus_entered.connect(func() -> void: _slip.info = info)
	col.add_child(t)
	return t


## "3 of 5 left", or where more of it is.
func _left(r: SlotRef) -> String:
	var s: Save = data.save
	if r.state.qty > 0 or not s.finite:
		return "%d of %d left" % [r.state.qty, Shop.cap_of(s, r.kind)]
	var more := Stockroom.has(s, r.state.product)
	return "%d at the back" % more if more else "%d ordered" % s.ordered[r.state.product] if s.ordered.get(r.state.product, 0) else "None left"


## What there is to say about something for sale, kept in this kind of place.
func _about(id: String, kind: String) -> Dictionary:
	var p := Data.PRODUCTS[id]
	return {"name": p.name, "text": p.blurb, "sum": "Costs %s, sells for %s. Holds %d." % [Ui.euro(p.cost), Ui.euro(p.price), Shop.cap_of(data.save, kind)]}


# ------------------------------------------------------------- one fitting

## Opens one place: from the list, or because it was clicked in the shop.
func pick(uid: int, index := 0) -> void:
	sel = {"uid": uid, "index": index}
	drawer = ""
	sure = false
	data.erase("say")
	_top = 0
	_aim_first = true
	Ui.cue("ui_tab")
	_make()
	act("select", {"uid": uid, "index": index})


## Nothing in particular was clicked in the shop.
func unpick() -> void:
	if sel or drawer:
		_go_tab(tab)


## False if it is not there any more.
func _one(col: VBoxContainer, s: Save) -> bool:
	var uid: int = sel.uid
	var f := _fixture(uid)
	if uid >= 0 and not f:
		sel = {}
		return false
	var head := Head.new(wide() - INNER)
	head.picture = UiPhotos.fixture(f.kind) if f else UiPhotos.take("upgrade_backbar_1")
	head.title = Data.FIXTURES[f.kind].name if f else "Shelf behind the till"
	head.words = Data.FIXTURES[f.kind].blurb if f else "An arm’s length from the counter. The best place for whatever sells most."
	# In the largest letters what stands on it and its buttons come first.
	if Ui.text_size == 2 and not (f and Shop.is_machine(f.kind)):
		head.words = ""
	head.lay()
	col.add_child(head)
	if f and Shop.is_machine(f.kind):
		return true
	var slots: Array[SlotRef] = []
	for r in Shop.all_slots(s):
		if r.uid == uid:
			slots.append(r)
	if not slots:
		return true
	sel.index = mini(sel.index, slots.size() - 1)
	_head(col, {"fridge": "In this fridge now", "freezer": "In this freezer now"}.get(f.kind if f else "", "On this shelf now"))
	# Each with its own button below it, and no more than three beside each other.
	var row := 2 if slots.size() in [2, 4] else mini(3, slots.size())
	for from in range(0, slots.size(), row):
		var both := VBoxContainer.new()
		both.mouse_filter = MOUSE_FILTER_IGNORE
		both.add_theme_constant_override("separation", 6)
		col.add_child(both)
		var a := UiShelf.new(row)
		both.add_child(a)
		var b := Buttons.new(row)
		both.add_child(b)
		var here := slots.slice(from, from + row)
		for r: SlotRef in here:
			_place(a, b, r, floorf((wide() - INNER) / row))
		if s.finite and here.any(func(r: SlotRef) -> bool: return r.state.product and Stockroom.spare(s, r.state.product) > 0):
			var back := Buttons.new(row)
			both.add_child(back)
			for r: SlotRef in here:
				_give_back(back, r.state.product, r.index, floorf((wide() - INNER) / row))
	if not _slip.usual.get("warn", false):
		var now := slots[sel.index].state.product
		_slip.usual = _about(now, slots[sel.index].kind) if now else {"text": NOTHING_ON_IT}
	return true


## One place: what stands there, how much of it is left, and the button that puts something else there.
func _place(on: UiShelf, below: Buttons, r: SlotRef, room: float) -> void:
	var id := r.state.product
	var about := _about(id, r.kind) if id else {"name": "An empty place", "text": NOTHING_ON_IT}
	var name_ := Data.PRODUCTS[id].name if id else "Empty"
	var g := _good(on, "place.%d" % r.index, name_, "item_" + id if id else "empty", _left(r) if id else "", "ticket" if id else "behind", about, Callable())
	g.still = true
	if not id:
		g.tint = Ui.TEAL
	var words: Array[String] = ["Replace"]
	if not id:
		words = ["Put something here", "Put one here", "Fill it"]
		while words.size() > 1 and Ui.face("label").wide(words[0]) + 12.0 > room:
			words.pop_front()
	var t := UiTicket.new(words[0], func() -> void:
		sel = {"uid": r.uid, "index": r.index, "swap": true}
		_top = 0
		_aim_first = true
		Ui.cue("ui_tab")
		_make()
		act("select", {"uid": r.uid, "index": r.index}))
	t.align = 1
	t.look = "ticket" if id else "need"
	t.sound = ""
	t.named("swap.%d" % r.index)
	Ui.say(t, "%s: %s" % [words[0], name_], g.note)
	t.focus_entered.connect(func() -> void: _slip.info = about)
	g.chosen.connect(t.grab_focus)
	below.add_child(t)


## Some of it can go back to the supplier for a little less than it cost: a way out for whoever has spent everything.
func _give_back(below: Buttons, id: String, index: int, room: float) -> void:
	var s: Save = data.save
	var n := Stockroom.spare(s, id) if id else 0
	if not n:
		var none := Control.new()
		none.mouse_filter = MOUSE_FILTER_IGNORE
		below.add_child(none)
		return
	var sum := Ui.euro(Stockroom.worth(s, id))
	var words: Array[String] = ["Send a box back, +%s" % sum, "Send back, +%s" % sum, "Back, +%s" % sum, "+%s" % sum]
	while words.size() > 1 and Ui.face("label").wide(words[0]) + 12.0 > room:
		words.pop_front()
	var t := UiTicket.new(words[0], func() -> void: act("send_back", {"id": id}))
	t.align = 1
	t.look = "behind"
	t.sound = ""
	t.named("back.%d" % index)
	var have: int = Stockroom.has(s, id) + Stockroom.shelves(s, id).out
	var info := {"name": "Send %d back" % n, "text": "To the supplier, for %s. You have %d, and what’s behind the curtain goes first." % [sum, have],
		"sum": "They cost you %s." % Ui.euro(n * Data.PRODUCTS[id].cost)}
	Ui.say(t, "Send %d of %s back for %s" % [n, Data.PRODUCTS[id].name, sum], info.text)
	t.focus_entered.connect(func() -> void: _slip.info = info)
	below.add_child(t)


## What could stand in one place instead of what is there. False if the place is not there any more.
func _swap(col: VBoxContainer, s: Save) -> bool:
	for r in Shop.all_slots(s):
		if r.uid == sel.uid and r.index == sel.index:
			var now := r.state.product
			var need := Shop.wanted_by(s.night, s.finite)
			var yellow := _only_here(s, r) or Data.PRODUCT_IDS.any(func(id: String) -> bool: return need.has(id) and not Shop.is_stocked(s, id) and Shop.keeps_in(r.kind, id))
			_head(col, "Instead of %s" % Data.PRODUCTS[now].name if now else "What goes here",
				"Yellow: wanted tonight" if yellow else "All they’ll want from here is out already")
			_range(col, s, r)
			return true
	sel = {}
	return false


## What stands in this place will be asked for tonight, and is out nowhere else.
static func _only_here(s: Save, at: SlotRef) -> bool:
	var id := at.state.product
	return id != "" and Shop.wanted_by(s.night, s.finite).has(id) and Shop.all_slots(s).all(func(r: SlotRef) -> bool: return r.state.product != id or r.uid == at.uid and r.index == at.index)


## Nothing is changed: back to the shelf.
func _no_swap() -> void:
	sel.erase("swap")
	_top = 0
	_aim_first = true
	Ui.cue("ui_tab")
	_make()


## This goes there now, or "" for nothing at all.
func _put(at: SlotRef, id: String) -> void:
	sel.erase("swap")
	_top = 0
	_aim_first = true
	act("assign", {"uid": at.uid, "index": at.index, "id": id})


## Everything that could stand in one place: what stands there now, what is needed, what is not out, the rest, and nothing.
func _range(col: VBoxContainer, s: Save, at: SlotRef) -> void:
	var need := Shop.wanted_by(s.night, s.finite)
	var ranks: Array[Array] = [[], [], []]
	for id in Data.PRODUCT_IDS:
		if Data.PRODUCTS[id].night <= s.night and id != at.state.product and Shop.keeps_in(at.kind, id):
			var out := Shop.is_stocked(s, id)
			ranks[0 if need.has(id) and not out else 1 if not out else 2].append(id)
	var a := UiShelf.new(3)
	col.add_child(a)
	var now := at.state.product
	if now:
		var wanted := _only_here(s, at)
		var about := _about(now, at.kind)
		if wanted:
			about.text = "They’ll ask for this tonight, and it’s out nowhere else. " + about.text
		_good(a, "keep", Data.PRODUCTS[now].name, "item_" + now, "Wanted. Keep it" if wanted else "Keep it", "need" if wanted else "mint", about, _no_swap)
	for k in 3:
		for id: String in ranks[k]:
			var note := "Wanted" if k == 0 else "Sells itself" if k == 1 and Data.IMPULSE.has(id) else "Already out" if k == 2 else ""
			_good(a, "p." + id, Data.PRODUCTS[id].name, "item_" + id, note, ["need", "ticket", "behind"][k], _about(id, at.kind), _put.bind(at, id))
	if now:
		_good(a, "p.none", "Nothing", "empty", "Leave it empty", "behind", {"name": "Nothing", "text": "What’s left of it goes behind the curtain." if s.finite else "What’s left of it goes back."}, _put.bind(at, "")).tint = Ui.TEAL


# ------------------------------------------------------------- things to buy

func _fittings(col: VBoxContainer, s: Save) -> void:
	if s.stored:
		_head(col, "In the stockroom", "Yours already. Nothing to pay")
		var b := UiShelf.new(3)
		col.add_child(b)
		for k: String in s.stored:
			var g := _good(b, "k." + k, Data.FIXTURES[k].name, UiPhotos.fixture(k), "Put out", "mint", {"name": Data.FIXTURES[k].name, "text": Data.FIXTURES[k].blurb},
				func() -> void: act("fetch", {"kind": k}))
			g.room = Vector2(56, 38)
			if s.stored[k] > 1:
				g.count = "×%d" % s.stored[k]
	for part: Array in [["fittings", "To put things on", ""], ["decor", "To make it nicer", "Better tips, and a few of them do something"], ["floor", "To lay on the floor", "You can walk on these, and stand things on them"]]:
		_head(col, part[1], part[2])
		var a := UiShelf.new(3)
		col.add_child(a)
		var now: Array[String] = []
		var later: Array[String] = []
		for k: String in Data.FIXTURES:
			if Data.FIXTURES[k].group == part[0]:
				(now if Data.FIXTURES[k].night <= s.night else later).append(k)
		later.sort_custom(func(p: String, q: String) -> bool: return Data.FIXTURES[p].night < Data.FIXTURES[q].night)
		for k in now + later:
			var f := Data.FIXTURES[k]
			var have := s.fixtures.filter(func(q: Placed) -> bool: return q.kind == k).size()
			var yet := f.night <= s.night
			var g := _good(a, "f." + k, f.name, UiPhotos.fixture(k), Ui.euro(f.price) if yet else "Night %d" % f.night, "ticket",
				{"name": f.name, "text": f.blurb + (" You have %s." % ("one" if have == 1 else str(have)) if have else "")},
				func() -> void: act("buy", {"kind": k}), f.price if yet else -1.0)
			g.room = Vector2(56, 38)
			g.shut = not yet
			if have:
				g.count = "×%d" % have


func _kit(col: VBoxContainer, s: Save) -> void:
	for part: Array in [["floor", "The floor"], ["kit", "Tools"], ["building", "The building"]]:
		_head(col, part[1])
		var a := UiShelf.new(3)
		col.add_child(a)
		for id in Data.UPGRADE_IDS:
			var u := Data.UPGRADES[id]
			if u.group != part[0]:
				continue
			var lv: int = s.up.get(id, 0)
			var done := lv >= u.steps.size()
			var step := u.steps[mini(lv, u.steps.size() - 1)]
			var yet := not done and step.night <= s.night
			var g := _good(a, "u." + id, step.name, UiPhotos.take("upgrade_%s_%d" % [id, mini(lv, u.steps.size() - 1) + 1]),
				"Yours" if done else Ui.euro(step.price) if yet else "Night %d" % step.night, "mint" if done else "ticket",
				{"name": step.name, "text": "As good as it gets." if done else step.blurb},
				func() -> void: act("upgrade", {"id": id}), step.price if yet else -1.0)
			g.room = Vector2(56, 38)
			g.shut = not yet and not done
			g.owned = done


# ------------------------------------------------------------- how it looks

func _look(col: VBoxContainer, s: Save) -> void:
	var st := s.style
	var tier: int = s.up.get("floor", 0)
	_head(col, "Small things", "Each has its own place. All of them help with the tips")
	var h := UiShelf.new(3)
	col.add_child(h)
	for hook: String in Data.HOOKS:
		var id: String = s.hung.get(hook, "")
		var behind := hook.begins_with("poster_") and int(hook) < s.backbar.size()
		var name_: String = Data.HOOKS[hook].name
		var g := _good(h, "h." + hook, Data.DECOR[id].name if id else ["Window side", "Middle", "Clock side"][int(hook)] if hook.begins_with("poster_") else name_, _small(id, hook), "",
			"mint" if id else "ticket", {"name": name_, "text": "There’s a shelf there now." if behind else Data.DECOR[id].blurb if id else "As it was when you came."}, _open_drawer.bind("hook." + hook))
		g.room = Vector2(56, 34)
		g.shut = behind
	_head(col, "Floor")
	var a := UiShelf.new(4)
	col.add_child(a)
	for f in Data.FLOORS:
		var ok := f.tier <= tier
		var on := f.kind == st.floor
		var g := _good(a, "fl." + f.kind, f.name, crop("floor_%s_%d" % [f.kind, st.floor_pal if on else 0], Vector2(46, 26)), "", "mint" if on else "ticket",
			{"name": f.name, "text": "" if ok else FLOOR_NEEDS[f.tier] + "."}, Callable())
		g.shut = not ok
		if not ok:
			g.info.warn = true
			g.refused.connect(_refuse)
		else:
			g.chosen.connect(func() -> void: act("style", {"floor": f.kind, "floor_pal": 0}))
	var floor_ := Data.FLOORS[_index(Data.FLOORS, st.floor)]
	_pals(col, "fp", floor_.pals, floor_.pal_names, st.floor_pal, func(i: int) -> void: act("style", {"floor_pal": i}))
	_head(col, "Walls")
	var b := UiShelf.new(4)
	col.add_child(b)
	for w in Data.WALLS:
		var on := w.kind == st.wall
		_good(b, "w." + w.kind, w.name, crop("wall_%s_%d" % [w.kind, st.wall_pal if on else 0], Vector2(46, 40)), "", "mint" if on else "ticket", {"name": w.name},
			func() -> void: act("style", {"wall": w.kind, "wall_pal": 0})).room = Vector2(56, 42)
	var wall := Data.WALLS[_index(Data.WALLS, st.wall)]
	_pals(col, "wp", wall.pals, wall.pal_names, st.wall_pal, func(i: int) -> void: act("style", {"wall_pal": i}))
	_head(col, "Counter")
	_dots(col, "c", Data.COUNTERS, st.counter, func(c: String) -> void: act("style", {"counter": c}))
	_head(col, "Sign outside")
	var sign_ := UiWheels.new(st.sign, true, "BAY 4")
	sign_.named("sign")
	sign_.ink = Color(st.sign_color)
	var leave := func() -> void:
		var to := sign_.value.strip_edges().to_upper()
		if not to:
			to = "BAY 4"
		if to != st.sign:
			act.call_deferred("sign", {"text": to})
	sign_.done.connect(leave)
	sign_.focus_exited.connect(leave)
	col.add_child(sign_)
	_dots(col, "sc", Data.SIGNS, st.sign_color, func(c: String) -> void: act("style", {"sign_color": c}))


func _open_drawer(which: String) -> void:
	drawer = which
	data.erase("say")
	_top = 0
	_aim_first = true
	Ui.cue("ui_tab")
	_make()


## A photograph of something small, or of what its place looked like.
static func _small(id: String, hook: String) -> Variant:
	var t: Texture2D = UiPhotos.take("decor_" + (id if id else "no_" + hook))
	return t if t else "empty"


## Everything that could hang or stand in one place.
func _hook(col: VBoxContainer, s: Save, hook: String) -> void:
	_head(col, Data.HOOKS[hook].name)
	var a := UiShelf.new(3)
	col.add_child(a)
	var here: String = s.hung.get(hook, "")
	var was := _good(a, "d.none" if here else "here", "As it was", _small("", hook), "" if here else "Here now", "ticket" if here else "mint", {"name": "As it was", "text": "What was there when you came."},
		func() -> void: act("hang", {"hook": hook, "id": ""}))
	was.room = Vector2(56, 42)
	var later: Array[String] = []
	var now: Array[String] = []
	for id: String in Data.DECOR:
		var d := Data.DECOR[id]
		if d.takes != Data.HOOKS[hook].takes or d.has and not Daytime.has_decor(s, id):
			continue
		(now if d.night <= s.night or Daytime.has_decor(s, id) else later).append(id)
	for id in now + later:
		var d := Data.DECOR[id]
		var mine := Daytime.has_decor(s, id)
		var yet := now.has(id)
		var note := "Here now" if here == id else "Yours" if mine else Ui.euro(d.price) if yet else "Night %d" % d.night
		var g := _good(a, "here" if here == id else "d." + id, d.name, _small(id, hook), note, "mint" if here == id else "behind" if mine else "ticket", {"name": d.name, "text": d.blurb},
			func() -> void: act("hang", {"hook": hook, "id": id}), d.price if yet and not mine else -1.0)
		g.room = Vector2(56, 42)
		g.shut = not yet
		g.owned = here == id


# ------------------------------------------------------------- the clerk

## What there is to change, each with what it is now.
func _you(col: VBoxContainer, s: Save) -> void:
	_head(col, "Apron", "All the floor has ever shown of you")
	_dots(col, "a", Data.APRONS, s.style.apron, func(c: String) -> void: act("style", {"apron": c}))
	if not Wardrobe.parts():
		return
	_head(col, "Skin")
	_dye(col, "skin", s)
	_head(col, "Everything else")
	var a := UiShelf.new(3)
	col.add_child(a)
	for part: String in Wardrobe.parts():
		var p: Dictionary = Wardrobe.parts()[part]
		var id := Wardrobe.worn(s, part)
		var g := _good(a, "w." + part, p.name, _worn(part, id), "", "ticket", {"name": p.name, "text": p.of[id].name + "."}, _open_drawer.bind("part." + part))
		g.room = Vector2(56, 42)


static func _worn(part: String, id: String) -> Variant:
	var t: Texture2D = UiPhotos.take("look_%s_%s" % [part, id])
	return t if t else "empty"


func _dye(col: VBoxContainer, part: String, s: Save) -> void:
	var of: Array[String] = []
	of.assign(Wardrobe.colours(part))
	if of:
		_dots(col, "y." + part, of, Wardrobe.colour(s, part), func(c: String) -> void: act("dye", {"part": part, "colour": c}))


func _part(col: VBoxContainer, s: Save, part: String) -> void:
	var p: Dictionary = Wardrobe.parts()[part]
	_head(col, p.name)
	_dye(col, part, s)
	var a := UiShelf.new(3)
	col.add_child(a)
	var on := Wardrobe.worn(s, part)
	for later: bool in [false, true]:
		for id: String in p.of:
			var it: Dictionary = p.of[id]
			var mine := Wardrobe.owns(s, part, id)
			var yet: bool = mine or it.get("night", 1) <= s.night
			if yet == later:
				continue
			var note := "On" if id == on else "Yours" if mine and it.get("price", 0) else "" if mine else Ui.euro(it.price) if yet else "Night %d" % it.night
			var g := _good(a, "here" if id == on else "v." + id, it.name, _worn(part, id), note, "mint" if id == on else "behind" if mine and it.get("price", 0) else "ticket", {"name": it.name, "text": it.get("blurb", "")},
				func() -> void: act("wear", {"part": part, "id": id}), float(it.price) if yet and not mine else -1.0)
			g.room = Vector2(56, 42)
			g.shut = not yet
			g.owned = id == on


static func _index(of: Array, kind: String) -> int:
	for i in of.size():
		if of[i].kind == kind:
			return i
	return 0


## What the paint is for, for whoever has the samples read out.
const PAINT := {"fp": "Floor", "wp": "Walls", "c": "Counter", "a": "Apron", "sc": "Sign outside"}


func _pals(col: VBoxContainer, id: String, pals: Array, names: Array, now: int, then: Callable) -> void:
	var r := UiRail.new()
	r.gap = 3.0
	r.side = 3.0
	col.add_child(r)
	for i in pals.size():
		var c: Array[Color] = []
		for h: String in (pals[i] as Array).slice(0, 3):
			c.append(Color(h))
		var t: UiSample = r.add(UiSample.new(c, then.bind(i)))
		t.least = 44.0
		t.button_pressed = i == now
		t.named("%s.%d" % [id, i])
		_named_colour(t, names[i], PAINT[id])


func _dots(col: VBoxContainer, id: String, of: Array[String], now: String, then: Callable) -> void:
	var r := UiRail.new()
	r.gap = 1.0
	r.side = 2.0
	col.add_child(r)
	for i in of.size():
		var t: UiSample = r.add(UiSample.new([Color(of[i])] as Array[Color], then.bind(of[i])))
		t.least = 22.0
		t.button_pressed = of[i] == now
		t.named("%s.%d" % [id, i])
		_named_colour(t, Data.COLOUR_NAMES.get(of[i], "") if not id.begins_with("y.") else Wardrobe.colour_name(of[i]), PAINT.get(id, id.trim_prefix("y.").capitalize()))


## What a colour is called is printed on the slip, with what it is for.
func _named_colour(t: UiSample, name_: String, what: String) -> void:
	Ui.say(t, "%s, %s" % [what, name_.to_lower()])
	t.focus_entered.connect(func() -> void: _slip.info = {"name": name_, "text": what + "."})
	t.mouse_entered.connect(func() -> void: _slip.info = {"name": name_, "text": what + "."})


# ------------------------------------------------------------- moving things about

func _moving(col: VBoxContainer, _s: Save) -> void:
	var m: Dictionary = data.moving
	var f := Data.FIXTURES[m.kind]
	var why: String = m.get("why", "")
	var head := Head.new(wide() - INNER)
	head.picture = UiPhotos.fixture(m.kind)
	head.title = f.name
	head.words = "%s." % WHY[why] if why else "Drag it where you want it." if UiKeys.device == "touch" else "Move it with the mouse or the arrow keys."
	head.warn = why != ""
	head.lay()
	col.add_child(head)
	_slip.usual = {"name": f.name, "text": f.blurb}


func _land() -> void:
	if data.moving.get("why", ""):
		Ui.cue("ui_no")
	else:
		act("place")


# ------------------------------------------------------------- the way on

func _delivery() -> Dictionary:
	var s: Save = data.save
	var miss := Shop.missing_stock(s)
	var out := Stockroom.gone(s)
	if sure and out:
		return {"text": "There is no %s left anywhere, and none ordered. Press again to go in without." % _and(out), "warn": true}
	if sure and miss:
		var what := Data.PRODUCTS[miss[0]].name.to_lower() if miss.size() == 1 else "%d things" % miss.size()
		return {"text": "People will ask for %s you haven’t got out. Press again to go in without." % what, "warn": true}
	var low := _short(s)
	if low:
		return {"text": "Running low on %s. Order more before you go in." % _and(low), "warn": not s.ordered}
	if s.ordered:
		var n := _boxes(s.ordered)
		return {"text": "%s ordered. The van brings %s when you go in." % ["One box is" if n == 1 else "%d boxes are" % n, "it" if n == 1 else "them"]}
	return {"text": "There is enough of everything, on the shelves or behind the curtain."}


## What its shelf could not be filled with, even with everything that is behind the curtain or on its way.
static func _short(s: Save) -> Array[String]:
	var out: Array[String] = []
	for id in Stockroom.sold(s):
		var q := Stockroom.shelves(s, id)
		if q.room and q.out + Stockroom.has(s, id) + s.ordered.get(id, 0) < mini(q.room, 5):
			out.append(id)
	return out


static func _boxes(of: Dictionary) -> int:
	var n := 0
	for id: String in of:
		n += of[id]
	return ceili(n / float(Stockroom.BOX))


## "water, socks and 2 more"
static func _and(ids: Array[String]) -> String:
	var names := ids.map(func(id: String) -> String: return Data.PRODUCTS[id].name.to_lower())
	if names.size() > 3:
		return "%s, %s and %d more" % [names[0], names[1], names.size() - 2]
	return names[0] if names.size() == 1 else "%s and %s" % [", ".join(names.slice(0, -1)), names[-1]]


func _open_up() -> void:
	if _tour and _tour.going():
		# They have found the way in by themselves.
		_tour.stop()
	if (Shop.missing_stock(data.save) or Stockroom.gone(data.save)) and not sure:
		sure = true
		Ui.cue("ui_no")
		data.erase("say")
		_slip.say = {}
		_slip.usual = _delivery()
		_slip.info = {}
		_go.grab_focus()
		return
	act("open_up")


func _go_tab(t: String) -> void:
	var back_to := "w." + drawer.get_slice(".", 1) if drawer.begins_with("part.") else "h." + drawer.get_slice(".", 1) if drawer else ""
	sel = {}
	drawer = ""
	sure = false
	data.erase("say")
	tab = t
	_top = 0
	Ui.cue("ui_tab")
	_make()
	if back_to and t == tab:
		hand_on.call_deferred(back_to)
	act("select", {"uid": NOWHERE, "index": 0})
	act("tab", {"tab": tab})


func press(a: String) -> bool:
	if a == "aside" and _tour and _tour.going():
		_tour.stop()
		return true
	if moving():
		match a:
			"up", "down", "left", "right":
				act("step", {"x": int(a == "right") - int(a == "left"), "z": int(a == "down") - int(a == "up")})
			"turn", "next":
				act("spin")
			"act", "open":
				_land()
			"back", "pause":
				act("cancel")
		return true
	match a:
		"back":
			if sel.get("swap", false):
				_no_swap()
			elif sel or drawer:
				_go_tab(tab)
			else:
				act("menu")
		"pause":
			act("menu")
		"notes":
			act("notes")
		"open":
			if not _go.visible:
				_go_tab(tab)
			_open_up()
		"next", "prev":
			var i := 0
			for k in TABS.size():
				if TABS[k][0] == tab:
					i = k
			_aim_first = true
			_go_tab(TABS[posmod(i + (1 if a == "next" else -1), TABS.size())][0])
		"turn", "carry":
			if a == "carry" and not sel and data.get("undo", 0):
				act("undo")
				return true
			if a == "turn" and tab == "you" and not sel:
				act("spin")
				return true
			if not sel and a == "turn":
				act("order")
				return true
			if not sel or sel.get("swap", false) or not _fixture(sel.uid):
				return false
			act("turn" if a == "turn" else "move", {"uid": sel.uid})
		_:
			return false
	return true


# ------------------------------------------------------------- what is printed and pinned

class Buttons:
	extends Container
	## As many to a row, and as wide, as the things on the shelf above them.
	var columns := 2

	func _init(n: int) -> void:
		columns = n
		mouse_filter = MOUSE_FILTER_IGNORE
		size_flags_horizontal = SIZE_EXPAND_FILL

	func _get_minimum_size() -> Vector2:
		var h := 0.0
		for c: Control in get_children():
			h = maxf(h, c.get_combined_minimum_size().y)
		return Vector2(columns * 30.0, h + 3.0)

	func _notification(what: int) -> void:
		if what == NOTIFICATION_SORT_CHILDREN:
			var w := floorf((size.x - 2.0 * (columns - 1)) / columns)
			for i in get_child_count():
				fit_child_in_rect(get_child(i), Rect2(i * (w + 2.0) + 1.0, 1.0, w - 2.0, size.y - 3.0))


class Slip:
	extends Control
	## What the till has to say about whatever is under your hand.
	## {name, text, sum, warn}. The first of these three that has anything in it is printed.
	var say := {}:
		set(v):
			say = v
			queue_redraw()
	var info := {}:
		set(v):
			info = v
			say = {}
			queue_redraw()
	var usual := {}:
		set(v):
			usual = v
			queue_redraw()

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	static func high() -> float:
		return 17.0 + Ui.face("strong").line + Ui.face("small").line * 2.0 + Ui.face("label").line

	func _draw() -> void:
		Ui.paper(self, Rect2(Vector2.ZERO, size), true, false)
		var d := say if say else info if info else usual
		if not d:
			return
		var warn: bool = d.get("warn", false)
		var x := 10.0
		var w := size.x - 20.0
		var y := 10.0
		if d.get("name"):
			Ui.text(self, "strong", Vector2(x, y), Ui.fit("strong", d.name, w), Ui.TEXT)
			y += Ui.face("strong").line + 1.0
		if d.get("text"):
			# On its own a sentence can be as large as anything else one reads.
			var alone: bool = not d.get("name") and not d.get("sum")
			var red: bool = warn and not d.get("sum")
			if red and alone:
				draw_rect(Rect2(x, y, 11, 11), Ui.RED)
				Ui.text(self, "label", Vector2(x, y + 1.0), "!", Color.WHITE, 1, 12)
				x += 17.0
				w -= 17.0
			var i := UiInk.lay(d.text, "read" if alone else "small", w)
			i.draw(self, Vector2(x, y + 1.0), Ui.RED if red else Ui.TEXT)
			y += i.size.y + 6.0
		if d.get("sum"):
			Ui.text(self, Ui.fitting(["small", "tiny"], d.sum, w), Vector2(x, y), d.sum, Ui.RED if warn else Ui.SOFT)


class Due:
	extends Control
	## Who is on tonight's buses, printed and pinned to the back of the bay.
	signal told(info: Dictionary)
	var _who: Array[Dictionary] = []
	var _known: Dictionary[String, bool] = {}
	var _a: UiInk
	var _b: UiInk
	var _wide := 0.0

	func _init(s: Save, w: float) -> void:
		focus_mode = FOCUS_ALL
		set_meta("spot", "due")
		_wide = w
		var f := Daytime.forecast(s)
		_who = f.who
		for q in _who:
			_known[q.species] = s.met.has(q.species) or s.burned.has(q.species)
		var wrong := Night.allowed_slips(f.people + f.on_foot)
		_a = UiInk.lay("[b]%d buses, %d people.[/b] More on foot." % [f.buses.size(), f.people], "read", w - 18.0)
		_b = UiInk.lay("Bonus of %s each if nobody goes without, you hand over at most %d wrong %s, and the floor is %d%% clean at dawn." % [
			Ui.euro(Night.goal_pay(s.night)), wrong, "thing" if wrong == 1 else "things", roundi(Night.CLEAN_NOW * 100.0)], "small", w - 18.0)
		custom_minimum_size = Vector2(w, 12.0 + _a.size.y + 8.0 + 30.0 + Ui.face("tiny").line + 6.0 + _b.size.y + 17.0)
		Ui.say(self, "%d buses, %d people" % [f.buses.size(), f.people])

	## There is nothing to do with it but read on.
	func push() -> void:
		var to := find_valid_focus_neighbor(SIDE_BOTTOM)
		if to:
			to.grab_focus()
			Ui.cue("ui_move")

	func _ready() -> void:
		focus_exited.connect(queue_redraw)
		mouse_entered.connect(func() -> void:
			if not has_focus():
				grab_focus()
				Ui.cue("ui_move"))
		focus_entered.connect(func() -> void:
			queue_redraw()
			var all: Array[String] = []
			for q in _who:
				all.append("%s ×%d" % [Data.SPECIES[q.species].name if _known[q.species] else "Somebody new", q.n])
			told.emit({"text": ", ".join(all) + "."}))

	func _draw() -> void:
		var w := minf(size.x, _wide)
		Ui.paper(self, Rect2(0, 0, w, size.y), true, true)
		if has_focus():
			for q: Rect2 in [Rect2(-1, 3, 2, size.y - 6.0), Rect2(w - 1.0, 3, 2, size.y - 6.0)]:
				draw_rect(q, Ui.ORANGE)
		var y := 11.0
		_a.draw(self, Vector2(9, y), Ui.TEXT)
		y += _a.size.y + 8.0
		# They stand as they will stand at the stop: in a line, as close as it has to be.
		var step := minf(36.0, floorf((w - 18.0 - 32.0) / maxf(1.0, _who.size() - 1.0)))
		var x := 9.0
		for q in _who:
			Ui.stand(self, UiPhotos.or_piece("face_" + q.species, "nobody_face") if _known[q.species] else UiPhotos.shape(q.species, true), Rect2(x, y, 30, 30))
			x += step
		Ui.dashes(self, Vector2(9, y + 31.0), w - 18.0)
		x = 9.0
		for q in _who:
			Ui.text(self, "tiny", Vector2(x, y + 35.0), "×%d" % q.n, Ui.TEXT, 1, 30)
			x += step
		_b.draw(self, Vector2(9, y + 36.0 + Ui.face("tiny").line + 4.0), Ui.SOFT)


class Head:
	extends Control
	## A picture of one thing in a niche, its name, and a sentence about it.
	var picture: Variant
	var title := ""
	var words := ""
	var warn := false
	var _wide := 0.0
	var _ink: UiInk

	func _init(w: float) -> void:
		_wide = w
		mouse_filter = MOUSE_FILTER_IGNORE

	func lay() -> void:
		_ink = UiInk.lay(words, "read", _wide - 60.0)
		custom_minimum_size = Vector2(_wide, maxf(46.0, Ui.face("strong").line + 6.0 + _ink.size.y + 4.0))

	func _draw() -> void:
		draw_rect(Rect2(0, 0, 52, 46), Color("#0a1918"))
		draw_rect(Rect2(1, 1, 50, 44), Color("#24504c"))
		Ui.nine(self, "shelf", Rect2(1, 41, 50, 4))
		Ui.stand(self, picture, Rect2(3, 2, 46, 39))
		Ui.text(self, "strong", Vector2(60, 2), Ui.fit("strong", title, _wide - 60.0), Ui.LIGHT)
		_ink.draw(self, Vector2(60, Ui.face("strong").line + 7.0), Ui.RED_LIGHT if warn else Ui.MINT)
