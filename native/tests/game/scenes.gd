extends Node
## The moments the browser version was photographed in (docs/native/baseline), in the real program: one small picture of
## each, sixteen to a sheet. Moments that take a whole night to come up are set up by hand in the rules.
##
##   NS_LIMIT=600 python tools/native/gd.py shot res://tests/game/scenes.tscn --out x.png             all of them: x_1.png ...
##   python tools/native/gd.py shot res://tests/game/scenes.tscn --out x.png --only incident,dawn     some

const SMALL := Vector2i(640, 360)
const ByHand := preload("res://tests/game/by_hand.gd")
const EIGHT: Array[String] = ["moth", "reservoir", "beetroot", "pigeons", "frost", "statue", "fossil", "signal"]
const EVERY_SLIP: Array[String] = ["basics", "late", "empty", "crate", "wrong", "tube", "power", "strand", "ice", "look", "note-1"]

var k := ByHand.Kit.new()
var ears := ByHand.Ears.new()
var out := "user://tests/scenes.png"
var only: Array[String] = []
var n: Night
var _taken: Array[Image] = []
var _sheet := 1
var _count := 0
var _began := Time.get_ticks_msec()


func _ready() -> void:
	OS.add_logger(ears)
	var a := OS.get_cmdline_user_args()
	for i in a.size():
		match a[i]:
			"--out":
				out = a[i + 1]
			"--only":
				only.assign(a[i + 1].split(","))
	get_window().size = Vector2i(64, 64)
	k.tree = get_tree()
	k.now = "scenes"
	_go.call_deferred()


func _go() -> void:
	await k.start(["--night", "8", "--seed", "4", "--skill", "expert"])
	k._screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	k._screen.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	await k.in_mode("night")
	var all := {
		"regular": _regulars, "floor": _floors, "incident": _incidents, "dark": _dark, "stranded": _stranded, "helper": _helpers, "bus": _bus,
		"hands": _hands, "busy": _busy, "dawn": _dawn, "keepsake": _keepsakes, "last": _last, "slips": _slips, "day": _day,
		"title": _title,
	}
	for what: String in all:
		if not only or only.has(what):
			await all[what].call()
	_write()
	for f in k.failures:
		print("WRONG  ", f)
	for e in ears.heard.slice(0, 12):
		print("engine: ", e)
	print("%d pictures, %d checks, %d wrong, %d engine errors, %d s" % [_count, k.checks, k.failures.size(), ears.heard.size(), (Time.get_ticks_msec() - _began) / 1000])
	get_tree().quit()


# ------------------------------------------------------------- pictures

func snap(what: String) -> void:
	await RenderingServer.frame_post_draw
	var i: Image = k._screen.get_texture().get_image()
	i.convert(Image.FORMAT_RGB8)
	i.resize(SMALL.x, SMALL.y, Image.INTERPOLATE_BILINEAR)
	_taken.append(i)
	_count += 1
	print("%3d s  sheet %d, %2d  %s" % [(Time.get_ticks_msec() - _began) / 1000, _sheet, _taken.size(), what])
	if _taken.size() == 16:
		_write()


func _write() -> void:
	if not _taken:
		return
	var all := Image.create_empty(SMALL.x * 4, SMALL.y * ceili(_taken.size() / 4.0), false, Image.FORMAT_RGB8)
	for i in _taken.size():
		all.blit_rect(_taken[i], Rect2i(Vector2i.ZERO, SMALL), Vector2i(i % 4, i / 4) * SMALL)
	all.save_png("%s_%d.%s" % [out.get_basename(), _sheet, out.get_extension()])
	_taken.clear()
	_sheet += 1


# ------------------------------------------------------------- setting something up

## A night in a shop changed like this first.
func shop(night := 8, change := Callable(), open_floor := true) -> void:
	var s := Autoplay.catch_up(Shop.new_save(7), night, "expert", true)
	s.taught.assign(EVERY_SLIP)
	if open_floor:
		s.fixtures = s.fixtures.filter(func(f: Placed) -> bool: return f.z < 1 or f.x > 5)
		s.found.clear()
		s.trust.clear()
		s.met.clear()
	s.money = 120.0
	if change:
		change.call(s)
	k.app.save = s
	k.app.switches.fast = 1.0
	k.app.switches.luck = 4
	k.app.ui.clear()
	# Scenes of what happens at the counter: no getting ready first, and everybody says at once what they want.
	k.app.rules = Rules.old()
	k.app._enter(NightMode.new(k.app))
	n = k.app.mode.night
	n.save.taught.assign(EVERY_SLIP)
	await k.frames(4)


