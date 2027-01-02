extends "res://tests/game/kit.gd"
## From the title through nights and days to both endings, with games kept on the disk.


## Somebody may come for whoever plays; then the same night begins again, as it does for everybody.
func _receipt() -> void:
	for i in 3:
		await wait_for(func() -> bool: return (app.ui.is_open("receipt") or app.ui.is_open("doomed")) and not app.changing, "the end of the night", 100.0)
		if not app.ui.is_open("doomed"):
			break
		print("         lost night %d: %s" % [app.save.night, app.ui.screen("doomed").data.slip])
		var night := app.save.night
		app.ui.screen("doomed").act("again")
		await in_mode("night")
		await read_all()
		same(app.save.night, night, "the same night again")
		check(not app.ui.is_open("doomed"), "the card is gone once it has begun")
		await wait_for(func() -> bool: return not app.changing and app.world.stage._cover_now().a < 0.01, "light in the shop again", 5.0)
		let_play()
	await on_screen("receipt", 5.0)
	await _press_until(func() -> bool: return app.mode.name != "night" or app.changing, "locked up")


## Somebody with little patience: the same key until something happens.
func _press_until(ok: Callable, what: String, secs := 40.0) -> bool:
	var end := Time.get_ticks_msec() + int(secs * 1000.0)
	while not ok.call():
		if Time.get_ticks_msec() > end:
			return check(false, "%s: still not after %.0f s, on top: %s" % [what, secs, top()])
		if app.ui.stack.top():
			app.ui.stack.key("act")
		await frames(4)
	return check(true, what)


func _read_letters() -> int:
	return await read_all()


func test_first_two_nights_kept_and_taken_up_again() -> void:
	var place := clean()
	await start(["--title", "--saves", place])
	await on_screen("title")
	var t: Dictionary = app.ui.screen("title").data
	same([t.saves, t.night], [0, 0], "nothing is kept yet")
	app.ui.screen("title").act("new")
	await in_mode("night")
	same(app.save.night, 1, "the first night")
	same(top(), "start", "who it is")
	app.ui.screen("start").act("done")
	await frames(4)
	check(app.ui.is_open("note") and app.ui.screen("note").data.first, "with Odete's first note")
	same(SaveIo.latest(), 0, "nothing on the disk before anything has happened")
	await _read_letters()
	await wait_for(func() -> bool: return app.mode.coach.text != "", "the lesson begins", 10.0)
	check(app.mode.coach.text == Lessons.say("walk"), "with a walk round the shop")
	let_play()
	await _receipt()
	await in_mode("day")
	same(app.save.night, 2, "then the day before the second")
	same(app.save.taught.has("basics"), true, "with the lesson learned")
	same(app.slot, 1, "in the first place")
	same(SaveIo.card(1).night, 2, "and that is what is on the disk")
	over(await _read_letters(), 0, "a letter")
	# Something for the shop.
	app.save.money = 200.0
	var d: UiDay = app.ui.screen("day")
	d.act("buy", {"kind": "stand"})
	d.act("place")
	var new: Placed = app.save.fixtures[-1]
	d.act("assign", {"uid": new.uid, "index": 0, "id": "crisps"})
	await frames(2)
	d.act("order")
	await on_screen("supplier", 5.0)
	app.ui.screen("supplier").act("order", {"cart": {"crisps": 1}})
	await frames(2)
	same(app.save.ordered.get("crisps", 0), Stockroom.BOX, "a box of them is ordered")
	d.act("open_up")
	await in_mode("night")
	same(app.save.night, 2, "the second night")
	check(app.mode.night.boxes.any(func(b: GoodsBox) -> bool: return b.id == "crisps"), "and stands by the curtain")
	await read_all()
	var was := SaveIo.read(1).to_data()
	let_play()
	await wait_for(func() -> bool: return app.save.to_data() != was, "something happens in it", 60.0)
	await tap_key(KEY_ESCAPE)
	await on_screen("settings", 5.0)
	app.ui.screen("settings").act("leave")
	await in_mode("title")
	await on_screen("title")
	same(app.ui.screen("title").data.night, 2, "the title knows where we were")
	same(app.save.to_data(), was, "a night broken off starts again: shelves full, nothing earned")
	# The program is closed and started again.
	await start(["--title", "--saves", place])
	await on_screen("title")
	same(app.save.to_data(), was, "not even then")
	app.ui.screen("title").act("continue")
	await in_mode("day")
	same(await _read_letters(), 0, "no letter twice")
	app.ui.screen("day").act("open_up")
	await in_mode("night")
	await read_all()
	let_play()
	await _receipt()
	await in_mode("day")
	same(app.save.night, 3, "and on to the third")
	same(SaveIo.card(1).night, 3, "on the disk as well")


