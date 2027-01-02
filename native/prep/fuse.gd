class_name FuseMend
extends Mend
## The lights are out. Five fuses in a row behind a tin door, and one of them is black. Out with it, in with a new one of
## the same colour, and throw the switch. With the wrong one in it, the switch throws itself back.

const COLOURS: Array[String] = ["green", "red", "grey", "blue"]
const NAMES := {"green": "Green, 6 A", "red": "Red, 10 A", "grey": "Grey, 16 A", "blue": "Blue, 20 A"}

## The colour of each of the five, and which one has gone.
var row: Array[String] = []
var dead := 0


func _init(seed_ := 0) -> void:
	var luck := RandomNumberGenerator.new()
	luck.seed = hash([seed_, "fuse"])
	for i in 5:
		row.append(COLOURS[luck.randi() % COLOURS.size()])
	dead = luck.randi() % 5
	made = {"cover": false, "out": false, "in": "", "pops": 0}


func slip() -> Array[String]:
	return ["Find the black one", "Same colour back in", "Then the switch"]


func things() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not made.cover:
		return [{"id": "cover", "name": "Open it", "hold": false, "why": ""}]
	for i in row.size():
		if i == dead and made.out and not made.in:
			continue
		var gone: bool = i == dead and not made.out
		out.append({"id": "fuse_%d" % i, "name": "Burnt" if gone else "Take it out again" if i == dead else NAMES[row[i]], "hold": false, "why": "" if i == dead else "That one is fine"})
	for c in COLOURS:
		out.append({"id": c, "name": NAMES[c], "hold": false, "why": "There's one in it" if made.in else "" if made.out else "The burnt one first"})
	out.append({"id": "switch", "name": "Switch", "hold": false, "why": "" if made.in else "Something is missing"})
	return out


func next() -> String:
	if not made.cover:
		return "cover"
	if not made.out:
		return "fuse_%d" % dead
	if not made.in:
		return row[dead]
	return "switch" if made.in == row[dead] else "fuse_%d" % dead


func how() -> String:
	var n := next()
	match n:
		"cover":
			return "[b]Open it[/b]. One of the fuses will be black."
		"switch":
			return "Now the [b]switch[/b]."
	if not made.out:
		return "There it is, the [b]burnt[/b] one. Take it out."
	if not made.in:
		return "A new one of the [b]same colour[/b]: %s." % row[dead]
	return "That was the wrong colour. Take it out again."


func press(id: String) -> void:
	if finished:
		return
	for t in things():
		if t.id == id and t.why:
			happened.emit("no", id)
			return
	match id:
		"cover":
			made.cover = true
			happened.emit("open", id)
		"switch":
			if made.in == row[dead]:
				finished = true
				happened.emit("take", id)
			else:
				made.pops += 1
				made.in = ""
				happened.emit("pop", id)
		_:
			if id.begins_with("fuse_"):
				if made.in:
					made.in = ""
				made.out = true
				happened.emit("cup", id)
			else:
				made.in = id
				happened.emit("drop", id)
