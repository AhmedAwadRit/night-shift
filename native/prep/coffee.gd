class_name CoffeePrep
extends Prep
## A coffee, or a tea since the sign came down: a cup, what goes in, how much of it, and a lid. order.drink is "tea" for
## the second; then a bag goes in, hot water on it, and it has to stand a moment before the milk.

## Seconds of the tap for a full cup.
const FULL := {"small": 1.5, "large": 2.3}
## Too little is under the first line, too much runs over.
const ENOUGH := 0.72
const BRIM := 1.0
## Seconds a bag needs, and how much of that is enough not to be told about it.
const STANDS := 2.6
const STOOD := 0.6
## What stands beside the machine. The last three are for people who ask.
const EXTRAS := {"salt": "Salt", "plantfood": "Plant food", "can": "The driver’s red can"}


func _init(order_ := {}, by_itself_ := false) -> void:
	order = order_
	by_itself = by_itself_
	_empty()


func _empty() -> void:
	made = {"cup": "", "black": 0.0, "water": 0.0, "milk": 0.0, "bag": false, "brew": 0.0, "first": false, "sugar": 0, "extra": "", "lid": false, "spilt": false}


## What somebody ordinary asks for. `plain`: the first one anybody ever makes.
static func ask(rng: RandomNumberGenerator, plain := false) -> Dictionary:
	if plain:
		return {"cup": "small", "milk": false, "sugar": 0, "extra": ""}
	return {"cup": "large" if rng.randf() < 0.45 else "small", "milk": rng.randf() < 0.5, "sugar": [0, 0, 1, 2][rng.randi() % 4], "extra": ""}


static func said(o: Dictionary) -> String:
	var s := "%s %s, %s" % ["Large" if o.get("cup") == "large" else "Small", o.get("drink", "coffee"), "milk" if o.get("milk") else "black"]
	if o.get("sugar", 0):
		s += ", %s" % ["one sugar", "two sugars", "three sugars"][mini(o.sugar, 3) - 1]
	if o.get("extra"):
		s += ", and %s" % {"salt": "salt", "plantfood": "a drop of plant food", "can": "a splash from the red can"}[o.extra]
	return s


func slip() -> Array[String]:
	if not order:
		return ["For the counter", "Any way you like"]
	var out: Array[String] = ["%s cup" % str(order.get("cup", "small")).capitalize()]
	if tea():
		out.append("Tea")
	out.append("Black" if not order.get("milk") else "Milk last" if tea() else "Milk")
	if order.get("sugar", 0):
		out.append("%d sugar%s" % [order.sugar, "" if order.sugar == 1 else "s"])
	if order.get("extra"):
		out.append(EXTRAS[order.extra])
	return out


func level() -> float:
	return made.black + made.milk + made.water


## What it is doing by itself, if anything.
func waits() -> String:
	return "" if not made.bag or made.water < 0.05 or made.lid else "Standing" if made.brew < STOOD else "Ready"


func tea() -> bool:
	return order.get("drink", "") == "tea"


func things() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var cup: bool = made.cup != ""
	if not cup:
		out.append({"id": "small", "name": "Small cup", "hold": false, "why": ""})
		out.append({"id": "large", "name": "Large cup", "hold": false, "why": ""})
	var why := "" if cup and not made.lid else "A cup first" if not cup else "The lid is on"
	out.append({"id": "black", "name": "Coffee", "hold": not by_itself, "why": why})
	if tea():
		out.append({"id": "bag", "name": "Tea bag", "hold": false, "why": why if why else "One is enough" if made.bag else ""})
		out.append({"id": "water", "name": "Hot water", "hold": not by_itself, "why": why})
	out.append({"id": "milk", "name": "Milk", "hold": not by_itself, "why": why})
	out.append({"id": "sugar", "name": "Sugar", "hold": false, "why": why})
	for e: String in EXTRAS:
		if e == order.get("extra") or made.get("knows", []).has(e):
			out.append({"id": e, "name": EXTRAS[e], "hold": false, "why": why})
	if made.lid:
		out.append({"id": "take", "name": "Take it", "hold": false, "why": ""})
	else:
		out.append({"id": "lid", "name": "Lid", "hold": false, "why": why if not cup else "" if level() > 0.05 else "Nothing in it yet"})
	if cup:
		out.append({"id": "clear", "name": "Start again", "hold": false, "why": ""})
	return out


