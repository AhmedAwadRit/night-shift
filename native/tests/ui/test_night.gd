extends "res://tests/ui/kit.gd"
# The night display: lamps, news, coins in the bubble, the arrow with its words, and the one thing nobody may overlook.


func _hud(more := {}) -> Array:
	var n := Night.new(UiShopStandIn.shop_on(9), 11, false, Rules.new())
	UiShopStandIn.people(n, "busy")
	n.phase = "shift"
	n.bus.phase = "open"
	n.bus.dwell = 60.0
	n.bus.left = 41.0
	var h := UiNightHud.new()
	place(Vector2(640, 360)).add_child(h)
	h.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var eye := UiShopStandIn.eye("busy", Vector2(640, 360))
	h.open({"night": n, "project": eye.see, "settings": more})
	# Whoever drops the eye goes blind.
	return [h, n, eye]


static func _strips(h: UiNightHud) -> Array:
	return h.news.get_children().map(func(s: UiNews.Strip) -> Array: return [s.text, s.mark, s.warn])


func test_three_lamps_in_halves() -> void:
	for t: Array in [[3.0, [2, 2, 2]], [2.5, [2, 2, 1]], [2.0, [2, 2, 0]], [1.5, [2, 1, 0]], [0.5, [1, 0, 0]], [0.0, [0, 0, 0]]]:
		same(range(3).map(func(i: int) -> int: return UiBulbs.state(t[0], i)), t[1], "%.1f left" % t[0])
	for t: Array in [[2.5, 3.0, 2], [2.0, 2.5, 2], [1.5, 2.5, 2], [1.0, 1.5, 1], [0.0, 0.5, 0], [2.0, 1.5, 1], [3.0, 2.5, 2]]:
		same(UiBulbs.changed(t[0], t[1]), t[2], "from %.1f to %.1f" % [t[1], t[0]])


func test_the_lamps_are_only_there_where_there_are_any() -> void:
	var q := _hud()
	var h: UiNightHud = q[0]
	await frames(2)
	check(h.bulbs.visible, "they hang beside the board")
	check(not Rect2(h.bulbs.position, h.bulbs.size).intersects(Rect2(h.board.position, h.board.size)), "and not over it")
	q[1].danger = null
	await frames(2)
	check(not h.bulbs.visible, "no danger, no lamps")


func test_one_mistake_is_one_line() -> void:
	var q := _hud()
	var h: UiNightHud = q[0]
	h.hear({"e": "rule", "id": "phone"})
	h.hear({"e": "lamp", "lamps": 2.5, "was": 3.0, "g": null, "why": "rule"})
	same(_strips(h), [[Data.HOUSE.phone.broke, "small_lamp_dim", true]], "what was broken, and the lamp on the same strip")
	h.news.forget()
	h.hear({"e": "lamp", "lamps": 1.5, "was": 2.5, "g": null, "why": "harm"})
	same(_strips(h), [[Data.NOTICES.lamp.harm, "small_lamp_out", true]], "by itself it says why")
	h.news.forget()
	h.hear({"e": "lamp", "lamps": 2.0, "was": 1.5, "g": null, "why": "streak"})
	same(_strips(h), [[Data.NOTICES.lamp.streak, "small_lamp_full", false]], "and one that comes back is good news")


func test_a_missed_bus_says_what_it_cost() -> void:
	var q := _hud()
	var h: UiNightHud = q[0]
	h.hear({"e": "strand", "g": q[1].guests[0], "fee": 4.0})
	h.hear({"e": "lamp", "lamps": 2.0, "was": 3.0, "g": null, "why": "missed"})
	same(h.news.get_child_count(), 1, "one line")
	check(h.news.get_child(0).text.contains(Ui.euro(4.0)), "with the money: %s" % h.news.get_child(0).text)
	same(h.news.get_child(0).mark, "small_lamp_out", "and the lamp")
	h.hear({"e": "strand", "g": q[1].guests[1], "fee": 4.0})
	h.hear({"e": "strand", "g": q[1].guests[2], "fee": 4.0})
	same([h.news.get_child_count(), h.pays._all.size()], [1, 1], "the others who missed it are on the same line, and the same ticket")
	check(h.news.get_child(0).text.contains(Ui.euro(12.0)) and h.pays._all[0].text == Ui.euro(-12.0), "with all of the money: %s" % h.news.get_child(0).text)
	h.news.forget()
	h.hear({"e": "strand", "g": q[1].guests[0]})
	same(h.news.get_child(0).text, Data.NOTICES.strand, "by the old rules they only stay")


