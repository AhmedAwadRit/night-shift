class_name MealPrep
extends Prep
## Something out of a box, in the microwave: take the right one, prick the film, shut it in, and press what the box says.
## Each of them wants its own time and its own heat. Half a minute in there is a second out here.

const DISHES := {
	"lasagne": {"name": "Lasagne", "secs": 180, "power": "high"},
	"soup": {"name": "Soup", "secs": 90, "power": "high"},
	"pie": {"name": "Fish pie", "secs": 150, "power": "mid"},
	"porridge": {"name": "Porridge", "secs": 60, "power": "mid"},
	"pudding": {"name": "Rice pudding", "secs": 120, "power": "low"},
}
const POWERS: Array[String] = ["low", "mid", "high"]
const WORDS := {"low": "LOW", "mid": "MEDIUM", "high": "HIGH"}
## Of the oven's time in one of ours.
const FAST := 30.0
const MOST := 300
## So far off is still right.
const NEAR := 16
## The film lets go after so much of it, if nobody has pricked it.
const BURSTS := 42.0


func _init(order_ := {}, by_itself_ := false) -> void:
	order = order_
	by_itself = by_itself_
	_empty()


func _empty() -> void:
	made = {"dish": "", "pricked": false, "in": false, "set": 0, "power": "high", "on": false, "ran": 0.0, "hot": "", "rang": false, "burst": false}


static func ask(rng: RandomNumberGenerator, plain := false) -> Dictionary:
	if plain:
		return {"dish": "soup", "more": 0}
	var ids := DISHES.keys()
	var dish: String = ids[rng.randi() % ids.size()]
	var luck := rng.randf()
	return {"dish": dish, "more": 30 if luck < 0.25 else -30 if luck < 0.4 and DISHES[dish].secs > 60 else 0}


static func said(o: Dictionary) -> String:
	var what: String = DISHES[o.get("dish", "soup")].name
	match int(o.get("more", 0)):
		30:
			return what + ", and half a minute longer than it says"
		-30:
			return what + ", but half a minute less than it says"
	return what + ", the way it says on the box"


func slip() -> Array[String]:
	if not order:
		return ["For the counter", "Any way you like"]
	return [DISHES[order.dish].name, {30: "Half a minute longer", -30: "Half a minute less"}.get(int(order.get("more", 0)), "As on the box")]


static func clock(secs: float) -> String:
	var s := ceili(secs)
	return "%d:%02d" % [s / 60, s % 60]


## What is printed on the box of it.
static func label(dish: String) -> String:
	return "%s %s" % [clock(DISHES[dish].secs), WORDS[DISHES[dish].power]] if dish else ""


## What the oven shows.
func screen() -> String:
	if made.rang:
		return "END"
	if made.on:
		return clock(made.set - made.ran)
	return clock(made.set) if made.set else "0:00"


func want() -> int:
	return DISHES[order.dish].secs + int(order.get("more", 0)) if order else DISHES[made.dish].secs if made.dish else 90


func things() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not made.dish:
		for id: String in DISHES:
			out.append({"id": id, "name": "%s: %s" % [DISHES[id].name, label(id)], "hold": false, "why": ""})
		return out
	if not made.in:
		out.append({"id": "fork", "name": "Prick the film", "hold": false, "why": "It's pricked" if made.pricked else ""})
		out.append({"id": "in", "name": "Put it in", "hold": false, "why": ""})
		out.append({"id": "again", "name": "Put it back", "hold": false, "why": ""})
		return out
	if made.on:
		out.append({"id": "open", "name": "Stop it and open", "hold": false, "why": ""})
		return out
	if made.ran > 0.0:
		out.append({"id": "take", "name": "Take it", "hold": false, "why": ""})
	var full := "Five minutes is the most" if made.set >= MOST else ""
	out.append({"id": "min", "name": "1 minute", "hold": false, "why": full})
	out.append({"id": "half", "name": "30 seconds", "hold": false, "why": full})
	out.append({"id": "power", "name": "Heat: %s" % WORDS[made.power].to_lower(), "hold": false, "why": ""})
	out.append({"id": "clear", "name": "Clear", "hold": false, "why": "" if made.set else "Nothing to clear"})
	out.append({"id": "start", "name": "Start", "hold": false, "why": "" if made.set or by_itself else "Put a time in first"})
	if made.ran <= 0.0:
		out.append({"id": "again", "name": "Start again", "hold": false, "why": ""})
	return out


