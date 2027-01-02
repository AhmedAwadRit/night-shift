extends RefCounted
# What a few of the fittings do by themselves. One table: everything else just stands there.
#
# Each entry looks its parts up once and gives back a function that is called every frame with the
# fitting (fittings.gd, One), the clock, the time that passed and how much power there is, 0 to 1.
# One.busy is 0 to 1: a machine at work. One.ready: how many it has made. One.used goes to 1 when
# somebody has just taken something out or put a coin in, and dies away.
#
# Parts are looked for by the name on the left, and in the browser version's nameless stand-ins by
# their place in the row:
#   plant leaves · coffee lamp, bar · grill roller_0…5, heat, lamp · heater fan · aquarium fish_0…4
#   jukebox arc, disc · claw claw · cat body, head · fridge door · backbar fan_blades
#   counter drawer, bell, paper

const Models := preload("res://view/room/models.gd")
const LAMP := {off = Color("#1c1c1a"), red = Color("#b8301f"), amber = Color("#d98a1c"), dim = Color("#4d3410"), green = Color("#35d56a")}

const WHO := {
	"plant": "_plant", "coffee": "_coffee", "grill": "_grill", "heater": "_heater", "aquarium": "_aquarium",
	"jukebox": "_jukebox", "claw": "_claw", "cat": "_cat", "fridge": "_fridge", "backbar": "_backbar",
	"counter": "_counter", "photobooth": "_photobooth", "gumball": "_gumball",
	"noodles": "_noodles", "waffle": "_waffle", "slush": "_slush",
}


## What this one does, or nothing.
static func of(kind: String, model: Node3D, fx: WorldFx) -> Callable:
	if not WHO.has(kind):
		return Callable()
	return Callable(load("res://view/room/doings.gd"), WHO[kind]).call(model, fx)


# ------------------------------------------------------------------ finding parts

## The things in a row inside a model, below however many empty wrappers.
static func row(model: Node3D) -> Array[Node]:
	var n: Node = model
	while n.get_child_count() == 1 and not n.get_child(0) is MeshInstance3D:
		n = n.get_child(0)
	return n.get_children()


static func _one(model: Node3D, id: String, at: int) -> Node3D:
	var n := Models.part(model, id)
	if n:
		return n
	var all := row(model)
	return all[at] as Node3D if at >= 0 and at < all.size() and _nameless(model) else null


## A stand-in: nothing in it but product places has a name.
static func _nameless(model: Node3D) -> bool:
	return model.has_meta("stand_in")


static func _many(model: Node3D, id: String, from: int, count: int) -> Array[Node3D]:
	var out: Array[Node3D] = []
	for i in count:
		var n := _one(model, "%s_%d" % [id, i], from + i)
		if n:
			out.append(n)
	return out


## Give a part a lamp's own light, to be coloured by _show().
static func _bulb(n: Node3D) -> ShaderMaterial:
	if not n:
		return null
	var m := HouseMaterial.plain(LAMP.off)
	for g: Node in [n] + n.find_children("*", "MeshInstance3D", true, false):
		if g is MeshInstance3D:
			g.material_override = m
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


static func _show(m: ShaderMaterial, c: Color) -> void:
	if m and m.get_meta("now", Color.TRANSPARENT) != c:
		m.set_meta("now", c)
		m.set_shader_parameter("albedo", c)
		m.set_shader_parameter("emission", c)


static func _state(busy: float, ready: int, t: float, power: float) -> Color:
	if power < 0.5:
		return LAMP.off
	if ready:
		return LAMP.green
	return (LAMP.amber if fmod(t, 0.45) < 0.25 else LAMP.dim) if busy > 0.0 else LAMP.red


# ------------------------------------------------------------------ the table

static func _plant(model: Node3D, _fx: WorldFx) -> Callable:
	var leaves := _one(model, "leaves", 1)
	return func(_o, t: float, _dt: float, _power: float) -> void:
		if leaves:
			leaves.rotation.z = sin(t * 0.8) * 0.015


