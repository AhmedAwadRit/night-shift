class_name UiChange
extends UiScreen
## The till. Somebody has put money down; the drawer comes out towards you, and you count what they get back into the
## rubber tray. What it costs and what they gave stands on the till. What they are owed stands nowhere: that is the work.
## Until there is a calculator beside the till. It knows.
##
## In: bill {price, given, pieces, due}, who (what to call them, or nothing), line (what they say), first (show how),
## calculator (there is one).
## Out: done {back}, back (left as it is, the money stays on the counter).
## Mouse and touch: press what you want in the tray, press it there to take it back. Keys: 1 to 6 for what is in the
## drawer, Backspace takes the last one back, the action key gives. Pad: choose and press, X gives, Y takes one back.

const PIECES: Array[float] = [0.5, 1.0, 2.0, 5.0, 10.0, 20.0]
const ART := {0.5: "coin_50", 1.0: "coin_1", 2.0: "coin_2", 5.0: "note_5", 10.0: "note_10", 20.0: "note_20"}
const WORDS := {0.5: "50c", 1.0: "€1", 2.0: "€2", 5.0: "€5", 10.0: "€10", 20.0: "€20"}
const SAID := {0.5: "50 cents", 1.0: "One euro", 2.0: "Two euros", 5.0: "Five euros", 10.0: "Ten euros", 20.0: "Twenty euros"}
const CUP := Vector2(56, 52)
const WELL := Vector2(74, 52)
const DRAWER := 426.0
const HALF := 262.0
const TRAY := 86.0
## So many of each fit in the tray without lying on top of one another.
const NOTES := 5
const COINS := 15
const FLIES := 0.13
const QUICK := 0.3

## What lies in the tray: {value, slot}, in the order it was put there.
var mine: Array[Dictionary] = []
var _floor: Control
var _in_tray: Control
var _cups: Dictionary[float, Cup] = {}
var _give: UiTicket
var _sum: Tab
var _said: UiSlip
var _hint: UiHint
var _way: UiWay
var _tray := Rect2()
var _t := 0.0
## Giving nothing back is asked about once, or a key pressed twice would do it.
var _sure := false
var _gone := false


func _init() -> void:
	super()
	veil = 0.34


func sum() -> float:
	var s := 0.0
	for m in mine:
		s += m.value
	return s


# ------------------------------------------------------------- putting it up

