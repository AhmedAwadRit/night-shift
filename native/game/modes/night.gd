class_name NightMode
extends GameMode
## A night, from walking in before opening time to the receipt. The rules take steps of one length, however fast the picture is drawn;
## the world moves everybody smoothly from one to the next.

const STEP := 1.0 / 60.0
## How fast the shop goes on while somebody is being listened to, or something made.
const MEANWHILE := 0.2

var night: Night
var coach: Coach
## Somebody else is playing.
var bot: Bot
## The day's delivery has still to be paid for and put out.
var _deliver := false
var _over := false
var _left := 0.0
## Who had been served before tonight.
var _knew: Array[String] = []
## The lesson waits for an answer once the first letter has been read.
var _ask_first := false
## Which way the clerk was looking before they were looked at.
var _faced := 0.0


## `after_day`: there was a day before it, so a delivery comes first.
func _init(a: App, after_day := false) -> void:
	super(a)
	name = "night"
	_deliver = after_day


func enter() -> void:
	var s := app.save
	if _deliver:
		if not app.rules.finite:
			Shop.deliver(s)
		app.keep(true)
	_knew = s.met.duplicate()
	var w := app.world
	w.front(false)
	w.set_save(s)
	var seed_ := app.switches.luck if app.switches.luck >= 0 else Daytime.night_seed(s)
	app.switches.luck = -1
	app.before = s.to_data()
	night = Night.new(s, seed_, app.settings.value("relaxed"), app.rules)
	if app.prepared and app.prepared.save == s:
		night.resume(app.prepared)
	app.prepared = null
	w.start_night(night)
	coach = Coach.new(night, s)
	coach.mends = true
	coach.touch = UiKeys.device == "touch"
	app.director.reset()
	var hud := app.ui.hud
	hud.open({"night": night, "project": w.on_screen, "tall": w.tall, "settings": app.hud_settings()})
	hud.visible = true
	coach.say.connect(hud.hint)
	coach.reveal.connect(app.director.reveal)
	_know(s)
	app.sound.scene("night", s.night, Shop.count(s, "jukebox") > 0)
	if app.auto and app.auto.skill:
		bot = Bot.new(night, app.auto.skill, Rng.new(5))
	if app.anew and not bot and s.night == 1:
		_who()
	elif s.night == 1 and not s.taught.has("note-1"):
		_first_note()
	elif night.house and not bot and not s.taught.has("card-%d" % s.night):
		s.taught.assign(s.taught.filter(func(q: String) -> bool: return not q.begins_with("card-") or not q.trim_prefix("card-").is_valid_int()))
		s.taught.append("card-%d" % s.night)
		rules_of_the_house()


func _first_note() -> void:
	var n := Post.first()
	app.ui.open("note", {"text": n.text, "ps": n.ps, "first": true})
	Post.read(app.save, n)
	app.came.emit("note")


# ------------------------------------------------------------- who is on nights

## The first evening of a new game: the clerk from close by, and the few things that can be chosen about them. They stand
## where the night finds them, turned round for it, and the floor they stand on is out of the picture: what is in there
## is for later.
func _who() -> void:
	app.ui.hud.visible = false
	_faced = night.clerk.heading
	night.clerk.heading = deg_to_rad(Director.YAW)
	app.ui.open("start", {"save": app.save})
	_sit_for()
	_shown_to_them()
	app.came.emit("start")


func _sit_for() -> void:
	var c := night.clerk
	var s: UiStart = app.ui.screen("start")
	app.director.focus = Director.portrait(Vector2(c.x, c.z), app.get_viewport().get_visible_rect().size, s.takes())


func _chosen(what: String, d: Dictionary) -> void:
	var s := app.save
	match what:
		"spin":
			night.clerk.heading = wrapf(night.clerk.heading + d.by, -PI, PI)
			return
		"wear":
			if d.part == "body":
				Wardrobe.wear(s, d.part, d.id)
			else:
				Wardrobe.have(s, d.part, d.id)
		"dye":
			Wardrobe.dye(s, d.part, d.colour)
		"done":
			app.anew = false
			# Should the night have to begin again, it begins with them.
			app.before.look = s.look.duplicate(true)
			app.before.owned = s.owned.duplicate()
			night.clerk.heading = _faced
			app.director.stand_up()
			app.ui.hud.visible = true
			_first_note()
			if app.world.clerk:
				app.world.clerk.change(s.look, s.style.apron)
			return
	_shown_to_them()
	app.sound.play("paint")
	app.ui.screen("start").refresh({})


