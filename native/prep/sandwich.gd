class_name SandwichPrep
extends Prep
## A sandwich: a slice off one of the two loaves, what goes on it one on top of the other, a second slice, the crusts off
## for whoever asks, and paper round it. Nothing here is held and nothing runs over: it is the one quiet job in the shop.

const BREAD := {"white": "White loaf", "brown": "Brown loaf"}
const FILLINGS := {"cheese": "Cheese", "pickle": "Pickle", "salad": "Salad", "crisps": "Crisps"}
## What people put together of their own accord.
const USUAL := [["cheese"], ["cheese", "pickle"], ["cheese", "salad"], ["cheese", "pickle", "salad"], ["salad", "pickle"], ["cheese", "crisps"], ["crisps"]]
## The one out of the fridge, if somebody was hoping for one of these.
const PACKET := {"bread": "white", "in": ["cheese"], "top": true, "crusts": true, "wrap": true, "packet": true}


func _init(order_ := {}, _by_itself := false) -> void:
	order = order_
	_empty()


func _empty() -> void:
	made = {"bread": "", "in": [], "top": false, "crusts": true, "wrap": false}


static func ask(rng: RandomNumberGenerator, plain := false) -> Dictionary:
	if plain:
		return {"bread": "white", "in": ["cheese"], "crusts": true}
	return {"bread": "brown" if rng.randf() < 0.4 else "white", "in": (USUAL[rng.randi() % USUAL.size()] as Array).duplicate(), "crusts": rng.randf() > 0.25}


static func said(o: Dictionary) -> String:
	var names: Array = (o.get("in", []) as Array).map(func(f: String) -> String: return f)
	var s: String = names[0] if names.size() == 1 else ", ".join(names.slice(0, -1)) + " and " + names[-1] if names else "just bread"
	return s.capitalize().substr(0, 1) + s.substr(1) + ", on " + o.get("bread", "white") + ("" if o.get("crusts", true) else ", no crusts")


func slip() -> Array[String]:
	if not order:
		return ["For the counter", "Any way you like"]
	var out: Array[String] = ["Brown bread" if order.get("bread") == "brown" else "White bread"]
	for f: String in order.get("in", []):
		out.append(FILLINGS[f])
	if not order.get("crusts", true):
		out.append("Crusts off")
	return out


func things() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var open: bool = made.bread != "" and not made.top
	if not made.bread:
		for b: String in BREAD:
			out.append({"id": b, "name": BREAD[b], "hold": false, "why": ""})
	elif open:
		out.append({"id": "top", "name": "Second slice", "hold": false, "why": "" if made["in"] else "Something in it first"})
	var shut := "It's closed" if made.top else "" if made.bread else "Bread first"
	for f: String in FILLINGS:
		out.append({"id": f, "name": FILLINGS[f], "hold": false, "why": shut if shut else "It's in there" if made["in"].has(f) else ""})
	var why := "The paper is on" if made.wrap else "" if made.top else "A second slice first"
	out.append({"id": "knife", "name": "Crusts off", "hold": false, "why": why if why else "" if made.crusts else "They're off"})
	if made.wrap:
		out.append({"id": "take", "name": "Take it", "hold": false, "why": ""})
	else:
		out.append({"id": "wrap", "name": "Paper", "hold": false, "why": why})
	if made.bread:
		out.append({"id": "clear", "name": "Start again", "hold": false, "why": ""})
	return out


func next() -> String:
	if not made.bread:
		return order.get("bread", "white")
	if made.wrap:
		return "take"
	if not made.top:
		for f: String in order.get("in", ["cheese"]):
			if not made["in"].has(f):
				return f
		return "top"
	return "knife" if made.crusts and not order.get("crusts", true) else "wrap"


func how() -> String:
	var n := next()
	match n:
		"white", "brown":
			return "First the bread. There are [b]two loaves[/b]: the slip says which one they want."
		"top":
			return "That’s all that goes in. Now the [b]second slice[/b]."
		"knife":
			return "They want the crusts off. The [b]knife[/b] does that."
		"wrap":
			return "Now [b]paper[/b] round it."
		"take":
			return "Done. [b]Take it[/b] to them."
	return "Now what goes in it: [b]%s[/b]. {press} for a layer." % FILLINGS[n].to_lower()


func choices() -> Array[String]:
	if not made.bread:
		return ["white", "brown"]
	return []


func press(id: String) -> void:
	if finished:
		return
	var there := things().filter(func(t: Dictionary) -> bool: return t.id == id)
	if not there:
		return
	if there[0].why:
		happened.emit("no", id)
		return
	match id:
		"white", "brown":
			made.bread = id
			happened.emit("cup", id)
		"top":
			made.top = true
			happened.emit("top", made.bread)
		"knife":
			made.crusts = false
			happened.emit("cut", id)
		"wrap":
			made.wrap = true
			happened.emit("lid", id)
		"take":
			finished = true
			happened.emit("take", id)
		"clear":
			_empty()
			happened.emit("clear", id)
		_:
			if FILLINGS.has(id):
				made["in"].append(id)
				happened.emit("drop", id)


func faults() -> Array[String]:
	var out: Array[String] = []
	if not order:
		return out
	if made.get("packet", false):
		# Nobody is cross about it. They had just seen the board.
		if made.bread != order.get("bread") or made["in"] != order.get("in") or not order.get("crusts", true):
			out.append("Oh. One out of the fridge.")
		return out
	if made.bread != order.get("bread"):
		out.append("I did say %s bread." % order.get("bread"))
	for f: String in FILLINGS:
		if order["in"].has(f) and not made["in"].has(f):
			out.append("Where's the %s?" % f if f != "crisps" else "Where are the crisps?")
		elif made["in"].has(f) and not order["in"].has(f):
			out.append("There's %s in this." % f if f != "crisps" else "It crunches. Why does it crunch?")
	if made.crusts != order.get("crusts", true):
		out.append("No crusts, I said." if made.crusts else "Where did the crusts go?")
	return out
