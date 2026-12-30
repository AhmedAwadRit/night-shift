extends SceneTree
## How long the rules take. Works the same busy night several times over and keeps the quickest
## time for each step, so that whatever else the computer is doing does not count.
##
##   python tools/native/gd.py headless res://tests/sim/speed.gd [how many times, or 5]

const STEP := 1.0 / 60.0


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	print(measure(int(args[0]) if args else 5))
	quit()


## A big shop on a full night, by somebody who mops a lot.
static func measure(times: int) -> String:
	var best := PackedInt32Array()
	var start := 1 << 30
	for k in times:
		var s := Shop.new_save(5)
		s.night = 14
		s.money = 5000.0
		for id: String in ["room", "room", "backbar", "backbar", "mop", "basket"]:
			Daytime.buy_upgrade(s, id)
		for kind: String in ["heater", "stand", "stand", "bench", "gumball", "rack", "fridge"]:
			Daytime.buy_fixture(s, kind)
		Bot.day_shift(s)
		var u := Time.get_ticks_usec()
		var n := Night.new(s, 77)
		start = mini(start, Time.get_ticks_usec() - u)
		var bot := Bot.new(n, Bot.DECENT, Rng.new(4))
		var i := 0
		while n.phase != "over":
			var inp := bot.step(STEP)
			u = Time.get_ticks_usec()
			n.update(STEP, inp)
			u = Time.get_ticks_usec() - u
			n.events.clear()
			if k == 0:
				best.append(u)
			else:
				best[i] = mini(best[i], u)
			i += 1
	var sum := 0
	for v in best:
		sum += v
	best.sort()
	return "%d steps, best of %d: %.3f ms on average, %.2f ms for 99 in 100, %.2f ms for 999 in 1000, %.2f ms the worst. Starting the night takes %.0f ms." % [
		best.size(), times, sum / 1000.0 / best.size(), best[best.size() * 99 / 100] / 1000.0, best[best.size() * 999 / 1000] / 1000.0, best[-1] / 1000.0, start / 1000.0]
