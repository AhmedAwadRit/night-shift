extends "res://tests/game/kit.gd"
## The day as the program has it: what the panel asks for happens to the shop, and the shop answers the pointer.

var s: Save
var d: UiDay
var m: DayMode


func _day(night := 6, args: Array[String] = []) -> void:
	var all: Array[String] = ["--day", str(night)]
	all.append_array(args)
	await start(all)
	await in_mode("day")
	await _read_letters()
	m = app.mode
	s = app.save
	s.money = 900.0
	d = app.ui.screen("day")
	d.refresh({})
	await frames(3)


func _read_letters() -> void:
	await read_all()
	if not app.save.taught.has("shop-tour"):
		app.save.taught.append("shop-tour")


func _screen_of(f: Placed) -> Vector2:
	var fp := Shop.footprint(f.kind, f.rot)
	return app.world.on_screen(Vector3(f.x + fp.w / 2.0, 0.4, f.z + fp.d / 2.0))


func test_letters_come_one_after_another() -> void:
	await start(["--day", "2"])
	await in_mode("day")
	same(top(), "unlocked", "what is new lies on top")
	# Turned over, and put away.
	for i in 2:
		app.ui.stack.key("act")
		await frames(6)
	check(app.ui.is_open("note"), "then Odete's note")
	check(app.save.taught.has("note-2"), "and counts as read now that it is there")
	await _read_letters()
	same(top(), "day", "then the day")


func test_buying_placing_and_filling() -> void:
	await _day()
	var had := s.fixtures.size()
	var money := s.money
	d.act("buy", {"kind": "stand"})
	check(d.moving(), "it is in the air")
	same(s.fixtures.size(), had, "and not paid for yet")
	d.act("cancel")
	same([s.fixtures.size(), s.money, m.carried.is_empty(), d.moving()], [had, money, true, false], "never mind")
	d.act("buy", {"kind": "stand"})
	var from := [m.carried.x, m.carried.z]
	for step: Dictionary in [{"x": 1, "z": 0}, {"x": 0, "z": 1}, {"x": -1, "z": 0}, {"x": 0, "z": -1}]:
		d.act("step", step)
	same([m.carried.x, m.carried.z], from, "round and back again")
	d.act("spin")
	same(m.carried.why, Shop.place_problem(s, "stand", m.carried.x, m.carried.z, m.carried.rot, -1), "it says whether it fits")
	d.act("cancel")
	d.act("buy", {"kind": "stand"})
	d.act("place")
	same(s.fixtures.size(), had + 1, "put down")
	same(s.money, money - Data.FIXTURES.stand.price, "and paid for")
	var new: Placed = s.fixtures[-1]
	same(d.sel.get("uid"), new.uid, "straight on to filling it")
	d.act("assign", {"uid": new.uid, "index": 0, "id": "sandwich"})
	same(new.slots[0].product, "sandwich", "filled")
	d.act("assign", {"uid": new.uid, "index": 0, "id": ""})
	same(new.slots[0].product, "", "and cleared")
	d.act("sell", {"uid": new.uid})
	same(s.fixtures.size(), had, "sold again")
	over(s.money, money - Data.FIXTURES.stand.price, "for something back")


## Somebody with too little money for what will be asked for tonight, as it was for a friend of the owner's.
func test_nobody_is_stuck_without_money() -> void:
	await _day(3)
	s.money = 4.0
	s.stock.clear()
	d.refresh({})
	var todo := Errands.missing(s)
	check(not todo.is_empty(), "something is wanted and is not there")
	var lent := Daytime.lends(s)
	over(lent, 0.0, "Odete lends")
	d.act("borrow")
	same([s.money, s.owed], [4.0 + lent, lent], "and it is in the till, and written down")
	same(Daytime.lends(s), 0.0, "once")
	d.act("put_right", {"ids": todo})
	under(Errands.missing(s).size(), todo.size(), "something of it is got")
	over(s.money, -0.001, "with what there was")
	var id: String = ""
	for f: String in Data.PRODUCTS:
		if Stockroom.spare(s, f) > 0:
			id = f
			break
	if check(id != "", "there is something to send back"):
		var was := s.money
		var worth := Stockroom.worth(s, id)
		d.act("send_back", {"id": id})
		same(snappedf(s.money - was, 0.01), snappedf(worth, 0.01), "goods are money again")
		d.act("undo")
		same(snappedf(s.money - was, 0.01), 0.0, "and that can be taken back")


func test_moving_and_turning() -> void:
	await _day()
	var f: Placed = s.fixtures.filter(func(p: Placed) -> bool: return p.kind != "crate")[0]
	var was := [f.x, f.z, f.rot]
	d.act("move", {"uid": f.uid})
	same(m.carried.uid, f.uid, "lifted")
	d.act("step", {"x": 1, "z": 0})
	d.act("cancel")
	same([f.x, f.z, f.rot], was, "put back where it was")
	var free := Daytime.auto_place(s, f.kind)
	if check(free != null, "there is room elsewhere"):
		d.act("move", {"uid": f.uid})
		m._to(free.x, free.z)
		while m.carried.rot != free.rot:
			d.act("spin")
			m._to(free.x, free.z)
		same(m.carried.why, "", "it fits there")
		d.act("place")
		same([f.x, f.z, f.rot], [free.x, free.z, free.rot], "moved")
	var rot := f.rot
	d.act("turn", {"uid": f.uid})
	check(f.rot != rot or d.data.get("say") == "no_turn", "turned, or it says why not")


