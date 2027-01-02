class_name DrainMend
extends Mend
## The drain in the floor gives back more than it takes. Lift the grate, and work the plunger: down hard while the water
## stands high. Then something comes up that has to be taken out by hand.

const PUSHES := 4
## The water goes up and down by itself. Down with the plunger counts while it is over this.
const HIGH := 0.58
const WAVE := 1.5
const FOUND: Array[String] = ["hair", "glove", "teeth", "key"]
const NAMES := {"hair": "A lot of hair", "glove": "A glove. It's warm", "teeth": "Teeth. Not a full set", "key": "A key. Room 12"}

var pushes := 0
var what := "hair"
var water := 0.0
var _t := 0.0


func _init(seed_ := 0) -> void:
	what = FOUND[absi(hash([seed_, "drain"])) % FOUND.size()]
	made = {"grate": false, "up": false, "taken": false}


func slip() -> Array[String]:
	return ["Grate off", "Push when it's high", "See what comes up"]


func things() -> Array[Dictionary]:
	if not made.grate:
		return [{"id": "grate", "name": "Lift the grate", "hold": false, "why": ""}]
	if not made.up:
		return [{"id": "plunger", "name": "Push", "hold": false, "why": ""}]
	if not made.taken:
		return [{"id": "find", "name": NAMES[what], "hold": false, "why": ""}]
	return [{"id": "grate", "name": "Grate back on", "hold": false, "why": ""}]


func next() -> String:
	if not made.grate:
		return "grate"
	if not made.up:
		return "plunger" if water > HIGH + 0.1 else ""
	return "grate" if made.taken else "find"


func gauge() -> Dictionary:
	return {"at": "plunger", "v": water, "from": HIGH, "to": 1.0, "word": ""} if made.grate and not made.up else {}


func how() -> String:
	match next():
		"grate":
			return "And the [b]grate[/b] back on." if made.taken else "Lift the [b]grate[/b] off."
		"find":
			return "Something has come up. [b]Take it out[/b]. Don’t look at it for long."
	return "Now the plunger. {press} when the water is [b]high[/b], in the green. Four times will do."


func press(id: String) -> void:
	if finished:
		return
	match id:
		"grate":
			if made.taken:
				finished = true
				happened.emit("take", id)
			elif not made.grate:
				made.grate = true
				happened.emit("open", id)
		"plunger":
			if not made.grate or made.up:
				return
			if water > HIGH:
				pushes += 1
				_t += WAVE * 0.35
				happened.emit("thump", id)
				if pushes >= PUSHES:
					made.up = true
					happened.emit("open", "find")
			else:
				# Air. It gives some of it back.
				pushes = maxi(0, pushes - 1)
				happened.emit("drip", id)
		"find":
			if made.up and not made.taken:
				made.taken = true
				happened.emit("cup", id)


func tick(dt: float) -> void:
	_t += dt
	water = clampf(0.5 + 0.5 * sin(_t * TAU / WAVE - 1.2), 0.0, 1.0)
