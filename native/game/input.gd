class_name Controls
extends Node
## Keys, mouse, controller and touch, boiled down to what the clerk understands. Which key means what is
## for UiKeys to say, so whatever the player has changed there counts here.
##
## A press that a screen of the interface has a use for never gets this far. Presses are remembered until
## the rules take their next step, so none is lost however fast or slowly the picture is drawn.

## A short press on the shop, with the mouse or a finger.
signal tapped(at: Vector2)
## down, move and up while pressed on the shop, hover without pressing, off when it is over something else.
signal pointed(what: String, at: Vector2)
## notes, pause or inspect, and window for the whole screen and back.
signal asked(what: String)

const WALK := {"up": Vector2(0, 1), "down": Vector2(0, -1), "left": Vector2(-1, 0), "right": Vector2(1, 0)}
const NIGHT: Array[String] = ["act", "mop", "cycle", "sorry", "inspect", "skip", "notes", "pause"]
## Held longer than this it is no tap any more, but somebody to follow.
const LONG := 0.35
const DEAD := 0.2


class Hold:
	var at: Vector2
	var from: Vector2
	var t := 0.0
	var moved := false
	## With the right button: mop on the way.
	var right := false


## Whether the shop is listening at all. Closed during a cut and under a sheet.
var open := false:
	set(v):
		if v != open:
			open = v
			release()
## Press the mop key once for on and once for off.
var toggles := false
## The mop is held down by its button on the screen, or by a toggle.
var mop_on := false
## The mouse button or finger on the shop, or null.
var hold: Hold
## Screen pixels to one pixel of the interface. How far a finger may slip is measured in those.
var grain := 3.0

var _keys: Dictionary[int, bool] = {}
var _buttons: Dictionary[String, bool] = {}
var _stick := Vector2.ZERO
var _acts := 0
var _cycles := 0
var _skips := 0
var _sorries := 0
var _hovered := false


## Everything let go of, as when the window goes away.
func release() -> void:
	_keys.clear()
	_buttons.clear()
	_acts = 0
	_cycles = 0
	_skips = 0
	_sorries = 0
	if hold:
		hold = null
		pointed.emit("off", Vector2.ZERO)


## The same as pressing it: for the tickets on the screen, and for tests.
func press(what: String) -> void:
	match what:
		"act":
			_acts += 1
		"cycle":
			_cycles += 1
		"skip":
			_skips += 1
		"sorry":
			_sorries += 1
		"mop":
			if toggles:
				mop_on = not mop_on
		"notes", "pause", "inspect":
			asked.emit(what)


## Held rather than tapped: the clerk follows.
func dragging() -> bool:
	return hold != null and (hold.moved or hold.right or hold.t > LONG)


func held(action: String) -> bool:
	for k: int in UiKeys.bound[action][0]:
		if _keys.has(k):
			return true
	for b: String in UiKeys.bound[action][1]:
		if _buttons.has(b):
			return true
	return false


## What has been asked for since the last time. `yaw` is the camera's, in radians, so that up is away from you.
func read(yaw: float) -> NightInput:
	var v := Vector2(_stick.x if absf(_stick.x) > DEAD else 0.0, -_stick.y if absf(_stick.y) > DEAD else 0.0)
	for a: String in WALK:
		if held(a):
			v += WALK[a]
	v = v.limit_length()
	var s := sin(yaw)
	var c := cos(yaw)
	var i := NightInput.new()
	i.mx = v.x * c - v.y * s
	i.mz = -v.x * s - v.y * c
	i.mop = mop_on or (held("mop") and not toggles) or (hold != null and hold.right)
	i.act = _acts > 0
	i.cycle = _cycles
	i.skip = _skips > 0
	i.sorry = _sorries > 0
	_acts = 0
	_cycles = 0
	_skips = 0
	_sorries = 0
	return i


# ------------------------------------------------------------- what comes in

func _process(dt: float) -> void:
	if hold:
		hold.t += dt


## Once pressed on the shop, a drag is the shop's wherever it goes. This comes before the interface gets anything,
## which would take the Enter of Alt and Enter for its own.
func _input(e: InputEvent) -> void:
	# F11, Alt and Enter, and what a Mac has for it: control, command and F.
	if e is InputEventKey and e.pressed and not e.echo and (e.keycode == KEY_F11 or e.alt_pressed and e.keycode in [KEY_ENTER, KEY_KP_ENTER]
			or e.ctrl_pressed and e.meta_pressed and e.keycode == KEY_F):
		asked.emit("window")
		get_viewport().set_input_as_handled()
		return
	if e is InputEventJoypadMotion:
		_axis(e)
	if not hold:
		return
	if e is InputEventMouseMotion:
		hold.at = e.position
		if hold.at.distance_to(hold.from) > grain * 4.7:
			hold.moved = true
		pointed.emit("move", hold.at)
	elif e is InputEventMouseButton and not e.pressed and e.button_index == (MOUSE_BUTTON_RIGHT if hold.right else MOUSE_BUTTON_LEFT):
		var h := hold
		hold = null
		pointed.emit("up", e.position)
		if not h.moved and not h.right and h.t < LONG:
			tapped.emit(e.position)


func _axis(e: InputEventJoypadMotion) -> void:
	match e.axis:
		JOY_AXIS_LEFT_X:
			_stick.x = e.axis_value
		JOY_AXIS_LEFT_Y:
			_stick.y = e.axis_value
		JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT:
			var which := "lt" if e.axis == JOY_AXIS_TRIGGER_LEFT else "rt"
			if e.axis_value <= 0.5:
				_buttons.erase(which)
			elif open and not _buttons.has(which):
				_buttons[which] = true
				_down(UiKeys.meaning(e, NIGHT))


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		if open and not hold:
			_hovered = true
			pointed.emit("hover", e.position)
	elif e is InputEventMouseButton:
		if open and e.pressed and not hold and (e.button_index == MOUSE_BUTTON_LEFT or e.button_index == MOUSE_BUTTON_RIGHT):
			hold = Hold.new()
			hold.at = e.position
			hold.from = e.position
			hold.right = e.button_index == MOUSE_BUTTON_RIGHT
			pointed.emit("down", e.position)
	elif e is InputEventKey:
		var k: int = e.physical_keycode if e.physical_keycode else e.keycode
		if not e.pressed:
			_keys.erase(k)
		elif open and not (e.ctrl_pressed or e.alt_pressed or e.meta_pressed):
			# Somebody who held on to a key while a sheet was open is still walking when it closes.
			if e.echo and not _walks(k):
				return
			var new := not _keys.has(k)
			_keys[k] = true
			if new:
				_down(UiKeys.meaning(e, NIGHT))
	elif e is InputEventJoypadButton:
		var b: String = UiKeys.PAD_BUTTONS.get(e.button_index, "")
		if not e.pressed:
			_buttons.erase(b)
		elif open and b:
			_buttons[b] = true
			_down(UiKeys.meaning(e, NIGHT))


func _walks(k: int) -> bool:
	return WALK.keys().any(func(a: String) -> bool: return UiKeys.bound[a][0].has(k))


func _down(what: String) -> void:
	if what:
		press(what)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_MOUSE_EXIT and _hovered:
		_hovered = false
		if not hold:
			pointed.emit("off", Vector2.ZERO)
	elif what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		release()
		_stick = Vector2.ZERO
