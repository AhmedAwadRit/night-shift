class_name HotdogPrep
extends Prep
## A hot dog: a bun, one of the sausages off the rollers, what goes on it, and paper round it. The sausages go on turning
## and get darker meanwhile.

## Seconds to squeeze for a line from end to end, and how much of it nobody complains about.
const LINE := 1.1
const ENOUGH := 0.6
const TOO_MUCH := 1.5
## How brown: under the first it is pale, over the second it is dark.
const GOLDEN := 0.38
const DARK := 0.74
const SAUCES := {"mustard": "Mustard", "ketchup": "Ketchup"}

## How brown each of those still on the rollers is, 0 to 1, or -1 where one was taken.
var rollers: Array[float] = [0.16, 0.52, 0.86, 0.6]


func _init(order_ := {}, by_itself_ := false) -> void:
	order = order_
	by_itself = by_itself_
	_empty()


func _empty() -> void:
	made = {"bun": false, "brown": -1.0, "mustard": 0.0, "ketchup": 0.0, "onions": false, "wrap": false, "spilt": false}


static func ask(rng: RandomNumberGenerator, plain := false) -> Dictionary:
	if plain:
		return {"how": "golden", "mustard": true, "ketchup": false, "onions": false}
	var k := rng.randi() % 4
	return {"how": "dark" if rng.randf() < 0.3 else "golden", "mustard": k == 0 or k == 2, "ketchup": k == 1 or k == 2, "onions": rng.randf() < 0.4}


static func said(o: Dictionary) -> String:
	var on: Array[String] = []
	for s: String in ["mustard", "ketchup", "onions"]:
		if o.get(s):
			on.append(s)
	var s := "One of the dark ones" if o.get("how") == "dark" else "A golden one"
	return s + (", nothing on it" if not on else ", with " + (" and ".join(on) if on.size() < 3 else "everything"))


func slip() -> Array[String]:
	if not order:
		return ["For the counter", "Any way you like"]
	var out: Array[String] = ["A dark one" if order.get("how") == "dark" else "A golden one"]
	for s: String in SAUCES:
		if order.get(s):
			out.append(SAUCES[s])
	if order.get("onions"):
		out.append("Onions")
	if out.size() == 1:
		out.append("Nothing on it")
	return out


static func colour_name(b: float) -> String:
	return "Pale one" if b < GOLDEN else "Golden one" if b < DARK else "Dark one"


func things() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not made.bun:
		out.append({"id": "bun", "name": "Bun", "hold": false, "why": ""})
	if made.brown < 0.0:
		for i in rollers.size():
			if rollers[i] >= 0.0:
				out.append({"id": "sausage_%d" % i, "name": colour_name(rollers[i]), "hold": false, "why": "" if made.bun else "A bun first"})
	var why := "The paper is on" if made.wrap else "" if made.brown >= 0.0 else "A sausage first"
	for s: String in SAUCES:
		out.append({"id": s, "name": SAUCES[s], "hold": not by_itself, "why": why})
	out.append({"id": "onions", "name": "Onions", "hold": false, "why": why if why else "They are on" if made.onions else ""})
	if made.wrap:
		out.append({"id": "take", "name": "Take it", "hold": false, "why": ""})
	else:
		out.append({"id": "wrap", "name": "Paper", "hold": false, "why": why})
	if made.bun:
		out.append({"id": "clear", "name": "Start again", "hold": false, "why": ""})
	return out


func next() -> String:
	if not made.bun:
		return "bun"
	if made.wrap:
		return "take"
	if made.brown < 0.0:
		for i in rollers.size():
			if rollers[i] >= 0.0 and (rollers[i] >= DARK) == (order.get("how") == "dark") and rollers[i] >= GOLDEN:
				return "sausage_%d" % i
		return ""
	for s: String in SAUCES:
		if order.get(s) and made[s] < ENOUGH + 0.15:
			return s
	if order.get("onions") and not made.onions:
		return "onions"
	return "wrap"


func how() -> String:
	var n := next()
	match n:
		"bun":
			return "First a [b]bun[/b]."
		"onions":
			return "Now the [b]onions[/b]."
		"wrap":
			return "Now [b]paper[/b] round it."
		"take":
			return "Done. [b]Take it[/b] to them."
		"":
			return "They’re still pale. Wait until one has turned [b]brown[/b]."
	if SAUCES.has(n):
		return "[b]%s[/b]. {hold} until the line goes from end to end." % SAUCES[n]
	return "Now a sausage off the rollers. They go on getting darker: take a [b]%s[/b] one." % ("dark" if order.get("how") == "dark" else "golden")


func press(id: String) -> void:
	if finished:
		return
	for t in things():
		if t.id == id and t.why:
			happened.emit("no", id)
			return
	match id:
		"bun":
			made.bun = true
			happened.emit("cup", id)
		"mustard", "ketchup":
			held = id
			happened.emit("pour", id)
		"onions":
			made.onions = true
			happened.emit("drop", id)
		"wrap":
			release()
			made.wrap = true
			happened.emit("lid", id)
		"take":
			finished = true
			happened.emit("take", id)
		"clear":
			release()
			_empty()
			happened.emit("clear", id)
		_:
			var i := id.trim_prefix("sausage_").to_int()
			made.brown = rollers[i]
			rollers[i] = -1.0
			happened.emit("sausage", id)


func tick(dt: float) -> void:
	for i in rollers.size():
		if rollers[i] >= 0.0:
			rollers[i] = minf(1.0, rollers[i] + dt / 60.0)
		elif made.brown < 0.0 or finished:
			rollers[i] = 0.05
	if not held:
		return
	made[held] += dt / LINE
	if by_itself and made[held] >= 1.0:
		release()
	elif made[held] >= TOO_MUCH:
		# Enough for two. It stops, nobody dies of it.
		made[held] = TOO_MUCH
		release()


func faults() -> Array[String]:
	var out: Array[String] = []
	if not order:
		return out
	if made.brown < GOLDEN:
		out.append("This one's still pink.")
	elif (made.brown >= DARK) != (order.get("how") == "dark"):
		out.append("A bit dark for me." if made.brown >= DARK else "I like them darker.")
	for s: String in SAUCES:
		if order.get(s) and made[s] < ENOUGH:
			out.append("Hardly any %s on that." % s if made[s] > 0.05 else "I did say %s." % s)
		elif not order.get(s) and made[s] > 0.05:
			out.append("There's %s on this." % s)
		elif made[s] >= TOO_MUCH:
			out.append("That's a lot of %s." % s)
	if made.onions != order.get("onions", false):
		out.append("No onions, I said." if made.onions else "Weren't there onions?")
	return out
