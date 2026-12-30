extends "res://tests/sim/kit.gd"
## Saving, loading, and bringing a game over from the browser version.

const Replay := preload("res://tests/sim/replay.gd")
const DIR := "user://test-saves"


func _clean() -> void:
	SaveIo.dir = DIR
	for f in DirAccess.get_files_at(DIR) if DirAccess.dir_exists_absolute(DIR) else PackedStringArray():
		DirAccess.remove_absolute(DIR + "/" + f)


func _files() -> Array[String]:
	var out: Array[String] = []
	out.assign(DirAccess.get_files_at(DIR))
	out.sort()
	return out


func _put(file: String, text: String) -> void:
	DirAccess.make_dir_recursive_absolute(DIR)
	var f := FileAccess.open(DIR + "/" + file, FileAccess.WRITE)
	f.store_string(text)
	f.close()


## Somewhere in the middle of a game, with something in every pocket.
func _some_save() -> Save:
	var s := Shop.new_save(8)
	s.night = 5
	s.money = 154.5
	s.trust = {"moth": 4.5, "statue": 0.0}
	s.learned = ["moth.hungry", "person.bored"]
	s.burned = ["frost"]
	s.met = ["person", "moth"]
	s.found = ["moth"]
	s.name = "Sam \"Nights\" Ö'Dea"
	s.style.sign = "LAMPLIT"
	s.taught = ["basics", "note-2"]
	s.history = [{"night": 1, "served": 7, "total": 7, "takings": 41.5, "goals": 2}]
	Daytime.buy_fixture(s, "stand")
	Daytime.buy_upgrade(s, "mop")
	Daytime.buy_upgrade(s, "backbar")
	return s


func _alike(a: Save, b: Save, what: String) -> void:
	if check(a != null and b != null, what + ": nothing there (%s)" % SaveIo.problem):
		same(Replay._differs(a.to_data(), b.to_data(), "save"), "", what)


# ------------------------------------------------------------- the browser version's own tests


func test_comes_back_exactly_as_it_was_left() -> void:
	_clean()
	var s := _some_save()
	check(SaveIo.write(2, s, 83.5), SaveIo.problem)
	_alike(SaveIo.read(2), s, "read back")
	SaveIo.erase(2)
	check(SaveIo.read(2) == null, "still there after being erased")
	same(_files().size(), 0, "files left")


func test_fills_in_what_an_older_save_did_not_have() -> void:
	var d := Shop.new_save(8).to_data()
	d.erase("taught")
	d.erase("revealed")
	d.style = {"floor": "checker"}
	# The board floor needs better flooring than a new shop has, but the browser never minded.
	var s := SaveIo.from_browser(JSON.stringify(d))
	if check(s != null, SaveIo.problem):
		same(s.taught.size(), 0, "taught")
		same(s.revealed, false, "revealed")
		same(s.style.floor, "checker", "floor")
		same(s.style.sign, "BAY 4", "sign")
		same(s.seed, 8, "seed")


func test_refuses_rubbish_and_says_so() -> void:
	for t: String in ["", "nonsense", "{}", "{\"v\":2,\"fixtures\":[]}", "null", "[]", "{\"v\":1}", "7", "\"\"", "'", "{\"v\":1,\"fixtures\":[{}]}", "{\"v\":1,\"fixtures\":[],\"money\":\"lots\"}"]:
		check(SaveIo.from_browser(t) == null, "took %s for a save" % t)
		check(SaveIo.problem != "", "said nothing about %s" % t)


# ------------------------------------------------------------- keeping it safe


