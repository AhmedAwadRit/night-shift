class_name World
extends Node3D
## Everything you see in the shop and the street that is not the light, a model or the interface:
## the room, what stands in it, what is for sale, everybody, the bus and the small things that fly
## about. It owns the stage and shows any state of the rules. It never changes them.
##
##   var world := World.new()
##   add_child(world)                          world.stage is the picture and the camera
##   world.set_save(save)                      the shop as this save has it
##   world.start_night(night)
##
## Each frame of a night, with the rules stepping at a fixed length:
##
##   left += dt
##   while left >= STEP:
##       world.keep()                          remember where everybody is, to move smoothly from
##       night.update(STEP, input)
##       for e in night.events: world.hear(e); …sound, interface, camera…
##       night.events.clear()
##       left -= STEP
##   world.update(dt, real, left / STEP)       dt 0 while paused, slowed while time is slow
##
## A page on what does what: README.md beside this file.

## One of the tubes goes dark while locking up (lights_out). `i` counts from the west, north row first.
signal tube_out(i: int)
## A foot has come down where it can be heard: [species, place]. Only if somebody asks for them.
signal stepped(species: String, at: Vector3)
## A moment inside what somebody is doing, for the ears: step_l, step_r, shuffle, touch, beep, drawer …
## as in docs/native/ANIMATION_LIBRARY.md. `who` is the Guest or the Clerk of the rules.
signal marked(mark: String, who: RefCounted)
## A car comes along the far lane and will be in front of the shop in so many seconds.
signal car_coming(car: Node3D, in_front: float)

## The picture: camera, fades, shake, screen places. Use it directly for all of those.
var stage: Stage
## Things thrown about: burst(), fly(). See view/fx/fx.gd.
var fx: WorldFx
## The clerk, or null while nobody stands in the shop. See view/guests/clerk_view.gd.
var clerk: ClerkView
## The night being shown, or null.
var night: Night
## What is being done to the clerk just now, or null. Until it is freed the clerk, whoever does it and the
## lamps are its business. See view/kills/kill_scene.gd.
var kill: KillScene

## What lives in the dirt, for as long as there is a night that has one. Only the floor shows it.
var _lodger: LodgerView

## No lamp, tube, sign or street light flickers. (Setting: Flickering lamps off.)
var calm := false : set = _set_calm
## How much confetti: 1 all, 0 none. (Setting: less movement.)
var confetti := 1.0 : set = _set_confetti
## Show the shelves as they will be after tomorrow's delivery. start_day() turns it on.
var planned := false
## How light it is outside when no night is running to say so. start_day() sets it.
var daylight := 0.0
## 0 to 1: overrides the hour outside, for the endings. Less than 0: the hour decides.
var sky := -1.0
## 0 to 1: how far the floor gives itself over to being a mirror, for close-ups. Eases there.
var deep := 0.0

const Shell := preload("res://view/room/shell.gd")
const Fittings := preload("res://view/room/fittings.gd")
const Marks := preload("res://view/room/marks.gd")
const Models := preload("res://view/room/models.gd")
const Street := preload("res://view/street/street.gd")
const Ice := preload("res://view/room/ice.gd")
const PunchClock := preload("res://view/room/punch_clock.gd")
const Hung := preload("res://view/room/hung.gd")
const Computer := preload("res://view/room/computer.gd")
const Boxes := preload("res://view/room/boxes.gd")
const NightThings := preload("res://view/room/night_things.gd")
const LodgerView := preload("res://view/guests/lodger_view.gd")

const MONEY := ["#ffe14a", "#fff6c8", "#ffb21e"]
const BULB := ["#ffffff", "#ffe9b8", "#ffd34d"]
const SALT := ["#ffffff", "#e8f4f8"]
## Where the clerk waits while the shop is shut, and what the clock says then.
const IDLE_AT := Vector2(0.55, 3.2)
const SHUT_AT := 21 * 60 + 45
## Drawn pixels brackets breathe by, and how fast.
const BREATH := 0.035

var _save: Save
var _shell: Shell
var _punch: PunchClock
var _computer: Computer
var _boxes := Boxes.new()
var _shell_key := ""
var _floor_key := ""
var _fittings: Fittings
var _hung := Hung.new()
var _marks: Marks
var _tonight := NightThings.new()
var _street: Street
var _ice: Ice
var _people := Node3D.new()
var _views: Dictionary[int, GuestView] = {}
var _idle: Clerk
var _porter: PorterView
var _grime: Grime
## The floor as it was before the clerk was put in the middle of it to be looked at.
var _dry := PackedByteArray()
var _machines: Array[SlotRef] = []
var _front := false
var _held_open := false
var _door := 0.0
var _door_stay := 0.0
var _clock := float(SHUT_AT)
var _light := 0.0
var _deep := 0.0
var _t := 0.0
var _seen_t := 0.0
var _locking := 0.0
var _glow := PackedFloat32Array()
var _flick := PackedFloat32Array()
var _dead := PackedByteArray()
## Seconds each tube still stays dark for no reason. See fail().
var _failing := PackedFloat32Array()
var _standing: Array = []
## Those the rules have let go of, on their way up into the bus.
var _boarding: Array[GuestView] = []
## Things to do a moment later: [seconds left, what].
var _later: Array = []


