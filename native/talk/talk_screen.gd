class_name TalkScreen
extends UiScreen
## Somebody at the counter who wants more than to buy something: what they say, large enough to read at ease, and what
## can be answered, as tickets one above the other. The shop stays in sight above it.
##
## In: talk (Talk), head (Callable -> where their head is on the screen, in pixels), who (what they are called, or ""),
## card (the clerk has the card with the code on it: letters stand under the knocks).
## Out: over {talk}. Signals: speaks(text) when they begin to say something, beat(down) for every knock, and before the
## first of them knocks(beats, in so many seconds), for whoever has to be in time; no beats when they leave off.

signal speaks(text: String)
signal beat(down: bool)
signal knocks(beats: Array, wait: float)

const SPEED := 62.0
const WIDE := 300.0
## Where on a wide screen whoever is talking stands, as a share of its width, and how much is kept free for them. What the
## floor shows of them is at least as interesting as what they say, so nothing lies on it.
const STAND := 0.575
const FREE := 50.0

var talk: Talk
var _printed := 0.0
var _ink: UiInk
var _beats: Array[PackedFloat64Array] = []
var _t := 0.0
var _down := false
var _at := ""
var _said := ""
var _list := VBoxContainer.new()


func _init() -> void:
	super()
	veil = 0.0
	dismiss = false


func open(d: Dictionary) -> void:
	talk = d.talk
	super(d)
	_begin()


## Where the camera has to be for that: their feet in the middle, all of them above it and all of them below.
static func pose(g: Guest, window: Vector2) -> Dictionary:
	var view := 3.75
	var k := deg_to_rad(28.0)
	var aside := (STAND - 0.5) * view * window.x / window.y if window.x > window.y else 0.0
	return {"target": Vector3(g.x - cos(k) * aside, 0.0, g.z + sin(k) * aside), "view": view}


func _wide() -> bool:
	return size.x >= 560.0


## Whatever they do next: said, seen or knocked.
func _begin() -> void:
	_at = talk.at
	_printed = 0.0 if Ui.motion else 1e6
	_said = talk.said() if talk.said() else talk.seen()
	_beats = Morse.beats(talk.morse())
	_t = -0.35
	_down = false
	# A moment later: nobody is listening yet while this is being opened.
	knocks.emit.call_deferred(_beats, -_t)
	if talk.said():
		speaks.emit.call_deferred(talk.said())
	_make()


func build() -> void:
	_list = VBoxContainer.new()
	_list.add_theme_constant_override("separation", 3)
	_list.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_list)
	var all := talk.choices()
	for i in all.size():
		var t := UiTicket.new(all[i].text, _answer.bind(i))
		t.role = "read"
		# Something one does rather than says.
		if all[i].has("act"):
			t.picture = {"look": "eye", "hand": "small_hand"}[all[i].act]
		t.named("a%d" % i)
		_list.add_child(t)
	if not all:
		var t := UiTicket.new("Go on" if talk.node().has("then") else "All right", _on)
		t.key = "act"
		t.named("on")
		_list.add_child(t)
	if _beats:
		var t := UiTicket.new("Once more", _again)
		t.key = "turn"
		t.look = "need"
		t.named("again")
		_list.add_child(t)
	var w := 0.0
	for t: Control in _list.get_children():
		w = maxf(w, t.get_combined_minimum_size().x)
	for t: UiTicket in _list.get_children():
		t.least = w
	_lay()


func _lay() -> void:
	var tall := 0.0
	for t: Control in _list.get_children():
		tall += t.get_combined_minimum_size().y + 3.0
	var w: float = _list.get_child(0).get_combined_minimum_size().x if _list.get_child_count() else 0.0
	_list.size = Vector2(w, tall)
	var box := _slip()
	if _wide() and size.x * STAND + FREE + w <= size.x - 8.0:
		_list.position = Vector2(size.x * STAND + FREE, size.y - tall - 14.0).floor()
		return
	_list.position = Vector2(minf(box.end.x + 10.0, size.x - w - 12.0), minf(box.position.y, size.y - tall - 14.0)).floor()
	if box.end.x + 10.0 > size.x - w - 12.0:
		# No room beside it: under it.
		_list.position = Vector2(size.x - w - 12.0, size.y - tall - 14.0).floor()


func _code_high() -> float:
	return 0.0 if not _beats else 30.0 if data.get("card", false) else 18.0


