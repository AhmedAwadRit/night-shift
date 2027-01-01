class_name UiCards
extends UiScreen
## The rack of time cards by the staff door. Each is somebody's shifts so far; an empty one is waiting for whoever comes
## next. Taking one is clocking on.
##
## In: cards (SaveIo.list()), mode: "load", or "new" to choose where a new game goes. now: the place being played, if any.
## Out: take {slot} for either, erase {slot}, back.

const CARD := Vector2(112, 206)

var _at := 1


func _init() -> void:
	super()
	veil = 0.72


func build() -> void:
	var all: Array = data.cards
	var gap := minf(8.0, floorf((size.x - 24.0 - CARD.x * all.size()) / maxf(1.0, all.size() - 1.0)))
	var wide := CARD.x * all.size() + gap * (all.size() - 1)
	var x := floorf((size.x - wide) / 2.0)
	var y := floorf((floor_y() - CARD.y) / 2.0) + 10.0
	var head := UiWords.new("Where should this one go?" if data.get("mode", "load") == "new" else "Load game", "head", Ui.LIGHT)
	add_child(head)
	head.position = Vector2(x + 2.0, y - 30.0)
	var rack := Control.new()
	rack.mouse_filter = MOUSE_FILTER_IGNORE
	rack.draw.connect(func() -> void: Ui.nine(rack, "rail_lip", Rect2(0, 0, wide + 16.0, 9)))
	for c: Variant in all:
		var card := Card.new()
		card.of = c
		card.fresh = data.get("mode", "load") == "new"
		Ui.say(card, "Card %d" % c.slot, _said(c))
		card.named("slot.%d" % c.slot)
		card.pressed.connect(func() -> void: _take(c))
		card.focus_entered.connect(func() -> void:
			_at = c.slot
			_buttons())
		add_child(card)
		card.position = Vector2(x, y)
		card.size = CARD
		x += CARD.x + gap
	add_child(rack)
	rack.position = Vector2(floorf((size.x - wide) / 2.0) - 8.0, y + CARD.y - 12.0)
	var r := foot()
	r.name = "Foot"
	_buttons()


## Everybody there is to get to know.
static func all() -> int:
	return Data.SPECIES_IDS.size() - 1 + Data.NEWCOMERS.size()


static func _said(c: Variant) -> String:
	if c.state == "empty":
		return "Nobody yet"
	if c.state == "damaged" or c.state == "newer":
		return c.problem
	return "Night %d, %s, %d of %d known" % [c.night, Ui.euro2(c.money), c.met, all()]


func _of(slot: int) -> Variant:
	for c: Variant in data.cards:
		if c.slot == slot:
			return c
	return null


func _can(c: Variant) -> bool:
	return c.state != "newer" if data.get("mode", "load") == "new" else c.state == "good" or c.state == "backup"


func _take(c: Variant) -> void:
	if not _can(c):
		Ui.cue("ui_no")
		return
	Ui.cue("ui_clock_in")
	act("take", {"slot": c.slot, "state": c.state})


## What can be done with the card under your hand.
func _buttons() -> void:
	var r: UiRail = get_node_or_null("Foot")
	if not r:
		return
	for q in r.get_children():
		r.remove_child(q)
		q.queue_free()
	var c: Variant = _of(_at)
	var back_ := UiTicket.new("Back", back)
	back_.key = "back"
	back_.focus_mode = FOCUS_NONE
	r.add(back_)
	if c.state != "empty" and c.state != "newer":
		var e := UiTicket.new("Tear it up", func() -> void: act("erase", {"slot": c.slot}))
		e.key = "turn"
		e.focus_mode = FOCUS_NONE
		r.add(e)
	var t := UiTicket.new("Clock on" if data.get("mode", "load") == "load" else "Start the first night", func() -> void: _take(c))
	t.key = "act"
	t.role = "strong"
	t.look = "go"
	t.sound = ""
	t.disabled = not _can(c)
	t.focus_mode = FOCUS_NONE
	r.add(t)


func first() -> Control:
	var want: int = data.get("now", 0)
	if not want:
		for c: Variant in data.cards:
			if (c.state == "empty") == (data.get("mode", "load") == "new") and _can(c):
				want = c.slot
				break
	return UiScreen._named(self, "slot.%d" % (want if want else 1))


func press(a: String) -> bool:
	if a == "turn":
		var c: Variant = _of(_at)
		if c.state != "empty" and c.state != "newer":
			act("erase", {"slot": c.slot})
		return true
	return super(a)


