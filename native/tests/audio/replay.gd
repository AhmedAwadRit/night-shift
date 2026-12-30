extends RefCounted
# A night as the browser version recorded it, thirty pictures a second, dressed up so that
# Sound can not tell it from the real thing. Made by audio/browser/render.mjs, kind "night".


class Someone:
	var id := 0
	var species := ""
	var state := ""
	var x := 0.0
	var z := 0.0
	var step_at := 0.0
	var speed := 0.0
	var seed := 1  # @warning_ignore: the rules call it that
	var bus := -1
	var t := 0.0
	var says: Variant = null


class Hand:
	var x := 3.0
	var z := 6.0
	var speed := 0.0
	var heading := 0.0
	var mopping := false
	var crate := 0
	var step_at := 0.0
	var slide := 0.0
	var outside := false


class Bus:
	var phase := "away"
	var left := 0.0
	var i := 0


class Floor:
	func wet_at(_x: float, _z: float) -> float:
		return 0.0


class Keep:
	var fixtures: Array = []
	var up := {}
	var night := 1


class Fitting:
	var uid := 0
	var kind := ""
	var x := 0
	var z := 0


var number := 1
var now := 0.0
var guests: Array = []
var clerk := Hand.new()
var bus := Bus.new()
var grime := Floor.new()
var save := Keep.new()
var tubes := PackedFloat64Array()
var tube_at: Array = []
var zones: Array = []
var slots: Array = []
var power := 1.0
var streak := 0
var phase := "shift"
var clock := 1320.0

var _frames: Array
var _events: Array
var _f := 0
var _e := 0
var _from := 0.0
var _who := {}
var _walked := 0.0


func _init(path: String, from := 0.0) -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	_frames = d.frames
	_events = d.events
	number = int(d.night)
	save.night = number
	save.up = d.up
	for f: Dictionary in d.fixtures:
		var x := Fitting.new()
		x.uid = int(f.uid)
		x.kind = f.kind
		x.x = int(f.x)
		x.z = int(f.z)
		save.fixtures.append(x)
	var w := int(d.dims.w)
	var deep := int(d.dims.d)
	for c in 2 if w <= 10 else 3:
		for r in 2:
			tube_at.append(PackedFloat64Array([w * (c + 0.5) / (2.0 if w <= 10 else 3.0), deep * (r + 0.5) / 2.0]))
	tubes.resize(tube_at.size())
	tubes.fill(1.0)
	_from = from
	while _f < _frames.size() - 1 and _frames[_f][0] < from:
		_f += 1
	while _e < _events.size() and _events[_e].t < from:
		_e += 1


func sight(_g: Variant) -> float:
	return 0.0


func brewing(_s: Variant) -> float:
	return 0.0


## On to this many seconds after the start.
func go(t: float, sound: Node) -> void:
	now = t + _from
	while _f < _frames.size() - 1 and _frames[_f][0] < now:
		_f += 1
		_take(_frames[_f])
	while _e < _events.size() and _events[_e].t <= now:
		var e: Dictionary = _events[_e]
		_e += 1
		if e.has("g") and _who.has(int(e.g.id)):
			var g: Someone = _who[int(e.g.id)]
			g.says = e.g.says
			g.x = e.g.x
			g.z = e.g.z
			e = e.duplicate()
			e.g = g
		if e.e == "tube":
			tubes[int(e.i)] = 1.0 if e.on else 0.0
		sound.event(e)
	sound.follow(self, {"door": _frames[_f][5], "dawn": _frames[_f][6]})


func _take(f: Array) -> void:
	# [t, clerk x, z, speed, mopping, door, dawn, power, bus, left, streak, guests]
	var moved := Vector2(f[1] - clerk.x, f[2] - clerk.z).length()
	_walked += moved
	clerk.x = f[1]
	clerk.z = f[2]
	clerk.speed = f[3]
	clerk.mopping = f[4] == 1.0
	if _walked > 0.62:
		_walked = 0.0
		clerk.step_at += 1.0
	power = f[7]
	if bus.phase != f[8] and f[8] == "coming":
		bus.i += 1
	bus.phase = f[8]
	bus.left = f[9]
	streak = int(f[10])
	var here: Array = []
	for g: Array in f[11]:
		var id := int(g[0])
		var s: Someone = _who.get(id)
		if s == null:
			s = Someone.new()
			s.id = id
			s.species = g[1]
			s.seed = int(g[6])
			_who[id] = s
			s.bus = bus.i
		s.state = g[2]
		s.speed = Vector2(g[3] - s.x, g[4] - s.z).length() * 30.0
		s.x = g[3]
		s.z = g[4]
		s.step_at = g[5]
		here.append(s)
	guests = here
