class_name DayMode
extends GameMode
## Between two nights: the shop, the bay of shelving beside it, whatever is being carried about, and Odete's post.
## The panel says what is wanted; the save is changed here, and here is decided what that sounds and looks like.

const PUFF := {"n": 12, "colours": ["#ffffff", "#dcefe4", "#ffe14a"], "speed": 1.5, "up": 1.6, "life": 0.5, "size": 0.05}

## In the air: {kind, uid (-1: not paid for yet), x, z, rot, why}, or nothing.
var carried := {}

var _panel: UiDay
## What is carried but not in the shop yet.
var _ghost: Node3D
## Held down with the mouse or a finger, and where it is held, counted from its middle in tiles.
var _held := false
var _grip := Vector2.ZERO
## A place pressed on, until it is clear whether it is a click or a drag: {uid, index, from}.
var _pressed := {}
var _over := {}
## The shop as it was before each of the last few things done to it, so that they can be taken back.
var _steps: Array[Dictionary] = []
## The clerk is being looked at: {x, z}, where they stand for that. And where a hand last was that turns them.
var mirror := {}
var _hand := INF
var _post: Array[Post.Letter] = []


func _init(a: App) -> void:
	super(a)
	name = "day"


func enter() -> void:
	app.director.reset()
	if app.rules.finite:
		Stockroom.open_up(app.save)
		Unlocks.give(app.save)
	var w := app.world
	w.set_save(app.save)
	w.front(false)
	var about: Array[GoodsBox] = []
	if app.prepared:
		about = app.prepared.boxes
	w.start_day(0.24, about)
	_panel = app.ui.open("day", {"save": app.save, "tab": "shelves", "tour": app.settings.value("hints")})
	app.sound.scene("day", app.save.night)
	_post = Post.due(app.save, app.poor)
	app.poor = false
	app.keep(true)
	var new := Unlocks.of(app.save)
	if new and app.announced != app.save.night and app.rules.finite:
		app.announced = app.save.night
		app.ui.open("unlocked", {"night": app.save.night, "items": new})
		app.came.emit("unlocked")
	else:
		_next_letter()


func leave() -> void:
	_drop()
	app.world.outline({})
	app.ui.close("day")
	Input.set_default_cursor_shape(Input.CURSOR_ARROW)


func tick(real: float) -> void:
	app.world.update(real, real)
	_outline()


## Pixels of the window under the panel, on the right and along the bottom.
func covered() -> Vector2:
	return _panel.takes() if is_instance_valid(_panel) else Vector2.ZERO


# ------------------------------------------------------------- Odete's post

func _next_letter() -> void:
	if not _post:
		return
	var l: Post.Letter = _post.pop_front()
	app.ui.open("note", {"text": l.text, "ps": l.ps, "more": not _post.is_empty()})
	Post.read(app.save, l)
	app.keep()
	app.came.emit("note")


# ------------------------------------------------------------- what the panel wants

