class_name UiStack
extends Control
## Screens, one on top of another. Only the top one gets keys and clicks. What was under your hand below is under
## it again when the one above goes. Keyboard and pad go through here and nowhere else.

signal changed(depth: int)
signal action_pressed(screen: UiScreen, name: String, data: Dictionary)

const MOVES := {"up": SIDE_TOP, "down": SIDE_BOTTOM, "left": SIDE_LEFT, "right": SIDE_RIGHT}
const _ALL: Array[String] = ["up", "down", "left", "right", "back", "act", "pause", "next", "prev", "turn", "carry", "notes", "mop"]
const FIRST_REPEAT := 0.32
const REPEAT := 0.11

var _list: Array[UiScreen] = []
var _hand: Dictionary[UiScreen, Control] = {}
var _held := ""
var _wait := 0.0


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	process_mode = PROCESS_MODE_ALWAYS


func top() -> UiScreen:
	return _list[-1] if _list else null


func depth() -> int:
	return _list.size()


func has(s: UiScreen) -> bool:
	return _list.has(s)


func push(s: UiScreen, d := {}) -> UiScreen:
	var below := top()
	if below:
		_hand[below] = get_viewport().gui_get_focus_owner()
		below.focus_behavior_recursive = FOCUS_BEHAVIOR_DISABLED
		below.mouse_behavior_recursive = MOUSE_BEHAVIOR_DISABLED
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
		var h: Control = _hand.get(t) if is_instance_valid(_hand.get(t)) else null
		if h and h.is_inside_tree():
			h.grab_focus()
		else:
			_aim(t)
	changed.emit(depth())


func clear() -> void:
	while _list:
		pop()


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
	if e is InputEventKey and top().has_method("wants") and top().wants(e):
		get_viewport().set_input_as_handled()
		return
	var on := get_viewport().gui_get_focus_owner()
	if on is LineEdit and e is InputEventKey:
		# Letters belong to the box being typed in.
		var k: int = e.physical_keycode if e.physical_keycode else e.keycode
		if not [KEY_ESCAPE, KEY_ENTER, KEY_KP_ENTER, KEY_TAB, KEY_UP, KEY_DOWN].has(k):
			return
		if k == KEY_KP_ENTER or k == KEY_ENTER:
			if e.pressed and not e.echo:
				key("act")
			get_viewport().set_input_as_handled()
			return
	if e is InputEventKey or e is InputEventJoypadButton:
		if not e.is_pressed():
			var up := _undo(e)
			if up == _held:
				_held = ""
			return
		if e is InputEventKey and e.echo and not MOVES.has(UiKeys.meaning(e, _ALL)):
			get_viewport().set_input_as_handled()
			return
		var a := UiKeys.meaning(e, _ALL)
		if e is InputEventKey and not a and (e.keycode == KEY_SPACE or e.keycode == KEY_KP_ENTER):
			a = "act"
		if e is InputEventKey and a == "next" and e.shift_pressed:
			a = "prev"
		if not a:
			return
		if MOVES.has(a) and e is InputEventJoypadButton:
			_held = a
			_wait = FIRST_REPEAT
		key("act" if a == "mop" and e is InputEventKey and e.keycode == KEY_SPACE else a)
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
			Ui.cue("move")
	elif a == "act":
		if on.has_method("push"):
			on.push()
		elif on is BaseButton:
			on.pressed.emit()
		elif on is LineEdit:
			on.text_submitted.emit(on.text)
