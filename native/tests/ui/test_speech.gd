extends "res://tests/ui/kit.gd"
# What people say must never cover who says it, anybody's reflection by much, or what somebody else says.


func _hud(plate: String, says := {}, size := Vector2(640, 360)) -> Array:
	var n := Night.new(UiShopStandIn.shop_on(9), 11)
	UiShopStandIn.people(n, plate, says)
	n.bus.phase = "open"
	n.bus.dwell = 60.0
	n.bus.left = 41.0
	var h := UiNightHud.new()
	place(size).add_child(h)
	h.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var eye := UiShopStandIn.eye(plate, size)
	h.open({"night": n, "project": eye.see, "settings": {}})
	return [h, n, eye]


static func _slips(h: UiNightHud) -> Array[Control]:
	var out: Array[Control] = []
	for c in h.speech.get_children():
		if c is UiSlip and c.visible:
			out.append(c)
	return out


func _look(h: UiNightHud, n: Night, where: String) -> void:
	var all := _slips(h)
	var room := Rect2(Vector2.ZERO, h.size)
	for i in all.size():
		var a := Rect2(all[i].position, all[i].size)
		check(room.encloses(a), "%s: a slip is off the screen at %s" % [where, a])
		for j in range(i + 1, all.size()):
			var both := a.intersection(Rect2(all[j].position, all[j].size)).get_area()
			check(both < 1.0, "%s: two slips cover each other by %d" % [where, both])
		for g in n.guests:
			if g.state == "riding" or g.state == "gone":
				continue
			var head := h._body(g.x, g.z, 1.72)
			head.size.y *= 0.4
			var over_ := a.intersection(head).get_area() / maxf(1.0, head.get_area())
			check(over_ < 0.2, "%s: a slip covers %d %% of somebody's head" % [where, roundi(over_ * 100.0)])
		check(a.intersection(Rect2(h.till.position, h.till.size)).get_area() < 1.0, "%s: a slip covers the till" % where)
		check(a.intersection(Rect2(h.board.position, h.board.size)).get_area() < 1.0, "%s: a slip covers the board" % where)


func test_in_the_four_pictures_of_the_shop() -> void:
	for plate: String in ["busy", "moth", "first"]:
		for big in 3:
			Ui.text_size = big
			var q := _hud(plate)
			await frames(4)
			_look(q[0], q[1], "%s, lettering %d" % [plate, big])
			sweep()


func test_with_everybody_talking_at_random_places() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var lines := ["I could eat.", "Something that doesn’t mind getting wet. I do go through things.", "Bit cold tonight.", "What would I do with bread? Is it wool? It has to be wool.", "I’m parched."]
	for round_ in 60:
		var q := _hud("busy")
		var n: Night = q[1]
		var i := 0
		for g in n.guests:
			if g.state != "waiting":
				g.x = rng.randf_range(2.5, 8.0)
				g.z = rng.randf_range(0.8, 7.0)
			if i < 5:
				g.says = Guest.Says.new(lines[(i + round_) % lines.size()], ["ask", "hint", "thanks", "upset", "note"][i])
			i += 1
		await frames(2)
		_look(q[0], n, "round %d" % round_)
		sweep()


## The price goes up from the counter at the very moment somebody says thank you beside it.
func test_a_price_and_a_thank_you() -> void:
	var lines: Array[String] = []
	for sp in Data.SPECIES_IDS:
		for w: String in Data.SPECIES[sp].wants:
			lines.append(Data.SPECIES[sp].wants[w].thanks)
	lines.sort_custom(func(a: String, b: String) -> bool: return a.length() < b.length())
	lines.assign([lines[0], lines[lines.size() / 2], lines[-1]])
	for plate: String in ["busy", "moth", "first"]:
		for big in 3:
			for line: String in lines:
				Ui.text_size = big
				var q := _hud(plate)
				var h: UiNightHud = q[0]
				var n: Night = q[1]
				await frames(3)
				var where := "%s, lettering %d, %s" % [plate, big, line.left(8)]
				for g in n.guests:
					if g.state == "waiting" and g.spot >= 0:
						g.says = Guest.Says.new(line, "thanks")
						h.hear({"e": "serve", "g": g, "id": "socks", "price": 4.5, "tip": 1.2, "perfect": false, "streak": 1})
						break
				check(h.pays.rects().size() == 1, "%s: a price goes up" % where)
				# As long as a ticket takes to slide out of the way.
				var until_ := Time.get_ticks_msec() + 350
				while Time.get_ticks_msec() < until_:
					await frames(1)
				for r: Rect2 in h.pays.rects():
					for s in _slips(h):
						var both := r.intersection(Rect2(s.position, s.size)).get_area()
						check(both < 1.0, "%s: the price covers %d of \"%s\"" % [where, both, (s as UiSlip).text.left(20)])
				_look(h, n, where)
				sweep()


func test_a_sheet_on_top_puts_the_night_away() -> void:
	var q := _hud("busy")
	var h: UiNightHud = q[0]
	h.hint("Hold {mop} and walk.")
	h.quiet = true
	await frames(3)
	check(not h.board.visible and not h.till.visible and not h.streak.visible and not h.speech.visible and not h.prompt.visible and not h.hands.visible and not h.keys.visible and not h.news.visible, "everything goes")
	h.quiet = false
	await frames(3)
	check(h.board.visible and h.till.visible and h.speech.visible and h.pink.visible, "and comes back")


func test_what_they_take_along_is_shown_and_what_they_came_for_never() -> void:
	var q := _hud("busy")
	var h: UiNightHud = q[0]
	var n: Night = q[1]
	var g: Guest = n.guests.filter(func(x: Guest) -> bool: return x.state == "waiting" and x.says != null and x.says.tone == "ask")[0]
	g.also.assign(["newspaper", "candles"])
	await frames(3)
	var b: UiSlip = h.speech._all[g.id]
	same([b.also, b.main], [["newspaper", "candles"] as Array[String], true], "two pictures, and that there is something else")
	check(not b.also.has(g.want().item), "not what that is")
	var high := b.size.y
	g.also.erase("newspaper")
	await frames(3)
	same(b.also, ["candles"] as Array[String], "one has been handed over")
	g.main = {"id": g.want().item, "how": {}, "fresh": false}
	await frames(3)
	check(not b.main, "so has what they came for")
	g.also.clear()
	await frames(3)
	check(b.also.is_empty() and b.size.y < high, "and nothing is left to show")