func next() -> String:
	if made.spilt:
		return "clear"
	if not made.cup:
		return order.get("cup", "small")
	if made.lid:
		return "take"
	if tea():
		if not made.bag:
			return "bag"
		if made.water < (0.56 if order.get("milk") else ENOUGH):
			return "water"
		if made.brew < STOOD:
			return ""
	elif made.black < (0.5 if order.get("milk") else ENOUGH):
		return "black"
	if order.get("milk") and level() < ENOUGH + 0.06:
		return "milk"
	if made.sugar < order.get("sugar", 0):
		return "sugar"
	if order.get("extra") and made.extra != order.extra:
		return order.extra
	return "lid"


func how() -> String:
	var n := next()
	match n:
		"small", "large":
			return "First a cup. There are [b]two sizes[/b]: the slip says which one they want."
		"black", "water":
			var what := "The red knob is the coffee." if n == "black" else "Now hot water on it."
			if order.get("milk"):
				return what + " {hold}, and let go [b]a bit over half way[/b]. There’s milk to come."
			return what + " {hold}, and let go when it’s in the [b]green[/b]."
		"bag":
			return "They want tea. So first a [b]tea bag[/b]."
		"milk":
			return "Now the [b]milk[/b]. {hold}, and let go when it’s in the green."
		"sugar":
			return "[b]Sugar[/b]. {press} for one. The slip says how many."
		"lid":
			return "That’s all of it. Now a [b]lid[/b], off the stack beside the cups."
		"take":
			return "Done. [b]Take it[/b] to them."
		"clear":
			return "It ran over. Away with it, and a new cup. It costs nothing."
		"":
			return "Let it stand until it says [b]Ready[/b]."
	return "And what only they ask for: [b]%s[/b]." % EXTRAS[n].to_lower()


func choices() -> Array[String]:
	if not made.cup:
		return ["small", "large"]
	if next() == "lid":
		return ["lid"]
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
		"black", "milk", "water":
			held = id
			if id == "milk" and not made.water and not made.black:
				made.first = true
			happened.emit("pour", id)
		"sugar":
			made.sugar += 1
			happened.emit("drop", id)
		"bag":
			made.bag = true
			happened.emit("drop", id)
		"lid":
			release()
			made.lid = true
			happened.emit("lid", id)
		"take":
			finished = true
			happened.emit("take", id)
		"clear":
			release()
			var knows: Array = made.get("knows", [])
			_empty()
			if knows:
				made.knows = knows
			happened.emit("clear", id)
		_:
			if EXTRAS.has(id):
				made.extra = id
				happened.emit("drop", id)


func tick(dt: float) -> void:
	if made.bag and made.water > 0.05 and not made.lid:
		made.brew = minf(1.0, made.brew + dt / STANDS)
	if not held:
		return
	made[held] += dt / FULL[made.cup]
	if by_itself and level() >= (0.6 if held != "milk" and order.get("milk") else 0.88):
		release()
	elif level() >= BRIM + 0.06:
		# It has run over the edge and down the outside. A new cup and that is all.
		made.spilt = true
		made[held] -= level() - BRIM
		var was := held
		held = ""
		happened.emit("spill", was)


func faults() -> Array[String]:
	var out: Array[String] = []
	if not order:
		return out
	if made.cup != order.get("cup", made.cup):
		out.append("That’s the %s one." % made.cup)
	if level() < ENOUGH:
		out.append("Is that all of it?")
	if tea():
		if made.black > 0.05:
			made.odd = true
			out.append("This is coffee.")
		elif not made.bag:
			made.odd = true
			out.append("This is hot water.")
		elif made.brew < STOOD:
			out.append("It has hardly met the bag.")
		elif made.first and order.get("milk"):
			out.append("Milk last.")
	elif made.water > 0.05 or made.bag:
		made.odd = true
		out.append("This is tea.")
	var white: float = made.milk / maxf(0.01, level())
	if order.get("milk", false) and white < 0.08:
		out.append("I did say milk.")
	elif not order.get("milk", false) and white > 0.08:
		out.append("I said black.")
	elif white > 0.62:
		out.append("That’s milk with coffee in.")
	if made.sugar != order.get("sugar", 0):
		out.append("That’s not my sugar." if made.sugar else "No sugar in it.")
	if made.extra != order.get("extra", ""):
		made.odd = true
		out.append("There’s something in this." if made.extra else "You left something out.")
	return out
