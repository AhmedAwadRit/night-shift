extends "res://dev/world.gd"
# dev/world.gd by the new rules, where nobody says what they want until they are asked: for hands that
# go up, the bell and the knocking. Everything else is said there.
#
#   python tools/native/gd.py shot res://dev/anim_world.tscn --night 6 --bot none --at bell#1+0.3 ...


func _open(who: String) -> void:
	super(who)
	night.rules.ask_first = true