func _init() -> void:
	name = "World"
	stage = Stage.new()
	add_child(stage)
	fx = WorldFx.new()
	_fittings = Fittings.new(stage, fx)
	_marks = Marks.new()
	_ice = Ice.new()
	_street = Street.new(stage)
	_street.car_coming.connect(car_coming.emit)
	_people.name = "People"
	for n: Node in [_street, _fittings, _hung, _people, _ice, fx, _marks, _boxes, _tonight]:
		stage.world.add_child(n)


func _ready() -> void:
	Body.get_ready()
	GuestView.Cloth.prepare()


# ------------------------------------------------------------------ the shop

## Show this shop: room size, walls, floor, sign, counter, every fitting and all goods. Rebuilds
## only what is different from last time. Call it whenever anything in the save has changed.
func set_save(save: Save) -> void:
	var known := _save == save
	_save = save
	var dm := Shop.dims(save)
	var st := save.style
	var key := "%dx%d %s %d %s %s %d" % [dm.w, dm.d, st.wall, st.wall_pal, st.sign, st.sign_color, save.backbar.size()]
	var built := key != _shell_key
	if built:
		_shell_key = key
		_build(dm)
	_lay_floor()
	# Whatever is new since the last time this same shop was shown has just been put there.
	if _fittings.set_out(save, known) or built:
		stage.furnish(_fittings.solids())
	_hung.set_out(save, _shell, _fittings.counter.node if _fittings.counter else null, stage)
	stage.lamps.tint = Data.DECOR[save.hung.light].tint if save.hung.has("light") else Color.WHITE
	_fittings.till(save.money)
	stock()


func _build(dm: Shop.Dims) -> void:
	if _shell:
		_shell.queue_free()
		stage.world.remove_child(_shell)
	stage.room(dm.w, dm.d)
	var top := "ceiling_%dx%d" % [dm.w, dm.d]
	if Models.real("shop", top):
		stage.ceiling(Models.get_one("shop", top))
	_shell = Shell.new(dm.w, dm.d, _save)
	stage.world.add_child(_shell)
	_punch = PunchClock.new()
	_punch.position = Vector3(0.02, PunchClock.HIGH, dm.d - Night.CLOCK_IN)
	_shell.add_child(_punch)
	_computer = Computer.new()
	_computer.position = Vector3(0.02, Computer.HIGH, dm.d - Night.COMPUTER)
	_shell.add_child(_computer)
	_shell.front.visible = _front
	_shell.clock(_clock)
	_shell.open(_door)
	var pal := Shell.pal_of(_save)
	stage.walls(Color(pal[0]).lerp(Color(pal[1]), 0.45))
	stage.still(_shell.still() + [_street.stop])
	var n := Stage.tube_spots(dm.w, dm.d).size()
	_glow.resize(n)
	_glow.fill(1.0)
	_flick.resize(n)
	_flick.fill(0.0)
	_dead.resize(n)
	_dead.fill(0)
	_failing.resize(n)
	_failing.fill(0.0)


func _lay_floor() -> void:
	var st := _save.style
	var tier: int = _save.up.get("floor", 0)
	var key := "%s %d %d" % [st.floor, st.floor_pal, tier]
	if key == _floor_key:
		return
	_floor_key = key
	var f: Data.FloorStyle = Data.FLOORS[0]
	for q in Data.FLOORS:
		if q.kind == st.floor:
			f = q
	stage.floor_look(f.kind, f.pals[st.floor_pal if st.floor_pal < f.pals.size() else 0], tier)


## A tidy shop between nights, the clerk behind the counter. `light` is how light it is outside. `about`: boxes that stand
## about because somebody is only rearranging things before opening time.
func start_day(light := 0.24, about: Array[GoodsBox] = []) -> void:
	end_night()
	# Goods that are counted are shown as they are.
	planned = not _save.finite
	daylight = light
	_light = light
	_deep = 0.0
	stock()
	# Swept, not mopped.
	var dm := Shop.dims(_save)
	var g := Grime.new(dm.w, dm.d)
	var r := Rng.new(3)
	for i in 4:
		g.splash(r.range(2, dm.w), r.range(1, dm.d), 0.8, 0.08, 0.0, r)
	_dry = PackedByteArray()
	_show_floor(g)
	_boxes.show_all(about, 0.0, true)
	_idle = Clerk.new()
	_idle.x = IDLE_AT.x
	_idle.z = IDLE_AT.y
	_idle.heading = PI / 2.0
	_dress()
	_clock = SHUT_AT
	_shell.clock(_clock)


## Show this night from here on: its goods, its floor, its people as they come, its bus.
func start_night(n: Night) -> void:
	end_night()
	_deep = 0.0
	_light = 0.0
	night = n
	_fittings.by_hand = n.rules.by_hand
	stock()
	_show_floor(n.grime)
	for s in n.slots:
		if Shop.is_machine(s.kind):
			_machines.append(s)
	_dress()
	_clock = n.clock
	_shell.clock(_clock)
	_punch.wait_for_it(n.phase == "prep")
	_boxes.show_all(n.boxes, 0.0, true)
	_tonight.begin(self, n)
	_get_models_in()


