class_name UiKeys
extends RefCounted
## What each button is called and what it looks like on whatever the player has in their hands.
##
## Actions have the names used here everywhere: in the hints ({act}, {mop}, {notes}), in prompts and in the
## settings. Keys are Godot key codes for the place on the keyboard, so WASD is where it is on any layout.
## Pad buttons are: a b x y lb rb lt rt l3 r3 start select up down left right.

const USUAL := {
	"up": [[KEY_W, KEY_UP], ["up"]],
	"left": [[KEY_A, KEY_LEFT], ["left"]],
	"down": [[KEY_S, KEY_DOWN], ["down"]],
	"right": [[KEY_D, KEY_RIGHT], ["right"]],
	"act": [[KEY_E, KEY_ENTER], ["a"]],
	"mop": [[KEY_SPACE, KEY_SHIFT], ["x", "rt"]],
	"cycle": [[KEY_Q], ["y"]],
	"sorry": [[KEY_F], ["b"]],
	"inspect": [[KEY_C], ["rb", "r3"]],
	"skip": [[KEY_R], ["lb", "l3"]],
	"notes": [[KEY_TAB, KEY_N], ["select"]],
	"pause": [[KEY_ESCAPE, KEY_P], ["start"]],
	"next": [[KEY_Q], ["rb"]],
	"prev": [[], ["lb"]],
	"turn": [[KEY_R], ["x"]],
	"carry": [[KEY_M], ["y"]],
	"open": [[KEY_O], ["rt"]],
	"aside": [[KEY_X], ["lt"]],
	"back": [[KEY_ESCAPE], ["b"]],
}
## What each is called where they can be changed. At night, then in the day.
const NAMES := {
	"up": "Walk up", "left": "Walk left", "down": "Walk down", "right": "Walk right", "act": "Use", "mop": "Mop", "cycle": "Next item", "sorry": "Put back, or say no",
	"inspect": "Check what it is", "skip": "Next, please", "notes": "Odete’s notes", "pause": "Pause", "next": "Next shelf", "prev": "Shelf before", "turn": "Turn", "carry": "Move", "open": "To the shop", "aside": "Put a note away",
}
const PAD_BUTTONS := {
	JOY_BUTTON_A: "a", JOY_BUTTON_B: "b", JOY_BUTTON_X: "x", JOY_BUTTON_Y: "y", JOY_BUTTON_LEFT_SHOULDER: "lb", JOY_BUTTON_RIGHT_SHOULDER: "rb",
	JOY_BUTTON_LEFT_STICK: "l3", JOY_BUTTON_RIGHT_STICK: "r3", JOY_BUTTON_START: "start", JOY_BUTTON_BACK: "select",
	JOY_BUTTON_DPAD_UP: "up", JOY_BUTTON_DPAD_DOWN: "down", JOY_BUTTON_DPAD_LEFT: "left", JOY_BUTTON_DPAD_RIGHT: "right",
}
const _XBOX := {"a": "xbox_a", "b": "xbox_b", "x": "xbox_x", "y": "xbox_y", "lb": "xbox_lb", "rb": "xbox_rb", "lt": "xbox_lt", "rt": "xbox_rt", "start": "xbox_menu", "select": "xbox_view"}
const _PS := {"a": "ps_cross", "b": "ps_circle", "x": "ps_square", "y": "ps_triangle", "lb": "ps_l1", "rb": "ps_r1", "lt": "ps_l2", "rt": "ps_r2", "start": "ps_options", "select": "ps_create"}
const _PAD := {"l3": "pad_l3", "r3": "pad_r3", "up": "pad_up", "down": "pad_down", "left": "pad_left", "right": "pad_right", "stick": "pad_l"}
const _SHORT := {"Escape": "Esc", "Enter": "Enter", "Kp Enter": "Enter", "Shift": "Shift", "Ctrl": "Ctrl", "Backspace": "Back", "Delete": "Del", "Insert": "Ins", "PageUp": "PgUp", "PageDown": "PgDn", "CapsLock": "Caps", "QuoteLeft": "`", "Apostrophe": "'", "Comma": ",", "Period": ".", "Slash": "/", "Semicolon": ";", "BracketLeft": "[", "BracketRight": "]", "BackSlash": "\\", "Minus": "-", "Equal": "="}
const _ARROWS := {KEY_UP: "arrow_up", KEY_DOWN: "arrow_down", KEY_LEFT: "arrow_left", KEY_RIGHT: "arrow_right"}