func test_several_games_side_by_side() -> void:
	var place := clean()
	SaveIo.dir = place
	for k in [1, 3]:
		var s := Shop.new_save(k)
		s.night = 4 + k
		check(SaveIo.write(k, s, 10.0), "a game in place %d" % k)
	await start(["--title", "--saves", place])
	await on_screen("title")
	same(app.ui.screen("title").data.saves, 2, "two cards")
	app.ui.screen("title").act("load")
	await on_screen("saves")
	app.ui.screen("saves").act("take", {"slot": 1, "state": "good"})
	await in_mode("day")
	same([app.slot, app.save.night], [1, 5], "the one that was asked for")
	await _read_letters()
	app.go(load("res://game/modes/title.gd").new(app))
	await in_mode("title")
	app.ui.screen("title").act("new")
	await on_screen("saves")
	app.ui.screen("saves").act("take", {"slot": 3, "state": "good"})
	await on_screen("ask")
	app.ui.screen("ask").act("no")
	await frames(4)
	app.ui.close("ask")
	same(SaveIo.card(3).state, "good", "never mind: still there")
	app.ui.screen("saves").act("take", {"slot": 2, "state": "empty"})
	await in_mode("night")
	same([app.slot, app.save.night], [2, 1], "a new game beside them")


func test_a_browser_game_dropped_on_the_window() -> void:
	var place := clean()
	var s := Shop.new_save(8)
	s.night = 11
	var f := FileAccess.open(place.path_join("from_the_browser.txt"), FileAccess.WRITE)
	f.store_string(JSON.stringify(s.to_data()))
	f.close()
	await start(["--title", "--saves", place])
	await on_screen("title")
	app._dropped(PackedStringArray([place.path_join("from_the_browser.txt")]))
	await wait_for(func() -> bool: return SaveIo.card(1).state == "good" and not app.changing, "taken in", 20.0)
	await on_screen("title")
	same(app.ui.screen("title").data.night, 11, "and ready to go on with")
	var g := FileAccess.open(place.path_join("shopping.txt"), FileAccess.WRITE)
	g.store_string("milk, eggs")
	g.close()
	app._dropped(PackedStringArray([place.path_join("shopping.txt")]))
	await on_screen("ask")
	check(str(app.ui.screen("ask").data.text) != "", "anything else is refused in words: %s" % app.ui.screen("ask").data.text)


## The night the last bus comes: everything is back and the last note has been read.
func _last_night(place: String, ending: String) -> void:
	SaveIo.dir = place
	var s := Shop.new_save(9)
	s.night = 12
	s.found.assign(Data.SPECIES_IDS.filter(func(x: String) -> bool: return x != "person"))
	s.met.assign(Data.SPECIES_IDS)
	s.revealed = true
	s.name = "Bo"
	for k in 41:
		s.taught.append("note-%d" % k)
	for sp in s.found:
		s.taught.append("found-" + sp)
	s.taught.append_array(["basics", "last"])
	Bot.day_shift(s)
	SaveIo.write(1, s, 1.0)
	await start(["--title", "--saves", place, "--ending", ending, "--skill", "expert"])
	await on_screen("title")
	app.ui.screen("title").act("continue")
	await in_mode("day")
	await _read_letters()
	app.ui.screen("day").act("open_up")
	await in_mode("night")
	await read_all()
	let_play()
	# It can be lost like any other, and then it is the last night again.
	for i in 6:
		await wait_for(func() -> bool: return app.ui.is_open("doomed") or app.mode.name == "night" and app.mode.night.phase == "last" and app.mode.night.bus.phase == "open", "the last bus", 300.0)
		if not app.ui.is_open("doomed"):
			break
		app.ui.screen("doomed").act("again")
		await in_mode("night")
		await read_all()
		let_play()
	var n: Night = app.mode.night
	app.switches.fast = 3.0
	app.mode.bot = null
	check(app.mode.coach.text == Data.TIPS["last-bus"].text, "the coach says so: %s" % app.mode.coach.text)
	n.walk_to(0.0, 0.0, {"kind": "board", "x": Night.BUS.off} if ending == "left" else {"kind": "stay"})
	await wait_for(func() -> bool: return app.mode.name == "ending", "the ending", 40.0)
	same(app.save.ended, ending, "is the one that was chosen")
	same(app.ui.hud.visible, false, "no board, no till")


