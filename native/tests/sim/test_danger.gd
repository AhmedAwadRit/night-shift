extends "res://tests/sim/kit.gd"
## What a mistake costs: three lamps, whoever puts the last one out, the candles after a lost night, the Lodger, the
## inspector, Odete's card, what breaks down, and what people put on the counter.

func near(got: float, want: float, what: String) -> bool:
	return check(absf(got - want) <= 0.001, "%s: %.2f and not %.2f" % [what, got, want])


## A night under way, with nobody in the shop and no bus for an hour.
func _night(at := 5, mine := func(_s: Save) -> void: pass, seed_ := 77) -> Night:
	var s := Shop.new_save(5)
	s.night = at
	s.taught.assign(["mop", "basics"])
	s.money = 100.0
	Stockroom.open_up(s)
	mine.call(s)
	var n := Night.new(s, seed_, false, Rules.new())
	n.plan.resize(1)
	n.plan[0].pax = []
	n.visits.clear()
	n.clock_in()
	n.bus.wait = 3600.0
	n.events.clear()
	return n


func _guest(n: Night, species := "person", need := "hungry", i := 0) -> Guest:
	var g := Guest.new()
	g.id = 900 + i
	g.species = species
	g.need = need
	g.line = "I am hungry."
	g.bus = -1
	g.patience = 900.0
	g.state = "waiting"
	g.x = Shop.SPOT_X
	g.z = Shop.spot_z(i, n.dm)
	g.says = Guest.Says.new(g.line, "ask")
	n.guests.append(g)
	return g


func _heard(n: Night, what: String) -> Array:
	return n.events.filter(func(e: Dictionary) -> bool: return e.e == what)


func test_each_mistake_has_its_price() -> void:
	for why: String in Danger.COSTS:
		var n := _night()
		n.danger.slip(why)
		near(n.danger.lamps, Danger.ALL - Danger.COSTS[why], why)
		var e: Dictionary = _heard(n, "lamp")[0]
		same([e.lamps, e.was, e.why], [n.danger.lamps, Danger.ALL, why], why + " is told")
	var n := _night()
	n.danger.slip("harm")
	check(n.danger.lamps < Danger.ALL - Danger.COSTS.wrong, "hurting somebody is worse than the wrong thing")


func test_the_wrong_thing_dims_and_a_harmful_one_puts_out() -> void:
	var n := _night()
	var g := _guest(n, "frost", "hungry")
	# They have had their free guess.
	n.save.taught.append("guess-frost")
	hand(n, g, "newspaper")
	near(n.danger.lamps, 2.5, "the wrong thing")
	hand(n, g, "coffee")
	near(n.danger.lamps, 1.5, "a hot drink for frost")


func test_a_run_lights_half_a_lamp() -> void:
	var n := _night()
	n.danger.slip("harm")
	for i in Danger.RUN - 1:
		n.streak = i + 1
		n.danger.right()
	near(n.danger.lamps, 2.0, "not yet")
	n.streak = Danger.RUN
	n.danger.right()
	near(n.danger.lamps, 2.5, "half a lamp")
	n.streak = Danger.RUN * 2
	n.danger.right()
	n.streak = Danger.RUN * 3
	n.danger.right()
	near(n.danger.lamps, Danger.ALL, "and never more than three")


func test_whoever_puts_out_the_last_one() -> void:
	for sp: String in Data.SPECIES:
		var n := _night()
		var g := _guest(n, sp)
		for i in 3:
			n.danger.slip("harm", g)
		same(n.phase, "doom", sp)
		var e: Dictionary = _heard(n, "doom")[0]
		same(e.by, "person" if Data.SPECIES[sp].human else sp, "who comes for the clerk")
		check(Data.DOOM.has(e.by), "%s: and Odete has something to say about it" % e.by)
		n.danger.slip("harm", g)
		n.update(STEP, NightInput.new())
		same(_heard(n, "doom").size(), 1, "once is enough")


func test_nobody_is_taken_on_their_first_night() -> void:
	var n := _night(1)
	for i in 9:
		n.danger.slip("harm")
	same([n.phase == "doom", n.danger.lamps], [false, Danger.FIRST], "the last one stays on its last legs")


