class_name PrepScreen
extends UiScreen
## What is laid over the picture while something is made by hand: the slip with the order, a tag on whatever is under
## your hand, and how full it is. The things themselves are real and stand in the shop (PrepBench).
##
## In: prep, place (Callable: name of a thing -> where it is on the screen, in pixels), title, first (point out what comes
## next), hush (nothing on the slip: they ask for something nobody has written down yet).
## Out: done {grade, faults, made}, back.
## Mouse: point and press, hold to pour. Keys and pad: left and right choose, the action key does it, held to pour.

const REACH := 46.0

var prep: Prep
var at := ""
var _down := false
var _t := 0.0
var _note := ""
var _note_t := 0.0
var _out := false
var _things: Array[Dictionary] = []


func _init() -> void:
	super()
	veil = 0.0
	focus_mode = FOCUS_ALL
	set_meta("spot", "bench")


func open(d: Dictionary) -> void:
	prep = d.prep
	prep.happened.connect(_on)
	super(d)
	at = prep.next() if data.get("first", false) else ""
	_look()
	if not at and _things:
		at = _things[0].id
	_tell()


func build() -> void:
	var r := foot()
	var b: UiTicket = r.add(UiTicket.new("Leave it", back))
	b.key = "back"
	b.focus_mode = FOCUS_NONE


func first() -> Control:
	return self


## The things from left to right as they are on the screen.
func _look() -> void:
	_things = prep.things()
	_things.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return _spot(a.id).x < _spot(b.id).x)
	if at and not _things.any(func(t: Dictionary) -> bool: return t.id == at):
		at = ""


func _thing(id: String) -> Dictionary:
	for t in _things:
		if t.id == id:
			return t
	return {}


func _spot(id: String) -> Vector2:
	var px: Vector2 = data.place.call(id)
	return get_global_transform_with_canvas().affine_inverse() * px


func _tell() -> void:
	var t := _thing(at)
	if t:
		Ui.say(self, t.name, t.why if t.why else "Hold to pour" if t.hold else "")
	queue_redraw()


# ------------------------------------------------------------- hands

func press(action: String) -> bool:
	match action:
		"left", "right", "up", "down":
			if _down or not _things:
				return true
			var i := -1
			for j in _things.size():
				if _things[j].id == at:
					i = j
			var step := 1 if action == "right" or action == "down" else -1
			at = _things[posmod(i + step, _things.size())].id
			Ui.cue("move")
			_tell()
			return true
		"act":
			return true
	return super(action)


## The action key is held, so its letting go counts as well: UiStack asks this first.
func wants(e: InputEvent) -> bool:
	if not (e is InputEventKey or e is InputEventJoypadButton):
		return false
	# UiKeys only knows presses, and a tap that nobody closes runs over.
	var p := e
	if not e.is_pressed():
		p = e.duplicate()
		p.pressed = true
	var means := UiKeys.meaning(p, ["act"] as Array[String]) == "act"
	if not means:
		means = UiStack.ALWAYS.get(e.physical_keycode if e is InputEventKey else e.button_index, "") == "act"
	if not means:
		return false
	if e.is_pressed() and not e.is_echo():
		_take_hold()
	elif not e.is_pressed():
		_let_go()
	return true


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and not _down:
		var was := at
		var near := REACH
		for t in _things:
			var d := _spot(t.id).distance_to(e.position)
			if d < near:
				near = d
				at = t.id
		mouse_default_cursor_shape = CURSOR_POINTING_HAND if near < REACH else CURSOR_ARROW
		if at != was:
			_tell()
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		if not e.pressed:
			_let_go()
		elif _thing(at) and _spot(at).distance_to(e.position) < REACH:
			_take_hold()


func _take_hold() -> void:
	if _out or not at:
		return
	_down = true
	prep.press(at)
	_look()
	if data.get("first", false) and not prep.held and prep.next():
		at = prep.next()
	elif not at and _things:
		at = _things[floori(_things.size() / 2.0)].id
	_tell()


func _let_go() -> void:
	_down = false
	if prep.held and not prep.by_itself:
		prep.release()
	if data.get("first", false) and prep.next() and not _out:
		_look()
		at = prep.next()
	_tell()