static func _coffee(model: Node3D, fx: WorldFx) -> Callable:
	var lamp := _bulb(_one(model, "lamp", 2))
	var bar := _one(model, "bar", 3)
	var amber := _bulb(bar)
	_show(amber, LAMP.amber)
	for s in _many(model, "steam", 4, 3):
		s.visible = false
	var next := [0.0]
	return func(o, t: float, dt: float, power: float) -> void:
		_show(lamp, _state(o.busy, o.ready, t, power))
		if bar:
			bar.scale.x = maxf(0.001, 1.0 if o.ready else o.busy)
		next[0] -= dt
		# With somebody's hands at it, seen from close up, its own steam would be in the way.
		if next[0] < 0.0 and power > 0.5 and not o.node.has_meta("bench") and (o.ready or o.busy > 0.3):
			next[0] = 0.22
			fx.puff(o.node.to_global(Vector3(0.02, 1.16 if o.ready else 1.3, 0.2)))


static func _grill(model: Node3D, fx: WorldFx) -> Callable:
	var rollers := _many(model, "roller", 1, 6)
	var heat := _bulb(_one(model, "heat", 8))
	var lamp := _bulb(_one(model, "lamp", 10))
	var next := [0.0]
	return func(o, t: float, dt: float, power: float) -> void:
		for r in rollers:
			r.rotation.x = t * 1.4
		_show(heat, Color("#e07a34") if power > 0.5 else Color("#33170c"))
		_show(lamp, _state(o.busy, o.ready, t, power))
		next[0] -= dt
		if next[0] < 0.0 and power > 0.5 and not o.node.has_meta("bench") and o.busy > 0.4:
			next[0] = 0.5
			fx.puff(o.node.to_global(Vector3(sin(t * 7.0) * 0.25, 1.2, 0.0)))


## The broth is never off the boil.
static func _noodles(model: Node3D, fx: WorldFx) -> Callable:
	return _steams(model, fx, "water", Vector2(0.5, 1.1))


## Warm iron, and more of it when somebody has just used it.
static func _waffle(model: Node3D, fx: WorldFx) -> Callable:
	return _steams(model, fx, "light_0", Vector2(2.4, 4.6))


## Round and round, or it would be a block of ice.
static func _slush(model: Node3D, _fx: WorldFx) -> Callable:
	var all: Array[Node] = model.find_children("auger_*", "Node3D", true, false)
	return func(_o, _t: float, dt: float, power: float) -> void:
		for i in all.size():
			(all[i] as Node3D).rotation.z += dt * (1.5 if i else -1.3) * power


static func _steams(model: Node3D, fx: WorldFx, from: String, every: Vector2) -> Callable:
	var at := Models.part(model, from)
	var next := [randf() * every.y]
	return func(o, _t: float, dt: float, power: float) -> void:
		next[0] -= dt * (1.0 + 2.0 * o.used)
		if at and next[0] < 0.0 and power > 0.5 and not o.node.has_meta("bench"):
			next[0] = randf_range(every.x, every.y)
			fx.puff(at.global_position + Vector3(randf_range(-0.05, 0.05), 0.12 if from == "water" else -0.12, randf_range(-0.03, 0.03)), "#c9d8d2", 0.035)


static func _heater(model: Node3D, _fx: WorldFx) -> Callable:
	var fan := _one(model, "fan", 1)
	return func(_o, _t: float, dt: float, power: float) -> void:
		if fan:
			fan.rotation.z += dt * 22.0 * power


static func _aquarium(model: Node3D, _fx: WorldFx) -> Callable:
	var fish := _many(model, "fish", 4, 5)
	return func(_o, t: float, _dt: float, _power: float) -> void:
		for i in fish.size():
			var a := t * (0.35 + i * 0.07) + i * 1.7
			fish[i].position = Vector3(sin(a) * 0.68, 0.78 + i * 0.075 + sin(t + i) * 0.03, cos(a * 1.3) * 0.16)
			fish[i].rotation.y = PI / 2.0 if cos(a) > 0.0 else -PI / 2.0


static func _jukebox(model: Node3D, _fx: WorldFx) -> Callable:
	var arc := _bulb(_one(model, "arc", 1))
	var disc := _one(model, "disc", 2)
	return func(o, t: float, dt: float, power: float) -> void:
		_show(arc, Color.from_hsv(snappedf(fmod(t * 0.05, 1.0), 0.05), 0.72, 0.12 + (0.6 + 0.4 * o.used) * power))
		if disc:
			disc.rotation.z -= dt * 3.0 * power


