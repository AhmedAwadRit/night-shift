extends Node
# Nobody says real words. Each line is read off its own vowels and spoken in whatever each of
# them has for a mouth.
#
# The syllables were all spoken beforehand by the browser version's own code; which one comes
# when, how high and how long is worked out here by its rules, so every line sounds as it did.

const Players := preload("res://audio/players.gd")
const TABLE := "res://audio/data/voices.json"
const FILES := "res://assets/audio/voices/"

## How far apart two of a kind can be (half-tones), seconds a syllable takes, most syllables.
const THROAT := {
	"person": [9.0, 0.105, 11], "moth": [4.0, 0.09, 11], "reservoir": [5.0, 0.105, 10],
	"beetroot": [4.0, 0.085, 13], "pigeons": [3.0, 0.15, 7], "frost": [4.0, 0.13, 8],
	"statue": [2.0, 0.19, 6], "fossil": [2.0, 0.21, 6], "signal": [0.0, 0.095, 11],
}
const NOTES := [0, 3, 5, 7, 10, 12, 15]
## How far each vowel opens a mouth.
const OPEN := {"a": 1.0, "e": 0.65, "i": 0.4, "o": 0.75, "u": 0.45, "y": 0.4}
## Most people talking at once.
const MOST := 3
## Every syllable is kept with this much silence in front of it, so that it can be started a
## little early and still fall exactly where it should.
const LEAD := 0.06
const LOOK := 0.045
const RATE := 44100
## The bank was kept in one channel and is played by one speaker of two, see Players.
const BACK := 3.0103


class Bank:
	var data: PackedByteArray
	var db: float
	var vowels: String
	## [vowel or s, t, end; half-tones; length; upset; from; count]
	var rows: Array
	var cut := {}


class Line:
	var who := 0
	var p: AudioStreamPlayer3D
	var out: AudioStreamPlaybackPolyphonic
	var bank: Bank
	var at: Variant
	var on_node := false
	var spot := Vector3.ZERO
	var fixed := false
	## [when, row, ratio, dB, seconds, openness]
	var words: Array = []
	var next := 0
	var began := 0.0
	var ends := 0.0
	var fade := 1.0
	var hushed := false


var talk := 0.0

var _players: Players
var _banks := {}
var _table: Dictionary
var _lines: Array[Line] = []
var _free: Array[AudioStreamPlayer3D] = []
var _now := 0.0


func _init(players: Players) -> void:
	name = "Throats"
	_players = players
	_table = JSON.parse_string(FileAccess.get_file_as_string(TABLE))


static func _rand(from: float, i: float) -> float:
	var v := sin(from * 12.9898 + i * 78.233) * 43758.5453
	return v - floorf(v)


## What a line comes to: [seconds, vowel, "s" or "t" or "", half-tones from the middle, seconds long].
static func read(species: String, text: String, mood := "plain", from := 1) -> Array:
	var k: Array = THROAT[species]
	var spread: float = k[0]
	var happy := mood == "happy"
	var upset := mood == "upset"
	var word := RegEx.create_from_string("([^aeiouy]*)([aeiouy]+)")
	var odd := RegEx.create_from_string("[^a-z .,?!]")
	var syl: Array = []
	for m in word.search_all(text.to_lower()):
		if syl.size() == k[2]:
			break
		syl.append([odd.sub(m.get_string(1), "", true), m.get_string(2)[0]])
	if syl.is_empty():
		syl.append(["", "u"])
	var asks := "?" in text
	var base := (_rand(from, 3) - 0.5) * spread + (2.5 if happy else 1.5 if upset else 0.0)
	var pace: float = k[1] * (0.88 if happy else 0.8 if upset else 1.0)
	var out: Array = []
	var t := 0.0
	var n := syl.size()
	for i in n:
		var start: String = syl[i][0]
		var at := i / maxf(1.0, n - 1)
		# Statements drift down. Questions turn up at the end. Upset goes everywhere.
		var line := ((at - 0.7) * 16.0 if at > 0.7 else -at * 1.5) if asks else 1.5 - at * 4.0
		var jump := (_rand(from + text.length(), i) - 0.5) * (9.0 if upset else 6.0 if happy else 3.4)
		var long := pace * (0.82 + _rand(from, i + 40) * 0.4) * (1.5 if i == n - 1 else 1.0)
		if start.contains(".") or start.contains(",") or start.contains("?") or start.contains("!"):
			t += pace * 1.1
		elif start.contains(" "):
			t += pace * 0.16
		var front := ""
		if species != "statue" and species != "fossil" and _any(start, "szfhc"):
			front = "s"
		elif _any(start, "ptkbdgq"):
			front = "t"
		var high := base + line + jump
		if species == "signal":
			# Tuned to whatever is on.
			high = NOTES[floori(_rand(from + text.length(), i * 3) * 7.0)]
		out.append([t, syl[i][1], front, high, long])
		t += long
	return out


