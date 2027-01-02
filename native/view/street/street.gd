extends Node3D
# Outside: the stop, the bus on the rules' own times, and now and then a car on the far lane.
# Road, pavement, street lamps and rain are the stage's.
#
# The bus is street/bus.glb. Names that mean something in the artists' own (the browser version's
# nameless one is known by its order):
#   body                        everything that kneels and sways; all below hangs in it
#   wheel_0 … wheel_3           turn about their own z
#   door_off_0, door_off_1      leaves of the middle door, hinged at their origins, swing about y
#   door_on_0, door_on_1        of the front door
#   board_side, board_front     get the route written on them, 110 by 11 and 76 by 11 dots
#   windows*, inside*           brighter while it stands with its doors open
#   tail_0, tail_1              brake lights
#   wiper_0, wiper_1            swing about x while it is wet
# Cars are street/car_0.glb, car_1.glb … if there are any, driving towards their own +x, else plain
# ones built here. They have wheel_* too.

const Models := preload("res://view/room/models.gd")
const Doings := preload("res://view/room/doings.gd")
const Kit := preload("res://view/room/kit.gd")
const Dots := preload("res://view/room/dots.gd")

const STOP := Vector3(4.1, 0, -4.55)
const FAR_OFF := -28.0
const WHEEL := 0.48
const SWING := 1.42
const KNEEL := 0.05
const LAMPS := Color("#ffb21e")
## Without a night: where a bus waits its turn, short of the shop, and how it gets away and comes to a halt.
const WAITS := -3.6
const PULL := 1.5
const CRUISE := 9.5
const BRAKING := 1.7
## Where the camera crosses the road on its way in from the title.
const WAY := [5.0, 10.0]
## How far the wipers swing, and how long they take over there and back and a rest.
const WIPE := 0.72
const WIPE_BEAT := 2.3
## Cars: which lane, where from and to, and how long between two.
const LANE := -7.75
const CAR_FROM := 27.0
const CAR_TO := -22.0
const CAR_WAIT := [11.0, 38.0]
## The van from the wholesaler's: from where, and how far its doors open.
const VAN_FROM := -22.0
const VAN_SWING := 1.7

## A car comes into sight. Its node, and how many seconds until it is in front of the shop.
signal car_coming(car: Node3D, in_front: float)

## Everything that never moves, for Stage.still().
var stop: Node3D
var bus := Node3D.new()
var stage: Stage
## Where the bus is, and how far its doors are open, 0 to 1.
var doors := 0.0
## The advertisement in the shelter keeps still. (Setting: Flickering lamps off.)
var calm := false

var _far: Node3D
var _ad: Array[GeometryInstance3D] = []
var _signs: Array[GeometryInstance3D] = []
var _ad_next := 6.0
var _ad_left := 0.0
var _body: Node3D
var _wheels: Array[Node3D] = []
var _leaves: Array[Node3D] = []
var _wipers: Array[Node3D] = []
var _tails: Array[GeometryInstance3D] = []
var _lit: Array[GeometryInstance3D] = []
var _boards: Array = []           # [picture, texture]
var _sign := ""
var _was_t := 0.0
var _was_phase := ""
var _bright := Vector3(-1, -1, -1)
var _upside_down := false
## What the bus does when no night tells it: waits, goes, comes, or nothing. And how fast it is.
var _alone := ""
var _speed := 0.0
var _tip := 0.0
var _cars: Array[Dictionary] = []
## The wholesaler's van: its node, its wheels, the two doors at the back and the lamps that flash while it stands.
var _van: Node3D
var _van_wheels: Array[Node3D] = []
var _van_doors: Array[Node3D] = []
var _van_blink: Array[GeometryInstance3D] = []
var _van_load: Array[Node3D] = []
var _van_way := 0.0
var _van_phase := ""
var _van_open := 0.0
var _next := 9.0
var _rng := RandomNumberGenerator.new()


func _init(stage_: Stage) -> void:
	name = "Street"
	stage = stage_
	_rng.seed = 23
	stop = Models.get_one("street", "stop")
	add_child(stop)
	if Models.part(stop, "ad"):
		_glowing([Models.part(stop, "ad")], _ad)
	if Models.part(stop, "lit"):
		_glowing([Models.part(stop, "lit")], _signs)
	if Models.real("street", "far"):
		_far = Models.get_one("street", "far")
		add_child(_far)
		front(false)
	_take_apart(Models.get_one("street", "bus"), Models.real("street", "bus"))
	bus.name = "Bus"
	bus.position = Vector3(FAR_OFF, 0, STOP.z)
	bus.visible = false
	add_child(bus)


