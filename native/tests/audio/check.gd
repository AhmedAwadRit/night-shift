extends SceneTree
## Is every sound there, whole, and does everybody ask for sounds that exist? Plays nothing.
##
##   python tools/native/gd.py headless res://tests/audio/check.gd
##
## Reads every file from beginning to end: neither silent nor clipped, as long as the table says,
## one channel or two as it says, loops that meet without a click, parts of a tune equally long.
## Then goes through all the game's own scripts and data for names of sounds, and through the
## rules for events and goods that nothing answers.

const Bank := preload("res://audio/bank.gd")
const Shelf := preload("res://audio/shelf.gd")
const Radio := preload("res://audio/radio.gd")
const Throats := preload("res://audio/throats.gd")
const Answers := preload("res://audio/answers.gd")
const Desk := preload("res://audio/desk.gd")
const RATE := 44100.0

## What a name of a sound looks like in a script.
const NAMED := [
	"(?:Sound|sound)\\.(?:play|loop|stop|has|seconds|endless)\\(\\s*\"([A-Za-z_-]+)\"",
	"\\bcue\\(\\s*\"([A-Za-z_-]+)\"",
	"\\bsound\\s*:?=\\s*\"([A-Za-z_-]+)\"",
	"\"sound:([A-Za-z_-]+)\"",
]
## Events that make no sound of their own, and why.
const SILENT := {
	"sold-out": "the shelf is already bare when they come in: the lesson only says so",
	"met": "the note that follows it does", "over": "the closing up does", "keepsake": "the screen that shows it does",
	"board": "the ending does", "stay": "the ending does",
	"bell": "the director rings it", "punch": "a question comes first", "prepare": "what is made is heard by itself",
	"van": "it is heard driving up by itself", "remark": "whoever says it has a voice", "warm-up": "the oven is heard by itself", "warmed": "taking it out does",
	"computer": "its screen does", "stockroom": "the curtain does", "at-counter": "they only stand there",
	"doom": "a scene of its own begins, and says it", "kept": "nothing has happened, which is the point", "still": "the lights and the rule about them do",
	"phone-stop": "the ringing is over by itself", "punched-again": "a question comes first", "inspect": "the card that comes up does", "blink": "the lamps do",
	"card": "the card does", "repair": "what is mended is heard by itself", "mop-taken": "it is wrung out first", "quirk": "the lamp that goes down for it does",
	"arrive": "they are still out in the rain", "story": "the screen with their words does", "farewell": "their feet do",
}
## Tests may ask for sounds that do not exist, to see what happens.
const LEAVE := ["res://tests/", "res://audio/", "res://addons/"]

var _bad := 0
var _shelf := Shelf.new()


func _initialize() -> void:
	var t := Time.get_ticks_msec()
	_files()
	_music()
	_voices()
	_goods()
	_names()
	_events()
	print("%s in %.1f s" % ["everything is there" if _bad == 0 else "%d things are wrong" % _bad, (Time.get_ticks_msec() - t) / 1000.0])
	quit(1 if _bad else 0)


func _wrong(what: String) -> void:
	_bad += 1
	if _bad <= 15:
		print("  wrong: ", what)
	elif _bad == 16:
		print("  and more like that")


## A whole stream, from one place to another.
static func hear(s: AudioStream, from: float, secs: float) -> PackedVector2Array:
	var p := s.instantiate_playback()
	p.start(from)
	var all := PackedVector2Array()
	var left := roundi(secs * RATE)
	while left > 0:
		var some := p.mix_audio(1.0, mini(left, 8192))
		if some.is_empty():
			break
		all.append_array(some)
		left -= some.size()
	return all


