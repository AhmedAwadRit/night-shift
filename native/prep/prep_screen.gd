class_name PrepScreen
extends UiScreen
## What is laid over the picture while something is made by hand: the slip with the order, a tag on whatever is under
## your hand, and how full it is. The things themselves are real and stand in the shop (PrepBench).
##
## In: prep, place (Callable: name of a thing -> where it is on the screen, in pixels), title, first (the hand goes to what
## comes next by itself), guide (and it is said what that is), hush (nothing on the slip: they ask for something nobody has written down yet).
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
## What is printed on the box and what the oven shows, where there is an oven.
var _oven: UiOven = null
## What to do next: the first few times at once, and after that only for somebody who stands there.
var _how := UiHint.new()
var _idle := 0.0
var _right := false
const WONDERS := 5.0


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
	_pick_corner()
	_tell()


func build() -> void:
	var r := foot()
	var b: UiTicket = r.add(UiTicket.new("Leave it", back))
	b.key = "back"
	b.focus_mode = FOCUS_NONE
	_how = UiHint.new()
	add_child(_how)
	_oven = null
	if prep is MealPrep or prep is WarmPrep:
		_oven = UiOven.new()
		add_child(_oven)
		_oven.refit()
		_oven.position = Vector2(14, _slip_box().end.y + 10.0)
		_read_oven()


func _read_oven() -> void:
	var dish: String = prep.made.get("dish", "")
	_oven.show_(prep, dish if dish else at if MealPrep.DISHES.has(at) else "")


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
	var was := _spot(at)
	prep.press(at)
	_look()
	if data.get("first", false) and not prep.held and prep.next():
		at = prep.next()
	elif not at:
		at = _near(was)
	_tell()


## The hand stays where it is and lies on whatever can be done there now. On starting again it never lies by itself.
func _near(from: Vector2) -> String:
	var best := ""
	var near := INF
	for t in _things:
		var d := _spot(t.id).distance_to(from)
		if d < near and not t.why and t.id != "clear" and t.id != "again":
			near = d
			best = t.id
	return best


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
	elif what == "ring":
		# It is done by itself. What the hand lay on was for stopping it.
		_look()
		if not at:
			at = prep.next()
		_tell()


func _say(s: String) -> void:
	_note = s
	_note_t = 2.4


func _process(dt: float) -> void:
	if not prep:
		return
	_t += dt
	_note_t = maxf(0.0, _note_t - dt)
	prep.tick(dt)
	_idle = 0.0 if _down or prep.held or not prep.next() else _idle + dt
	_say_how()
	if _oven:
		_read_oven()
	queue_redraw()


## In Odete's hand, in the corner where nothing is worked with.
func _say_how() -> void:
	var s := ""
	if not _out and not data.get("hush", false) and (data.get("guide", false) or _idle > WONDERS):
		s = prep.how()
		if UiKeys.device == "touch":
			s = s.replace("{hold}", "Keep your finger on it").replace("{press}", "Tap")
		else:
			s = s.replace("{hold}", "Hold {act}").replace("{press}", "Press {act}")
	_how.size.x = [176.0, 204.0, 246.0][Ui.text_size]
	_how.say(s)
	_how.position = Vector2(size.x - _how.size.x - 14.0 if _right else 14.0, floor_y() - _how.size.y - 10.0).floor()


## The note goes to the left, unless something one works with is there.
func _pick_corner() -> void:
	_how.size.x = [176.0, 204.0, 246.0][Ui.text_size]
	var box := Rect2(0.0, floor_y() - 110.0, _how.size.x + 30.0, 110.0)
	var other := Rect2(size.x - box.size.x, box.position.y, box.size.x, box.size.y)
	var count := func(r: Rect2) -> int: return _things.filter(func(t: Dictionary) -> bool: return r.has_point(_spot(t.id))).size()
	_right = count.call(box) > count.call(other)


# ------------------------------------------------------------- what is drawn