## With nothing on their head, or nobody could see what they are choosing. The visor goes on when they go on.
func _shown_to_them() -> void:
	if app.world.clerk:
		app.world.clerk.change(app.save.look.merged({"hat": "none"}, true), app.save.style.apron)


func leave() -> void:
	kill = null
	app.ui.hud.visible = false
	app.ui.close("receipt")
	app.ui.close("doomed")
	app.world.mark(null)
	Input.set_default_cursor_shape(Input.CURSOR_ARROW)


## The shop is open, as opposed to being locked up.
func running() -> bool:
	return on and not _over


func tick(real: float) -> void:
	var beside := app.ui.beside()
	var held := app.ui.stack.depth() > 0 and not beside
	var dt := app.director.shop_time(real) * app.switches.fast * (MEANWHILE if beside and not app.ui.reading() else 1.0)
	if not running():
		# However fast the night is played: what is done to the clerk takes its time.
		app.world.update(real if kill else dt, real)
		return
	if app.ui.is_open("start"):
		_sit_for()
		app.world.update(real, real)
		return
	if held or app.changing:
		app.world.update(0.0, real, _left / STEP)
		return
	var gone := 0.0
	if app.auto:
		gone = _hurry(app.auto.ahead(self))
	_left += dt
	while _left >= STEP and running():
		_left -= STEP
		_step()
	if running():
		if coach.lessons:
			coach.lessons.mute = not app.settings.value("hints")
		coach.update(dt + gone)
		app.director.show(coach.lessons.look if coach.lessons and not app.ui.beside() else {})
		app.ui.hud.teach(coach.mark(), coach.can_skip())
		app.world.mark(null if app.ui.beside() else night)
		app.world.till(app.save.money)
	app.world.update(real if kill else dt + gone, real, clampf(_left / STEP, 0.0, 1.0))


func _step() -> void:
	app.world.keep()
	night.update(STEP, bot.step(STEP) if bot else NightInput.new() if app.ui.beside() else _wanted())
	# One of them may be the end of the night, and then the rest no longer matters.
	var said := night.events.duplicate()
	night.events.clear()
	for e: Dictionary in said:
		if running():
			app.director.hear(e, self)


## For a picture of later on: as many steps at once as can be had without the picture standing still.
func _hurry(secs: float) -> float:
	var until := Time.get_ticks_msec() + 90
	var gone := 0.0
	while gone < secs and running() and app.ui.stack.depth() == 0 and Time.get_ticks_msec() < until:
		_step()
		coach.update(STEP)
		gone += STEP
	return 0.0 if gone == 0.0 else gone


# ------------------------------------------------------------- what the player wants

func _wanted() -> NightInput:
	var i := app.controls.read(deg_to_rad(app.world.stage._pose.yaw))
	if i.skip and coach.can_skip():
		i.skip = false
		coach.skip()
		app.sound.play("ui_page")
	elif i.skip and night.phase == "prep":
		i.skip = false
		rearrange.call_deferred()
	if app.director.showing:
		return NightInput.new()
	var h := app.controls.hold
	if h and app.controls.dragging():
		_lead(i, h.at)
	return i


## Held down, the clerk follows the pointer: at full speed from six tenths of a tile away, and round whatever is in
## between instead of against it.
func _lead(i: NightInput, at: Vector2) -> void:
	var to: Variant = _floor(at)
	if to == null:
		return
	var d := Vector2(to.x - night.clerk.x, to.z - night.clerk.z)
	if d.length() < 0.22:
		return
	var way: Variant = night.nav.find(night.clerk.x, night.clerk.z, to.x, to.z, true) if night.clerk.z > 0.2 and to.z > 0.0 else null
	if way and way.size() > 1:
		for p: PackedFloat64Array in way:
			d = Vector2(p[0] - night.clerk.x, p[1] - night.clerk.z)
			if d.length() > 0.3:
				break
	d = d.normalized() * minf(1.0, d.length() * 1.6)
	i.mx = d.x
	i.mz = d.y


