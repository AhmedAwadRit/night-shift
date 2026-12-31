class_name CoffeePrep
extends Prep
## A coffee: a cup, what goes in, how much of it, and a lid.

## Seconds of the tap for a full cup.
const FULL := {"small": 1.5, "large": 2.3}
## Too little is under the first line, too much runs over.
const ENOUGH := 0.72
const BRIM := 1.0
## What stands beside the machine. The last three are for people who ask.
const EXTRAS := {"salt": "Salt", "plantfood": "Plant food", "can": "The driver’s red can"}


func _init(order_ := {}, by_itself_ := false) -> void:
	order = order_
	by_itself = by_itself_
	_empty()


func _empty() -> void:
	made = {"cup": "", "black": 0.0, "milk": 0.0, "sugar": 0, "extra": "", "lid": false, "spilt": false}


## What somebody ordinary asks for. `plain`: the first one anybody ever makes.
static func ask(rng: RandomNumberGenerator, plain := false) -> Dictionary:
	if plain:
		return {"cup": "small", "milk": false, "sugar": 0, "extra": ""}
	return {"cup": "large" if rng.randf() < 0.45 else "small", "milk": rng.randf() < 0.5, "sugar": [0, 0, 1, 2][rng.randi() % 4], "extra": ""}


static func said(o: Dictionary) -> String:
	var s := "%s coffee, %s" % ["Large" if o.get("cup") == "large" else "Small", "milk" if o.get("milk") else "black"]
	if o.get("sugar", 0):
		s += ", %s" % ["one sugar", "two sugars", "three sugars"][mini(o.sugar, 3) - 1]
	if o.get("extra"):
		s += ", and %s" % {"salt": "salt", "plantfood": "a drop of plant food", "can": "a splash from the red can"}[o.extra]
	return s


func slip() -> Array[String]:
	if not order:
		return ["For the counter", "Any way you like"]
	var out: Array[String] = ["%s cup" % str(order.get("cup", "small")).capitalize(), "Milk" if order.get("milk") else "Black"]
	if order.get("sugar", 0):
		out.append("%d sugar%s" % [order.sugar, "" if order.sugar == 1 else "s"])
	if order.get("extra"):
		out.append(EXTRAS[order.extra])
	return out


func level() -> float:
	return made.black + made.milk


func things() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var cup: bool = made.cup != ""
	if not cup:
		out.append({"id": "small", "name": "Small cup", "hold": false, "why": ""})
		out.append({"id": "large", "name": "Large cup", "hold": false, "why": ""})
	var why := "" if cup and not made.lid else "A cup first" if not cup else "The lid is on"
	out.append({"id": "black", "name": "Coffee", "hold": not by_itself, "why": why})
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
	if made.black < (0.5 if order.get("milk") else ENOUGH):
		return "black"
	if order.get("milk") and level() < ENOUGH + 0.06:
		return "milk"
	if made.sugar < order.get("sugar", 0):
		return "sugar"
	if order.get("extra") and made.extra != order.extra:
		return order.extra
	return "lid"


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
		"black", "milk":
			held = id
			happened.emit("pour", id)
		"sugar":
			made.sugar += 1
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
	if not held:
		return
	made[held] += dt / FULL[made.cup]
	if by_itself and level() >= (0.55 if held == "black" and order.get("milk") else 0.88):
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