func _files() -> void:
	var n := 0
	for k: Shelf.Kind in _shelf.kinds.values():
		for f: String in k.files:
			var bank := _shelf.bank(f.get_slice("/", 0))
			var s := bank.fetch(f.get_slice("/", 1))
			if s == null:
				_wrong(f + " is not in its bank")
				continue
			n += 1
			var long := s.get_length()
			var b := hear(s, 0.0, long)
			var top := 0.0
			# Long ones are looked at here and there, or this would take all day.
			for i_ in range(0, b.size(), 1 if long < 1.0 else 3 if long < 5.0 else 23):
				var v := b[i_]
				top = maxf(top, maxf(absf(v.x), absf(v.y)))
			var db := linear_to_db(maxf(top, 1e-6))
			if db < -42.0:
				_wrong("%s is all but silent (%.0f dB)" % [f, db])
			elif db > -0.9:
				_wrong("%s is as good as clipped (%.1f dB)" % [f, db])
			if (int(bank.list[f.get_slice("/", 1)].channels) == 2) != k.wide:
				_wrong("%s: the table says %s" % [f, "two channels" if k.wide else "one channel"])
			var round_: bool = (s as AudioStreamOggVorbis).loop if s is AudioStreamOggVorbis else (s as AudioStreamWAV).loop_mode != AudioStreamWAV.LOOP_DISABLED
			if round_ != k.loop:
				_wrong("%s: the table says it %s" % [f, "goes round" if k.loop else "ends"])
			if k.loop:
				_join(f, s, long)
	print("%d sounds in %d files" % [_shelf.kinds.size(), n])
	for a: String in Shelf.ALSO:
		if not _shelf.kinds.has(Shelf.ALSO[a]):
			_wrong("%s stands for %s, which is not there" % [a, Shelf.ALSO[a]])


## The step from the last sample to the first must not stick out from those around it.
func _join(f: String, s: AudioStream, long: float) -> void:
	var b := hear(s, long - 0.05, 0.1)
	if b.size() < 4000:
		_wrong(f + " stops at its own end")
		return
	var at := roundi(0.05 * RATE)
	var there := 0.0
	var sum := 0.0
	for i in range(1, b.size()):
		var d := (b[i] - b[i - 1]).length()
		sum += d * d
		if absi(i - at) <= 24:
			there = maxf(there, d)
	var usual := sqrt(sum / b.size())
	if there > usual * 7.0:
		_wrong("%s clicks where it goes round (%.1f times the usual step)" % [f, there / usual])


func _music() -> void:
	var radio := Radio.new(Desk.new())
	var n := 0
	var table: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Radio.TABLE))
	var tunes: Array = Radio.SHOP + Radio.DAY + ["title", "dawn", "ending"]
	for tune: String in tunes:
		var bank := Bank.new(Radio.FILES + tune + ".bank")
		if not table.has(tune) or bank.list.is_empty():
			_wrong("no tune called " + tune)
			continue
		for how: String in Radio.RECEPTION if tune in Radio.SHOP else ["plain"]:
			var long := -1.0
			var parts: Dictionary = radio.parts(tune, how)
			for part: String in parts:
				var f: String = tune + "/" + parts[part]
				var s := bank.fetch(parts[part])
				if s == null:
					_wrong(f + " is not in its bank")
					continue
				n += 1
				if long < 0.0:
					long = s.get_length()
				elif absf(s.get_length() - long) > 0.0005:
					_wrong("%s is %.3f s, the rest of the band %.3f" % [f, s.get_length(), long])
			if tune in Radio.SHOP:
				# Slow and as a musical box, the band itself is one file.
				var band := ["all"] if how in ["slow", "box"] else ["bass", "comp", "lead", "under", "drums"]
				for p: String in band + ["warm", "tamb", "hurry"]:
					if not parts.has(p):
						_wrong("%s (%s) has no %s" % [tune, how, p])
	print("%d tunes, %d parts" % [tunes.size(), n])
	radio.free()