## Everybody goes, the street is empty, nothing flies. start_night() and start_day() do it first.
func end_night() -> void:
	if kill:
		kill.queue_free()
		kill = null
	for v: GuestView in _views.values() + _boarding:
		v.queue_free()
	_views.clear()
	_boarding.clear()
	_later.clear()
	if clerk:
		clerk.queue_free()
		clerk = null
	_tonight.clear()
	if _porter:
		_porter.queue_free()
		_porter = null
	night = null
	_idle = null
	planned = false
	sky = -1.0
	deep = 0.0
	_locking = 0.0
	_dead.fill(0)
	_failing.fill(0.0)
	_machines.clear()
	_boxes.clear()
	_ice.clear()
	fx.clear()
	_street.clear()
	stage.power(1.0)
	stage.set_people([])
	_marks.ring(Vector2(), Vector2())
	_marks.unplan()


## Read the models of everybody who comes tonight, in the background, so that nothing stands
## still when they do.
func _get_models_in() -> void:
	var want := {}
	for p in night.everybody():
		want[p.species] = true
	var files := PackedStringArray()
	for sp: String in want:
		files.append_array(GuestView.files(sp))
	for p in night.everybody():
		if p.costume:
			files.append(Models.path("people", GuestView.Looks.suit(p.costume, posmod(p.seed, 997))))
	for v in night.visits:
		if v.pax.folk:
			files.append_array(GuestView.Looks.files_of(v.pax.folk))
	if night.rules.danger:
		files.append_array(KillScene.files())
	for path in files:
		if not Body.from_disk and ResourceLoader.exists(path):
			ResourceLoader.load_threaded_request(path)


## Locking up: the tubes go out one by one, the first after 0.9 s. `tube_out` says when.
func lights_out() -> void:
	_locking = 0.01


## The clerk again, in what the save has them wearing. For a new apron.
func redress() -> void:
	if clerk:
		_dress()
		clerk.cheer()


## Whoever took over from the last one is nobody yet: nothing in the floor but the apron.
func _dress() -> void:
	if clerk:
		clerk.queue_free()
	clerk = ClerkView.new()
	_people.add_child(clerk)
	clerk.dress(self, _save.style.apron, _save.found if _save.ended != "left" else [])


## The street in front: roof, sign and the walls the play view leaves out. For the title and the
## leaving ending.
func front(on: bool) -> void:
	if _front == on:
		return
	_front = on
	_street.front(on)
	stage.beside(not on)
	if _shell:
		_shell.front.visible = on
		stage.still(_shell.still() + [_street.stop])


## Hold the shop's doors open, for the title and the endings.
func hold_door(on: bool) -> void:
	_held_open = on


## The till on the counter shows this many euros. set_save() does it as well.
func till(money: float) -> void:
	_fittings.till(money)


# ------------------------------------------------------------------ every frame

## Before every step of the rules: remembers where everybody is.
func keep() -> void:
	if not night:
		return
	_street.keep(night)
	if _porter and night.porter:
		_porter.was = Vector2(night.porter.x, night.porter.z)
	if clerk:
		clerk.was = Vector2(night.clerk.x, night.clerk.z)
	for id: int in _views:
		var v := _views[id]
		v.was = Vector2(v.guest.x, v.guest.z)


## Once a frame. `dt` is how much time passed in the shop, 0 when it stands still. `shown` is how
## much passed for the picture, the usual if left out. `between` is how far the picture is from the
## step before the last towards the last one, 0 to 1.
func update(dt: float, shown := -1.0, between := 1.0) -> void:
	if shown < 0.0:
		shown = dt
	_t += dt
	_seen_t += shown
	if not _shell:
		return
	_due(dt)
	if kill:
		kill.tick(dt)
	if night:
		_guests(dt, between)
		if clerk and not kill:
			clerk.tick(night.clerk, dt, between)
			if clerk._crate and night.rules.finite:
				Boxes.fill(clerk._crate, night.clerk.box, night.clerk.crate)
		_boxes.show_all(night.boxes, dt)
		_delivered(dt, between)
		_things()
	elif clerk and _idle and not kill:
		clerk.was = IDLE_AT
		clerk.tick(_idle, dt, 1.0)
	_lodge(dt)
	_outside(dt, between)
	_tubes(dt)
	var power := (night.power if night else 1.0) * (kill.power if kill else 1.0)
	_shell.tick(dt, power)
	stage.power(power)
	_fittings.tick(_t, dt, power)
	_hung.tick(dt, _clock)
	_tonight.tick(dt, power)
	if _grime and _grime.changed:
		_grime.changed = false
		stage.set_grime(_grime.data, _grime.w, _grime.h)
	if _deep != deep:
		_deep = lerpf(_deep, deep, 1.0 - exp(-3.0 * shown)) if absf(_deep - deep) > 0.002 else deep
	stage.close_up(_deep)
	_stand()
	fx.tick(dt)


## Whoever brings the boxes, while they are out of their van.
func _delivered(dt: float, between: float) -> void:
	var d := night.porter
	if not d or not d.walks():
		if _porter:
			_porter.queue_free()
			_porter = null
		return
	if not _porter:
		_porter = PorterView.new()
		_people.add_child(_porter)
		_porter.was = Vector2(d.x, d.z)
	_porter.tick(d, dt, between)