## Exactly these people on the first bus: species, need, line, seed.
func bring(pax: Array, dwell := 90.0) -> void:
	n.plan.resize(1)
	var them: Array[Routes.Passenger] = []
	for p: Array in pax:
		them.append(Routes.Passenger.new(p[0], p[1], p[2], p[3]))
	n.plan[0].pax = them
	n.plan[0].dwell = dwell
	n.tally.total = them.size()
	n.bus.wait = 0.1


func run(ok: Callable, what: String, secs := 90.0) -> bool:
	var m: NightMode = k.app.mode
	for i in int(secs * 60.0):
		if ok.call() or not m.running():
			break
		m._step()
		if m.running():
			m.coach.update(m.STEP)
		if i % 240 == 239:
			await k.frames(1)
	return k.check(ok.call(), what)


func skip(secs: float) -> void:
	var t := n.t + secs
	await run(func() -> bool: return n.t >= t, "%.1f s later" % secs, secs + 1.0)


func waiting(c := 1) -> Callable:
	return func() -> bool: return n.guests.filter(func(g: Guest) -> bool: return g.state == "waiting").size() >= c


func somebody(state: String) -> Guest:
	for g in n.guests:
		if g.state == state:
			return g
	return null


func clerk(x: float, z: float, heading := PI / 2.0, hands: Array[String] = []) -> void:
	k.stand(n, x, z, heading, hands)


func shine(x: float, z: float, r := 3.0, wet := 1.0) -> void:
	n.grime.splash(x, z, r, -1.0, wet, n.rng)


func foul(x: float, z: float, r := 3.0) -> void:
	n.grime.splash(x, z, r, 1.0, 0.0, n.rng)


## Nothing moves on in the shop from here, and what was on its way gets there.
func hold(pictures := 40) -> void:
	k.app.switches.fast = 0.0
	await k.frames(pictures)


func camera(x: float, y: float, z: float, view: float) -> void:
	k.app.director.frame()
	k.app.world.stage.go({"target": Vector3(x, y, z), "yaw": 28.0, "pitch": 35.0, "view": view}, 0.0)


static func _dress(s: Save) -> void:
	s.style.floor = "rosette"
	s.style.floor_pal = 0
	s.style.wall = "azulejo"
	s.style.wall_pal = 0
	s.style.counter = "#2f5f86"
	s.style.sign = "LAMPLIT"
	s.style.sign_color = "#1f5fa8"


# ------------------------------------------------------------- the moments

const ASKS := {
	"moth": ["freezing", "Bit cold tonight.", 11], "reservoir": ["hungry", "I could eat.", 12], "beetroot": ["hungry", "Something to eat, please.", 13],
	"pigeons": ["bored", "Two hours on that bus.", 14], "frost": ["sore", "Everything aches.", 15], "statue": ["freezing", "Can’t feel my feet.", 16],
	"fossil": ["hungry", "What’s good to eat here?", 17], "signal": ["bored", "I’ll need something for the ride.", 18],
}


func _one(sp: String, need := "", line := "?") -> Guest:
	bring([[sp, need if need else ASKS[sp][0], ASKS[sp][1] if line == "?" else line, ASKS[sp][2]]])
	await run(waiting(), "%s at the counter" % sp)
	await skip(1.4)
	var g := somebody("waiting")
	clerk(0.55, g.z)
	return g


func _regulars() -> void:
	for sp in EIGHT:
		await shop()
		var g := await _one(sp)
		shine(g.x + 0.7, g.z + 1.1, 2.6, 0.75)
		k.app.director.focus = {"target": Vector3(g.x + 0.55, 0.72, g.z + 0.75), "view": 5.3, "t": INF}
		k.app.ui.hud.looking = true
		await hold(60)
		await snap("regular " + sp)


