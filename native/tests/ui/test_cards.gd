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
