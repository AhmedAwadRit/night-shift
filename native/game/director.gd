class_name Director
extends RefCounted
## What everything that happens is answered with, and where the camera looks. The list it follows is
## docs/native/EVENT_MAP.md. The world shows what an event looks like in the shop, Sound what it sounds like and the
## interface what it says; this decides on the camera, the slow moments, and what follows from what.

## How much each kind of trouble shakes the camera.
const SHAKES := {"moth": 0.2, "reservoir": 0.55, "beetroot": 0.25, "pigeons": 0.6, "frost": 0.4, "statue": 0.5, "fossil": 0.9, "signal": 0.45}
const SLOW := 0.3
## Yaw and pitch of the night's camera, and how long it takes to go somewhere.
const YAW := 28.0
const PITCH := 35.0
const NEAR := 0.6
const HOME := 1.0
## From handing something back to the card with it.
const BEAT := 1.3

var app: App
## Whoever the camera is looking at: {target, view, t}, or nothing.
var focus := {}
## Things handed back that have not been taken yet: {species, g}.
var gifts: Array[Dictionary] = []

var _slow_for := 0.0
var _at := ""
var _deep := false


func _init(a: App) -> void:
	app = a


func reset() -> void:
	focus = {}
	showing = false
	gifts.clear()
	_slow_for = 0.0
	_deep = false
	app.ui.hud.looking = false


## How much of a moment passes in the shop.
func shop_time(real: float) -> float:
	if _slow_for <= 0.0:
		return real
	_slow_for -= real
	return real * SLOW


func tick(real: float) -> void:
	if focus:
		focus.t -= real
		if focus.t <= 0.0:
			_look_away()
	frame()
	_own_song()


# ------------------------------------------------------------- what just happened

func hear(e: Dictionary, n: NightMode) -> void:
	# The world first: afterwards every place asked of it is where the thing now is.
	app.world.hear(e)
	app.sound.event(e)
	app.ui.hud.hear(e)
	n.coach.hear(e)
	if app.auto:
		app.auto.saw_event(e)
	match e.e:
		"serve":
			if e.perfect and e.streak % 5 == 0 and app.world.clerk:
				app.world.clerk.cheer()
		"bell":
			app.sound.play("till_bell", Vector3(1.7, 1.1, e.g.z), {"gain": 0.8})
		"punch":
			n.punched()
		"prepare":
			n.make(e)
		"warm-up":
			n.warm_up(e.id)
		"stockroom":
			n.search()
		"computer":
			n.order()
		"van":
			n.van(e)
		"story":
			n.listen(e.g)
		"clock-in":
			n.opened()
		"till":
			n.count(e.g)
		"unpaid":
			if app.ui.is_open("change"):
				app.ui.close("change")
		"repair":
			n.mend(e.kind)
		"card":
			n.read("tonight")
		"lodger":
			if e.what == "under":
				n.put_away()
		"doom":
			n.doom(e)
		"incident":
			if app.settings.value("shake"):
				app.world.stage.shake(SHAKES.get(e.species, 0.0))
		"keepsake":
			gifts.append({"species": e.species, "g": e.g})
			if gifts.size() == 1:
				_gift(n)
		"board":
			n.finale("left")
		"stay":
			n.finale("stayed")
		"over":
			n.close_up()


## The floor gives somebody away for the first time.
func reveal(g: Guest) -> void:
	_slow_for = 2.4
	_look(Vector3(g.x + 0.5, 0.4, g.z + 1.0), 4.4, 2.4)
	app.sound.play("reveal")
	app.came.emit("reveal")


## Somebody hands something back: everything waits, and the camera goes to them.
func _gift(n: NightMode) -> void:
	var g: Guest = gifts[0].g
	n.night.frozen = true
	_look(Vector3(g.x + 0.4, 0.4, g.z + 0.7), 4.3, INF)
	await app.wait(BEAT)
	if n.on and gifts:
		app.ui.close("who")
		app.ui.open("keepsake", {"species": gifts[0].species, "name": app.save.name})
		app.came.emit("card")