## keys, xbox, playstation or touch: whatever was used last.
static var device := "keys":
	set(v):
		if v != device:
			device = v
			Ui.bus.changed.emit()
## As USUAL, with whatever the player has changed.
static var bound: Dictionary = USUAL.duplicate(true)


static func reset() -> void:
	bound = USUAL.duplicate(true)
	Ui.bus.changed.emit()


static func pads() -> bool:
	return device == "xbox" or device == "playstation"


## Give something another key or button, as its first or its second. Whatever had it before loses it, so that one press
## never means two things in the same place. Returns the action it was taken from, or nothing.
static func bind(action: String, code: Variant, place := 0) -> String:
	var col := 1 if code is String else 0
	var from := ""
	for other: String in bound:
		if other != action and together(other, action) and bound[other][col].has(code):
			bound[other][col].erase(code)
			from = other
	var mine: Array = bound[action][col]
	mine.erase(code)
	if place < mine.size():
		mine[place] = code
	else:
		mine.append(code)
	Ui.bus.changed.emit()
	return from


## Take one away again.
static func unbind(action: String, pad: bool, place: int) -> void:
	var mine: Array = bound[action][1 if pad else 0]
	if place < mine.size():
		mine.remove_at(place)
		Ui.bus.changed.emit()


## Whatever is not as usual, in a form that can be written to a file.
static func dump() -> Dictionary:
	var out := {}
	for a: String in bound:
		if bound[a] != USUAL[a]:
			out[a] = (bound[a] as Array).duplicate(true)
	return out


## The same read back. Anything that makes no sense stays as usual.
static func restore(d: Dictionary) -> void:
	bound = USUAL.duplicate(true)
	for a: Variant in d:
		if not USUAL.has(a) or not d[a] is Array or (d[a] as Array).size() != 2:
			continue
		var now: Array = [[], []]
		for k: Variant in d[a][0] if d[a][0] is Array else []:
			if k is int or k is float:
				now[0].append(int(k))
		for k: Variant in d[a][1] if d[a][1] is Array else []:
			if k is String and (PAD_BUTTONS.values().has(k) or k == "lt" or k == "rt"):
				now[1].append(k)
		bound[a] = now
	Ui.bus.changed.emit()


## Whether two actions are ever wanted at the same moment. Day and night may use one key for two things.
static func together(a: String, b: String) -> bool:
	const DAY: Array[String] = ["next", "prev", "turn", "carry", "open", "aside"]
	const NIGHT: Array[String] = ["mop", "cycle", "sorry", "inspect", "skip"]
	return not ((DAY.has(a) and NIGHT.has(b)) or (NIGHT.has(a) and DAY.has(b))) and a != "back" and b != "back"


# ------------------------------------------------------------- from a press to an action

## The code a press stands for, as in USUAL, or null if it is not a press of anything.
static func code_of(e: InputEvent) -> Variant:
	if e is InputEventKey and e.pressed:
		return e.physical_keycode if e.physical_keycode else e.keycode
	if e is InputEventJoypadButton and e.pressed:
		return PAD_BUTTONS.get(e.button_index)
	if e is InputEventJoypadMotion and e.axis_value > 0.5:
		return "lt" if e.axis == JOY_AXIS_TRIGGER_LEFT else "rt" if e.axis == JOY_AXIS_TRIGGER_RIGHT else null
	return null


## Which of these a press means. The first match counts.
static func meaning(e: InputEvent, of: Array[String]) -> String:
	var c: Variant = code_of(e)
	if c == null:
		return ""
	for a in of:
		if bound[a][1 if c is String else 0].has(c):
			return a
	return ""


## Notice what is being used, from any press or touch. Screens are laid out anew when that changes, so a click only
## counts once it is over: otherwise what it was meant for is gone before it gets there.
static func notice(e: InputEvent) -> void:
	if e is InputEventKey:
		device = "keys"
	elif e is InputEventMouse:
		if e.device == InputEvent.DEVICE_ID_EMULATION:
			return
		if e is InputEventMouseMotion:
			# A mouse that is being moved has been picked up. One that is only on a shaky table has not.
			if pads() and not e.button_mask and e.relative.length() > 4.0:
				device = "keys"
		elif not e.pressed:
			(func() -> void: device = "keys").call_deferred()
	elif e is InputEventScreenTouch:
		device = "touch"
	elif e is InputEventJoypadButton or (e is InputEventJoypadMotion and absf(e.axis_value) > 0.5):
		device = kind_of(Input.get_joy_name(e.device))