func _voices() -> void:
	var table: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Throats.TABLE))
	var bank := Bank.new(Throats.FILE)
	var n := 0
	for who: String in Throats.THROAT.keys() + Throats.FOLK.keys():
		var d: Variant = table.get(who)
		if d == null:
			_wrong(who + " has no voice")
			continue
		for i in d.syllables.size():
			n += 1
			var s := bank.fetch("%s/%d" % [who, i])
			if s == null or s.get_length() < Throats.LEAD + 0.004:
				_wrong("%s: syllable %d is not in the bank" % [who, i])
		for need: String in ["t"] + ([] if who in ["statue", "fossil"] else ["s"]) + (["end"] if who == "signal" else []):
			if not d.syllables.any(func(r: Array) -> bool: return r[0] is String and r[0] == need):
				_wrong("%s can not say %s" % [who, need])
		for also: String in ["under_"] if Throats.FOLK.has(who) else ["tread_"] + (["under_"] if who != "person" else []) + ["incident_"]:
			if _shelf.find(also + who) == null:
				_wrong("there is no " + also + who)
	# Everybody in the book either has a voice, or knocks and never says a word.
	var folk: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/talk.json")).FOLK
	for who: String in folk:
		if who == Answers.KNOCKS:
			for id: String in folk[who].nodes:
				if folk[who].nodes[id].has("say"):
					_wrong("%s %s: says something, and has no voice" % [who, id])
		elif not Throats.FOLK.has(who):
			_wrong(who + " has no voice of their own")
	var dash := _shelf.find("knock_long")
	if absf(dash.secs - Throats.KNOCK_LEAD - 3.0 * Morse.BEAT) > 0.002:
		_wrong("a dash is %.3f s long and three beats are %.3f" % [dash.secs - Throats.KNOCK_LEAD, 3.0 * Morse.BEAT])
	print("%d voices, %d syllables" % [Throats.THROAT.size() + Throats.FOLK.size(), n])


func _goods() -> void:
	var goods: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/products.json")).PRODUCTS
	for id: String in goods:
		if not Answers.GOODS.has(id):
			_wrong("nobody knows what %s sounds like in the hand" % id)
	for kind: String in Answers.GOODS.values():
		for what: String in ["pick_", "put_", "give_"]:
			if _shelf.find(what + kind) == null:
				_wrong("there is no " + what + kind)


func _names() -> void:
	var rules: Array[RegEx] = []
	for r: String in NAMED:
		rules.append(RegEx.create_from_string(r))
	var seen := {}
	for f in _all("res://"):
		if LEAVE.any(func(p: String) -> bool: return f.begins_with(p)):
			continue
		var text := FileAccess.get_file_as_string(f)
		for r in rules:
			for m in r.search_all(text):
				var n := m.get_string(1)
				if not seen.has(n):
					seen[n] = f
	for n: String in seen:
		if _shelf.find(n) == null:
			_wrong("%s asks for \"%s\", which does not exist" % [seen[n], n])
	if not seen.is_empty():
		print("%d sounds asked for by name elsewhere in the game" % seen.size())


func _events() -> void:
	var said := RegEx.create_from_string("\"e\":\\s*\"([a-z-]+)\"")
	var all := {}
	for f in _all("res://sim/") + _all("res://talk/"):
		for m in said.search_all(FileAccess.get_file_as_string(f)):
			all[m.get_string(1)] = true
	var answers := FileAccess.get_file_as_string("res://audio/answers.gd")
	for e: String in all:
		if not SILENT.has(e) and not ("\"%s\"" % e) in answers:
			_wrong("nothing is heard of the event \"%s\"" % e)
	print("%d events" % all.size())


func _all(dir: String) -> Array[String]:
	var out: Array[String] = []
	for d in DirAccess.get_directories_at(dir):
		if not d.begins_with("."):
			out.append_array(_all(dir.path_join(d)))
	for f in DirAccess.get_files_at(dir):
		if f.get_extension() in ["gd", "tscn", "tres"] or f.get_extension() == "json" and dir.begins_with("res://data"):
			out.append(dir.path_join(f))
	return out
