class_name WorldFx
extends Node3D
## The small things that move about: crumbs, coins, splashes, feathers, steam, and goods in the air.
##
##   world.fx.burst(at, {n = 14, colours = ["#ffe14a", "#fff6c8"], speed = 1.1, up = 2.6, life = 0.6, size = 0.045})
##   world.fx.fly("sandwich", from, to, 0.2, 0.45)
##   world.fx.coins(from, to, 3)
##
## All bits are cubes a drawn pixel or three wide, in two piles that are never taken apart: one lit
## by the shop, one that shines by itself. Goods in the air are a handful of nodes used again.

const Models := preload("res://view/room/models.gd")
const MOST := 320          ## bits in one pile
const N := 13              ## numbers kept for each: place 3, speed 3, age, life, size, fall, drag, spin, kind
const BUF := 16            ## and for the card: twelve for where it is, four for its colour
enum { X, Y, Z, VX, VY, VZ, AGE, LIFE, SIZE, FALL, DRAG, SPIN, KIND }
enum { CUBE, FLAKE, PUFF }

## Turns the confetti down: 1 all of it, 0 none. World.confetti sets it.
var amount := 1.0


## Many bits drawn as one.
class Pile:
	var n := 0
	var bits := PackedFloat32Array()
	var ink := PackedColorArray()
	var out := PackedFloat32Array()
	var mm := MultiMesh.new()
	var node := MultiMeshInstance3D.new()
	var shown := -1


## A product on its way somewhere.
class Flight:
	var node := MeshInstance3D.new()
	var from := Vector3()
	var to := Vector3()
	var chase := Callable()
	var t := 0.0
	var secs := 0.3
	var arc := 0.5
	var turn := 5.0
	var done := Callable()
	var going := false


var _lit: Pile
var _shine: Pile
var _flights: Array[Flight] = []
var _colours := {}
var _rng := RandomNumberGenerator.new()
var _coin: Mesh


func _init() -> void:
	name = "Fx"
	_rng.seed = 11
	var paint := HouseMaterial.plain(Color.WHITE)
	paint.set_shader_parameter("vertex_colour", true)
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.vertex_color_use_as_albedo = true
	_lit = _pile("Bits", paint)
	_shine = _pile("Sparks", glow)


func _pile(name_: String, m: Material) -> Pile:
	var p := Pile.new()
	p.bits.resize(MOST * N)
	p.ink.resize(MOST)
	p.out.resize(MOST * BUF)
	p.mm.transform_format = MultiMesh.TRANSFORM_3D
	p.mm.use_colors = true
	p.mm.mesh = BoxMesh.new()
	p.mm.instance_count = MOST
	p.mm.visible_instance_count = 0
	p.node.name = name_
	p.node.multimesh = p.mm
	p.node.material_override = m
	p.node.custom_aabb = AABB(Vector3(-30, -1, -14), Vector3(64, 12, 28))
	p.node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(p.node)
	return p


# ------------------------------------------------------------------ bits

## A handful of small cubes out of one point. All of these may be left out: n (how many), colours
## (any of them), speed (sideways), up (to begin with), gravity, life (seconds), size, spread (how
## far from the point they start), drag, glows (true: sparks) and flat (true: flakes that rock
## down, like feathers and scales).
func burst(at: Vector3, what: Dictionary) -> void:
	var n := ceili(what.get("n", 6) * amount)
	var speed: float = what.get("speed", 1.5)
	var up: float = what.get("up", 2.0)
	var life: float = what.get("life", 0.7)
	var size: float = what.get("size", 0.05)
	var spread: float = what.get("spread", 0.05)
	var fall: float = what.get("gravity", 9.0)
	var drag: float = what.get("drag", 0.5)
	var inks: Array = what.get("colours", ["#ffffff"])
	var p := _shine if what.get("glows", false) else _lit
	var kind := FLAKE if what.get("flat", false) else CUBE
	for i in n:
		var a := _rng.randf() * TAU
		var v := speed * (0.4 + _rng.randf() * 0.8)
		var r := spread * sqrt(_rng.randf())
		_add(p, at + Vector3(cos(a) * r, (_rng.randf() - 0.5) * spread, sin(a) * r), Vector3(cos(a) * v, up * (0.5 + _rng.randf() * 0.7), sin(a) * v),
			life * (0.6 + _rng.randf() * 0.7), size * (0.7 + _rng.randf() * 0.7), fall, drag, (_rng.randf() - 0.5) * 14.0, kind, _colour(inks[_rng.randi() % inks.size()]))


