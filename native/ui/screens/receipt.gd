class_name UiReceipt
extends UiScreen
## The end of a shift: the till prints the whole night, a line at a time. Any press prints the rest at once. When all of
## it is out, the ticket that locks up comes up in the rail.
##
## In: result (Night.Result), save (Save), and if there is anything to say, met: the species first seen tonight, news:
## what can be bought from today on, by name, and poor: Odete had to put something in the till afterwards, so there was
## nothing in it; paid_back and owed: what she took of her loan this morning, and what is left of it. Where goods are counted it has what they cost on it, and what was left over.
## Out: lock_up.

const LINE := 0.062
const RULE := 0.15

var _roll: Roll
var _till: UiTill
var _go: UiTicket
var _n := 0
var _wait := 0.35
var _up := 0.0
var _paid := 0.0


## The roll is as wide as its lettering needs.
static func wide() -> float:
	return [206.0, 236.0, 288.0][Ui.text_size]


class Roll:
	extends Control
	const SIDE := 9.0
	var rows: Array[Dictionary] = []
	var n := 0
	var torn := false

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	static func high(r: Dictionary) -> float:
		match r.kind:
			"rule":
				return 9.0
			"sign":
				return Ui.face("head").cap + 8.0
			"sum":
				return Ui.face("strong").line + 2.0
			"faces":
				return 33.0
		return Ui.face("label").line

	func printed() -> float:
		var h := 9.0
		for i in n:
			h += high(rows[i])
		return h + 6.0

	func _draw() -> void:
		Ui.paper(self, Rect2(Vector2.ZERO, size), true, torn)
		var y := 11.0
		var w := size.x - SIDE * 2.0
		for i in n:
			var r := rows[i]
			var f := Ui.face("label")
			match r.kind:
				"sign":
					Ui.text(self, "head", Vector2(SIDE, y), r.a, Ui.TEXT, 1, w)
				"mid":
					Ui.text(self, "label", Vector2(SIDE, y), r.a, Ui.TEXT, 1, w)
				"rule":
					Ui.dashes(self, Vector2(SIDE, y + 2.0), w)
				"line":
					Ui.text(self, "label", Vector2(SIDE, y), r.a, Ui.TEXT)
					Ui.text(self, "label", Vector2(SIDE, y), r.b, Ui.TEXT, 2, w)
				"sum":
					Ui.text(self, "strong", Vector2(SIDE, y), r.a, Ui.TEXT)
					Ui.text(self, "strong", Vector2(SIDE, y), r.b, Ui.TEXT, 2, w)
				"goal":
					# A till prints what went wrong in red, and ticks what went right.
					var c: Color = Ui.green() if r.done else Ui.RED
					var s := Ui.size_of("tick" if r.done else "cross")
					Ui.piece(self, "tick" if r.done else "cross", Vector2(SIDE, y + floorf((f.cap - s.y) / 2.0)), c)
					Ui.text(self, "label", Vector2(SIDE + 12.0, y), Ui.fit("label", r.a, w - f.wide(r.b) - 16.0), Ui.TEXT)
					Ui.text(self, "label", Vector2(SIDE, y), r.b, c, 2, w)
				"who":
					var x := SIDE + Ui.text(self, "label", Vector2(SIDE, y), r.a, Ui.TEXT) + 6.0
					if r.b:
						Ui.text(self, "label", Vector2(SIDE, y), r.b, Ui.TEXT, 2, w)
					else:
						# Nobody mentions it.
						draw_rect(Rect2(x, y + f.cap, SIDE + w - x, 1), Ui.FAINT)
				"faces":
					Ui.text(self, "label", Vector2(SIDE, y + 10.0), r.a, Ui.TEXT)
					var x := SIDE + w - 30.0
					for sp: String in r.who:
						Ui.stand(self, UiPhotos.or_piece("face_" + sp, "nobody_face"), Rect2(x, y - 2.0, 30, 30))
						x -= 32.0
			y += high(r)


func _init() -> void:
	super()
	dismiss = false
	veil = 0.5


func open(d: Dictionary) -> void:
	_n = 0
	_up = 0.0
	_paid = 0.0
	_wait = 0.35
	super(d)