func test_improvements_and_looks() -> void:
	# Late enough for everything to be had.
	await _day(30)
	var money := s.money
	for id: String in Data.UPGRADES:
		var had: int = s.up.get(id, 0)
		if had < Data.UPGRADES[id].steps.size():
			s.money = 900.0
			d.act("upgrade", {"id": id})
			same(s.up.get(id, 0), had + 1, id)
	s.money = 0.5
	var some: String = Data.UPGRADES.keys().filter(func(u: String) -> bool: return s.up.get(u, 0) < Data.UPGRADES[u].steps.size()).pop_front() if Data.UPGRADES.keys().any(func(u: String) -> bool: return s.up.get(u, 0) < Data.UPGRADES[u].steps.size()) else ""
	if some:
		var before: int = s.up.get(some, 0)
		d.act("upgrade", {"id": some})
		same(s.up.get(some, 0), before, "not without money")
	s.money = money
	d.act("style", {"floor": Data.FLOORS[-1].kind, "floor_pal": 0})
	same(s.style.floor, Data.FLOORS[-1].kind, "the floor")
	d.act("style", {"apron": Data.APRONS[-1]})
	same(s.style.apron, Data.APRONS[-1], "the apron")
	d.act("sign", {"text": "  open late "})
	same(s.style.sign, "OPEN LATE", "the sign, in capitals")
	d.act("sign", {"text": " "})
	same(s.style.sign, "BAY 4", "never without a name")


## A shelf dragged to a free place stands there; one let go of inside another goes back.
func test_dragging() -> void:
	await _day()
	await wait_for(func() -> bool: return not app.world.at(_screen_of(s.fixtures[0])).is_empty(), "the shop is there to be pressed", 10.0)
	var movable := s.fixtures.filter(func(p: Placed) -> bool: return app.world.at(_screen_of(p)).get("uid", -9) == p.uid)
	if not check(not movable.is_empty(), "something can be pressed"):
		return
	var f: Placed = movable[0]
	await click(_screen_of(f))
	await frames(2)
	same(d.sel.get("uid"), f.uid, "a click opens it in the panel")
	var was := [f.x, f.z]
	var from := _screen_of(f)
	var fp := Shop.footprint(f.kind, f.rot)
	# Into the shelf furthest away from it, where nothing else can stand.
	var others := s.fixtures.filter(func(p: Placed) -> bool: return p != f)
	others.sort_custom(func(p: Placed, q: Placed) -> bool: return Vector2(p.x - f.x, p.z - f.z).length() > Vector2(q.x - f.x, q.z - f.z).length())
	var into := _screen_of(others[0])
	mouse(from, true)
	for k in 6:
		move(from.lerp(into, (k + 1) / 6.0))
		await frames(1)
	same(m.carried.get("uid"), f.uid, "dragged, it is lifted")
	check(m.carried.get("why", "") != "", "and it is said that it can't stand there")
	mouse(into, false)
	same([f.x, f.z, m.carried.is_empty()], [was[0], was[1], true], "it can't stand there, so it goes back")
	var to: Variant = null
	var dm := Shop.dims(s)
	for z in dm.d - fp.d + 1:
		for x in dm.w - fp.w + 1:
			if to == null and [x, z] != was and not Shop.place_problem(s, f.kind, x, z, f.rot, f.uid):
				to = Vector2i(x, z)
	if check(to != null, "there is another place for it"):
		mouse(from, true)
		var there := app.world.on_screen(Vector3(to.x + fp.w / 2.0, 0.0, to.y + fp.d / 2.0)) + from - app.world.on_screen(Vector3(was[0] + fp.w / 2.0, 0.0, was[1] + fp.d / 2.0))
		for k in 6:
			move(from.lerp(there, (k + 1) / 6.0))
			await frames(1)
		same([m.carried.get("x"), m.carried.get("z")], [to.x, to.y], "it follows the hand")
		mouse(there, false)
		same([f.x, f.z], [to.x, to.y], "and stands where it was let go of")


func test_the_camera_leaves_room_for_the_panel() -> void:
	for size: Vector2i in [Vector2i(1280, 720), Vector2i(1920, 1080), Vector2i(720, 1280)]:
		await start(["--day", "9"], size)
		await in_mode("day")
		await _read_letters()
		await wait_for(func() -> bool: return not app.world.stage.moving() if app.world.stage.has_method("moving") else true, "the camera is there", 5.0)
		await frames(80)
		var t: Vector2 = app.mode.covered()
		var dm := Shop.dims(app.save)
		for p: Vector2 in [Vector2(0, 0), Vector2(dm.w, 0), Vector2(0, dm.d), Vector2(dm.w, dm.d)]:
			var at := app.world.on_screen(Vector3(p.x, 0, p.y))
			check(at.x > -2.0 and at.x < size.x - t.x + 2.0 and at.y > -2.0 and at.y < size.y - t.y + 2.0, "%s: the corner %s is at %s, and %s is covered" % [size, p, at, t])