func heard(screen: String, what: String, d: Dictionary) -> void:
	if screen in ["note", "unlocked"] and what == "done":
		_next_letter()
	var s := app.save
	if screen == "supplier":
		_supply(what, d)
	if screen != "day":
		return
	if what in ["put_out", "put_right", "assign", "turn", "sell", "send_back", "borrow", "upgrade", "style", "sign", "store", "hang", "wear", "dye"]:
		_step()
	match what:
		"tab":
			_look_at_clerk(d.tab == "you")
		"undo":
			_undo()
		"toured":
			app.keep()
		"store":
			_store(_fixture(d.uid))
		"fetch":
			_buy(d.kind, true)
		"hang":
			if Daytime.hang(s, d.hook, d.id):
				_done("buy" if d.id else "putback")
			else:
				app.sound.play("no")
		"wear", "dye":
			if Wardrobe.wear(s, d.part, d.id) if what == "wear" else Wardrobe.dye(s, d.part, d.colour):
				var bought: bool = _steps[-1].money != s.money
				_done("buy" if bought else "paint")
				_dressed(bought)
			else:
				app.sound.play("no")
		"open_up":
			_drop()
			if app.prepared:
				app.go(NightMode.new(app, true))
			else:
				app.shut("Night %d" % s.night, NightMode.new(app, true))
		"notes":
			app.open_notes()
		"order":
			app.ui.open("supplier", {"save": s, "night": false})
			app.came.emit("supplier")
		"menu":
			app.open_settings()
		"select":
			_outline()
		"put_right":
			if Errands.run(s, d.ids):
				_done("buy")
			else:
				_cannot("full")
		"put_out":
			var r := Daytime.put_out(s, d.id)
			if r:
				_done("buy" if r.bought else "restock")
				_puff(r.ref.x, 0.1, r.ref.z)
			else:
				_cannot("full")
		"assign":
			for r in Shop.all_slots(s):
				if r.uid == d.uid and r.index == d.index:
					Shop.assign(s, r, d.id)
					_done("restock" if d.id else "putback")
					if d.id:
						_puff(r.x, 0.6, r.z)
		"turn":
			_turn(_fixture(d.uid))
		"sell":
			_sell(_fixture(d.uid))
		"send_back":
			if Stockroom.spare(s, d.id) and Stockroom.send_back(s, d.id):
				_done("sell")
			else:
				app.sound.play("no")
		"borrow":
			if Daytime.borrow(s):
				_done("sell")
			else:
				app.sound.play("no")
		"upgrade":
			_upgrade(d.id)
		"style":
			for k: String in d:
				s.style.set(k, d[k])
			_done("paint")
			if d.has("apron"):
				_dressed(false)
		"sign":
			var t: String = str(d.text).strip_edges().to_upper()
			s.style.sign = t if t else "BAY 4"
			_done("")
		"move":
			var f := _fixture(d.uid)
			if f:
				_lift(f)
		"buy":
			_buy(d.kind)
		"step":
			if carried:
				_to(carried.x + d.x, carried.z + d.z)
		"spin":
			if mirror:
				app.world.turn_clerk(PI / 4.0)
			else:
				_spin()
		"place":
			_land()
		"cancel":
			_drop()
			app.sound.play("putback")
			_panel.refresh({"moving": null})


# ------------------------------------------------------------- taking it back

## Something is about to change. A step that came to nothing is not one: see _count().
func _step() -> void:
	_steps.append(Daytime.mark(app.save))
	if _steps.size() > 24:
		_steps.pop_front()


func _count() -> int:
	while _steps and _steps[-1].hash() == Daytime.mark(app.save).hash():
		_steps.pop_back()
	return _steps.size()


func _undo() -> void:
	if not _count():
		app.sound.play("no")
		return
	Daytime.back_to(app.save, _steps.pop_back())
	_done("putback")
	_dressed(false)


# ------------------------------------------------------------- the clerk, looked at

func _look_at_clerk(on: bool) -> void:
	if on == not mirror.is_empty():
		return
	mirror = {}
	if on:
		var at := app.world.clearing([Director.YAW])
		mirror = {"x": at.x, "z": at.z, "heading": deg_to_rad(Director.YAW)}
	app.world.pose_clerk(mirror)


func _dressed(pleased := true) -> void:
	var c := app.world.clerk
	if c:
		c.change(app.save.look, app.save.style.apron)
		if pleased:
			c.look_over()
	if app.save.look:
		_moved("looked")


func _store(f: Placed) -> void:
	if not f:
		return
	var fp := Shop.footprint(f.kind, f.rot)
	Daytime.store_fixture(app.save, f.uid)
	_done("putback")
	_puff(f.x + fp.w / 2.0, 0.4, f.z + fp.d / 2.0)


func _supply(what: String, d: Dictionary) -> void:
	if what != "back":
		_step()
	match what:
		"order":
			if Stockroom.order(app.save, d.cart):
				app.ui.close("supplier")
				_done("buy")
		"send_back":
			if Stockroom.spare(app.save, d.id) and Stockroom.send_back(app.save, d.id):
				_done("sell")
				app.ui.screen("supplier").refresh({"save": app.save})
		"cancel":
			Stockroom.cancel(app.save)
			_done("putback")
			app.ui.screen("supplier").refresh({"save": app.save})
		"back":
			app.ui.close("supplier")


func _fixture(uid: int) -> Placed:
	for f in app.save.fixtures:
		if f.uid == uid:
			return f
	return null


## The save has changed: show it, say it, keep it.
func _done(sound: String) -> void:
	if sound:
		app.sound.play(sound)
	app.world.set_save(app.save)
	_panel.refresh({"undo": _count()})
	app.keep()


func _cannot(why: String) -> void:
	app.sound.play("no")
	_panel.refresh({"say": why})


