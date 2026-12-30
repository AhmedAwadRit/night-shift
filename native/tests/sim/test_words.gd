extends "res://tests/sim/kit.gd"
## tests/words.test.ts and tests/tunes.ts in the browser version.

# ------------------------------------------------------------- what people say


func test_lines_never_give_anybody_away() -> void:
	var giveaways: Array[String] = []
	for sp in Data.SPECIES_IDS:
		if sp != "person":
			giveaways.append(sp)
	for id in Data.PRODUCT_IDS:
		giveaways.append(Data.PRODUCTS[id].name.to_lower())
	var words := RegEx.create_from_string("\\b(%s)s?\\b" % "|".join(giveaways))
	for need in Data.LINES:
		at_least(Data.LINES[need].size(), 3, "ways to say " + need)
		for l: String in Data.LINES[need]:
			check(not words.search(l.to_lower()), "\"%s\" gives it away" % l)


func test_lines_mean_different_things_from_different_people() -> void:
	for need in Data.LINES:
		var items: Dictionary[String, bool] = {}
		for sp in Data.SPECIES_IDS:
			if Data.SPECIES[sp].wants.has(need):
				items[Data.SPECIES[sp].wants[need].item] = true
		at_least(items.size(), 3, "things meant by " + need)


func test_everything_said_fits_in_a_speech_bubble() -> void:
	var said: Array[String] = []
	for sp in Data.SPECIES_IDS:
		for need in Data.SPECIES[sp].wants:
			said.append(Data.SPECIES[sp].wants[need].hint)
			said.append(Data.SPECIES[sp].wants[need].thanks)
		said.append(Data.SPECIES[sp].harm_line)
		said.append_array(Data.SHRUGS.get(sp, {}).values())
	for need in Data.LINES:
		said.append_array(Data.LINES[need])
	over(said.size(), 100, "things said")
	for l in said:
		check(l.length() <= 75, "too long: \"%s\"" % l)


func test_odete_says_something_about_everything_that_comes_back() -> void:
	for sp in Data.REGULARS:
		if sp != "signal":
			check(Data.FOUND_NOTES.get(sp, "") != "", "nothing about the " + sp)
	# The badge is answered by the note that uses the name on it.
	check(Data.LAST_NOTE.contains("{name}"), "the last note has no name on it")
	for n in range(1, 10):
		check(Data.NOTES.has(n), "no note for night %d" % n)


# ------------------------------------------------------------- the timetable


func test_never_brings_anybody_the_supplier_cannot_help_you_with() -> void:
	for sp in Data.SPECIES_IDS:
		over(Routes.needs_of(sp, Data.SPECIES[sp].night).size(), 0, "needs of the " + sp)
	for night in range(1, 25):
		var can := Shop.wanted_by(night)
		for seed_ in range(1, 7):
			for b in Routes.plan_night(night, Rng.new(seed_), func(_sp: String) -> int: return 0):
				for p in b.pax:
					check(Data.SPECIES[p.species].night <= night, "%s on night %d" % [p.species, night])
					if check(Data.SPECIES[p.species].wants.has(p.need), "%s cannot be %s" % [p.species, p.need]):
						check(can.has(Data.SPECIES[p.species].wants[p.need].item), "%s %s on night %d" % [p.species, p.need, night])


func test_introduces_somebody_new_nearly_every_night_of_the_first_week() -> void:
	for id in Data.ROUTES:
		var night := Data.ROUTES[id].night
		var on: Dictionary[String, bool] = {}
		for b in Routes.plan_night(night, Rng.new(2), func(_sp: String) -> int: return 0):
			for p in b.pax:
				on[p.species] = true
		for sp in Data.SPECIES_IDS:
			if Data.SPECIES[sp].night == night:
				check(on.has(sp), "no %s on night %d" % [sp, night])


# ------------------------------------------------------------- the radio

## Notes that sit comfortably over each kind of chord, counted up from the root.
const EASY := {
	"maj7": [0, 2, 4, 6, 7, 9, 11], "6": [0, 2, 4, 6, 7, 9, 11], "m7": [0, 2, 3, 5, 7, 9, 10], "m9": [0, 2, 3, 5, 7, 9, 10], "m6": [0, 2, 3, 5, 7, 9, 11],
	"9": [0, 2, 4, 6, 7, 9, 10], "13": [0, 2, 4, 6, 7, 9, 10], "7b9": [0, 1, 3, 4, 6, 7, 8, 10], "m7b5": [0, 2, 3, 5, 6, 8, 10], "sus": [0, 2, 5, 7, 9, 10],
}


func test_the_radio_keeps_time_and_stays_in_tune() -> void:
	var music: Dictionary = (load("res://data/music.json") as JSON).data
	var bend := func(s: String) -> int: return 1 if s.substr(1, 1) == "#" else -1 if s.substr(1, 1) == "b" else 0
	for id: String in music.SONGS:
		var song: Dictionary = music.SONGS[id]
		for part: String in ["A", "B"]:
			same(song[part].size(), 8, "%s %s: bars" % [id, part])
			for i: int in song[part].size():
				var bar := "%s %s%d" % [id, part, i + 1]
				var chords: PackedStringArray = song[part][i][0].split(" ")
				var at := 0
				for w: String in song[part][i][1].split(" "):
					if w[0] == "-":
						at += int(w.substr(1))
						continue
					var n := w.get_slice(":", 0)
					var length := int(w.get_slice(":", 1))
					var c := chords[mini(chords.size() - 1, int(at / float(song.bar) * chords.size()))]
					var off: int = bend.call(c)
					var kind := c.substr(2 if off else 1)
					var up: int = bend.call(n)
					var midi := int(music.NAMES[n[0]]) + up + (int(n.substr(2 if up else 1)) + 1) * 12
					if check(EASY.has(kind), "%s: no such chord %s" % [bar, c]) and length >= 2:
						check(EASY[kind].has(posmod(midi - int(music.NAMES[c[0]]) - off, 12)), "%s: %s for %d over %s" % [bar, n, length, c])
					check(midi >= 60 and midi <= 86, "%s: %s is out of range" % [bar, n])
					at += length
				same(at, song.bar, bar + ": eighths")