## The place on the floor under a point of the screen, or null for the sky.
func _floor(at: Vector2) -> Variant:
	return app.world.stage.floor_at(at) if app.world.stage.ray(at)[1].y < -0.02 else null


func tapped(at: Vector2) -> void:
	if not running() or night.frozen:
		return
	var t: Variant = under(at)
	if t != null and t.kind == "phone":
		# Over there first. Picking it up is a second decision: there is a right ring for it.
		if night.clerk.target != null and night.clerk.target.kind == "phone":
			night.interact(t)
		else:
			night.walk_to(0.55, night.dm.counter + 0.4)
		return
	if t != null:
		night.walk_to(0.0, 0.0, t)
		return
	var f: Variant = _floor(at)
	if f != null:
		night.walk_to(f.x, f.z)


func pointed(what: String, at: Vector2) -> void:
	if what == "hover" or what == "off":
		var t: Variant = under(at) if what == "hover" and running() and not night.frozen else null
		var hot := t != null
		app.ui.hud.hover = t
		Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if hot else Input.CURSOR_ARROW)


func asked(what: String) -> void:
	if not running() or night.frozen:
		return
	if what == "pause":
		app.open_settings()
	elif what == "notes":
		app.open_notes()
	elif what == "inspect" and app.ui.hud.inspect():
		night.looked += 1
		if night.looked >= 3 and not app.save.taught.has("inspect"):
			app.save.taught.append("inspect")


## The usable thing at a point of the screen: people and small jobs first, then whatever it is on, then whatever it
## only just missed. Null for bare floor.
func under(at: Vector2) -> Variant:
	var u := app.controls.grain
	var best: Array = [null, 24.0 * u]
	var near := func(t: Dictionary, place: Vector3, reach := 1.0) -> void:
		var p := app.world.on_screen(place)
		var d := Vector2(p.x - at.x, (p.y - at.y) * 0.8).length() / reach
		if d < best[1]:
			best[0] = t
			best[1] = d
	for g in night.guests:
		if g.state == "waiting" or g.state == "stranded":
			near.call({"kind": "guest", "guest": g}, Vector3(g.x, 1.1, g.z), 1.1)
			near.call({"kind": "guest", "guest": g}, Vector3(g.x, 0.5, g.z), 1.1)
		elif g.state == "paying":
			near.call({"kind": "till", "guest": g}, Vector3(g.x, 1.1, g.z), 1.1)
			near.call({"kind": "till", "guest": g}, Vector3(1.4, 1.05, g.z), 1.3)
	if night.clerk.hands.has("bulb"):
		for i in night.tubes.size():
			if night.tubes[i] < 0.5:
				near.call({"kind": "tube", "i": i}, Vector3(night.tube_at[i][0], 0, night.tube_at[i][1]), 1.6)
	if night.clerk.hands.has("salt"):
		for z in night.zones:
			if z.kind == "ice":
				near.call({"kind": "ice", "zone": z}, Vector3(z.x, 0, z.z), 1.8)
	if night.phase == "last" and night.bus.phase == "open":
		for x: float in [Night.BUS.off, Night.BUS.on]:
			near.call({"kind": "board", "x": x}, Vector3(x, 1, -3.4), 2.2)
		near.call({"kind": "stay"}, Vector3(1.4, 1, 1.4), 1.2)
	if night.phase == "prep" or night.house and night.house.punch:
		near.call({"kind": "punch"}, Vector3(0.15, 1.2, night.punch_clock()[1]), 1.4)
	if night.house and night.house.ringing:
		near.call({"kind": "phone"}, Vector3(night.phone()[0] + 0.1, 1.15, night.phone()[1]), 2.0)
	if night.house and night.phase == "prep":
		near.call({"kind": "card"}, Vector3(0.05, 1.5, night.dm.d - Night.CARD), 1.2)
	if night.faults and night.faults.now:
		near.call({"kind": "fault"}, Vector3(night.faults.now.x, 1.3 if night.faults.now.kind == "fuse" else 0.5, night.faults.now.z), 1.6)
	if night.orders and night.orders.stands:
		near.call({"kind": "basket"}, Vector3(Orders.PLACE.x, 1.15, Orders.PLACE.y), 1.3)
	if night.mop_at:
		near.call({"kind": "mop"}, Vector3(night.mop_at[0], 0.7, night.mop_at[1]), 1.6)
	if night.rules.finite:
		for b in night.boxes:
			if night._on_top(b) and not night.clerk.crate:
				near.call({"kind": "box", "box": b}, Vector3(b.x, b.level * 0.236 + 0.12, b.z), 1.3)
		near.call({"kind": "computer"}, Vector3(0.2, 1.12, night.dm.d - Night.COMPUTER), 1.3)
	if Warmth.stands(night) and Warmth.holds(night):
		near.call({"kind": "oven"}, Vector3(Warmth.X - 0.06, 1.18, Warmth.place(night.dm)[1] - 0.1), 1.4)
	if best[0] != null and best[1] < 15.0 * u:
		return best[0]
	var on_: Dictionary = app.world.at(at)
	if on_:
		for r in night.slots:
			if r.uid == on_.uid and r.index == on_.index:
				return {"kind": "slot", "ref": r}
	for r in night.slots:
		var t := {"kind": "slot", "ref": r}
		if r.uid < 0:
			near.call(t, Vector3(r.x + 0.1, 1.7, r.z))
			continue
		near.call(t, Vector3(r.x, 0.5, r.z + 0.2))
		if r.kind == "fridge" or Shop.is_machine(r.kind):
			near.call(t, Vector3(r.x, 1.2, r.z + 0.2))
	for y: float in [0.5, 1.1, 1.7]:
		near.call({"kind": "stock"}, Vector3(0.1, y, night.dm.d - 0.85), 1.2)
	return best[0]


