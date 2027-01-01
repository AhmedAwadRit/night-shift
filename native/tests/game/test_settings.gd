extends "res://tests/game/kit.gd"
## Settings are kept, come back, and a file full of nonsense does no harm.


func _new() -> GameSettings:
	var s := GameSettings.new()
	s.path = clean().path_join("settings.cfg")
	s.no_window = true
	return s


func test_everything_is_as_usual_at_first() -> void:
	var s := _new()
	s.read()
	for k: String in UiSettings.USUAL:
		if k not in ["motion", "shake", "flicker"]:
			same(s.value(k), UiSettings.USUAL[k], k)
	same(s.value("mop"), "hold", "mop")
	same(FileAccess.file_exists(s.path), false, "nothing is written before anything is changed")


func test_what_is_changed_comes_back() -> void:
	var other := {
		"master": 0.3, "music": 0.0, "sfx": 1.0, "voices": 0.25, "ambience": 0.5, "interface": 0.1, "detail": 540, "window": "borderless", "size": "1600x900",
		"vsync": false, "relaxed": true, "need_icons": true, "hints": false, "keys": "always", "text_size": 2, "plain_hand": true, "colours": "blue", "smaller": 1,
		"flicker": false, "shake": false, "motion": false, "mop": "toggle", "quality": 1, "knows": true,
	}
	var s := _new()
	s.read()
	for k: String in UiSettings.USUAL:
		check(other.has(k), "%s is tried here" % k)
	for k: String in other:
		var got: Array[String] = []
		s.changed.connect(func(what: String) -> void: got.append(what))
		s.change(k, other[k])
		same(s.value(k), other[k], k + " counts at once")
		check(got.has(k), k + " is told to the game")
	var t := GameSettings.new()
	t.path = s.path
	t.no_window = true
	t.read()
	for k: String in other:
		same(t.value(k), other[k], k + " is still so the next time")
	t.apply()
	same(Ui.text_size, 2, "the lettering is larger")
	same(Ui.motion, false, "and the paper lies still")


func test_changed_keys_come_back() -> void:
	var s := _new()
	s.read()
	s.apply()
	UiKeys.bound.mop[0].assign([KEY_M])
	s.change_keys()
	UiKeys.reset()
	check(not UiKeys.bound.mop[0].has(KEY_M), "back to the usual keys")
	var t := GameSettings.new()
	t.path = s.path
	t.no_window = true
	t.read()
	t.apply()
	same(UiKeys.bound.mop[0], [KEY_M], "M mops again")


func test_nonsense_in_the_file_is_passed_over() -> void:
	var s := _new()
	var f := FileAccess.open(s.path, FileAccess.WRITE)
	f.store_string("[settings]\nmaster=7\nmusic=0.5\ndetail=401\nwindow=\"sideways\"\nsize=\"big\"\ntext_size=9\nkeys=3\nwhat=true\nvsync=\"yes\"\n[keys]\nbound=4\n")
	f.close()
	s.read()
	same(s.values, {"music": 0.5}, "only what makes sense is taken")
	same(s.keys, {}, "and the keys are the usual ones")
	s.apply()


func test_a_file_that_is_no_file() -> void:
	var s := _new()
	var f := FileAccess.open(s.path, FileAccess.WRITE)
	f.store_buffer(PackedByteArray([0, 255, 3, 91, 91, 0, 17]))
	f.close()
	s.path = s.path.get_base_dir().path_join("elsewhere.cfg")
	s.read()
	same(s.value("master"), UiSettings.USUAL.master, "as usual")


func test_sizes_the_screen_has_room_for() -> void:
	var s := _new()
	var all := s.sizes()
	over(all.size(), 0, "there is a choice")
	for x: Array in all:
		check(GameSettings.fits("size", x[0]), "%s can be chosen" % x[0])
	same(all[0][0], UiSettings.USUAL.size, "the usual one is among them")