static func _any(s: String, of: String) -> bool:
	for c in of:
		if c in s:
			return true
	return false


## Say a line. `at` as for Players.start. Whoever is still talking is cut short by themselves.
func say(species: String, text: String, at: Variant = null, mood := "plain", delay := 0.0, from := 1) -> void:
	if text == "" or not THROAT.has(species):
		return
	var who := (at as Object).get_instance_id() if at is Object else 0
	var going := 0
	for l in _lines:
		if l.hushed:
			continue
		if who and l.who == who:
			l.hushed = true
		else:
			going += 1
	if going >= MOST:
		for l in _lines:
			if not l.hushed:
				l.hushed = true
				break
	var b := _bank(species)
	var l := Line.new()
	l.who = who
	l.bank = b
	l.at = weakref(at) if at is Object else null
	l.on_node = at is Node3D
	l.fixed = at == null
	if at is Vector3:
		l.spot = at
	l.began = _now + 0.03 + delay
	var louder := linear_to_db(1.3) if mood == "upset" else 0.0
	var t := 0.0
	for w: Array in read(species, text, mood, from):
		t = w[0]
		if w[2] != "":
			# A hiss comes just before its vowel, a tap with it.
			l.words.append([t - (0.012 if w[2] == "s" else 0.0), _noise(b, w[2]), 1.0, louder, 0.0, 0.0])
		var row := _find(b, species, w[1], w[3], w[4] / THROAT[species][1], mood == "upset")
		l.words.append([t, row, pow(2.0, (w[3] - b.rows[row][1]) / 12.0), louder, w[4], OPEN[w[1]]])
		t += w[4]
	if species == "signal":
		l.words.append([t, _noise(b, "end"), 1.0, louder, 0.0, 0.0])
	l.words.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
	l.ends = l.began + t + 0.45
	l.p = _free.pop_back() if _free else _new()
	_put(l)
	l.p.volume_db = b.db + BACK
	l.p.play()
	l.out = l.p.get_stream_playback() as AudioStreamPlaybackPolyphonic
	_lines.append(l)


## How far open the mouth of a guest (or node) is right now, 0 to 1.
func mouth(of: Object) -> float:
	var who := of.get_instance_id()
	for l in _lines:
		if l.who == who and not l.hushed:
			var t := _now - l.began
			for w: Array in l.words:
				if w[4] > 0.0 and t >= w[0] and t < w[0] + w[4]:
					var k: float = (t - w[0]) / w[4]
					return w[5] * minf(1.0, k * 4.0) * minf(1.0, (1.0 - k) * 2.2)
	return 0.0


func quiet() -> void:
	for l in _lines:
		l.hushed = true


func freeze(on: bool) -> void:
	for l in _lines:
		l.p.stream_paused = on


