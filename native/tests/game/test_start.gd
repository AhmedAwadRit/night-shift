extends "res://tests/game/kit.gd"
## Who is on nights: asked once, before the first note, and kept from then on.


func _new_game() -> UiStart:
	await start(["--title", "--saves", clean()])
	await on_screen("title")
	app.ui.screen("title").act("new")
	await in_mode("night")
	same(top(), "start", "who it is comes first")
	return app.ui.screen("start")


## The meshes the clerk is made of that somebody can see: on which side of the floor.
func _seen(layer: int) -> Array[String]:
	var out: Array[String] = []
	for m: MeshInstance3D in app.world.clerk.body.skeleton.find_children("*", "MeshInstance3D", true, false):
		if m.visible and m.layers & layer:
			out.append(String(m.name))
	return out


func test_a_woman() -> void:
	var s := await _new_game()
	var n: Night = app.mode.night
	var faced := Vector3(n.clerk.x, 0.0, n.clerk.z)
	same(app.ui.hud.visible, false, "nothing else is on the screen")
	same(app.save.look, {}, "as they come")
	await tap_key(KEY_RIGHT)
	await tap_key(KEY_ENTER)
	await frames(4)
	same([app.save.look.body, app.save.look.hair, app.save.look.face], ["woman", "bob", "lashes"], "a woman, and how she comes")
	s.act("wear", {"part": "hair", "id": "bun"})
	s.act("dye", {"part": "hair", "colour": "#b5562a"})
	s.act("dye", {"part": "skin", "colour": "#8d5a3c"})
	await frames(4)
	same(app.save.money, 40.0, "none of it is sold")
	check("look_hair_bun" in _seen(Stage.ABOVE | Stage.BOTH), "bareheaded, to see the hair: %s" % [_seen(Stage.ABOVE | Stage.BOTH)])
	for m in _seen(Stage.BELOW | Stage.BOTH):
		check(m.begins_with("apron") or m.begins_with("badge"), "the floor shows an apron and nobody: %s" % m)
	await tap_key(KEY_O)
	await frames(6)
	same(top(), "note", "then Odete's note")
	same(app.ui.hud.visible, true, "and the rest of the screen")
	check("look_hair_bun_under_visor" in _seen(Stage.ABOVE | Stage.BOTH), "the visor is on")
	for m in _seen(Stage.BELOW | Stage.BOTH):
		check(m.begins_with("apron") or m.begins_with("badge"), "still nobody in the floor: %s" % m)
	same(Vector3(n.clerk.x, 0.0, n.clerk.z), faced, "where the night begins")
	same(app.director.focus, {}, "and the camera goes back to the shop")
	await read_all()
	# Caught on the first night: it begins again, and with the same person.
	same([app.before.look.get("hair"), app.before.owned.has("hair.bun")], ["bun", true], "should it have to begin again")
	check(SaveIo.write(1, app.save, 1.0), "kept")
	var back := SaveIo.read(1)
	same(back.look, app.save.look, "and the same when it is taken up again")
	same(app.anew, false, "asked once")


func test_as_they_come() -> void:
	await _new_game()
	await tap_key(KEY_ESCAPE)
	await frames(6)
	same([top(), app.save.look], ["note", {}], "nothing chosen is the clerk as they always were")


func test_back_and_forth() -> void:
	var s := await _new_game()
	s.act("wear", {"part": "body", "id": "woman"})
	s.act("wear", {"part": "body", "id": "man"})
	same(app.save.look, {}, "there and back again is as it was")
	s.act("wear", {"part": "hair", "id": "curls"})
	s.act("wear", {"part": "body", "id": "woman"})
	same(app.save.look.hair, "curls", "hair that has been chosen stays")
	var h: float = app.mode.night.clerk.heading
	await tap_key(KEY_R)
	await frames(2)
	check(absf(wrapf(app.mode.night.clerk.heading - h, -PI, PI)) > 0.5, "round they go")


## By day it is one more drawer, and costs nothing.
func test_by_day() -> void:
	await start(["--day", "3", "--saves", clean()])
	await in_mode("day")
	await read_all()
	var d: UiDay = app.ui.screen("day")
	d._go_tab("you")
	await frames(6)
	var money := app.save.money
	d._open_drawer("part.body")
	await frames(6)
	d.act("wear", {"part": "body", "id": "woman"})
	await frames(6)
	same([app.save.look.get("body"), app.save.money], ["woman", money], "a woman from now on")
	var own := app.world.clerk.body
	check("look_hair_bob_under_visor" in _seen(Stage.ABOVE | Stage.BOTH), "with her hair")
	d.act("wear", {"part": "body", "id": "man"})
	await frames(6)
	same(app.save.look.has("body"), false, "and back")
	for m: MeshInstance3D in own.skeleton.find_children("*", "MeshInstance3D", true, false):
		if m.has_meta("as_cut") and m.visible:
			check(m.mesh == m.get_meta("as_cut"), "%s as it was cut" % m.name)
