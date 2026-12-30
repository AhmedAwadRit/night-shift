extends RefCounted
# The moment it gets too much for one of them: what is under the coat, above the floor, for a few
# seconds. How long each lasts and what it does to the shop is up to the rules; here is what it
# looks like. If the creature has an action made for it (flutter, spill, scatter, roar …) that is
# played, and only the way through the air and what flies about comes from here. If it has not, the
# whole of it is moved, turned and squeezed.

const SCALES := ["#f7dca2", "#f0b96a"]
const WATER := ["#8fe0ff", "#4fb8e8", "#e6fbff"]
const FEATHERS := ["#9aa8c0", "#eef0f2", "#6d7b98"]
const CHIPS := ["#ffffff", "#cfefff", "#8fd4f5"]
const DUST := ["#e9e6da", "#cfcabb", "#b7b2a4"]
const SPARKS := ["#ffffff", "#ff4fa0", "#4dffb8", "#ffe04a"]
const SOIL := ["#5a3a24", "#3f2a1b", "#7a5230"]

const OWN := {"moth": "flutter", "reservoir": "spill", "beetroot": "panic", "pigeons": "scatter", "frost": "stamp", "statue": "freeze", "fossil": "roar", "signal": "crackle"}


## Is this moment in the scene for the first time.
static func _first(v: GuestView, bit: int) -> bool:
	if v.fired & bit:
		return false
	v.fired |= bit
	return true


static func play(v: GuestView, w: World, dt: float) -> void:
	var a := v.guest.act
	var sp := v.guest.species
	var own: bool = OWN.has(sp) and v.truth.actions.has(OWN[sp])
	if _first(v, 1):
		v.next = 0.0
		if own:
			v.truth.act(OWN[sp])
		elif sp == "person":
			v.act("upset")
	v.next -= dt
	v.lift = Vector3()
	v.shape = Basis()
	match sp:
		"moth":
			_moth(v, w, a)
		"reservoir":
			_reservoir(v, w, a, own)
		"beetroot":
			if v.next < 0.0:
				v.next = 0.12
				w.fx.burst(v.place + Vector3(0, 0.25, 0), {n = 2, colours = SOIL, speed = 0.8, up = 1.6, life = 0.7, size = 0.05, spread = 0.2})
		"pigeons":
			_pigeons(v, w, a, own)
		"frost":
			_frost(v, w, a, own)
		"statue":
			if a.t < 0.35 and v.next < 0.0:
				v.next = 0.1
				w.fx.burst(v.place + Vector3(0, 0.9, 0), {n = 16, colours = DUST, speed = 1.4, up = 1.2, life = 0.8, size = 0.07, spread = 0.4})
		"fossil":
			_fossil(v, w, a, own)
		"signal":
			_signal(v, w, a, own)


## Up to the nearest tube and round it, dropping scales, and delighted.
static func _moth(v: GuestView, w: World, a: Guest.Act) -> void:
	var k := a.t / a.dur
	var to := Vector2(v.place.x, v.place.z - 0.5)
	if a.tube >= 0:
		to = Vector2(w.night.tube_at[a.tube][0], w.night.tube_at[a.tube][1])
	var up := pow(a.t / 1.2, 1.6) if a.t < 1.2 else maxf(0.0, 1.0 - (k - 0.78) / 0.2) if k > 0.78 else 1.0
	var d := Vector3((to.x - v.place.x) * up + sin(a.t * 17.0) * 0.12 * up, up * 1.05 + sin(a.t * 24.0) * 0.05 * up, (to.y - v.place.z) * up + cos(a.t * 13.0) * 0.12 * up)
	v.lift = d
	v.truth.mood("happy")
	if v.next < 0.0 and up > 0.3:
		v.next = 0.05
		w.fx.burst(v.place + d + Vector3(0, 0.7, 0), {n = 1, colours = SCALES, speed = 0.5, up = 0.4, gravity = 1.0, life = 1.3, size = 0.04, flat = true})


## Falls down as a puddle, and stands up again when it is over.
static func _reservoir(v: GuestView, w: World, a: Guest.Act, own: bool) -> void:
	var k := a.t / a.dur
	if not own:
		var f := a.t / 0.5 if a.t < 0.5 else 1.0 - (k - 0.72) / 0.28 if k > 0.72 else 1.0
		f = smoothstep(0.0, 1.0, f)
		v.shape = Basis.from_scale(Vector3(1.0 + f * 0.9, maxf(0.03, 1.0 - f), 1.0 + f * 0.9))
	if a.t < 0.7 and v.next < 0.0:
		v.next = 0.04
		w.fx.burst(v.place + Vector3(0, 0.5, 0), {n = 9, colours = WATER, speed = 3.4, up = 2.6, life = 0.7, size = 0.06, spread = 0.2})


