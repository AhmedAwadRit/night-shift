extends RefCounted
# Small things that show above the floor, for anyone paying attention: the drip, the feather, the
# breath, the lamp that does not like them. No more than the rules let on. How each one carries
# head and arms is in view/bodies/manner.gd.

const DRIP := ["#8fe0ff", "#c4f2ff"]
const FEATHER := ["#9aa8c0", "#eef0f2"]
const BREATH := ["#ffffff", "#dff3fb"]


static func tick(v: GuestView, w: World, dt: float) -> void:
	v.next -= dt
	var p := v.place
	match v.guest.species:
		"reservoir":
			if v.next < 0.0:
				v.next = 0.16
				w.fx.burst(p + Vector3(randf_range(-0.2, 0.2), randf_range(0.5, 1.0), randf_range(-0.15, 0.15)), {n = 1, colours = DRIP, speed = 0.05, up = 0.0, life = 0.5, size = 0.045})
		"pigeons":
			if v.next < 0.0:
				v.next = randf_range(1.3, 2.7)
				w.fx.burst(p + Vector3(0, 0.9, 0), {n = 1, colours = FEATHER, speed = 0.4, up = 0.4, gravity = 0.7, life = 2.0, size = 0.07, flat = true})
		"frost":
			if v.next < 0.0:
				v.next = 1.5
				var a := v.guest.heading
				var mouth := p + Vector3(sin(a) * 0.3, v.tall() * 0.83, cos(a) * 0.3)
				w.fx.burst(mouth, {n = 7, colours = BREATH, speed = 0.3, up = 0.35, gravity = -0.5, life = 0.9, size = 0.055, spread = 0.06})
		"signal":
			if v.next < 0.0:
				# Ten times a second is often enough to throw the dice.
				v.next = 0.1
				for i in w.night.tubes.size():
					var at := w.night.tube_at[i]
					if w.night.tubes[i] > 0.0 and Vector2(at[0] - p.x, at[1] - p.z).length() < 2.6 and randf() < 0.22:
						w.flicker(i, 0.5)
