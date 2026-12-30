extends "res://tests/game/kit.gd"
## Odete's letters: which are due, in which order, and when they count as read.


func _ids(s: Save, poor := false) -> Array[String]:
	var out: Array[String] = []
	for l in Post.due(s, poor):
		out.append(l.id)
	return out


## Reads everything due before a night, as the day does.
func _morning(s: Save, night: int) -> Array[String]:
	s.night = night
	var out: Array[String] = []
	for l in Post.due(s):
		Post.read(s, l)
		out.append(l.id)
	return out


func test_each_note_is_read_before_the_night_it_speaks_of() -> void:
	var s := Shop.new_save(1)
	Post.read(s, Post.first())
	same(s.taught.has("note-1"), true, "the first was read behind the counter")
	for n: int in range(2, 40):
		var got := _morning(s, n)
		same(got, ["note-%d" % n] if Data.NOTES.has(n) else [], "before night %d" % n)
	for n: int in Data.NOTES:
		check(s.taught.has("note-%d" % n), "note %d was read" % n)


func test_a_note_not_shown_comes_the_next_day() -> void:
	var s := Shop.new_save(1)
	s.night = 3
	var due := Post.due(s)
	same(_ids(s), _ids(s), "asking changes nothing")
	# Whoever left before reading it has it waiting.
	s.night = 4
	same(due[0].id, "note-3", "it was night 3's")
	check(_ids(s) == ["note-4"] if Data.NOTES.has(4) else _ids(s) == ["note-3"], "the newer one comes first: %s" % [_ids(s)])


func test_something_put_in_the_till() -> void:
	var s := Shop.new_save(1)
	s.night = 2
	var l := Post.due(s, true)
	same(l[0].id, "", "the float comes before the usual note")
	same(l[0].text, Data.FLOAT_NOTE.text, "in her words")
	Post.read(s, l[0])
	same(s.taught.has(""), false, "and is not kept as read")


## F-26: the confession names seven things, and is read once all seven are back, whatever else has happened.
func test_the_confession_waits_for_all_it_names() -> void:
	for early_badge: bool in [false, true]:
		var s := Shop.new_save(1)
		if early_badge:
			s.found.append("signal")
			_morning(s, 20)
		for sp in Post.BOX:
			check(not _ids(s).has("revealed"), "not before the %s" % sp)
			s.found.append(sp)
			if sp != Post.BOX[-1]:
				_morning(s, s.night + 1)
		check(_morning(s, s.night + 1).has("revealed"), "with the seventh it is there")
		same(s.revealed, true, "and is marked")
		check(not _ids(s).has("revealed"), "once is enough")


## F-27: a day between the confession and the last note.
func test_the_last_note_comes_a_day_later() -> void:
	var s := Shop.new_save(1)
	s.found.assign(Data.SPECIES_IDS.filter(func(x: String) -> bool: return x != "person"))
	same(s.found.size(), 8, "everything is back")
	s.name = "Bo"
	var got := _morning(s, 24)
	check(got.has("revealed") and not got.has("last"), "the confession on its own: %s" % [got])
	check(not _ids(s).has("last"), "not later the same day either")
	s.night = 25
	var l: Array[Post.Letter] = Post.due(s).filter(func(x: Post.Letter) -> bool: return x.id == "last")
	same(l.size(), 1, "the day after it is there")
	if l:
		check(l[0].text.contains("Bo") and not l[0].text.contains("{"), "with the name on the badge")
		Post.read(s, l[0])
	same(_ids(s).has("last"), false, "once is enough")


## A game from before the confession was dated has read it long ago.
func test_old_games_are_not_kept_waiting() -> void:
	var s := Shop.new_save(1)
	s.found.assign(Data.SPECIES_IDS.filter(func(x: String) -> bool: return x != "person"))
	s.revealed = true
	s.night = 30
	check(_ids(s).has("last"), "the last note is there")


func test_the_morning_after_an_ending_is_about_that() -> void:
	for how: String in ["left", "stayed"]:
		var s := Shop.new_save(1)
		s.night = 5
		s.ended = how
		s.found.assign(Data.SPECIES_IDS.filter(func(x: String) -> bool: return x != "person"))
		s.revealed = true
		for sp in s.found:
			s.taught.append("found-" + sp)
		var l := Post.due(s)
		same(l.size(), 1, how + ": one letter")
		same(l[0].text, (Data.AFTER_LEFT if how == "left" else Data.AFTER_STAYED).text, how + ": the right one")
		Post.read(s, l[0])
		check(not _ids(s).has("after"), how + ": once")
		check(not _ids(s).has("last"), how + ": nobody asks twice whether to go")


func test_a_letter_for_everything_given_back() -> void:
	var s := Shop.new_save(1)
	for k in 40:
		s.taught.append("note-%d" % k)
	for sp in Data.FOUND_NOTES:
		s.found.append(sp)
	var got := _ids(s)
	for sp in Data.FOUND_NOTES:
		check(got.has("found-" + sp), "about the %s" % sp)
	same(got.slice(0, Data.FOUND_NOTES.size()), Array(s.found).map(func(sp: String) -> String: return "found-" + sp), "in the order they came back")