## Do this in so many seconds of the shop's time, unless one of `whose` has gone by then: then
## `instead` is done at once, or nothing.
func later(secs: float, what: Callable, whose: Array, instead := Callable()) -> void:
	_later.append([secs, what, whose.map(func(o: Object) -> int: return o.get_instance_id()), instead])


func _due(dt: float) -> void:
	if _later.is_empty():
		return
	var all := _later
	_later = []
	for l: Array in all:
		l[0] -= dt
		var here: bool = l[2].all(func(id: int) -> bool:
			var o := instance_from_id(id) as Node
			return o != null and not o.is_queued_for_deletion())
		if not here:
			if l[3].is_valid():
				l[3].call()
		elif l[0] > 0.0:
			_later.append(l)
		else:
			l[1].call()


func _outside(dt: float, between: float) -> void:
	var want := daylight
	if sky >= 0.0:
		want = sky
	elif night:
		# The last hour of the night gets light by itself. Early evening is only half dark.
		want = 0.45 if night.phase == "last" else clampf((night.clock - 1715.0) / 85.0, 0.0, 1.0)
	_light = lerpf(_light, want, 1.0 - exp(-1.5 * dt))
	stage.dawn(_light)
	# From above it falls in front of everything, so it thins out for the day view.
	stage.rain(maxf(0.0, 1.0 - _light * 1.4) * (0.5 if _idle and not _front else 1.0))
	_street.tick(night, _t, dt, between)
	var near := _held_open
	if night and not kill:
		for g in night.guests:
			if g.state != "riding" and absf(g.x - Night.DOOR_X) < 1.2 and absf(g.z) < 1.25:
				near = true
		var d := night.porter
		near = near or d and d.walks() and absf(d.z) < 1.25 and absf(d.x - Night.DOOR_X) < 1.2
		var c := night.clerk
		near = near or c.outside and absf(c.z) < 1.3 and absf(c.x - Night.DOOR_X) < 1.4
		_shell.at_curtain(_from_curtain())
	# It stays a moment after the last one, so that nobody at the edge makes it change its mind.
	_door_stay = 0.8 if near else maxf(0.0, _door_stay - dt)
	near = _door_stay > 0.0
	var to := 1.0 if near else 0.0
	if _door != to:
		_door = lerpf(_door, to, 1.0 - exp(-(11.0 if near else 5.0) * dt)) if absf(_door - to) > 0.002 else to
		_shell.open(_door)


## How far the clerk is from the stockroom's doorway.
func _from_curtain() -> float:
	return Vector2(night.clerk.x - Shop.STOCK_X, night.clerk.z - Shop.stock_z(night.dm.d)).length() if night else 99.0


func _tubes(dt: float) -> void:
	if _locking > 0.0:
		_locking += dt
	for i in _glow.size():
		var out := _locking > 0.9 + i * 0.34
		if out and not _dead[i]:
			_dead[i] = 1
			tube_out.emit(i)
		var want := 0.0 if out or _failing[i] > 0.0 else night.tubes[i] if night and i < night.tubes.size() else 1.0
		if _failing[i] > 0.0:
			_failing[i] -= dt
			if _failing[i] <= 0.0:
				flicker(i)
		_glow[i] = lerpf(_glow[i], want, 1.0 - exp(-(26.0 if out else 9.0) * dt))
		_flick[i] = maxf(0.0, _flick[i] - dt * 2.6)
		var buzz := 0.35 if _flick[i] > 0.0 and sin(_t * 71.0 + i * 9.0) + sin(_t * 43.0) > 0.1 else 1.0
		stage.tube(i, _glow[i] * (kill.tube(i) if kill else buzz * (_lodger.dim(i, night.lodger) if _lodger and night else 1.0)))


## Once it takes the clerk, the scene has one of its own.
func _lodge(dt: float) -> void:
	var l := night.lodger if night and not kill else null
	if not l:
		if _lodger:
			_lodger.queue_free()
			_lodger = null
		return
	if not _lodger and l.state != "away":
		_lodger = LodgerView.new()
		_lodger.world = self
		stage.world.add_child(_lodger)
	if _lodger:
		_lodger.tick(l, clerk.place if clerk else Vector3(), dt)


## Machines at work, ice on the floor, the flap in the counter, the clock.
func _things() -> void:
	for s in _machines:
		var o := _fittings.one(s.uid)
		if o:
			o.busy = night.brewing(s)
			# Worked by hand it is always ready.
			o.ready = maxi(s.state.qty, int(night.rules.by_hand))
	_ice.show_zones(night.zones)
	if clerk:
		var c := night.clerk
		_fittings.counter.lifted = 1.0 if absf(c.x - 1.5) < 0.95 and absf(c.z - 1.5) < 0.62 else 0.0
	if _clock != night.clock:
		_clock = night.clock
		_shell.clock(_clock)


func _guests(dt: float, between: float) -> void:
	var made := false
	for g in night.guests:
		var v: GuestView = _views.get(g.id)
		if not v:
			# Those still on the bus are got ready one at a time.
			if g.state == "riding" and made:
				continue
			v = GuestView.new()
			_people.add_child(v)
			v.meet(g, self)
			_views[g.id] = v
			made = true
		if not kill or not kill.owns(v):
			v.tick(dt, between)
	if _views.size() != night.guests.size():
		for id: int in _views.keys():
			if not _views[id].guest in night.guests:
				_boarding.append(_views[id])
				_views.erase(id)
	for i in range(_boarding.size() - 1, -1, -1):
		if _boarding[i].board(dt):
			_boarding[i].queue_free()
			_boarding.remove_at(i)


