class_name NoodlesPrep
extends Prep
## Night noodles: a nest of them into the boiling water, out again at the right moment, soup to the line, what goes on
## top, and a lid. The water does not wait: whoever looks away has soft ones.

## Seconds from dry to mush, and where on the way they are as somebody likes them.
const COOKS := 9.0
const BITE := [0.38, 0.62]
const SOFT := [0.62, 0.9]
const POUR := 1.5
const ENOUGH := 0.72
const SOUPS := {"clear": "Clear soup", "red": "Red soup"}
const TOPS := {"egg": "Egg", "greens": "Spring onion", "chilli": "Chilli"}


func _init(order_ := {}, by_itself_ := false) -> void:
	order = order_
	by_itself = by_itself_
	_empty()


func _empty() -> void:
	made = {"in": false, "cook": 0.0, "out": false, "clear": 0.0, "red": 0.0, "egg": false, "greens": false, "chilli": false, "lid": false}


static func ask(rng: RandomNumberGenerator, plain := false) -> Dictionary:
	if plain:
		return {"how": "soft", "soup": "clear", "egg": true, "greens": false, "chilli": false}
	return {"how": "bite" if rng.randf() < 0.45 else "soft", "soup": "red" if rng.randf() < 0.5 else "clear",
		"egg": rng.randf() < 0.5, "greens": rng.randf() < 0.5, "chilli": rng.randf() < 0.35}


static func said(o: Dictionary) -> String:
	var on: Array[String] = []
	for t: String in TOPS:
		if o.get(t):
			on.append({"egg": "an egg", "greens": "spring onion", "chilli": "chilli"}[t])
	return "%s, %s soup%s" % ["With some bite" if o.get("how") == "bite" else "Nice and soft", o.get("soup", "clear"), ", and " + ", ".join(on) if on else ", nothing on top"]


func slip() -> Array[String]:
	if not order:
		return ["For the counter", "Any way you like"]
	var out: Array[String] = ["Some bite" if order.get("how") == "bite" else "Soft", SOUPS[order.get("soup", "clear")]]
	for t: String in TOPS:
		if order.get(t):
			out.append(TOPS[t])
	return out


func things() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not made.in:
		out.append({"id": "nest", "name": "Noodles", "hold": false, "why": ""})
	elif not made.out:
		out.append({"id": "lift", "name": "Lift them out", "hold": false, "why": ""})
	var why := "The lid is on" if made.lid else "" if made.out else "Noodles first"
	for s: String in SOUPS:
		out.append({"id": s, "name": SOUPS[s], "hold": not by_itself, "why": why if why else "It's full" if _soup() >= 1.0 else ""})
	for t: String in TOPS:
		out.append({"id": t, "name": TOPS[t], "hold": false, "why": why if why else "It's on" if made[t] else ""})
	if made.lid:
		out.append({"id": "take", "name": "Take it", "hold": false, "why": ""})
	else:
		out.append({"id": "lid", "name": "Lid", "hold": false, "why": why if why else "" if _soup() > 0.1 else "Soup first"})
	if made.in:
		out.append({"id": "again", "name": "Start again", "hold": false, "why": ""})
	return out


func _soup() -> float:
	return made.clear + made.red


func _band() -> Array:
	return BITE if order.get("how") == "bite" else SOFT


func next() -> String:
	if not made.in:
		return "nest"
	if not made.out:
		return "lift" if made.cook >= _band()[0] + 0.06 else ""
	if made.lid:
		return "take"
	var s: String = order.get("soup", "clear")
	if _soup() < ENOUGH + 0.1:
		return s
	for t: String in TOPS:
		if order.get(t) and not made[t]:
			return t
	return "lid"


## For the measure beside it.
func gauge() -> Dictionary:
	if made.in and not made.out:
		return {"at": "lift", "v": made.cook, "from": _band()[0] if order else BITE[0], "to": _band()[1] if order else SOFT[1], "word": "dry" if made.cook < BITE[0] else "some bite" if made.cook < BITE[1] else "soft" if made.cook < SOFT[1] else "mush"}
	if made.out and not made.lid:
		return {"at": "lid", "v": _soup(), "from": ENOUGH, "to": 1.0, "word": ""}
	return {}


func how() -> String:
	var n := next()
	match n:
		"nest":
			return "First the [b]noodles[/b], into the boiling water."
		"lift":
			return "Now! [b]Lift them out[/b], or they go soft."
		"lid":
			return "That’s all of it. Now the [b]lid[/b]."
		"take":
			return "Done. [b]Take it[/b] to them."
		"":
			return "They’re cooking. Lift them out when it’s in the [b]green[/b]."
	if SOUPS.has(n):
		return "Now the [b]%s[/b]. {hold}, and let go when it’s in the green." % SOUPS[n].to_lower()
	return "What goes on top: [b]%s[/b]." % TOPS[n].to_lower()


func press(id: String) -> void:
	if finished:
		return
	for t in things():
		if t.id == id and t.why:
			happened.emit("no", id)
			return
	match id:
		"nest":
			made.in = true
			happened.emit("drop", id)
		"lift":
			made.out = true
			happened.emit("cup", id)
		"again":
			release()
			_empty()
			happened.emit("clear", id)
		"clear", "red":
			held = id
			happened.emit("pour", id)
		"egg", "greens", "chilli":
			made[id] = true
			happened.emit("drop", id)
		"lid":
			release()
			made.lid = true
			happened.emit("lid", id)
		"take":
			finished = true
			happened.emit("take", id)


func tick(dt: float) -> void:
	if made.in and not made.out:
		made.cook = minf(1.0, made.cook + dt / COOKS)
		if by_itself and made.cook >= _band()[0] + 0.12:
			made.out = true
			happened.emit("cup", "lift")
	if not held:
		return
	made[held] += dt / POUR
	if by_itself and _soup() >= 0.9:
		release()
	elif _soup() >= 1.06:
		made[held] = 1.0 - (_soup() - made[held])
		happened.emit("drip", held)
		release()


func faults() -> Array[String]:
	var out: Array[String] = []
	if not order:
		return out
	var b := _band()
	if made.cook < b[0]:
		out.append("These are still crunchy." if made.cook < BITE[0] else "I like them softer.")
	elif made.cook > b[1]:
		out.append("They've gone to mush." if made.cook > SOFT[1] else "A bit soft for me.")
	var s: String = order.get("soup", "clear")
	var other := "red" if s == "clear" else "clear"
	if made[other] > 0.05:
		out.append("That's the %s soup." % other if made[s] < 0.05 else "You've mixed the soups.")
	elif made[s] < ENOUGH:
		out.append("Not much soup in that.")
	for t: String in TOPS:
		if made[t] and not order.get(t):
			out.append({"egg": "I didn't ask for an egg.", "greens": "No onion, I said.", "chilli": "That's HOT."}[t])
		elif order.get(t) and not made[t]:
			out.append({"egg": "Wasn't there an egg?", "greens": "No green on it?", "chilli": "I did say chilli."}[t])
	return out