func _take_apart(m: Node3D, real: bool) -> void:
	bus.add_child(m)
	var side: Node3D
	var ahead: Node3D
	if real:
		_body = Models.part(m, "body")
		for n: Node3D in m.find_children("wheel_*", "Node3D", true, false):
			_wheels.append(n)
		for id in ["door_off_0", "door_off_1", "door_on_0", "door_on_1"]:
			var leaf := Models.part(m, id)
			if leaf:
				_leaves.append(leaf)
		for n: Node3D in m.find_children("wiper_*", "Node3D", true, false):
			_wipers.append(n)
		side = Models.part(m, "board_side")
		ahead = Models.part(m, "board_front")
		_glowing(m.find_children("tail_*", "Node3D", true, false), _tails)
		_glowing(m.find_children("windows*", "Node3D", true, false) + m.find_children("inside*", "Node3D", true, false), _lit)
	else:
		var row := Doings.row(m)
		if row.size() >= 28:
			_body = row[0].get_parent()
			for i in [4, 6, 8, 10]:
				_wheels.append(row[i])
			for i in [14, 15, 18, 19]:
				_leaves.append(row[i])
			side = row[21]
			ahead = row[23]
			_glowing([row[25], row[27]], _tails)
			_glowing([row[1], row[2], row[12], row[16]], _lit)
			_upside_down = true
			# Lamps so bright would outshine the shop. A bus at night is a dim yellow place.
			for i in [1, 2]:
				_dim(row[i], Color.WHITE, 0.26)
			for i in [3, 12, 14, 15, 16, 18, 19]:
				_dim(row[i], Color("#c08a4a"), 0.34)
	if not _body:
		_body = m
	for b: Array in [[side, 110], [ahead, 76]]:
		if b[0]:
			_boards.append(_board(b[0], b[1]))
	for g: GeometryInstance3D in _tails + _lit:
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## A stand-in's lit surfaces in another colour and this bright.
static func _dim(n: Node3D, colour: Color, k: float) -> void:
	for m: Node in [n] + n.find_children("*", "MeshInstance3D", true, false):
		if not m is MeshInstance3D:
			continue
		for i in m.mesh.get_surface_count():
			var was := m.get_active_material(i) as ShaderMaterial
			if was and was.get_shader_parameter("emission") != null:
				var now: ShaderMaterial = was.duplicate()
				now.set_shader_parameter("emission", (was.get_shader_parameter("emission") as Color) * colour)
				now.set_shader_parameter("emission_energy", k)
				now.set_shader_parameter("albedo", Color("#7a5a34"))
				m.set_surface_override_material(i, now)


static func _glowing(from: Array, into: Array[GeometryInstance3D]) -> void:
	for n: Node in from:
		for g in [n] + n.find_children("*", "GeometryInstance3D", true, false):
			if g is GeometryInstance3D and not g in into:
				into.append(g)


func _board(n: Node3D, wide: int) -> Array:
	var im := Image.create_empty(wide, 11, false, Image.FORMAT_RGBA8)
	var t := ImageTexture.create_from_image(im)
	var m := HouseMaterial.plain(Color.BLACK)
	m.set_shader_parameter("emission_texture", t)
	m.set_shader_parameter("emission", Color.WHITE)
	m.set_shader_parameter("emission_energy", 1.15)
	for g: Node in [n] + n.find_children("*", "MeshInstance3D", true, false):
		if g is MeshInstance3D:
			g.material_override = m
	return [im, t]


## What it says on the front and along the side.
func route(no: String, name_: String) -> void:
	var said := "%s %s" % [no, name_]
	if said == _sign:
		return
	_sign = said
	for i in _boards.size():
		var im: Image = _boards[i][0]
		im.fill(Color("#0c0a06"))
		# As much as there are lamps for. The gap behind the last letter needs none.
		var words := said.strip_edges()
		while words and Dots.columns(words).size() - 1 > im.get_width():
			words = words.left(-1).strip_edges()
		Dots.centre(im, words, 2, LAMPS)
		if _upside_down:
			im.flip_y()
		_boards[i][1].update(im)


## Seen from the road the town stands behind the shop, seen from the shop there is the far side of the road.
## Each stands where the other's camera is, so only ever one of them.
func front(on: bool) -> void:
	if _far:
		Models.part(_far, "behind").visible = on
		Models.part(_far, "over").visible = not on


# ------------------------------------------------------------------ every frame

func keep(n: Night) -> void:
	_was_t = n.bus.t
	_was_phase = n.bus.phase
	if n.porter:
		_van_way = n.porter.way()
		_van_phase = n.porter.phase


