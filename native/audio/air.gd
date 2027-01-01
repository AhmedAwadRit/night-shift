extends Node
# What the shop and the street sound like when nothing happens.
#
# Three things keep it from being a wall of noise. Machines have habits: a compressor cuts in,
# runs, cuts out, and it is only then that you notice it was on. Small sounds come seldom and
# never by the clock, except the clock. And when something is wrong in the shop, the machines
# stop. Nothing is ever added for that: a familiar sound goes away.

const Shelf := preload("res://audio/shelf.gd")
const Players := preload("res://audio/players.gd")
const Desk := preload("res://audio/desk.gd")

const DOOR := Vector3(4.2, 1.0, 0.0)
const CLOCK := Vector3(0.1, 2.3, 5.35)
const ROAD := -5.6
const VAN := Vector3(1.6, 1.0, -4.0)
## Small things the player may have put up: on the counter, and in the window.
const ON_COUNTER := Vector3(1.35, 1.1, 4.5)
const IN_WINDOW := Vector3(6.05, 1.55, 0.02)
## Seconds before the boxes are in that the van turns up, and that its door opens.
const DRAWS_UP := 5.6
const OPENS := 1.1
## Where a bus stands, and the door people come out of.
const BUS := Vector3(5.6, 1.0, -4.5)
const COLD := {"fridge": ["fridge_start", "fridge_run", "fridge_stop", 2.0], "freezer": ["fridge_start", "freezer_run", "fridge_stop", 2.0]}
## How plainly the floor has to show somebody before anything of them can be heard in it. The
## picture gives them away first: a reflection counts as seen from 0.24.
const PLAIN := 0.45


## One endless sound and how loud it should be.
class Layer:
	var id := 0
	var gain := 0.0
	var want := 0.0
	var tau := 0.3
	var bend := 1.0
	var asked := false


## A compressor. Off, on, and off again, in its own time.
class Cold:
	var on := false
	var left := 0.0
	var at: Vector3
	var kind: String
	var ran := 0.0


## Something going past.
class Passing:
	var x := 0.0
	var z := 0.0
	var v := 0.0


var door := 0.0
var dawn := 0.0
var open := 0.0
## What hangs where (Save.hung), and whether the strips of the stockroom's curtain are parted. From the picture.
var hung := {}
var parted := false

var _players: Players
var _shelf: Shelf
var _desk: Desk
var _now := 0.0
var _layers := {}
var _cold := {}
var _night_of := 0
var _due := {}
var _tock := 0
var _second := 0
var _passing: Array = []
var _breath := 1.0
var _held := -1.0
var _brewing := {}
var _bus := ""
var _bus_since := 0.0
var _mop := false
var _mop_since := 0.0
var _mopped := 0.0
var _vent := true
var _shown := {}
var _door_was := 0.0
var _door_open := false
var _ticks := 0
var _parted := false
var _van := 0
var _minute := -1
var _leaf := 0.0


func _init(players: Players, shelf: Shelf, desk: Desk) -> void:
	name = "Air"
	_players = players
	_shelf = shelf
	_desk = desk


## The machines hold their breath: for so long, and then they start again one after another.
func hold(secs: float) -> void:
	_held = maxf(_held, _now + secs)


## Everything starts afresh with a new scene.
func change() -> void:
	for c: Cold in _cold.values():
		c.on = false
	_cold.clear()
	_brewing.clear()
	_shown.clear()
	_due.clear()
	_due["hello"] = _now + randf_range(14.0, 40.0)
	_bus = ""
	_mop = false
	_night_of = 0
	_held = -1.0
	_van = 0
	_minute = -1
	_parted = parted
	for k: String in ["settle", "pipe", "speaker", "thunder", "car", "vent"]:
		_due[k] = _now + randf_range(0.3, 1.0) * float({"settle": 40, "pipe": 150, "speaker": 90, "thunder": 160, "car": 30, "vent": 80}[k])


func _play(name_: String, at: Variant = null, o := {}) -> int:
	var k := _shelf.find(name_)
	return _players.start(k, _shelf.pick(k), at, o) if k else 0


