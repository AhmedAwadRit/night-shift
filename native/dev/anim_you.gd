extends "res://dev/play_try.gd"
# The clerk in front of the floor in something new, seven moments of it: in the running game, on the day's page "You".
#
#   python tools/native/gd.py shot res://dev/anim_you.tscn --what dress --out you.png


func _dress() -> void:
	await kit.start(["--day", "6", "--seed", "4", "--skill", "expert"], size)
	await kit.in_mode("day")
	kit.app.save.money = 400.0
	for i in 4:
		if kit.app.ui.is_open("note"):
			kit.app.ui.screen("note").act("done")
			await kit.frames(3)
	(kit.app.ui.screen("day") as UiDay)._go_tab("you")
	await _snap(1.2)
	kit.app.mode.heard("day", "wear", {"part": "shoes", "id": "boots"})
	for i in 6:
		await _snap(0.42)
