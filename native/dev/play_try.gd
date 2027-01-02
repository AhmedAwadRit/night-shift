extends Node
# The running game itself, led to one moment and photographed there. For looking at, not for checking.
#
#   python tools/native/gd.py shot res://dev/play_try.tscn --what talk,coffee,you --out play.png [--size 1920x1080]
#
# talk: somebody with a story at the counter, until they have had their say. coffee: a coffee made by hand.
# arrange, you: the shop between nights.

const Kit := preload("res://tests/game/kit.gd")

var kit := Kit.new()
var out := "play.png"
var shots := 0
var size := Vector2i(1920, 1080)


func _init() -> void:
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var of := func(k: String, d: String) -> String: return a[a.find(k) + 1] if a.has(k) else d
	get_window().size = Vector2i(64, 64)
	out = of.call("--out", out)
	var wh: PackedStringArray = of.call("--size", "1920x1080").split("x")
	size = Vector2i(int(wh[0]), int(wh[1]))
	kit.tree = get_tree()
	_all.call_deferred(of.call("--what", "talk").split(","))


func _all(what: PackedStringArray) -> void:
	await get_tree().process_frame
	for w in what:
		await call("_" + w)
		await kit.sweep()
	print("%d pictures" % shots)
	OS.kill(OS.get_process_id()) if OS.has_environment("NS_KILL") else get_tree().quit()


func _snap(wait := 0.0) -> void:
	await get_tree().create_timer(wait, true, false, true).timeout
	kit._screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	await kit.frames(3)
	await RenderingServer.frame_post_draw
	kit._screen.get_texture().get_image().save_png("%s_%d.png" % [out.get_basename(), shots])
	shots += 1


func _talk() -> void:
	var app: App = await kit.start(["--night", "4", "--seed", "4", "--skill", "expert"], size)
	await kit.in_mode("night")
	app.mode.ropes(false)
	var n: Night = app.mode.night
	n.clock_in()
	var bot := Bot.new(n, Bot.EXPERT, Rng.new(3))
	app.switches.fast = 6.0
	app.mode.bot = bot
	# The bot looks after the shop until somebody with something to say is at the counter.
	await kit.wait_for(func() -> bool:
		if n.guests.any(func(g: Guest) -> bool: return g.folk and g.state == "waiting"):
			app.mode.bot = null
			return true
		return false, "somebody with a story", 120.0)
	app.switches.fast = 1.0
	await _snap(0.5)
	for g in n.guests:
		if g.folk:
			n.walk_to(0.0, 0.0, {"kind": "guest", "guest": g})
	await kit.on_screen("talk", 20.0)
	await _snap(1.2)
	for i in 9:
		if not app.ui.is_open("talk"):
			break
		await kit.tap_key(KEY_E)
		await get_tree().create_timer(0.15).timeout
		if app.ui.is_open("talk"):
			await kit.tap_key(KEY_E)
			await get_tree().create_timer(0.5).timeout
		if i in [1, 3]:
			await _snap(0.5)
	await _snap(1.0)


func _coffee() -> void:
	var t: Object = load("res://tests/game/test_handmade.gd").new()
	t.tree = get_tree()
	var was := kit
	var n: Night = await t._at_the_machine()
	kit = t
	t._screen.size = size
	t._screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	await _snap(1.5)
	var s: PrepScreen = t.app.ui.screen("prep")
	var end := Time.get_ticks_msec() + 60000
	var steps := 0
	var last := ""
	while t.app.ui.is_open("prep") and is_instance_valid(s) and Time.get_ticks_msec() < end:
		if s._down:
			if not s.prep.held or s.prep.next() != s.prep.held and s.prep.level() > 0.5:
				t.key(KEY_E, false)
		elif s.at == s.prep.next():
			t.key(KEY_E)
			await t.frames(1)
			if not is_instance_valid(s) or not s.prep.held:
				t.key(KEY_E, false)
		elif s.prep.next():
			await t.tap_key(KEY_D)
		await t.frames(1)
		if is_instance_valid(s) and s.prep.next() != last:
			last = s.prep.next()
			steps += 1
			if steps in [3, 5]:
				await _snap(0.0)
	t.key(KEY_E, false)
	await _snap(1.2)
	await t.sweep()
	kit = was


