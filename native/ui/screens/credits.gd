class_name UiCredits
extends UiScreen
## Everybody who had a hand in it, off the till: a no sale, and the roll keeps coming.
##
## In: lines, or nothing for the ones in credits.json: [{head: "Lettering", lines: ["..."]}].
## Out: licences (the terms themselves, a screen of their own), back.

const WIDE := 236.0
const SPEED := 26.0
## So much of it is out when the screen opens.
const BEGUN := 118.0

var _roll: Control
var _hole: Control
var _ink: Array[Dictionary] = []
var _high := 0.0
var _out := BEGUN
var _by_hand := 0.0


func _init() -> void:
	super()
	veil = 0.6


static func words() -> Array:
	return (load("res://ui/screens/credits.json") as JSON).data


func open(d: Dictionary) -> void:
	_out = BEGUN
	super(d)


func build() -> void:
	_ink.clear()
	var y := 18.0
	for part: Dictionary in (data.lines if data.has("lines") else words()):
		if part.get("head"):
			_ink.append({"ink": UiInk.lay(part.head, "head" if part.get("big", false) else "label", WIDE - 32.0, "", 1), "y": y, "c": Ui.TEXT if part.get("big", false) else Ui.SOFT})
			y += _ink[-1].ink.size.y + 6.0
		for s: String in part.get("lines", []):
			_ink.append({"ink": UiInk.even(s, "read", WIDE - 32.0, "", 1), "y": y, "c": Ui.TEXT})
			y += _ink[-1].ink.size.y + 6.0
		y += 13.0
	_high = y + 6.0
	var till := UiTill.new()
	till.more = WIDE + 22.0 - 139.0
	add_child(till)
	till.refit()
	till.position = Vector2(size.x - till.size.x - 14.0, size.y - till.size.y + 3.0)
	till.hold(0.0, true)
	till.idle("NO SALE")
	_hole = Control.new()
	_hole.clip_contents = true
	_hole.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_hole)
	_hole.position = Vector2(till.position.x + floorf((till.size.x - WIDE) / 2.0), 0)
	_hole.size = Vector2(WIDE, till.position.y + 4.0)
	_roll = Control.new()
	_roll.mouse_filter = MOUSE_FILTER_IGNORE
	_hole.add_child(_roll)
	_roll.draw.connect(func() -> void:
		Ui.paper(_roll, Rect2(0, 0, WIDE, _high), true, true)
		for q in _ink:
			(q.ink as UiInk).draw(_roll, Vector2(floorf((WIDE - (q.ink as UiInk).wide) / 2.0), q.y), q.c))
	var r := foot()
	r.offset_right = -(size.x - till.position.x)
	move_child(r, 0)
	(r.add(UiTicket.new("Licences", func() -> void: act("licences"))) as UiTicket).named("licences")
	var t: UiTicket = r.add(UiTicket.new("Back", back))
	t.key = "back"
	t.role = "strong"
	t.named("back")
	if not Ui.motion:
		# Nothing runs by itself: as much as fits, and the arrows for the rest.
		_out = maxf(_out, _hole.size.y - 6.0)
	_put()


func first() -> Control:
	return UiScreen._named(self, "back")


func _put() -> void:
	# Once it is all out it stays where it can be read.
	_out = clampf(_out, minf(BEGUN, _high), _high + 2.0)
	_roll.position = Vector2(0, _hole.size.y - floorf(_out))


func _process(dt: float) -> void:
	if not _roll or not Ui.motion:
		return
	_by_hand -= dt
	if _by_hand <= 0.0:
		_out += SPEED * dt
		_put()


func press(a: String) -> bool:
	if a == "up" or a == "down":
		_out += -36.0 if a == "up" else 36.0
		_by_hand = 3.0
		_put()
		return true
	return super(a)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		press("up" if e.button_index == MOUSE_BUTTON_WHEEL_UP else "down")
		accept_event()
		return
	# Two fingers on a Mac's trackpad. About one to a notch of a wheel.
	if e is InputEventPanGesture:
		_out += e.delta.y * 36.0
		_by_hand = 3.0
		_put()
		accept_event()
		return
	super(e)
