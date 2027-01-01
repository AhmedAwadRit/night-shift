extends SceneTree
## Does Sound do what it says? Two to three minutes, silent.
##
##   python tools/native/gd.py headless res://tests/audio/behave.gd [cuts tunes …]

const Kit := preload("res://tests/audio/kit.gd")
const Answers := preload("res://audio/answers.gd")
const LEFT := Vector3(0.5, 1.0, 6.5)
const RIGHT := Vector3(8.5, 1.0, 1.0)


## A mistake in a script stops what it is in without a word, so listen for the engine's.
class Ears:
	extends Logger
	var heard: Array[String] = []

	func _log_error(_function: String, file: String, line: int, code: String, why: String, _notify: bool, kind: int, _traces: Array[ScriptBacktrace]) -> void:
		if kind != ERROR_TYPE_WARNING:
			heard.append("%s (%s, line %d)" % [why if why else code, file, line])


class Someone:
	var id := 1
	var species := "moth"
	var folk := ""
	var state := "waiting"
	var x := 2.5
	var z := 3.0
	var step_at := 0.0
	var speed := 0.0
	var seed := 4
	var bus := 0
	var t := 3.0
	var says := {"text": "Is there anything in wool?", "tone": "say"}


var _bad := 0
var _good := 0
var _kit: Kit
var _s: Node


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var ears := Ears.new()
	OS.add_logger(ears)
	_kit = Kit.new(self)
	_s = _kit.sound
	await _kit.wait(0.3)
	var only := OS.get_cmdline_user_args()
	for t: Callable in [_desk, _places, _loops, _crowds, _wall, _stops, _tunes, _cuts, _song, _mouths, _events, _scenes, _morse, _folk, _hands, _goods]:
		if only and not t.get_method().trim_prefix("_") in only:
			continue
		var had := _bad
		await t.call()
		_s.silence()
		await _kit.wait(0.15)
		print("%s  %s" % ["ok   " if had == _bad else "WRONG", t.get_method().trim_prefix("_")])
	for h in ears.heard:
		_bad += 1
		print("  the engine says: ", h)
	print("%d checks, %d wrong" % [_good + _bad, _bad])
	quit(1 if _bad else 0)


func _is(yes: bool, what: String) -> void:
	if yes:
		_good += 1
	else:
		_bad += 1
		print("  wrong: ", what)


## How loud the next stretch of sound is, in decibels: both ears, left, right. So many seconds of
## sound, however long the machine takes to make them.
func _hear(secs: float) -> Vector3:
	_kit.clear()
	await _until(func() -> bool: return _kit.clock() >= secs, 9.0)
	var l := 1e-12
	var r := 1e-12
	var b := _kit.heard()
	for v in b:
		l += v.x * v.x
		r += v.y * v.y
	var n := maxf(1.0, b.size())
	return Vector3(10.0 * log((l + r) / 2.0 / n) / log(10.0), 10.0 * log(l / n) / log(10.0), 10.0 * log(r / n) / log(10.0))


## Wait until something is so, or give up: this machine may be busy with other things.
func _until(what: Callable, most := 3.0) -> bool:
	var end := Time.get_ticks_msec() + most * 1000.0
	while Time.get_ticks_msec() < end:
		if what.call():
			return true
		await process_frame
	return false


## Listen until there is nothing to hear: how loud it still is at the end.
func _silent(most := 4.0) -> float:
	var end := Time.get_ticks_msec() + most * 1000.0
	var now := 0.0
	while Time.get_ticks_msec() < end:
		now = (await _hear(0.3)).x
		if now < -100.0:
			break
	return now


func _desk() -> void:
	for b: String in ["Master", "Music", "Ambience", "Effects", "Voices", "Interface", "World"]:
		_is(AudioServer.get_bus_index(b) >= 0, "there is a bus called " + b)
	_s.volumes({"sfx": 0.5, "music": 0.0})
	_is(is_equal_approx(AudioServer.get_bus_volume_linear(AudioServer.get_bus_index("Effects")), 0.25), "half a slider is a quarter of the pressure")
	_is(AudioServer.is_bus_mute(AudioServer.get_bus_index("Music")), "nothing at 0")
	_s.volumes({"effects": 0.9, "music": 0.7})
	_is(not AudioServer.is_bus_mute(AudioServer.get_bus_index("Music")), "music again")