func heard(screen: String, what: String, d: Dictionary) -> void:
	if screen == "start":
		_chosen(what, d)
		return
	if screen == "note" and what == "done" and _ask_first:
		_offer()
	match screen + " " + what:
		"night use":
			if running() and night.clerk.target != null:
				night.interact(night.clerk.target)
		"night hand":
			var h := night.clerk.hands
			if running() and d.i < h.size():
				h.append(h.pop_at(d.i))
		"night mop":
			app.controls.mop_on = d.on
		"night skip":
			app.controls.press("skip")
		"night notes", "night pause", "night inspect":
			asked(what)
		"night sorry":
			app.controls.press("sorry")
		"talk over":
			_heard_out()
		"prep done":
			_made(d)
		"prep back":
			_made({})
		"stockroom take":
			app.sound.play("box_open", Vector3(0.1, 1.0, night.dm.d - 0.85), {"gain": 0.8})
			night.fetch_box(d.id)
			_out_again()
		"stockroom back":
			_out_again()
		"supplier order":
			if night.send_van(d.cart):
				app.sound.play("buy")
				app.ui.close("supplier")
		"supplier back":
			app.ui.close("supplier")
		"keepsake taken":
			app.director.taken(d.name, self)
		"change done":
			_counted(d.back)
		"change back":
			_counted(-1.0)
		"doomed again":
			app.shut("Night %d" % app.save.night, NightMode.new(app))
		"doomed menu":
			app.go(TitleMode.new(app))
		"receipt lock_up":
			app.shut("", DayMode.new(app))


# ------------------------------------------------------------- somebody has something to say

## Who is being listened to.
var _with: Guest


func listen(g: Guest) -> void:
	if bot or not g.tale:
		return
	_with = g
	app.director.sit_with(g)
	var s: TalkScreen = app.ui.open("talk", {
		"talk": g.tale, "card": Folk.letter_came(app.save, "card"),
		"head": func() -> Vector2: return app.world.on_screen(app.world.bubble_place(g)),
	})
	s.beat.connect(func(down: bool) -> void:
		app.world.hear({"e": "tap", "g": g, "down": down}))
	s.knocks.connect(func(beats: Array, wait: float) -> void: app.sound.knock(g, beats, wait))
	s.speaks.connect(func(text: String) -> void: app.sound.speak(g, text))
	app.came.emit("talk")