## A window that lost the keyboard gets no letting go.
func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and _down:
		_let_go()


func back() -> void:
	prep.release()
	super()


func _on(what: String, id: String) -> void:
	# What is heard of it comes from the Prep itself: Sound.making().
	match what:
		"no":
			_say(_thing(id).get("why", ""))
			Ui.cue("no")
		"spill":
			_say("Over the edge. A new cup, and nothing is lost.")
			_down = false
		"take":
			_out = true
			var how := prep.done()
			get_tree().create_timer(0.34).timeout.connect(func() -> void: act("done", how))
	if what == "stop" or what == "spill" or what == "clear":
		_look()


func _say(s: String) -> void:
	_note = s
	_note_t = 2.4


func _process(dt: float) -> void:
	if not prep:
		return
	_t += dt
	_note_t = maxf(0.0, _note_t - dt)
	prep.tick(dt)
	queue_redraw()


# ------------------------------------------------------------- what is drawn

func _draw() -> void:
	if not prep or _out:
		return
	_draw_slip()
	_draw_level()
	_draw_gauge()
	for t in _things:
		if t.id != at:
			_dot(t)
	var t := _thing(at)
	if t and not prep.held:
		_tag(t)
	if _note_t > 0.0:
		var w := Ui.face("bold").wide(_note) + 20.0
		var box := Rect2(floorf((size.x - w) / 2.0), floor_y() - 40.0, w, 22.0 + Ui.face("bold").cap - 8.0)
		Ui.nine(self, "slip", box)
		Ui.text(self, "bold", box.position + Vector2(0, 7), _note, Ui.INK, 1, w)


func _draw_slip() -> void:
	var lines: Array[String] = ["Not on the list.", "Ask, or try something."] if data.get("hush", false) else prep.slip()
	var title: String = data.get("title", "Coffee")
	var f := Ui.face("read")
	var w := maxf(92.0, Ui.face("strong").wide(title) + 24.0)
	for l in lines:
		w = maxf(w, f.wide(l) + 26.0)
	var h := 34.0 + Ui.face("strong").cap - 11.0 + lines.size() * f.line
	var box := Rect2(14, 14, ceilf(w), h)
	Ui.paper(self, box, true, true)
	Ui.text(self, "strong", box.position + Vector2(12, 10), title, Ui.INK)
	var y := box.position.y + 18.0 + Ui.face("strong").cap
	for l in lines:
		draw_rect(Rect2(box.position.x + 12, y + floorf(f.cap / 2.0), 3, 3), Ui.INK)
		Ui.text(self, "read", Vector2(box.position.x + 19, y), l, Ui.INK)
		y += f.line


## How full: a measure beside the cup, with the place marked where it is enough.
func _draw_level() -> void:
	if not prep.has_method("level") or not prep.made.get("cup") or prep.made.lid:
		return
	var p := _spot("take")
	var box := Rect2((p + Vector2(48, -34)).floor(), Vector2(9, 68))
	draw_rect(box.grow(1), Ui.NIGHT)
	draw_rect(box, Color("#1d302c"))
	var inner := box.grow(-1)
	var ok := Rect2(inner.position.x, inner.end.y - inner.size.y * 1.0, inner.size.x, inner.size.y * (1.0 - CoffeePrep.ENOUGH))
	draw_rect(ok, Color(Ui.MINT, 0.35))
	var y := inner.end.y
	for part: Array in [[prep.made.black, Color("#6b3a1f")], [prep.made.water, Color("#c9d8d2").lerp(Color("#a0562a"), prep.made.brew)], [prep.made.milk, Color("#f3ebd5")]]:
		var high := roundf(inner.size.y * minf(part[0], 1.0))
		draw_rect(Rect2(inner.position.x, y - high, inner.size.x, high), part[1])
		y -= high
	for s: float in [ok.position.y, ok.end.y]:
		draw_rect(Rect2(box.position.x - 3, roundf(s), box.size.x + 6, 1), Ui.LIGHT)
	var say: String = prep.waits() if prep.has_method("waits") else ""
	if say:
		Ui.text(self, "tiny", Vector2(box.end.x + 6, box.end.y - 8), say, Ui.LIGHT)