static func _claw(model: Node3D, _fx: WorldFx) -> Callable:
	var claw := _one(model, "claw", 3)
	var y := claw.position.y if claw else 0.0
	var at := [Vector2()]
	return func(o, t: float, _dt: float, power: float) -> void:
		if not claw or power < 0.5:
			return
		# A coin sends it down where it hangs. It never comes up with anything.
		if o.used <= 0.0:
			at[0] = Vector2(sin(t * 0.4) * 0.24, cos(t * 0.31) * 0.2)
		claw.position = Vector3(at[0].x, y - sin(clampf(o.used, 0.0, 1.0) * PI) * 0.42, at[0].y)


static func _cat(model: Node3D, _fx: WorldFx) -> Callable:
	var body := _one(model, "body", 1)
	var head := Models.part(model, "head")
	if body and not head and body.get_child_count() > 1:
		head = body.get_child(1) as Node3D
	return func(o, t: float, _dt: float, _power: float) -> void:
		if body:
			body.scale.y = 1.0 + sin(t * 1.4) * 0.03
		if head:
			head.rotation.z = sin(t * 0.3) * 0.06 + o.used * 0.12


static func _fridge(model: Node3D, _fx: WorldFx) -> Callable:
	var door := Models.part(model, "door")
	var k := [0.0]
	return func(o, _t: float, dt: float, _power: float) -> void:
		var want := 1.0 if o.used > 0.35 else 0.0
		if not door or k[0] == want:
			return
		k[0] = move_toward(k[0], want, dt * (7.0 if want else 3.2))
		door.rotation.y = -deg_to_rad(95.0) * smoothstep(0.0, 1.0, k[0])


static func _backbar(model: Node3D, _fx: WorldFx) -> Callable:
	var fan := Models.part(model, "fan_blades")
	if fan and not (fan.get_parent().get_parent() as Node3D).visible:
		fan = null
	return func(_o, _t: float, dt: float, power: float) -> void:
		if fan:
			fan.rotation.z += dt * 16.0 * power


static func _counter(model: Node3D, _fx: WorldFx) -> Callable:
	var drawer := Models.part(model, "drawer")
	var home := drawer.position if drawer else Vector3()
	var way := drawer.transform.basis.z.normalized() if drawer else Vector3()
	var paper := Models.part(model, "paper")
	var flap := Models.part(model, "flap")
	var k := [0.0, 0.0]
	return func(o, _t: float, dt: float, _power: float) -> void:
		var want := 1.0 if o.used > 0.3 else 0.0
		if drawer and k[0] != want:
			k[0] = move_toward(k[0], want, dt * (8.0 if want else 4.5))
			drawer.position = home + way * 0.24 * smoothstep(0.0, 1.0, k[0])
		if paper:
			paper.scale.y = 0.3 + 0.7 * o.used
		if flap and k[1] != o.lifted:
			k[1] = move_toward(k[1], o.lifted, dt * 4.2)
			flap.rotation.x = deg_to_rad(92.0) * smoothstep(0.0, 1.0, k[1])


static func _photobooth(model: Node3D, fx: WorldFx) -> Callable:
	var last := [0]
	return func(o, _t: float, _dt: float, power: float) -> void:
		# Four pictures and it is over.
		var n := int(o.used * 8.0) if power > 0.5 else 0
		if n != last[0]:
			last[0] = n
			for g: GeometryInstance3D in model.find_children("*", "GeometryInstance3D", true, false):
				g.set_instance_shader_parameter("lift", 3.0 if n % 2 else 0.0)
			if n % 2:
				fx.burst(o.node.to_global(Vector3(0.36, 1.2, 0.5)), {n = 1, colours = ["#ffffff"], speed = 0.1, up = 0.0, gravity = 0.0, life = 0.12, size = 0.12, glows = true})


static func _gumball(model: Node3D, fx: WorldFx) -> Callable:
	var out := [false]
	return func(o, _t: float, _dt: float, _power: float) -> void:
		if o.used > 0.5 and not out[0]:
			fx.burst(o.node.to_global(Vector3(0, 0.5, 0.2)), {n = 1, colours = ["#d8382f", "#e0b21f", "#3b78d8", "#35a850"], speed = 0.4, up = 0.5, life = 1.4, size = 0.055, spread = 0.0})
		out[0] = o.used > 0.5