## Every frame a layer is asked for, it goes on. When nobody asks any more it fades.
func _layer(key: String, name_: String, at: Variant, gain: float, tau := 0.3, bend := 1.0) -> void:
	var l: Layer = _layers.get(key)
	if l == null:
		if gain <= 0.001:
			return
		l = Layer.new()
		_layers[key] = l
	if l.id and not _players.is_on(l.id):
		l.id = 0
	if l.id == 0 and gain > 0.001:
		l.id = _play(name_, at, {"gain": 0.0001})
		l.gain = 0.0
	l.want = gain
	l.tau = tau
	l.bend = bend
	l.asked = true


## True once in a while: about every so many seconds, never regularly.
func _chance(key: String, least: float, most: float) -> bool:
	if _now < _due.get(key, 0.0):
		return false
	var first: bool = not _due.has(key)
	_due[key] = _now + randf_range(least, most)
	return not first


## `n` is the night, or nothing between nights.
func tick(now: float, dt: float, scene: String, n: Variant) -> void:
	_now = now
	var day := scene == "day"
	var out := scene == "title" or scene == "ending"
	var inside := not out
	var morning := 1.0 if day else clampf((dawn - 0.15) / 0.7, 0.0, 1.0)
	var power: float = n.power if n else 1.0
	var away := 1.0 if n and n.clerk.outside else 0.0
	open = maxf(door * 0.55, maxf(away, 0.75 if out else 0.0))
	_desk.doors(open, 1.0 if out else away)
	var wet := maxf(0.0, 1.0 - morning * 1.25)
	var last: bool = n != null and n.phase == "last"

	_breath = lerpf(0.0 if now < _held else 1.0, _breath, exp(-dt / (0.12 if now < _held else 1.6)))
	var run := power * _breath

	# Rain, in the order you would notice it leaving: the road, the roof, the glass, the gutter.
	# With the filter on its bus this is the browser version's rain, about as loud in every octave:
	# -28.6 LUFS with the door shut, -23.3 with it open, -20 out in it.
	_layer("street", "rain_street", null, wet * (0.6 + 0.44 * open + 0.15 * open * open) * (1.35 if power < 0.5 else 0.87 if out else 1.0), 0.15)
	_layer("roof", "rain_roof", null, wet * (1.0 - 0.8 * away) if inside else 0.0, 0.4)
	_layer("glass", "rain_glass", null, wet * (1.0 - 0.4 * away if inside else 0.6), 0.4)
	_layer("gutter", "rain_gutter", Vector3(8.6, 1.0, -0.4), wet * (0.6 + 0.6 * open), 0.4)
	var breeze := 0.5 + 0.5 * sin(now * 0.061) * sin(now * 0.023 + 1.0)
	_layer("wind", "wind", null, (0.25 + 0.75 * breeze) * (0.7 + 0.6 * open) * (1.0 - 0.6 * morning), 0.8)
	_layer("traffic", "traffic", null, (0.3 + 0.7 * (1.0 - breeze)) * (0.8 + 0.4 * open), 0.8)
	_layer("town", "town", null, morning * 1.6, 1.2)
	_layer("birds", "dawn_birds", null, morning * (0.55 if day else 1.0) if morning > 0.3 else 0.0, 1.5)

	_lights(n, day, out, scene, run)
	if n:
		_machines(n, dt, run, last)
		_bus_stop(n, wet)
		_mopping(n, dt)
		_below(n)
		_people(n)
		_goods(n)
	elif scene == "title" or scene == "dawn":
		_layer("cold", "fridge_run", null, 0.7 * run, 0.5)
	if inside:
		_layer("fan", "ceiling_fan", Vector3(4.5, 2.6, 4.0), run, 1.2)
		if _chance("vent", 60.0, 140.0):
			_vent = not _vent
		_layer("vent", "vent", Vector3(4.2, 2.5, 0.3), run if _vent and not last else 0.0, 2.5)
		_clock(power, n)
		_small_things(n, run)
		_building(last)
	_outdoors(n, scene, wet, morning, last)
	_doors()

	for k: String in _layers.keys():
		var l: Layer = _layers[k]
		if not l.asked:
			l.want = 0.0
		l.asked = false
		l.gain = lerpf(l.want, l.gain, exp(-dt / l.tau))
		if l.want <= 0.0 and l.gain < 0.004:
			_players.stop(l.id, 0.05)
			_layers.erase(k)
		else:
			_players.turn(l.id, l.gain, l.bend)
	for i in range(_passing.size() - 1, -1, -1):
		var p: Passing = _passing[i]
		p.x += p.v * dt
		if absf(p.x - 4.2) > 26.0:
			_passing.remove_at(i)