## Between nights: every page of it, and the clerk in front of the mirror.
func _arrange() -> void:
	await kit.start(["--day", "6", "--seed", "4", "--skill", "expert", "--set", "hints=false"], size)
	await kit.in_mode("day")
	var s := kit.app.save
	s.money = 900.0
	await kit.read_all()
	var p: UiDay = kit.app.ui.screen("day")
	p._go_tab("look")
	for h: Array in [["poster_0", "reservoir"], ["poster_1", "pigeons"], ["poster_2", "n2"], ["clock", "flip"], ["counter", "radio"], ["window", "neon_open"]]:
		kit.app.mode.heard("day", "hang", {"hook": h[0], "id": h[1]})
	await _snap(0.5)
	p._open_drawer("hook.poster_0")
	await _snap(0.3)
	p._go_tab("fittings")
	kit.app.mode.heard("day", "store", {"uid": 4})
	kit.app.mode.heard("day", "buy", {"kind": "rug"})
	kit.app.mode.heard("day", "place", {})
	await _snap(0.3)
	# And the same shop at night, from nearer.
	for h: Array in [["clock", "station"], ["counter", "lamp_small"], ["window", "neon_moon"]]:
		kit.app.mode.heard("day", "hang", {"hook": h[0], "id": h[1]})
	kit.app.go(NightMode.new(kit.app, false))
	await _snap(2.5)


func _you() -> void:
	await kit.start(["--day", "6", "--seed", "4", "--skill", "expert"], size)
	await kit.in_mode("day")
	kit.app.save.money = 400.0
	await kit.read_all()
	var p: UiDay = kit.app.ui.screen("day")
	p._go_tab("you")
	await _snap(1.5)
	p._open_drawer("part.hair")
	kit.app.mode.heard("day", "style", {"apron": "#2f6fc0"})
	kit.app.mode.heard("day", "spin", {})
	await _snap(1.2)
	# The same as a woman, with everything that has been handed back over it.
	p.act("wear", {"part": "body", "id": "woman"})
	p._go_tab("you")
	await _snap(1.2)
	p._open_drawer("part.body")
	await _snap(0.4)
	for sp: String in ["moth", "reservoir", "beetroot", "pigeons", "frost", "statue", "fossil"]:
		kit.app.world.clerk.add_keepsake(sp)
	kit.app.world.clerk.change(kit.app.save.look, "#2f6fc0")
	await _snap(1.0)


## The road, with the whole board, and a receipt with everything on it.
func _paper() -> void:
	await kit.start(["--day", "6", "--seed", "4", "--skill", "expert"], size)
	await kit.in_mode("day")
	var s := kit.app.save
	s.finite = true
	var d := UiShopStandIn.result(6)
	var t: Tally = d.result.tally
	t.cost = 31.4
	t.waste = 3.5
	t.van = 5.0
	t.botched = 1
	t.lost = 6.5
	kit.app.ui.open("receipt", {"result": d.result, "save": s, "met": ["moth", "statue"], "news": Daytime.news(s)})
	kit.app.ui.screen("receipt").press("act")
	await _snap(0.6)
	kit.app.go(TitleMode.new(kit.app))
	await _snap(3.0)