## Everyone on the tiles gets a clear patch to be seen in, whatever the pattern.
func _stand() -> void:
	_standing.clear()
	for id: int in _views:
		var v := _views[id]
		if v.visible and v.place.z > -0.4:
			_standing.append(Vector4(v.place.x, v.place.z, v.high, v.half))
	if clerk and clerk.visible:
		_standing.append(Vector4(clerk.place.x, clerk.place.z, clerk.tall(), 0.26))
	stage.set_people(_standing)


func _show_floor(g: Grime) -> void:
	_grime = g
	g.changed = false
	stage.set_grime(g.data, g.w, g.h)


## What an event of the rules looks like in the shop: counts, things flying, coins, the till drawer,
## the pickled things on the floor. Call it for every event, before asking for any place below.
## Sound, words and camera are not in here.
## Where something lies on the counter for this guest.
func serve_place(g: Guest) -> Vector3:
	var v: GuestView = _views.get(g.id)
	return _fittings.serve_at(g.spot, v.place.z if v else g.z)


func hear(e: Dictionary) -> void:
	var v: GuestView = _views.get(e.g.id) if e.get("g") else null
	_tonight.hear(e)
	match e.e:
		"take":
			# The shelf is one short at once: the thing itself goes with the hand.
			var from := slot_place(e.ref)
			count(e.id)
			_fittings.use(e.ref.uid, e.ref.index)
			if clerk:
				clerk.take(e.id, from)
		"putback":
			if clerk:
				clerk.put(e.id, slot_place(e.ref) if e.ref else Vector3(0.35, 0.3, night.clerk.z), count.bind(e.id))
			elif e.ref:
				count(e.id)
		"restock":
			_restock(e.ref)
		"stocked":
			var to := slot_place(e.ref) + Vector3(randf_range(-0.14, 0.14), 0, 0)
			var from := clerk._crate.global_position + Vector3(0, 0.2, 0) if clerk and clerk._crate else hands_place()
			fx.fly(e.id, from, to, 0.2, 0.3, count.bind(e.id))
		"ready":
			count(e.ref.state.product)
		"sold-out":
			count(e.id)
		"impulse":
			var from := slot_place(e.ref)
			count(e.id)
			_fittings.use(e.ref.uid, e.ref.index)
			if v:
				v.pick(e.id, from)
		"coin":
			_fittings.use(_nearest(e.x, e.z))
			if v:
				v.act("pay", Vector3(e.x, 1.0, e.z))
				fx.coins(v.hands_at(), Vector3(e.x, 0.95, e.z), 1)
		"hand", "half":
			# It changes hands now. The money comes later, or with the last of several.
			if v:
				_hand_over(e.id, v, false)
		"serve":
			_serve(e, v)
			if v and v.guest.folk:
				GuestView.Guise.served(v)
		"tap":
			if v:
				v.tap(e.down)
		"knock":
			var from := slot_place(e.ref)
			count(e.id)
			fx.fly(e.id, from, Vector3(from.x + randf_range(-0.7, 0.7), 0.05, from.z + 0.5 + randf() * 0.4), 0.5, 0.5)
		"tube":
			flicker(e.i)
			var at := Vector3(night.tube_at[e.i][0], 2.7, night.tube_at[e.i][1])
			if e.on:
				if clerk:
					clerk.body.act("tube", Vector3(at.x, 1.7, at.z))
				fx.burst(at - Vector3(0, 0.9, 0), {n = 10, colours = BULB, speed = 0.7, up = 0.5, gravity = 1.0, life = 0.7, size = 0.045, glows = true})
			else:
				fx.burst(at, {n = 16, colours = BULB, speed = 0.9, up = -0.2, gravity = 5.0, life = 0.9, size = 0.045, glows = true, spread = 0.3})
		"salted":
			if clerk:
				clerk.body.act("salt")
				fx.burst(clerk.hands_at(), {n = 22, colours = SALT, speed = 1.3, up = 1.0, life = 0.7, size = 0.04, spread = 0.1})
		"crate":
			# An empty crate folded up at the far end of the shop moves no curtain.
			if _from_curtain() < 1.6:
				_shell.brush()
		"alight":
			if v:
				v.act("alight")
		"ask", "talk":
			if v:
				# Spoken to for the first time, they only look up: what they want comes with "ask".
				if not e.get("first", false):
					v.act("ask")
				if e.e == "talk" and clerk:
					clerk.body.say(0.7)
		"hail":
			if v:
				v.act("hail")
		"bell":
			if v:
				v.act("bell")
		"clock-in":
			if clerk:
				clerk.body.act("clock_in", Vector3(0.14, PunchClock.HIGH, _punch.position.z))
			later(0.5, _punch.stamp, [_punch])
		"refuse":
			if v:
				v.act("reject")
		"strand", "walkout":
			if v:
				v.act("upset")
		"keepsake":
			if v:
				v.act("give")