func _draw() -> void:
	if not prep or _out:
		return
	_draw_slip()
	var named := prep.choices()
	if prep.held:
		named.clear()
	for t in _things:
		if t.id != at and not named.has(t.id):
			_dot(t)
	_draw_level()
	_draw_gauge()
	var t := _thing(at)
	var taken: Array[Rect2] = []
	if t and not prep.held:
		taken.append(_tag(t))
	for id in named:
		if id != at and _thing(id):
			taken.append(_label(_thing(id), taken))
	if _note_t > 0.0:
		var w := Ui.face("bold").wide(_note) + 20.0
		var box := Rect2(floorf((size.x - w) / 2.0), floor_y() - 40.0, w, 22.0 + Ui.face("bold").cap - 8.0)
		Ui.nine(self, "slip", box)
		Ui.text(self, "bold", box.position + Vector2(0, 7), _note, Ui.INK, 1, w)


func _slip_says() -> Array[String]:
	return ["Not on the list.", "Ask, or try something."] if data.get("hush", false) else prep.slip()


func _slip_box() -> Rect2:
	var lines := _slip_says()
	var f := Ui.face("read")
	var w := maxf(92.0, Ui.face("strong").wide(data.get("title", "Coffee")) + 24.0)
	for l in lines:
		w = maxf(w, f.wide(l) + 26.0)
	return Rect2(14, 14, ceilf(w), 34.0 + Ui.face("strong").cap - 11.0 + lines.size() * f.line)


func _draw_slip() -> void:
	var lines := _slip_says()
	var title: String = data.get("title", "Coffee")
	var f := Ui.face("read")
	var box := _slip_box()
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
	var inner := _tube((_spot("take") + Vector2(42, -50)).floor(), CoffeePrep.ENOUGH, 1.0)
	var y := inner.end.y
	for part: Array in [[prep.made.black, Color("#6b3a1f")], [prep.made.water, Color("#c9d8d2").lerp(Color("#a0562a"), prep.made.brew)], [prep.made.milk, Color("#f3ebd5")]]:
		var high := roundf(inner.size.y * minf(part[0], 1.0))
		_fill(Rect2(inner.position.x, y - high, inner.size.x, high), part[1])
		y -= high
	_mark(inner, CoffeePrep.ENOUGH, 1.0)
	var say: String = prep.waits() if prep.has_method("waits") else ""
	if say:
		_word(inner, 0.12, say)


## How far it is, with the stretch marked where it is right, and a word for how it is now.
func _draw_gauge() -> void:
	var g := prep.gauge()
	# The oven says it in figures.
	if not g or _oven:
		return
	# Clear of the tag on the thing it belongs to, whether that is there now or not.
	var aside := maxf(40.0, _tag_wide(_thing(g.at)) / 2.0 + 10.0) if _thing(g.at) else 40.0
	var at_ := (_spot(g.at) + Vector2(aside, -44)).clamp(Vector2(4, 4), size - Vector2(30.0 + Ui.face("label").wide(g.word) + 12.0, 130)).floor()
	var inner := _tube(at_, g.from, g.to)
	var in_it: bool = g.v >= g.from and g.v <= g.to
	var high := roundf(inner.size.y * clampf(g.v, 0.0, 1.0))
	_fill(Rect2(inner.position.x, inner.end.y - high, inner.size.x, high), Ui.MINT if in_it else Color("#ffd04a") if g.v < g.from else Color("#e8603c"))
	_mark(inner, g.from, g.to)
	if g.get("half", false):
		# Where one half ends and the other begins.
		draw_rect(Rect2(inner.position.x - 3, roundf(inner.get_center().y), inner.size.x + 6, 1), Ui.LIGHT)
	if g.word:
		_word(inner, g.v, g.word)


## An empty measure: glass in a case like the till's. Gives back the inside of the glass.
func _tube(at_: Vector2, from: float, to: float) -> Rect2:
	var box := Rect2(at_, Vector2(18, 84))
	Ui.nine(self, "case_till", box)
	var inner := box.grow_individual(-5, -5, -5, -5)
	draw_rect(inner.grow(1), Ui.NIGHT)
	draw_rect(inner, Color("#12201c"))
	draw_rect(_stretch(inner, from, to), Color(Ui.MINT, 0.3))
	return inner