## Nothing on the road but, sooner or later, a car.
func clear() -> void:
	bus.visible = false
	_alone = ""
	doors = 0.0
	_was_phase = ""
	_light(0.0, 0.0)
	for c in _cars:
		c.on = false
		c.node.visible = false
	if _van:
		_van.visible = false


func tick(n: Night, t: float, dt: float, between: float) -> void:
	if n:
		_drive(n, t, dt, between)
		if n.porter and (n.porter.there() or _van and _van.visible):
			_deliver(n.porter, t, dt, between)
	elif _alone:
		_by_itself(t, dt)
	elif bus.visible:
		bus.visible = false
		_light(0.0, 0.0)
	if bus.visible:
		_wipe(t)
	_traffic(dt)
	_flutter(t, dt, n.power if n else 1.0)


func _drive(n: Night, t: float, dt: float, between: float) -> void:
	var b := n.bus
	var here := b.phase in ["coming", "open", "shut", "leaving"]
	if here != bus.visible:
		bus.visible = here
		if not here:
			_light(0.0, 0.0)
	if not here:
		return
	var at := lerpf(_was_t, b.t, between) if b.phase == _was_phase else b.t
	var x := STOP.x
	var tilt := 0.0
	var brakes := 1.0
	match b.phase:
		"coming":
			if n.phase == "last":
				route("", "NOT IN SERVICE")
			else:
				route(n.planned_bus.route.no, n.planned_bus.route.name)
			var k := minf(1.0, at / Night.BUS.coming)
			x = FAR_OFF + (STOP.x - FAR_OFF) * (1.0 - pow(1.0 - k, 2.6))
			brakes = 1.0 if k > 0.45 else 0.0
			tilt = sin((k - 0.9) * 10.0 * PI) * 0.012 if k > 0.9 else 0.0
			doors = 0.0
		"open":
			doors = lerpf(doors, 1.0, 1.0 - exp(-7.0 * dt))
		"shut":
			doors = lerpf(doors, 0.0, 1.0 - exp(-9.0 * dt))
		"leaving":
			var k := at / Night.BUS.leaving
			x = STOP.x + k * k * 34.0
			brakes = 0.0
			doors = 0.0
			tilt = sin(minf(1.0, k * 4.0) * PI) * -0.01
	var gone := x - bus.position.x
	bus.position.x = x
	for w in _wheels:
		w.rotation.z -= gone / WHEEL
	# It kneels for whoever gets on or off, and the engine shakes it all the while.
	_body.position.y = sin(t * 26.0) * 0.004 - doors * KNEEL
	_body.rotation.z = tilt
	for i in _leaves.size():
		_leaves[i].rotation.y = (SWING if i % 2 else -SWING) * doors
	_light(brakes, 1.0)


## The van comes along the near lane like a bus, stands with its lamps flashing and the back open, and goes.
func _deliver(d: Delivery, t: float, dt: float, between: float) -> void:
	if not _van:
		_get_van()
	_van.visible = d.there()
	if not d.there():
		return
	var k := lerpf(_van_way, d.way(), between) if d.phase == _van_phase else d.way()
	var x := Delivery.STOP.x
	if d.phase == "comes":
		x = VAN_FROM + (x - VAN_FROM) * (1.0 - pow(1.0 - k, 2.4))
	elif d.phase == "goes":
		x += k * k * 30.0
	var gone := x - _van.position.x
	_van.position = Vector3(x, -0.12, Delivery.STOP.y)
	for w in _van_wheels:
		w.rotation.z -= gone / 0.3
	_van_open = lerpf(_van_open, 1.0 if d.open() else 0.0, 1.0 - exp(-6.0 * dt))
	for i in _van_doors.size():
		_van_doors[i].rotation.y = (-VAN_SWING if i % 2 else VAN_SWING) * _van_open
	for i in _van_load.size():
		# What they have taken out is not in it any more. The last one goes with the last trip.
		_van_load[i].visible = d.phase == "comes" or d.phase in ["out", "loads"] and not d.taken or i >= d.taken and d.more()
	var lit := 1.0 if d.walks() and fmod(t, 0.9) < 0.45 else 0.12
	for g in _van_blink:
		g.set_instance_shader_parameter("glow", lit)