## The hand-over: the thing goes from hand to hand, coins go the other way, the drawer opens.
func _serve(e: Dictionary, v: GuestView) -> void:
	var till_ := till_place()
	if not v:
		return
	var at_till := _at_till(v)
	var over := (clerk.hands_at() + v.hands_at()) * 0.5 if clerk else v.hands_at()
	if not e.get("handed", false):
		_hand_over(e.get("given", e.id), v)
	elif clerk and at_till and not clerk.body.busy():
		clerk.body.act("till")
	fx.burst(Vector3(1.7, 1.15, v.place.z) if at_till else over, {n = 14 if e.perfect else 6, colours = MONEY, speed = 1.1, up = 2.6, life = 0.6, size = 0.045, glows = true})
	var n := clampi(2 + int(e.price / 2.0), 2, 5)
	v.pay(till_ if at_till else (clerk.hands_at if clerk else till_), n)
	if at_till:
		_fittings.counter.used = 1.0


func _at_till(v: GuestView) -> bool:
	return v.place.x < 3.2 and v.place.x > 2.0 and night.clerk.x < 1.4


func _hand_over(id: String, v: GuestView, paid := true) -> void:
	if clerk:
		clerk.give(id, v, _fittings.serve_at(v.guest.spot, v.place.z) if _at_till(v) else null, paid)
	else:
		v.receive(id)


## From the crate, or out of a helper's hands.
func _restock(ref: SlotRef) -> void:
	var id := ref.state.product
	var to := slot_place(ref)
	var who: GuestView
	for i: int in _views:
		var v := _views[i]
		if v.guest.state == "helping" and v.carries(id) and Vector2(v.place.x - ref.x, v.place.z - ref.z).length() < 1.7:
			who = v
	if who:
		who.put(id, to, count.bind(id))
	elif clerk:
		clerk.fill(id, to, count.bind(id))
	else:
		count(id)


## Which fitting stands at this place.
func _nearest(x: float, z: float) -> int:
	var best := -99
	var bd := 1.3
	for p in _save.fixtures:
		var f := Shop.footprint(p.kind, p.rot)
		var d := Vector2(p.x + f.w / 2.0 - x, p.z + f.d / 2.0 - z).length()
		if d < bd:
			bd = d
			best = p.uid
	return best


# ------------------------------------------------------------------ people

## How a guest of the rules looks at present, or null if not on the scene (still on the bus).
func guest(g: Guest) -> GuestView:
	return _views.get(g.id) if g.state != "riding" else null


# ------------------------------------------------------------------ goods

## Set out everything on every shelf again, from the save.
func stock() -> void:
	if _save:
		_fittings.stock(_save, planned)


## Put as many of this product on its shelves as the rules say there are.
func count(product: String) -> void:
	if _save:
		_fittings.count(product, _save, planned)


# ------------------------------------------------------------------ light

## Make a tube flicker for a moment. Nothing if calm.
func flicker(i: int, how_much := 1.0) -> void:
	if not calm and i >= 0 and i < _flick.size():
		_flick[i] = maxf(_flick[i], how_much)


## A tube goes dark for so many seconds and has trouble coming back. Nothing if calm.
func fail(i: int, secs: float) -> void:
	if not calm and i >= 0 and i < _failing.size():
		_failing[i] = secs


## The road and what is on it: a bus without a night for the title, and whether one can cross. See street.gd.
func road() -> Street:
	return _street


# ------------------------------------------------------------------ pointing

## What stands under a point of the screen: {uid, index} for a product place, a uid of -1 for the
## shelves behind the till, or {uid, index = 0} for a fitting without places. Empty for nothing.
func at(screen: Vector2) -> Dictionary:
	if not _save:
		return {}
	var ray := stage.ray(screen)
	var out := {}
	var bd := INF
	for p in _save.fixtures:
		var f := Shop.footprint(p.kind, p.rot)
		var hit: Variant = AABB(Vector3(p.x + 0.06, 0, p.z + 0.06), Vector3(f.w - 0.12, Data.FIXTURES[p.kind].height, f.d - 0.12)).intersects_ray(ray[0], ray[1])
		if hit == null or ray[0].distance_to(hit) >= bd:
			continue
		bd = ray[0].distance_to(hit)
		var index := 0
		var near := INF
		var tiles := Shop.slot_tiles(p)
		for i in tiles.size():
			var d := Vector2(tiles[i].x + 0.5 - hit.x, tiles[i].y + 0.5 - hit.z).length()
			if d < near:
				near = d
				index = i
		out = {"uid": p.uid, "index": index}
	for i in _save.backbar.size():
		var hit: Variant = AABB(Vector3(-0.05, 1.15, Shop.backbar_z(i) - 0.52), Vector3(0.45, 1.15, 1.04)).intersects_ray(ray[0], ray[1])
		if hit != null and ray[0].distance_to(hit) < bd:
			bd = ray[0].distance_to(hit)
			out = {"uid": -1, "index": i}
	return out


