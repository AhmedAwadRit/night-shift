extends Node
# Sound. Everything anybody can hear goes through here. It is an autoload, so from anywhere:
#
#   Sound.play("till_open", at)               once. `at` is where: a Vector3, a Node3D, a guest, a
#                                             shelf place, or nothing for the middle of the shop
#   Sound.play("fall", at, {gain = 0.6})      also pitch (1 as it is), delay (seconds), fade (in)
#   var hum = Sound.loop("coffee_brew", node) goes on until told to stop, or until the node is gone
#   Sound.stop(hum)                           or Sound.stop("coffee_brew"), or Sound.stop(node)
#   Sound.has("…"), Sound.names(), Sound.endless("…"), Sound.seconds("…")
#                                             what there is. docs/native/AUDIO_DESIGN.md lists them all
#
# WHAT THE RULES SAY
#   Sound.event(ev)                           one of Night.events: plays all that belongs to it, voices too
#   Sound.follow(night, {door = 0.4, dawn = 0})
#                                             every frame while a night runs. Listens for footsteps, the
#                                             mop, machines, the bus, the rain at the door and the band.
#                                             `door` 0 shut to 1 open, `dawn` 0 to 1; leave them out
#                                             and they are worked out as the browser version did. Also `hung`,
#                                             what hangs where (Save.hung), and `curtain`, true while it is parted
#   Sound.follow(null, {dawn = 1})            between nights, if there is a door or a sky to tell of
#   body.mark.connect(func(m: String) -> void: Sound.mark(m, guest))
#                                             moments in a movement: beep, key, drawer, shut, pocket,
#                                             shuffle, step_l, step_r. Steps and the till come by themselves
#                                             unless Sound.feet_by_mark, Sound.till_by_mark are true
#
# SCENES AND THE RADIO
#   Sound.scene("night", 3, false)            title, night, dawn, day or ending; which night; jukebox?
#   Sound.radio.dip(0.12, 4)                  quiet for four seconds
#   Sound.radio.drag(1, 2.4)                  the tape sags
#   Sound.radio.power(false)                  winds down; true winds up again
#   Sound.radio.skip()                        next tune
#   Sound.radio.scene("")                     silence
#                                             All but skip() happen by themselves through event() and follow()
#   Sound.radio.own(true)                     the clerk mops and a Signal is in the shop: the radio slips onto
#                                             the clerk's own song. Only works once the floor has shown who it is
#
# PEOPLE AND GOODS
#   Sound.voice("moth", "Is it wool?", guest, "upset")     plain, happy or upset
#   Sound.mouth(guest) -> 0 to 1              how far open their mouth is now
#   Sound.speak(guest, "Is it wool?")         the same, in the voice that is theirs: the people with a story
#                                             of their own have one each
#   Sound.knock(guest, Morse.beats("TEA"), 0.35)   Morse on the counter, exactly in time. [] leaves off
#   Sound.goods("pick", "socks", at)          pick, put or give, for any product
#   Sound.making(prep, at)                    a coffee or a hot dog made by hand: follows the Prep by itself
#   Sound.step("moth", at, "lino")            street, lino, tile, wet or ice. follow() does this
#
# THE DESK
#   Sound.volumes({master = 0.8, music = 0.7, ambience = 0.7, effects = 0.9, voices = 0.8, interface = 0.8})
#                                             any of them, 0 to 1. "sfx" is effects too
#   Sound.pause(true)                         a sheet lies on top of the shop: all but menus go behind a wall
#   Sound.hush(true)                          the window is away: everything holds still
#   Sound.hold(3)                             the machines stop for a moment. Nothing else says "listen" as well
#   Sound.where = stage.to_screen             tells left from right. Without it, the ordinary view
#
# Names with a dash, and the browser version's own names, work as well: "bus-in", "putback".

