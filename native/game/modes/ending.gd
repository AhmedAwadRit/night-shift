class_name EndingMode
extends GameMode
## The last bus has been answered. No board, no till, no counter: only the picture and a few words. The night's rules
## have stopped; the bus is driven from here.

## Seconds the doors stay open after somebody got on; how long closing them takes, and driving off.
const WAITS := 1.2
const SHUT := 1.1
const LEAVES := 3.2

## left or stayed.
var kind: String
var night: Night
## For the director: see its _wish().
var shot := {"id": "as it was"}

var _t := 0.0
var _said := false
var _view := 7.0
var _drawing_back := false


func _init(a: App, kind_: String, n: Night) -> void:
	super(a)
	name = "ending"
	kind = kind_
	night = n


func enter() -> void:
	night.finish()
	app.keep(true)
	app.director.reset()
	var w := app.world
	w.mark(null)
	if kind == "left" and w.clerk:
		w.clerk.visible = false
	w.sky = 0.45
	app.sound.scene("ending")


func leave() -> void:
	app.ui.close("lines")
	app.world.sky = -1.0
	app.world.deep = 0.0


func tick(real: float) -> void:
	_t += real
	var b := night.bus
	b.t += real
	match b.phase:
		"open":
			if kind == "left" and _t > WAITS:
				_shut()
		"shut":
			if b.t > SHUT:
				b.phase = "leaving"
				b.t = 0.0
				app.sound.event({"e": "bus-gone"})
		"leaving":
			if b.t > LEAVES:
				b.phase = "done"
	if not _said and not app.changing:
		if kind == "stayed" and _t > 0.8:
			# While it still stands there: it waits longer than it has to.
			_said = true
			app.light(0.75)
			app.ui.open("lines", {"lines": Data.ENDING_STAY, "wait": 0.0})
		elif kind == "left" and b.phase == "done":
			_said = true
			app.cut(_across_the_road)
	if _drawing_back:
		_view += real * 0.32
		shot = {"id": "back %f" % _view, "pose": Stage.TITLE.merged({"view": _view}, true), "secs": 0.0}
	app.world.update(real, real)


func _shut() -> void:
	night.bus.phase = "shut"
	night.bus.t = 0.0
	app.sound.event({"e": "bus-shut"})


func _across_the_road() -> void:
	app.world.front(true)
	_drawing_back = true
	shot = {"id": "across the road", "pose": Stage.TITLE.merged({"view": _view}, true)}
	app.director.frame(true)
	app.light(0.5)
	app.ui.open("lines", {"lines": Data.ENDING_GO, "wait": 1.0})


func heard(screen: String, what: String, d: Dictionary) -> void:
	if screen != "lines":
		return
	if what == "done":
		app.go(TitleMode.new(app))
	elif kind == "stayed":
		match int(d.i):
			1:
				if night.bus.phase == "open":
					_shut()
			2:
				_look_down()
			4:
				if app.world.clerk:
					app.world.clerk.waving = true


## Out from behind the counter, onto the cleanest floor in town.
func _look_down() -> void:
	night.bus.phase = "done"
	var at := app.world.clearing()
	var x: float = at.get("x", 2.6)
	var z: float = at.get("z", 1.8)
	var yaw: float = at.get("yaw", 0.0)
	var a := deg_to_rad(yaw)
	var c := night.clerk
	c.x = x
	c.z = z
	c.vx = 0.0
	c.vz = 0.0
	c.speed = 0.0
	c.heading = a
	c.hands.clear()
	c.crate = 0
	c.mopping = false
	c.slide = 0.0
	c.path.clear()
	c.then = null
	app.world.keep()
	if app.world.clerk:
		app.world.clerk.split(app.save.style.apron, app.save.found)
	night.grime.splash(x + sin(a) * 1.1, z + cos(a) * 1.1, 3.0, -1.0, 1.0, night.rng)
	shot = {"id": "look down", "pose": {"target": Vector3(x + sin(a) * 0.8, 0, z + cos(a) * 0.8), "yaw": yaw, "pitch": 40.0, "view": 4.1}, "deep": true}
	app.director.frame(true)
	app.light(0.8)