func _get_van() -> void:
	_van = Models.get_one("street", "van" if Models.real("street", "van") else "car_1")
	_van.name = "Van"
	_van.position = Vector3(VAN_FROM, -0.12, Delivery.STOP.y)
	add_child(_van)
	for n: Node3D in _van.find_children("wheel_*", "Node3D", true, false):
		_van_wheels.append(n)
	for id in ["back_0", "back_1"]:
		var leaf := Models.part(_van, id)
		if leaf:
			_van_doors.append(leaf)
	for i in 5:
		var box := Models.part(_van, "load_%d" % i)
		if box:
			_van_load.append(box)
	var flash := Models.part(_van, "blink")
	if flash:
		_glowing([flash], _van_blink)
	for g: GeometryInstance3D in _van.find_children("*", "GeometryInstance3D", true, false):
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## There and back, and a moment's rest. The two are never quite together.
func _wipe(t: float) -> void:
	for i in _wipers.size():
		var k := fmod(t + i * 0.07, WIPE_BEAT) / WIPE_BEAT * 1.4
		_wipers[i].rotation.x = WIPE * (0.5 - 0.5 * cos(minf(k, 1.0) * TAU))


# ------------------------------------------------------------------ a bus without a night

## One stands short of the shop with its engine running.
func bus_waits(no: String, name_: String) -> void:
	route(no, name_)
	_alone = "waits"
	_speed = 0.0
	bus.position.x = WAITS
	_show_bus()


## It drives on, past the shop and away.
func bus_goes() -> void:
	if _alone == "waits":
		_alone = "goes"


## One comes along and stops there.
func bus_comes(no: String, name_: String) -> void:
	route(no, name_)
	_alone = "comes"
	_speed = CRUISE
	bus.position.x = FAR_OFF
	_show_bus()


## waits, goes, comes, or nothing.
func bus_does() -> String:
	return _alone


## The board over the driver goes dark, or is lit again.
func bus_board(on: bool) -> void:
	for b: Array in _boards:
		if not on:
			(b[0] as Image).fill(Color("#0c0a06"))
			b[1].update(b[0])
	if not on:
		_sign = ""


func _show_bus() -> void:
	doors = 0.0
	bus.visible = true
	_light(1.0, 1.0)


func _by_itself(t: float, dt: float) -> void:
	var was := _speed
	match _alone:
		"goes":
			_speed = minf(CRUISE, _speed + PULL * dt)
			if bus.position.x > 34.0:
				_alone = ""
				return
		"comes":
			var left := WAITS - bus.position.x
			_speed = minf(_speed, sqrt(maxf(0.0, 2.0 * BRAKING * left)))
			if left < 0.02:
				_speed = 0.0
				_alone = "waits"
	var gone := _speed * dt
	bus.position.x += gone
	for w in _wheels:
		w.rotation.z -= gone / WHEEL
	# Its nose dips when it brakes and comes up when it pulls away, and the engine shakes it.
	if dt > 0.0:
		_tip = lerpf(_tip, clampf((_speed - was) / dt, -BRAKING, PULL) * 0.005, 1.0 - exp(-4.0 * dt))
	_body.rotation.z = _tip
	_body.position.y = sin(t * 26.0) * 0.004
	for leaf in _leaves:
		leaf.rotation.y = 0.0
	_light(0.0 if _alone == "goes" or _speed > CRUISE * 0.9 else 1.0, 1.0)


## Whether nothing will be in the way of somebody who walks from the title to the door within so many seconds. If so,
## no new car comes in the meantime.
func cross(secs: float) -> bool:
	for c in _cars:
		var x: float = c.node.position.x
		if c.on and x + 3.0 > WAY[0] and x - 3.0 - c.speed * secs < WAY[1]:
			return false
	if _alone == "goes":
		var x := bus.position.x
		if x - 5.5 < WAY[1] and x + 5.5 + (_speed + PULL * secs * 0.5) * secs > WAY[0]:
			return false
	_next = maxf(_next, secs)
	return true


func _light(brakes: float, on: float) -> void:
	stage.bus(bus.position.x, (0.75 + 0.35 * doors) * on, 0.9 * on)
	var now := Vector3(brakes, on, snappedf(doors, 0.02))
	if now == _bright:
		return
	_bright = now
	for g in _tails:
		g.set_instance_shader_parameter("glow", 0.35 + 0.65 * brakes)
	# The driver turns the light up for whoever gets on.
	for g in _lit:
		g.set_instance_shader_parameter("glow", 0.8 + 0.3 * now.z)


## The tube behind the advertisement is on its way out.
func _flutter(t: float, dt: float, power: float) -> void:
	# The stop is on the same wire as the shop.
	for g in _signs:
		if g.get_instance_shader_parameter("glow") != power:
			g.set_instance_shader_parameter("glow", power)
	if dt <= 0.0 or not _ad:
		return
	_ad_next -= dt
	_ad_left = maxf(0.0, _ad_left - dt)
	if _ad_next < 0.0:
		_ad_next = _rng.randf_range(7.0, 24.0)
		_ad_left = _rng.randf_range(0.25, 0.9)
	var level := 1.0 if calm or _ad_left <= 0.0 else 0.35 if fmod(t * 11.0 + sin(t * 23.0), 1.0) < 0.45 else 0.85
	level *= power
	for g in _ad:
		if g.get_instance_shader_parameter("glow") != level:
			g.set_instance_shader_parameter("glow", level)