func test_the_load_screen_has_what_it_needs() -> void:
	_clean()
	same(SaveIo.latest(), 0, "latest of none")
	check(SaveIo.write(3, _some_save(), 83.5), SaveIo.problem)
	var c := SaveIo.card(3)
	same([c.state, c.night, c.money, c.met, c.found, c.ended, c.minutes], ["good", 5, _some_save().money, 1, 1, "", 83.5], "card")
	same(c.name, "Sam \"Nights\" Ö'Dea", "name")
	check(c.saved.length() == 19 and c.saved[10] == "T", "date: " + c.saved)
	same(SaveIo.list().map(func(q: SaveIo.Card) -> String: return q.state), ["empty", "empty", "good", "empty", "empty"], "the shelf")
	same(SaveIo.latest(), 3, "latest")
	var text := FileAccess.get_file_as_string(DIR + "/slot_3.json")
	check(text.contains("\n\t\t\"money\": 1"), "not laid out to be read")


func test_keeps_the_one_before() -> void:
	_clean()
	for night: int in [1, 2, 3]:
		var s := Shop.new_save(4)
		s.night = night
		check(SaveIo.write(1, s), SaveIo.problem)
	same(_files(), ["slot_1.backup.json", "slot_1.json"] as Array[String], "files")
	same(SaveIo.read(1).night, 3, "the save")
	SaveIo.dir = DIR
	DirAccess.remove_absolute(DIR + "/slot_1.json")
	same(SaveIo.card(1).state, "backup", "with the save gone")
	same(SaveIo.read(1).night, 2, "the backup")


func test_never_writes_over_a_damaged_file() -> void:
	for rubbish: String in ["", "{\"game\": \"Night Sh", "[]", "{\"game\":\"Night Shift\",\"version\":1,\"save\":{\"v\":1}}"]:
		_clean()
		var s := _some_save()
		check(SaveIo.write(1, s), SaveIo.problem)
		s.night = 6
		check(SaveIo.write(1, s), SaveIo.problem)
		_put("slot_1.json", rubbish)
		same(SaveIo.card(1).state, "backup", "state with \"%s\"" % rubbish)
		check(SaveIo.card(1).problem != "", "nothing said about it")
		same(SaveIo.read(1).night, 5, "read from the backup")
		same(_files().size(), 2, "files after only looking")
		s.night = 7
		check(SaveIo.write(1, s), SaveIo.problem)
		same(SaveIo.read(1).night, 7, "after saving again")
		var aside := _files().filter(func(f: String) -> bool: return f.contains("damaged"))
		if same(aside.size(), 1, "damaged files set aside"):
			same(FileAccess.get_file_as_string(DIR + "/" + aside[0]), rubbish, "what is in it")
		DirAccess.remove_absolute(DIR + "/slot_1.json")
		same(SaveIo.read(1).night, 5, "the good backup is still the good backup")


func test_nothing_left_to_open_is_said_and_kept() -> void:
	_clean()
	_put("slot_1.json", "oh dear")
	_put("slot_1.backup.json", "oh no")
	same(SaveIo.card(1).state, "damaged", "state")
	check(SaveIo.read(1) == null and SaveIo.problem != "", "opened something")
	same(SaveIo.latest(), 0, "latest")
	check(SaveIo.write(1, _some_save()), SaveIo.problem)
	same(_files().size(), 3, "both kept, and the new one")
	_alike(SaveIo.read(1), _some_save(), "the new one")


func test_survives_being_switched_off_halfway() -> void:
	# While the new file was being written: half of it lies beside a good one.
	_clean()
	var s := _some_save()
	check(SaveIo.write(1, s), SaveIo.problem)
	var good := FileAccess.get_file_as_string(DIR + "/slot_1.json")
	_put("slot_1.new.json", good.left(200))
	same(SaveIo.card(1).state, "good", "half written")
	_alike(SaveIo.read(1), s, "half written")
	# Between moving the old one away and moving the new one in.
	s.night = 6
	check(SaveIo.write(1, s), SaveIo.problem)
	DirAccess.rename_absolute(DIR + "/slot_1.json", DIR + "/slot_1.new.json")
	same(SaveIo.card(1).state, "good", "half moved")
	same(SaveIo.read(1).night, 6, "half moved")
	s.night = 7
	check(SaveIo.write(1, s), SaveIo.problem)
	same(_files(), ["slot_1.backup.json", "slot_1.json"] as Array[String], "tidied up")
	DirAccess.remove_absolute(DIR + "/slot_1.json")
	same(SaveIo.read(1).night, 6, "the interrupted one became the backup")