func _places() -> void:
	_s.play("till_open", LEFT)
	var a: Vector3 = await _hear(0.5)
	_s.play("till_open", RIGHT)
	var b: Vector3 = await _hear(0.5)
	_is(a.y - a.z > 3.0, "what is on the left is heard there (%.1f dB)" % (a.y - a.z))
	_is(b.z - b.y > 3.0, "what is on the right is heard there (%.1f dB)" % (b.z - b.y))
	await _silent()
	_s.play("ui_stamp", LEFT)
	var c: Vector3 = await _hear(0.3)
	await _silent()
	_is(absf(c.y - c.z) < 0.1, "menus are in the middle")
	_s.where = func(_p: Vector3) -> Vector2: return Vector2(0, 100)
	_s.play("till_open", RIGHT)
	var d: Vector3 = await _hear(0.5)
	_is(d.y - d.z > 3.0, "the picture says where left is")
	_s.where = Callable()


func _loops() -> void:
	var n := Node3D.new()
	root.add_child(n)
	n.position = Vector3(4, 1, 4)
	var id: int = _s.loop("grill_sizzle", n)
	_is(id > 0, "a loop starts")
	var a: Vector3 = await _hear(1.0)
	_is(a.x > -70.0, "and is heard (%.0f dB)" % a.x)
	n.free()
	var b: float = await _silent()
	_is(b < -100.0, "and is gone with whatever it belonged to (%.0f dB)" % b)
	var again: int = _s.loop("coffee_brew")
	await _kit.wait(0.3)
	_s.stop(again)
	b = await _silent()
	_is(b < -100.0, "a loop stops when told (%.0f dB)" % b)


func _crowds() -> void:
	var players: Node = _s.get_node("Players")
	for i in 40:
		for k: String in ["step_lino", "tread_moth", "till_key", "pick_can", "drip", "cloth", "coin", "put_box", "receipt_print", "claw"]:
			_s.play(k, Vector3(randf() * 9.0, 1.0, randf() * 8.0))
		await process_frame
	_is(players.busy() <= players.MOST + 2, "no more than so many at once (%d)" % players.busy())
	_is(_s.play("harm") > 0, "what matters is still heard")
	await _kit.wait(1.0)
	players.logging = true
	players.log_to.clear()
	var takes := {}
	var last: AudioStream = null
	var twice := 0
	for i in 24:
		var k: Object = _s._shelf.find("till_key")
		var s: AudioStream = _s._shelf.pick(k)
		twice += int(s == last)
		last = s
		takes[s] = true
	_is(twice == 0 and takes.size() > 5, "never the same take twice running")
	players.logging = false


func _wall() -> void:
	var id: int = _s.loop("grill_sizzle", Vector3(4, 1, 4), {"gain": 3.0})
	await _kit.wait(0.4)
	var a: Vector3 = await _hear(0.7)
	_s.pause(true)
	await _kit.wait(0.6)
	var b: Vector3 = await _hear(0.7)
	_is(a.x - b.x > 6.0, "a sheet on top of the shop puts it behind a wall (%.1f dB)" % (a.x - b.x))
	_s.stop(id, 0.05)
	await _kit.wait(0.3)
	_s.play("ui_stamp")
	var c: Vector3 = await _hear(0.3)
	_s.pause(false)
	await _kit.wait(1.0)
	_s.play("ui_stamp")
	var d: Vector3 = await _hear(0.3)
	_is(absf(c.x - d.x) < 5.0, "but not the buttons (%.1f, %.1f)" % [c.x, d.x])


func _stops() -> void:
	var id: int = _s.loop("grill_sizzle", Vector3(4, 1, 4))
	await _kit.wait(0.4)
	_s.hush(true)
	var a: float = await _silent()
	_is(a < -100.0, "nothing goes on while the window is away (%.0f dB)" % a)
	_s.hush(false)
	await _kit.wait(0.3)
	var b: Vector3 = await _hear(0.4)
	_is(b.x > -70.0 and _s._players.is_on(id), "and everything does again after")