## What is heard of the last thing that happens to the clerk, moment by moment (view/kills/).
const KILLS := {
	"lamps": [["tube_flicker"]], "split": [["kill_split"]], "apron": [["cloth", {"delay": 0.1}]], "lamp": [["tube_off"]], "dark": [["power_off"]], "blink": [["tube_off", {"gain": 0.6}]],
	"wings": [["kill_wings"]], "land": [["kill_fall"]], "fold": [["kill_wings", {"pitch": 0.7, "gain": 0.7}]], "bite": [["kill_bite"]], "drink": [["kill_drink"]], "full": [["kill_gulp"]], "bone": [["kill_crunch"]],
	"moth_open": [["kill_split", {"pitch": 1.2}]], "open": [["kill_split", {"pitch": 0.8}]],
	"flood": [["kill_flood"]], "under": [["kill_under"]], "alan": [["kill_under", {"pitch": 0.7}]], "reservoir_drain": [["drain_away", {"pitch": 0.7, "gain": 1.6}]], "shoes": [["kill_drip"], ["kill_drip", {"delay": 0.4, "pitch": 0.9}]],
	"dig": [["kill_roots", {"pitch": 1.2}]], "pull": [["kill_grab"], ["kill_crunch", {"delay": 0.08, "gain": 0.7}]], "wring": [["kill_squeeze"]], "squeeze": [["kill_squeeze", {"pitch": 0.9}]], "gulp": [["kill_gulp"]], "sprout": [["kill_roots", {"gain": 0.7, "pitch": 1.4}]], "roots": [["kill_roots"]],
	"rise": [["kill_wings"]], "cloud": [["kill_wings", {"pitch": 1.3}]], "peck": [["kill_peck"]], "bare": [["kill_rattle"]], "pigeons_off": [["kill_wings", {"gain": 0.8}]], "clatter": [["kill_rattle"], ["kill_fall", {"gain": 0.5}]],
	"step": [["step_ice", {"gain": 1.6, "pitch": 0.7}]], "breath": [["kill_frost", {"gain": 0.8}]], "frozen": [["kill_frost"]], "tap": [["knock", {"pitch": 1.3}]], "shatter": [["kill_shatter"]], "piece": [["step_ice"]],
	"scrape": [["kill_scrape"]], "statue_scrape": [["kill_stone"]], "neck": [["kill_crunch"]], "crack": [["kill_stone", {"pitch": 1.3}]], "plinth": [["kill_stone", {"pitch": 0.8}], ["kill_fall", {"delay": 0.1}]],
	"arms": [["kill_grab"]], "roar": [["kill_roar"]], "crunch": [["kill_bite"], ["kill_crunch", {"delay": 0.05}]], "rattle": [["kill_rattle"]], "topple": [["kill_fall"], ["kill_rattle", {"delay": 0.05}]], "legs": [["kill_fall", {"gain": 0.7}]],
	"static": [["kill_static"]], "cut": [["kill_cut"]], "slip": [["kill_cut", {"pitch": 0.8}], ["kill_split", {"gain": 0.4, "pitch": 1.4}]], "hold": [["kill_static", {"gain": 0.5}]], "apart": [["kill_fall"], ["kill_split"]], "slab": [["kill_bite", {"gain": 0.8, "pitch": 0.8}]], "signal_off": [["computer_off"]],
	"stain": [["kill_drip"]], "hands": [["kill_split", {"pitch": 0.7}]], "grab": [["kill_grab"]], "fall": [["kill_fall"]], "gurgle": [["fault_drain"]], "clean": [["mop_wet"]], "mop": [["mop_down"]],
	"hand": [["kill_grab", {"pitch": 1.2, "gain": 0.6}]], "sip": [["kill_drink"]], "let_go": [["kill_fall"]], "sheet": [["cloth"]], "dab": [["cloth", {"pitch": 1.5, "gain": 0.7}]],
	"wax_split": [["kill_split", {"pitch": 0.75}]], "set": [["kill_frost", {"pitch": 0.6, "gain": 0.6}]], "bleed": [["kill_drip"], ["kill_drip", {"delay": 0.3, "pitch": 1.15}]], "gutter": [["kill_wings", {"pitch": 1.8, "gain": 0.5}]],
	"pour": [["kill_under", {"pitch": 1.3}]], "wick": [["kill_cut", {"pitch": 1.3, "gain": 0.6}]], "light": [["bench_air", {"pitch": 0.7}]],
	"wrap": [["kill_squeeze", {"pitch": 1.3}]], "slurp": [["kill_drink", {"pitch": 1.25}]], "dregs": [["kill_gulp", {"pitch": 1.3}]], "tighten": [["kill_creak", {"pitch": 1.4}]], "hoist": [["kill_creak"]], "label": [["pick_paper"]], "straw": [["kill_cut", {"pitch": 0.7}]],
	"tick": [["clock_tock"]], "found": [["kill_grab", {"gain": 0.7}]], "again": [["bench_fuse_in", {"pitch": 0.6}]], "wind": [["bench_fuse_in", {"pitch": 0.55}], ["kill_creak", {"pitch": 1.5, "gain": 0.6, "delay": 0.1}]], "snap": [["kill_crunch"], ["kill_split", {"delay": 0.03}]],
	"thud": [["kill_fall"]],
	"curtain": [["curtain"]], "creak": [["kill_creak"]], "off": [["tube_off"]],
}