func next() -> String:
	if not made.dish:
		return order.get("dish", "soup")
	if not made.in:
		return "in" if made.pricked else "fork"
	if made.on:
		return ""
	if made.ran > 0.0:
		return "take"
	if by_itself:
		return "start"
	if made.power != DISHES[made.dish].power:
		return "power"
	var left: int = want() - made.set
	if left < 0:
		return "clear"
	return "min" if left >= 60 else "half" if left >= 30 else "start"


func gauge() -> Dictionary:
	if made.on:
		return {"at": "open", "v": clampf(made.ran / made.set, 0.0, 1.0), "from": 1.0, "to": 1.0, "word": screen()}
	return {}


func how() -> String:
	var n := next()
	match n:
		"fork":
			return "[b]Prick the film[/b] first, or it goes all over the oven."
		"in":
			return "[b]Put it in[/b]."
		"power":
			return "The box says what heat. The [b]heat[/b] button goes from one to the next."
		"min", "half":
			return "The box says how long. Press [b]1 minute[/b] and [b]30 seconds[/b] until the oven says the same."
		"clear":
			return "That’s too long. [b]Clear[/b] it, and once more."
		"start":
			return "That’s what the box says. [b]Start[/b]."
		"take":
			return "Done. [b]Take it[/b] to them."
		"":
			return "It stops by itself."
	return "Take the box they asked for: [b]%s[/b]." % DISHES[n].name.to_lower()


func press(id: String) -> void:
	if finished:
		return
	for t in things():
		if t.id == id and t.why:
			happened.emit("no", id)
			return
	match id:
		"fork":
			made.pricked = true
			happened.emit("drop", id)
		"in":
			made.in = true
			happened.emit("shut", id)
		"again":
			_empty()
			happened.emit("clear", id)
		"min", "half":
			made.set = mini(MOST, made.set + (60 if id == "min" else 30))
			happened.emit("beep", id)
		"power":
			made.power = POWERS[(POWERS.find(made.power) + 1) % POWERS.size()]
			happened.emit("beep", id)
		"clear":
			made.set = 0
			happened.emit("beep", id)
		"start":
			if by_itself and not made.set:
				made.set = want()
				made.power = DISHES[made.dish].power
			made.on = true
			made.rang = false
			made.ran = 0.0
			made.hot = made.power
			happened.emit("hum", id)
		"open":
			made.on = false
			made.set = 0
			happened.emit("stop", id)
		"take":
			finished = true
			happened.emit("take", id)
		_:
			if not made.dish and DISHES.has(id):
				made.dish = id
				happened.emit("cup", id)


func tick(dt: float) -> void:
	if not made.on:
		return
	made.ran = minf(made.set, made.ran + dt * FAST)
	if not made.pricked and not made.burst and made.ran > BURSTS:
		made.burst = true
		happened.emit("spill", "start")
	if made.ran >= made.set:
		made.on = false
		made.rang = true
		made.set = 0
		happened.emit("ring", "take")


func faults() -> Array[String]:
	var out: Array[String] = []
	if not made.dish or not order:
		return out
	if made.dish != order.dish:
		out.append("I said %s." % DISHES[order.dish].name.to_lower())
	# Somebody else's dish can still be done right.
	var right: int = DISHES[made.dish].secs + int(order.get("more", 0))
	if made.ran < right - NEAR:
		out.append("It's still ice in the middle.")
	elif made.ran > right + NEAR:
		out.append("You've boiled it to the box.")
	var off := POWERS.find(made.hot) - POWERS.find(DISHES[made.dish].power)
	if off > 0:
		out.append("Burnt round the edge and cold inside.")
	elif off < 0:
		out.append("Lukewarm. At best.")
	if made.burst:
		out.append("Half of it is on the ceiling of that thing.")
	return out