func test_everything_new_that_happens_has_its_words() -> void:
	var q := _hud()
	var h: UiNightHud = q[0]
	var n: Night = q[1]
	var g: Guest = n.guests[0]
	var s: SlotRef = n.slots[0]
	var said: Array[String] = []
	for e: Dictionary in [
			{"e": "lodger", "what": "comes"}, {"e": "lodger", "what": "blink"}, {"e": "lodger", "what": "gone"}, {"e": "lodger", "what": "missed"},
			{"e": "inspected", "g": g, "bad": 2, "of": 4, "pay": 0.0}, {"e": "inspected", "g": g, "bad": 0, "of": 4, "pay": 6.0},
			{"e": "change", "g": g, "right": false, "short": 1.5, "over": 0.0}, {"e": "change", "g": g, "right": false, "short": 0.0, "over": 2.0},
			{"e": "unpaid", "g": g}, {"e": "kept", "id": "phone"}, {"e": "fault", "kind": "fuse", "on": true}, {"e": "fault", "kind": "fuse", "on": false}]:
		h.news.forget()
		h.hear(e)
		same(h.news.get_child_count(), 1, "%s says something" % e)
		if h.news.get_child_count():
			said.append(h.news.get_child(0).text)
	check(said.all(func(t: String) -> bool: return t != "" and not t.contains("{")), "whole words: %s" % [said])
	h.news.forget()
	for e: Dictionary in [{"e": "change", "g": g, "right": true, "short": 0.0, "over": 0.0}, {"e": "lodger", "what": "under"}, {"e": "lodger", "what": "takes"}]:
		h.hear(e)
		same(h.news.get_child_count(), 0, "%s needs no news" % e)
	h.pays.forget()
	for e: Dictionary in [{"e": "inspect", "x": 4.0, "z": 4.0, "ok": true}, {"e": "spoilt", "id": "cola", "ref": s}, {"e": "half", "g": g, "id": "socks"}, {"e": "wind", "g": g, "turns": 2}, {"e": "glass", "on": true}]:
		var was := h.pays._all.size()
		h.hear(e)
		same(h.pays._all.size(), was + 1, "%s shows where it is" % e)
	await frames(2)


func test_the_arrow_waits_for_its_words() -> void:
	Ui.motion = true
	var q := _hud()
	var h: UiNightHud = q[0]
	var mark := {"at": Vector3(4, 1, 4), "side": false}
	h.teach(mark, false)
	await frames(3)
	check(not h.way.visible, "no words, no arrow")
	h.hint("Fetch the mop.")
	h.teach(mark, false)
	h._process(0.01)
	check(not h.way.visible, "not while they are sliding in")
	await frames(30)
	check(h.way.visible, "there they are, and the arrow")
	h.hint("")
	h._process(0.01)
	check(not h.way.visible, "gone with the first bit of the note")
	h.hint("Something else.")
	h._process(0.01)
	check(not h.way.visible, "and not back before the next one is there")
	h.settings.hints = false
	h.hint("Nobody wants to read this.")
	h.teach(mark, false)
	await frames(30)
	check(not h.way.visible, "none at all with hints off")
	Ui.motion = false


func test_nothing_else_while_it_is_right_below() -> void:
	var q := _hud()
	var h: UiNightHud = q[0]
	var n: Night = q[1]
	n.clerk.target = {"kind": "slot", "ref": n.slots[3]}
	await frames(2)
	check(h.prompt.visible, "something to press")
	n.lodger.state = "under"
	n.lodger.x = n.clerk.x
	n.lodger.z = n.clerk.z
	n.lodger.t = Lodger.REACH
	await frames(2)
	check(h.under.visible and h.under.text == Data.NOTICES.lodger.under, "the sign is up")
	check(Rect2(Vector2.ZERO, h.size).encloses(h.under.rect()), "and all of it on the screen")
	check(not h.prompt.visible and not h.look.visible and h.speech.modulate.a == 0.0, "and nothing else to be read")
	n.lodger.state = "away"
	await frames(2)
	check(not h.under.visible and h.prompt.visible and h.speech.modulate.a == 1.0, "and then all of it is back")


func test_money_on_the_counter() -> void:
	var q := _hud()
	var h: UiNightHud = q[0]
	var n: Night = q[1]
	var g: Guest = n.guests.filter(func(o: Guest) -> bool: return o.state == "waiting")[0]
	g.state = "paying"
	g.says = null
	g.bill = {"price": 3.5, "given": 10.5, "pieces": Bill.pieces(10.5), "due": 7.0}
	await frames(2)
	var b: UiSlip = h.speech._all.get(g.id)
	check(b != null, "it is up")
	same([b.tone, b.pieces, b.text], ["pay", [10.0, 0.5], ""], "a note and a coin")
	g.says = Guest.Says.new("That’s €1 short.", "upset")
	await frames(2)
	same([b.tone, b.pieces.size()], ["upset", 0], "first they say what is wrong with it")
	g.says.t = 5.0
	await frames(2)
	same(b.pieces, [10.0, 0.5], "then the money again")
	n.clerk.target = {"kind": "till", "guest": g}
	same(UiPrompt.describe(n).text, "Take the money", "the first time")
	g.short = 1
	same(UiPrompt.describe(n).text, "Give change", "and after that")


