class_name UiManual
extends UiScreen
## Everything Odete has left on the till so far, kept together, to read again: her notes, and how things work.
##
## In: save. Out: back.

var i := -1
var _all: Array[Dictionary] = []


func _init() -> void:
	super()
	veil = 0.72


## {name, text, ps} for each, oldest first.
static func notes(s: Save) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for n: int in Data.NOTES:
		if n <= s.night:
			out.append({"name": "Night %d" % n, "text": Data.NOTES[n].text, "ps": Data.NOTES[n].ps})
	for sp in s.found:
		if Data.FOUND_NOTES.has(sp):
			out.append({"name": Data.SPECIES[sp].keepsake.item, "text": Data.FOUND_NOTES[sp], "ps": ""})
	if s.revealed:
		out.append({"name": "The box", "text": Data.REVEAL, "ps": ""})
	return out


## How things work, for whoever wants it again.
static func ways() -> Array[Dictionary]:
	var h: Dictionary = Data.HINTS["touch" if UiKeys.device == "touch" else "keys"]
	var out: Array[Dictionary] = []
	for p: Array in [["The floor", [h.mop, h.mopped]], ["Serving", [h.take, Data.TIPS.wrong.text, Data.TIPS.wrong.free.get_slice(". ", 1) + "."]], ["Looking down", [h.look, h.same]], ["Empty shelves", [Data.TIPS.empty.shelf, Data.TIPS.crate.text]], ["The buses", [Data.TIPS.late.text, Data.TIPS.earned.text, Data.TIPS.strand.text]], ["My notes", [h.reads]]]:
		out.append({"name": p[0], "text": "\n".join(p[1]), "ps": ""})
	return out


func open(d: Dictionary) -> void:
	i = -1
	super(d)


func build() -> void:
	_all = notes(data.save) + ways()
	if i < 0:
		i = maxi(0, notes(data.save).size() - 1)
	i = clampi(i, 0, _all.size() - 1)
	var o := _all[i]
	var p := UiNote.Paper.new()
	p.text = o.text
	p.ps = o.ps
	p.by = "Odete, days"
	add_child(p)
	p.lay([236.0, 280.0, 330.0][Ui.text_size])
	p.position = Vector2(floorf((size.x - p.size.x) / 2.0), maxf(34.0, floorf((floor_y() - p.size.y) / 2.0) + 8.0))
	var head := UiWords.new(o.name, "head", Ui.LIGHT)
	add_child(head)
	head.position = Vector2(p.position.x + 2.0, p.position.y - 24.0)
	var no := UiWords.new("%d of %d" % [i + 1, _all.size()], "label", Ui.MINT)
	add_child(no)
	no.position = Vector2(p.position.x + p.size.x - no.get_combined_minimum_size().x, p.position.y - 19.0)
	var r := foot()
	var a: UiTicket = r.add(UiTicket.new("Before", _turn.bind(-1)))
	a.sound = ""
	a.key = "left"
	a.disabled = i == 0
	a.focus_mode = FOCUS_NONE
	var b: UiTicket = r.add(UiTicket.new("After", _turn.bind(1)))
	b.sound = ""
	b.key = "right"
	b.disabled = i == _all.size() - 1
	b.focus_mode = FOCUS_NONE
	var t: UiTicket = r.add(UiTicket.new("Back", back))
	t.key = "back"
	t.role = "strong"
	t.named("back")


func _turn(d: int) -> void:
	if i + d < 0 or i + d >= _all.size():
		return
	i += d
	Ui.cue("ui_page")
	_make()


func press(a: String) -> bool:
	if a == "left" or a == "right":
		_turn(1 if a == "right" else -1)
		return true
	return super(a)