const Desk := preload("res://audio/desk.gd")
const Shelf := preload("res://audio/shelf.gd")
const Players := preload("res://audio/players.gd")
const Radio := preload("res://audio/radio.gd")
const Throats := preload("res://audio/throats.gd")
const Air := preload("res://audio/air.gd")
const Feet := preload("res://audio/feet.gd")
const Answers := preload("res://audio/answers.gd")
const Hands := preload("res://audio/hands.gd")

## What makes the tape drag, how badly and for how long.
const DRAG := {"harm": [0.8, 1.6], "streak_lost": [0.4, 0.7], "strand": [0.5, 1.2]}
## Moments the radio keeps quiet for, and moments the machines do.
const DIP := {"reveal": 4.0, "keepsake": 3.2, "dawn": 2.0}
const HOLD := {"reveal": 5.0, "keepsake": 3.0}
## The rules count somebody as seen from here on.
const SHOWN := 0.24

var radio: Radio
var where: Callable:
	set(v):
		_players.where = v
	get:
		return _players.where
## title, night, dawn, day or ending.
var now := ""
## Take steps, or the till's keys and drawer, from mark() and not from the rules.
var feet_by_mark := false:
	set(v):
		feet_by_mark = v
		_feet.by_mark = v
var till_by_mark := false:
	set(v):
		till_by_mark = v
		_answers.till_by_mark = v

var _desk: Desk
var _shelf: Shelf
var _players: Players
var _throats: Throats
var _air: Air
var _feet: Feet
var _answers: Answers
var _hands: Hands
var _night: Variant = null
var _night_no := 0
var _t := 0.0
var _real := 0.0
var _door := -1.0
var _dawn := -1.0
var _paused := false
var _hushed := false
var _power := true
var _quiet := false
var _left := 99
## Signals the floor has shown since they came in.
var _heard_by := {}


func _init() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_priority = 100
	_desk = Desk.new()
	_shelf = Shelf.new()
	_players = Players.new()
	radio = Radio.new(_desk)
	_throats = Throats.new(_players)
	_air = Air.new(_players, _shelf, _desk)
	_feet = Feet.new(_players, _shelf)
	_answers = Answers.new(_players, _shelf, _throats)
	_hands = Hands.new(_answers, _players, _shelf)
	for n: Node in [_players, radio, _throats, _air, _feet, _answers, _hands]:
		add_child(n)
	_answers.played.connect(_ripple)
	radio.slipped.connect(func() -> void: play("under_signal", null, {"bus": "Radio", "gain": 1.4}))


func _ready() -> void:
	_real = Time.get_ticks_usec() / 1e6


# ------------------------------------------------------------------ playing


func play(name_: String, at: Variant = null, o := {}) -> int:
	return _answers.play(name_, at, o)


func loop(name_: String, at: Variant = null, o := {}) -> int:
	var k := _shelf.find(name_)
	if k == null or not k.loop:
		push_warning("no endless sound called " + name_)
		return 0
	var p := {"fade": 0.15}
	p.merge(o, true)
	return _players.start(k, _shelf.pick(k), at, p)


## `which` is what play or loop gave back, a name, or the thing it hangs on.
func stop(which: Variant, secs := 0.1) -> void:
	if which is int:
		_players.stop(which, secs)
	elif which is String:
		var k := _shelf.find(which)
		if k:
			_players.stop_these(k.name, secs)
	else:
		_players.stop_these(which, secs)


## Make one that is going on louder, quieter, higher or lower. -1 leaves it as it is.
func turn(which: int, gain := -1.0, pitch := -1.0) -> void:
	_players.turn(which, gain, pitch)


func has(name_: String) -> bool:
	return _shelf.find(name_) != null


func names() -> Array:
	var n := _shelf.kinds.keys()
	n.sort()
	return n


## Does it go on until it is stopped?
func endless(name_: String) -> bool:
	var k := _shelf.find(name_)
	return k != null and k.loop


func seconds(name_: String) -> float:
	var k := _shelf.find(name_)
	return k.secs if k else 0.0


