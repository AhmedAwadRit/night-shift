class_name UiStack
extends Control
## Screens, one on top of another. Only the top one gets keys and clicks. What was under your hand below is under
## it again when the one above goes. Keyboard and pad go through here and nowhere else.

signal changed(depth: int)
signal action_pressed(screen: UiScreen, name: String, data: Dictionary)

const MOVES := {"up": SIDE_TOP, "down": SIDE_BOTTOM, "left": SIDE_LEFT, "right": SIDE_RIGHT}
const _ALL: Array[String] = ["up", "down", "left", "right", "back", "act", "pause", "next", "prev", "turn", "carry", "open", "notes", "aside"]
## Whatever the player has made of the keys, these work in a menu.
const ALWAYS := {
	KEY_UP: "up", KEY_DOWN: "down", KEY_LEFT: "left", KEY_RIGHT: "right", KEY_ENTER: "act", KEY_KP_ENTER: "act", KEY_SPACE: "act", KEY_ESCAPE: "back",
	JOY_BUTTON_DPAD_UP: "up", JOY_BUTTON_DPAD_DOWN: "down", JOY_BUTTON_DPAD_LEFT: "left", JOY_BUTTON_DPAD_RIGHT: "right", JOY_BUTTON_A: "act", JOY_BUTTON_B: "back",
}
const FIRST_REPEAT := 0.32
const REPEAT := 0.11

var _list: Array[UiScreen] = []
var _hand: Dictionary[UiScreen, Control] = {}
var _held := ""
var _wait := 0.0
## A trigger counts once each time it is pulled.
var _pulled: Dictionary[int, bool] = {}


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	process_mode = PROCESS_MODE_ALWAYS


func top() -> UiScreen:
	return _list[-1] if _list else null


func depth() -> int:
	return _list.size()


## 0 is the lowest.
func at(i: int) -> UiScreen:
	return _list[i]


func has(s: UiScreen) -> bool:
	return _list.has(s)


func push(s: UiScreen, d := {}) -> UiScreen:
	var below := top()
	if below:
		_hand[below] = get_viewport().gui_get_focus_owner()
		below.focus_behavior_recursive = FOCUS_BEHAVIOR_DISABLED
		below.mouse_behavior_recursive = MOUSE_BEHAVIOR_DISABLED
		below.covered = true
	_list.append(s)
	add_child(s)
	s.action_pressed.connect(func(n: String, x: Dictionary) -> void: action_pressed.emit(s, n, x))
	s.open(d)
	_aim(s)
	changed.emit(depth())
	return s


func pop(s: UiScreen = top()) -> void:
	if not _list.has(s):
		return
	var was_top := s == top()
	_list.erase(s)
	_hand.erase(s)
	remove_child(s)
	s.queue_free()
	var t := top()
	if t and was_top:
		t.focus_behavior_recursive = FOCUS_BEHAVIOR_INHERITED
		t.mouse_behavior_recursive = MOUSE_BEHAVIOR_INHERITED
		t.covered = false
		var h: Control = _hand.get(t) if is_instance_valid(_hand.get(t)) else null
		if h and h.is_inside_tree():
			h.grab_focus()
		else:
			_aim(t)
	changed.emit(depth())


func clear() -> void:
	while _list:
		pop()


## Put the hand on something by its name, on the top screen.
func hand_on_name(name_: String) -> void:
	if top():
		top().hand_on(name_)


func _aim(s: UiScreen) -> void:
	var f := s.first()
	if f:
		f.grab_focus()
	elif get_viewport().gui_get_focus_owner():
		get_viewport().gui_get_focus_owner().release_focus()


# ------------------------------------------------------------- keys and pads

func _input(e: InputEvent) -> void:
	if not _list or not is_visible_in_tree():
		return
	if not e is InputEventMouseMotion and top().has_method("wants") and top().wants(e):
		get_viewport().set_input_as_handled()
		return
	var on := get_viewport().gui_get_focus_owner()
	if e is InputEventKey and e.pressed and on and on.has_method("typed") and top().is_ancestor_of(on) and on.typed(e):
		# Letters belong to the box being written in.
		get_viewport().set_input_as_handled()
		return
	if e is InputEventJoypadMotion and (e.axis == JOY_AXIS_TRIGGER_LEFT or e.axis == JOY_AXIS_TRIGGER_RIGHT):
		var far: bool = e.axis_value > 0.5
		if far and not _pulled.get(e.axis, false):
			var by := UiKeys.meaning(e, _ALL)
			if by:
				key(by)
		_pulled[e.axis] = far
		return
	if e is InputEventKey or e is InputEventJoypadButton:
		if not e.is_pressed():
			if _undo(e) == _held:
				_held = ""
			return
		var a := UiKeys.meaning(e, _ALL)
		if not a:
			a = ALWAYS.get(e.keycode if e is InputEventKey else e.button_index, "")
		if e is InputEventKey and e.echo and not MOVES.has(a):
			get_viewport().set_input_as_handled()
			return
		if e is InputEventKey and a == "next" and e.shift_pressed:
			a = "prev"
		if not a:
			return
		if MOVES.has(a) and e is InputEventJoypadButton:
			_held = a
			_wait = FIRST_REPEAT
		key(a)
		get_viewport().set_input_as_handled()


func _undo(e: InputEvent) -> String:
	if e is InputEventJoypadButton:
		return UiKeys.PAD_BUTTONS.get(e.button_index, "")
	return ""


func _process(dt: float) -> void:
	if not _list:
		_held = ""
		return
	# The stick works like the arrows, and both repeat while held.
	var s := Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), Input.get_joy_axis(0, JOY_AXIS_LEFT_Y))
	if s.length() > 0.55:
		var a := ("right" if s.x > 0 else "left") if absf(s.x) > absf(s.y) else ("down" if s.y > 0 else "up")
		if a != _held:
			_held = a
			_wait = FIRST_REPEAT
			key(a)
			return
	elif _held and not Input.is_joy_button_pressed(0, {"up": JOY_BUTTON_DPAD_UP, "down": JOY_BUTTON_DPAD_DOWN, "left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT}[_held]):
		_held = ""
	if _held:
		_wait -= dt
		if _wait <= 0.0:
			_wait = REPEAT
			key(_held)


## Everything a key or pad can do in a menu, by name. Tests call this too.
func key(a: String) -> void:
	var t := top()
	if not t:
		return
	if t.press(a):
		return
	var on := get_viewport().gui_get_focus_owner()
	if not on or not t.is_ancestor_of(on):
		_aim(t)
		return
	if MOVES.has(a):
		if on.has_method("nudge") and on.nudge(a):
			return
		var to := on.find_valid_focus_neighbor(MOVES[a])
		if to and to != on and t.is_ancestor_of(to):
			to.grab_focus()
			Ui.cue("ui_move")
	elif a == "act":
		if on.has_method("push"):
			on.push()
		elif on is BaseButton:
			on.pressed.emit()
