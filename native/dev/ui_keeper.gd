class_name UiKeeperStandIn
extends RefCounted
# What the game does with everything the day screen says, without a shop to look at: for the gallery and the tests, and
# for whoever writes the real one. The words and sounds are those of EVENT_MAP.md, section 11.

var save: Save
var day: UiDay
## {kind, uid, x, z, rot, why, from}
var mv := {}
## Names of everything that went out of the day screen, in order.
var heard: Array[String] = []


func _init(s: Save, d: UiDay) -> void:
	save = s
	day = d
	day.action_pressed.connect(hear)


func _fixture(uid: int) -> Placed:
	for f in save.fixtures:
		if f.uid == uid:
			return f
	return null


func hear(name: String, d: Dictionary) -> void:
	heard.append(name)
	match name:
		"put_out":
			var r := Daytime.put_out(save, d.id)
			if r:
				_done("buy" if r.bought else "restock")
			else:
				_cannot("full")
		"put_right":
			_done("buy" if Errands.run(save, d.ids) else "ui_no")
		"send_back":
			if Stockroom.spare(save, d.id) and Stockroom.send_back(save, d.id):
				_done("sell")
		"borrow":
			if Daytime.borrow(save):
				_done("sell")
		"assign":
			for r in Shop.all_slots(save):
				if r.uid == d.uid and r.index == d.index:
					Shop.assign(save, r, d.id)
			_done("restock" if d.id else "putback")
		"sell":
			Daytime.sell_fixture(save, d.uid)
			_done("sell")
		"turn":
			_turn(_fixture(d.uid))
		"upgrade":
			_done("buy" if Daytime.buy_upgrade(save, d.id) else "ui_no")
		"style":
			for k: String in d:
				save.style.set(k, d[k])
			_done("paint")
		"sign":
			save.style.sign = d.text
			day.refresh({})
		"move":
			var f := _fixture(d.uid)
			mv = {"kind": f.kind, "uid": f.uid, "x": f.x, "z": f.z, "rot": f.rot}
			_show("lift")
		"buy":
			var at := Daytime.auto_place(save, d.kind)
			if at:
				mv = {"kind": d.kind, "uid": -1, "x": at.x, "z": at.z, "rot": at.rot}
				_show("lift")
			else:
				_cannot("no_room")
		"step":
			_to(mv.x + d.x, mv.z + d.z)
		"spin":
			var a := Shop.footprint(mv.kind, mv.rot)
			mv.rot = (mv.rot + 1) % 4
			var b := Shop.footprint(mv.kind, mv.rot)
			_to(roundi(mv.x + (a.w - b.w) / 2.0), roundi(mv.z + (a.d - b.d) / 2.0), "turn")
		"cancel":
			mv = {}
			Ui.cue("putback")
			day.refresh({"moving": null})
		"place":
			_place()


func _done(sound: String) -> void:
	Ui.cue(sound)
	day.refresh({})


func _cannot(why: String) -> void:
	Ui.cue("ui_no")
	day.refresh({"say": why})


## Tries the other ways it could face, and one tile to each side.
func _turn(f: Placed) -> void:
	for k in 3:
		for o: Vector2i in [Vector2i.ZERO, Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1)]:
			if Daytime.move_fixture(save, f.uid, f.x + o.x, f.z + o.y, (f.rot + k + 1) % 4):
				_done("turn")
				return
	_cannot("no_turn")


func _to(x: int, z: int, sound := "nudge") -> void:
	var dm := Shop.dims(save)
	var fp := Shop.footprint(mv.kind, mv.rot)
	mv.x = clampi(x, 0, dm.w - fp.w)
	mv.z = clampi(z, 0, dm.d - fp.d)
	_show(sound)


func _show(sound: String) -> void:
	mv.why = Shop.place_problem(save, mv.kind, mv.x, mv.z, mv.rot, mv.uid)
	Ui.cue(sound)
	day.refresh({"moving": mv})


func _place() -> void:
	var was := mv
	if was.uid < 0:
		var p := Daytime.place(save, was.kind, was.x, was.z, was.rot)
		if not p:
			Ui.cue("ui_no")
			return
		mv = {}
		Ui.cue("buy")
		day.refresh({"moving": null})
		# A new shelf is no use empty, so go straight on to filling it.
		if p.slots and not Shop.is_machine(p.kind):
			day.pick(p.uid, 0)
	else:
		Daytime.move_fixture(save, was.uid, was.x, was.z, was.rot)
		mv = {}
		Ui.cue("place")
		day.refresh({"moving": null})