## Every strip light hums for itself, so that when a moth has had one, that corner is quiet.
func _lights(n: Variant, day: bool, out: bool, scene: String, run: float) -> void:
	if n == null:
		_layer("tubes", "tube_hum", null, (0.7 if day else 0.0 if scene == "dawn" else 1.1 if out else 2.0) * run, 0.3)
		return
	for i: int in n.tubes.size():
		var at: PackedFloat64Array = n.tube_at[i]
		_layer("tube%d" % i, "tube_hum", Vector3(at[0], 2.5, at[1]), n.tubes[i] * n.power * lerpf(0.4, 1.0, _breath), 0.08)


func _machines(n: Variant, dt: float, run: float, last: bool) -> void:
	for f: Variant in n.save.fixtures:
		var at := Vector3(f.x + 0.5, 1.0, f.z + 0.5)
		match f.kind:
			"fridge", "freezer":
				_chill(f, at, n.power, last, dt)
			"heater":
				_layer("heater%d" % f.uid, "drying_fan", at, run, 0.6)
			"aquarium":
				_layer("tank%d" % f.uid, "tank_bubbles", at + Vector3(0.5, 0, 0), run, 0.4)
			"cat":
				var d := Vector2(n.clerk.x - at.x, n.clerk.z - at.z).length()
				_layer("cat%d" % f.uid, "cat_purr", at, clampf((2.6 - d) / 1.2, 0.0, 1.0), 0.9)
	for s: Variant in n.slots:
		if s.kind != "coffee" and s.kind != "grill":
			continue
		var k: float = n.brewing(s)
		var at := Vector3(s.x, 1.0, s.z)
		var key := "%s%d" % [s.kind, s.uid]
		if s.kind == "coffee":
			if k > 0.0 and _brewing.get(key, 0.0) <= 0.0:
				_play("coffee_start", at)
			if k > 0.62 and _brewing.get(key, 0.0) <= 0.62:
				_play("coffee_pour", at)
			_layer(key, "coffee_brew", at, n.power if k > 0.0 else 0.0, 0.25)
		else:
			_layer(key, "grill_sizzle", at, n.power * (1.0 if k > 0.0 else 0.5), 0.5)
		_brewing[key] = k


func _chill(f: Variant, at: Vector3, power: float, last: bool, dt: float) -> void:
	var c: Cold = _cold.get(f.uid)
	var set_: Array = COLD[f.kind]
	if c == null:
		c = Cold.new()
		c.at = at
		c.kind = f.kind
		# The first one is running when you come in. The others are wherever they are.
		c.on = _cold.is_empty() or randf() < 0.45
		c.left = randf_range(20.0, 70.0)
		c.ran = 10.0 if c.on else 0.0
		_cold[f.uid] = c
	var stopped := power < 0.5 or _now < _held
	c.left -= dt
	if c.on:
		c.ran += dt
		if stopped or c.left <= 0.0:
			c.on = false
			c.left = randf_range(3.0, 11.0) if stopped else randf_range(28.0, 75.0)
			c.ran = 0.0
			if power >= 0.5:
				_play(set_[2], at)
	elif stopped:
		c.left = maxf(c.left, randf_range(2.0, 9.0))
	elif c.left <= 0.0 and not last:
		c.on = true
		c.left = randf_range(35.0, 95.0)
		_play(set_[0], at)
	# The start brings the running sound in with it over its last second.
	_layer("cold%d" % f.uid, set_[1], at, 1.0 if c.on and c.ran > set_[3] else 0.0, 0.5 if c.on else 0.09)