func _heard_out() -> void:
	app.ui.close("talk")
	app.director.stand_up()
	var g := _with
	_with = null
	if g:
		app.sound.knock(g, [])
		night.callers.told(g)


# ------------------------------------------------------------- the lesson

## Somebody who has been through all of it in another game is asked first.
func _know(s: Save) -> void:
	coach.taught.connect(func() -> void:
		if not app.settings.value("knows"):
			app.settings.change("knows", true))
	_ask_first = coach.lessons != null and s.night == 1 and not s.taught.has("note-1") and app.settings.value("knows") and not app.auto


func _offer() -> void:
	_ask_first = false
	app.ask("You have done this before. Shall Odete show you round again?", "I know my way", func() -> void:
		Lessons.drop(app.save)
		coach.teach(), false, "Show me round")


## Settings: from the start, or not at all.
func ropes(yes: bool) -> void:
	if yes:
		Lessons.again(app.save)
	else:
		Lessons.drop(app.save)
	coach.teach()
	app.ui.hud.hint("")
	coach.text = ""


# ------------------------------------------------------------- made by hand

## What stands on the machine meanwhile.
var _top: PrepBench


## The camera goes to the machine, and the shop goes on slowly behind it.
func make(e: Dictionary) -> void:
	var w := app.world
	var on_ := w.fixture(e.ref.uid)
	if bot:
		return
	if not on_:
		night.bench = {}
		return
	_work(on_, Handmade.prep(e.kind, e.order, night.save.up.get("brew", 0) > 0), Handmade.title(e.kind, e.order), e.kind)


## Both hands on it, and what is under them close up.
func _work(on_: Node3D, p: Prep, title: String, kind: String) -> void:
	var w := app.world
	_top = PrepBench.make(p, w.fx)
	on_.add_child(_top)
	on_.set_meta("bench", true)
	app.sound.making(p, on_.global_position + Vector3.UP)
	app.director.work_at(PrepBench.pose(on_, _top))
	var s: PrepScreen = app.ui.open("prep", {
		"prep": p, "place": func(id: String) -> Vector2: return w.on_screen(_top.place(id)) if is_instance_valid(_top) else Vector2.ZERO,
		"title": title,
		"first": not night.save.taught.has("made-" + kind),
		"guide": app.settings.value("hints") and not night.save.taught.has("made-%s-%d" % [kind, GUIDED]),
	})
	app.came.emit("prep")
	await app.wait(0.22)
	if is_instance_valid(s) and app.ui.is_open("prep") and w.clerk:
		w.clerk.visible = false


## So many times of each kind it is said what comes next.
const GUIDED := 3


## It is in the clerk's hand, or with nothing in `how` nothing has happened.
func _made(how: Dictionary) -> void:
	var b := night.bench
	app.ui.close("prep")
	if is_instance_valid(_top):
		_top.get_parent().remove_meta("bench")
		_top.queue_free()
	_top = null
	app.director.stand_up()
	if app.ui.hud:
		app.ui.hud.come_back()
	if app.world.clerk:
		app.world.clerk.visible = true
	night.bench = {}
	if b.has("mend"):
		if how:
			night.faults.mended()
		if is_instance_valid(_place):
			_place.queue_free()
	elif b.has("warm"):
		if how:
			night.warmed(b.warm, how.made.ran)
			_learned_making("warm")
	elif b and how:
		night.made(b.ref, b.id, how)
		_learned_making(b.id)


func _learned_making(id: String) -> void:
	for k: String in ["made-" + id] + range(2, GUIDED + 1).map(func(i: int) -> String: return "made-%s-%d" % [id, i]):
		if not night.save.taught.has(k):
			night.save.taught.append(k)
			break


## Something from the shelf goes into the microwave on the counter.
func warm_up(id: String) -> void:
	var on_ := app.world.oven()
	if bot:
		return
	if not on_:
		night.bench = {}
		return
	_work(on_, Handmade.prep("warm", {"id": id}), "Warm it up", "warm")


