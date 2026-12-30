extends RefCounted
## What every test here starts from: a way to say what ought to be true, and a few ways to set up
## a night. Each function whose name starts with test_ is one test, and its name says what it is.

const STEP := 1.0 / 30.0

var failures: Array[String] = []
var checks := 0
var skipped := false
## Which test is running, for the complaints.
var now := ""


func check(ok: bool, what: String) -> bool:
	checks += 1
	if not ok and failures.size() < 40:
		failures.append("%s: %s" % [now, what])
	return ok


## For tests that take too long to run every time.
func skip() -> void:
	skipped = true


func same(got: Variant, want: Variant, what: String) -> bool:
	return check(typeof(got) == typeof(want) and got == want or (got is float or got is int) and (want is float or want is int) and got == want, "%s: got %s, wanted %s" % [what, got, want])


func at_least(got: float, want: float, what: String) -> bool:
	return check(got >= want, "%s: got %s, wanted at least %s" % [what, got, want])


func over(got: float, want: float, what: String) -> bool:
	return check(got > want, "%s: got %s, wanted more than %s" % [what, got, want])


func under(got: float, want: float, what: String) -> bool:
	return check(got < want, "%s: got %s, wanted less than %s" % [what, got, want])


# ------------------------------------------------------------- setting up


static func names(events: Array[Dictionary]) -> Array[String]:
	var out: Array[String] = []
	for e in events:
		out.append(e.e)
	return out


## Let time pass until something is true. Complains instead of hanging.
func until(n: Night, ok: Callable, secs := 120.0, inp: NightInput = null) -> Array[Dictionary]:
	var log_: Array[Dictionary] = []
	if not inp:
		inp = NightInput.new()
	var t := 0.0
	while t < secs and not ok.call():
		n.update(STEP, inp)
		log_.append_array(n.events)
		n.events.clear()
		t += STEP
	check(ok.call(), "still waiting after %s s (night %d, %s, bus %d %s)" % [secs, n.save.night, n.phase, n.bus.i, n.bus.phase])
	return log_


class Visit:
	var n: Night
	var g: Guest
	var s: Save


## A night with exactly one customer on the first bus, asking for one thing.
func visit(species: String, need: String, change := Callable()) -> Visit:
	var v := Visit.new()
	v.s = Shop.new_save(3)
	v.s.night = 9
	if change:
		change.call(v.s)
	v.n = Night.new(v.s, 11)
	v.n.plan.resize(1)
	v.n.plan[0].pax = [Routes.Passenger.new(species, need, "Something for the journey?", 1)]
	v.n.plan[0].dwell = 60.0
	v.n.tally.total = 1
	v.n.bus.wait = 0.1
	until(v.n, func() -> bool: return v.n.guests.any(func(g: Guest) -> bool: return g.state == "waiting"))
	v.g = v.n.guests[0]
	return v


## Put the clerk somewhere, standing still with these in hand.
func stand(n: Night, x: float, z: float, heading: float, hands: Array[String]) -> void:
	var c := n.clerk
	c.x = x
	c.z = z
	c.heading = heading
	c.vx = 0.0
	c.vz = 0.0
	c.hands = hands
	c.path = []
	c.then = null


func press(n: Night) -> Array[Dictionary]:
	n.update(STEP, NightInput.new())
	n.events.clear()
	var act := NightInput.new()
	act.act = true
	n.update(STEP, act)
	var out := n.events.duplicate()
	n.events.clear()
	return out


## Stand behind the counter, opposite them, and hold something out.
func hand(n: Night, g: Guest, id: String) -> Array[Dictionary]:
	stand(n, 0.6, g.z, PI / 2.0, [id])
	return press(n)
