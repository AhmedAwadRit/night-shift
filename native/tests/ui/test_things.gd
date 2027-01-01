extends "res://tests/ui/kit.gd"
## What was bought, looked at from the board outside.


func test_only_what_was_bought_or_given() -> void:
	var none := UiThings.all(Shop.new_save(3))
	same(none.size(), 0, "a new shop has nothing of yours in it")
	var all := UiThings.all(UiShopStandIn.bought_from(9))
	var ids := all.map(func(d: Dictionary) -> String: return d.id)
	for id: String in ["hat.beanie", "hair.bun", "glasses.half", "decor.ferns", "fixture.rack", "fixture.bin", "upgrade.floor", "found.moth"]:
		check(ids.has(id), "%s is there" % id)
	for id: String in ["hat.visor", "hair.short", "fixture.coffee", "fixture.fridge", "decor.globe"]:
		check(not ids.has(id), "%s is not: nobody paid for it" % id)
	for d in all:
		check(d.name and d.text and d.sum, "%s has a name, a line and what sort it is" % d.id)


## Puts it on with a key, takes it off with a click, goes back with a pad.
func test_putting_on_and_going_back() -> void:
	var s := UiShopStandIn.bought_from(9)
	var st := put_up([UiThings, {"save": s}])
	var out: Array = []
	st.action_pressed.connect(func(_x: UiScreen, n: String, d: Dictionary) -> void:
		out.append([n, d])
		if n == "wear":
			Wardrobe.wear(s, d.part, d.id)
			st.top().refresh({"save": s}))
	await frames()
	st.hand_on_name("glasses.half")
	st.key("act")
	await frames()
	same(out[-1], ["wear", {"part": "glasses", "id": "half"}], "put on")
	same(Wardrobe.worn(s, "glasses"), "half", "and worn")
	same(called(held(st)), "glasses.half", "the hand stays where it was")
	same((held(st) as UiGood).note, "On", "it says so")
	(held(st) as UiGood).pressed.emit()
	await frames()
	same(Wardrobe.worn(s, "glasses"), Wardrobe.first("glasses"), "off again")
	st.hand_on_name("decor.ferns")
	var n := out.size()
	st.key("act")
	same(out.size(), n, "a picture on the wall is only to be looked at")
	st.key("back")
	same(out[-1][0], "back", "and back to the board")


func test_the_oven_keeps_the_box_in_sight_while_the_buttons_are_pressed() -> void:
	var p := Handmade.prep("meal", {"dish": "pie", "more": 30}) as MealPrep
	var s := put_up([PrepScreen, {"prep": p, "title": "Hot meal", "first": true, "place": func(id: String) -> Vector2: return Vector2(hash(id) % 600, 100)}])
	await frames()
	var w := s.top() as PrepScreen
	check(w._oven != null, "there is an oven to read")
	same(w._oven._dish, "pie", "the box under your hand")
	for id: String in ["pie", "fork", "in", "min"]:
		p.press(id)
	await frames()
	same(w._oven._dish, "pie", "and it is still there when the oven is shut")
	check(w._oven._was.begins_with("1:00"), "the oven shows what was pressed")
	check(w._oven.position.y > w._slip_box().end.y, "below the slip, not over it")
	# Nothing of it for anything else.
	var t := put_up([PrepScreen, {"prep": Handmade.prep("waffle", {"how": "golden"}), "place": func(_id: String) -> Vector2: return Vector2(300, 100)}])
	await frames()
	check((t.top() as PrepScreen)._oven == null, "a waffle iron has no box")


func test_every_food_made_by_hand_has_a_picture() -> void:
	for id in Handmade.KINDS:
		check(UiAtlas.AT.has("item_" + id), id)
	for kind: String in Data.FIXTURES:
		check(UiPhotos.fixture(kind) != null, "%s can be shown in the list" % kind)