## The heap comes apart, goes round the shop and finds itself again.
static func _pigeons(v: GuestView, w: World, a: Guest.Act, own: bool) -> void:
	var out := clampf(a.t * 2.2, 0.0, 1.0) * clampf((a.dur - a.t) * 1.6, 0.0, 1.0)
	if not own:
		_flock(v, a.t, out)
	if v.next < 0.0 and out > 0.1:
		v.next = 0.09
		w.fx.burst(v.place + Vector3(randf_range(-1.2, 2.8), 1.8, randf_range(-1.5, 1.5)), {n = 1, colours = FEATHERS, speed = 0.5, up = 0.2, gravity = 0.8, life = 1.8, size = 0.07, flat = true})


## The browser version's birds: seven things in a row, each on a round of its own.
static func _flock(v: GuestView, t: float, out: float) -> void:
	var birds: Array[Node] = v.truth.model.get_children()
	while birds.size() == 1:
		birds = birds[0].get_children()
	for i in birds.size():
		var b := birds[i] as Node3D
		if not b:
			continue
		if not b.has_meta("home"):
			b.set_meta("home", b.transform)
		var home: Transform3D = b.get_meta("home")
		if out <= 0.001:
			b.transform = home
			continue
		var r := 1.1 + (i * 37 % 7) * 0.27
		var u := t * (2.1 + i * 0.17) + i * 0.9
		var there := Vector3(cos(u) * r + 0.6, 1.35 + (i % 3) * 0.28 + sin(t * 5.0 + i) * 0.08, sin(u) * r * 0.8)
		var way := Basis(Vector3.UP, atan2(-sin(u), cos(u) * 0.8)) * Basis(Vector3.BACK, 0.35 * sin(t * 25.0 + i))
		b.transform = Transform3D(home.basis.slerp(way, out) if home.basis.is_equal_approx(home.basis.orthonormalized()) else home.basis, home.origin.lerp(there, out))


## Stamps, and shakes itself: chips fly.
static func _frost(v: GuestView, w: World, a: Guest.Act, own: bool) -> void:
	var k := a.t / a.dur
	if not own:
		v.lift = Vector3(0, absf(sin(a.t * 9.0)) * 0.14 * (1.0 - k), 0)
		v.shape = Basis(Vector3.BACK, sin(a.t * 18.0) * 0.05 * (1.0 - k))
	if v.next < 0.0 and k < 0.8:
		v.next = 0.07
		w.fx.burst(v.place + Vector3(0, 1.3, 0), {n = 5, colours = CHIPS, speed = 2.2, up = 1.4, gravity = 3.5, life = 0.9, size = 0.055, spread = 0.4})


## Rears up and says it.
static func _fossil(v: GuestView, w: World, a: Guest.Act, own: bool) -> void:
	var f := sin(clampf(a.t / 1.4, 0.0, 1.0) * PI)
	if not own:
		v.shape = Basis(Vector3.UP, v.guest.heading) * Basis(Vector3.RIGHT, -f * 0.32) * Basis(Vector3.UP, -v.guest.heading) * (1.0 + f * 0.16)
	if _first(v, 2):
		v.truth.say(1.5)
	if a.t > 0.5 and _first(v, 4):
		w.fx.burst(v.place + Vector3(sin(v.guest.heading) * 0.6, 0.06, cos(v.guest.heading) * 0.6), {n = 12, colours = DUST, speed = 2.6, up = 0.5, life = 0.6, size = 0.05, spread = 0.3})


## Shakes and spits sparks, and everything else goes out.
static func _signal(v: GuestView, w: World, a: Guest.Act, own: bool) -> void:
	var k := a.t / a.dur
	if not own:
		v.shape = Basis(Vector3.BACK, snappedf(sin(a.t * 61.0) + sin(a.t * 37.0), 0.5) * 0.03 * (1.0 - k))
	if v.next < 0.0 and k < 0.85:
		v.next = 0.06
		w.fx.burst(v.place + Vector3(0, 1.5, 0), {n = 2, colours = SPARKS, speed = 1.6, up = 0.8, gravity = 0.0, life = 0.35, size = 0.05, spread = 0.3, glows = true})