func _floors() -> void:
	for how: String in ["dirty", "clean and dry", "clean and wet"]:
		await shop()
		var g := await _one("moth")
		n.grime.dry(999.0, 15.0)
		if how == "dirty":
			foul(g.x + 0.7, g.z + 1.0)
			foul(g.x + 2.0, g.z + 2.0)
		else:
			shine(g.x + 0.7, g.z + 1.0, 3.0, 1.0 if how == "clean and wet" else 0.0)
		camera(g.x + 0.55, 0.72, g.z + 0.75, 5.3)
		await hold()
		await snap("floor, " + how)
	for i in 4:
		var tier := i
		await shop(8, func(s: Save) -> void:
			s.up["floor"] = tier
			s.style.floor = ["lino", "checker", "terrazzo", "marble"][tier]
			s.style.floor_pal = 0)
		var g := await _one("reservoir")
		shine(g.x + 1.4, g.z + 1.0, 4.0, 0.2)
		camera(g.x + 0.55, 0.72, g.z + 0.75, 5.3)
		await hold()
		await snap("floor, step %d" % i)


func _incidents() -> void:
	for q: Array in [["moth", "hungry", "candles", 1.6], ["reservoir", "hungry", "fizz", 2.2], ["beetroot", "hungry", "pickles", 1.5], ["pigeons", "freezing", "fizz", 1.5],
			["frost", "freezing", "coffee", 1.0], ["statue", "freezing", "pickles", 0.5], ["fossil", "hungry", "glue", 1.1], ["signal", "sore", "water", 0.5]]:
		await shop()
		var g := await _one(q[0], q[1], "")
		shine(g.x + 0.7, g.z + 1.1, 3.0, 0.75)
		n.clerk.hands = [q[2]] as Array[String]
		n.offer(g)
		camera(g.x + 0.6, 0.72, g.z + 0.7, 6.4)
		# At its own speed, or what flies about would not have had time to.
		await k.app.wait(q[3])
		await hold(1)
		k.check(g.state == "acting", "%s makes a scene" % q[0])
		await snap("incident " + q[0])


func _dark() -> void:
	await shop()
	bring([["moth", "freezing", "Bit cold tonight.", 11], ["reservoir", "hungry", "I could eat.", 12]])
	await run(waiting(2), "two at the counter")
	for g in n.guests:
		shine(g.x + 0.7, g.z + 1.0, 3.0, 0.7)
	n._dark = 9.0
	await k.app.wait(1.6)
	k.under(n.power, 0.1, "the power is off")
	await hold(4)
	await snap("power cut")
	await shop()
	bring([["moth", "freezing", "Bit cold tonight.", 11], ["reservoir", "hungry", "I could eat.", 12]])
	await run(waiting(2), "two at the counter")
	for g in n.guests:
		shine(g.x + 0.7, g.z + 1.0, 3.0, 0.7)
	n.tubes[0] = 0.0
	n.tubes[1] = 0.0
	await k.app.wait(0.8)
	await hold(4)
	await snap("two tubes out")


func _stranded() -> void:
	await shop(8, func(s: Save) -> void:
		s.money = 500.0
		Daytime.place(s, "bench", 3, 7, 0))
	await _miss([["reservoir", "hungry", "I could eat.", 12]])
	await run(func() -> bool: var g := somebody("stranded"); return g != null and g.path.is_empty(), "sits down", 60.0)
	await skip(9.0)
	clerk(0.55, 4.5)
	var g := somebody("stranded")
	shine(g.x + 0.5, g.z + 0.9, 2.5, 0.8)
	await hold()
	await snap("stranded, on the bench: %s" % g.seat)


func _miss(pax: Array) -> void:
	bring(pax)
	# Another one a minute later with nobody on it, so that the night goes on.
	var next := Routes.BusPlan.new()
	next.route = n.plan[0].route
	next.dwell = 30.0
	next.gap = 60.0
	n.plan.append(next)
	await run(waiting(pax.size()), "at the counter")
	n.bus.left = 0.05
	await run(func() -> bool: return somebody("stranded") != null, "the bus is gone", 60.0)