func test_leaves_later_versions_alone() -> void:
	_clean()
	var text := "{\"game\":\"Night Shift\",\"version\":2,\"save\":{\"anything\":1}}"
	_put("slot_1.json", text)
	same(SaveIo.card(1).state, "newer", "state")
	check(SaveIo.read(1) == null, "opened it")
	check(not SaveIo.write(1, _some_save()) and SaveIo.problem != "", "wrote over it")
	same(FileAccess.get_file_as_string(DIR + "/slot_1.json"), text, "what is in it afterwards")


func test_says_so_when_the_disk_refuses() -> void:
	_clean()
	var s := _some_save()
	check(SaveIo.write(1, s), SaveIo.problem)
	# Somebody else has the file open.
	var held := FileAccess.open(DIR + "/slot_1.json", FileAccess.READ)
	s.night = 6
	check(not SaveIo.write(1, s) and SaveIo.problem != "", "moved a file that was held open")
	held.close()
	same(SaveIo.read(1).night, 5, "the last save")
	check(SaveIo.write(1, s), SaveIo.problem)
	same(SaveIo.read(1).night, 6, "once it was let go")


func test_does_not_write_down_nonsense() -> void:
	_clean()
	var s := _some_save()
	check(SaveIo.write(1, s), SaveIo.problem)
	s.money = NAN
	check(not SaveIo.write(1, s) and SaveIo.problem != "", "saved a till full of nothing")
	near_same(SaveIo.read(1).money, _some_save().money, "what was there before")


func near_same(got: float, want: float, what: String) -> void:
	check(absf(got - want) < 1e-9, "%s: got %s, wanted %s" % [what, got, want])


# ------------------------------------------------------------- from the browser


func test_brings_every_kind_of_browser_save_across_intact() -> void:
	_clean()
	var saves: Array[String] = []
	for run: String in ["campaign-decent-3", "last-bus-walk", "shopkeeper-3", "cruel-1"]:
		for l in FileAccess.get_file_as_bytes(Replay.TRACES + run + ".txt.gz").decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP).get_string_from_utf8().split("\n"):
			if l.begins_with("save "):
				saves.append(l.substr(5))
	over(saves.size(), 200, "real saves to try")
	for i in saves.size():
		var want: Dictionary = JSON.parse_string(saves[i])
		var s := SaveIo.from_browser(saves[i])
		if not check(s != null, "save %d: %s" % [i, SaveIo.problem]):
			continue
		same(Replay._differs(want, s.to_data(), "save"), "", "save %d" % i)
		same(Replay._differs(want, JSON.parse_string(JSON.stringify(s.to_data(), "\t", false, true)), "save"), "", "save %d, written out" % i)
		if i % 20 == 0:
			check(SaveIo.write(4, s), SaveIo.problem)
			same(Replay._differs(want, SaveIo.read(4).to_data(), "save"), "", "save %d, by way of the disk" % i)


func test_takes_what_a_real_browser_kept() -> void:
	for text: String in JSON.parse_string(FileAccess.get_file_as_string("res://tests/sim/browser_saves.json")).saves:
		var s := SaveIo.from_browser(text)
		if not s:
			check(false, "a real save was turned away: " + SaveIo.problem)
			continue
		var was: Dictionary = JSON.parse_string(text)
		var now: Dictionary = JSON.parse_string(JSON.stringify(s.to_data(), "", false, true))
		check(was.recursive_equal(now, 9), "something was lost from a real save")


func test_does_not_mind_how_it_was_copied() -> void:
	var s := _some_save()
	# Not in alphabetical order, which is what Godot likes best.
	var plain := JSON.stringify(s.to_data(), "", false)
	var quoted := JSON.stringify(plain)
	for t: String in [
		plain, "\uFEFF" + plain, "\n  " + plain + "\r\n", quoted, "'" + plain.replace("\\", "\\\\").replace("'", "\\'") + "'",
		JSON.stringify({"night-shift.settings": "{}", "night-shift.save": plain}), JSON.stringify(s.to_data(), "  ", false),
	]:
		_alike(SaveIo.from_browser(t), s, "copied as " + t.left(24))