## The notes, every page of them, for somebody who has been at it for a while.
func _notes() -> void:
	await kit.start(["--day", "9", "--seed", "4", "--skill", "expert"], size)
	await kit.in_mode("day")
	var s := kit.app.save
	s.folk = {
		"oldman": {"visits": 2, "last": 7, "flags": ["saw", "refused", "towed"], "next": 10, "visit": "hook", "seen": true},
		"headland": {"visits": 3, "last": 8, "flags": ["sign", "asked", "milk"], "next": 11, "visit": "ships"},
		"biscuit": {"visits": 1, "last": 5, "flags": [], "next": 8, "visit": "again", "seen": true},
		"ditto": {"visits": 2, "last": 8, "flags": ["trick", "heard"], "done": true, "seen": true},
		"moth": {"visits": 4, "last": 8},
	}
	s.taught.append_array(["mail-card", "mail-tea", "made-coffee", "made-hotdog"])
	for i in 6:
		if kit.app.ui.is_open("note"):
			kit.app.ui.screen("note").act("done")
			await kit.frames(3)
	kit.app.ui.open("who", {"save": s, "start": "moth"})
	await _snap(0.5)
	kit.app.ui.stack.key("next")
	await _snap(0.5)
	kit.app.ui.stack.key("left")
	kit.app.ui.stack.key("left")
	await _snap(0.5)
	kit.app.ui.stack.key("next")
	await _snap(0.5)


## A sandwich counter in the shop: on the list before it is bought, standing there, somebody asking, one being made, two
## left over under the glass, and the page of the notebook.
func _sandwich() -> void:
	var app: App = await kit.start(["--night", "4", "--seed", "4", "--skill", "expert"], size)
	await kit.in_mode("night")
	app.mode.ropes(false)
	app.save.money += 300.0
	Daytime.buy_fixture(app.save, "deli")
	app.go(load("res://game/modes/night.gd").new(app))
	await kit.frames(4)
	await kit.in_mode("night")
	app.mode.ropes(false)
	app.ui.clear()
	var n: Night = app.mode.night
	var deli: SlotRef = n.slots.filter(func(r: SlotRef) -> bool: return r.kind == "deli")[0]
	n.clock_in()
	n.visits.clear()
	var g := Guest.new()
	g.id = 901
	g.species = "person"
	g.need = "hungry"
	g.state = "waiting"
	g.x = 2.6
	g.z = 1.5
	g.order = {"bread": "brown", "in": ["cheese", "pickle"], "crusts": true}
	g.order_for = "sandwich"
	g.ordered = true
	g.says = Guest.Says.new(SandwichPrep.said(g.order), "note")
	n.guests.append(g)
	n.walk_to(0.0, 0.0, {"kind": "slot", "ref": deli})
	n.clerk.then = null
	await kit.wait_for(func() -> bool: return not n.clerk.path, "there", 20.0)
	await _snap(0.6)
	n.interact({"kind": "slot", "ref": deli})
	await kit.on_screen("prep", 10.0)
	await _snap(1.2)
	var s: PrepScreen = app.ui.screen("prep")
	for i in 30:
		if not app.ui.is_open("prep") or not is_instance_valid(s):
			break
		if s.prep.next():
			s.at = s.prep.next()
		await kit.tap_key(KEY_E)
		await kit.frames(20)
	await kit.wait_for(func() -> bool: return not app.ui.is_open("prep"), "made", 5.0)
	deli.state.qty = 2
	for i in 2:
		n._standing.get_or_add(deli, []).append({"id": "sandwich", "how": Handmade.rightly("sandwich", g.order)})
	app.world.stock()
	await _snap(0.5)
	await _snap(0.6)


## The telephone on the second night: pointed out before opening, its first ring, between two rings, the third, and
## with the clerk at the far end of the shop.
func _phone() -> void:
	await kit.start(["--night", "2", "--seed", "4"], size)
	var app := kit.app
	await kit.in_mode("night")
	await kit.read_all()
	var n: Night = app.mode.night
	await kit.wait_for(func() -> bool: return app.ui.hud.way.visible and app.mode.coach.text == app.mode.coach._phone("here"), "pointed out", 20.0)
	await _snap(0.6)
	n.clock_in()
	n.clerk.x = 5.6
	n.clerk.z = 3.2
	await kit.frames(5)
	n.house._at.clear()
	n.house._ring(1)
	n.house._t = House.RING
	for i in 4:
		await _snap(0.09)
	await _snap(0.9)
	await kit.wait_for(func() -> bool: return n.house.ringing == 3, "the third", 20.0)
	n.clerk.x = 0.62
	n.clerk.z = n.dm.counter + 0.4
	await _snap(0.35)
	n.interact({"kind": "phone"})
	await _snap(0.5)