func _helpers() -> void:
	for q: Array in [["reservoir", "fishflakes", "mops"], ["moth", "socks", "fills shelves"]]:
		await shop(8, Callable(), false)
		await _miss([[q[0], "hungry", "I could eat.", 12]])
		await skip(2.0)
		for r in n.slots:
			if r.state.product and r.kind == "rack":
				r.state.qty = 1
		var g := n.guests[0]
		n.clerk.hands = [q[1]] as Array[String]
		n.offer(g)
		clerk(0.55, 3.0)
		await run(func() -> bool: return g.state == "helping" and (g.chore.step == "do" and g.chore.t < 1.5 if q[0] == "reservoir" else g.got != "" and g.chore.step == "go" and g.path.size() < 3), "%s %s" % [q[0], q[2]], 60.0)
		shine(g.x + 0.5, g.z + 0.9, 2.5, 0.8)
		camera(minf(6.0, g.x + 0.4), 0.6, g.z + 0.6, 6.0)
		await k.app.wait(0.4)
		await hold(1)
		await snap("helper %s" % q[2])


func _bus() -> void:
	await shop(9, Callable(), false)
	n.bus.wait = 0.1
	await run(func() -> bool: return n.bus.phase == "coming" and n.bus.t > 2.1, "a bus comes in")
	camera(5.4, 0.9, -1.2, 9.0)
	await hold(8)
	await snap("a bus coming in")
	k.app.switches.fast = 1.0
	await run(func() -> bool: return n.guests.filter(func(g: Guest) -> bool: return g.state != "riding").size() >= 3, "three are off")
	await hold(8)
	await snap("doors open")


## What is in the hands, what the label says, a crate, the mop, a machine at work.
func _hands() -> void:
	await shop(8, func(s: Save) -> void: s.up["basket"] = 2, false)
	bring([["person", "hungry", "I could eat.", 5]])
	await run(waiting(), "at the counter")
	var racks := n.slots.filter(func(r: SlotRef) -> bool: return r.kind == "rack" and r.state.product != "")
	var at := n.frontage(racks[0], n.clerk.x, n.clerk.z)
	clerk(at[0], at[1], atan2(racks[0].x - at[0], racks[0].z - at[1]), ["socks", "bulb", "sandwich"])
	racks[0].state.qty = 3
	await k.app.wait(0.6)
	await snap("hands full at a shelf: %s" % n.clerk.target)
	n.clerk.hands = []
	n.interact({"kind": "stock"})
	await k.app.wait(0.6)
	await snap("a crate in both arms: %s" % n.clerk.crate)
	n.clerk.crate = 0
	clerk(3.4, 4.5, 0.4)
	k.app.controls.mop_on = true
	await k.app.wait(1.2)
	await snap("mopping")
	k.app.controls.mop_on = false


func _busy() -> void:
	await shop(14, func(s: Save) -> void:
		s.money = 9000.0
		_dress(s), false)
	bring([["moth", "bored", "Long ride ahead.", 11], ["reservoir", "hungry", "I could eat.", 12], ["pigeons", "freezing", "Cold one, isn’t it?", 14], ["fossil", "thirsty", "I’m parched.", 17],
		["statue", "sore", "Everything aches.", 16], ["frost", "sore", "Something hurts.", 15]])
	n.streak = 4
	n.clock = 25 * 60 + 50
	n.clerk.hands = ["hotdog", "socks", "bulb"] as Array[String]
	await run(func() -> bool: return n.guests.filter(func(g: Guest) -> bool: return g.state == "waiting").size() >= 3 and n.guests.filter(func(g: Guest) -> bool: return g.state == "browsing").size() >= 2, "a full shop", 60.0)
	clerk(0.55, 3.4, PI / 2.0, ["hotdog", "socks", "bulb"])
	for g in n.guests:
		shine(g.x + 0.6, g.z + 1.0, 1.9, 0.8)
	await hold()
	await snap("a late night")


func _dawn() -> void:
	await shop(9, Callable(), false)
	_to_dawn(12.0)
	n.grime.splash(4.0, 4.0, 7.0, -1.0, 0.3, n.rng)
	await k.app.wait(2.0)
	await snap("dawn")
	n.dawn = 0.2
	await k.app.wait(1.6)
	await snap("locking up behind the receipt")