## How far it is, with the stretch marked where it is right.
func _draw_gauge() -> void:
	var g := prep.gauge()
	if not g:
		return
	var box := Rect2((_spot(g.at) + Vector2(40, -40)).floor(), Vector2(11, 76))
	box.position = box.position.clamp(Vector2(4, 4), size - box.size - Vector2(60, 4))
	draw_rect(box.grow(1), Ui.NIGHT)
	draw_rect(box, Color("#1d302c"))
	var inner := box.grow(-1)
	var up := func(k: float) -> float: return roundf(inner.end.y - inner.size.y * clampf(k, 0.0, 1.0))
	var in_it: bool = g.v >= g.from and g.v <= g.to
	draw_rect(Rect2(inner.position.x, up.call(g.to), inner.size.x, up.call(g.from) - up.call(g.to)), Color(Ui.MINT, 0.4))
	draw_rect(Rect2(inner.position.x + 3, up.call(g.v), inner.size.x - 6, inner.end.y - up.call(g.v)), Ui.MINT if in_it else Ui.LIGHT)
	for k: float in [g.from, g.to, 0.5] if g.get("half", false) else [g.from, g.to]:
		draw_rect(Rect2(box.position.x - 3, up.call(k), box.size.x + 6, 1), Ui.LIGHT)
	draw_rect(Rect2(box.position.x - 5, up.call(g.v) - 1, box.size.x + 10, 2), Ui.LIGHT)
	if g.word:
		Ui.text(self, "label", Vector2(box.end.x + 7, clampf(up.call(g.v) - 5.0, box.position.y, box.end.y - 10.0)), g.word, Ui.LIGHT)


func _dot(t: Dictionary) -> void:
	var p := _spot(t.id).floor()
	var c := Color(Ui.LIGHT, 0.3 if t.why else 0.85)
	draw_rect(Rect2(p - Vector2(4, 3), Vector2(8, 6)), Color(Ui.NIGHT, 0.7))
	draw_rect(Rect2(p - Vector2(3, 4), Vector2(6, 8)), Color(Ui.NIGHT, 0.7))
	draw_rect(Rect2(p - Vector2(3, 2), Vector2(6, 4)), c)
	draw_rect(Rect2(p - Vector2(2, 3), Vector2(4, 6)), c)


func _tag(t: Dictionary) -> void:
	var p := _spot(t.id).floor()
	var cap := {} if UiKeys.device == "touch" else UiKeys.cap("act")
	var word: String = t.name
	var more: String = t.why if t.why else "hold" if t.hold and not prep.held else ""
	var f := Ui.face("label")
	var kw := UiKeys.wide(cap) + 5.0 if cap and not t.why else 0.0
	var mw := Ui.face("tiny").wide(more) + 6.0 if more else 0.0
	var w := ceilf(kw + f.wide(word) + mw + 14.0)
	var h := maxf(20.0, f.cap + 12.0)
	var lift := 0.0
	if data.get("first", false) and t.id == prep.next() and Ui.motion and not _down:
		lift = roundf(absf(sin(_t * 4.0)) * 3.0)
	var box := Rect2(clampf(p.x - floorf(w / 2.0), 4.0, size.x - w - 4.0), p.y - h - 9.0 - lift, w, h)
	Ui.nine(self, "slip", box)
	draw_colored_polygon([Vector2(p.x - 4, box.end.y - 1), Vector2(p.x + 4, box.end.y - 1), Vector2(p.x, box.end.y + 4)] as PackedVector2Array, Ui.LIGHT)
	var x := box.position.x + 7.0
	if kw:
		UiKeys.draw(self, cap, Vector2(x, box.position.y + floorf((h - 16.0) / 2.0)))
		x += kw
	x += Ui.text(self, "label", Vector2(x, box.position.y + floorf((h - f.cap) / 2.0)), word, Ui.INK) + 6.0
	if more:
		Ui.text(self, "tiny", Vector2(x, box.position.y + floorf((h - Ui.face("tiny").cap) / 2.0)), more, Color("#6a5f4c"))
