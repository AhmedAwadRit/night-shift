extends SceneTree
# Arranging the shop: rugs, small things, the stockroom and taking a step back.
#   python tools/native/gd.py headless res://tests/shopfit/run.gd

var n := 0
var bad := 0


func check(ok: bool, what: String) -> void:
	n += 1
	if not ok:
		bad += 1
		print("  WRONG: ", what)


func same(a: Variant, b: Variant, what: String) -> void:
	check(a == b or (a is float and is_equal_approx(a, b)), "%s: %s, not %s" % [what, a, b])


func _init() -> void:
	_old_saves()
	_flat()
	_store()
	_hang()
	_back()
	for i in 60:
		_anything(i)
	_night()
	print("shopfit: %d checks, %d wrong" % [n, bad])
	quit(int(bad > 0))


func _rich(seed_ := 1, night := 12) -> Save:
	var s := Shop.new_save(seed_)
	s.money = 5000.0
	s.night = night
	return s


## A save that has none of this is written exactly as the browser version writes it.
func _old_saves() -> void:
	var d := Shop.new_save(3).to_data()
	for k in ["folk", "stored", "hung", "owned", "look"]:
		check(not d.has(k), "%s in a new save" % k)
	var s := Save.from_data(d)
	check(s.hung.is_empty() and s.stored.is_empty() and s.owned.is_empty() and s.look.is_empty(), "something in an old save")
	d.hung = {"poster_0": "nobody_knows", "nowhere": "ferns", "clock": "flip"}
	d.stored = {"rack": 2, "throne": 1, "fridge": 0}
	s = Save.from_data(JSON.parse_string(JSON.stringify(d)))
	same(s.hung.size(), 1, "things hung")
	same(s.stored.size(), 1, "kinds stored")


func _flat() -> void:
	var s := _rich()
	same(Shop.place_problem(s, "mat", 3, 0, 0), "", "a mat at the door")
	same(Shop.place_problem(s, "rug", 2, 3, 0), "reads", "a rug where people are served")
	same(Shop.place_problem(s, "runner", 1, 2, 1), "counter", "a runner under the counter")
	same(Shop.place_problem(s, "rug", 5, 3, 0), "", "a rug under the racks")
	var rug := Daytime.place(s, "rug", 5, 5, 0)
	check(rug != null, "no rug")
	same(Shop.place_problem(s, "runner", 5, 5, 0), "taken", "a runner on a rug")
	same(Shop.place_problem(s, "stand", 6, 6, 0), "", "a stand on a rug")
	same(Shop.build_grid(s).cells[5 * 9 + 5], 0, "walking on a rug")
	check(Daytime.place(s, "stand", 6, 6, 0) != null, "no stand on the rug")
	same(Shop.place_problem(s, "rug", 5, 5, 0, rug.uid), "", "the rug under the stand")
	var at := Daytime.auto_place(s, "mat")
	check(at.x == 3 and at.z == 0, "the mat goes to the door first")


func _store() -> void:
	var s := _rich()
	var was := s.money
	var goods := 0.0
	for f in s.fixtures:
		if f.kind == "rack":
			for q in f.slots:
				goods += q.qty * Data.PRODUCTS[q.product].cost
			check(Daytime.store_fixture(s, f.uid), "a rack into the stockroom")
			break
	goods = 0.0
	for q: String in ["socks", "bulb"]:
		goods += 5 * Data.PRODUCTS[q].cost
	same(s.money, was + goods, "what was on it goes back, the rack doesn't")
	same(s.stored.get("rack", 0), 1, "racks in the stockroom")
	var money := s.money
	check(Daytime.fetch(s, "rack", 0, 0, 0) == null, "a rack where the coffee machine is")
	same(s.money, money, "for nothing")
	same(s.stored.get("rack", 0), 1, "racks in the stockroom still")
	s.money = 0.0
	check(Daytime.fetch(s, "rack", 5, 2, 0) != null, "the rack out again with no money")
	same(s.money, 0.0, "nothing to pay")
	check(not s.stored.has("rack"), "the stockroom is empty")
	check(Daytime.fetch(s, "rack", 5, 6, 0) == null, "a rack that isn't there")


