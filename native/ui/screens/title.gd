class_name UiTitle
extends UiScreen
## Outside, you read the board like everybody else. The menu is the board at the stop: your next shift is a bus with a
## number, and the one you are looking at stands inside out.
##
## In: night (the one to continue to, 0 if there is nothing to continue), money, saves (how many places are taken),
## records (whether there are any), version.
## Out: continue, new, load, things, records, settings, credits, quit.
##
## The name in large letters is not in here: it stands on the roof across the road (RoofSign). The board keeps to the
## lower left, so that the roof, the door and what the road makes of them stay in sight.

const COLS := 150
const ROW := 10
const TITLE := "NIGHT SHIFT"

var _lamps: UiLamps
var _case: Control
var _rows: Array[Dictionary] = []
var _x := float(COLS)
var _hold := 0.0
var _was := ""
var _mark := ""


class Stop:
	extends BaseButton
	## One line of the board. The board itself draws it.
	func _init() -> void:
		focus_mode = FOCUS_ALL
		Ui.press(self)

	func _ready() -> void:
		mouse_entered.connect(func() -> void:
			if not disabled and not has_focus():
				grab_focus()
				Ui.cue("ui_move"))

	func push() -> void:
		if disabled:
			Ui.cue("ui_no")
		else:
			pressed.emit()


func _init() -> void:
	super()
	veil = 0.0
	dismiss = false


## {id, no, text} for each line there is something behind.
func lines() -> Array[Dictionary]:
	var n: int = data.get("night", 0)
	var out: Array[Dictionary] = [
		{"id": "continue", "no": "N%d" % n if n else "", "text": "Continue to night %d" % n if n else "Continue", "off": not n},
		{"id": "new", "no": "N1", "text": "Start the first night"},
		{"id": "load", "no": "", "text": "Load game", "off": not data.get("saves", 0)},
		{"id": "things", "no": "", "text": "Your things", "off": not n},
		{"id": "records", "no": "", "text": "Shift records", "off": not data.get("records", false)},
		{"id": "settings", "no": "", "text": "Settings"},
		{"id": "credits", "no": "", "text": "Credits"},
		{"id": "quit", "no": "", "text": "Quit"},
	]
	return out.filter(func(o: Dictionary) -> bool: return not o.get("off", false))


func build() -> void:
	_rows = lines()
	_lamps = UiLamps.new(COLS, ROW * (_rows.size() + 1) + 1)
	_lamps.grain = 2.0
	_case = Control.new()
	_case.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_case)
	_case.add_child(_lamps)
	_lamps.fit()
	_case.size = _lamps.size + Vector2(16, 16)
	_case.position = Vector2(24, size.y - _case.size.y - 18.0)
	_lamps.position = Vector2(8, 8)
	_case.draw.connect(func() -> void:
		for x: float in [26.0, 30.0, _case.size.x - 34.0, _case.size.x - 30.0]:
			Ui.tile(_case, "hanger", Rect2(x, _case.size.y - 3.0, 4, size.y - _case.position.y - _case.size.y + 3.0))
		Ui.nine(_case, "case_board", Rect2(Vector2.ZERO, _case.size)))
	var step := _lamps.pitch * ROW
	for i in _rows.size():
		var o := _rows[i]
		var s := Stop.new()
		s.disabled = o.get("off", false)
		s.focus_mode = FOCUS_NONE if s.disabled else FOCUS_ALL
		s.pressed.connect(func() -> void:
			Ui.cue("ui_press")
			act(o.id))
		s.set_meta("spot", o.id)
		Ui.say(s, o.text)
		if s.disabled:
			s.mouse_default_cursor_shape = CURSOR_ARROW
		_case.add_child(s)
		s.position = Vector2(8, 8.0 + step * (i + 1))
		s.size = Vector2(_lamps.size.x, step)
	_was = ""


func first() -> Control:
	return UiScreen._named(self, "continue" if data.get("night", 0) else "new")


## The name runs in from the right like any other destination, and stays.
func _process(dt: float) -> void:
	if not _lamps:
		return
	var home := floorf((COLS - UiLamps.wide(TITLE)) / 2.0)
	_hold += dt
	if not Ui.motion:
		_x = home
	elif _hold > 0.5 and _x > home:
		_x = maxf(home, _x - dt * 90.0)
	var on := spot()
	if on:
		_mark = on
	elif covered:
		# The line you took stays lit while what it opened lies beside the board.
		on = _mark
	var key := "%s|%d" % [on, roundi(_x)]
	if key == _was:
		return
	var moved := _was.get_slice("|", 0) != on
	_was = key
	var l := _lamps
	l.clear()
	l.write(TITLE, roundi(_x), 1, UiBoard.AMBER)
	for i in _rows.size():
		var o := _rows[i]
		var y := ROW * (i + 1) + 2
		var c: Color = Color("#7a5a1c") if o.get("off", false) else UiBoard.AMBER
		if o.no:
			l.write(o.no, 3, y, c)
		l.write(o.text, 28, y, c)
		if o.id == on:
			l.invert(0, y - 2, COLS, ROW + 1, UiBoard.AMBER)
	l.turn(not moved)


func _draw() -> void:
	if data.get("version"):
		Ui.text(self, "tiny", Vector2(0, size.y - 12.0), data.version, Color(Ui.MINT, 0.7), 2, size.x - 8.0)


func _gui_input(_e: InputEvent) -> void:
	pass