func _tunes() -> void:
	var r: Node = _s.radio
	r.scene("night", 1)
	await _kit.wait(1.0)
	_is(r.tune == "", "a breath before the first note")
	await _until(func() -> bool: return r.position() > 0.4, 9.0)
	_is(r.tune == "bayFour", "the first night's tune is Bay Four, not " + r.tune)
	var a: Vector3 = await _hear(1.5)
	_is(a.x > -60.0, "and it can be heard (%.0f dB)" % a.x)
	r.warm = 1.0
	r.hurry = 1.0
	await _kit.wait(0.5)
	_is(r._gains[r._parts.find("warm")] > 0.9 and r._gains[r._parts.find("hurry")] > 0.9, "more of the band when it is asked for")
	r.warm = 0.0
	r.hurry = 0.0
	# Let it run out by itself.
	r._p.seek(r._s.get_sync_stream(0).get_length() - 0.6)
	await _until(func() -> bool: return r.tune != "bayFour", 6.0)
	_is(r.tune == "lampWorks" and r._p.playing, "then the next, by itself: " + r.tune)
	r.skip()
	await _kit.wait(0.2)
	_is(r.tune == "reservoir", "and on: " + r.tune)
	for n: int in [7, 8, 9, 10, 11]:
		r.scene("night", n)
		await _until(func() -> bool: return r.position() > 0.1 and r._starts < 0.0, 9.0)
		_is(r.form == ["keys", "box", "slow", "plain", "whistle"][n - 7], "reception on night %d: %s" % [n, r.form])
	r.scene("night", 2, true)
	await _until(func() -> bool: return r.position() > 0.1 and r._starts < 0.0, 9.0)
	_is(r.tune == "reservoir", "the jukebox has its own list")
	r.scene("")
	var b: float = await _silent(8.0)
	_is(b < -100.0, "silence is silence (%.0f dB)" % b)


func _cuts() -> void:
	var r: Node = _s.radio
	r.scene("night", 3)
	await _until(func() -> bool: return r.position() > 0.8, 9.0)
	var at: float = r.position()
	r.power(false)
	var a: float = await _silent(6.0)
	_is(a < -100.0, "the radio dies with the power (%.0f dB)" % a)
	var held: float = r.position()
	_is(held > at and held < at + 1.6, "winding down on the way (from %.2f to %.2f s)" % [at, held])
	r.power(true)
	await _kit.wait(1.8)
	_is(r._p.playing and r.position() > held + 0.4, "and takes up where it was")
	r.dip(0.12, 1.5)
	var now := func() -> float: return AudioServer.get_bus_volume_linear(AudioServer.get_bus_index("Radio"))
	_is(await _until(func() -> bool: return now.call() < 0.15, 1.5), "it keeps quiet when told (%.2f)" % now.call())
	_is(await _until(func() -> bool: return now.call() > 0.9, 6.0), "and then comes back (%.2f)" % now.call())
	r.power(false)
	await _until(func() -> bool: return r._p.stream_paused, 5.0)
	r.scene("day", 3)
	_is(await _until(func() -> bool: return r.position() > 0.3, 9.0) and r._p.playing, "a new scene has power of its own")


## The clerk's own song: not before the floor has shown who hears it, and then there and back.
func _song() -> void:
	var r: Node = _s.radio
	r.scene("night", 2)
	await _until(func() -> bool: return r.position() > 0.3, 9.0)
	r.own(true)
	await _kit.wait(2.4)
	_is(not r._q.playing, "the radio keeps to its station while nobody knows who is there")
	r.known = true
	_is(await _until(func() -> bool: return r._q.playing and r._own >= 1.0, 6.0), "it slips onto the clerk's own song")
	_is(r._p.volume_db < -20.0 and r._q.volume_db > -9.0, "and off its station (%.0f and %.0f dB)" % [r._p.volume_db, r._q.volume_db])
	r.own(false)
	_is(await _until(func() -> bool: return not r._q.playing, 8.0) and r._own_at > 1.0, "and finds its way back")
	_is(r.tune == "lampWorks" and r._p.volume_db > -6.0, "to where it was (%.0f dB)" % r._p.volume_db)
	r.known = false


