extends Control
## Plays everything there is, in order: every sound, every line of a voice, every tune.
##
##   python tools/native/gd.py play res://tests/audio/library.tscn                  to listen
##   NS_LIMIT=900 python tools/native/gd.py shot res://tests/audio/library.tscn     silently, and
##                                                                                  says what was wrong
##   either with   floor till music voices        only those: families, or sounds whose name begins so
##
## Space holds it, left and right go back and on, up plays the same one again.

const Kit := preload("res://tests/audio/kit.gd")
const Shelf := preload("res://audio/shelf.gd")
const LINES := ["Is there anything in wool?", "Oh. That is not what I meant at all!", "It is raining. It was raining before."]

var _kit: Kit
var _list: Array = []
var _at := 0
var _jump := 0
var _hold := false
var _show := Label.new()
var _silent := false


func _ready() -> void:
	_silent = AudioServer.get_driver_name() == "Dummy"
	_show.set_anchors_and_offsets_preset(PRESET_FULL_RECT, PRESET_MODE_MINSIZE, 40)
	_show.add_theme_font_size_override("font_size", 22)
	add_child(_show)
	_kit = Kit.new(get_tree())
	var only: Array = Array(OS.get_cmdline_user_args()).filter(func(a: String) -> bool: return not a.begins_with("--"))
	var shelf := Shelf.new()
	for n: String in shelf.kinds:
		var k: Shelf.Kind = shelf.kinds[n]
		if only.is_empty() or only.any(func(o: String) -> bool: return n.begins_with(o) or k.files[0].begins_with(o + "/")):
			for i in 1 if _silent else mini(k.files.size(), 4):
				_list.append(["sound", n, k])
	if only.is_empty() or "voices" in only:
		for w: String in Kit.KINDS:
			for l: String in LINES:
				_list.append(["voice", w, l])
	if only.is_empty() or "music" in only:
		for n in 12:
			_list.append(["tune", n + 1])
	_run.call_deferred()


func _unhandled_key_input(e: InputEvent) -> void:
	if not e.is_pressed():
		return
	match (e as InputEventKey).keycode:
		KEY_SPACE:
			_hold = not _hold
		KEY_RIGHT:
			_jump = 1
		KEY_LEFT:
			_jump = -1
		KEY_UP:
			_jump = 2
		KEY_ESCAPE:
			get_tree().quit()


func _run() -> void:
	var bad := 0
	await _kit.wait(0.5)
	while _at < _list.size():
		var q: Array = _list[_at]
		_kit.clear()
		var secs := 1.0
		match q[0]:
			"sound":
				var k: Shelf.Kind = q[2]
				secs = 3.0 if k.loop else k.secs
				if _silent:
					secs = minf(secs, 1.4)
				_say("%s\n%s, %s" % [k.name, k.bus, "goes round" if k.loop else "%.2f s, %d of them" % [k.secs, k.files.size()]])
				if k.loop:
					_kit.sound.loop(k.name)
				else:
					_kit.sound.play(k.name)
			"voice":
				secs = 1.2 if _silent else 3.0
				_say("%s says\n%s" % [q[1], q[2]])
				_kit.sound.voice(q[1], q[2], null, ["plain", "upset", "happy"][_at % 3], 0.0, _at)
			"tune":
				secs = 4.0 if _silent else 24.0
				_say("the radio on night %d" % q[1])
				_kit.sound.radio.scene("night", q[1])
		await _wait(secs)
		if q[0] == "tune" and _at == _list.size() - 1:
			_kit.sound.radio.scene("")
		elif q[0] == "sound":
			_kit.sound.stop(q[1], 0.05)
		await _kit.wait(0.12 if _silent else 0.3)
		var l := Kit.level(_kit.heard())
		var what := ""
		if l.x < -66.0:
			what = "nothing was heard"
		elif l.x > -1.0:
			what = "too loud, %.1f dB" % l.x
		if what and not _jump:
			bad += 1
			print("  wrong: %s %s: %s" % [q[0], q[1], what])
		_at = clampi(_at + [1, 1, 0, -1][_jump], 0, _list.size())
		_jump = 0
	_kit.sound.silence()
	print("%d played, %d wrong" % [_list.size(), bad])
	if _silent:
		get_tree().quit(1 if bad else 0)


func _wait(secs: float) -> void:
	if _silent:
		# So many seconds of sound, however long this machine takes over them.
		while _kit.clock() < secs and _jump == 0:
			await get_tree().process_frame
		return
	var left := secs
	while (left > 0.0 or _hold) and _jump == 0:
		await get_tree().process_frame
		left -= get_process_delta_time()


func _say(what: String) -> void:
	_show.text = "%d of %d\n\n%s" % [_at + 1, _list.size(), what]
