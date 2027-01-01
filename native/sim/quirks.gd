class_name Quirks
extends RefCounted
## How each of them wants to be treated, which the floor does not say. Getting it wrong the first time costs nothing: they
## say what it was, and it goes into the notes (save.taught, as quirk-<species>). After that it is a mistake.
##
##   asleep    the sleepwalker: do not speak to them, they say it by themselves
##   slow      the reservoir: needs a moment before it can speak, and is not to be asked twice
##   rush      the pigeons: nobody runs at them
##   hot       frost: nothing hot in your hands near it
##   stare     the statue: takes what lies on the counter once nobody is looking
##   short     the fossil: cannot reach over the counter
##   twice     the signal: the first thing it says is somebody else's
##   melts     the candle: gets shorter while it waits
##   opposite  the backwards man: means the opposite of what he says
##   pair      the tailor: wants two of everything
##   wind      the tin toy: has to be wound up from the front before it can speak
##   invited   the vampire: stands in the doorway until somebody asks them in
##
## Night emits {e: "quirk", g, species, first}, {e: "laid", g, id} for what waits on the counter to be taken, {e: "wind",
## g, turns}, {e: "half", g, id} for the first one of a pair, {e: "doorstep", g} and {e: "invited", g}.

## Seconds until somebody asleep says it by themselves, and until a candle has run away altogether.
const MUMBLES := 5.5
const MELTS := 46.0
## Turns of the key, and seconds they last.
const TURNS := 3
const RUNS := 34.0

var _n: Night


func _init(n: Night) -> void:
	_n = n


## What kind of treatment this one needs tonight, or "".
func of(g: Guest) -> String:
	if g.folk or g.duty or g.awake:
		return ""
	var q: Dictionary = Data.SPECIES[g.species].quirk
	return q.kind if q and q.from <= _n.save.night else ""


func knows(sp: String) -> bool:
	return _n.save.taught.has("quirk-" + sp)


## They were not treated the way they want to be. Once a visit at most.
func slip(g: Guest) -> void:
	if g.minded:
		return
	g.minded = true
	var first := not knows(g.species)
	learn(g)
	var said: String = Data.SPECIES[g.species].quirk.slip
	if said:
		g.says = Guest.Says.new(said, "upset")
	_n._emit({"e": "quirk", "g": g, "species": g.species, "first": first})
	if not first:
		_n._lose_streak()
		_n.danger.slip("quirk", g)


func learn(g: Guest) -> void:
	if not knows(g.species):
		_n.save.taught.append("quirk-" + g.species)


## Every step, for everybody at the counter.
func step(g: Guest, dt: float) -> void:
	var k := of(g)
	if not k or g.state != "waiting" or _n.teaching:
		return
	var c := _n.clerk
	var d := JsMath.hypot(c.x - g.x, c.z - g.z)
	match k:
		"asleep":
			if g.ready and g.t > MUMBLES and g.answer <= 0.0:
				learn(g)
				_n._ask(g)
		"rush":
			if c.x > 1.9 and d < 1.0 and c.speed > 2.7:
				g.itch += dt
				if g.itch > 0.14 and not g.minded:
					_n.grime.splash(g.x + 0.3, g.z + 0.2, 0.8, 0.35, 0.0, _n.rng)
					slip(g)
		"hot":
			if d < 2.3 and c.hands.any(func(id: String) -> bool: return Data.PRODUCTS[id].tags.has("hot")):
				g.itch += dt
				if g.itch > 1.1:
					slip(g)
			else:
				g.itch = 0.0
		"melts":
			g.melt = minf(1.0, g.melt + dt / MELTS)
			g.itch += dt
			if g.itch > 5.0:
				g.itch = 0.0
				_n.grime.splash(g.x + 0.1, g.z + 0.1, 0.25 + g.melt * 0.2, 0.3, 0.0, _n.rng)
			if g.melt >= 1.0:
				learn(g)
				_n._give_up(g)
		"stare":
			if g.laid:
				_lies_there(g, dt, d)
		"wind":
			if not g.ready and g.wound > 0.0:
				# It runs on, and then it stops in the middle of a word.
				g.wound = maxf(0.0, g.wound - dt / RUNS)
				if g.wound == 0.0:
					_n._emit({"e": "wind", "g": g, "turns": 0})