func _mouths() -> void:
	var g := Someone.new()
	for w: String in Kit.KINDS:
		g.species = w
		_s.voice(w, "Is there anything in wool?", g, "plain", 0.0, 3)
		_kit.clear()
		var open := 0.0
		for i in 24:
			await _kit.wait(0.05)
			open = maxf(open, _s.mouth(g))
		var l := Kit.level(_kit.heard())
		_is(l.x > -50.0, "%s speaks (%.0f dB)" % [w, l.x])
		_is(open > 0.2, "%s opens their mouth" % w)
		await _kit.wait(0.5)
	_is(_s._throats.talk < 0.6, "the radio is let back in when they have finished")


func _events() -> void:
	var g := Someone.new()
	var state := {"product": "socks", "qty": 2}
	var ref := {"kind": "rack", "x": 5.0, "z": 4.0, "state": state, "uid": 3, "index": 0}
	var players: Node = _s.get_node("Players")
	players.logging = true
	for e: Dictionary in [
		{"e": "bus-coming", "i": 0}, {"e": "bus-stop"}, {"e": "bus-honk"}, {"e": "bus-shut"}, {"e": "bus-gone"}, {"e": "last-bus"},
		{"e": "alight", "g": g}, {"e": "ask", "g": g}, {"e": "talk", "g": g}, {"e": "refuse", "g": g, "id": "salt"},
		{"e": "serve", "g": g, "id": "socks", "price": 4.0, "tip": 1.0, "streak": 5, "perfect": true},
		{"e": "harm", "g": g, "id": "salt"}, {"e": "strand", "g": g}, {"e": "walkout", "g": g}, {"e": "help", "g": g},
		{"e": "incident", "g": g, "species": "moth", "x": 3.0, "z": 3.0}, {"e": "impulse", "g": g, "id": "chocolate", "ref": ref, "price": 2.0},
		{"e": "coin", "g": g, "x": 6.0, "z": 5.0, "amount": 2.0}, {"e": "learned", "species": "moth", "need": "hunger"},
		{"e": "trust", "species": "moth", "level": 1, "g": g}, {"e": "take", "id": "socks", "ref": ref}, {"e": "putback", "id": "socks", "ref": ref},
		{"e": "putback", "id": "socks", "ref": null}, {"e": "empty", "ref": ref}, {"e": "restock", "ref": ref, "cost": 3.0}, {"e": "broke"},
		{"e": "ready", "ref": ref}, {"e": "crate", "on": true}, {"e": "crate", "on": false}, {"e": "tube", "i": 0, "on": false}, {"e": "tube", "i": 0, "on": true},
		{"e": "power", "on": false}, {"e": "power", "on": true}, {"e": "knock", "id": "socks", "ref": ref}, {"e": "salted"}, {"e": "streak-lost", "was": 4},
		{"e": "dawn"}]:
		players.log_to.clear()
		_kit.clear()
		_s.event(e)
		await _kit.wait(0.7)
		if e.e in ["ask", "talk"]:
			_is(Kit.level(_kit.heard()).x > -50.0, "%s is heard" % e.e)
		else:
			_is(players.log_to.size() > 0, "%s is heard" % e.e)
	players.log_to.clear()
	for id: String in Answers.GOODS:
		_s.goods("pick", id, Vector3(5, 1, 4))
		await _kit.wait(0.05)
	_is(players.log_to.size() >= Answers.GOODS.size() - 3, "everything for sale has its sound (%d)" % players.log_to.size())
	for m: String in ["beep", "key", "drawer", "shut", "pocket"]:
		players.log_to.clear()
		_s.mark(m, g)
		_is(players.log_to.size() == 1, "a movement's %s is heard" % m)
	players.logging = false