func goods(what: String, product: String, at: Variant = null, o := {}) -> int:
	return _answers.handle(what, product, at, o)


func step(species: String, at: Vector3, on := "lino", gain := 1.0) -> void:
	_feet.step(species, at, on, gain)


func voice(species: String, text: String, at: Variant = null, mood := "plain", delay := 0.0, from := 1) -> void:
	_throats.say(species, text, at, mood, delay, from)


func mouth(of: Object) -> float:
	return _throats.mouth(of)


## A guest of the rules says this, in the voice that is theirs.
func speak(g: Object, text: String, mood := "plain", delay := 0.0) -> void:
	_answers.speak(g, text, mood, delay)


## A guest knocks this on the counter: Morse.beats(...), the first of them in `delay` seconds. None: they leave off.
func knock(g: Object, beats: Array, delay := 0.0) -> void:
	_answers.knock(g, beats, delay)


## Something is made by hand at this place: everything heard of it comes from the Prep itself.
func making(prep: RefCounted, at: Variant = null) -> void:
	_hands.follow(prep, at)


## A moment of the last thing that happens to the clerk tonight: view/kills/. Each has a sound of its own, or one that
## fits all of them.
func kill(by: String, what: String, at: Variant = null) -> void:
	for n: String in ["%s_%s" % [by, what], what]:
		if KILLS.has(n):
			for s: Array in KILLS[n]:
				_answers.play(s[0], at, (s[1] as Dictionary).duplicate() if s.size() > 1 else {})
			return


# ------------------------------------------------------------------ the rules


func event(e: Variant) -> void:
	var what := String(Answers.field(e, "e", "")).replace("_", "-")
	if what in ["tube", "salted", "clock-in", "van", "crate"] and _night and e is Dictionary and not (e as Dictionary).has("at"):
		e = (e as Dictionary).duplicate()
		match what:
			"tube":
				var t: PackedFloat64Array = _night.tube_at[int(e.i)]
				e.at = Vector3(t[0], 2.5, t[1])
			"salted":
				e.at = Vector3(_night.clerk.x, 0.1, _night.clerk.z)
			"clock-in":
				var p: PackedFloat64Array = PackedFloat64Array(_night.punch_clock())
				e.at = Vector3(p[0], 1.2, p[1])
			"van":
				e.at = Vector3(1.5, 0.3, _night.dm.d - 0.4)
			"crate":
				_box(e)
	_answers.event(e)
	if what == "dawn":
		scene("dawn", _night_no)


## What is in the box that is taken up or set down, and how much of it. The rules say only that.
func _box(e: Dictionary) -> void:
	var c: Variant = _night.clerk
	if e.on:
		e.id = c.get("box")
		e.n = c.crate
	else:
		var b: Variant = _night.boxes[-1] if _night.get("boxes") else null
		if b and Vector2(b.x - c.x, b.z - c.z).length() < 1.4:
			e.id = b.id
			e.n = b.n


## A moment in somebody's movement. `who` is the guest or the clerk whose body it is.
func mark(what: String, who: Variant) -> void:
	if not what in ["step_l", "step_r", "shuffle"]:
		_answers.mark(what, who)
	elif _night == null or _paused:
		return
	elif what == "shuffle":
		_feet.shuffle(_night, who)
	elif feet_by_mark:
		_feet.fall(_night, who)


## What the world is doing. Call it every frame; the work is done once a frame in _process.
func follow(night: Variant, world := {}) -> void:
	if night != _night:
		_night = night
		_heard_by.clear()
		radio.known = false
		_feet.change()
		_power = true
		_quiet = false
		_left = 99
	_door = world.get("door", -1.0)
	_dawn = world.get("dawn", -1.0)
	_air.hung = world.get("hung", {})
	_air.parted = world.get("curtain", false)


func scene(which: String, night := _night_no, jukebox := false) -> void:
	if which == now and night == _night_no and which != "title":
		return
	var goes_on := which == "dawn" and now == "night"
	now = which
	_night_no = night
	radio.scene(which, night, jukebox)
	pause(false)
	if goes_on:
		return
	if which != "night":
		_night = null
	_power = true
	_quiet = false
	_left = 99
	_air.change()
	_feet.change()
	_answers.change()
	_hands.change()
	_throats.quiet()
	if which == "doom":
		play("doom")