func taken(called: String, n: NightMode) -> void:
	if not gifts:
		return
	var sp: String = gifts.pop_front().species
	if sp == "signal" and called:
		app.save.name = called
	if app.world.clerk:
		app.world.clerk.add_keepsake(sp)
		app.world.clerk.cheer()
	_look_away()
	n.night.frozen = false
	if gifts:
		_gift(n)


## Locking up: one after another, each a little higher.
func tube_out(i: int) -> void:
	var at := Shop.tube_spots(Shop.dims(app.save).w, Shop.dims(app.save).d)
	app.sound.play("tube_off", Vector3(at[i][0], 2.5, at[i][1]) if i < at.size() else null, {"gain": 0.7, "pitch": 1.0 + i * 0.03})


func touch(on: bool) -> void:
	if app.mode is NightMode and app.mode.coach:
		app.mode.coach.touch = on


## With a signal in the shop and the mop on the floor, the radio finds the clerk's own song.
func _own_song() -> void:
	if not app.sound.radio.has_method("own"):
		return
	var n: NightMode = app.mode if app.mode is NightMode and app.mode.running() else null
	app.sound.radio.call("own", n != null and n.night.clerk.mopping and n.night.guests.any(func(g: Guest) -> bool:
		return g.species == "signal" and g.state != "riding" and g.state != "gone"))


# ------------------------------------------------------------- the camera

func _look(at: Vector3, view: float, secs: float) -> void:
	focus = {"target": at, "view": view, "t": secs}
	app.ui.hud.looking = true


## Across the counter from somebody, for as long as it takes.
func sit_with(g: Guest) -> void:
	var p := TalkScreen.pose(g, app.get_viewport().get_visible_rect().size)
	_look(p.target, p.view, INF)


## While something is being pointed out: {at, view}, or {} to go back. The clerk waits.
var showing := false

func show(what: Dictionary) -> void:
	if what:
		if not focus or showing:
			showing = true
			_look(what.at, what.view, INF)
	elif showing:
		showing = false
		_look_away()


## Close to a machine, with both hands on it. The clerk would stand in the way.
func work_at(pose: Dictionary) -> void:
	focus = {"target": pose.target, "pose": pose, "t": INF}
	app.ui.hud.looking = true


## Where the ears are during the last thing that happens tonight.
func focus_of_kill() -> Vector3:
	return app.mode.kill.at + Vector3.UP if app.mode is NightMode and app.mode.kill else Vector3.ZERO


func stand_up() -> void:
	_look_away()


func _look_away() -> void:
	focus = {}
	app.ui.hud.looking = false


## Send the camera wherever it belongs now. `cut`: it is there already.
func frame(cut := false) -> void:
	var s := app.world.stage
	if app.mode is NightMode and app.mode.kill:
		# It knows best where to look.
		s.go(app.mode.kill.shot(), 0.0)
		app.world.deep = 0.0
		_at = "kill"
		return
	var w := _wish()
	if w.has("pose") and (cut or w.id != _at):
		s.go(w.pose, 0.0 if cut else w.get("secs", HOME))
	_at = w.id
	if w.has("pose"):
		# Leaning is counted from wherever the camera is on its way, or it would lean and travel at once.
		s.follow((s._pose.target as Vector3) + (w.get("lean", Vector3.ZERO) as Vector3))
		if cut:
			s.go({}, 0.0)
	app.world.deep = 1.0 if focus and not focus.has("pose") or w.get("deep", false) else 0.0


