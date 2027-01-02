class_name SlushPrep
extends Prep
## A slush: a cup under one of two taps, or under one and then the other, a dome on it and a straw. It does not run like
## coffee does. It comes in lumps, a little and then a lot, so that nobody can count it: you have to watch.

const CUPS := {"small": "Small cup", "large": "Large cup"}
const TAPS := {"blue": "Blue", "red": "Red"}
const POUR := 2.1
const ENOUGH := 0.78

var _lump := 0.0


func _init(order_ := {}, by_itself_ := false) -> void:
	order = order_
	by_itself = by_itself_
	_empty()


func _empty() -> void:
	made = {"cup": "", "blue": 0.0, "red": 0.0, "lid": false, "straw": false}


static func ask(rng: RandomNumberGenerator, plain := false) -> Dictionary:
	if plain:
		return {"cup": "small", "mix": "blue", "straw": true}
	return {"cup": "large" if rng.randf() < 0.45 else "small", "mix": ["blue", "red", "both"][rng.randi() % 3], "straw": rng.randf() < 0.7}


static func said(o: Dictionary) -> String:
	return "A %s %s%s" % [o.get("cup", "small"), {"blue": "blue one", "red": "red one", "both": "one, half blue and half red"}[o.get("mix", "blue")], ", with a straw" if o.get("straw") else ", no straw"]


func slip() -> Array[String]:
	if not order:
		return ["For the counter", "Any way you like"]
	return [CUPS[order.get("cup", "small")], {"blue": "Blue", "red": "Red", "both": "Half blue, half red"}[order.get("mix", "blue")], "A straw" if order.get("straw") else "No straw"]


func _full() -> float:
	return made.blue + made.red


func things() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not made.cup:
		for c: String in CUPS:
			out.append({"id": c, "name": CUPS[c], "hold": false, "why": ""})
	var why := "The lid is on" if made.lid else "" if made.cup else "A cup first"
	for t: String in TAPS:
		out.append({"id": t, "name": TAPS[t], "hold": not by_itself, "why": why if why else "It's full" if _full() >= 1.0 else ""})
	out.append({"id": "straw", "name": "Straw", "hold": false, "why": "It's in" if made.straw else "" if made.lid else "The lid first"})
	if made.lid:
		out.append({"id": "take", "name": "Take it", "hold": false, "why": ""})
	else:
		out.append({"id": "lid", "name": "Lid", "hold": false, "why": why if why else "" if _full() > 0.1 else "Something in it first"})
	if made.cup:
		out.append({"id": "clear", "name": "Start again", "hold": false, "why": ""})
	return out


func next() -> String:
	if not made.cup:
		return order.get("cup", "small")
	if made.lid:
		return "straw" if order.get("straw") and not made.straw else "take"
	var mix: String = order.get("mix", "blue")
	if mix == "both":
		return "blue" if made.blue < 0.42 else "red" if _full() < ENOUGH + 0.08 else "lid"
	return mix if made[mix] < ENOUGH + 0.06 else "lid"


func gauge() -> Dictionary:
	if made.cup and not made.lid:
		return {"at": "lid", "v": _full(), "from": ENOUGH, "to": 1.0, "word": "", "half": order.get("mix") == "both"}
	return {}


func how() -> String:
	var n := next()
	match n:
		"small", "large":
			return "First a cup. There are [b]two sizes[/b]: the slip says which one they want."
		"lid":
			return "That’s enough in it. Now the [b]lid[/b]."
		"straw":
			return "And a [b]straw[/b], through the lid."
		"take":
			return "Done. [b]Take it[/b] to them."
	if order.get("mix") == "both":
		return "Half blue, half red. {hold} the [b]%s[/b] tap, and let go %s." % [n, "at the line" if n == "blue" else "when it’s in the green"]
	return "The [b]%s[/b] tap. {hold}, and let go when it’s in the green. It comes in lumps." % n


func choices() -> Array[String]:
	if not made.cup:
		return ["small", "large"]
	return []


func press(id: String) -> void:
	if finished:
		return
	for t in things():
		if t.id == id and t.why:
			happened.emit("no", id)
			return
	match id:
		"small", "large":
			made.cup = id
			happened.emit("cup", id)
		"blue", "red":
			held = id
			happened.emit("pour", id)
		"lid":
			release()
			made.lid = true
			happened.emit("lid", id)
		"straw":
			made.straw = true
			happened.emit("drop", id)
		"take":
			finished = true
			happened.emit("take", id)
		"clear":
			release()
			_empty()
			happened.emit("clear", id)


## How fast it comes just now: in lumps.
func rate() -> float:
	return 0.35 + 1.3 * pow(0.5 + 0.5 * sin(_lump * 7.3) * cos(_lump * 2.9), 1.4)


func tick(dt: float) -> void:
	_lump += dt
	if not held:
		return
	made[held] += dt / POUR * rate() * (0.72 if made.cup == "large" else 1.0)
	var mix: String = order.get("mix", "blue")
	if by_itself and (_full() >= 0.88 or mix == "both" and held == "blue" and made.blue >= 0.45):
		release()
	elif _full() > 1.04:
		_empty()
		held = ""
		happened.emit("spill", "cup")


func faults() -> Array[String]:
	var out: Array[String] = []
	if not order:
		return out
	if made.cup != order.get("cup"):
		out.append("I said %s." % order.get("cup"))
	if _full() < ENOUGH:
		out.append("You could fit more in that.")
	match order.get("mix", "blue"):
		"both":
			if minf(made.blue, made.red) < 0.05:
				out.append("Both, I said.")
			elif absf(made.blue - made.red) > 0.34:
				out.append("That isn't half and half.")
		"blue":
			if made.red > 0.05:
				out.append("There's red in my blue.")
		"red":
			if made.blue > 0.05:
				out.append("There's blue in my red.")
	if made.straw != bool(order.get("straw", false)):
		out.append("No straw, I said." if made.straw else "How do I drink this?")
	return out