func test_a_word_while_everything_else_is_put_away() -> void:
	var q := _hud()
	var h: UiNightHud = q[0]
	h.visible = false
	h.cry("I would like to speak to the manager.", Vector3(4, 1.8, 4))
	await frames(2)
	same(h.get_children().filter(func(c: Control) -> bool: return c.visible), [h._cry], "only the words")
	h._cries(10.0)
	check(not h.visible, "and then nothing")
	h.visible = true
	await frames(2)
	check(h.board.visible and h._lip.visible and not h._cry.visible, "the next night has everything again")


## Over the shop there is only the grid. What a thing is comes with the inspect key, at the right edge.
func test_inspecting() -> void:
	var q := _hud()
	var h: UiNightHud = q[0]
	var n: Night = q[1]
	var r: SlotRef = n.slots.filter(func(s: SlotRef) -> bool: return s.kind == "rack" and s.state.product)[0]
	n.clerk.hands.clear()
	n.clerk.target = {"kind": "slot", "ref": r}
	await frames(2)
	check(not h.look.visible, "nothing about it unasked")
	same(h.prompt._items.map(func(i: Dictionary) -> String: return i.text), ["Take one", "Check shelf"], "only what the keys do")
	check(h.prompt.position.y > h.size.y - 70.0, "and that at the bottom")
	check(h.inspect(), "asked")
	await frames(2)
	check(h.look.visible and h.look._d.name == Data.PRODUCTS[r.state.product].name, "now it says what it is")
	check(h.look.position.x > h.size.x * 0.6 and Rect2(Vector2.ZERO, h.size).encloses(h.look.rect()), "at the right edge, all of it")
	check(h.look.size.x < h.size.x * 0.34 and h.look.size.y < h.size.y * 0.4, "and small: %s" % h.look.size)
	check(not h.inspect() and not h.look.visible, "the same key again and it is gone")
	h.inspect()
	n.clerk.target = null
	await frames(200)
	check(not h.look.visible, "gone when the clerk has turned away")
	for t: Dictionary in [{"kind": "stock"}, {"kind": "computer"}, {"kind": "punch"}, {"kind": "guest", "guest": n.guests[0]}]:
		n.clerk.target = t
		check(h.inspect(), "%s can be looked at" % t.kind)
		h.inspect()


func test_putting_back_has_its_own_key() -> void:
	var q := _hud()
	var n: Night = q[1]
	var r: SlotRef = n.slots.filter(func(s: SlotRef) -> bool: return s.uid >= 0 and s.state.product and not Shop.is_machine(s.kind))[0]
	n.save.up["basket"] = 1
	n.clerk.crate = 0
	n.clerk.hands.assign([r.state.product])
	n.clerk.target = {"kind": "slot", "ref": r}
	var o := UiPrompt.describe(n)
	same([o.text, o.more.map(func(m: Dictionary) -> String: return m.key)], ["Take one", ["sorry"]], "one more, or this one back")
	n.save.up["basket"] = 0
	n.save.found.clear()
	o = UiPrompt.describe(n)
	same([o.key, o.more.size()], ["act", 0], "with full hands there is only that, and it is the same key")


## The line of keys has room of its own from the first picture on: it was put down by the width of the one before it, and lay
## over what is counted beside the till.
func test_the_keys_cover_nothing() -> void:
	var q := _hud()
	var h: UiNightHud = q[0]
	var n: Night = q[1]
	var r: SlotRef = n.slots.filter(func(s: SlotRef) -> bool: return s.uid >= 0 and s.state.product and not Shop.is_machine(s.kind))[0]
	n.save.up["basket"] = 2
	n.streak = 5
	n.clerk.target = null
	for hands: Array in [[], [r.state.product], [r.state.product, "milk"]]:
		n.clerk.hands.assign(hands)
		for t: Variant in [{"kind": "stock"}, {"kind": "slot", "ref": r}, null, {"kind": "slot", "ref": r}, {"kind": "stock"}]:
			n.clerk.target = t
			for i in 4:
				await frames(1)
				if not h.prompt.visible:
					continue
				var line := Rect2(h.prompt.position, h.prompt.size)
				check(Rect2(Vector2.ZERO, h.size).encloses(line), "%s: outside, %s" % [t, line])
				for c: Control in [h.till, h.streak, h.hands]:
					if c.visible:
						check(not line.intersects(Rect2(c.get_meta("shove_to", c.position), c.size)), "%s, holding %d: over the %s, %s and %s" % [t.kind, hands.size(), c.get_script().get_global_name(), line, Rect2(c.position, c.size)])