# ------------------------------------------------------------------ cars

func _traffic(dt: float) -> void:
	if dt <= 0.0:
		return
	_next -= dt
	if _next <= 0.0:
		_next = _rng.randf_range(CAR_WAIT[0], CAR_WAIT[1])
		_send()
	for c in _cars:
		if not c.on:
			continue
		c.node.position.x -= c.speed * dt
		for w: Node3D in c.wheels:
			w.rotation.z -= c.speed * dt / 0.3
		if c.node.position.x < CAR_TO:
			c.on = false
			c.node.visible = false


func _send() -> void:
	var c: Dictionary
	var free := _cars.filter(func(k): return not k.on)
	if free.size() < 2 and _cars.size() < 4:
		c = _car(_cars.size())
		_cars.append(c)
	else:
		c = free[_rng.randi() % free.size()]
	c.on = true
	c.speed = _rng.randf_range(8.5, 13.0)
	c.node.position = Vector3(CAR_FROM, -0.12, LANE + _rng.randf_range(-0.25, 0.25))
	c.node.visible = true
	car_coming.emit(c.node, (CAR_FROM - STOP.x) / c.speed)


func _car(i: int) -> Dictionary:
	var top := Node3D.new()
	top.name = "Car_%d" % i
	var wheels: Array[Node3D] = []
	if Models.real("street", "car_%d" % i):
		var m := Models.get_one("street", "car_%d" % i)
		m.rotation.y = PI
		top.add_child(m)
		for w: Node3D in m.find_children("wheel_*", "Node3D", true, false):
			wheels.append(w)
	else:
		_plain_car(top, wheels, i)
	for g: GeometryInstance3D in top.find_children("*", "GeometryInstance3D", true, false):
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	top.visible = false
	add_child(top)
	return {node = top, wheels = wheels, on = false, speed = 0.0}


## Somebody's small car, a van, a taxi. Heading west.
func _plain_car(top: Node3D, wheels: Array[Node3D], i: int) -> void:
	var paint: String = ["#4a5a66", "#8c8a80", "#3f5a4a", "#6e3d34"][i % 4]
	var van := i % 4 == 1
	var long := 4.1 if van else 3.7
	var k := Kit.new()
	k.box(Vector3(long, 0.46, 1.6), paint, Vector3(0, 0.26, 0))
	k.box(Vector3(long, 0.1, 1.64), "#1a1f20", Vector3(0, 0.24, 0))
	if van:
		k.box(Vector3(2.9, 0.86, 1.52), paint, Vector3(0.5, 0.72, 0))
		k.box(Vector3(0.5, 0.5, 1.4), "#151d20", Vector3(-1.05, 0.72, 0))
	else:
		k.box(Vector3(1.9, 0.46, 1.36), "#151d20", Vector3(0.25, 0.72, 0))
		k.box(Vector3(1.66, 0.07, 1.4), paint, Vector3(0.28, 1.18, 0))
		for x: float in [-0.66, 0.3, 1.14]:
			k.box(Vector3(0.07, 0.48, 1.4), paint, Vector3(x, 0.72, 0))
	if i % 4 == 2:
		k.box(Vector3(0.2, 0.14, 0.5), "#b9b39a", Vector3(0.2, 1.25, 0))
	top.add_child(k.done())
	var glow := Kit.new()
	for z: float in [-0.58, 0.58]:
		glow.box(Vector3(0.05, 0.15, 0.3), "#ffe9b8", Vector3(-long / 2.0 - 0.02, 0.46, z))
		glow.box(Vector3(0.05, 0.15, 0.22), "#c4200f", Vector3(long / 2.0 + 0.02, 0.5, z))
	top.add_child(glow.done(false))
	for x: float in [-long * 0.31, long * 0.31]:
		for z: float in [-0.76, 0.76]:
			var w := Kit.new()
			w.round_([[-0.09, 0.3], [0.09, 0.3]], "#101314", Vector3.ZERO, Vector3(PI / 2.0, 0, 0), 10)
			w.round_([[-0.1, 0.15], [0.1, 0.15]], "#6d7675", Vector3.ZERO, Vector3(PI / 2.0, 0, 0), 6)
			var n := w.done()
			n.position = Vector3(x, 0.3, z)
			top.add_child(n)
			wheels.append(n)