## The first time a sound is heard it may do something to everything else.
func _ripple(name_: String) -> void:
	var d: Variant = DRAG.get(name_, [1.0, 2.4] if name_.begins_with("incident_") else null)
	if d:
		radio.drag(d[0], d[1])
	if DIP.has(name_):
		radio.dip(0.12, DIP[name_])
	if HOLD.has(name_):
		_air.hold(HOLD[name_])
	elif name_.begins_with("incident_") and name_ != "incident_person":
		_air.hold(2.6)


func hold(secs: float) -> void:
	_air.hold(secs)


# ------------------------------------------------------------------ the desk


func volumes(v: Dictionary) -> void:
	_desk.set_volumes(v)


func pause(on: bool) -> void:
	_paused = on
	_desk.pause(on)


func hush(on: bool) -> void:
	if on == _hushed:
		return
	_hushed = on
	_players.freeze(on)
	_throats.freeze(on)
	radio.freeze(on)
	_real = Time.get_ticks_usec() / 1e6


## Stop everything at once, for a test or before leaving.
func silence() -> void:
	_answers.change()
	_hands.change()
	_throats.quiet()
	_players.stop_all(0.05)
	radio.scene("")
	_night = null
	now = ""


func _process(_dt: float) -> void:
	var t := Time.get_ticks_usec() / 1e6
	var dt := clampf(t - _real, 0.0, 1.0)
	_real = t
	if _hushed:
		return
	_t += dt
	_shelf.stock_up(1000)
	_answers.tick(_t)
	_hands.tick()
	if now != "":
		_listen(dt)
		_air.tick(_t, dt, now, _night)
	radio.talk = _throats.talk
	radio.tick(_t, dt)
	_throats.tick(dt)
	_desk.tick(dt)
	_players.tick(_t, dt)


static func _ease(a: float, b: float, k: float, dt: float) -> float:
	return b + (a - b) * exp(-k * dt)


func _listen(dt: float) -> void:
	var n: Variant = _night
	# The door and the sky, if nobody says.
	var near := 0.0
	if n and _door < 0.0:
		for g: Variant in n.guests:
			if g.state != "riding" and absf(g.x - 4.2) < 1.2 and absf(g.z) < 1.25:
				near = 1.0
		if n.clerk.outside and absf(n.clerk.z) < 1.3 and absf(n.clerk.x - 4.2) < 1.4:
			near = 1.0
	_air.door = _door if _door >= 0.0 else _ease(_air.door, near, 11.0 if near else 5.0, dt)
	var light := 0.0
	if n:
		light = 0.45 if n.phase == "last" else clampf((n.clock - 1715.0) / 85.0, 0.0, 1.0)
	elif now == "day":
		light = 1.0
	elif now == "dawn":
		light = 0.8
	_air.dawn = _dawn if _dawn >= 0.0 else _ease(_air.dawn, light, 1.5, dt)
	if n == null:
		return

	var ear := Vector3(n.clerk.x, 1.5, n.clerk.z)
	_players.ear = _players.ear.lerp(ear, 1.0 - exp(-dt * 4.0))
	if not _paused:
		_feet.tick(n)

	var on: bool = n.power > 0.5
	if on != _power:
		_power = on
		radio.power(on)
	# No sound may say who somebody is before the floor has, so the clerk's song has to wait for it.
	var known := false
	for g: Variant in n.guests:
		if g.species == "signal":
			if not _heard_by.has(g.id) and g.z > 0.0 and n.sight(g) > SHOWN:
				_heard_by[g.id] = true
			known = known or _heard_by.has(g.id)
	radio.known = known
	# The last bus comes in without the radio.
	if n.phase == "last" and not _quiet:
		_quiet = true
		radio.scene("")
	# The band can see the bus as well as anyone.
	var b: Variant = n.bus
	var waiting := false
	if b.phase == "open":
		for g: Variant in n.guests:
			if g.bus == b.i and g.state in ["waiting", "browsing", "entering"]:
				waiting = true
				break
	radio.hurry += ((maxf(0.0, 1.0 - b.left / 9.0) if waiting else 0.0) - radio.hurry) * minf(1.0, dt * 4.0)
	radio.warm += (minf(1.0, maxf(0.0, n.streak - 2.0) / 8.0) - radio.warm) * minf(1.0, dt * 1.5)
	var left := ceili(b.left)
	if waiting and left < _left and left <= 5 and left > 0:
		play("tick", null, {"pitch": pow(2.0, (5 - left) * 1.5 / 12.0)})
	_left = left if waiting else 99