## Brackets round the thing the button would act on, as the night has it. Null for none.
func mark(n: Night) -> void:
	var t: Variant = n.clerk.target if n else null
	var where := Vector2()
	var size := 0.0
	var up := 0.0
	var at := Vector2()
	if t != null:
		var p := n.where(t)
		at = Vector2(p[0], p[1])
		match t.kind:
			"slot":
				if t.ref.uid >= 0:
					where = Vector2(t.ref.x, t.ref.z)
					size = 1.04
			"guest", "till", "invite":
				var v: GuestView = _views.get(t.guest.id)
				where = Vector2(v.place.x, v.place.z) if v else Vector2(t.guest.x, t.guest.z)
				size = 0.72
			"tube":
				where = Vector2(n.tube_at[t.i][0], n.tube_at[t.i][1])
				size = 1.3
			"box":
				where = Vector2(t.box.x, t.box.z)
				size = 0.66
			"ice":
				where = Vector2(t.zone.x, t.zone.z)
				size = 0.9
			"mop":
				where = at
				size = 0.56
			"fault":
				where = at
				size = 0.0 if n.faults.now.get("kind", "") == "fuse" else 1.0
			"phone", "basket":
				where = at
				size = 0.56
				up = 1.03
			"oven":
				where = at + Vector2(-0.06, -0.17)
				size = 0.74
				up = 1.03
	var breath := 1.0 + sin(_seen_t * 6.0) * BREATH
	if t != null and size == 0.0:
		# What hangs on the wall: how high its middle is, how high and how wide it is.
		var on: Vector3 = {"slot": Vector3(1.72, 0.62, 0.96), "stock": Vector3(1.04, 2.0, 1.0), "punch": Vector3(1.38, 0.62, 0.44), "computer": Vector3(1.16, 0.56, 0.62), "card": Vector3(1.5, 0.42, 0.34), "fault": Vector3(1.4, 0.56, 0.46)}.get(t.kind, Vector3.ZERO)
		if on:
			_marks.ring_wall(Vector3(0.1 if t.kind != "slot" else 0.3, on.x, at.y), Vector2(on.y, on.z) * breath)
			return
	_marks.ring(where, Vector2.ONE * size * breath, up)


## Brackets round a piece of floor: {x, z, w, d} in tiles. Empty for none.
func outline(patch: Dictionary) -> void:
	if patch.is_empty():
		_marks.ring(Vector2(), Vector2())
		return
	var k := 0.08 + sin(_seen_t * 5.0) * 0.04
	_marks.ring(Vector2(patch.x + patch.w / 2.0, patch.z + patch.d / 2.0), Vector2(patch.w + k, patch.d + k))


## The node of a fitting that stands in the shop.
func fixture(uid: int) -> Node3D:
	var o := _fittings.one(uid)
	return o.node if o else null


## A fitting hops, as when it has just been put down. set_save() does it for new ones.
func pop_fixture(uid: int) -> void:
	_fittings.hop(uid)


## A fitting that is not in the shop yet, for placing by hand. Move it with put(). Yours to free.
func ghost(kind: String) -> Node3D:
	var n := Models.get_one("fixtures", kind)
	Stage.show_only(n, Stage.ABOVE)
	stage.world.add_child(n)
	return n


## Stand a fitting at a tile, turned by quarters.
func put(node: Node3D, kind: String, x: float, z: float, rot: int) -> void:
	Fittings.put(node, kind, x, z, rot)


## While something is being placed: the tiles it covers, green if it fits and red if not, and
## which tiles have to stay free.
func plan(save: Save, kind: String, x: int, z: int, rot: int, fits: bool) -> void:
	_marks.plan(save, kind, x, z, rot, fits)


## Done placing.
func unplan() -> void:
	_marks.unplan()


# ------------------------------------------------------------------ places for the interface
# All of them in the world. on_screen() turns them into pixels of the viewport.

## Where a place in the world is on the screen, in pixels. Hand this to the interface.
func on_screen(place: Vector3) -> Vector2:
	return stage.to_screen(place)


## Just over the head of a guest, coat or no coat, for a speech bubble.
func bubble_place(g: Guest) -> Vector3:
	var v: GuestView = _views.get(g.id)
	return v.anchor() if v else Vector3(g.x, 1.7, g.z)


## How high a guest is from the floor, coat or no coat.
func tall(g: Guest) -> float:
	var v: GuestView = _views.get(g.id)
	return v.tall() if v else 1.6


## Where what somebody paid or was paid should rise from.
func pay_place(g: Guest) -> Vector3:
	if night and g.spot >= 0:
		return Vector3(1.7, 1.25, Shop.spot_z(g.spot, night.dm))
	var v: GuestView = _views.get(g.id)
	var at_counter: bool = v != null and v.place.x < 3.0 and v.place.x > 2.1
	return Vector3(1.7 if at_counter else g.x, 1.25, g.z)


## Where a product place's front thing stands. For prices, prompts and things that fly.
func slot_place(ref: SlotRef) -> Vector3:
	return _fittings.front_of(ref)


