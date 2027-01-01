class_name Post
extends RefCounted
## What Odete leaves on the till for whoever opens it next, oldest news first. A letter has been read once it
## has been shown, not once it was written, so nobody misses one by leaving halfway through.

## What the great confession names. The badge was never in the box.
const BOX: Array[String] = ["moth", "reservoir", "beetroot", "pigeons", "frost", "statue", "fossil"]


class Letter:
	var id: String
	var text: String
	var ps: String

	func _init(id_: String, text_: String, ps_ := "") -> void:
		id = id_
		text = text_
		ps = ps_


## Everything due before the coming night. `poor`: she had to put something in the till.
static func due(s: Save, poor := false) -> Array[Letter]:
	var out: Array[Letter] = []
	var after := s.ended != "" and not s.taught.has("after")
	if after:
		var n := Data.AFTER_LEFT if s.ended == "left" else Data.AFTER_STAYED
		out.append(Letter.new("after", n.text, n.ps))
	if poor:
		out.append(Letter.new("", Data.FLOAT_NOTE.text, Data.FLOAT_NOTE.ps))
	# The morning after an ending is about that. Her usual note can wait a day.
	if not after:
		for k: int in [s.night, s.night - 1]:
			if Data.NOTES.has(k) and not s.taught.has("note-%d" % k):
				out.append(first(k))
				break
	for sp in s.found:
		if Data.FOUND_NOTES.has(sp) and not s.taught.has("found-" + sp):
			out.append(Letter.new("found-" + sp, Data.FOUND_NOTES[sp]))
	# What the people who come back leave behind. One a morning, and not on that one.
	if not after:
		for l in Folk.letters(s).slice(0, 1):
			out.append(Letter.new("mail-" + l.id, l.text, l.ps))
	if not s.revealed:
		if BOX.all(func(sp: String) -> bool: return s.found.has(sp)):
			out.append(Letter.new("revealed", Data.REVEAL))
	elif s.found.size() >= 8 and not s.ended and not s.taught.has("last") and not s.taught.has("revealed-%d" % s.night):
		# The two greatest never on one morning.
		out.append(Letter.new("last", Data.LAST_NOTE.replace("{name}", s.name if s.name else "Nights")))
	return out


## The one that goes with a night. The very first is read behind the counter, before the first bus.
static func first(night := 1) -> Letter:
	return Letter.new("note-%d" % night, Data.NOTES[night].text, Data.NOTES[night].ps)


static func read(s: Save, l: Letter) -> void:
	if l.id == "revealed":
		s.revealed = true
		s.taught.append("revealed-%d" % s.night)
	elif l.id.begins_with("mail-"):
		Folk.read(s, l.id.trim_prefix("mail-"))
	elif l.id and not s.taught.has(l.id):
		s.taught.append(l.id)