func _scenes() -> void:
	for w: String in ["title", "day", "ending", "dawn", "night"]:
		_s.scene(w, 2)
		await _kit.wait(3.2)
		var a: Vector3 = await _hear(1.0)
		_is(a.x > -65.0, "%s has air in it (%.0f dB)" % [w, a.x])
		_is(_s.radio.tune != "", "%s has its music" % w)
	_s.silence()
	var b: float = await _silent(8.0)
	_is(b < -100.0, "and then nothing (%.0f dB)" % b)


# ------------------------------------------------------------- what came with the second half of the game

## When something is down and when not, by ear alone: [[from, until], ...] in seconds.
static func _downs(b: PackedVector2Array) -> Array[Vector2]:
	var step := 88  # two thousandths of a second
	var env := PackedFloat32Array()
	var top := 0.0
	for i in range(0, b.size() - step, step):
		var m := 0.0
		for k in step:
			m = maxf(m, absf(b[i + k].x) + absf(b[i + k].y))
		env.append(m)
		top = maxf(top, m)
	var out: Array[Vector2] = []
	var from := -1
	var last := -1
	for i in env.size():
		if env[i] > top * 0.06:
			if from < 0:
				from = i
			last = i
		elif from >= 0 and i - last > 12:
			out.append(Vector2(from, last + 1) * step / Kit.RATE)
			from = -1
	if from >= 0:
		out.append(Vector2(from, last + 1) * step / Kit.RATE)
	return out


## What was knocked, read back by somebody who knows the code and the speed and hears nothing else.
static func _read(d: Array[Vector2], beat: float) -> String:
	var letters := {}
	for c: String in Morse.CODE:
		letters[Morse.CODE[c]] = c
	var out := ""
	var now := ""
	for i in d.size():
		var dash := d[i].y - d[i].x > beat * 2.0
		now += "-" if dash else "."
		var rest := (d[i + 1].x - d[i].x) / beat - (3.0 if dash else 1.0) if i + 1 < d.size() else 99.0
		if rest > 2.0:
			out += letters.get(now, "?")
			now = ""
			if rest > 5.0 and i + 1 < d.size():
				out += " "
	return out


func _morse() -> void:
	var g := Someone.new()
	g.folk = "headland"
	var worst := 0.0
	var short := 9.0
	var long := 0.0
	var off: Array[int] = []
	for words: String in ["TEA", "TEA PLEASE", "WHO WROTE THE SIGN", "ELEVEN YEARS", "GOOD HAND", "JUMP BOX QVZ 1970"]:
		var beats := Morse.beats(words)
		await _silent()
		_kit.clear()
		_s.knock(g, beats, 0.35)
		await _until(func() -> bool: return _kit.clock() > Morse.length(beats) + 0.9, 30.0)
		var d := _downs(_kit.heard())
		var said := _read(d, Morse.BEAT)
		_is(said == words, "%s is knocked, and %s is heard" % [words, said])
		if d.size() != beats.size():
			_is(false, "%s: %d knocks, %d heard" % [words, beats.size(), d.size()])
			continue
		off.clear()
		for i in d.size():
			off.append(roundi((d[i].x - d[0].x - beats[i][0] + beats[0][0]) * 1000.0))
			worst = maxf(worst, absf(off[-1]) / 1000.0)
			if beats[i][1] - beats[i][0] > Morse.BEAT * 2.0:
				long = maxf(long, absf(d[i].y - d[i].x - 3.0 * Morse.BEAT))
			else:
				short = minf(short, Morse.BEAT - (d[i].y - d[i].x))
		if off.any(func(ms: int) -> bool: return absi(ms) > 12):
			print("  %s, thousandths of a second late: %s" % [words, off])
	print("  knocks fall within %.0f ms of their beat; a dash is within %.0f ms of three beats; a dot is over %.0f ms before its beat is" % [worst * 1000.0, long * 1000.0, short * 1000.0])
	_is(worst < 0.012, "every knock on its beat (%.0f ms off)" % (worst * 1000.0))
	_is(long < 0.04, "a dash is three beats long (%.0f ms off)" % (long * 1000.0))
	_is(short > 0.0, "a dot is over within its beat")
	# Somebody answers in the middle of it.
	_s.knock(g, Morse.beats("THREE SHIPS OUT"), 0.1)
	await _kit.wait(0.8)
	_s.knock(g, [])
	await _kit.wait(0.25)
	var b: float = (await _hear(0.5)).x
	_is(b < -70.0, "left off in the middle (%.0f dB)" % b)


