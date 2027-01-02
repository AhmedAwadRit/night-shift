extends SceneTree
## A game kept by an earlier demo, opened by this one and played on for two nights.
##
##   python tools/native/gd.py headless res://tests/old/run.gd
##
## The files beside this one were written by the code of those demos after five nights and more, demos 6 and 9 by their own rules.

var wrong := 0


func ok(yes: bool, what: String) -> void:
	if not yes:
		wrong += 1
		print("WRONG  ", what)


func _init() -> void:
	SaveIo.dir = "user://tests/old"
	DirAccess.make_dir_recursive_absolute(SaveIo.dir)
	for dir: String in ["demo-2", "demo-6", "demo-9"]:
		SaveIo.erase(1)
		var text := FileAccess.get_file_as_string("res://tests/old/%s.json" % dir)
		FileAccess.open(SaveIo.dir + "/slot_1.json", FileAccess.WRITE).store_string(text)
		var raw: Variant = JSON.parse_string(text)
		var s := SaveIo.read(1)
		ok(s != null, "%s opens: %s" % [dir, SaveIo.problem])
		if not s:
			continue
		var was: Dictionary = raw.save
		ok(s.night == int(was.night) and absf(s.money - was.money) < 0.01 and s.fixtures.size() == was.fixtures.size(), "the night, the money and the fittings")
		for k: String in ["met", "found", "learned", "taught"]:
			ok(Array(s.get(k)) == was[k], "the same %s" % k)
		for k: String in was.up:
			ok(s.up.get(k) == int(was.up[k]), "upgrade %s" % k)
		var from := s.night
		for i in 2:
			Bot.day_shift(s)
			var before := s.to_data()
			var n: Night
			# A night can be lost now, and then it begins again.
			for go in 4:
				n = Night.new(s, s.night * 91 + 3, false, Rules.new())
				var b := Bot.new(n, Bot.DECENT, Rng.new(3 + go))
				for j in 30 * 1800:
					if n.phase == "over" or n.phase == "doom":
						break
					n.update(1.0 / 30.0, b.step(1.0 / 30.0))
				if n.phase != "doom":
					break
				print("%s: night %d lost" % [dir, s.night])
				s = Daytime.rewind(s, before)
			ok(n.phase == "over", "night %d comes to an end" % s.night)
			n.finish()
			ok(n.tally.served * 10 >= n.tally.total * 7, "most are served: %d of %d" % [n.tally.served, n.tally.total])
		ok(s.night == from + 2, "two nights further: %d, then %d" % [from, s.night])
		ok(SaveIo.write(1, s), "and kept again: %s" % SaveIo.problem)
		var then := SaveIo.read(1)
		var one := s.to_data()
		var two := then.to_data() if then else {}
		for k: String in one:
			ok(two.get(k) == JSON.parse_string(JSON.stringify(one[k])) or JSON.stringify(two.get(k)) == JSON.stringify(one[k]), "%s is the same when opened once more: %s, %s" % [k, str(one[k]).left(300), str(two.get(k)).left(300)])
		print("%s: night %d with %.2f, two nights later %.2f, %d products behind the curtain" % [dir, from, was.money, s.money, s.stock.size()])
	print("%d wrong" % wrong)
	quit(1 if wrong else 0)