func test_a_lost_night_leaves_a_candle() -> void:
	var before := Shop.new_save(5)
	before.night = 6
	before.money = 40.0
	var was := before.to_data().duplicate(true)
	check(not was.has("again"), "a save without a lost night says nothing about it")
	var s := before
	for i in 5:
		s.money = 999.0
		s.learned.append("moth.hungry%d" % i)
		s = Daytime.rewind(s, was)
		same([s.night, s.money, s.again], [6, 40.0, i + 1], "the same evening again")
		same(s.learned.size(), i + 1, "but what was learned stays")
		same(Save.from_data(JSON.parse_string(JSON.stringify(s.to_data()))).again, i + 1, "and it is in the save")
		same(Night.new(s, 3, false, Rules.new()).danger.candles, mini(i + 1, Danger.CANDLES), "candles")
	var n := _night(6, func(q: Save) -> void: q.again = 2)
	n.danger.slip("missed")
	same([n.danger.lamps, n.danger.candles], [Danger.ALL, 1], "it goes out instead of a lamp, whatever it was")
	same([_heard(n, "candle").size(), _heard(n, "lamp").size()], [1, 0], "and that is told")
	n.danger.slip("wrong")
	n.danger.slip("wrong")
	near(n.danger.lamps, 2.5, "after that it is the lamps")
	n.phase = "over"
	n.finish()
	same(n.save.again, 0, "a night that was finished is forgotten")


func test_the_jar_on_the_shelf() -> void:
	var n := _night()
	var g := _guest(n, "beetroot")
	n._harm(g, "pickles", false)
	same(n.danger.lamps, Danger.ALL, "nobody can know that the first time")
	n._harm(g, "pickles", false)
	n._harm(g, "pickles", false)
	near(n.danger.lamps, 2.5, "after that it costs, once a night")


func test_the_lodger_comes_closer_and_can_be_mopped_away() -> void:
	var n := _night()
	n.lodger.t = 0.0
	n.update(STEP, NightInput.new())
	same(n.lodger.state, "here", "it has come")
	check(JsMath.hypot(n.lodger.x - 2.0, n.lodger.z - 3.0) > 2.5, "nowhere near the counter")
	var far := JsMath.hypot(n.lodger.x - n.clerk.x, n.lodger.z - n.clerk.z)
	n.lodger.t = 0.0
	n.update(STEP, NightInput.new())
	check(JsMath.hypot(n.lodger.x - n.clerk.x, n.lodger.z - n.clerk.z) < far, "and now it is closer")
	for i in 40:
		n.grime.mop(n.lodger.x, n.lodger.z, 1.2, 0.1)
	n.update(STEP, NightInput.new())
	same([n.lodger.state, n.danger.lamps], ["away", Danger.ALL], "mopped away, and nothing lost")
	n = _night()
	n.lodger.t = 0.0
	for i in 400:
		if n.lodger.state == "under":
			break
		n.lodger.t = 0.0
		n.update(STEP, NightInput.new())
	same(n.lodger.state, "under", "left alone it ends up under your feet")
	until(n, func() -> bool: return n.phase == "doom", 20.0)
	same(n.danger.slips.size(), 0, "and it does not care how many lamps there are")


func test_the_inspector_looks_at_every_corner() -> void:
	same(range(1, 14).filter(func(i: int) -> bool: return Inspector.due(i)), [4, 7, 10, 13], "every third night")
	for dirty: bool in [false, true]:
		var n := _night(4)
		var g := _guest(n)
		g.duty = "inspector"
		for z in n.dm.d:
			for x in n.dm.w:
				if dirty:
					n.grime.splash(x + 0.5, z + 0.5, 1.2, 0.95, 0.0, n.rng)
				else:
					n.grime.fade(x + 0.5, z + 0.5, 1.5, 1.0)
		var had := n.save.money
		n.inspector.begin(g)
		var log_ := until(n, func() -> bool: return n.phase == "doom" or g.state != "inspecting", 90.0)
		var all := names(log_)
		if dirty:
			check(n.danger.lamps < Danger.ALL and all.has("inspect"), "dirty corners cost light")
			near(n.save.money, had, "and bring nothing")
		else:
			same([all.count("inspect"), n.danger.lamps], [Inspector.CORNERS, Danger.ALL], "a clean shop has nothing to fear")
			near(n.save.money, had + Inspector.PAYS, "and is paid for it")