func _folk() -> void:
	var g := Someone.new()
	g.species = "person"
	var usual := 0.0
	for who: String in ["", "oldman", "biscuit", "ditto"]:
		g.folk = who
		await _silent()
		_kit.clear()
		_s.speak(g, "Good evening. I was only passing by the window.")
		await _until(func() -> bool: return _kit.clock() > 2.4, 9.0)
		var l := Kit.level(_kit.heard())
		if who == "":
			usual = l.y
		_is(absf(l.y - usual) < 5.0 and l.x > -50.0, "%s speaks about as loudly as anybody (%.1f dB, %.1f)" % [who if who else "a stranger", l.y, usual])
	g.folk = "headland"
	g.says = {"text": "They hold up their own cup.", "tone": "order"}
	await _silent()
	_kit.clear()
	_s.event({"e": "ask", "g": g})
	_s.speak(g, "They slide it back across the counter.")
	await _kit.wait(0.8)
	_is(Kit.level(_kit.heard()).x < -80.0, "Taps never says a word")
	_kit.clear()
	_s.event({"e": "hail", "g": g})
	await _kit.wait(0.8)
	_is(Kit.level(_kit.heard()).x > -50.0, "but asks with a knuckle")


func _names_of(log_: Array) -> Array:
	return log_.map(func(l: Array) -> String: return l[1])


func _hands() -> void:
	var players: Node = _s.get_node("Players")
	players.logging = true
	players.log_to.clear()
	var at := Vector3(2.0, 1.0, 5.0)
	var c := CoffeePrep.new({"cup": "small", "milk": true, "sugar": 1, "extra": ""})
	_s.making(c, at)
	var run := func(p: Prep, secs: float) -> void:
		var end := _kit.clock() + secs
		var was := _kit.clock()
		while _kit.clock() < end:
			await process_frame
			p.tick(_kit.clock() - was)
			was = _kit.clock()
	_kit.clear()
	c.press("small")
	await _kit.wait(0.1)
	c.press("sugar")
	await _kit.wait(0.1)
	c.press("black")
	await run.call(c, 0.2)
	var hands: Node = _s.get_node("Hands")
	var low: float = players._by_id[hands._stream].bend
	_is(players.is_on(hands._stream), "it pours")
	await run.call(c, 0.9)
	var high: float = players._by_id[hands._stream].bend
	_is(high > low * 1.25, "the stream climbs as the cup fills (%.2f to %.2f)" % [low, high])
	c.release()
	_is(hands._stream == 0, "and stops")
	c.press("sugar")
	await _kit.wait(0.1)
	c.press("lid")
	await _kit.wait(0.1)
	c.press("take")
	await _kit.wait(0.1)
	var all := _names_of(players.log_to)
	for n: String in ["prep_cup", "prep_drop_dry", "prep_pour", "coffee_start", "prep_stop", "prep_drop", "prep_lid", "prep_take"]:
		_is(n in all, n + " is heard")
	_is(all.find("prep_drop_dry") < all.find("prep_drop"), "sugar clicks in an empty cup and not in a full one")
	c = CoffeePrep.new({"cup": "large"})
	_s.making(c, at)
	c.press("large")
	c.press("black")
	await run.call(c, 2.9)
	_is("prep_spill" in _names_of(players.log_to) and hands._stream == 0, "too much runs over, and that is the end of it")
	c.press("clear")
	_is("prep_clear" in _names_of(players.log_to), "tipped away")
	players.log_to.clear()
	var h := HotdogPrep.new({"how": "golden", "mustard": true})
	_s.making(h, at)
	h.press("bun")
	h.press("sausage_1")
	h.press("mustard")
	await run.call(h, 0.5)
	h.release()
	h.press("onions")
	h.press("wrap")
	h.press("take")
	await _kit.wait(0.1)
	all = _names_of(players.log_to)
	for n: String in ["prep_bun", "prep_sausage", "prep_squeeze", "prep_let_go", "prep_onions", "prep_wrap", "pick_paper"]:
		_is(n in all, n + " is heard")
	h = null
	players.logging = false