## Once everybody is found the board shows who is on the next bus. The newcomers were missing there.
func test_everybody_has_a_face_in_lamps() -> void:
	for sp: String in Data.SPECIES_IDS + Data.NEWCOMERS:
		if check(Ui.At.FACES.has(sp), "%s has one" % sp):
			same(Ui.At.FACES[sp].slice(1).map(func(r: String) -> int: return r.length()), [7, 7, 7, 7, 7, 7, 7], "%s, seven by seven" % sp)


## Over a telephone that rings stands a sign for as long as it does, wherever it is on the screen. Each ring is seen.
func test_a_ringing_phone_is_seen() -> void:
	var q := _hud()
	var h: UiNightHud = q[0]
	var n: Night = q[1]
	await frames(2)
	check(not h.rings.visible, "nothing while it is quiet")
	n.house.ringing = 1
	h.hear({"e": "phone", "n": 1, "x": n.phone()[0], "z": n.phone()[1]})
	await frames(2)
	check(h.rings.visible and h.rings.waves() > 0, "it rings: a sign, and the sound coming out of it")
	check(Rect2(0, 0, 640, 360).encloses(h.rings.rect()), "all of it is on the screen: %s" % h.rings.rect())
	for c: Control in [h.board, h.bulbs, h.till]:
		check(not h.rings.rect().intersects(Rect2(c.position, c.size)), "and under nothing else")
	h.rings._t = UiRinging.BELL + 0.1
	await frames(2)
	check(h.rings.visible and h.rings.waves() == 0, "between two rings the sign stays and the sound doesn't")
	h.hear({"e": "phone", "n": 2, "x": n.phone()[0], "z": n.phone()[1]})
	await frames(1)
	check(h.rings.waves() > 0, "and the next ring is seen again")
	for at: Vector2 in [Vector2(-80, 100), Vector2(900, 200), Vector2(300, -90)]:
		h.rings.show_at(at, Rect2(4, 4, 632, 300), 0.0)
		check(Rect2(0, 0, 640, 360).encloses(h.rings._box), "on the screen even if the telephone isn't: %s" % h.rings._box)
	n.house.ringing = 0
	await frames(2)
	check(not h.rings.visible, "answered, or given up")


## What the driver gives for good work hangs from the board, whole and on the screen, and goes again.
func test_more_time_is_seen() -> void:
	var q := _hud()
	var h: UiNightHud = q[0]
	await frames(2)
	check(not h.gain.visible, "nothing without a reason")
	for why: String in ["right", "fast", "change"]:
		h.gain._t = UiGain.LASTS
		h.hear({"e": "earned", "g": null, "secs": 5.0, "why": why})
		await frames(2)
		check(h.gain.visible and h.gain._why, "it says what for: %s" % h.gain._why)
		check(Rect2(0, 0, 640, 360).encloses(Rect2(h.gain.position, h.gain.size)), "on the screen")
		check(h.gain.position.x >= h.board.position.x and h.gain.position.y < h.board.position.y + h.board.size.y, "at the board")
	check(h.board._glad > 0.0, "and the figures show it")
	h.gain._t = UiGain.LASTS
	await frames(2)
	check(not h.gain.visible, "and then it goes")
	h.hear({"e": "refuse", "g": null, "id": "socks", "free": true})
	check(_strips(h).any(func(s: Array) -> bool: return s[0] == Data.NOTICES.free), "a free guess is said to be one")


## Odete's notes: a clue for each wish until it has been worked out, and then the thing itself.
func test_odetes_notes() -> void:
	var q := _hud()
	var s := Shop.new_save(5)
	s.night = 6
	s.met.assign(["moth"])
	s.learned.assign(["moth.hungry"])
	var w := UiWho.new()
	place(Vector2(640, 360)).add_child(w)
	w.open({"save": s, "night": q[1], "start": "moth", "tonight": {"rules": UiShopStandIn.card(["boxes", "phone"])}})
	await frames(2)
	same(str(w._pages().keys()[0]), "tonight", "tonight's card is in front")
	check(w._board and w._board.visible, "the bus board hangs there")
	for sp: String in UiWho.listed(s):
		w._show(sp)
		await frames(1)
		var p: UiWho.Page = w._card.get_child(0)
		check(p.size.x <= UiWho.CARD and p._bits.size() > 3, "%s has a page, served or not" % sp)
	w._turn("tonight")
	await frames(2)
	check(w.get_children().any(func(c: Node) -> bool: return c is UiHouse.Card), "the card can be read again")