func _hang() -> void:
	var s := _rich(1, 1)
	check(not Daytime.hang(s, "poster_0", "n2"), "the N2 on the first night")
	# Whenever it is that the last of them comes: see unlocks.json.
	s.night = 60
	var was := s.money
	check(Daytime.hang(s, "poster_0", "n2"), "the N2")
	same(s.money, was - Data.DECOR.n2.price, "paid once")
	check(Daytime.hang(s, "poster_1", "n2"), "the N2 elsewhere")
	same(s.money, was - Data.DECOR.n2.price, "and not twice")
	check(not s.hung.has("poster_0"), "it is only in one place")
	check(not Daytime.hang(s, "clock", "n2"), "a poster where the clock goes")
	check(not Daytime.hang(s, "poster_0", "morse"), "the card before it came")
	s.taught.append("mail-card")
	check(Daytime.hang(s, "poster_0", "morse"), "the card")
	same(s.money, was - Data.DECOR.n2.price, "for nothing")
	Daytime.buy_upgrade(s, "backbar")
	check(not Daytime.hang(s, "poster_0", "ferns"), "a poster behind a shelf")
	check(Daytime.hang(s, "poster_1", ""), "down with it")
	var c := Shop.charm(s)
	Daytime.hang(s, "light", "light_warm")
	same(Shop.charm(s), c + 1.0, "charm of the light")


func _back() -> void:
	var s := _rich()
	var m := Daytime.mark(s)
	var was := JSON.stringify(s.to_data())
	Daytime.place(s, "rug", 5, 5, 0)
	Daytime.store_fixture(s, 3)
	Daytime.hang(s, "counter", "radio")
	Daytime.buy_upgrade(s, "backbar")
	s.style.wall = "metro"
	s.look = {"hair": "bun"}
	Daytime.back_to(s, m)
	same(JSON.stringify(s.to_data()), was, "a step back")
	s.folk = {"x": {}}
	s.taught.append("something")
	Daytime.back_to(s, m)
	check(s.taught.has("something") and s.folk.has("x"), "what has been heard since stays heard")


## All sorts of things in any order: never below nothing, never stuck, and it reads back as it was written.
func _anything(seed_: int) -> void:
	var rng := Rng.new(seed_ * 77 + 5)
	var s := _rich(seed_)
	s.money = 900.0
	var kinds := Data.FIXTURES.keys()
	for i in 60:
		var m := Daytime.mark(s)
		var was := JSON.stringify(s.to_data())
		var w := Shop.dims(s)
		match rng.int(7):
			0, 1:
				Daytime.place(s, rng.pick(kinds), rng.int(w.w), rng.int(w.d), rng.int(4))
			2:
				if s.fixtures:
					Daytime.store_fixture(s, rng.pick(s.fixtures).uid)
			3:
				if s.stored:
					Daytime.fetch(s, rng.pick(s.stored.keys()), rng.int(w.w), rng.int(w.d), rng.int(4))
			4:
				Daytime.hang(s, rng.pick(Data.HOOKS.keys()), rng.pick(Data.DECOR.keys()))
			5:
				if s.fixtures:
					Daytime.move_fixture(s, rng.pick(s.fixtures).uid, rng.int(w.w), rng.int(w.d), rng.int(4))
			6:
				Daytime.back_to(s, m)
				same(JSON.stringify(s.to_data()), was, "a step back (%d)" % seed_)
		check(s.money >= -0.001, "money %s" % s.money)
		for f in s.fixtures:
			check(Shop.place_problem(s, f.kind, f.x, f.z, f.rot, f.uid) == "", "%s can't stand where it stands" % f.kind)
	var io := JSON.stringify(s.to_data())
	var back := SaveIo.from_browser(io)
	check(back != null and JSON.stringify(back.to_data()) == io, "it doesn't read back: %s" % SaveIo.problem)


## A night in a shop with everything in it.
func _night() -> void:
	var s := _rich(9, 9)
	s.up["room"] = 2
	Daytime.place(s, "mat", 3, 0, 0)
	Daytime.place(s, "rug", 6, 6, 0)
	Daytime.place(s, "bin", 8, 6, 0)
	Daytime.place(s, "cooler", 8, 8, 0)
	Daytime.place(s, "table", 5, 9, 0)
	for r in Shop.all_slots(s):
		if r.kind == "bin":
			Shop.assign(s, r, "chewing_gum" if Data.PRODUCTS.has("chewing_gum") else Data.IMPULSE[0])
		if r.kind == "cooler":
			Shop.assign(s, r, "water")
	Shop.deliver(s)
	var night := Night.new(s, 4, false, Rules.new())
	var bot := Bot.new(night, Bot.EXPERT, Rng.new(5))
	for i in 30 * 60 * 30:
		night.update(1.0 / 30.0, bot.step(1.0 / 30.0))
		night.events.clear()
		if night.phase == "over":
			break
	same(night.phase, "over", "the night")
	check(night.tally.served > 8, "served %d of %d" % [night.tally.served, night.tally.total])
