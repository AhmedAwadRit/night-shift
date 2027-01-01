class_name UiHouse
extends UiScreen
## Odete's card by the clock: what is not done in here at night. It has been hanging there for years, and every night
## there is one more line on it: the old ones in ink that has gone brown, the new one as if she had only just put the pen down.
##
## In: rules [{id, text, new}] as House.card gives them, night, and if you like inspector (a line on a note stuck to it;
## on his nights it is there by itself), and special {name, card}: what is on tonight, on a sheet of its own that is larger
## than all the rest. Out: done.

const OLD := Color("#66523e")
## Letters a second.
const WRITES := 75.0

var _card: Card
## There is no room for both: the sheet about tonight comes first, and the card after it.
var _first := false


func _init() -> void:
	super()
	veil = 0.62


func build() -> void:
	var w: float = [286.0, 326.0, 392.0][Ui.text_size]
	var night: int = data.get("night", 1)
	_card = Card.new()
	_card.lay(data.get("rules", []), w)
	if _built or not Ui.motion:
		_card.written = 1e6
	add_child(_card)
	var tonight: Special = null
	var wide := w
	if data.get("special"):
		var least: float = [238.0, 262.0, 330.0][Ui.text_size]
		var both := w + least + 20.0 <= size.x
		if not both and not _built:
			_first = true
		elif both:
			_first = false
		if both or _first:
			tonight = Special.new()
			tonight.lay(data.special, least if both else minf(size.x - 24.0, 420.0))
			add_child(tonight)
		if both:
			wide += tonight.size.x - 10.0
		elif _first:
			# One after the other.
			_card.visible = false
			_card.written = 1e6
			tonight.position = Vector2(floorf((size.x - tonight.size.x) / 2.0), floorf(maxf(8.0, (floor_y() - tonight.size.y) / 2.0)))
	var note: UiNote.Paper = null
	var line: String = data.get("inspector", Data.INSPECTOR if Inspector.due(night) else "")
	var high := _card.size.y
	if line and not _first:
		note = UiNote.Paper.new()
		note.text = line
		add_child(note)
		note.lay([196.0, 226.0, 270.0][Ui.text_size], 120.0)
		high += note.size.y - 12.0
	_card.position = Vector2(floorf((size.x - wide) / 2.0) + wide - w, floorf(maxf(10.0, (floor_y() - high) / 2.0)))
	if tonight and not _first:
		# On the left, where one begins to read, and over the edge of the card.
		tonight.position = Vector2(floorf((size.x - wide) / 2.0), floorf(clampf(_card.position.y + 14.0, 8.0, maxf(8.0, floor_y() - tonight.size.y - 6.0))))
	if note:
		# Stuck on below, a little to one side, as one does in a hurry.
		note.position = Vector2(_card.position.x + w - note.size.x + 14.0, _card.position.y + _card.size.y - 12.0)
	if not _built:
		Ui.cue("ui_page")
		Ui.shove(_card, Vector2(0, -10), 0.1, 3)
	var r := foot()
	var t: UiTicket = r.add(UiTicket.new("Got it", _on))
	t.key = "act"
	t.role = "strong"
	t.look = "go"
	t.sound = ""
	t.named("go")


## The first press lets her finish the line, the second goes on.
func _on() -> void:
	if _first:
		_first = false
		Ui.cue("ui_page")
		_make()
		return
	if _card.writing():
		_card.written = 1e6
		_card.queue_redraw()
		return
	Ui.cue("ui_press")
	act("done")


func back() -> void:
	act("done")


class Special:
	extends Control
	## What is on tonight, in letters one can read from the door.
	var _name: UiInk
	var _say: UiInk

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func lay(what: Dictionary, w: float) -> void:
		_name = UiInk.lay("[b]%s[/b]" % what.name, "hand_big", w - 32.0)
		_say = UiInk.lay(str(what.card), "hand_big", w - 32.0)
		size = Vector2(w, 20.0 + _name.size.y + Ui.face("hand_big").line * 0.7 + _say.size.y + 20.0)
		Ui.say(self, str(what.name), str(what.card))

	func _draw() -> void:
		draw_rect(Rect2(3, 4, size.x - 2.0, size.y - 2.0), Color(Ui.NIGHT, 0.45))
		Ui.nine(self, "pink", Rect2(Vector2.ZERO, size))
		_name.draw(self, Vector2(16, 20), Ui.PEN)
		_say.draw(self, Vector2(16, 20.0 + _name.size.y + Ui.face("hand_big").line * 0.7), Ui.PEN)


class Card:
	extends Control
	var written := -12.0
	## {ink, new, y}
	var _rows: Array[Dictionary] = []
	var _letters := 0
	var _scratch := 0.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func lay(rules: Array, w: float) -> void:
		var y := 22.0 + Ui.face("hand_bold").line + 8.0
		var said: Array[String] = []
		for r: Dictionary in rules:
			var fresh: bool = r.get("new", false)
			var i := UiInk.lay(("[b]New:[/b] " if fresh else "") + str(r.text), "hand", w - 52.0)
			_rows.append({"ink": i, "new": fresh, "y": y})
			if fresh:
				_letters = i.letters
			said.append(str(r.text))
			y += i.size.y + 9.0
		size = Vector2(w, y + 8.0)
		Ui.say(self, "The card by the clock", " ".join(said))

	func writing() -> bool:
		return written < _letters

	func _process(dt: float) -> void:
		if writing():
			written += dt * WRITES
			_scratch -= dt
			if written > 0.0 and _scratch <= 0.0:
				_scratch = 0.3
				Ui.cue("ui_pencil")
			queue_redraw()

	func _draw() -> void:
		draw_rect(Rect2(3, 4, size.x - 2.0, size.y - 1.0), Color(Ui.NIGHT, 0.45))
		Ui.nine(self, "card", Rect2(Vector2.ZERO, size))
		Ui.piece(self, "nail", Vector2(floorf(size.x / 2.0) - 3.0, 6))
		var f := Ui.face("hand_bold")
		Ui.text(self, "hand_bold", Vector2(18, 20), "In here, at night", OLD)
		draw_rect(Rect2(18, 20.0 + f.cap + 7.0, size.x - 36.0, 1), Color("#c9805f"))
		for r in _rows:
			# A dash before each, as on any list that was never meant to get this long.
			var c: Color = Ui.PEN if r.new else OLD
			if not r.new or written > 0.0:
				draw_rect(Rect2(19, r.y + floorf(Ui.face("hand").cap / 2.0), 6, 1 if not r.new else 2), c)
			(r.ink as UiInk).draw(self, Vector2(32, r.y), c, clampi(int(written), 0, 100000) if r.new and writing() else -1)