func build() -> void:
	var bill: Dictionary = data.bill
	var mid := floorf(size.x / 2.0)
	var r := foot()
	_ticket(r, "Leave it", "back", "back", back)
	_ticket(r, "Take one back", "backspace", "undo", _last_back)
	_give = _ticket(r, "", "act", "give", _hand_over)
	_give.role = "strong"
	_give.sound = ""
	_give.align = 1
	_give.least = [126.0, 148.0, 186.0][Ui.text_size]
	for t: UiTicket in r.get_children():
		t.focus_entered.connect(_caps)
		t.focus_exited.connect(_caps)
	_floor = Control.new()
	_floor.mouse_filter = MOUSE_FILTER_IGNORE
	_floor.size = size
	add_child(_floor)
	move_child(_floor, 0)
	var top := floor_y() - 87.0
	var counter := Counter.new()
	counter.position = Vector2(0, top - 118.0)
	counter.size = Vector2(size.x, 118.0)
	counter.under = size.y - top + 130.0
	_floor.add_child(counter)
	# What they put down lies on the bare counter, where they left it.
	var left := mid - HALF
	_floor.add_child(Tab.new(Vector2(left, counter.position.y + 6.0), "%s gave" % data.get("who") if data.get("who") and data.get("who") != Data.SPECIES.person.name else "They gave"))
	_tray = Rect2(mid + 2.0, counter.position.y + 22.0, HALF - 2.0, TRAY)
	var used := {}
	var coins: bool = bill.pieces.all(func(v: float) -> bool: return v < 5.0)
	for v: float in bill.pieces:
		var p := Piece.new(v)
		p.focus_mode = FOCUS_NONE
		p.mouse_filter = MOUSE_FILTER_IGNORE
		p.position = Vector2(left - (122.0 if coins else 0.0), _tray.position.y) + _place(v, _free(v, used), 7)
		_floor.add_child(p)
	counter.trays.append(Rect2(_tray.position - counter.position, _tray.size))
	_sum = Tab.new(Vector2(_tray.position.x, counter.position.y + 6.0), "You give")
	_floor.add_child(_sum)
	_in_tray = Control.new()
	_in_tray.mouse_filter = MOUSE_FILTER_IGNORE
	_in_tray.size = size
	_floor.add_child(_in_tray)
	for m in mine:
		_lay(m)
	var drawer := Drawer.new()
	drawer.size = Vector2(DRAWER, 90.0)
	drawer.position = Vector2(mid - DRAWER / 2.0, top)
	_floor.add_child(drawer)
	_cups.clear()
	var x := 8.0
	for i in PIECES.size():
		var c := Cup.new(PIECES[i], i + 1)
		_cups[PIECES[i]] = c
		c.position = Vector2(x, 6)
		c.size = (CUP if PIECES[i] < 5.0 else WELL) + Vector2(0, 24)
		x += c.size.x + 4.0
		c.wanted.connect(_put.bind(PIECES[i]))
		c.touched.connect(_to_give)
		drawer.add_child(c)
	var till := Till.new(bill.price, bill.given)
	till.corner = Vector2(mid + HALF, counter.position.y + 6.0)
	_floor.add_child(till)
	_floor.move_child(till, 1)
	if data.get("calculator", false):
		var sums := Calculator.new(bill.due)
		sums.corner = Vector2(till.corner.x - till.size.x - 5.0, till.corner.y + 2.0)
		_floor.add_child(sums)
		_floor.move_child(sums, 2)
	_said = null
	if data.get("line"):
		var s := UiSlip.new()
		_said = s
		add_child(s)
		s.say(data.line, "pay", "", true)
		if _built:
			s.printed = 1e6
		s.position = Vector2(left, counter.position.y - 7.0 - s.size.y)
		left = s.position.y
	else:
		left = counter.position.y
	if data.get("first", false):
		_hint = UiHint.new()
		_hint.size.x = [190.0, 222.0, 262.0][Ui.text_size]
		add_child(_hint)
		_hint.set_meta("foot", left - 5.0)
		_way = UiWay.new()
		add_child(_way)
	else:
		_hint = null
		_way = null
	_caps()
	_count()
	if not _built:
		_t = 0.0
		Ui.cue("till_open")
		Ui.shove(_floor, Vector2(0, 130), 0.16, 6)


func _ticket(r: UiRail, words: String, key: String, id: String, then: Callable) -> UiTicket:
	var t: UiTicket = r.add(UiTicket.new(words, then))
	t.key = key
	t.named(id)
	return t


## With keys the numbers are quickest, so the action key is left to what ends it. A pad has to choose first.
func first() -> Control:
	return _cups[1.0] if UiKeys.pads() else _give


## The ticket says what really gives: the action key does only while the hand is on it.
func _caps() -> void:
	if is_instance_valid(_give) and _give.is_inside_tree():
		var k := "act" if _give.has_focus() or not (UiKeys.pads() or _hand_in_drawer()) else "turn"
		if _give.key != k:
			_give.key = k


func _hand_in_drawer() -> bool:
	var f := get_viewport().gui_get_focus_owner()
	return f is Cup or f is Piece


## After the mouse has pressed something the action key gives again.
func _to_give() -> void:
	if not UiKeys.pads() and is_instance_valid(_give):
		_give.grab_focus()


# ------------------------------------------------------------- where things lie

func _free(v: float, used: Dictionary) -> int:
	var i := 0
	while used.has("%s%d" % ["n" if v >= 5.0 else "c", i]):
		i += 1
	used["%s%d" % ["n" if v >= 5.0 else "c", i]] = true
	return i


## Notes overlap with their figures showing, coins lie in rows beside them. Never quite straight.
static func _place(v: float, slot: int, luck: int) -> Vector2:
	var off := Vector2(posmod(slot * 5 + luck, 3) - 1, posmod(slot * 7 + luck, 3) - 1)
	if v >= 5.0:
		return Vector2(8 + slot * 13, 7 + (slot % 3) * 13 + (slot / 3) * 5) + off
	var s := Ui.size_of(ART[v])
	return (Vector2(140 + (slot % 5) * 24, 17 + (slot / 5) * 26) - s / 2.0).floor() + off