## Something is broken, and this is how it is put right. The bench stands where the thing is.
var _place: Node3D


func mend(kind: String) -> void:
	if bot:
		return
	var w := app.world
	var p := Mend.of(kind, night.save.seed + night.save.night)
	var f := night.faults.now
	_place = w.fixture(f.ref.uid) if kind == "fridge" and f.ref else null
	if not _place:
		_place = Node3D.new()
		_place.position = Vector3(f.x, 0, f.z)
		w.stage.world.add_child(_place)
	_top = PrepBench.make(p, w.fx)
	_place.add_child(_top)
	_place.set_meta("bench", true)
	app.sound.making(p, _place.global_position + Vector3.UP)
	app.director.work_at(PrepBench.pose(_place, _top))
	var s: PrepScreen = app.ui.open("prep", {
		"prep": p, "place": func(id: String) -> Vector2: return w.on_screen(_top.place(id)) if is_instance_valid(_top) else Vector2.ZERO,
		"title": Mend.title(kind), "first": not night.save.taught.has("mended-" + kind),
		"guide": app.settings.value("hints") and not night.save.taught.has("mended-" + kind),
	})
	if kind == "fridge":
		_place = null
	app.came.emit("mend")
	await app.wait(0.22)
	if is_instance_valid(s) and app.ui.is_open("prep") and w.clerk:
		w.clerk.visible = false


# ------------------------------------------------------------- money

## Somebody has put it on the counter. The drawer comes out.
func count(g: Guest) -> void:
	if bot:
		return
	var s := night.save
	app.ui.open("change", {"bill": g.bill, "who": Folk.book().FOLK[g.folk].name if g.folk else Data.SPECIES[g.species].name if s.met.has(g.species) else "", "line": "", "first": not s.taught.has("change"), "calculator": s.up.get("calculator", 0) > 0})
	app.came.emit("change")


## `back`: what they get. Less than nothing: the drawer was shut again and the money still lies there.
func _counted(back: float) -> void:
	var g: Guest = night.bench.get("till")
	night.bench = {}
	if app.ui.hud:
		app.ui.hud.come_back()
	if g and back >= 0.0 and running():
		if not night.save.taught.has("change"):
			night.save.taught.append("change")
		night.settle(g, back)


# ------------------------------------------------------------- what is on the card

func rules_of_the_house() -> void:
	if bot or not night.house or not app.ui.SCREENS.has("house"):
		return
	app.ui.open("house", _card())
	app.came.emit("house")


func _card() -> Dictionary:
	return {"rules": night.house.card(), "night": night.save.night, "inspector": Data.INSPECTOR if night.inspector and Inspector.due(night.save.night) else "", "special": Data.SPECIALS[night.special] if night.special else {}}


## Odete's notes, with tonight's card in front. They can be read at any time and anywhere, and the night goes on meanwhile:
## reading costs time, and guessing costs something else.
func read(page := "") -> void:
	if bot:
		return
	var d := {"save": night.save, "night": night}
	var card := _card() if night.house else {}
	if card and (card.rules or card.inspector or card.special):
		d.tonight = card
		if page:
			d.page = page
	app.ui.open("who", d)
	app.came.emit("who")


# ------------------------------------------------------------- goods

## Behind the curtain: nobody sees the clerk, and the shelf of boxes is for whoever holds the keys.
func search() -> void:
	if bot:
		return
	app.ui.open("stockroom", {"save": night.save, "size": night.box_size()})
	app.came.emit("stockroom")


func _out_again() -> void:
	night.rummaging = false
	app.ui.close("stockroom")


## Whatever the clerk was busy with: the shop needs them now.
func put_away() -> void:
	if app.ui.is_open("prep"):
		_made({})
	if app.ui.is_open("change"):
		app.ui.close("change")
		_counted(-1.0)
	if app.ui.is_open("stockroom"):
		_out_again()
	app.ui.close("supplier")
	app.ui.close("who")


func order() -> void:
	if bot:
		return
	app.ui.open("supplier", {"save": night.save, "night": true, "coming": not night.van.is_empty()})
	app.came.emit("supplier")