func test_the_card_by_the_clock() -> void:
	same(House.pick(1, 3).size(), 0, "nothing on the first night")
	for night in range(2, 20):
		for seed_ in 20:
			var all := House.pick(night, seed_)
			check(all.size() >= 1 and all.size() <= 3, "one to three of them on night %d: %s" % [night, all])
			same(all.filter(func(id: String) -> bool: return id.begins_with("phone")).size() <= 1, true, "answer it or don't, not both")
			for id: String in Data.HOUSE:
				if int(Data.HOUSE[id].night) == night:
					check(all.has(id), "the new one of night %d is on it" % night)
				elif int(Data.HOUSE[id].night) > night:
					check(not all.has(id), "%s is not known on night %d" % [id, night])
				check(Data.HOUSE[id].card.length() < 90, "%s is short enough to read" % id)


func test_things_break_down_and_are_mended() -> void:
	same(_night(2).faults._due.size(), 0, "nothing in the first two nights")
	for night in range(3, 14):
		var n := _night(night)
		same(n.faults._due.size(), 1 if night < 9 else 2, "night %d" % night)
		check(n.faults.drain.size() == 2, "there is a drain")
	for kind: String in Faults.KINDS:
		var n := _night(5)
		n.faults._break(kind)
		same(n.faults.now.get("kind", ""), kind, kind)
		for i in 60:
			n.update(STEP, NightInput.new())
		if kind == "fuse":
			check(n.power < 0.5, "it is dark")
		n.faults.mended()
		same([n.faults.now.is_empty(), n.tally.mended], [true, 1], kind + " is mended")
		for i in 90:
			n.update(STEP, NightInput.new())
		check(n.power > 0.9, "and the light is on")


func test_what_lies_on_the_counter_can_be_changed() -> void:
	var luck := RandomNumberGenerator.new()
	luck.seed = 4
	for night: int in [1, 3, 9]:
		for price: float in [1.5, 2.0, 3.5, 4.0, 6.0, 7.5, 12.5, 18.0]:
			for i in 30:
				var b := Bill.of(price, luck, night)
				var sum := 0.0
				for p: float in b.pieces:
					sum += p
					check(Bill.PIECES.has(p), "%s is money" % p)
				near(sum, b.given, "what lies there is what they gave")
				near(b.due, b.given - price, "what they are owed")
				check(b.due >= -0.001, "nobody gives too little")
				near(fposmod(b.due, 0.5), 0.0, "and it can be paid in coins")


func test_a_missed_bus() -> void:
	var n := _night(6)
	n.save.money = 50.0
	for i in 3:
		var g := _guest(n, "person", "hungry", i)
		g.bus = 0
		n._strand(g)
		check(g.says and g.says.tone == "upset", "they say what they think of it")
	near(n.danger.lamps, 2.0, "one lamp for the bus, however many were on it")
	near(n.save.money, 50.0 - 3 * Night.TAXI, "and a fare for each")
	n.save.money = 1.0
	n._strand(_guest(n, "person", "hungry", 2))
	near(n.save.money, 0.0, "nobody pays what they haven't got")


func test_never_ten_things_at_once() -> void:
	var s := Shop.new_save(3)
	var all: Array[String] = []
	for night in range(2, 16):
		s.night = night
		var new_ := Unlocks.of(s)
		check(new_.size() <= 4, "night %d brings %d things" % [night, new_.size()])
		for u in new_:
			check(not all.has(u.kind + u.id + str(u.get("level", u.get("part", "")))), "%s comes once" % u.id)
			all.append(u.kind + u.id + str(u.get("level", u.get("part", ""))))
			check(u.name and u.blurb and u.sort, "%s: a name, a word about it and what it is for" % u.id)
	check(all.size() >= 20, "and there is always something to look forward to: %d" % all.size())