## Where the prompt for whatever the button would act on belongs.
func prompt_place(target: Dictionary) -> Vector3:
	match target.get("kind", ""):
		"guest":
			var g: Guest = target.guest
			return Vector3(1.5 if g.state == "waiting" else g.x, 0.95, g.z)
		"slot":
			var r: SlotRef = target.ref
			if r.uid < 0:
				return Vector3(0.3, 1.2, r.z)
			return Vector3(r.x, 0.55 if r.kind == "fridge" else 0.6 if Shop.is_machine(r.kind) else 0.2, r.z + 0.5)
		"stock":
			return Vector3(Shop.STOCK_X, 1.1, Shop.stock_z(Shop.dims(_save).d))
		"tube":
			return Vector3(night.tube_at[target.i][0], 1.0, night.tube_at[target.i][1])
		"ice":
			return Vector3(target.zone.x, 0.1, target.zone.z)
		"board":
			return Vector3(target.x, 1.2, Night.BUS.side)
		"stay":
			return Vector3(1.4, 1.2, 1.42)
		"punch":
			return Vector3(0.2, PunchClock.HIGH, _punch.position.z)
		"computer":
			return Vector3(0.3, Computer.HIGH + 0.2, _computer.position.z)
		"oven":
			return Vector3(Warmth.X - 0.1, 1.36, Warmth.place(night.dm)[1] - 0.15)
		"box":
			return Vector3(target.box.x, (target.box.level + 1) * Boxes.HIGH, target.box.z)
	return hands_place()


## Between the clerk's hands.
func hands_place() -> Vector3:
	return clerk.hands_at() if clerk else Vector3(IDLE_AT.x, 0.95, IDLE_AT.y)


## The microwave on the counter, once there is one.
func oven() -> Node3D:
	return _tonight.oven()


## The till.
func till_place() -> Vector3:
	return Vector3(1.45, 1.05, 1.42)


## The clerk by day: put somewhere to be looked at, turned this way. Nothing: back behind the counter.
## There the floor is wet: dry lino tears a reflection to pieces, and this one is odd enough whole.
func pose_clerk(at := {}) -> void:
	if not _idle or not clerk:
		return
	if _dry:
		_grime.data = _dry
		_dry = PackedByteArray()
		_grime.changed = true
	if at:
		_dry = _grime.data.duplicate()
		var way := Vector2(sin(at.get("heading", 0.0)), cos(at.get("heading", 0.0)))
		for i in 6:
			_grime.mop(at.x + way.x * i * 0.42, at.z + way.y * i * 0.42, 0.95, 1.0)
		_grime.changed = true
	_idle.x = at.get("x", IDLE_AT.x)
	_idle.z = at.get("z", IDLE_AT.y)
	_idle.heading = at.get("heading", PI / 2.0)
	clerk.was = Vector2(_idle.x, _idle.z)


func turn_clerk(by: float) -> void:
	if _idle:
		_idle.heading = wrapf(_idle.heading + by, -PI, PI)


## The middle of the best open stretch of floor for somebody to stand on and be seen in twice:
## {x, z, yaw}, for the staying ending and for trying things on.
func clearing(ways: Array[float] = [0.0, 14.0, 28.0, -14.0]) -> Dictionary:
	var best := {"x": 2.6, "z": 1.8, "yaw": 0.0}
	if not _save:
		return best
	var dm := Shop.dims(_save)
	_open = Shop.build_grid(_save)
	# Nobody sees themselves in a carpet.
	for f in _save.fixtures:
		if Data.FIXTURES[f.kind].flat:
			var fp := Shop.footprint(f.kind, f.rot)
			for a in fp.w * fp.d:
				_open.put(f.x + a % fp.w, f.z + a / fp.w, 1)
	var top := -1.0
	var z := 1.4
	while z < dm.d - 1.8:
		var x := 2.5
		while x < dm.w - 0.5:
			if _clear(x, z):
				for yaw in ways:
					var s := _open_floor(x, z, deg_to_rad(yaw)) - Vector2(x - 4.2, z - 3.0).length() * 1.2
					if s > top:
						top = s
						best = {"x": x, "z": z, "yaw": yaw}
			x += 0.5
		z += 0.4
	return best


var _open: Nav.Grid


func _clear(x: float, z: float) -> bool:
	return x >= 0.0 and z >= 0.0 and x < _open.w and z < _open.d and _open.cells[floori(z) * _open.w + floori(x)] != 1


## From the feet towards the camera: first the floor the reflection lies on, then whatever might
## stand in front of it.
func _open_floor(x: float, z: float, yaw: float) -> float:
	var s := 0.0
	for i in 10:
		var t := i * 0.4
		for o: float in [-0.7, -0.35, 0.0, 0.35, 0.7]:
			var px := x + sin(yaw) * t + cos(yaw) * o
			var pz := z + cos(yaw) * t - sin(yaw) * o
			var inside := pz < _open.d and px < _open.w
			if _clear(px, pz) if inside else t > 2.2:
				s += (4.0 if t <= 2.2 else 1.0) * (2.0 if absf(o) < 0.5 else 1.0)
	return s


# ------------------------------------------------------------------ for the ears

## What it is like outside and at the door, for Sound.follow(): {dawn, door}, both 0 to 1.
func air() -> Dictionary:
	return {"dawn": _light, "door": _door, "hung": _save.hung if _save else {}, "curtain": _shell != null and _shell.curtain != Shell.Curtain.CLOSED}


func _set_calm(v: bool) -> void:
	calm = v
	if _street:
		_street.calm = v
	if v:
		_flick.fill(0.0)
		_failing.fill(0.0)


func _set_confetti(v: float) -> void:
	confetti = v
	fx.amount = clampf(v, 0.0, 1.0)


# ------------------------------------------------------------------ for the tests

## What is on the scene now: guests with a body, things on the shelves, things in the air.
func tally() -> Dictionary:
	return {"guests": _views.size(), "goods": _fittings.shown(), "flying": fx.busy(), "ice": _ice.get_child_count()}