func _bus_stop(n: Variant, wet: float) -> void:
	var was := _bus
	_bus = n.bus.phase
	if _bus != was:
		_bus_since = _now
	var stands := _bus == "open" or _bus == "shut"
	_layer("bus", "bus_idle", BUS, 0.92 + 0.08 * open if stands else 0.0, 0.5 if _bus == "leaving" else 0.35)
	_layer("wipers", "bus_wipers", BUS, wet * 0.8 if stands else 0.0, 0.4)


func _mopping(n: Variant, dt: float) -> void:
	var c: Variant = n.clerk
	var at := Vector3(c.x, 0.2, c.z)
	var buffer: bool = n.save.up.get("mop", 0) >= 2
	var going := minf(1.0, c.speed / 2.0) if c.mopping else 0.0
	if c.mopping != _mop:
		_mop = c.mopping
		if _mop:
			_mop_since = _now
			_play("buffer_start" if buffer else "mop_down", at)
		else:
			if buffer:
				_play("buffer_stop", at)
			elif _mopped > 2.5:
				_play("bucket", at, {"gain": 0.6})
			_mopped = 0.0
	if _mop:
		_mopped += dt * going
	var wet := 0.0
	if going > 0.0:
		wet = clampf(n.grime.wet_at(c.x + sin(c.heading) * 0.5, c.z + cos(c.heading) * 0.5) * 2.0, 0.0, 1.0)
	if buffer:
		_layer("buffer", "buffer_run", c, 1.0 if _mop and _now - _mop_since > 0.7 else 0.0, 0.25 if _mop else 0.06, 0.94 + 0.1 * going)
		return
	_layer("mop_wet", "mop_wet", c, going * wet, 0.07, 0.92 + 0.14 * going)
	_layer("mop_dry", "mop_dry", c, going * (1.0 - wet * 0.8), 0.07, 0.92 + 0.14 * going)
	if going > 0.4 and _chance("squeak", 0.7, 2.1):
		_play("mop_squeak", at)


## What moves under the floor. Only when the picture has already shown who it is, only while they
## stand still, one at a time, and no louder than the clock.
func _below(n: Variant) -> void:
	for g: Variant in n.guests:
		var folk: Variant = g.get("folk")
		if g.species == "person" and not folk or g.speed > 0.1 or not g.state in ["waiting", "stranded", "browsing"]:
			_shown.erase(g.id)
			continue
		if not _shown.has(g.id):
			_shown[g.id] = _now + randf_range(1.5, 6.0)
		if _now < _shown[g.id] or _now < _due.get("below", 0.0):
			continue
		var plain: float = n.sight(g)
		if plain < PLAIN:
			_shown[g.id] = _now + 0.5
			continue
		_play("under_" + str(folk if folk else g.species), Vector3(g.x, 0.0, g.z), {"gain": clampf(plain * 1.3, 0.4, 1.0)})
		_shown[g.id] = _now + randf_range(6.0, 13.0)
		_due["below"] = _now + 3.0


## What anybody does while they stand about. It says nothing about who they are.
func _people(n: Variant) -> void:
	if not _chance("people", 4.0, 13.0):
		return
	var some: Array = n.guests.filter(func(g: Variant) -> bool: return g.z > 0.2 and g.state in ["entering", "browsing", "waiting", "stranded", "helping"])
	if some.is_empty():
		return
	var g: Variant = some.pick_random()
	var r := randf()
	var what := "cloth"
	if g.state == "waiting" and r < 0.22:
		what = "throat" if g.t > 9.0 else "pocket"
	elif r < 0.4:
		what = "sniff" if g.t < 12.0 else "pocket"
	_play(what, g)