static func kind_of(joy_name: String) -> String:
	var s := joy_name.to_lower()
	for k: String in ["playstation", "ps4", "ps5", "ps3", "dualshock", "dualsense", "sony"]:
		if s.contains(k):
			return "playstation"
	return "xbox"


# ------------------------------------------------------------- drawing one

## What to show for an action: {"piece": name}, {"text": words}, or nothing if it has no button here.
static func cap(action: String) -> Dictionary:
	if device == "touch":
		return {}
	if action == "enter":
		# Where letters are being typed, the usual key is only a letter.
		return cap("act") if pads() else {"text": "Enter"}
	if action == "backspace":
		# Takes back what was typed or put down last. A pad has a button for it.
		return cap("carry") if pads() else {"text": "Bksp"}
	if action == "walk":
		return {"piece": "pad_l"} if pads() else {"text": "".join(["up", "left", "down", "right"].map(func(a: String) -> String: return letter(bound[a][0][0]) if bound[a][0] else ""))}
	var codes: Array = bound[action][1 if pads() else 0]
	return cap_for(codes[0]) if codes else {}


static func cap_for(code: Variant) -> Dictionary:
	if code is String:
		var own := _PS if device == "playstation" else _XBOX
		return {"piece": own.get(code, _PAD.get(code, "pad_dpad"))}
	if _ARROWS.has(code):
		return {"arrow": _ARROWS[code]}
	return {"text": letter(code)}


## What a key or a button is called out loud.
static func called(code: Variant) -> String:
	const XBOX := {"a": "A", "b": "B", "x": "X", "y": "Y", "lb": "LB", "rb": "RB", "lt": "LT", "rt": "RT", "start": "Menu", "select": "View"}
	const PS := {"a": "Cross", "b": "Circle", "x": "Square", "y": "Triangle", "lb": "L1", "rb": "R1", "lt": "L2", "rt": "R2", "start": "Options", "select": "Create"}
	const PAD := {"l3": "Left stick pressed", "r3": "Right stick pressed", "up": "D-pad up", "down": "D-pad down", "left": "D-pad left", "right": "D-pad right", "stick": "Left stick"}
	if code is String:
		return (PS if device == "playstation" else XBOX).get(code, PAD.get(code, code))
	return (_ARROWS[code] as String).trim_prefix("arrow_") if _ARROWS.has(code) else letter(code)


static func letter(code: int) -> String:
	var k := code
	if DisplayServer.get_name() != "headless" and code < KEY_SPECIAL:
		var here := DisplayServer.keyboard_get_label_from_physical(code as Key)
		if here:
			k = here
	var s := OS.get_keycode_string(k)
	return _SHORT.get(s, s)


const HIGH := 16


static func wide(c: Dictionary) -> float:
	if c.has("piece"):
		return Ui.size_of(c.piece).x
	if c.has("text"):
		return maxf(14.0, Ui.face("tiny").wide(c.text) + 7.0)
	return 14.0 if c else 0.0


## Draws it with its top left corner at `at` and returns how wide it was. look: "", "your" or "off".
static func draw(on: CanvasItem, c: Dictionary, at: Vector2, look := "") -> float:
	if not c:
		return 0.0
	var w := wide(c)
	if c.has("piece"):
		Ui.piece(on, c.piece, at, Color(0.62, 0.68, 0.66) if look == "off" else Color.WHITE)
		return w
	Ui.nine(on, "key_" + look if look else "key", Rect2(at, Vector2(w, HIGH)))
	var ink := Color("#22302c") if look == "off" else Ui.INK
	if c.has("arrow"):
		var s := Ui.size_of(c.arrow)
		Ui.piece(on, c.arrow, at + Vector2(ceilf((w - s.x) / 2.0), 6 - floorf(s.y / 2.0)), ink)
	else:
		Ui.text(on, "tiny", at + Vector2(0, 6 - floorf(Ui.face("tiny").cap / 2.0)), c.text, ink, 1, w)
	return w