## {id, pose, secs, lean, deep}. The camera only moves when the id changes.
func _wish() -> Dictionary:
	var wh := app.get_viewport().get_visible_rect().size
	var id := "%s %dx%d" % [app.mode.name, wh.x, wh.y]
	if app.mode is TitleMode:
		return {"id": id, "pose": TitleMode.Roof.POSE if app.mode is TitleMode else Stage.TITLE}
	if app.mode is EndingMode:
		return (app.mode as EndingMode).shot
	var dm := Shop.dims(app.save)
	if app.mode is DayMode:
		var pose := over_the_floor(dm, wh, (app.mode as DayMode).covered())
		var m := (app.mode as DayMode).mirror
		if m:
			pose = before_the_mirror(m, wh, (app.mode as DayMode).covered())
		return {"id": "%s %s" % [id, pose], "pose": pose, "secs": 0.5}
	if focus.has("pose"):
		return {"id": "work %s" % focus.target, "pose": focus.pose, "secs": 0.45}
	if focus:
		return {"id": "at %s" % focus.target, "pose": {"target": focus.target, "yaw": YAW, "pitch": PITCH, "view": focus.view}, "secs": NEAR}
	var c: Clerk = (app.mode as NightMode).night.clerk
	if c.outside and c.z < 0.0:
		return {"id": id + " street", "pose": {"target": Vector3(5, 0.6, -0.6), "yaw": YAW, "pitch": PITCH, "view": 7.4}}
	# An upright window can't take in the whole floor, so the picture follows the clerk about more, and sits lower,
	# nearer the thumbs, with the road above it.
	var upright := wh.x < wh.y
	var pose := Stage.play(dm.w, dm.d)
	var home: Vector3 = pose.target
	if upright:
		var up: float = 0.075 * pose.view * pull(wh) / sin(deg_to_rad(PITCH))
		pose.target = home - Vector3(sin(deg_to_rad(YAW)), 0, cos(deg_to_rad(YAW))) * up
	var lean := Vector3((c.x - home.x) * (0.42 if upright else 0.12), 0, (maxf(-1.0, c.z) - home.z) * (0.4 if wh.y < 460.0 else 0.14))
	return {"id": "%s %d %d" % [id, dm.w, dm.d], "pose": pose, "lean": lean}


## How far a narrow window makes the camera step back. The stage does that by itself.
static func pull(wh: Vector2) -> float:
	return lerpf(1.0, maxf(1.0, 1.28 / (wh.x / wh.y)), 0.8)


## Somebody on the open floor, their feet in the middle of whatever the panel leaves free: all of them above it, and below
## it whatever the floor makes of them.
static func before_the_mirror(at: Dictionary, wh: Vector2, taken: Vector2) -> Dictionary:
	const TALL := 3.7
	var k := deg_to_rad(YAW)
	var right := TALL * taken.x / wh.y / 2.0
	return {"target": Vector3(at.x + cos(k) * right, 0.05, at.z - sin(k) * right), "yaw": YAW, "pitch": PITCH, "view": TALL}


## Somebody from the knees up, in the middle of whatever is left of the picture. `taken`: shares of it, on the right and
## from below.
static func portrait(at: Vector2, wh: Vector2, taken: Vector2) -> Dictionary:
	const TALL := 1.62
	var k := deg_to_rad(YAW)
	var right := TALL * wh.x / wh.y * taken.x / 2.0
	var t := Vector3(at.x + cos(k) * right, 0.9 - TALL * taken.y / 2.0, at.y - sin(k) * right)
	return {"target": t, "pose": {"target": t, "yaw": YAW, "pitch": 11.0, "view": TALL / (1.0 - taken.y)}, "t": INF}


## The whole floor plan, in whatever the panel leaves free. `taken`: pixels on the right and along the bottom.
static func over_the_floor(dm: Shop.Dims, wh: Vector2, taken: Vector2) -> Dictionary:
	const STEEP := 47.0
	var c := cos(deg_to_rad(YAW))
	var k := sin(deg_to_rad(YAW))
	var p := sin(deg_to_rad(STEEP))
	var wide := (dm.w * c + dm.d * k + 1.7) / maxf(0.2, (wh.x - taken.x) / wh.y)
	var tall := ((dm.w * k + dm.d * c) * p + 2.2) / maxf(0.2, 1.0 - taken.y / wh.y)
	var view := maxf(wide, tall)
	var right := view * taken.x / wh.y / 2.0
	var down := view * taken.y / wh.y / 2.0 / p
	return {
		"target": Vector3(dm.w / 2.0 + right * c + down * k, 0.7, dm.d / 2.0 - right * k + down * c), "yaw": YAW, "pitch": STEEP, "view": view / pull(wh),
	}