## Odete's notes on the third night: nobody of that kind has been served yet, the bus is in, and it goes on while they are
## read. Then the right thing, quickly, and the right change, and a first wrong guess.
func _odete() -> void:
	await kit.start(["--night", "3", "--seed", "4"], size)
	var app := kit.app
	await kit.in_mode("night")
	await kit.read_all()
	app.mode.ropes(false)
	var n: Night = app.mode.night
	for t: String in ["basics", "look", "phone-here", "pays", "list", "lamp", "late", "change"]:
		n.save.taught.append(t)
	n.save.met.assign(["person"])
	n.save.learned.assign(["person.hungry"])
	n.clock_in()
	await kit.wait_for(func() -> bool:
		n.bus.wait = minf(n.bus.wait, 1.0)
		return n.guests.any(func(g: Guest) -> bool: return g.state == "waiting" and g.ready and g.bus >= 0), "somebody at the counter", 40.0)
	for g in n.guests:
		if g.ready:
			n._ask(g)
	var was := n.bus.left
	app.mode.read()
	await _snap(1.0)
	print("read for a second: %.1f s less" % (was - n.bus.left))
	app.ui.screen("who").hand_on("reservoir")
	await _snap(0.3)
	app.ui.screen("who")._turn("tonight")
	await _snap(0.3)
	app.ui.close("who")
	var g: Guest = n.guests.filter(func(q: Guest) -> bool: return q.state == "waiting")[0]
	g.also.clear()
	n.clerk.x = 0.6
	n.clerk.z = g.z
	n.clerk.hands.assign([g.want().item])
	n.bus.left -= 12.0
	n.offer(g)
	await _snap(0.5)
	if g.state == "paying":
		n.settle(g, g.bill.due)
		await _snap(0.5)
	await _snap(4.0)
	var b := Guest.new()
	b.id = 950
	b.species = "reservoir"
	b.need = "hungry"
	b.line = "I could eat."
	b.bus = -1
	b.patience = 90.0
	b.state = "waiting"
	b.spot = 2
	b.x = Shop.SPOT_X
	b.z = Shop.spot_z(2, n.dm)
	b.says = Guest.Says.new(b.line, "ask")
	n.guests.append(b)
	n.clerk.hands.assign(["sandwich"])
	n.offer(b)
	await _snap(0.5)


## The edges of the room: mopping against the east wall, the south one and the north one, the pavement beside the shop,
## and the fuse box by the stockroom's door.
## The ropes: a shelf that has run out, what the keys do at one, and how to put something back.
func _ropes() -> void:
	await kit.start(["--night", "1", "--seed", "4"], size)
	var app := kit.app
	await kit.in_mode("night")
	await kit.read_all()
	var n: Night = app.mode.night
	var l: Lessons = app.mode.coach.lessons
	await _snap(1.0)
	var at := func(id: String) -> void:
		var r: SlotRef = n.slots.filter(func(q: SlotRef) -> bool: return q.state.product == id)[0]
		n.clerk.x = r.x
		n.clerk.z = r.z + 0.95
		n.clerk.heading = PI
	l._begin("goods")
	at.call("socks")
	await _snap(0.8)
	while l.stage == "goods" and l._steps[l._i].say != "take":
		l._next()
	await kit.tap_key(KEY_E)
	await _snap(1.2)
	await kit.tap_key(KEY_E)
	await kit.frames(20)
	print("hands after E twice: ", n.clerk.hands, ", stage ", l.stage)
	l._begin("stock")
	n.clerk.x = 3.4
	await _snap(1.0)
	at.call("newspaper")
	await _snap(3.0)


