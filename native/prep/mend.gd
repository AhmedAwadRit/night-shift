class_name Mend
extends Prep
## Something that has to work again. Nobody ordered it, so there is nothing to get wrong but time: it is finished when it
## runs. The bench of each is prep/<kind>_bench.gd, like everything else made by hand.


static func of(kind: String, seed_ := 0) -> Mend:
	return load("res://prep/%s.gd" % kind).new(seed_)


static func title(kind: String) -> String:
	return {"fuse": "Fuse box", "fridge": "The fridge", "drain": "The drain"}.get(kind, "")


func done() -> Dictionary:
	return {"grade": "right", "faults": [] as Array[String], "made": {"mended": true}}