## One breath of steam: it rises, grows and is gone.
func puff(at: Vector3, colour := "#9fb3ad", size := 0.06) -> void:
	if amount > 0.0:
		_add(_lit, at + Vector3(_rng.randf_range(-0.04, 0.04), 0, _rng.randf_range(-0.03, 0.03)), Vector3(_rng.randf_range(-0.05, 0.05), 0.42, 0.0), _rng.randf_range(0.7, 1.1), size, -0.1, 0.2, 0.0, PUFF, _colour(colour))


## `v` is how fast it goes. Bits beyond the most there can be are left out.
func _add(p: Pile, at: Vector3, v: Vector3, life: float, size: float, fall: float, drag: float, spin: float, kind: int, c: Color) -> void:
	if p.n >= MOST:
		return
	var i := p.n * N
	var b := p.bits
	b[i + X] = at.x
	b[i + Y] = at.y
	b[i + Z] = at.z
	b[i + VX] = v.x
	b[i + VY] = v.y
	b[i + VZ] = v.z
	b[i + AGE] = 0.0
	b[i + LIFE] = life
	b[i + SIZE] = size
	b[i + FALL] = fall
	b[i + DRAG] = drag
	b[i + SPIN] = spin
	b[i + KIND] = kind
	p.ink[p.n] = c
	p.n += 1


func _colour(c: Variant) -> Color:
	if not _colours.has(c):
		_colours[c] = Color(c).srgb_to_linear()
	return _colours[c]


func _run(p: Pile, dt: float) -> void:
	if p.n == 0 and p.shown == 0:
		return
	var b := p.bits
	var o := p.out
	var i := 0
	while i < p.n:
		var k := i * N
		b[k + AGE] += dt
		if b[k + AGE] >= b[k + LIFE]:
			# The last one takes its place.
			p.n -= 1
			var last := p.n * N
			for j in N:
				b[k + j] = b[last + j]
			p.ink[i] = p.ink[p.n]
			continue
		var kind := int(b[k + KIND])
		var size := b[k + SIZE]
		b[k + VY] -= b[k + FALL] * dt
		if kind == FLAKE and b[k + VY] < -0.45:
			b[k + VY] = -0.45
		var slow := exp(-b[k + DRAG] * dt * 4.0)
		b[k + VX] *= slow
		b[k + VZ] *= slow
		b[k + X] += b[k + VX] * dt
		b[k + Y] += b[k + VY] * dt
		b[k + Z] += b[k + VZ] * dt
		if b[k + Y] < size * 0.5 and kind != PUFF:
			b[k + Y] = size * 0.5
			b[k + VY] = -b[k + VY] * 0.35 if absf(b[k + VY]) > 1.0 else 0.0
			b[k + VX] *= 0.5
			b[k + VZ] *= 0.5
		var age := b[k + AGE]
		var f := age / b[k + LIFE]
		var s := size * (1.0 - (f - 0.6) / 0.4 if f > 0.6 else 1.0)
		var x := b[k + X]
		var sy := s
		if kind == PUFF:
			s = size * (0.6 + f * 1.1) * (1.0 - f * f)
			sy = s
		elif kind == FLAKE:
			x += sin(age * 5.0 + b[k + SPIN]) * 0.05
			sy = s * 0.3
		# Turned about the upright only: a cube seen from the play camera is a few pixels anyhow.
		var a := b[k + SPIN] * age
		var c := cos(a) * s
		var n := sin(a) * s
		var q := i * BUF
		o[q] = c
		o[q + 1] = 0.0
		o[q + 2] = n
		o[q + 3] = x
		o[q + 4] = 0.0
		o[q + 5] = sy
		o[q + 6] = 0.0
		o[q + 7] = b[k + Y]
		o[q + 8] = -n
		o[q + 9] = 0.0
		o[q + 10] = c
		o[q + 11] = b[k + Z]
		var ink := p.ink[i]
		o[q + 12] = ink.r
		o[q + 13] = ink.g
		o[q + 14] = ink.b
		o[q + 15] = 1.0
		i += 1
	if p.n > 0:
		p.mm.buffer = o
	if p.shown != p.n:
		p.shown = p.n
		p.mm.visible_instance_count = p.n