func _lay(m: Dictionary) -> Piece:
	var p := Piece.new(m.value)
	p.position = _tray.position + _place(m.value, m.slot, 3)
	p.set_meta("m", m)
	p.named("p%s.%d" % ["n" if m.value >= 5.0 else "c", m.slot])
	p.wanted.connect(_take.bind(p))
	p.touched.connect(_to_give)
	_in_tray.add_child(p)
	# The one put down last lies on top, and notes never cover a coin.
	if m.value >= 5.0:
		var at := 0
		for c in _in_tray.get_children():
			if c is Piece and c != p and c.value >= 5.0 and not c.leaving:
				at = c.get_index() + 1
		_in_tray.move_child(p, at)
	return p


func _put(v: float) -> void:
	if _gone:
		return
	var used := {}
	var n := 0
	for m in mine:
		used["%s%d" % ["n" if m.value >= 5.0 else "c", m.slot]] = true
		if (m.value >= 5.0) == (v >= 5.0):
			n += 1
	if n >= (NOTES if v >= 5.0 else COINS):
		Ui.cue("ui_no")
		return
	var m := {"value": v, "slot": _free(v, used)}
	mine.append(m)
	var cup := _cups[v]
	cup.lift()
	Ui.cue("coin_hand" if v < 5.0 else "pick_paper")
	var p := _lay(m)
	p.fly(cup.global_position_in(_in_tray) - p.size / 2.0, func() -> void:
		Ui.cue("coin_counter" if v < 5.0 else "put_paper")
		if v < 5.0:
			for c in _in_tray.get_children():
				if c is Piece and c != p and c.value < 5.0:
					c.hop())
	_count()


func _take(p: Piece) -> void:
	if _gone or p.leaving:
		return
	var m: Dictionary = p.get_meta("m")
	mine.erase(m)
	p.leaving = true
	p.focus_mode = FOCUS_NONE
	p.mouse_filter = MOUSE_FILTER_IGNORE
	Ui.cue("coin_hand" if p.value < 5.0 else "pick_paper")
	var had := p.has_focus()
	p.away(_cups[p.value].global_position_in(_in_tray) - p.size / 2.0)
	if had:
		var next := _newest()
		if next:
			next.grab_focus()
		else:
			_cups[p.value].grab_focus()
	_count()


func _newest() -> Piece:
	if mine:
		for c in _in_tray.get_children():
			if c is Piece and not c.leaving and is_same(c.get_meta("m"), mine[-1]):
				return c
	return null


func _last_back() -> void:
	var p := _newest()
	if p:
		_take(p)
	else:
		Ui.cue("ui_no")


func _count() -> void:
	_sure = false
	_sum.sum = Ui.euro2(sum())
	_words()
	_lesson()


func _words() -> void:
	_give.look = "go" if mine or data.bill.due == 0.0 and data.get("first", false) else "ticket"
	_give.text = "Give %s" % Ui.euro(sum()) if mine else "Nothing back, sure?" if _sure else "Nothing back"


func _hand_over() -> void:
	if _gone or _t < QUICK and Ui.motion:
		return
	if not mine and not _sure:
		_sure = true
		_t = 0.0
		_words()
		Ui.cue("ui_press")
		return
	_gone = true
	var back_ := sum()
	Ui.cue("coins_in" if mine and mine.any(func(m: Dictionary) -> bool: return m.value < 5.0) else "give_paper" if mine else "ui_press")
	if not Ui.motion:
		act("done", {"back": back_})
		return
	# The tray goes across, the drawer goes in, and only then is it over.
	if _hint:
		_hint.visible = false
		_way.visible = false
	var t := create_tween()
	t.tween_method(func(k: float) -> void: _in_tray.position.y = -floorf(5.0 * k) / 5.0 * 46.0, 0.0, 1.0, 0.12)
	t.tween_callback(func() -> void: Ui.cue("till_shut"))
	t.tween_method(func(k: float) -> void: _floor.position.y = floorf(5.0 * k) / 5.0 * 130.0, 0.0, 1.0, 0.11)
	t.tween_callback(func() -> void: act("done", {"back": back_}))


