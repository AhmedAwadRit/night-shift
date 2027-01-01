extends "res://tests/sim/kit.gd"
## tests/shop.test.ts in the browser version, but for saving, which is in test_saves.gd.

# ------------------------------------------------------------- arranging the shop


func test_opens_with_a_layout_that_follows_its_own_rules() -> void:
	var s := Shop.new_save()
	for f in s.fixtures:
		same(Shop.place_problem(s, f.kind, f.x, f.z, f.rot, f.uid), "", f.kind)


func test_says_why_something_cannot_go_there() -> void:
	var s := Shop.new_save()
	same(Shop.place_problem(s, "stand", -1, 3, 0), "outside", "west of the wall")
	same(Shop.place_problem(s, "rack", 8, 5, 0), "outside", "half out of the shop")
	same(Shop.place_problem(s, "stand", 5, 2, 0), "taken", "on a rack")
	same(Shop.place_problem(s, "stand", floori(Shop.DOOR.x), 0, 0), "door", "in the doorway")
	same(Shop.place_problem(s, "stand", 2, floori(Shop.spot_z(0, Shop.dims(s))), 0), "counter", "at the counter")
	same(Shop.place_problem(s, "stand", 7, 5, 0), "", "on open floor")


func test_never_lets_a_shelf_be_walled_in_or_the_counter_cut_off() -> void:
	for seed_ in range(1, 13):
		var r := Rng.new(seed_)
		var s := Shop.new_save(seed_)
		s.money = 1e6
		if seed_ % 3 == 0:
			s.up["room"] = 2
		var dm := Shop.dims(s)
		var kinds := Data.FIXTURES.keys()
		for i in 260:
			var kind: String = r.pick(kinds)
			var x := r.int(dm.w)
			var z := r.int(dm.d)
			Daytime.place(s, kind, x, z, r.int(4))
		over(s.fixtures.size(), 8, "seed %d: things that fitted" % seed_)

		var seen := Shop.flood(Shop.build_grid(s), 4, 0)
		var walk := func(x: int, z: int) -> bool: return x >= 0 and z >= 0 and x < dm.w and z < dm.d and seen[z * dm.w + x] == 1
		for i in dm.spots:
			check(walk.call(2, floori(Shop.spot_z(i, dm))), "seed %d: place %d at the counter is cut off" % [seed_, i])
		check(walk.call(0, 2), "seed %d: no way behind the counter" % seed_)
		var used: Dictionary[Vector2i, bool] = {}
		for f in s.fixtures:
			for t in Shop.slot_tiles(f):
				check(walk.call(t.x - 1, t.y) or walk.call(t.x + 1, t.y) or walk.call(t.x, t.y - 1) or walk.call(t.x, t.y + 1), "seed %d: %s at %s is walled in" % [seed_, f.kind, t])
			# And nothing overlaps, except that shelves stand on carpets.
			if Data.FIXTURES[f.kind].flat:
				continue
			var fp := Shop.footprint(f.kind, f.rot)
			for z in fp.d:
				for x in fp.w:
					var t := Vector2i(f.x + x, f.z + z)
					check(not used.has(t), "seed %d: two things on %s" % [seed_, t])
					used[t] = true


func test_moves_things_only_where_they_fit() -> void:
	var s := Shop.new_save()
	same(Daytime.move_fixture(s, 5, 5, 2, 0), false, "onto another rack")
	same(Daytime.move_fixture(s, 5, 5, 6, 0), true, "onto open floor")
	same([s.fixtures[4].x, s.fixtures[4].z], [5, 6], "where it went")


func test_makes_room_when_the_walls_move() -> void:
	for first: Array in [["flap", "room", "room"], ["room", "flap", "room"]]:
		var s := Shop.new_save()
		s.night = 30
		s.money = 1e6
		for i in 6:
			Daytime.buy_fixture(s, "stand")
		for id: String in first:
			check(Daytime.buy_upgrade(s, id), "could not buy %s" % id)
		for f in s.fixtures:
			same(Shop.place_problem(s, f.kind, f.x, f.z, f.rot, f.uid), "", "%s after %s" % [f.kind, first])


# ------------------------------------------------------------- money


func test_takes_fittings_back_for_what_they_cost() -> void:
	var s := Shop.new_save()
	s.money = 100.0
	var f := Daytime.buy_fixture(s, "stand")
	same(s.money, 100.0 - Data.FIXTURES.stand.price, "after buying")
	for r in Shop.all_slots(s):
		if r.uid == f.uid:
			Shop.assign(s, r, "crisps")
	Shop.deliver(s)
	Daytime.sell_fixture(s, f.uid)
	# The other shelves were topped up by the same delivery, so only the stand and its crisps come back.
	same(s.money, 100.0 - Shop.delivery_cost(Shop.new_save()), "after selling")


func test_will_not_sell_you_what_you_cannot_pay_for() -> void:
	var s := Shop.new_save()
	s.money = 3.0
	same(Daytime.buy_fixture(s, "freezer"), null, "a freezer")
	same(Daytime.buy_upgrade(s, "mop"), false, "a mop")
	same(Daytime.put_out(s, "ice"), {}, "ice")
	same(s.money, 3.0, "money")


func test_spreads_a_thin_delivery_across_every_shelf() -> void:
	var s := Shop.new_save()
	for r in Shop.all_slots(s):
		r.state.qty = 0
	s.money = 7.0
	Shop.deliver(s)
	at_least(s.money, 0.0, "money")
	for r in Shop.all_slots(s):
		over(r.state.qty, 0, "%s on the %s" % [r.state.product, r.kind])


func test_leaves_a_float_when_the_till_is_empty() -> void:
	var s := Shop.new_save()
	s.money = 4.0
	same(Daytime.top_up(s), true, "topped up")
	same(s.money, Daytime.FLOAT, "money")
	same(Daytime.top_up(s), false, "twice")


func test_sells_everything_for_more_than_it_costs_and_has_somewhere_to_keep_it() -> void:
	for id in Data.PRODUCT_IDS:
		var p := Data.PRODUCTS[id]
		over(p.price, p.cost, id)
		check(Data.FIXTURES.values().any(func(f: Data.FixtureDef) -> bool: return f.keep.has(p.keep)), "nowhere to keep " + id)


func test_lets_every_improvement_be_bought_in_order_once() -> void:
	for id in Data.UPGRADE_IDS:
		var s := Shop.new_save()
		s.night = 99
		s.money = 1e6
		for step in Data.UPGRADES[id].steps:
			var had := s.money
			check(Daytime.buy_upgrade(s, id), "could not buy " + step.name)
			same(had - s.money, step.price, step.name)
		same(Daytime.buy_upgrade(s, id), false, id + " again")