func test_leaving() -> void:
	await _last_night(clean(), "left")
	check(not app.world.clerk or not app.world.clerk.visible, "nobody is left in the shop")
	var n: Night = app.mode.night
	await wait_for(func() -> bool: return n.bus.phase == "done", "the bus drives off", 20.0)
	await on_screen("lines", 20.0)
	await _press_until(func() -> bool: return app.mode.name == "title" and not app.changing, "and then the title", 60.0)
	await _morning_after(Data.AFTER_LEFT.text)


func test_staying() -> void:
	await _last_night(clean(), "stayed")
	await on_screen("lines", 20.0)
	same(app.mode.night.bus.phase, "open", "it waits longer than it has to")
	await _press_until(func() -> bool: return app.mode.name == "title" and not app.changing, "and then the title", 60.0)
	await _morning_after(Data.AFTER_STAYED.text)


## Whoever goes on afterwards finds one letter about it, and nothing asks again.
func _morning_after(text: String) -> void:
	await on_screen("title")
	same(app.save.night, 13, "one night further")
	app.ui.screen("title").act("continue")
	await in_mode("day")
	while top() == "unlocked":
		app.ui.stack.key("act")
		await frames(6)
	if check(app.ui.is_open("note"), "a letter"):
		same(app.ui.screen("note").data.text, text, "about how it went")
	same(await _read_letters(), 1, "and only that one")
	app.ui.screen("day").act("open_up")
	await in_mode("night")
	await read_all()
	let_play()
	await wait_for(func() -> bool: return app.ui.is_open("receipt") or app.ui.is_open("doomed"), "the end of it", 240.0)
	if app.ui.is_open("receipt"):
		same(app.mode.night.phase, "over", "no last bus this time")


## Somebody who played demo 9 goes on in this one: everything that is new comes to them at once, in the eighth night.
func test_a_game_from_demo_9_goes_on() -> void:
	var place := clean()
	var f := FileAccess.open(place.path_join("slot_1.json"), FileAccess.WRITE)
	f.store_string(FileAccess.get_file_as_string("res://tests/old/demo-9.json"))
	f.close()
	await start(["--title", "--saves", place, "--skill", "decent"])
	await on_screen("title")
	app.ui.screen("title").act("continue")
	await in_mode("day")
	same([app.save.night, app.save.money], [8, 227.0], "the same night and the same money")
	var seen: Array[String] = []
	for i in 60:
		if not top() in ["note", "unlocked"]:
			break
		if seen.is_empty() or seen[-1] != top():
			seen.append(top())
		if top() == "unlocked":
			check(app.ui.screen("unlocked").data.size() > 0, "something is on the tags")
		app.ui.stack.key("act")
		await frames(6)
	print("         first came: %s" % [seen])
	same(top(), "day", "then the day")
	app.ui.screen("day").act("open_up")
	await in_mode("night")
	await read_all()
	same(app.mode.night.danger.lamps, 3.0, "three lamps")
	let_play()
	await wait_for(func() -> bool: return app.ui.is_open("receipt") or app.ui.is_open("doomed"), "the end of the night", 90.0)
