class_name UiCredits
extends UiScreen
## Everybody who had a hand in it, off the till: the roll keeps coming until you tear it off.
##
## In: lines, or nothing for the ones in credits.json: [{head: "Lettering", lines: ["..."]}]. Out: back.

const WIDE := 260.0
const SPEED := 26.0

var _roll: Control
var _ink: Array[Dictionary] = []
var _high := 0.0
var _y := 0.0
var _by_hand := 0.0


func _init() -> void:
	super()
	veil = 0.72


static func words() -> Array:
	return (load("res://ui/screens/credits.json") as JSON).data


func open(d: Dictionary) -> void:
	_y = 0.0
	super(d)


func build() -> void:
	_ink.clear()
	var y := 18.0
	for part: Dictionary in (data.lines if data.has("lines") else words()):
		if part.get("head"):
			_ink.append({"ink": UiInk.lay(part.head, "strong" if part.get("big", false) else "label", WIDE - 32.0, "", 1), "y": y, "c": Ui.TEXT if part.get("big", false) else Ui.SOFT})
			y += _ink[-1].ink.size.y + 6.0
		for s: String in part.get("lines", []):
			_ink.append({"ink": UiInk.even(s, "read", WIDE - 36.0, "", 1), "y": y, "c": Ui.TEXT})
			y += _ink[-1].ink.size.y + 6.0
		y += 12.0
	_high = y + 10.0
	_roll = Control.new()
	_roll.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_roll)
	_roll.draw.connect(func() -> void:
		Ui.paper(_roll, Rect2(0, 0, WIDE, _high), true, true)
		for q in _ink:
			(q.ink as UiInk).draw(_roll, Vector2(floorf((WIDE - (q.ink as UiInk).wide) / 2.0), q.y), q.c))
	var r := foot()
	var t: UiTicket = r.add(UiTicket.new("Back", back))
	t.key = "back"
	t.role = "strong"
	_put()


func _put() -> void:
	# Once it is all out it stays where it can be read.
	_y = clampf(_y, 0.0, maxf(0.0, _high - floor_y() + 8.0))
	_roll.position = Vector2(floorf((size.x - WIDE) / 2.0), 8.0 - floorf(_y))


func _process(dt: float) -> void:
	if not _roll or not Ui.motion:
		return
	_by_hand -= dt
	if _by_hand <= 0.0:
		_y += SPEED * dt
		_put()


func press(a: String) -> bool:
	if a == "up" or a == "down":
		_y += -36.0 if a == "up" else 36.0
		_by_hand = 3.0
		_put()
		return true
	return super(a)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		press("up" if e.button_index == MOUSE_BUTTON_WHEEL_UP else "down")
		accept_event()
		return
	super(e)