## The parts of the first evening that need a close look: the coffee, the order and the van, the floor and the lamps.
func _lessons() -> void:
	await kit.start(["--night", "1", "--seed", "4"], size)
	var app := kit.app
	await kit.in_mode("night")
	await kit.read_all()
	var n: Night = app.mode.night
	var l: Lessons = app.mode.coach.lessons
	await kit.frames(20)
	n.mop_at = PackedFloat64Array()
	l._begin("making")
	n.clerk.x = 0.6
	n.clerk.z = 1.9
	await _snap(1.0)
	var at: SlotRef = n.slots.filter(func(q: SlotRef) -> bool: return q.state.product == "coffee")[0]
	n._use_machine(at)
	await kit.on_screen("prep")
	await _snap(1.4)
	app.ui.screen("prep").act("done", Handmade.rightly("coffee", n.bench.order))
	await _snap(1.0)
	l._begin("order")
	await _snap(1.0)
	app.mode.order()
	await _snap(1.0)
	app.ui.screen("supplier").act("order", {"cart": {"crisps": 1}})
	app.ui.close("supplier")
	await _snap(1.0)
	await kit.wait_for(func() -> bool: return n.porter.phase == "in", "the driver", 30.0)
	await _snap(0.5)
	await kit.wait_for(func() -> bool: return not n.van, "the box", 30.0)
	await _snap(1.4)
	l._begin("floor")
	while l._steps[l._i].say != "front":
		l._next()
	await _snap(0.8)
	l._next()
	await _snap(0.8)
	l._begin("lamps")
	await _snap(1.8)
	l._next()
	await _snap(1.6)
	l._next()
	l._next()
	await _snap(1.6)


## The second night: the microwave, somebody who wants it hot, and the list on its door.
func _hot() -> void:
	await kit.start(["--night", "2", "--seed", "4"], size)
	await kit.in_mode("night")
	await kit.read_all()
	var app := kit.app
	var n: Night = app.mode.night
	await _snap(3.0)
	n.clock_in()
	n.visits.clear()
	n.bus.wait = 900.0
	var g := Guest.new()
	g.id = 901
	g.species = "person"
	g.need = "hungry"
	g.line = "I could eat something."
	g.bus = -1
	g.patience = 900.0
	g.state = "waiting"
	g.spot = 2
	g.seed = 5
	g.x = Shop.SPOT_X
	g.z = Shop.spot_z(2, n.dm)
	n.spots[2] = g
	n.guests.append(g)
	Warmth.plan(n, g)
	app.mode.coach.text = ""
	n._ask(g)
	n.clerk.x = 0.62
	n.clerk.z = 4.5
	n.clerk.heading = PI / 2.0
	n.clerk.hands.append("sandwich")
	await _snap(1.6)
	n.interact(n.clerk.target)
	await kit.on_screen("prep")
	await _snap(1.2)
	var s: PrepScreen = app.ui.screen("prep")
	for id: String in ["in", "half", "power", "start"]:
		s.prep.press(id)
		await _snap(1.0 if id != "start" else 1.6)
	await kit.wait_for(func() -> bool: return not s.prep.made.on, "done", 20.0)
	await _snap(0.7)
	s.prep.press("take")
	await _snap(1.4)
	n.interact({"kind": "guest", "guest": g})
	await _snap(1.0)


## The wall behind the counter and the counter's far end, close up.
func _wall() -> void:
	await kit.start(["--night", "5", "--seed", "4", "--set", "hints=false"], size)
	await kit.in_mode("night")
	await kit.read_all()
	var app := kit.app
	var d: int = Shop.dims(app.save).d
	app.director.work_at({target = Vector3(0.5, 1.0, d - 2.4), yaw = 70.0, pitch = 25.0, view = 2.6})
	await _snap(1.4)
	app.director.work_at({target = Vector3(1.2, 1.0, d - 2.4), yaw = 28.0, pitch = 40.0, view = 2.4})
	await _snap(1.4)