func _stretch(inner: Rect2, from: float, to: float) -> Rect2:
	var top := roundf(inner.end.y - inner.size.y * minf(to, 1.0))
	return Rect2(inner.position.x, top, inner.size.x, roundf(inner.end.y - inner.size.y * from) - top)


func _fill(r: Rect2, c: Color) -> void:
	if r.size.y < 1.0:
		return
	draw_rect(r, c)
	draw_rect(Rect2(r.position, Vector2(2, r.size.y)), c.lightened(0.35))
	draw_rect(Rect2(r.end.x - 2, r.position.y, 2, r.size.y), c.darkened(0.3))
	draw_rect(Rect2(r.position, Vector2(r.size.x, 1)), Ui.LIGHT)


## A bracket beside the glass: between these two is right.
func _mark(inner: Rect2, from: float, to: float) -> void:
	var s := _stretch(inner, from, to)
	var x := inner.end.x + 7.0
	draw_rect(Rect2(x - 3, s.position.y - 1, 6, s.size.y + 2), Ui.NIGHT)
	draw_rect(Rect2(x, s.position.y, 2, s.size.y), Ui.MINT)
	for y: float in [s.position.y, s.end.y - 2.0]:
		draw_rect(Rect2(x - 2, y, 4, 2), Ui.MINT)


## What it is now, on a bit of paper that goes up with it.
func _word(inner: Rect2, v: float, s: String) -> void:
	var f := Ui.face("label")
	var h := f.cap + 9.0
	var y := clampf(inner.end.y - inner.size.y * clampf(v, 0.0, 1.0) - h / 2.0, inner.position.y - 4.0, inner.end.y + 4.0 - h)
	var box := Rect2(inner.end.x + 15.0, floorf(y), ceilf(f.wide(s)) + 12.0, h)
	Ui.nine(self, "slip", box)
	Ui.text(self, "label", box.position + Vector2(6, 5), s, Ui.INK)


func _tag_wide(t: Dictionary) -> float:
	var cap := {} if UiKeys.device == "touch" else UiKeys.cap("act")
	var more: String = t.why if t.why else "hold" if t.hold and not prep.held else ""
	return ceilf((UiKeys.wide(cap) + 5.0 if cap and not t.why else 0.0) + Ui.face("label").wide(t.name) + (Ui.face("tiny").wide(more) + 6.0 if more else 0.0) + 14.0)


func _dot(t: Dictionary) -> void:
	var p := _spot(t.id).floor()
	var c := Color(Ui.LIGHT, 0.3 if t.why else 0.85)
	draw_rect(Rect2(p - Vector2(4, 3), Vector2(8, 6)), Color(Ui.NIGHT, 0.7))
	draw_rect(Rect2(p - Vector2(3, 4), Vector2(6, 8)), Color(Ui.NIGHT, 0.7))
	draw_rect(Rect2(p - Vector2(3, 2), Vector2(6, 4)), c)
	draw_rect(Rect2(p - Vector2(2, 3), Vector2(4, 6)), c)


## The name of something one could choose as well, clear of the others.
func _label(t: Dictionary, clear_of: Array[Rect2]) -> Rect2:
	var p := _spot(t.id).floor()
	var f := Ui.face("label")
	var w := ceilf(f.wide(t.name)) + 12.0
	var h := f.cap + 10.0
	var box := Rect2(clampf(p.x - floorf(w / 2.0), 4.0, size.x - w - 4.0), p.y - h - 9.0, w, h)
	for i in 4:
		for r in clear_of:
			if box.grow(1.0).intersects(r):
				box.position.y = r.position.y - h - 4.0
	draw_rect(Rect2(p.x - 1.0, box.end.y - 1.0, 2.0, maxf(0.0, p.y - box.end.y)), Ui.LIGHT)
	Ui.nine(self, "slip", box)
	Ui.text(self, "label", box.position + Vector2(6.0, 5.0), t.name, Ui.INK)
	return box


func _tag(t: Dictionary) -> Rect2:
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
	return box