func _puff(x: float, y: float, z: float) -> void:
	app.world.fx.burst(Vector3(x, y, z), PUFF)


## Tries the other ways it could face, and for each of them one tile to every side: long things may have to shuffle.
func _turn(f: Placed) -> void:
	if not f:
		return
	for k in 3:
		for o: Vector2i in [Vector2i.ZERO, Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1)]:
			if Daytime.move_fixture(app.save, f.uid, f.x + o.x, f.z + o.y, (f.rot + k + 1) % 4):
				_done("turn")
				return
	_cannot("no_turn")


func _sell(f: Placed) -> void:
	if not f:
		return
	var fp := Shop.footprint(f.kind, f.rot)
	var at := Vector2(f.x + fp.w / 2.0, f.z + fp.d / 2.0)
	Daytime.sell_fixture(app.save, f.uid)
	_done("sell")
	_puff(at.x, 0.4, at.y)


func _upgrade(id: String) -> void:
	if not Daytime.buy_upgrade(app.save, id):
		app.sound.play("no")
		return
	_done("buy")
	if id == "floor" or id == "room":
		var dm := Shop.dims(app.save)
		for i in 6:
			_puff(randf_range(2.0, dm.w), 0.1, randf_range(0.0, dm.d))


# ------------------------------------------------------------- carrying things about

func _lift(f: Placed) -> void:
	carried = {"kind": f.kind, "uid": f.uid, "x": f.x, "z": f.z, "rot": f.rot, "why": ""}
	app.sound.play("lift")
	_show(true)


func _buy(kind: String, stored := false) -> void:
	var at := Daytime.auto_place(app.save, kind)
	if not at:
		_cannot("no_room")
		return
	_ghost = app.world.ghost(kind)
	carried = {"kind": kind, "uid": -1, "x": at.x, "z": at.z, "rot": at.rot, "why": "", "stored": stored}
	app.sound.play("lift")
	_show(true)


## Draw it where it would go. The panel only when there is something new to say.
func _show(tell := false) -> void:
	var c := carried
	var why := Shop.place_problem(app.save, c.kind, c.x, c.z, c.rot, c.uid)
	tell = tell or why != c.why
	c.why = why
	var n := _ghost if c.uid < 0 else app.world.fixture(c.uid)
	if n:
		app.world.put(n, c.kind, c.x, c.z, c.rot)
	app.world.plan(app.save, c.kind, c.x, c.z, c.rot, not why)
	if tell:
		_panel.refresh({"moving": c})


func _to(x: int, z: int) -> void:
	var dm := Shop.dims(app.save)
	var fp := Shop.footprint(carried.kind, carried.rot)
	x = clampi(x, 0, dm.w - fp.w)
	z = clampi(z, 0, dm.d - fp.d)
	if x == carried.x and z == carried.z:
		return
	carried.x = x
	carried.z = z
	_show()
	app.sound.play("nudge")


func _spin() -> void:
	if not carried:
		return
	var a := Shop.footprint(carried.kind, carried.rot)
	carried.rot = (carried.rot + 1) % 4
	var b := Shop.footprint(carried.kind, carried.rot)
	# It turns about its middle, so that it stays under the hand.
	var dm := Shop.dims(app.save)
	carried.x = clampi(roundi(carried.x + (a.w - b.w) / 2.0), 0, dm.w - b.w)
	carried.z = clampi(roundi(carried.z + (a.d - b.d) / 2.0), 0, dm.d - b.d)
	app.sound.play("turn")
	_show(true)


func _land() -> void:
	if not carried:
		return
	var c := carried
	if c.why:
		app.sound.play("no")
		return
	var new: Placed = null
	_step()
	if c.uid < 0:
		new = Daytime.fetch(app.save, c.kind, c.x, c.z, c.rot) if c.get("stored", false) else Daytime.place(app.save, c.kind, c.x, c.z, c.rot)
		if not new:
			app.sound.play("no")
			return
	else:
		Daytime.move_fixture(app.save, c.uid, c.x, c.z, c.rot)
		_moved()
	_let_go()
	app.sound.play("buy" if new else "place")
	app.world.set_save(app.save)
	_panel.refresh({"moving": null, "undo": _count()})
	app.keep()
	# A new shelf is no use empty, so straight on to filling it.
	if new and new.slots and not Shop.is_machine(new.kind):
		_panel.pick(new.uid, 0)
	var fp := Shop.footprint(c.kind, c.rot)
	for i in 3:
		_puff(c.x + fp.w * (i + 0.5) / 3.0, 0.1, c.z + fp.d - 0.1)