# ------------------------------------------------------------- keys

func press(action: String) -> bool:
	match action:
		"turn":
			_give.push()
			return true
		"carry":
			_last_back()
			return true
	return super(action)


func wants(e: InputEvent) -> bool:
	if not (e is InputEventKey) or not e.pressed or e.echo:
		return false
	var k: int = e.physical_keycode if e.physical_keycode else e.keycode
	if k == KEY_BACKSPACE or k == KEY_DELETE:
		_last_back()
		return true
	for first_: int in [KEY_1, KEY_KP_1]:
		if k >= first_ and k < first_ + PIECES.size():
			_cups[PIECES[k - first_]].wanted.emit()
			return true
	return false


## Pressing beside it is a slip of the hand. Nobody walks away from a till by missing a coin.
func _gui_input(_e: InputEvent) -> void:
	pass


func _process(dt: float) -> void:
	_t += dt
	if _way and not _gone:
		var aim := _aim()
		if aim and _hint.visible:
			_way.show_at(_over(aim), 0, Rect2(Vector2.ZERO, size), dt)
		else:
			_way.visible = false


func _over(c: Control) -> Vector2:
	var at := get_global_transform_with_canvas().affine_inverse() * c.get_global_transform_with_canvas()
	return at * Vector2(c.size.x / 2.0, -2.0)


# ------------------------------------------------------------- the first time

## Which one brings the count to the next round sum, the way it is done at a till: up from the price.
static func next_one(at: float, to: float) -> float:
	var rest := to - at
	if rest <= 0.0:
		return 0.0
	if fmod(at, 1.0) > 0.01 and rest >= 0.5:
		return 0.5
	var five := 5.0 - fmod(at, 5.0)
	var most := minf(rest, five if five < 5.0 else 5.0 if fmod(at, 10.0) > 0.01 else rest)
	for i in range(PIECES.size() - 1, -1, -1):
		if PIECES[i] <= most:
			return PIECES[i]
	return 0.0


func _aim() -> Control:
	var b: Dictionary = data.bill
	var at: float = b.price + sum()
	if at > b.given:
		return _newest()
	return _cups.get(next_one(at, b.given), _give)


func _lesson() -> void:
	if not _hint:
		return
	var b: Dictionary = data.bill
	var at: float = b.price + sum()
	var next := next_one(at, b.given)
	var s := ""
	if at > b.given:
		s = "That’s more than they gave. Take one out again: press it in the tray."
	elif next == 0.0:
		s = "That’s it, %s. Now push it over to them." % Ui.euro(b.given) if mine else "They gave exactly that. Nothing to give back, so push the drawer in."
	else:
		s = "%s makes %s." % [SAID[next], Ui.euro(at + next)]
		if not mine:
			s = "It’s %s and they gave %s. Start at the price and count up until you’re there. %s" % [Ui.euro(b.price), Ui.euro(b.given), s]
	_hint.say(s)
	_hint.position = Vector2(floorf(size.x / 2.0) - HALF, maxf(4.0, float(_hint.get_meta("foot")) - _hint.size.y))
	if _said:
		# With the largest letters there is room for one of them.
		_said.visible = _hint.position.y + _hint.size.y <= _said.position.y


# ------------------------------------------------------------- the things themselves

