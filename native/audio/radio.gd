extends Node
# The radio on the counter, and whatever plays when there is no radio.
#
# A tune is a bank with a handful of recordings of exactly the same length, one for each player, all
# started together: the bass, the chords, the tune, the drums, and three who only join in when there is
# reason to. What a scene plays, how reception goes wrong after the sixth night and how the
# tape behaves are the browser version's own numbers.

const Desk := preload("res://audio/desk.gd")
const Bank := preload("res://audio/bank.gd")
const FILES := "res://assets/audio/music/"
const TABLE := "res://audio/data/music.json"

## One tune a night, in this order, and then on through the others.
const SHOP := ["bayFour", "lampWorks", "reservoir", "allotments", "twentyTwo", "coldStores"]
const JUKEBOX := ["reservoir", "coldStores", "lampWorks"]
const DAY := ["day_allotments", "day_lampWorks", "day_twentyTwo"]
## What can be wrong once the tunes are familiar: nothing, an organ, slow and flat, somebody
## whistling, a musical box.
const RECEPTION := ["plain", "keys", "slow", "whistle", "box"]
## The players were recorded at this level so that none ever clips alone.
const WRITTEN := 0.7
## Recordings begin this long before the first beat, which falls a second and a half after the start.
const FIRST := 1.48
## The clerk's own song, how loud it is, and how long the clerk has to have been at it, or to have
## stopped, before the radio notices.
const OWN := "own"
const OWN_LEVEL := 0.46
const OWN_AFTER := 1.5
const OWN_UNTIL := 2.5
## The tape goes round this often, and is never quite even.
const TURN := 0.63
const EVEN := 0.00035

## Raised in the last seconds of a bus with somebody still unserved: a shaker.
var hurry := 0.0
## Raised while everybody is getting what they need: a vibraphone, later a tambourine.
var warm := 0.0
## Somebody is speaking, 0 to 1. The radio steps back a little.
var talk := 0.0
## The one who hears the clerk's song has been shown by the floor. Sound sees to it: before that
## the song would give them away, and own() does nothing.
var known := false
## What is on now: "bayFour", or "" for silence.
var tune := ""
## plain, keys, slow, whistle or box.
var form := ""

var _table: Dictionary
var _desk: Desk
var _p := AudioStreamPlayer.new()
var _s: AudioStreamSynchronized
var _parts: Array[String] = []
var _gains: Array[float] = []
var _list: Array = []
var _form := "plain"
var _track := 0
## Recordings taken out of a bank ahead of time, and those still to take: [tune, name].
var _taken := {}
var _wanted: Array = []
var _bank: Bank
var _bank_of := ""
var _tin := 0.0
var _level := 0.0
var _starts := -1.0
var _now := 0.0
var _fade := 0.0
var _fade_to := 0.0
var _fade_k := 0.3
var _depth := EVEN
var _depth_to := EVEN
var _depth_k := 0.5
var _drag_ends := -1.0
var _hold := 1.0
var _hold_to := 1.0
var _hold_ends := -1.0
var _on := true
var _since := 100.0
var _q := AudioStreamPlayer.new()
var _own := 0.0
var _own_to := 0.0
var _own_want := false
var _own_since := 0.0
var _own_at := 0.0

## The dial has slipped onto the clerk's own song, or off it again.
signal slipped


func _init(desk: Desk) -> void:
	name = "Radio"
	_desk = desk
	_table = JSON.parse_string(FileAccess.get_file_as_string(TABLE))
	_p.bus = "Radio"
	add_child(_p)
	_p.finished.connect(_ended)
	_q.bus = "Radio"
	add_child(_q)


## What a scene plays. `scene` is title, night, dawn, day or ending, or "" for silence.
func scene(which: String, night := 1, jukebox := false) -> void:
	match which:
		"title":
			play(["title"], "plain", 0.2, 0.85)
		"night":
			var at := (night - 1) % SHOP.size()
			var list: Array = JUKEBOX if jukebox else SHOP.slice(at) + SHOP.slice(0, at)
			var odd: String = RECEPTION[(night * 3) % RECEPTION.size()] if night > SHOP.size() else "plain"
			play(list, odd, 0.35 if jukebox else 0.92, 0.72 if jukebox else 0.62)
		"dawn":
			play(["dawn"], "plain", 0.1, 0.75)
		"day":
			var d := night % DAY.size()
			play(DAY.slice(d) + DAY.slice(0, d), "plain", 0.45, 0.5)
		"ending":
			play(["ending"], "plain", 0.0, 0.95)
		_:
			play([], "plain", _tin, _level)


