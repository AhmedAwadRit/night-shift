class_name WafflePrep
extends Prep
## A waffle: batter into the iron, shut it, turn it over when that side is done, open it when the other one is, and what
## goes on it. Both sides brown at their own pace and nobody can see them with the iron shut: the steam tells.

## Seconds from batter to charcoal.
const BAKES := 7.0
const GOLD := [0.45, 0.7]
const DARK := [0.7, 0.9]
const POUR := 1.3
const ENOUGH := 0.7
const TOPS := {"syrup": "Syrup", "cream": "Cream", "berries": "Berries"}


func _init(order_ := {}, by_itself_ := false) -> void:
	order = order_
	by_itself = by_itself_
	_empty()


func _empty() -> void:
	made = {"batter": 0.0, "shut": false, "turned": false, "a": 0.0, "b": 0.0, "open": false, "syrup": false, "cream": false, "berries": false, "wrap": false}


static func ask(rng: RandomNumberGenerator, plain := false) -> Dictionary:
	if plain:
		return {"how": "golden", "syrup": true, "cream": false, "berries": false}
	var k := rng.randi() % 5
	return {"how": "dark" if rng.randf() < 0.35 else "golden", "syrup": k == 0 or k == 3, "cream": k == 1 or k == 3, "berries": k == 2 or k == 3 or k == 1}


static func said(o: Dictionary) -> String:
	var on: Array[String] = []
	for t: String in TOPS:
		if o.get(t):
			on.append(t)
	return "%s%s" % ["Dark, please" if o.get("how") == "dark" else "Golden, please", ", plain" if not on else ", with " + (" and ".join(on) if on.size() < 3 else "everything")]


func slip() -> Array[String]:
	if not order:
		return ["For the counter", "Any way you like"]
	var out: Array[String] = ["Dark" if order.get("how") == "dark" else "Golden"]
	for t: String in TOPS:
		if order.get(t):
			out.append(TOPS[t])
	if out.size() == 1:
		out.append("Nothing on it")
	return out


func _band() -> Array:
	return DARK if order.get("how") == "dark" else GOLD


## The side that lies on the heat.
func _side() -> String:
	return "b" if made.turned else "a"


func things() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not made.shut:
		out.append({"id": "batter", "name": "Batter", "hold": not by_itself, "why": "That's plenty" if made.batter >= 1.0 else ""})
		out.append({"id": "shut", "name": "Shut it", "hold": false, "why": "" if made.batter > 0.15 else "Batter first"})
	elif not made.open:
		if not made.turned:
			out.append({"id": "turn", "name": "Turn it over", "hold": false, "why": ""})
		out.append({"id": "open", "name": "Open it", "hold": false, "why": "" if made.turned else "The other side first"})
	var why := "It's wrapped" if made.wrap else "" if made.open else "Not baked yet"
	for t: String in TOPS:
		out.append({"id": t, "name": TOPS[t], "hold": false, "why": why if why else "It's on" if made[t] else ""})
	if made.wrap:
		out.append({"id": "take", "name": "Take it", "hold": false, "why": ""})
	else:
		out.append({"id": "wrap", "name": "Paper", "hold": false, "why": why})
	if made.batter > 0.0:
		out.append({"id": "clear", "name": "Start again", "hold": false, "why": ""})
	return out


func next() -> String:
	if not made.shut:
		return "batter" if made.batter < ENOUGH + 0.1 else "shut"
	if not made.open:
		return ("open" if made.turned else "turn") if made[_side()] >= _band()[0] + 0.07 else ""
	if made.wrap:
		return "take"
	for t: String in TOPS:
		if order.get(t) and not made[t]:
			return t
	return "wrap"


func gauge() -> Dictionary:
	if not made.shut:
		return {"at": "shut", "v": made.batter, "from": ENOUGH, "to": 1.0, "word": ""}
	if not made.open:
		var v: float = made[_side()]
		return {"at": "open", "v": v, "from": _band()[0] if order else GOLD[0], "to": _band()[1] if order else DARK[1], "word": "pale" if v < GOLD[0] else "golden" if v < GOLD[1] else "dark" if v < DARK[1] else "burning"}
	return {}


func how() -> String:
	var n := next()
	match n:
		"batter":
			return "First the [b]batter[/b]. {hold}, and let go when it’s in the green."
		"shut":
			return "Now [b]shut[/b] the iron."
		"turn":
			return "That side is done. [b]Turn it over[/b]."
		"open":
			return "The other side is done too. [b]Open it[/b], quickly."
		"wrap":
			return "Now [b]paper[/b] round it."
		"take":
			return "Done. [b]Take it[/b] to them."
		"":
			return "It’s baking. Wait until it’s in the [b]green[/b], then %s." % ("open it" if made.turned else "turn it over")
	return "What goes on it: [b]%s[/b]." % TOPS[n].to_lower()


func press(id: String) -> void:
	if finished:
		return
	for t in things():
		if t.id == id and t.why:
			happened.emit("no", id)
			return
	match id:
		"batter":
			held = id
			happened.emit("pour", id)
		"shut":
			release()
			made.shut = true
			happened.emit("lid", id)
		"turn":
			made.turned = true
			happened.emit("turn", id)
		"open":
			made.open = true
			happened.emit("open", id)
		"syrup", "cream", "berries":
			made[id] = true
			happened.emit("drop", id)
		"wrap":
			made.wrap = true
			happened.emit("lid", id)
		"take":
			finished = true
			happened.emit("take", id)
		"clear":
			release()
			_empty()
			happened.emit("clear", id)


func tick(dt: float) -> void:
	if made.shut and not made.open:
		var s := _side()
		made[s] = minf(1.0, made[s] + dt / BAKES)
		if by_itself and made[s] >= _band()[0] + 0.1:
			press("open" if made.turned else "turn")
	if not held:
		return
	made.batter += dt / POUR
	if by_itself and made.batter >= 0.88:
		release()
	elif made.batter > 1.12:
		# Down the sides and into the works.
		made.batter = 1.12
		happened.emit("drip", held)
		release()


func faults() -> Array[String]:
	var out: Array[String] = []
	if not order:
		return out
	if made.batter < ENOUGH:
		out.append("There's a corner missing.")
	elif made.batter > 1.05:
		out.append("It's grown a skirt.")
	var b := _band()
	var bad := 0
	for s: String in ["a", "b"]:
		if made[s] < b[0]:
			bad -= 1
		elif made[s] > b[1]:
			bad += 1
	if made.a > DARK[1] or made.b > DARK[1]:
		out.append("This side is charcoal.")
	elif bad:
		out.append("It's pale on %s." % ("both sides" if bad < -1 else "one side") if bad < 0 else "A bit dark for me.")
	elif (made.a < b[0]) != (made.b < b[0]):
		out.append("One side of each, is it?")
	for t: String in TOPS:
		if made[t] and not order.get(t):
			out.append("I didn't ask for %s." % t)
		elif order.get(t) and not made[t]:
			out.append("And the %s?" % t)
	return out