class Counter:
	extends Control
	var trays: Array[Rect2] = []
	## How far down its front goes, behind the drawer.
	var under := 0.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func _draw() -> void:
		Ui.tile(self, "back", Rect2(0, size.y, size.x, under))
		draw_rect(Rect2(0, size.y, size.x, 5), Color(Ui.NIGHT, 0.6))
		Ui.tile(self, "counter", Rect2(Vector2.ZERO, size))
		draw_rect(Rect2(0, 0, size.x, 1), Ui.INK)
		draw_rect(Rect2(0, 1, size.x, 1), Color("#a9c4bb"))
		draw_rect(Rect2(0, size.y - 8.0, size.x, 1), Color("#a9c4bb"))
		draw_rect(Rect2(0, size.y - 7.0, size.x, 7), Color("#31504b"))
		draw_rect(Rect2(0, size.y - 1.0, size.x, 1), Ui.INK)
		for t in trays:
			draw_rect(Rect2(t.position + Vector2(2, t.size.y), Vector2(t.size.x - 2.0, 2)), Color(Ui.NIGHT, 0.4))
			Ui.nine(self, "tray", t)
			Ui.tile(self, "ribs", t.grow(-4.0))


class Tab:
	extends Control
	## A small paper label: whose money this is, and for yours how much it comes to.
	var words := ""
	var sum := "":
		set(v):
			sum = v
			_fit()

	func _init(at: Vector2, w: String) -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		position = at
		words = w
		_fit()

	func _fit() -> void:
		var w := Ui.face("tiny").wide(words) + 10.0
		if sum:
			w += Ui.face("strong").wide(sum) + 6.0
		size = Vector2(ceilf(w), maxf(15.0, Ui.face("strong").cap + 7.0))
		Ui.say(self, " ".join([words, sum]).strip_edges())
		queue_redraw()

	func _draw() -> void:
		Ui.nine(self, "ticket", Rect2(Vector2.ZERO, size))
		Ui.text(self, "tiny", Vector2(5, floorf((size.y - Ui.face("tiny").cap) / 2.0)), words, Ui.SOFT if sum else Ui.TEXT)
		if sum:
			Ui.text(self, "strong", Vector2(0, floorf((size.y - Ui.face("strong").cap) / 2.0)), sum, Ui.TEXT, 2, size.x - 5.0)


class Till:
	extends Control
	## What it costs and what they gave, in the till's own green.
	var _lamps := UiLamps.new(100, 31, Color("#0b1b14"))
	var _a := 0.0
	var _b := 0.0
	## Where its lower right corner stands.
	var corner := Vector2.ZERO

	func _init(price: float, given: float) -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		_a = price
		_b = given
		add_child(_lamps)
		_lamps.position = Vector2(8, 9)
		Ui.say(self, "Price %s, given %s" % [Ui.euro2(price), Ui.euro2(given)])

	func _ready() -> void:
		_lamps.fit()
		size = (_lamps.size + Vector2(16, 18)).ceil()
		position = corner - size
		_lamps.clear()
		for row: Array in [["PRICE", _a, 1, UiTill.DIM], ["GIVEN", _b, 17, UiTill.GREEN]]:
			_lamps.write(row[0], 2, row[2] + 5, row[3])
			var s := "%.2f" % row[1]
			_lamps.write_big(s, 98 - UiLamps.big_wide(s), row[2], row[3])
		_lamps.turn(not Ui.motion)

	func _draw() -> void:
		Ui.nine(self, "case_till", Rect2(Vector2.ZERO, size))