## Start a set, letting whatever was on fade first. An empty list is silence.
func play(list: Array, how := "plain", tin := 0.92, level := 0.62) -> void:
	_list = list
	_form = how
	_track = 0
	_fade_to = 0.0
	_fade_k = 0.3 if _p.playing else 0.01
	_starts = _now + FIRST if list else -1.0
	_tin = tin
	_level = level
	hurry = 0.0
	warm = 0.0
	own(false)
	_own_since = OWN_UNTIL
	if not _on:
		_on = true
		_since = 100.0
	if list:
		_ask(list[0])
	else:
		tune = ""


## The tape drags: how badly (0 to 1) and for how long.
func drag(k: float, secs: float) -> void:
	_depth_to = 0.0055 * k
	_depth_k = 0.08
	_drag_ends = _now + secs


## Keep quiet for a moment.
func dip(to: float, secs: float) -> void:
	_hold_to = to
	_hold_ends = _now + secs


## Power cut: it winds down to nothing. Power back: it winds up again.
func power(on: bool) -> void:
	if on == _on:
		return
	_on = on
	_since = 0.0
	if on:
		_p.stream_paused = false


func freeze(on: bool) -> void:
	_p.stream_paused = on or (not _on and _since > 1.6)
	_q.stream_paused = on


## Somebody who can hear such things is in the shop while the clerk mops: the radio slips off its
## station onto the tune the clerk would whistle, quietly, and finds its way back afterwards.
## "Plays your song when you're mopping. You didn't know you had one."
func own(on: bool) -> void:
	if on != _own_want:
		_own_want = on
		_own_since = 0.0


func _slip(dt: float) -> void:
	_own_since += dt
	var to := _own_to
	if not known or not _on or _list.is_empty() or (not _own_want and _own_since > OWN_UNTIL):
		to = 0.0
	elif _own_want and _own_since > OWN_AFTER:
		to = 1.0
	if to != _own_to:
		_own_to = to
		slipped.emit()
		if to > 0.0 and not _q.playing:
			if _q.stream == null:
				_q.stream = Bank.new(FILES + OWN + ".bank").fetch("all")
			_q.play(_own_at)
	_own = move_toward(_own, _own_to, dt / 1.6)
	if _q.playing and _own <= 0.0 and _own_to <= 0.0:
		# Next time it goes on from here. Whoever is whistling never stopped.
		_own_at = _q.get_playback_position()
		_q.stop()


## On to the next tune in the list.
func skip() -> void:
	_ended()


## Seconds into the tune, for anything that wants to nod along. The first beat is at 0.
func position() -> float:
	# A player that is held says it is not playing, but still knows where it is.
	if tune == "" or _starts >= 0.0:
		return 0.0
	return _p.get_playback_position() + (AudioServer.get_time_since_last_mix() if _p.playing else 0.0) - (1.5 - FIRST)


func beats_a_minute() -> float:
	return _table[tune].bpm if tune else 0.0


## Which recordings a tune needs in a given state, and what each does: {part: name in the bank}.
func parts(which: String, how: String) -> Dictionary:
	var sets: Dictionary = _table[which].sets
	if not sets.has(how):
		how = "plain"
	var out := {}
	if how in ["keys", "whistle"]:
		# Only some of the band has changed.
		for part: String in sets.plain.parts:
			out[part] = part
	for part: String in sets[how].parts:
		out[part] = part if how == "plain" else "%s_%s" % [how, part]
	return out


## Take a tune out of its bank bit by bit, so that it is there when it is wanted.
func _ask(which: String) -> void:
	_wanted.clear()
	for name_: String in parts(which, _form).values():
		if not _taken.has(which + "/" + name_):
			_wanted.append([which, name_])


func _fetch(which: String, name_: String) -> AudioStreamOggVorbis:
	var key := which + "/" + name_
	if not _taken.has(key):
		if _bank_of != which:
			_bank = Bank.new(FILES + which + ".bank")
			_bank_of = which
		_taken[key] = _bank.fetch(name_)
	return _taken[key]