## It only moves when nobody is looking.
func _lies_there(g: Guest, dt: float, d: float) -> void:
	var c := _n.clerk
	var to := JsMath.atan2(g.x - c.x, g.z - c.z)
	var off := absf(fposmod(to - c.heading + PI, TAU) - PI)
	if d > 3.0 or off > 1.75:
		g.itch += dt
		if g.itch > 0.55:
			var id := g.laid
			g.laid = ""
			g.itch = 0.0
			learn(g)
			_n._takes(g, id)
		return
	g.itch = 0.0
	g.stared += dt
	if g.stared > 9.0:
		g.stared = 0.0
		g.minded = false
		slip(g)


## The button, held out to somebody who has not spoken yet. True if that was all there is to it.
func spoken_to(g: Guest) -> bool:
	match of(g):
		"asleep":
			slip(g)
			g.awake = true
			g.answer = 1.2
			_n._emit({"e": "woke", "g": g})
			return true
		"slow":
			if g.answer > 0.0:
				slip(g)
				return true
			g.answer = 2.6
			g.says = Guest.Says.new(Data.NEWCOMER_WORDS.slow, "chat")
			_n._emit({"e": "talk", "g": g, "first": true})
			return true
		"wind":
			if g.wound < 1.0:
				wind(g)
				return true
	return false


## In the doorway, and no further. True as long as they stay there.
func kept_out(g: Guest) -> bool:
	if g.asked or of(g) != "invited" or g.z > -0.5 or g.path.size() > 1:
		return false
	g.state = "doorstep"
	g.t = 0.0
	g.itch = 2.0
	_n._emit({"e": "doorstep", "g": g})
	return true


## They ask now and then, in case nobody has seen them.
func wait_outside(g: Guest, dt: float) -> void:
	g.speed = maxf(0.0, g.speed - dt * 9.0)
	g.heading = Night._turn(g.heading, 0.0, dt * 5.0)
	g.itch += dt
	if g.itch > 3.2 and not g.says:
		var all: Array = Data.NEWCOMER_WORDS.doorstep
		g.says = Guest.Says.new(all[g.tries % all.size()], "chat")
		g.tries += 1
	elif g.says and g.says.t > 3.4:
		g.says = null
		g.itch = -3.0


func invite(g: Guest) -> void:
	if g.state != "doorstep":
		return
	learn(g)
	g.asked = true
	g.tries = 0
	g.itch = 0.0
	g.state = "entering"
	g.t = 0.0
	g.path = [PackedFloat64Array([g.x, 0.45])]
	g.says = Guest.Says.new(Data.NEWCOMER_WORDS.invited, "chat")
	_n._emit({"e": "invited", "g": g})


## A turn of its key. From behind the counter there is nothing to turn.
func wind(g: Guest) -> void:
	if _n._staff_side():
		g.says = Guest.Says.new(Data.NEWCOMER_WORDS.stopped, "chat")
		_n._emit({"e": "stopped", "g": g})
		return
	learn(g)
	g.wound = minf(1.0, g.wound + 1.0 / TURNS + 0.001)
	_n._emit({"e": "wind", "g": g, "turns": roundi(g.wound * TURNS)})
	if g.wound >= 1.0 and g.ready:
		g.answer = 0.8


## Something held out that is what they want. True if it does not simply go from hand to hand.
func held_out(g: Guest, id: String) -> bool:
	match of(g):
		"short":
			if _n._staff_side():
				if g.minded:
					g.says = Guest.Says.new(Data.SPECIES[g.species].quirk.slip, "hint")
				else:
					slip(g)
				return true
		"stare":
			if not g.laid:
				_n.clerk.hands.pop_back()
				g.laid = id
				g.itch = 0.0
				g.stared = 0.0
				_n._emit({"e": "laid", "g": g, "id": id})
			return true
		"wind":
			if g.wound <= 0.0:
				g.says = Guest.Says.new(Data.NEWCOMER_WORDS.stopped, "chat")
				return true
	return false


## The words for an order, if they are not simply the words.
func put(g: Guest) -> String:
	if of(g) != "twice":
		return g.line
	var all: Array[String] = []
	for need: String in Data.LINES:
		if need != g.need:
			all.append_array(Data.LINES[need])
	g.mixed = true
	learn(g)
	return Data.NEWCOMER_WORDS.twice % [all[g.seed % all.size()], g.line]