class Card:
	extends BaseButton
	var of: Variant
	var fresh := false

	func _init() -> void:
		focus_mode = FOCUS_ALL
		Ui.press(self)

	func named(id: String) -> void:
		set_meta("spot", id)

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
		var up := 8.0 if mine else 0.0
		var b := Rect2(0, -up, size.x, size.y)
		var usable: bool = of.state == "good" or of.state == "backup" or (fresh and of.state != "newer")
		Ui.nine(self, "card", b, Color.WHITE if usable else Color(0.78, 0.76, 0.72))
		if mine:
			for q: Rect2 in [Rect2(b.position - Vector2.ONE, Vector2(b.size.x - 3, 2)), Rect2(b.position - Vector2.ONE, Vector2(2, b.size.y)), Rect2(b.end.x - 1, b.position.y + 4, 2, b.size.y - 5)]:
				draw_rect(q, Ui.ORANGE)
			# Round the notch.
			for i in 5:
				draw_rect(Rect2(b.end.x - 5.0 + i, b.position.y - 1.0 + i, 2, 2), Ui.ORANGE)
		var ink := Color("#3a2f1c")
		var soft := Color("#6a583a") if usable else Color("#4f4128")
		var w := size.x - 16.0
		var y := b.position.y + 10.0
		# The top of the card: whose it is.
		Ui.text(self, "tiny", Vector2(8, y), "Card %d" % of.slot, soft)
		if of.saved:
			Ui.text(self, "tiny", Vector2(8, y), _day(of.saved), soft, 2, w)
		y += 12.0
		draw_rect(Rect2(8, y, w, 1), soft)
		y += 7.0
		if of.state == "empty":
			Ui.text(self, "label", Vector2(8, y + 40.0), "Nobody yet", soft, 1, w)
			_lines(y + 66.0, w, floori((b.end.y - 84.0 - y) / 11.0) + 1)
			return
		if of.state == "damaged" or of.state == "newer":
			UiInk.lay(of.problem, "small", w).draw(self, Vector2(8, y + 6.0), Color("#5e1a15"))
			return
		Ui.text(self, "head", Vector2(8, y), "Night %d" % of.night, ink)
		y += 22.0
		Ui.text(self, "strong", Vector2(8, y), Ui.euro2(of.money), Ui.green())
		y += 19.0
		# The name on the badge, once there is one to read.
		if of.name:
			Ui.text(self, "label", Vector2(8, y), of.name, ink)
		else:
			draw_rect(Rect2(8, y + 9.0, w, 1), soft)
		y += 17.0
		# A box for each regular: a dot once you have served them, full once they have given something back.
		Ui.text(self, "tiny", Vector2(8, y), "%d of %d known" % [of.met, UiCards.all()], soft)
		y += Ui.face("tiny").cap + 5.0
		for i in 8:
			var at := Vector2(8.0 + i * 12.0, y)
			draw_rect(Rect2(at, Vector2(9, 9)), soft)
			draw_rect(Rect2(at + Vector2.ONE, Vector2(7, 7)), Color("#f0dfb4"))
			if i < of.found:
				draw_rect(Rect2(at + Vector2.ONE, Vector2(7, 7)), Ui.TEAL)
			elif i < of.met:
				draw_rect(Rect2(at + Vector2(3, 3), Vector2(3, 3)), soft)
		y += 16.0
		if of.ended:
			Ui.text(self, "tiny", Vector2(8, y), "Stayed" if of.ended == "stayed" else "Went home", ink)
		elif of.minutes >= 0.0:
			var long := "%d h %02d min worked" % [int(of.minutes / 60.0), int(of.minutes) % 60]
			for s: String in [long] if Ui.face("tiny").wide(long) <= w else [long.trim_suffix(" worked"), "worked"]:
				Ui.text(self, "tiny", Vector2(8, y), s, soft)
				y += Ui.face("tiny").line
			y -= Ui.face("tiny").line
		y += 12.0
		if of.state == "backup" and of.problem:
			var i := UiInk.lay(of.problem, "tiny", w)
			i.draw(self, Vector2(8, y), Color("#7c2620"))
			y += i.size.y + 6.0
		# Lines for the shifts still to come, down to the rack.
		y += 6.0
		_lines(y, w, maxi(0, floori((b.end.y - 18.0 - y) / 11.0) + 1))

	func _lines(y: float, w: float, n: int) -> void:
		for i in n:
			draw_rect(Rect2(8, y + i * 11.0, w, 1), Color("#cfb87e"))

	## 30 Dec. The months a card is stamped with.
	static func _day(s: String) -> String:
		var p := s.split("T")[0].split("-")
		if p.size() < 3:
			return ""
		return "%d %s" % [int(p[2]), ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][clampi(int(p[1]) - 1, 0, 11)]]
