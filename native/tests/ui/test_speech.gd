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