## The telephone says where it is with every ring, and whoever goes there to answer it gets it, not the computer that
## hangs right behind them. Where it is to be left alone, the computer stays what it was.
func test_the_phone_can_be_found_and_answered() -> void:
	for id: String in ["phone", "phone_not"]:
		var n := _night(7)
		n.house.tonight.assign([id])
		n.house._at = {id: 0.0}
		n.update(1.0 / 30.0, NightInput.new())
		var rings := _heard(n, "phone")
		if same(rings.size(), 1, "it rings"):
			check(absf(rings[0].x - n.phone()[0]) < 0.01 and absf(rings[0].z - n.phone()[1]) < 0.01, "and says where: %s" % [rings[0]])
		var c := n.clerk
		c.x = 0.55
		c.z = n.dm.counter + 0.4
		# Turned to the wall, and then to the counter.
		for heading: float in [-PI / 2.0, 0.0, PI, PI / 2.0]:
			c.heading = heading
			var t: Variant = n._pick_target()
			if id == "phone":
				check(t != null and t.kind == "phone", "turned to %.1f the button picks it up: %s" % [heading, t])
		c.heading = -PI / 2.0
		if id == "phone_not":
			same((n._pick_target() as Dictionary).kind, "computer", "left to ring, the computer works as ever")
		n.house._hush()
		same((n._pick_target() as Dictionary).kind, "computer", "and once it is quiet")


func _at_the_bus(n: Night, left := 30.0) -> void:
	n.bus.phase = "open"
	n.bus.dwell = 60.0
	n.bus.left = left


## The right thing first time and the right change make the bus wait, and quick work makes it wait longer.
func test_good_service_makes_the_bus_wait() -> void:
	for q: Array in [[4.0, "fast", 8.0], [40.0, "right", 5.0]]:
		var n := _night()
		_at_the_bus(n)
		var g := _guest(n)
		g.since = q[0]
		n.clerk.hands.assign(["sandwich"])
		n.offer(g)
		var got := _heard(n, "earned")
		if same(got.size(), 1, "the driver has seen it"):
			same([got[0].why, got[0].secs], [q[1], q[2]], "after %d seconds" % q[0])
		near(n.bus.left, 30.0 + q[2], "the bus waits longer")
		if g.state == "paying":
			n.settle(g, g.bill.due)
			near(n.bus.left, 32.0 + q[2], "and for the right change")
	var w := _night()
	_at_the_bus(w)
	var h := _guest(w)
	w.clerk.hands.assign(["socks"])
	w.offer(h)
	w.clerk.hands.assign(["sandwich"])
	w.offer(h)
	same(_heard(w, "earned").size(), 0, "nothing for the second try")
	# Never more than they would have waited from the beginning, and nothing without a bus.
	var full := _night()
	_at_the_bus(full, 58.0)
	full.clerk.hands.assign(["sandwich"])
	full.offer(_guest(full))
	near(full.bus.left, 60.0, "never longer than a whole stop")
	var away := _night()
	away.clerk.hands.assign(["sandwich"])
	away.offer(_guest(away))
	same(_heard(away, "earned").size(), 0, "no bus, nobody to wait")


func test_the_first_nights_are_calmer() -> void:
	for night in [1, 4, 5, 9]:
		var s := Shop.new_save(5)
		s.night = night
		var plain := Rules.new()
		plain.earned = false
		var a := Night.new(s, 7, false, plain)
		var b := Night.new(s, 7, false, Rules.new())
		for i in a.plan.size():
			near(b.plan[i].dwell, JsMath.round(a.plan[i].dwell * 1.2) if night <= 4 else a.plan[i].dwell, "night %d, bus %d" % [night, i])


## Guessing is allowed once with each of them. What hurts always costs a lamp.
func test_the_first_wrong_guess_is_free() -> void:
	var n := _night()
	for q: Array in [["person", 3.0, true], ["person", 2.5, false], ["moth", 2.5, true], ["moth", 2.0, false]]:
		var g := _guest(n, q[0])
		n.clerk.hands.assign(["newspaper"])
		n.events.clear()
		n.offer(g)
		near(n.danger.lamps, q[1], "a wrong guess with a %s" % q[0])
		same(_heard(n, "refuse")[0].get("free", false), q[2], "and it says whether it was free")
		n.guests.clear()
	var hurt := _night()
	hurt.clerk.hands.assign(["bulb"])
	hurt.offer(_guest(hurt, "moth"))
	near(hurt.danger.lamps, 2.0, "what hurts them is never free")
	check(not hurt.save.taught.has("guess-moth"), "and uses nothing up")