func _clock(power: float, n: Variant) -> void:
	var what: String = hung.get("clock", "")
	if n:
		var m := floori(n.clock)
		if _minute >= 0 and m != _minute:
			if what == "flip" and _now > _leaf:
				# It may have some catching up to do. Nobody wants to hear all of it.
				_leaf = _now + 0.34
				_play("flip_leaf", CLOCK)
				if m / 60 != _minute / 60:
					_play("flip_leaf", CLOCK, {"pitch": 0.84})
			elif what == "loft" and m / 60 != _minute / 60:
				_play("loft_bird", CLOCK)
		_minute = m
	if what == "flip":
		return  # that is what it was bought for
	var s := floori(_now)
	if s == _second:
		return
	_second = s
	_tock = 1 - _tock
	# In the dark it is the only thing still going.
	_play("clock_tock" if _tock else "clock_tick", CLOCK, {"gain": 1.0 if power > 0.5 else 1.5})


## What somebody has put up because they liked it. All of it is for whoever stands next to it.
func _small_things(n: Variant, run: float) -> void:
	var near := func(p: Vector3, all: float, none: float) -> float:
		return clampf((none - Vector2(n.clerk.x - p.x, n.clerk.z - p.z).length()) / (none - all), 0.0, 1.0) if n else 0.5
	if str(hung.get("window", "")).begins_with("neon"):
		_layer("neon", "neon_buzz", IN_WINDOW, run * near.call(IN_WINDOW, 1.0, 3.2), 0.5)
	if n and hung.get("counter", "") == "radio" and run > 0.9 and n.phase != "last" and near.call(ON_COUNTER, 1.2, 2.4) > 0.3 and _now > _due.get("hello", 0.0):
		_due["hello"] = _now + randf_range(75.0, 190.0)
		_play("radio_hello", ON_COUNTER)


## The van is heard before the boxes are in, and the curtain whenever the picture parts it.
func _goods(n: Variant) -> void:
	var van: Variant = n.get("van")
	var left: float = van.t if van else INF
	if not van:
		_van = 0
	elif _van < 1 and left < DRAWS_UP:
		_van = 1
		if left > DRAWS_UP - 1.0:
			_play("van_in", VAN)
	elif _van < 2 and left < OPENS:
		_van = 2
		_play("van_door", VAN)
	if parted != _parted:
		_parted = parted
		_play("curtain", Vector3(0.2, 1.2, n.dm.d - 0.85), {} if parted else {"gain": 0.6, "pitch": 0.94})


func _building(last: bool) -> void:
	if _chance("settle", 28.0, 95.0):
		_play("settle", Vector3(randf_range(0.0, 9.0), 2.6, randf_range(3.0, 8.0)))
	if _ticks > 0:
		if _chance("pipe_next", 0.5, 1.2 + 4.0 / _ticks):
			_ticks -= 1
			_play("pipe_tick", Vector3(6.5, 1.0, 7.9))
	elif _chance("pipe", 120.0, 320.0) and not last:
		_ticks = randi_range(4, 9)
		_due["pipe_next"] = _now


func _outdoors(n: Variant, scene: String, wet: float, morning: float, last: bool) -> void:
	if wet > 0.3 and (n or scene in ["title", "ending"]) and _chance("drip", 0.09, 0.62):
		_play("drip", Vector3(randf_range(0.5, 8.5), 0.5, -0.5), {"gain": 0.35 + 0.65 * open})
	if (n or scene == "title") and not last and _chance("car", 22.0, 62.0 - 24.0 * morning):
		var p := Passing.new()
		var way := 1.0 if randf() < 0.5 else -1.0
		p.v = way * randf_range(3.4, 4.6)
		p.x = 4.2 - p.v * 3.1
		p.z = ROAD
		_passing.append(p)
		_play("car_pass", p, {"gain": 0.75 + 0.8 * open})
	if n == null or last:
		return
	if _chance("speaker", 95.0, 260.0):
		_play("announcement", null)
	if int(n.save.night) % 4 == 2 and _chance("thunder", 110.0, 320.0):
		_play("thunder", null)


## The shop's own door, which slides for whoever is near. The picture says how far it is.
func _doors() -> void:
	var opening := door > _door_was + 0.0005
	var closing := door < _door_was - 0.0005
	_door_was = door
	if opening and not _door_open and door > 0.02:
		_door_open = true
		_play("door_open", DOOR)
		if randf() < 0.2:
			_play("gust", null)
	elif closing and _door_open and door < 0.93:
		_door_open = false
		_play("door_shut", DOOR)
