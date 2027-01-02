class_name Prep
extends RefCounted
## Making something by hand, without a picture: what was asked for, what has been done so far, and how well the two agree.
## One of these for each kind of work: coffee.gd is the first. PrepBench shows it, PrepScreen hands it keys and clicks.
##
##   var p := CoffeePrep.new(order)      order: what they asked for, or {} to make one for the counter
##   p.press("black"); p.tick(dt); p.release()
##   p.done()                            {grade: "right" | "nearly" | "wrong", faults: [...], made: {...}}

## Something has happened that can be seen or heard: "cup", "pour", "stop", "spill", "drop", "lid", "take", "no", "clear".
signal happened(what: String, id: String)

var order := {}
## What is in the works, the same keys as the order.
var made := {}
## Machines that know their business stop by themselves.
var by_itself := false
var finished := false
## Which tap is open.
var held := ""


## Everything there is to point at now: [{id, name, hold, why}]. why: what is missing before it can be used, or "".
func things() -> Array[Dictionary]:
	return []


## What one would do next, for whoever does it the first time. "" when nothing is left.
func next() -> String:
	return ""


## What to do next and how, in a sentence, for whoever does it the first few times or stands there and does not know.
## {hold} and {press} become the key, or a finger. "" when there is nothing to say.
func how() -> String:
	return ""


## What there is to choose from now, by name, where it is easy to miss that there is a choice.
func choices() -> Array[String]:
	return []


func press(_id: String) -> void:
	pass


func release() -> void:
	if held:
		var was := held
		held = ""
		happened.emit("stop", was)


func tick(_dt: float) -> void:
	pass


## What is not as it was asked for, in the customer's words.
func faults() -> Array[String]:
	return []


func done() -> Dictionary:
	var f := faults()
	return {"grade": "right" if not f else "nearly" if f.size() == 1 and not made.get("odd", false) else "wrong", "faults": f, "made": made.duplicate()}


## Something that has to be watched, as a measure beside it: {at (a thing), v, from, to, word}, or nothing.
func gauge() -> Dictionary:
	return {}


## The order as somebody would say it, and as it stands on the slip.
static func said(_order: Dictionary) -> String:
	return ""


func slip() -> Array[String]:
	return []
