class_name UiGood
extends BaseButton
## Something standing on a shelf, with its ticket in the edge below it. Under your hand it is picked up a little and its
## ticket is edged in orange; what there is to say about it is for whoever listens to `told`.

signal told(info: Dictionary)
## Pressed, and that is possible.
signal chosen
## Pressed, and it is not.
signal refused

## A drawn piece by name, or a texture.
var picture: Variant = null
var room := Vector2(56, 28)
var label := ""
## A price, or what pressing it does.
var note := ""
## ticket, need, mint, go, behind or off.
var look := "ticket"
## A small number stuck on it.
var count := ""
## {name, text, sum}: printed below the shelves while this is under your hand.
var info := {}
var tint := Color.WHITE
## Only there to be read, not pressed.
var shut := false
## Costs more than there is in the till.
var dear := false
## Already yours: nothing left to press, and nothing wrong with it either.
var owned := false
## Only stands there: it is no button, but a click on it goes to the one that belongs to it.
var still := false:
	set(v):
		still = v
		focus_mode = FOCUS_NONE if v else FOCUS_ALL
		mouse_default_cursor_shape = CURSOR_ARROW if v else CURSOR_POINTING_HAND
## How high the tickets on this shelf are. The shelf sets it.
var high := 20.0
var _press := 0.0


func _init(name_ := "", what: Variant = null, then := Callable()) -> void:
	label = name_
	picture = what
	focus_mode = FOCUS_ALL
	Ui.press(self)
	pressed.connect(func() -> void:
		if disabled or shut or owned:
			Ui.cue("ui_no")
			refused.emit()
		else:
			chosen.emit())
	if then.is_valid():
		chosen.connect(then)


func _ready() -> void:
	mouse_entered.connect(func() -> void:
		if still:
			told.emit(info)
		elif not has_focus():
			grab_focus()
			Ui.cue("ui_move"))
	focus_entered.connect(func() -> void:
		queue_redraw()
		Ui.say(self, " ".join([label, note, count]).strip_edges(), " ".join([info.get("text", ""), info.get("sum", "")]).strip_edges())
		told.emit(info))
	focus_exited.connect(queue_redraw)


func named(id: String) -> UiGood:
	set_meta("spot", id)
	return self


func push() -> void:
	_press = 0.0 if disabled or shut or owned else 0.08
	queue_redraw()
	pressed.emit()


func _process(dt: float) -> void:
	if _press > 0.0:
		_press -= dt
		if _press <= 0.0:
			queue_redraw()


## How high its ticket has to be at this width.
func needs(wide: float) -> float:
	var f := Ui.face("tiny")
	var n := 0
	if label:
		n += mini(2, UiInk.lay(label, "tiny", wide - 8.0).lines)
	if note:
		n += 1
	return n * f.line + 7.0 if n else 12.0


func _get_minimum_size() -> Vector2:
	return Vector2(room.x, room.y + 4.0 + high)


func _draw() -> void:
	var mine := has_focus()
	var y := room.y
	var lift := 2.0 if mine and _press <= 0.0 else 0.0
	if picture != null:
		if lift:
			draw_rect(Rect2(floorf(size.x * 0.25), y - 1.0, floorf(size.x * 0.5), 1), Color(Ui.NIGHT, 0.5))
		Ui.stand(self, picture, Rect2(1, -lift, size.x - 2.0, y), tint)
	if count:
		var f := Ui.face("tiny")
		var w := f.wide(count) + 6.0
		var p := Vector2(size.x - w - 1.0, y - f.cap - 6.0 - lift)
		draw_rect(Rect2(p, Vector2(w, f.cap + 5.0)), Ui.INK)
		draw_rect(Rect2(p + Vector2.ONE, Vector2(w - 2.0, f.cap + 3.0)), Ui.LIGHT)
		Ui.text(self, "tiny", p + Vector2(3, 2.5).floor(), count, Ui.TEXT)
	var t := Rect2(1, y + 4.0 + (1.0 if _press > 0.0 else 0.0), size.x - 2.0, high)
	var face := look
	var ink := Ui.TEXT
	var soft := Ui.SOFT
	if shut or disabled:
		face = "ticket_off"
		ink = Color("#2d2a20")
		soft = ink
	elif look != "ticket":
		face = "ticket_" + look
	elif dear:
		face = "ticket_behind"
	if face == "ticket_behind":
		soft = Color("#4a4436")
	Ui.nine(self, face, t)
	if mine:
		var e := t.grow(1.0)
		var c := Ui.ORANGE if not (shut or disabled or owned) else Color("#c0b8a0")
		for q: Rect2 in [Rect2(e.position.x + 1, e.position.y, e.size.x - 2, 2), Rect2(e.position.x + 1, e.end.y - 2, e.size.x - 2, 2), Rect2(e.position.x, e.position.y + 1, 2, e.size.y - 2), Rect2(e.end.x - 2, e.position.y + 1, 2, e.size.y - 2)]:
			draw_rect(q, c)
	var f := Ui.face("tiny")
	var lines := (1 if note else 0)
	var ink_ := UiInk.lay(label, "tiny", t.size.x - 6.0, "", 1) if label else null
	var shown := mini(2, ink_.lines) if ink_ else 0
	lines += shown
	var top := t.position.y + floorf((high - (lines * f.line - (f.line - f.cap))) / 2.0)
	if ink_:
		for r in ink_.runs:
			if r.at.y < 2.0 * f.line:
				f.draw(self, (t.position + Vector2(3, 0) + r.at).floor() * Vector2(1, 0) + Vector2(0, top + r.at.y + f.cap), r.words, ink)
	if note:
		Ui.text(self, "tiny", Vector2(t.position.x, top + shown * f.line), Ui.fit("tiny", note, t.size.x - 4.0), Color("#8f2a24") if dear else soft if label else ink, 1, t.size.x)
