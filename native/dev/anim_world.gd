extends "res://dev/world.gd"
# dev/world.gd by the new rules, where nobody says what they want until they are asked: for hands that
# go up, the bell and the knocking. Everything else is said there.
#
#   python tools/native/gd.py shot res://dev/anim_world.tscn --night 6 --bot none --at bell#1+0.3 ...
#
# --today: all of the new rules but the hour before opening: boxes to carry and shelves to fill out of
# them, coffee made by hand, people with a story. --put: a box is taken up after 1 s,
# put down after 3.5 and taken up again after 6, by a clerk who stands at --stand X,Z; with --bot none.
#
#   python tools/native/gd.py shot res://dev/anim_world.tscn --today --night 6 --bot good --at stocked#1 --on clerk ...


var _had := 0.0


func _init() -> void:
	opt.today = false
	opt.put = false
	opt.stand = ""


func _open(who: String) -> void:
	super(who)
	if not opt.today:
		night.rules.ask_first = true
		return
	var rules := Rules.new()
	rules.prep = false
	night = Night.new(save, save.night * 91 + opt.seed, false, rules)
	bot = Bot.new(night, {"novice": Bot.NOVICE, "expert": Bot.EXPERT}.get(opt.bot, Bot.DECENT), Rng.new(5))
	world.start_night(night)


func _frame(dt: float) -> void:
	super(dt)
	if not opt.put:
		return
	_had += dt
	var c := night.clerk
	if opt.stand:
		c.x = float(opt.stand.get_slice(",", 0))
		c.z = float(opt.stand.get_slice(",", 1))
		c.heading = PI * 0.3
	for w: Array in [[1.0, func() -> void: night._take_up("socks", 5)], [3.5, night.set_down], [6.0, func() -> void: night._lift(night.boxes[-1])]]:
		if _had >= w[0] and _had - dt < w[0]:
			w[1].call()