## Everything on it, from top to bottom.
static func rows(r: Night.Result, save: Save, met := [], poor := false, news: Array = [], loan := {}) -> Array[Dictionary]:
	var t := r.tally
	var out: Array[Dictionary] = []
	var line := func(a: String, b: String, kind := "line") -> void: out.append({"kind": kind, "a": a, "b": b})
	var rule := func() -> void: out.append({"kind": "rule"})
	line.call(save.style.sign.to_upper() if save.style.sign else "BAY 4", "", "sign")
	line.call("Night %d, closed at 06:00" % r.night, "", "mid")
	line.call("Served by", save.name, "who")
	rule.call()
	line.call("Served %d of %d" % [t.served, t.total], Ui.euro2(t.sales))
	line.call("Tips", Ui.euro2(t.tips))
	if t.impulse:
		line.call("Grabbed in passing", Ui.euro2(t.impulse))
	if t.coins:
		line.call("Coin machines", Ui.euro2(t.coins))
	if t.stock and not save.finite:
		line.call("Stock used", Ui.euro2(-t.stock))
	if save.finite:
		rule.call()
		line.call("What the goods cost", Ui.euro2(-t.cost))
		if t.waste:
			line.call("Broken, spilt or used", Ui.euro2(-t.waste))
		if t.van:
			line.call("Van in the night", Ui.euro2(-t.van))
		if t.over:
			line.call("Given back by mistake", Ui.euro2(-t.over))
		if t.fined:
			line.call("Taxis", Ui.euro2(-t.fined))
	rule.call()
	for g in r.goals:
		out.append({"kind": "goal", "a": g.name, "b": "+" + Ui.euro2(g.pay) if g.done else g.missed, "done": g.done, "pay": g.pay})
	rule.call()
	if save.finite:
		line.call("Made tonight", Ui.euro2(t.profit() + r.bonus), "sum")
	else:
		line.call("Made tonight", Ui.euro2(r.takings - t.stock + r.bonus), "sum")
	if loan.get("paid_back", 0.0):
		line.call("Back to Odete", Ui.euro2(-loan.paid_back))
	if loan.get("owed", 0.0):
		line.call("Still owed to her", Ui.euro2(loan.owed))
	line.call("In the till", Ui.euro2(0.0 if poor else save.money), "sum")
	rule.call()
	line.call("Right first time", "%d of %d" % [t.perfect, t.total])
	var wrong := t.refused + t.harmed + t.botched
	if wrong:
		line.call("Handed over wrong", str(wrong))
	if t.total > t.served:
		line.call("Left with nothing", "%d, %s gone" % [t.total - t.served, Ui.euro2(t.lost)] if t.lost else str(t.total - t.served))
	if t.sorry:
		line.call("Not in stock", str(t.sorry))
	if t.remarks:
		line.call("Minded the floor", str(t.remarks))
	if t.put_off:
		line.call("Turned round at the door", str(t.put_off))
	line.call("Best run", str(t.best))
	if t.helped:
		line.call("Stayed to help", str(t.helped))
	if met:
		out.append({"kind": "faces", "a": "New in your notes", "who": met.slice(0, 3)})
	if news:
		rule.call()
		line.call("From today you can buy", "", "mid")
		for n: String in news.slice(0, 4 if news.size() < 5 else 3):
			line.call(n, "", "mid")
		if news.size() > 4:
			line.call("and %d more" % (news.size() - 3), "", "mid")
	return out


func build() -> void:
	var save: Save = data.save
	var res: Night.Result = data.result
	_till = UiTill.new()
	_till.more = wide() + 22.0 - 139.0
	add_child(_till)
	_till.refit()
	_till.position = Vector2(size.x - _till.size.x - 14.0, size.y - _till.size.y + 3.0)
	_till.hold(_held(), true)
	_till.idle("NIGHT %d  06:00" % res.night)
	var hole := Control.new()
	hole.clip_contents = true
	hole.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(hole)
	hole.position = Vector2(_till.position.x + floorf((_till.size.x - wide()) / 2.0), 0)
	hole.size = Vector2(wide(), _till.position.y + 4.0)
	_roll = Roll.new()
	_roll.rows = rows(res, save, data.get("met", []), data.get("poor", false), data.get("news", []), data)
	_roll.n = _n
	_roll.torn = _n >= _roll.rows.size()
	hole.add_child(_roll)
	var r := foot()
	r.show_behind_parent = false
	r.offset_right = -(size.x - _till.position.x)
	move_child(r, 0)
	_go = r.add(UiTicket.new("Lock up", func() -> void: act("lock_up")))
	_go.look = "go"
	_go.role = "strong"
	_go.key = "act"
	_go.named("go")
	_go.visible = finished()
	if res.night == 1:
		var tip := UiHint.new()
		add_child(tip)
		tip.size.x = 150.0 + 24.0 * Ui.text_size
		tip.text = Data.LESSONS.receipt
		tip.lay()
		tip.visible = true
		tip.position = Vector2(hole.position.x - tip.size.x - 8.0, _till.position.y - tip.size.y - 6.0)
	_place()


## The bonuses go in one by one, as they are printed.
func _held() -> float:
	return maxf(0.0, (0.0 if data.get("poor", false) else (data.save as Save).money) - (data.result as Night.Result).bonus + _paid)


func _place() -> void:
	var h := _roll.printed()
	_roll.size = Vector2(wide(), h)
	var home := (_roll.get_parent() as Control).size.y - h - (4.0 if _roll.torn else 0.0)
	_up = clampf(_up, 0.0, maxf(0.0, 6.0 - home))
	_roll.position = Vector2(0, home + _up)
	_roll.queue_redraw()


func _process(dt: float) -> void:
	if not _roll or _n >= _roll.rows.size():
		return
	_wait -= dt
	while _wait <= 0.0 and _n < _roll.rows.size():
		var r := _roll.rows[_n]
		_print()
		_wait += RULE if r.kind == "rule" else LINE


func _print() -> void:
	var r := _roll.rows[_n]
	_n += 1
	_roll.n = _n
	Ui.cue("print_line")
	if r.kind == "goal" and r.done:
		_paid += r.pay
		_till.ring("BONUS", r.pay)
		_till.hold(_held())
		Ui.cue("coin")
	if _n >= _roll.rows.size():
		_roll.torn = true
		Ui.cue("receipt_tear")
		_go.come_up()
		if is_inside_tree() and focus_behavior_recursive != FOCUS_BEHAVIOR_DISABLED:
			_go.grab_focus()
	_place()


## Nothing to press until the paper is out: any key only hurries it.
func first() -> Control:
	return _go if finished() else null


func finished() -> bool:
	return _n >= _roll.rows.size()


func press(a: String) -> bool:
	if a == "act" or a == "back":
		if not finished():
			while not finished():
				_print()
			return true
		return a == "back"
	if a == "up" or a == "down":
		_up += 22.0 if a == "up" else -22.0
		_place()
		return true
	return false


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP or e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			press("up" if e.button_index == MOUSE_BUTTON_WHEEL_UP else "down")
		elif e.button_index == MOUSE_BUTTON_LEFT:
			press("back")
		accept_event()
	elif e is InputEventPanGesture and finished():
		# Two fingers on a Mac's trackpad. About one to a notch of a wheel.
		_up -= e.delta.y * 22.0
		_place()
		accept_event()