func test_says_what_is_wrong_with_a_spoilt_one() -> void:
	var spoil: Array[Callable] = [
		func(d: Dictionary) -> void: d.money = "plenty",
		func(d: Dictionary) -> void: d.night = 2.5,
		func(d: Dictionary) -> void: d.fixtures[0].kind = "helipad",
		func(d: Dictionary) -> void: d.fixtures[1].x = 40,
		func(d: Dictionary) -> void: d.fixtures[1].uid = d.fixtures[0].uid,
		func(d: Dictionary) -> void: d.fixtures[3].slots.pop_back(),
		func(d: Dictionary) -> void: d.fixtures[3].slots[0].product = "gold",
		func(d: Dictionary) -> void: d.fixtures[3].slots[0].qty = -1,
		func(d: Dictionary) -> void: d.up["rocket"] = 1,
		func(d: Dictionary) -> void: d.up["mop"] = 9,
		func(d: Dictionary) -> void: d.backbar = [],
		func(d: Dictionary) -> void: d.trust["wolf"] = 1,
		func(d: Dictionary) -> void: d.found = "all",
		func(d: Dictionary) -> void: d.learned = ["moth"],
		func(d: Dictionary) -> void: d.style.floor = "lava",
		func(d: Dictionary) -> void: d.style.wallPal = 77,
		func(d: Dictionary) -> void: d.history = [1, 2],
		func(d: Dictionary) -> void: d.ended = "badly",
	]
	for i in spoil.size():
		var d: Dictionary = JSON.parse_string(JSON.stringify(_some_save().to_data()))
		check(SaveIo._wrong_with(d) == "", "fine to begin with")
		spoil[i].call(d)
		check(SaveIo.from_browser(JSON.stringify(d)) == null and SaveIo.problem.begins_with("That save is damaged: "), "spoilt %d: took it, or said \"%s\"" % [i, SaveIo.problem])
	_clean()
	DirAccess.remove_absolute(DIR)
	SaveIo.dir = "user://saves"


func test_whatever_is_let_in_can_be_played() -> void:
	var r := Rng.new(5)
	var junk := [null, true, "x", "", -1, 0, 1.5, 3, 99999, 1e300, [], {}, [1], {"a": 1}, "moth", "sandwich"]
	var taken := 0
	for i in 400:
		var d: Dictionary = JSON.parse_string(JSON.stringify(_some_save().to_data(), "", false))
		# Somewhere in there, at any depth, something is gone or has turned into something else.
		var at: Variant = d
		while true:
			var key: Variant = r.pick(at.keys() if at is Dictionary else range(at.size()))
			var inside: Variant = at[key]
			if (inside is Dictionary or inside is Array) and inside and r.chance(0.8):
				at = inside
			elif at is Dictionary and r.chance(0.2):
				at.erase(key)
				break
			else:
				at[key] = r.pick(junk)
				break
		var s := SaveIo.from_browser(JSON.stringify(d, "", false))
		if not s:
			check(SaveIo.problem != "", "said nothing about damage %d" % i)
			continue
		taken += 1
		var what := "damage %d" % i
		_alike(SaveIo.from_browser(JSON.stringify(s.to_data(), "", false)), s, what)
		Daytime.forecast(s)
		Daytime.settle(s)
		Bot.day_shift(s)
		over(Shop.charm(s) + Shop.delivery_cost(s) + Shop.wanted_by(s.night).size(), 0.0, what)
		var n := Night.new(s, i)
		for k in 20:
			n.update(STEP, NightInput.new())
		check(is_finite(n.clerk.x + n.save.money), what)
	over(taken, 60, "damaged saves that could still be played")
	under(taken, 300, "damaged saves that could still be played")