# ------------------------------------------------------------------ things in the air

## Send one of a product through the air. `to` is a place, or a Callable that gives one, asked every
## frame, for hands that move. `arc` is how high over the straight line. `done` is called when it lands.
func fly(product: String, from: Vector3, to: Variant, seconds := 0.28, arc := 0.5, done := Callable()) -> void:
	_send(Models.whole("products", product), from, to, seconds, arc, 5.0, done)


## So many coins from one place to another, one after the other.
func coins(from: Vector3, to: Variant, n := 3) -> void:
	if not _coin:
		_coin = _mint()
	for i in n:
		_send(_coin, from + Vector3(_rng.randf_range(-0.05, 0.05), 0.0, _rng.randf_range(-0.05, 0.05)), to, 0.3 + i * 0.075, 0.3 + _rng.randf() * 0.14, 17.0, Callable())


func _send(mesh: Mesh, from: Vector3, to: Variant, seconds: float, arc: float, turn: float, done: Callable) -> void:
	var f: Flight
	for g in _flights:
		if not g.going:
			f = g
			break
	if not f:
		f = Flight.new()
		f.node.name = "Flight_%d" % _flights.size()
		f.node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(f.node)
		_flights.append(f)
	f.node.mesh = mesh
	f.node.position = from
	f.node.rotation = Vector3()
	f.node.visible = true
	f.from = from
	f.chase = to if to is Callable else Callable()
	f.to = from if to is Callable else to
	f.t = 0.0
	f.secs = maxf(0.01, seconds)
	f.arc = arc
	f.turn = turn
	f.done = done
	f.going = true


static func _mint() -> Mesh:
	var m := CylinderMesh.new()
	m.top_radius = 0.038
	m.bottom_radius = 0.038
	m.height = 0.02
	m.radial_segments = 8
	m.rings = 0
	m.material = HouseMaterial.plain(Color("#f0c04a"))
	m.material.set_shader_parameter("shine", 0.6)
	m.material.set_shader_parameter("emission", Color("#3a2a08"))
	return m


## Take everything out of the air.
func clear() -> void:
	_lit.n = 0
	_shine.n = 0
	for f in _flights:
		f.going = false
		f.done = Callable()
		f.chase = Callable()
		f.node.visible = false
	tick(0.0)


## World calls this once a frame.
func tick(dt: float) -> void:
	_run(_lit, dt)
	_run(_shine, dt)
	for f in _flights:
		if not f.going:
			continue
		f.t += dt / f.secs
		if f.chase.is_valid():
			f.to = f.chase.call()
		var t := minf(1.0, f.t)
		f.node.position = f.from.lerp(f.to, t * t * (3.0 - 2.0 * t)) + Vector3(0, sin(t * PI) * f.arc, 0)
		f.node.rotation.y = t * f.turn
		if f.turn > 10.0:
			f.node.rotation.x = t * f.turn
		if t >= 1.0:
			f.going = false
			f.node.visible = false
			var done := f.done
			f.done = Callable()
			f.chase = Callable()
			if done.is_valid():
				done.call()


## How many bits and things are moving now. For the tests.
func busy() -> int:
	var n := _lit.n + _shine.n
	for f in _flights:
		n += int(f.going)
	return n