## Whatever is in the air goes back to where it was, without a word.
func _drop() -> void:
	if not carried:
		return
	_let_go()
	app.world.set_save(app.save)


func _let_go() -> void:
	carried = {}
	_held = false
	_grip = Vector2.ZERO
	if _ghost:
		_ghost.queue_free()
		_ghost = null
	app.world.unplan()


# ------------------------------------------------------------- the pointer in the shop

func pointed(what: String, at: Vector2) -> void:
	if mirror and not carried:
		# Turned by the shoulder, like somebody at the tailor's.
		if what == "down":
			_hand = at.x
		elif what == "move" and _hand != INF:
			app.world.turn_clerk((at.x - _hand) / app.controls.grain * 0.022)
			_hand = at.x
		elif what == "up" or what == "off":
			_hand = INF
		Input.set_default_cursor_shape(Input.CURSOR_HSIZE)
		return
	if carried:
		_carry(what, at)
		return
	match what:
		"hover":
			_over = {} if UiKeys.device == "touch" else app.world.at(at)
		"off":
			_over = {}
			_pressed = {}
		"down":
			_pressed = app.world.at(at)
			if _pressed:
				_pressed.from = at
		"move":
			if _pressed and _pressed.uid >= 0 and at.distance_to(_pressed.from) > app.controls.grain * 3.0:
				var f := _fixture(_pressed.uid)
				var from: Vector2 = _pressed.from
				_pressed = {}
				if f:
					_lift(f)
					_held = true
					_grip = _tile(from) - _middle()
					_carry("move", at)
		"up":
			if _pressed:
				_panel.pick(_pressed.uid, _pressed.index)
			else:
				_panel.unpick()
			_pressed = {}
	_cursor()


func _carry(what: String, at: Vector2) -> void:
	if what == "down":
		_held = true
		# By the thing itself, if that is what was pressed; else it jumps to the hand.
		var m := _middle()
		var near := app.world.on_screen(Vector3(m.x, 0.3, m.y)).distance_to(at) < app.controls.grain * 20.0
		_grip = _tile(at) - m if near else Vector2.ZERO
	if what == "down" or what == "hover" or (what == "move" and _held):
		var fp := Shop.footprint(carried.kind, carried.rot)
		var t := _tile(at) - _grip - Vector2(fp.w, fp.d) / 2.0
		_to(roundi(t.x), roundi(t.y))
	elif what == "up" and _held:
		_held = false
		_grip = Vector2.ZERO
		if carried.uid >= 0 and carried.why:
			# Let go of where it can't stand: back it goes.
			_drop()
			app.sound.play("no")
			_panel.refresh({"moving": null})
		elif carried.uid >= 0 or UiKeys.device != "touch":
			_land()
	_cursor()


func _tile(at: Vector2) -> Vector2:
	var p := app.world.stage.floor_at(at)
	return Vector2(p.x, p.z)


func _middle() -> Vector2:
	var fp := Shop.footprint(carried.kind, carried.rot)
	return Vector2(carried.x + fp.w / 2.0, carried.z + fp.d / 2.0)


func _cursor() -> void:
	var c := Input.CURSOR_ARROW
	if carried:
		c = Input.CURSOR_DRAG
	elif _over:
		c = Input.CURSOR_POINTING_HAND if _over.uid < 0 else Input.CURSOR_CAN_DROP
	Input.set_default_cursor_shape(c)


## Brackets round whatever is under the pointer, else round whatever is open in the panel.
func _outline() -> void:
	var f: Placed = null
	if not carried:
		if _over:
			f = _fixture(_over.uid)
		if not f and _panel.sel:
			f = _fixture(_panel.sel.uid)
	if not f:
		app.world.outline({})
		return
	var fp := Shop.footprint(f.kind, f.rot)
	app.world.outline({"x": f.x, "z": f.z, "w": fp.w, "d": fp.d})


## Somebody notices when things are not where they were, or when the clerk isn't who they were.
func _moved(what := "moved") -> void:
	var s := app.save
	var t := "%s-%d" % [what, s.night]
	if not s.taught.has(t):
		s.taught.assign(s.taught.filter(func(x: String) -> bool: return not x.begins_with(what + "-")))
		s.taught.append(t)
