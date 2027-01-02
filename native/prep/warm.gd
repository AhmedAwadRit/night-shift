class_name WarmPrep
extends Prep
## Something off the shelf, in the microwave on the counter. How long it takes is on the door, and the buttons are yours.
## order: {id}. What comes of it is for Warmth to say.

## Of the oven's time in one of ours.
const FAST := 11.0
const MOST := 300
const ADDS := {"min": 60, "half": 30, "power": 10}


## Of this time round; `made.ran` is all of it.
var _now := 0.0


func _init(order_ := {}, by_itself_ := false) -> void:
	order = order_
	by_itself = by_itself_
	made = {"in": false, "set": 0, "on": false, "ran": 0.0, "rang": false}


static func said(o: Dictionary) -> String:
	return Data.PRODUCTS[o.id].name


func slip() -> Array[String]:
	return [said(order), "Hot"]


func screen() -> String:
	return MealPrep.clock(made.set - _now if made.on else float(made.set))


func want() -> int:
	return Warmth.secs(order.id)


func things() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not made.in:
		out.append({"id": "in", "name": "Put it in", "hold": false, "why": ""})
		return out
	if made.on:
		out.append({"id": "open", "name": "Stop it and open", "hold": false, "why": ""})
		return out
	if made.ran > 0.0:
		out.append({"id": "take", "name": "Take it", "hold": false, "why": ""})
	var full := "Five minutes is the most" if made.set >= MOST else ""
	out.append({"id": "min", "name": "1 minute", "hold": false, "why": full})
	out.append({"id": "half", "name": "30 seconds", "hold": false, "why": full})
	out.append({"id": "power", "name": "10 seconds", "hold": false, "why": full})
	out.append({"id": "clear", "name": "Clear", "hold": false, "why": "" if made.set else "Nothing to clear"})
	out.append({"id": "start", "name": "Start", "hold": false, "why": "" if made.set else "Put a time in first"})
	return out


func next() -> String:
	if not made.in:
		return "in"
	if made.on:
		return ""
	if made.ran > 0.0 and made.ran >= want() - Warmth.NEAR:
		return "take"
	var left: int = want() - roundi(made.ran) - made.set
	if left < 0:
		return "clear"
	return "min" if left >= 60 else "half" if left >= 30 else "power" if left >= 10 else "start"


func how() -> String:
	match next():
		"in":
			return "[b]Put it in[/b]."
		"clear":
			return "That’s too long. [b]Clear[/b] it, and once more."
		"start":
			return "That’s what it says on the door. [b]Start[/b]."
		"take":
			return "Done. [b]Take it[/b] to them, while it’s hot."
		"":
			return "It stops by itself."
	return "How long is [b]on the door[/b]: %s for this. Press the buttons until the oven says the same." % MealPrep.clock(want())


## How far along it is, 0..1.
func along() -> float:
	return clampf(_now / made.set, 0.0, 1.0) if made.on and made.set else 1.0 if made.rang else 0.0


func press(id: String) -> void:
	if finished:
		return
	for t in things():
		if t.id == id and t.why:
			happened.emit("no", id)
			return
	match id:
		"in":
			made.in = true
			happened.emit("shut", id)
		"min", "half", "power":
			made.set = mini(MOST, made.set + ADDS[id])
			happened.emit("beep", id)
		"clear":
			made.set = 0
			happened.emit("beep", id)
		"start":
			made.on = true
			made.rang = false
			_now = 0.0
			happened.emit("hum", id)
		"open":
			made.on = false
			made.set = 0
			happened.emit("stop", id)
		"take":
			finished = true
			happened.emit("take", id)


func tick(dt: float) -> void:
	if not made.on:
		return
	var by := minf(made.set - _now, dt * FAST)
	_now += by
	made.ran += by
	if _now >= made.set - 0.001:
		made.on = false
		made.rang = true
		made.set = 0
		happened.emit("ring", "take")