func tick(now: float, dt: float) -> void:
	_now = now
	var speaking := false
	var next_mix := now + AudioServer.get_time_to_next_mix()
	for i in range(_lines.size() - 1, -1, -1):
		var l := _lines[i]
		_put(l)
		if l.hushed:
			l.fade = move_toward(l.fade, 0.0, dt / 0.08)
			l.p.volume_db = l.bank.db + BACK + (linear_to_db(l.fade) if l.fade > 0.0 else -80.0)
		elif now >= l.began - 0.05 and now < l.ends - 0.4:
			speaking = true
		while l.next < l.words.size() and not l.hushed:
			var w: Array = l.words[l.next]
			var due: float = l.began + w[0]
			if due > now + LOOK:
				break
			l.next += 1
			if due < now - 0.12:
				continue  # a long stutter: leave it out rather than say everything at once
			var from := clampf(LEAD - (due - next_mix) * w[2], 0.0, LEAD)
			l.out.play_stream(_slice(l.bank, w[1]), from, w[3], w[2])
		if now > l.ends or l.fade <= 0.0 or not l.p.playing:
			l.p.stop()
			_free.append(l.p)
			_lines.remove_at(i)
	talk = lerpf(1.0 if speaking else 0.0, talk, exp(-dt / (0.06 if speaking else 0.4)))


func _put(l: Line) -> void:
	if l.fixed:
		Players.place(l.p, 0.0)
		return
	if l.at:
		var o: Object = (l.at as WeakRef).get_ref()
		if o:
			l.spot = (o as Node3D).global_position if l.on_node else Vector3(o.get("x"), 1.0, o.get("z"))
	Players.place(l.p, _players.pan(l.spot))


func _new() -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	var s := AudioStreamPolyphonic.new()
	s.polyphony = 12
	p.stream = s
	p.bus = "Voices"
	_players.adopt(p)
	return p


func _bank(species: String) -> Bank:
	if not _banks.has(species):
		var d: Dictionary = _table[species]
		var b := Bank.new()
		b.data = (load(FILES + species + ".wav") as AudioStreamWAV).data
		b.db = d.db
		b.vowels = d.vowels
		b.rows = d.syllables
		_banks[species] = b
	return _banks[species]


## The syllable nearest to what is wanted: the right mouth first, then the pitch, then the length.
func _find(b: Bank, species: String, v: String, high: float, long: float, upset: bool) -> int:
	if species == "statue" and v in "ie":
		v = "o"
	elif species == "fossil" and v == "i":
		v = "u"
	var mouth_ := b.vowels.find(v)
	if b.vowels.begins_with("aa"):
		mouth_ = randi() % b.vowels.length()  # three that differ only by chance
	elif mouth_ < 0:
		mouth_ = 0
	var best := 0
	var least := INF
	for i in b.rows.size():
		var r: Array = b.rows[i]
		if r[0] is String or int(r[0]) != mouth_:
			continue
		var off := absf(r[1] - high) * 10.0 + absf(log(LENS[int(r[2])] / long)) + (100.0 if (r[3] == 1) != upset else 0.0)
		if off < least:
			least = off
			best = i
	return best


const LENS := [0.92, 1.42]


func _noise(b: Bank, what: String) -> int:
	var some: Array[int] = []
	for i in b.rows.size():
		if b.rows[i][0] is String and b.rows[i][0] == what:
			some.append(i)
	return some.pick_random() if some else 0


func _slice(b: Bank, row: int) -> AudioStreamWAV:
	if not b.cut.has(row):
		var r: Array = b.rows[row]
		var bytes := PackedByteArray()
		bytes.resize(roundi(LEAD * RATE) * 2)
		bytes.append_array(b.data.slice(int(r[4]) * 2, int(r[4] + r[5]) * 2))
		var s := AudioStreamWAV.new()
		s.format = AudioStreamWAV.FORMAT_16_BITS
		s.mix_rate = RATE
		s.data = bytes
		b.cut[row] = s
	return b.cut[row]