class Calculator:
	extends Control
	## A desk calculator, bought by day. What they get back stands in its window.
	const WINDOW := Color("#a9bd8f")
	const INK := Color("#1d2b1c")
	const WORDS := "Give back"
	var _due := ""
	var corner := Vector2.ZERO:
		set(v):
			corner = v
			position = corner - size

	func _init(due: float) -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		_due = Ui.euro2(due)
		size = Vector2(maxf(84.0, maxf(Ui.face("tiny").wide(WORDS), Ui.face("head").wide(_due)) + 22.0), _high() + 36.0)
		Ui.say(self, "Calculator: give back %s" % _due)

	func _high() -> float:
		return Ui.face("tiny").cap + Ui.face("head").cap + 13.0

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		draw_rect(Rect2(3, size.y - 3.0, size.x - 2.0, 5), Color(Ui.NIGHT, 0.45))
		draw_rect(r, Ui.INK)
		draw_rect(r.grow(-1.0), Color("#d8cfb2"))
		draw_rect(Rect2(1, 1, size.x - 2.0, 1), Color("#f0e9d2"))
		draw_rect(Rect2(1, size.y - 4.0, size.x - 2.0, 3), Color("#a79d7f"))
		var w := Rect2(5, 5, size.x - 10.0, _high())
		draw_rect(w, Ui.INK)
		draw_rect(w.grow(-1.0), WINDOW)
		draw_rect(Rect2(w.position + Vector2.ONE, Vector2(w.size.x - 2.0, 1)), Color("#7f9268"))
		Ui.text(self, "tiny", Vector2(w.position.x + 5.0, w.position.y + 4.0), WORDS, INK)
		Ui.text(self, "head", Vector2(w.position.x, w.end.y - Ui.face("head").cap - 4.0), _due, INK, 2, w.size.x - 5.0)
		# Four by three, and the one that gets the answer is the orange one.
		var top := w.end.y + 4.0
		var step := Vector2(floorf((size.x - 10.0 + 2.0) / 4.0), 8)
		for y in 3:
			for x in 4:
				var at := Vector2(5.0 + x * step.x, top + y * step.y)
				var k := Color("#e4572e") if x == 3 and y == 2 else Color("#7c8480") if x == 3 else Color("#3a4340")
				draw_rect(Rect2(at, step - Vector2(2, 2)), Ui.INK)
				draw_rect(Rect2(at, step - Vector2(3, 3)), k)


class Drawer:
	extends Control
	func _init() -> void:
		mouse_filter = MOUSE_FILTER_STOP

	func _draw() -> void:
		draw_rect(Rect2(3, -2, size.x - 6.0, 2), Color(Ui.NIGHT, 0.55))
		Ui.nine(self, "drawer", Rect2(Vector2.ZERO, size))
		Ui.nine(self, "drawer_lip", Rect2(0, 60, size.x, size.y - 60.0))


## Something that is pressed with the mouse without the hand going there, or with a key where the hand is.
class Thing:
	extends BaseButton
	signal wanted
	signal touched
	var value := 0.0

	func _init(v: float) -> void:
		value = v
		focus_mode = FOCUS_ALL
		action_mode = ACTION_MODE_BUTTON_PRESS
		Ui.press(self)
		focus_entered.connect(queue_redraw)
		focus_exited.connect(queue_redraw)
		mouse_entered.connect(func() -> void:
			queue_redraw()
			touched.emit())
		mouse_exited.connect(queue_redraw)
		pressed.connect(func() -> void:
			wanted.emit()
			touched.emit())

	func named(id: String) -> void:
		set_meta("spot", id)

	func push() -> void:
		wanted.emit()


class Cup:
	extends Thing
	## One compartment of the drawer with what is in it, and its ticket in the front.
	var no := 1
	var _out := 0.0

	func _init(v: float, n: int) -> void:
		super(v)
		no = n
		named("m.%d" % n)
		Ui.say(self, SAID[v], "Key %d" % n)

	func _room() -> Vector2:
		return Vector2(size.x, size.y - 24.0)

	## Where the topmost one lies, in somebody else's pixels.
	func global_position_in(on: Control) -> Vector2:
		return on.get_global_transform().affine_inverse() * (get_global_transform() * Vector2(size.x / 2.0, _room().y * 0.45))

	## One has just gone out of it.
	func lift() -> void:
		_out = 0.1
		queue_redraw()

	func _process(dt: float) -> void:
		if _out > 0.0:
			_out -= dt
			if _out <= 0.0:
				queue_redraw()

	func _draw() -> void:
		var mine := has_focus()
		var near := mine or is_hovered()
		var r := _room()
		Ui.nine(self, "cup_your" if near else "cup", Rect2(Vector2.ZERO, r))
		var art: String = ART[value]
		var s := Ui.size_of(art)
		var up := 2.0 if near and _out <= 0.0 else 0.0
		if value < 5.0:
			# Thrown in, not stacked: the same heap every time, the last one on top in the middle.
			for p: Array in [[-13, -11], [0, -13], [13, -10], [-15, 2], [14, 3], [-7, 9], [8, 10], [-2, 3]]:
				_one(art, Vector2(p[0], p[1]) + (r - s) / 2.0, Color(0.74, 0.74, 0.78))
			if _out <= 0.0:
				_one(art, Vector2(1, -2.0 - up) + (r - s) / 2.0)
		else:
			var at := ((r - s) / 2.0).floor() + Vector2(0, 1)
			for i in 4:
				_one(art, at + Vector2(i % 2, 6 - i * 2), Color(0.66, 0.66, 0.7) if i < 3 else Color(0.9, 0.9, 0.9))
			if _out <= 0.0:
				_one(art, at - Vector2(0, 1.0 + up))
			Ui.piece(self, "clip", Vector2(floorf(r.x * 0.66), -3.0 - up * 2.0 - (6.0 if _out > 0.0 else 0.0)))
		var t := Rect2(1, r.y + 3.0, size.x - 2.0, 20)
		Ui.nine(self, "ticket_your" if mine else "ticket_hot" if near else "ticket", t)
		var cap := UiKeys.cap_for(KEY_0 + no) if UiKeys.device == "keys" else {}
		var w := Ui.face("label").wide(WORDS[value])
		var x := floorf(t.position.x + (t.size.x - w - (UiKeys.wide(cap) + 4.0 if cap else 0.0)) / 2.0)
		if cap:
			x += UiKeys.draw(self, cap, Vector2(x, t.position.y + 2.0)) + 4.0
		Ui.text(self, "label", Vector2(x, t.position.y + floorf((t.size.y - Ui.face("label").cap) / 2.0)), WORDS[value], Ui.TEXT)

	func _one(art: String, at: Vector2, tint := Color.WHITE) -> void:
		Ui.piece(self, art, at.floor() + Vector2(1, 2), Color(0, 0, 0, 0.4))
		Ui.piece(self, art, at, tint)