func _to_dawn(left: float) -> void:
	n.guests.clear()
	n.bus.i = n.plan.size() - 1
	n.bus.phase = "away"
	n.phase = "dawn"
	n.dawn = left
	n.clock = 29 * 60 + 58


func _keepsakes() -> void:
	await shop(8, func(s: Save) -> void: s.trust["moth"] = 6.0)
	var g := await _one("moth", "hungry", "I could eat.")
	shine(g.x + 0.7, g.z + 1.1, 3.0, 0.75)
	n.clerk.hands = ["socks"] as Array[String]
	n.offer(g)
	await k.app.wait(1.1)
	await snap("the coat is off")
	await k.on_screen("keepsake", 5.0)
	await k.app.wait(1.2)
	await snap("the card")
	await shop(9, func(s: Save) -> void:
		s.found.assign(EIGHT.slice(0, 7))
		s.met.assign(EIGHT)
		s.trust["signal"] = 6.5)
	g = await _one("signal", "hungry", "I could eat.")
	shine(g.x + 0.7, g.z + 1.1, 3.0, 0.75)
	n.clerk.hands = ["batteries"] as Array[String]
	n.offer(g)
	await k.on_screen("keepsake", 5.0)
	await k.app.wait(1.2)
	await snap("the badge asks for a name")
	var card: UiKeepsake = k.app.ui.screen("keepsake")
	card._wheels.value = "BO"
	card._take()
	await k.app.wait(1.6)
	k.same(n.save.name, "BO", "the name is kept")
	n.guests.clear()
	clerk(2.4, 5.4, 0.5)
	shine(3.0, 6.3, 3.0, 0.8)
	camera(2.7, 0.5, 5.7, 5.0)
	await hold()
	await snap("somebody in the floor")


func _last() -> void:
	for how: String in ["stay", "board"]:
		await shop(14, func(s: Save) -> void:
			s.name = "Bo"
			s.ended = ""
			s.taught.append("last")
			s.found.assign(EIGHT), false)
		n.save.taught.append("last")
		_to_dawn(0.01)
		await run(func() -> bool: return n.phase == "last" and n.bus.phase == "coming", "one more bus", 60.0)
		# Seen to come in, or it would still say where the bus before it went.
		await k.wait_for(func() -> bool: return n.bus.phase == "open", "it stops", 10.0)
		n.grime.splash(4.0, 4.0, 7.0, -1.0, 0.5, n.rng)
		await k.app.wait(2.0)
		if how == "stay":
			await snap("not in service")
			clerk(4.4, -2.0, PI)
			await k.app.wait(1.8)
			await snap("outside")
			clerk(0.6, 3.0)
			await k.app.wait(1.2)
		n.interact({"kind": "stay"} if how == "stay" else {"kind": "board", "x": 4.4})
		await k.on_screen("lines", 20.0)
		var lines: UiLines = k.app.ui.screen("lines")
		for i in 5:
			await k.wait_for(func() -> bool: return lines.i >= i, "line %d" % (i + 1), 9.0)
			await k.app.wait(1.5)
			if i in ([0, 2, 4] if how == "stay" else [0, 3]):
				await snap("%s, line %d" % [how, i + 1])
			if i == 4 and how == "stay":
				for more in 2:
					await k.app.wait(0.35)
					await snap("somebody waves")
			if i < 4:
				await k.tap_key(KEY_ENTER)


## What the coach has said since the night began.
var _said: Array[String] = []
var _seen := 0


func _hear(t: String) -> void:
	if t:
		_said.append(t)


## The next thing the coach says, on the screen.
func _slip(what: String, secs := 60.0) -> void:
	if await run(func() -> bool: return _said.size() > _seen, "a slip about %s" % what, secs):
		await k.app.wait(0.5)
		k.check(k.app.mode.coach.text != "", "%s is still up" % what)
		await snap("%s: %s" % [what, _said[_seen]])
	_seen = _said.size()


