class_name FridgeMend
extends Mend
## The fridge has stopped humming. Pull the plug, scrape the ice off the coil behind the grille, three lumps of it, plug
## it in again and give it a thump. It usually takes more than one.

const SCRAPE := 1.0

## How much is left of each lump, 1 to 0.
var ice: Array[float] = [1.0, 1.0, 1.0]
var thumps := 0
var _needs := 2


func _init(seed_ := 0) -> void:
	_needs = 2 + absi(hash([seed_, "thump"])) % 2
	made = {"plug": true, "again": false}


func slip() -> Array[String]:
	return ["Pull the plug", "Ice off the coil", "Plug in, and a thump"]


func _clean() -> bool:
	return ice.all(func(v: float) -> bool: return v <= 0.0)


func things() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	out.append({"id": "plug", "name": "Plug" if made.plug else "Plug it in", "hold": false, "why": "" if made.plug and not made.again or not made.plug and _clean() else "The ice first" if not made.plug else "Leave it in"})
	for i in ice.size():
		if ice[i] > 0.0:
			out.append({"id": "ice_%d" % i, "name": "Ice", "hold": true, "why": "It's still plugged in" if made.plug else ""})
	out.append({"id": "thump", "name": "Thump", "hold": false, "why": "" if made.again else "Plug it in first" if _clean() else "That won't help yet"})
	return out


func next() -> String:
	if made.again:
		return "thump"
	if made.plug:
		return "plug"
	for i in ice.size():
		if ice[i] > 0.0:
			return "ice_%d" % i
	return "plug"


func how() -> String:
	var n := next()
	match n:
		"thump":
			return "And now a [b]thump[/b]. More than one, if it needs it."
		"plug":
			return "[b]Pull the plug[/b] first." if made.plug else "Clean. [b]Plug it in[/b] again."
	return "Scrape the [b]ice[/b] off. {hold} on each lump until it’s gone."


func press(id: String) -> void:
	if finished:
		return
	for t in things():
		if t.id == id and t.why:
			happened.emit("no", id)
			return
	match id:
		"plug":
			if made.plug:
				made.plug = false
				happened.emit("cup", id)
			else:
				made.plug = true
				made.again = true
				happened.emit("lid", id)
		"thump":
			thumps += 1
			happened.emit("thump", id)
			if thumps >= _needs:
				finished = true
				happened.emit("take", id)
		_:
			if id.begins_with("ice_"):
				held = id
				happened.emit("pour", id)


func tick(dt: float) -> void:
	if not held:
		return
	var i := held.trim_prefix("ice_").to_int()
	ice[i] = maxf(0.0, ice[i] - dt / SCRAPE)
	if ice[i] <= 0.0:
		held = ""
		happened.emit("drop", "ice_%d" % i)
