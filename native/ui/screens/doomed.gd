class_name UiDoomed
extends UiScreen
## A shift that did not end: the time card, punched in and never punched out. What happened is typed on it, and under
## that Odete has written what she would have told you. Something has dried on the corner.
##
## In: by, night, why, tip. Out: again, menu.

## What has dried there, where it is not the usual.
const DRIED := {
	"reservoir": Color(0.2, 0.42, 0.5, 0.55), "frost": Color(0.36, 0.56, 0.62, 0.5), "wax": Color(0.98, 0.95, 0.82, 1.3), "lodger": Color(0.08, 0.1, 0.1, 1.1),
	"beetroot": Color(0.42, 0.05, 0.2), "signal": Color(0.14, 0.15, 0.2),
}
const BLOOD := Color(0.34, 0.05, 0.04)
## Whoever was running when it happened still has a finger on a key.
const QUIET := 0.5

var _t := 0.0


func _init() -> void:
	super()
	veil = 0.94


func build() -> void:
	var night: int = data.get("night", 1)
	var card := Card.new()
	card.night = night
	card.dried = DRIED.get(data.get("by", ""), BLOOD)
	card.lay(str(data.get("why", "")), str(data.get("tip", "")), [264.0, 306.0, 366.0][Ui.text_size])
	add_child(card)
	var say := UiWords.new("Night %d starts again." % night, "label", Ui.MINT)
	add_child(say)
	say.size = say.get_combined_minimum_size()
	card.position = Vector2(floorf((size.x - card.size.x) / 2.0), floorf(maxf(8.0, (floor_y() - card.size.y - say.size.y - 12.0) / 2.0)))
	say.position = Vector2(floorf((size.x - say.size.x) / 2.0), card.position.y + card.size.y + 12.0)
	Ui.say(card, "%s %s" % [data.get("why", ""), data.get("tip", "")])
	var r := foot()
	var no: UiTicket = r.add(UiTicket.new("Back to the menu", _out.bind("menu")))
	no.key = "back"
	no.role = "strong"
	no.named("menu")
	var t: UiTicket = r.add(UiTicket.new("Start night %d again" % night, _out.bind("again")))
	t.key = "act"
	t.role = "strong"
	t.look = "go"
	t.named("again")
	if not _built:
		_t = 0.0
		Ui.cue("put_paper")
		Ui.shove(card, Vector2(0, -12), 0.16, 4)


func first() -> Control:
	return UiScreen._named(self, "again")


func back() -> void:
	_out("menu")


func _out(what: String) -> void:
	if _t >= QUIET or not Ui.motion:
		act(what)


func _process(dt: float) -> void:
	_t += dt


func _gui_input(_e: InputEvent) -> void:
	pass


class Card:
	extends Control
	var night := 1
	var dried := BLOOD
	var _why: UiInk
	var _tip: UiInk

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		clip_contents = true

	func lay(why: String, tip: String, w: float) -> void:
		_why = UiInk.lay(why, "story", w - 36.0)
		_tip = UiInk.lay(tip, "hand", w - 36.0 - 54.0)
		size = Vector2(w, _top() + _why.size.y + 14.0 + maxf(_tip.size.y, 40.0) + 18.0)

	func _top() -> float:
		return 16.0 + Ui.face("strong").line + 6.0 + Ui.face("tiny").line + Ui.face("plain").line + 18.0

	func _draw() -> void:
		Ui.nine(self, "card", Rect2(Vector2.ZERO, size))
		var x := 18.0
		var y := 14.0
		var ink := Color("#4d4026")
		Ui.text(self, "strong", Vector2(x, y), "Night %d" % night, Ui.TEXT)
		Ui.text(self, "tiny", Vector2(0, y + 2.0), "Time card", ink, 2, size.x - 26.0)
		y += Ui.face("strong").line + 5.0
		# In and out, as the clock by the door prints it. The second box has stayed empty.
		var half := floorf((size.x - 36.0 - 8.0) / 2.0)
		var h := Ui.face("tiny").line + Ui.face("plain").line + 9.0
		for i in 2:
			var b := Rect2(x + i * (half + 8.0), y, half, h)
			draw_rect(b, Color("#b3996a"))
			draw_rect(b.grow(-1.0), Color("#efdfb6"))
			Ui.text(self, "tiny", b.position + Vector2(5, 4), ["In", "Out"][i], ink)
			if i == 0:
				Ui.text(self, "plain", b.position + Vector2(5, 5.0 + Ui.face("tiny").line), "22:00", Color("#2b3f63"))
			else:
				Ui.dashes(self, b.position + Vector2(5, h - 8.0), half - 10.0)
		y += h + 11.0
		_why.draw(self, Vector2(x, y), Ui.TEXT)
		y += _why.size.y + 14.0
		_tip.draw(self, Vector2(x, y), Ui.PEN)
		Ui.piece(self, "stain", size - Vector2(74, 56), dried)
		Ui.piece(self, "drops", Vector2(size.x - 104.0, size.y - 34.0), dried)