class Piece:
	extends Thing
	## A coin or a note on the counter or in the tray.
	var leaving := false
	var _up := 0.0
	var _hop := 0.0

	func _init(v: float) -> void:
		super(v)
		size = Ui.size_of(ART[v])
		Ui.say(self, SAID[v], "Take it back")

	## Comes in an arc from there, and then lies here.
	func fly(from: Vector2, landed: Callable) -> void:
		var to := position
		if not Ui.motion:
			landed.call()
			return
		position = from.round()
		var t := create_tween()
		t.tween_method(_arc.bind(from, to), 0.0, 1.0, FLIES)
		t.tween_callback(landed)

	func away(to: Vector2) -> void:
		if not Ui.motion:
			queue_free()
			return
		var t := create_tween()
		t.tween_method(_arc.bind(position, to), 0.0, 1.0, FLIES)
		t.tween_callback(queue_free)

	func _arc(k: float, from: Vector2, to: Vector2) -> void:
		k = ceilf(k * 6.0) / 6.0
		_up = roundf(sin(k * PI) * (12.0 if value < 5.0 else 5.0))
		position = from.lerp(to, k).round()
		queue_redraw()

	## A coin has landed beside it.
	func hop() -> void:
		if Ui.motion and _up == 0.0:
			_hop = 0.05
			queue_redraw()

	func _process(dt: float) -> void:
		if _hop > 0.0:
			_hop -= dt
			if _hop <= 0.0:
				queue_redraw()

	func _draw() -> void:
		var up := _up + (1.0 if _hop > 0.0 else 0.0)
		var near := has_focus() or is_hovered() and mouse_filter == MOUSE_FILTER_STOP
		if near:
			up += 2.0
		Ui.piece(self, ART[value], Vector2(1, 2.0 + floorf(up / 3.0)), Color(0, 0, 0, 0.45))
		if has_focus():
			for d: Vector2 in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1), Vector2(-2, 0), Vector2(2, 0), Vector2(0, -2), Vector2(0, 2)]:
				_shade(Vector2(0, -up) + d)
		Ui.piece(self, ART[value], Vector2(0, -up))

	## Its outline in the colour of "your turn": the art is dark at its edge, so it is laid on bright first.
	func _shade(at: Vector2) -> void:
		if value >= 5.0:
			draw_rect(Rect2(at, size), Ui.ORANGE)
		else:
			draw_circle(at + Vector2(size.x / 2.0, size.y / 2.0), size.x / 2.0, Ui.ORANGE)