## Everything the coach ever says, each brought about in the shop and not only reported.
func _slips() -> void:
	k.app.save = Shop.new_save(4)
	k.app.ui.clear()
	k.app.switches.luck = 4
	k.app.switches.fast = 1.0
	_said.clear()
	_seen = 0
	k.app._enter(NightMode.new(k.app))
	k.app.mode.coach.say.connect(_hear)
	n = k.app.mode.night
	await k.frames(6)
	while k.app.ui.is_open("note"):
		await k.tap_key(KEY_ENTER)
		await k.frames(12)
	await _slip("mop")
	n.tally.mopped = 2.0
	await _slip("mopped")
	await _slip("take")
	n.clerk.hands = ["sandwich"] as Array[String]
	await _slip("give")
	n.offer(somebody("waiting"))
	await _slip("easy")
	k.app.mode.bot = Bot.new(n, Bot.EXPERT, Rng.new(5))
	await run(func() -> bool: return n.guests.any(func(q: Guest) -> bool: return q.species == "moth" and q.state == "entering"), "the first moth", 200.0)
	k.app.mode.bot = null
	for x in 3:
		for z in 4:
			foul(2.0 + x * 1.5, 1.0 + z * 1.5, 1.4)
	_seen = _said.size()
	await _slip("look")
	var g := n.guests.filter(func(q: Guest) -> bool: return q.species == "moth")[0] as Guest
	clerk(0.55, g.z)
	shine(g.x + 0.7, g.z + 1.1, 3.0, 0.75)
	await k.app.wait(1.4)
	k.check(not k.app.director.focus.is_empty(), "the camera goes to the first moth")
	await snap("seen for the first time")
	await _slip("same")
	n.clerk.hands = [Data.SPECIES[g.species].wants[g.need].item] as Array[String]
	n.offer(g)
	await _slip("basics")
	var why := {
		"late": func() -> void:
			bring([["person", "hungry", "I could eat.", 5]])
			await run(waiting(), "waits")
			n.bus.left = 10.2
			await run(func() -> bool: return n.bus.honked, "hoots"),
		"empty": func() -> void:
			var r: SlotRef = n.slots.filter(func(q: SlotRef) -> bool: return q.kind == "rack" and q.state.product != "")[0]
			r.state.qty = 0
			n.interact({"kind": "slot", "ref": r}),
		"crate": func() -> void: n.interact({"kind": "stock"}),
		"wrong": func() -> void: await _offer("person", "hungry", "bulb"),
		"tube": func() -> void: await _offer("moth", "hungry", "candles"),
		"power": func() -> void: await _offer("signal", "bored", "water"),
		"ice": func() -> void: await _offer("frost", "sore", "coffee"),
		"strand": func() -> void: await _miss([["person", "hungry", "I could eat.", 5]]),
	}
	for id: String in why:
		await shop(8, Callable(), false)
		n.save.taught.erase(id)
		k.app.mode.coach.say.connect(_hear)
		await why[id].call()
		await _slip(id, 8.0)


func _offer(sp: String, need: String, item: String) -> void:
	bring([[sp, need, "I could eat.", 5]])
	await run(waiting(), "at the counter")
	n.clerk.hands = [item] as Array[String]
	n.offer(somebody("waiting"))


func _day() -> void:
	k.app.save = Autoplay.catch_up(Shop.new_save(7), 3, "expert", false)
	k.app.ui.clear()
	k.app.switches.fast = 1.0
	k.app._enter(DayMode.new(k.app))
	await k.frames(20)
	while k.app.ui.is_open("note"):
		await k.tap_key(KEY_ENTER)
		await k.frames(12)
	await k.app.wait(0.8)
	await snap("before night 3")
	k.app.save.money = 400.0
	var day: UiDay = k.app.ui.screen("day")
	day.refresh({})
	day.act("buy", {"kind": "rack"})
	await k.app.wait(0.6)
	await snap("a new one in hand")
	k.app.mode._to(4, 0)
	await k.app.wait(0.4)
	await snap("and in front of the door")


func _title() -> void:
	var place := k.clean()
	SaveIo.dir = place
	var s := Autoplay.catch_up(Shop.new_save(7), 14, "expert", false)
	_dress(s)
	SaveIo.write(1, s, 300.0)
	await k.start(["--title", "--saves", place])
	k._screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	k._screen.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	await k.on_screen("title")
	await k.app.wait(3.0)
	await snap("the title, with a shop of one's own")
