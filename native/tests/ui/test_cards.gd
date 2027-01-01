extends "res://tests/ui/kit.gd"
## The pages between two nights: what is new in the catalogue, a night that did not end, the card by the clock.


func _told(s: UiStack) -> Array:
	var out := []
	s.action_pressed.connect(func(_x: UiScreen, n: String, d: Dictionary) -> void: out.append([n, d]))
	return out


func test_new_things_are_turned_over_and_then_it_goes_on() -> void:
	Ui.motion = true
	var s := put_up([UiUnlocked, {"night": 5, "items": UiShopStandIn.unlocked()}])
	var out := _told(s)
	await frames()
	var tags := (s.top() as UiUnlocked)._tags
	same(tags.size(), 4, "four tags")
	check(tags[3].turned < 0.0, "the last one still has its back to you")
	s.key("act")
	for t in tags:
		check(t.turned >= UiUnlocked.TURNS, "one press turns all of them")
	same(out, [], "and nothing else")
	s.key("act")
	same(out, [["done", {}]], "the next one goes on")
	Ui.motion = false


func test_each_new_thing_says_what_it_is() -> void:
	for night: int in Data.UNLOCKS:
		for id: String in Data.UNLOCKS[night]:
			var it := Unlocks.one(id)
			check(UiUnlocked.SORTS.has(it.sort), "%s is of a sort with a name" % id)
			var p: Variant = UiUnlocked.picture(it)
			if it.kind == "product":
				check(UiAtlas.AT.has(p), "%s has a picture" % id)
	var s := put_up([UiUnlocked, {"night": 5, "items": UiShopStandIn.unlocked()}])
	await frames()
	for i in 4:
		same((s.top() as UiUnlocked)._slip.info.name, UiShopStandIn.unlocked()[i].name, "under your hand")
		s.key("right")
	s.key("back")


func test_a_night_that_did_not_end_starts_again_or_goes_to_the_menu() -> void:
	for way: Array in [["act", "again"], ["back", "menu"]]:
		var s := put_up([UiDoomed, {"by": "moth", "night": 5, "why": Data.DOOM.moth.end, "tip": Data.DOOM.moth.tip}])
		var out := _told(s)
		await frames()
		s.key(way[0])
		same(out, [[way[1], {}]], way[0])
	Ui.motion = true
	var t := put_up([UiDoomed, {"by": "moth", "night": 5, "why": "", "tip": ""}])
	var heard := _told(t)
	await frames()
	t.key("act")
	same(heard, [], "a key still held from running does not take the card away")
	Ui.motion = false


func test_every_end_has_its_words() -> void:
	for by: String in Data.DOOM:
		check(Data.DOOM[by].end and Data.DOOM[by].tip, "%s: what happened, and what to do about it" % by)


func test_the_card_by_the_clock_is_written_out_and_then_put_back() -> void:
	Ui.motion = true
	var s := put_up([UiHouse, {"night": 5, "rules": UiShopStandIn.card(["boxes", "still", "phone"])}])
	var out := _told(s)
	await frames()
	check((s.top() as UiHouse)._card.writing(), "the new line is still being written")
	s.key("act")
	check(not (s.top() as UiHouse)._card.writing(), "the first press finishes it")
	same(out, [], "and does no more")
	s.key("act")
	same(out, [["done", {}]], "the second goes on")
	Ui.motion = false


func test_what_is_on_tonight_is_larger_than_the_card_and_comes_first() -> void:
	var with := {"night": 6, "rules": UiShopStandIn.card(["boxes", "still"]), "special": Data.SPECIALS.convention}
	# Room for both: side by side, and one press.
	var s := put_up([UiHouse, with])
	var out := _told(s)
	await frames()
	var sheet: Array = s.top().get_children().filter(func(c: Node) -> bool: return c is UiHouse.Special)
	same(sheet.size(), 1, "a sheet about tonight")
	check((s.top() as UiHouse)._card.visible, "and the card beside it")
	check(sheet[0].position.x < (s.top() as UiHouse)._card.position.x, "the sheet on the left")
	check(Ui.face("hand_big").cap > Ui.face("hand").cap, "in larger letters than the rules")
	s.key("act")
	same(out, [["done", {}]], "one press goes on")
	# No room: one after the other.
	for how: Array in [[2, Vector2(640, 360)], [0, Vector2(360, 780)]]:
		sweep()
		Ui.text_size = how[0]
		var t := put_up([UiHouse, with], how[1])
		var heard := _told(t)
		await frames()
		var h := t.top() as UiHouse
		check(not h._card.visible, "the sheet by itself")
		t.key("act")
		await frames()
		same(heard, [], "the card comes next")
		check(h._card.visible and not h.get_children().any(func(c: Node) -> bool: return c is UiHouse.Special and not c.is_queued_for_deletion()), "the card by itself")
		t.key("act")
		same(heard, [["done", {}]], "and then it goes on")
	Ui.text_size = 0


func test_the_day_says_what_is_on_tonight() -> void:
	for night: Array in [[5, ""], [6, "Convention night"], [13, "Full moon"]]:
		var save := UiShopStandIn.lived_in(night[0])
		var s := put_up([UiDay, {"save": save, "tab": "fittings"}])
		await frames()
		var tips := s.top().find_children("*", "", true, false).filter(func(c: Node) -> bool: return c is UiHint and c.visible and not c.is_queued_for_deletion() and c.text.contains("Tonight:"))
		same(tips.size(), 1 if night[1] else 0, "night %d" % night[0])
		if tips:
			check(tips[0].text.contains(night[1]), "%s: by its name" % night[1])


func test_those_who_have_only_begun_to_come_have_a_page_of_their_own() -> void:
	var early := UiShopStandIn.lived_in(1)
	check(not UiWho.pages(early).has("new"), "nobody new on the first night")
	var save := UiShopStandIn.lived_in(13)
	for sp: String in Data.NEWCOMERS:
		save.met.erase(sp)
	save.met.append("vampire")
	same(UiWho.listed(save, true).size(), Data.NEWCOMERS.size(), "all of them by night 13")
	for sp in UiWho.listed(save):
		check(not Data.NEWCOMERS.has(sp), "%s is not among the regulars" % sp)
	var s := put_up([UiWho, {"save": save, "start": "vampire"}])
	await frames()
	var w := s.top() as UiWho
	same(w.page, "new", "opened at the right page")
	check(not _words(w).contains(Data.SPECIES.vampire.quirk.note), "what nobody has found out is not in it")
	save.taught.append("quirk-vampire")
	save.taught.append("quirk-wax")
	w.refresh({})
	await frames()
	check(_words(w).contains(Data.SPECIES.vampire.quirk.note), "what was found out is")
	# Somebody who was never served keeps their name.
	w = put_up([UiWho, {"save": save, "start": "wax"}]).top() as UiWho
	await frames()
	check(not _words(w).contains(Data.SPECIES.wax.name), "no name before they have been served")


## All there is to read on the page about one customer.
func _words(w: UiWho) -> String:
	var out := ""
	for p in w.find_children("*", "", true, false):
		if p is UiWho.Page and not p.is_queued_for_deletion():
			for b: Dictionary in p._bits:
				if b.has("ink"):
					for r in (b.ink as UiInk).runs:
						out += " " + r.words.strip_edges()
	return out