## A new game from the title: who it is to be, and the first note after it.
func _start() -> void:
	await kit.start(["--title", "--saves", kit.clean()], size)
	var app := kit.app
	await kit.on_screen("title")
	await _snap(2.5)
	app.ui.screen("title").act("new")
	await kit.in_mode("night")
	await _snap(1.0)
	var s: UiStart = app.ui.screen("start")
	for what: Array in [["wear", {"part": "body", "id": "woman"}], ["dye", {"part": "hair", "colour": "#b5562a"}], ["wear", {"part": "hair", "id": "tail"}]]:
		var was := Time.get_ticks_usec()
		s.act(what[0], what[1])
		print(what, " ", (Time.get_ticks_usec() - was) / 1000, " ms")
		if what[1].part == "hair" and what[0] == "wear":
			s.act("spin", {"by": 2.2})
		await kit.frames(4)
		s.hand_on("b.woman")
		await _snap(1.2)
		await _snap(0.5)
	s.act("done")
	await _snap(1.2)
	app.ui.screen("note").act("done")
	await _snap(1.2)


## Him and her side by side on the shop floor, from the front, as the game sees them, and from behind.
func _pair() -> void:
	await kit.start(["--night", "4", "--seed", "4"], size)
	var app := kit.app
	await kit.in_mode("night")
	await kit.read_all()
	app.ui.hud.visible = false
	var looks: Array[Dictionary] = [
		{"hat": "none"}, {"body": "woman", "hat": "none"}, {"body": "woman", "hat": "none", "hair": "bob", "face": "lashes"},
		{"body": "woman", "hair": "tail", "face": "lashes", "hair_colour": "#b5562a"}, {"body": "woman", "hat": "none", "hair": "bun", "face": "lashes", "skin_colour": "#8d5a3c", "hair_colour": "#25211f", "apron": "waist"},
	]
	var all: Array[Body] = []
	for i in looks.size():
		var b := Body.make("clerk")
		app.world.stage.world.add_child(b)
		b.position = Vector3(3.0 + i * 0.75, 0, 5.2 - i * 0.55)
		ClerkView.wear(b, looks[i], Data.APRONS[0])
		b.loop("idle")
		all.append(b)
	var yaw := deg_to_rad(Director.YAW)
	app.director.focus = {"target": Vector3(4.5, 0.8, 4.1), "pose": {"target": Vector3(4.5, 0.8, 4.1), "yaw": Director.YAW, "pitch": 12.0, "view": 2.6}, "t": INF}
	for turn: float in [0.0, 50.0, 90.0, 180.0]:
		for b in all:
			b.turn_to(yaw + deg_to_rad(turn), true)
		await _snap(0.8)
	app.director.focus = {}
	await _snap(0.9)


## The calculator on the counter, in each size of the shop, and beside the till on the screen.
func _sums() -> void:
	for room: int in [0, 2]:
		await kit.start(["--night", "4", "--seed", "4"], size)
		var app := kit.app
		await kit.in_mode("night")
		await kit.read_all()
		app.mode.ropes(false)
		var n: Night = app.mode.night
		n.save.up["calculator"] = 1
		n.save.up["room"] = room
		app.world.set_save(n.save)
		n.clerk.x = 0.6
		n.clerk.z = 2.0
		await _snap(0.8)


## The larger shops: the mop in the far corner, held by her, the pavement beside them and the stock door.
func _rooms() -> void:
	for room: int in [1, 2]:
		await kit.start(["--night", "9", "--seed", "4"], size)
		var app := kit.app
		await kit.in_mode("night")
		await kit.read_all()
		app.mode.ropes(false)
		app.save.up["room"] = room
		Wardrobe.wear(app.save, "body", "woman")
		app.go(NightMode.new(app))
		await kit.frames(20)
		await kit.in_mode("night")
		await kit.read_all()
		var n: Night = app.mode.night
		n.mop_at = []
		n.clerk.x = n.dm.w - 0.5
		n.clerk.z = n.dm.d - 2.2
		await kit.frames(4)
		kit.key(KEY_SPACE)
		kit.key(KEY_D)
		await get_tree().create_timer(1.1).timeout
		await _snap(0.2)
		print("%d x %d, mop head at " % [n.dm.w, n.dm.d], app.world.clerk.body.mop_head().snapped(Vector3.ONE * 0.01))
		kit.key(KEY_D, false)
		kit.key(KEY_SPACE, false)