## Where their words lie: low, left of the middle, never over their face.
func _slip() -> Rect2:
	var room := minf(WIDE + 50.0 * Ui.text_size, size.x * 0.56)
	if _wide():
		room = minf(room, size.x * STAND - FREE - 8.0)
	_ink = UiInk.lay(_said, "story" if size.x >= 560.0 else "read", room - 24.0)
	var h := maxf(40.0, _ink.size.y + 22.0 + _code_high())
	if _wide():
		return Rect2(Vector2(maxf(8.0, size.x * STAND - FREE - room), size.y - h - 16.0).floor(), Vector2(room, h).ceil())
	return Rect2(Vector2(maxf(12.0, floorf(size.x * 0.5 - room - 4.0)), size.y - h - 16.0).floor(), Vector2(room, h).ceil())


func first() -> Control:
	return UiScreen._named(self, "a0") if talk.choices() else UiScreen._named(self, "on")


func press(action: String) -> bool:
	if action == "turn" and _beats:
		_again()
		return true
	if action == "act" and not _whole():
		# Show all of it first, so that nobody answers what they have not read.
		_printed = 1e6
		queue_redraw()
		return true
	return action == "back"


func _whole() -> bool:
	return _printed >= _said.length()


func _on() -> void:
	if not _whole():
		_printed = 1e6
		queue_redraw()
		return
	talk.next()
	_step()


func _answer(i: int) -> void:
	if not _whole():
		_printed = 1e6
		queue_redraw()
		return
	talk.answer(i)
	_step()


func _step() -> void:
	if _down:
		beat.emit(false)
	if talk.over:
		act("over", {"talk": talk})
	else:
		_begin()


func _again() -> void:
	_t = -0.12
	knocks.emit(_beats, -_t)


func _process(dt: float) -> void:
	if not talk or talk.over:
		return
	if _printed < 1e5:
		_printed += dt * SPEED
		queue_redraw()
	if _beats and _t < Morse.length(_beats) + 0.2:
		_t += dt
		var d := Morse.down(_beats, _t)
		if d != _down:
			_down = d
			beat.emit(d)
		queue_redraw()


func _draw() -> void:
	super()
	if not talk:
		return
	var box := _slip()
	var heard := talk.said() != ""
	if heard:
		Ui.nine(self, "slip", box)
		if data.has("head"):
			_thread(box)
	else:
		# Not words: what one sees. No ticket for that.
		draw_rect(box, Color(Ui.NIGHT, 0.86))
		draw_rect(Rect2(box.position, Vector2(2, box.size.y)), Ui.TEAL)
	var ink := Ui.TEXT if heard else Ui.LIGHT
	if _said:
		_ink.draw(self, box.position + Vector2(12, 11 + _code_high()), ink, int(_printed))
	if _beats:
		_code(box.position + Vector2(12, 10), box.size.x - 24.0, ink)


## The knocks as they are written, lit up as they are made. With the card, each letter stands under its own.
func _code(p: Vector2, room: float, ink: Color) -> void:
	var words := talk.morse()
	var unit := 3.0
	while unit > 1.0 and _code_wide(words, unit) > room:
		unit -= 1.0
	var x := p.x
	var n := 0
	for i in words.length():
		if words[i] == " ":
			x += unit * 4.0
			continue
		var from := x
		for m: String in Morse.CODE[words[i]]:
			var w := unit * (1.0 if m == "." else 3.0)
			var now: bool = _t >= _beats[n][0] and _t < _beats[n][1]
			var been: bool = _t >= _beats[n][1]
			draw_rect(Rect2(x, p.y, w, 5), Ui.AMBER if now else ink if been else Color(ink, 0.35))
			x += w + unit
			n += 1
		if data.get("card", false):
			Ui.text(self, "tiny", Vector2(from, p.y + 10), words[i], Ui.AMBER if talk.said() == "" else Ui.INK, 1, x - unit - from)
		x += unit * 2.0


static func _code_wide(words: String, unit: float) -> float:
	var w := 0.0
	for c in words:
		w += 4.0 if c == " " else 2.0
		for m: String in Morse.CODE.get(c, ""):
			w += 2.0 if m == "." else 4.0
	return w * unit


## A corner of the ticket pulled towards whoever says it.
func _thread(box: Rect2) -> void:
	var to: Vector2 = get_global_transform_with_canvas().affine_inverse() * (data.head.call() as Vector2)
	var x := clampf(to.x, box.position.x + 20.0, box.end.x - 20.0)
	for i in 9:
		var lean := signf(to.x - x) * floorf(i / 2.0)
		draw_rect(Rect2(x - 9.0 + i + lean, box.position.y - i, 18.0 - i * 2.0, 1), Ui.INK)
		draw_rect(Rect2(x - 7.0 + i + lean, box.position.y + 1.0 - i, maxf(0.0, 14.0 - i * 2.0), 1), Color("#f8f4e8"))