func _put_on(which: String) -> void:
	var f := parts(which, _form)
	var s := AudioStreamSynchronized.new()
	s.stream_count = f.size()
	_parts.clear()
	_gains.clear()
	for part: String in f:
		var i := _parts.size()
		_parts.append(part)
		_gains.append(_gain(part))
		var ogg := _fetch(which, f[part])
		# One tune by itself goes round for ever; in a list each makes room for the next.
		ogg.loop = _list.size() == 1
		s.set_sync_stream(i, ogg)
		s.set_sync_stream_volume(i, _db(_gains[i]))
	_taken.clear()
	_s = s
	_p.stream = s
	_p.pitch_scale = 1.0
	_p.stream_paused = false
	_p.play()
	tune = which
	form = _form
	if _list.size() > 1:
		_ask(_list[(_track + 1) % _list.size()])


func _ended() -> void:
	if _list.is_empty() or _starts >= 0.0:
		return
	_track = (_track + 1) % _list.size()
	_put_on(_list[_track])


func _gain(part: String) -> float:
	match part:
		"warm":
			return warm if warm > 0.12 else 0.0
		"tamb":
			return warm if warm > 0.6 else 0.0
		"hurry":
			return hurry if hurry > 0.02 else 0.0
		"drums":
			return 0.7 if _form == "whistle" else 1.0
	return 1.0


static func _db(v: float) -> float:
	return linear_to_db(v) if v > 0.0005 else -80.0


func tick(now: float, dt: float) -> void:
	_now = now
	if _wanted:
		var w: Array = _wanted.pop_front()
		_fetch(w[0], w[1])
	if _starts >= 0.0 and now >= _starts:
		_starts = -1.0
		_p.stop()
		_desk.tin(_tin)
		_fade = 1.0
		_fade_to = 1.0
		_put_on(_list[0])
	_fade = lerpf(_fade_to, _fade, exp(-dt / _fade_k))
	if _list.is_empty() and _p.playing and _fade < 0.002:
		_p.stop()

	if _drag_ends >= 0.0 and now >= _drag_ends:
		_drag_ends = -1.0
		_depth_to = EVEN
		_depth_k = 0.5
	_depth = lerpf(_depth_to, _depth, exp(-dt / _depth_k))

	if _hold_ends >= 0.0 and now >= _hold_ends:
		_hold_ends = -1.0
		_hold_to = 1.0
	_hold = lerpf(_hold_to, _hold, exp(-dt / (0.12 if _hold_to < _hold else 0.7)))
	_desk.level("Radio", _hold * (1.0 - 0.33 * talk))
	_slip(dt)

	if not _p.playing:
		return
	# Slightly worn tape, pushed hard when something in the shop goes wrong.
	var pace := 1.0 - _depth * TAU * TURN * cos(TAU * TURN * now)
	var loud := _level * _fade / WRITTEN
	_since += dt
	if not _on:
		var k := _since / 1.25
		pace *= maxf(0.02, 1.0 - k)
		loud *= exp(-maxf(0.0, _since - 0.75) / 0.16)
		if _since > 1.6:
			_p.stream_paused = true
	elif _since < 1.4:
		pace *= clampf(_since / 1.25, 0.02, 1.0)
		loud *= clampf(_since / 0.5, 0.0, 1.0)
	if _own > 0.0:
		# Between two stations both of them sag.
		pace *= 1.0 - 0.035 * sin(PI * _own)
		_q.pitch_scale = maxf(0.02, pace)
		_q.volume_db = _db(OWN_LEVEL * _fade / WRITTEN * smoothstep(0.25, 1.0, _own))
		loud *= 1.0 - 0.96 * smoothstep(0.0, 0.8, _own)
	_p.pitch_scale = maxf(0.02, pace)
	_p.volume_db = _db(loud)
	for i in _parts.size():
		var g := _gain(_parts[i])
		if absf(g - _gains[i]) > 0.0005:
			_gains[i] = lerpf(g, _gains[i], exp(-dt / 0.12))
			_s.set_sync_stream_volume(i, _db(_gains[i]))