## Odete has something to say about every wish of everybody, and never names what it is.
func test_there_is_a_clue_for_everything() -> void:
	for sp: String in Data.SPECIES:
		for need: String in Data.SPECIES[sp].wants:
			var w: Data.Want = Data.SPECIES[sp].wants[need]
			check(w.clue.length() > 8 and w.clue.length() < 60, "%s, %s: %s" % [sp, need, w.clue])
			check(not w.clue.to_lower().contains(Data.PRODUCTS[w.item].name.to_lower()), "%s, %s: the clue names it" % [sp, need])


func test_customers_mind_a_dirty_floor() -> void:
	# Mud everywhere, and then only where nobody in front of the counter can see it.
	for front in [true, false]:
		var said := 0
		var went := 0
		for seed_ in 6:
			var n := _night(5, func(_s: Save) -> void: pass, 100 + seed_)
			var rng := Rng.new(seed_)
			for wipe in [true, false]:
				for x in n.dm.w:
					for z in n.dm.d:
						if wipe:
							n.grime.splash(x + 0.5, z + 0.5, 0.9, -4.0, 0.0, rng)
						elif n.mess.hidden(x, z) != front:
							n.grime.splash(x + 0.5, z + 0.5, 0.5, 4.0, 0.0, rng)
			n.mess.step(5.0)
			n.tally.total = 40
			for i in 8:
				var g := _guest(n, "person", "hungry", i % 3)
				g.id = 900 + i
				g.says = null
				g.state = "entering"
				n.mess.step(10.0)
				if n.mess.sees(g):
					went += 1
					same(g.state, "leaving", "whoever turns round is on their way out")
			said += _heard(n, "remark").size()
			same(n.danger.lamps, 3.0, "and it costs no light")
		if front:
			check(said > 5 and went > 3, "they say so (%d) and some go (%d)" % [said, went])
		else:
			same([said, went], [0, 0], "nobody sees what is behind the counter")
	var first := _night(1)
	check(first.mess == null, "not on the first night")


func test_hot_or_cold() -> void:
	var n := _night(2)
	var g := _guest(n)
	g.seed = 5
	n.save.taught.erase("hot-asked")
	Warmth.plan(n, g)
	same(g.warm, "hot", "the first one wants it hot")
	check(g.line.length() > "I am hungry.".length(), "and says so: " + g.line)
	n.clerk.hands.assign(["sandwich"])
	same(Warmth.holds(n), "sandwich", "it can go into the microwave")
	for q: Array in [[0.0, "nearly"], [20.0, "nearly"], [41.0, "right"], [90.0, "wrong"]]:
		var m := {"id": "sandwich", "how": {}}
		if q[0]:
			m.warm = q[0]
		same(Warmth.judge(g, "sandwich", m, {"grade": "", "faults": []}).grade, q[1], "%d seconds" % q[0])
	n.warmed("sandwich", 40.0)
	same(Warmth.holds(n), "", "and once is enough")
	n.offer(g)
	check(g.warmed and g.state in ["paying", "thanking"], "they take it")
	var price: float = g.bill.sale.price if g.bill else n.tally.sales
	near(price, Data.PRODUCTS.sandwich.price + Warmth.EXTRA, "for a little more")
	# One hot and one not: whoever wants it cold gets that one.
	var c := _guest(n, "person", "hungry", 1)
	c.warm = "cold"
	n.clerk.hands.assign(["sandwich", "sandwich"])
	n.clerk.made.clear()
	n.warmed("sandwich", 40.0)
	n.offer(c)
	same([c.warmed, Warmth.hot(n.clerk.made, "sandwich"), n.clerk.hands.size()], [false, 1, 1], "the cold one goes, the hot one stays")
	var shelf: SlotRef = n.slots.filter(func(r: SlotRef) -> bool: return r.state.product == "sandwich")[0]
	check(n.put_back({"kind": "slot", "ref": shelf}), "what nobody wants goes back where it was")
	same(n.clerk.made.size(), 0, "and is no longer hot")
	same(Warmth.stands(_night(1)), false, "no microwave on the first night")