## A night by the rules with everything in it that came later: the punch clock, boxes, the van, the curtain, and what
## somebody has hung up.
func _goods() -> void:
	var players: Node = _s.get_node("Players")
	players.logging = true
	players.log_to.clear()
	var save := Shop.new_save(3)
	save.money = 500.0
	var n := Night.new(save, 31, false, Rules.new())
	_s.scene("night", 1)
	var hung := {"clock": "flip", "window": "neon_open", "counter": "radio"}
	var curtain := [false]
	# So many seconds of the shop, as it is between two pictures.
	var go := func(secs: float) -> void:
		var was := _kit.clock()
		var end := was + secs
		while _kit.clock() < end:
			await process_frame
			n.update(clampf(_kit.clock() - was, 0.0, 0.1), NightInput.new())
			was = _kit.clock()
			for e: Dictionary in n.events:
				_s.event(e)
			n.events.clear()
			_s.follow(n, {"door": 0.0, "dawn": 0.0, "hung": hung, "curtain": curtain[0]})
	var heard := func(name_: String) -> bool: return name_ in _names_of(players.log_to)
	_kit.clear()
	await go.call(0.2)
	_is(n.phase == "prep", "before opening time")
	var some: String = Stockroom.sold(save)[0]
	_is(n.send_van({some: 2}), "the van is sent for")
	await go.call(8.0)
	_is(n.boxes.size() == 2, "two boxes have come (%d)" % n.boxes.size())
	for s: String in ["van_in", "van_door", "crate_set"]:
		_is(heard.call(s), s + " is heard")
	var all := _names_of(players.log_to)
	_is(all.find("van_in") < all.find("van_door") and all.find("van_door") < all.find("crate_set"), "in that order")
	await go.call(2.4)
	_is(heard.call("van_out"), "and the van drives away")
	players.log_to.clear()
	curtain[0] = true
	await go.call(0.6)
	curtain[0] = false
	await go.call(0.4)
	_is(_names_of(players.log_to).count("curtain") == 2, "the curtain, there and back")
	n._lift(n.boxes[-1])
	await go.call(0.5)
	_is(heard.call("crate_lift"), "a box is taken up")
	n.set_down()
	await go.call(0.2)
	_is(heard.call("crate_set") and not heard.call("crate_fold"), "and set down again")
	players.log_to.clear()
	_s.event({"e": "stocked", "id": some, "ref": n.slots[0], "left": 0})
	_s.event({"e": "crate", "on": false})
	await go.call(0.5)
	_is(heard.call("crate_fold") and not heard.call("crate_set"), "an empty one folds up")
	players.log_to.clear()
	n.clock_in()
	await go.call(2.4)
	_is(heard.call("punch_clock") and heard.call("unlock"), "the card, and the bolt")
	players.log_to.clear()
	n.clock = 22.0 * 60.0 + 58.0
	await go.call(0.5)
	n.clock += 1.0
	await go.call(0.5)
	n.clock += 1.0
	await go.call(0.5)
	all = _names_of(players.log_to)
	_is(all.count("flip_leaf") >= 2 and not "clock_tick" in all, "the flip clock turns its leaves and does not tick")
	players.log_to.clear()
	hung.clock = "loft"
	n.clock = 23.0 * 60.0 + 59.0
	await go.call(0.4)
	n.clock += 1.0
	await go.call(1.4)
	_is(heard.call("loft_bird") and (heard.call("clock_tick") or heard.call("clock_tock")), "something looks out on the hour, and the clock ticks")
	n.clerk.x = 5.6
	n.clerk.z = 1.0
	await go.call(0.6)
	_is(heard.call("neon_buzz"), "the sign buzzes for whoever stands under it")
	players.log_to.clear()
	n.clerk.x = 0.8
	n.clerk.z = 4.5
	_s.get_node("Air")._due["hello"] = 0.0
	await go.call(0.5)
	_is(heard.call("radio_hello"), "the small radio says hello")
	n.clerk.z = 7.0
	_s.follow(null)
	players.logging = false
