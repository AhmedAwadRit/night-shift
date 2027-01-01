class_name UiScreen
extends Control
## One screen, or one thing laid over the shop. Data goes in through open() and refresh(); whatever the player does
## comes out of action_pressed. UiStack hands it keys by their meaning, so nothing in here knows about keyboards.

signal action_pressed(name: String, data: Dictionary)

var data := {}
## How dark the shop gets behind it, 0 to 1.
var veil := 0.62
## Another screen is in front of this one: the tickets along the bottom are put away until it has gone, or there would
## be two rows of them in one place.
var covered := false:
	set(v):
		covered = v
		_cover()
## Whether Back, or a click beside it, closes it.
var dismiss := true
var _built := false


func _init() -> void:
	theme = Ui.theme()
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP


func _ready() -> void:
	Ui.bus.changed.connect(_again)
	resized.connect(_again)


## Fill it for the first time.
func open(d: Dictionary) -> void:
	data = d
	_make()


## The same with newer data. Whatever was under your hand stays there.
func refresh(d: Dictionary) -> void:
	data.merge(d, true)
	_make()


func _again() -> void:
	if _built:
		_make()


func _make() -> void:
	var was := spot()
	for c in get_children():
		remove_child(c)
		c.queue_free()
	build()
	_built = true
	if covered:
		_cover()
	if was:
		hand_on.call_deferred(was)
	queue_redraw()


## Puts the pieces up. Everything in here is taken down again before the next call.
func build() -> void:
	pass


## The rail along the lower edge, your side of the counter: the tickets of a screen stand in it.
func foot() -> UiRail:
	var r := UiRail.new()
	r.align = 1
	add_child(r)
	r.set_anchors_and_offsets_preset(PRESET_BOTTOM_WIDE)
	r.grow_vertical = GROW_DIRECTION_BEGIN
	return r


func _cover() -> void:
	for c in get_children():
		if c is UiRail and (c.anchor_top > 0.5 or c.position.y > size.y * 0.5):
			c.visible = not covered


## Where the rail begins: everything else stays above it.
func floor_y() -> float:
	return size.y - 32.0 - (Ui.face("label").cap - 9.0)


## What gets your hand first.
func first() -> Control:
	return _find_first(self)


static func _find_first(n: Node) -> Control:
	for c in n.get_children():
		if c is Control and c.visible:
			if c.focus_mode == FOCUS_ALL and not (c is BaseButton and c.disabled):
				return c
			var f := _find_first(c)
			if f:
				return f
	return null


## The name of whatever is under your hand, so that it can be found again after everything is laid out anew.
func spot() -> String:
	var f := get_viewport().gui_get_focus_owner() if is_inside_tree() else null
	return str(f.get_meta("spot")) if f and is_ancestor_of(f) and f.has_meta("spot") else ""


## Put the hand on whatever has this name, or on the first thing there is.
func hand_on(name_: String) -> void:
	if not is_inside_tree():
		return
	var at := _named(self, name_)
	if not at:
		at = first()
	if at:
		at.grab_focus()


static func _named(n: Node, name_: String) -> Control:
	for c in n.get_children():
		if c is Control and c.visible and c.focus_mode == FOCUS_ALL and c.has_meta("spot") and str(c.get_meta("spot")) == name_:
			return c
		var f := _named(c, name_)
		if f:
			return f
	return null


## A key, by what it means. Return true to keep it.
func press(action: String) -> bool:
	if dismiss and (action == "back" or action == "pause"):
		back()
		return true
	return false


func back() -> void:
	act("back")


func act(name_: String, d := {}) -> void:
	action_pressed.emit(name_, d)


func _draw() -> void:
	if veil > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(Ui.NIGHT, veil))


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and dismiss and veil > 0.0:
		accept_event()
		back()