## It is heard before it is seen. What to do with what it brings is said once in full.
func van(e: Dictionary) -> void:
	if e.on:
		coach.tip("van", Data.TIPS.van.text, Data.TIPS.van.secs)
	elif app.save.taught.has("boxes"):
		coach.notice(Data.TIPS.van.here, 6.0)
	else:
		coach.tip("boxes", Data.TIPS.boxes.text, Data.TIPS.boxes.secs)


# ------------------------------------------------------------- before opening time

## Back to the catalogue and the floor plan. The shop waits as it is.
func rearrange() -> void:
	if not running() or night.phase != "prep" or app.changing:
		return
	night.leave_as_it_is()
	app.prepared = night
	app.keep(true)
	app.go(DayMode.new(app))


## Standing at the clock with the card in hand.
func punched() -> void:
	if bot:
		night.clock_in()
		return
	app.ask("Clock in and begin night %d?" % app.save.night, "Begin shift", night.clock_in, false, "Keep preparing")


## The card is stamped and the shop is open. What was put on the shelves until now is worth keeping.
func opened() -> void:
	if not night.clerk.hands:
		app.keep(true)


# ------------------------------------------------------------- the last lamp

## What is being done to the clerk.
var kill: KillScene
var _by := ""
var _why := ""


## Somebody has had enough. They come over the counter, and the night begins again. The save is as it was this evening
## from the first moment on: whoever switches off now has lost nothing but the night.
func doom(e: Dictionary) -> void:
	if _over:
		return
	put_away()
	_over = true
	_by = e.by
	_why = e.why
	var s := app.save
	app.save = Daytime.rewind(s, app.before)
	app.keep(true)
	app.ui.hud.visible = false
	app.world.mark(null)
	app.sound.scene("doom")
	app.came.emit("doom")
	kill = KillScene.make(_by, app.world, e.g)
	kill.still = not app.settings.value("shake") or not app.settings.value("motion")
	kill.marked.connect(func(what: String) -> void: app.sound.kill(_by, what, app.director.focus_of_kill()))
	kill.said.connect(func(text: String, at: Vector3) -> void:
		if app.ui.hud.has_method("cry"):
			app.ui.hud.call("cry", text, at))
	kill.over.connect(_done_for)
	kill.play()


## Once is enough for everybody. Who has seen this one before may have it over with.
func seen_it() -> void:
	if kill and kill.t > 0.8 and app.save.taught.has("doom-" + _by):
		kill.skip()


func _done_for() -> void:
	if not app.save.taught.has("doom-" + _by):
		app.save.taught.append("doom-" + _by)
		app.keep(true)
	app.world.stage.cover(Color.BLACK, 0.35)
	await app.wait(0.6)
	if not on:
		return
	kill = null
	app.sound.scene("doomed")
	var d: Dictionary = Data.DOOM.get(_by, Data.DOOM.person)
	app.ui.open("doomed", {"by": _by, "night": app.save.night, "why": d.end, "tip": "%s %s" % [d.tip, Data.CANDLES[mini(app.save.again, Danger.CANDLES) - 1]], "slip": _why})
	app.came.emit("doomed")


# ------------------------------------------------------------- how it ends

## Morning: pay out, print the receipt, lock the door.
func close_up() -> void:
	put_away()
	var r := night.finish()
	_over = true
	var paid := Daytime.pay_back(app.save)
	app.poor = Daytime.top_up(app.save)
	app.keep(true)
	app.ui.hud.visible = false
	app.world.mark(null)
	app.sound.scene("dawn")
	app.world.lights_out()
	app.ui.open("receipt", {"result": r, "save": app.save, "met": _met(), "news": Daytime.news(app.save), "poor": app.poor, "paid_back": paid, "owed": app.save.owed})
	app.came.emit("receipt")


## Kinds of customer served for the first time tonight.
func _met() -> Array[String]:
	return app.save.met.filter(func(sp: String) -> bool: return sp != "person" and not _knew.has(sp))


## The last bus has been answered.
func finale(kind: String) -> void:
	_over = true
	app.finale(EndingMode.new(app, kind, night))