func _edges() -> void:
	await kit.start(["--night", "2", "--seed", "4"], size)
	var app := kit.app
	await kit.in_mode("night")
	await kit.read_all()
	app.mode.ropes(false)
	var n: Night = app.mode.night
	n.mop_at = []
	for at: Array in [[n.dm.w - 0.5, 2.6, KEY_D], [6.5, n.dm.d - 0.5, KEY_S], [5.5, 0.6, KEY_W]]:
		n.clerk.x = at[0]
		n.clerk.z = at[1]
		await kit.frames(4)
		kit.key(KEY_SPACE)
		kit.key(at[2])
		await get_tree().create_timer(0.9).timeout
		for i in 2:
			await _snap(0.21)
			print("mop head at ", app.world.clerk.body.mop_head().snapped(Vector3.ONE * 0.01), " clerk ", Vector2(n.clerk.x, n.clerk.z).snapped(Vector2.ONE * 0.01))
		kit.key(at[2], false)
		kit.key(KEY_SPACE, false)
		await kit.frames(3)


## The wholesaler's van: coming, boxes carried in, set down, and the same shop by day with the boxes still about.
func _van() -> void:
	await kit.start(["--night", "3", "--seed", "4", "--skill", "expert", "--set", "hints=false"], size)
	await kit.in_mode("night")
	await kit.read_all()
	var n: Night = kit.app.mode.night
	kit.app.save.money = 90.0
	n.send_van({"water": 1, "socks": 1, "crisps": 2})
	for what: String in ["comes", "out", "loads", "in", "sets", "back", "goes"]:
		await kit.wait_for(func() -> bool: return n.porter.phase == what and (what != "comes" or n.porter.way() > 0.6) and (what != "in" or n.porter.z > -0.6) and (what != "sets" or n.porter.t > 0.2), what, 20.0)
		await _snap(0.0)
	await kit.wait_for(func() -> bool: return n.van.is_empty(), "all of it", 20.0)
	await _snap(0.6)
	kit.app.mode.rearrange()
	await kit.in_mode("day")
	await _snap(1.0)


## The second evening as a new player has it: what is missing, a fridge, what could stand there, the supplier, themselves.
func _shop() -> void:
	await kit.start(["--day", "2", "--seed", "4", "--skill", "expert"], size)
	await kit.in_mode("day")
	await kit.read_all()
	await _snap(0.8)
	var p: UiDay = kit.app.ui.screen("day")
	var s := kit.app.save
	var fridge: SlotRef = Shop.all_slots(s).filter(func(r: SlotRef) -> bool: return r.state.product == "sandwich")[0]
	p.sel = {"uid": fridge.uid, "index": fridge.index}
	p._make()
	await _snap(0.5)
	p.sel = {"uid": fridge.uid, "index": fridge.index, "swap": true}
	p._make()
	await _snap(0.5)
	p._tour._go("sell")
	p.sel = {"uid": fridge.uid, "index": fridge.index}
	p._make()
	await _snap(0.8)
	p._go_tab("shelves")
	p._tour._go("order")
	await _snap(0.8)
	p._tour.stop()
	kit.app.mode.heard("day", "order", {})
	await _snap(0.8)
	kit.app.ui.close("supplier")
	p._go_tab("you")
	await _snap(1.6)
	# Sandwiches are out nowhere, and water is out twice.
	p._go_tab("shelves")
	Shop.assign(s, fridge, "water")
	s.stock.erase("sandwich")
	p.refresh({})
	await _snap(0.5)
