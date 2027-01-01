extends "res://tests/ui/kit.gd"

var s: UiStack
var u: UiSupplier
var save: Save
var heard: Array = []


func _open(night := false) -> void:
	save = UiShopStandIn.lived_in(6)
	Stockroom.open_up(save)
	s = put_up([UiSupplier, {"save": save, "night": night}])
	u = s.top()
	heard.clear()
	u.action_pressed.connect(func(n: String, d: Dictionary) -> void:
		heard.append([n, d])
		if n == "send_back":
			Stockroom.send_back(save, d.id)
			u.refresh({"save": save}))
	await frames(4)


func test_a_box_goes_back_and_the_list_stays() -> void:
	await _open()
	s.key("act")
	var list := u.cart.duplicate()
	check(not list.is_empty(), "something is on the list")
	(UiScreen._named(u, "sendback") as UiTicket).push()
	await frames(4)
	same(u.sheet, UiSupplier.BACK, "the sheet for that")
	var on := held(s) as UiSupplier.Line
	if not check(on != null and on.out, "with the first thing under your hand"):
		return
	var id := on.id
	var had := [save.money, Stockroom.spare(save, id)]
	var worth := Stockroom.worth(save, id)
	s.key("right")
	same(u.cart, list, "left and right order nothing here")
	s.key("act")
	await frames(4)
	same(heard[-1], ["send_back", {"id": id}], "sent")
	check(absf(save.money - had[0] - worth) < 0.01, "paid for")
	same(u.cart, list, "and what was to be ordered is still on the list")
	(UiScreen._named(u, "sendback") as UiTicket).push()
	await frames(4)
	check(u.sheet != UiSupplier.BACK, "and back to buying")


func test_nothing_goes_back_in_the_night() -> void:
	await _open(true)
	check(UiScreen._named(u, "sendback") == null, "the van only brings")
