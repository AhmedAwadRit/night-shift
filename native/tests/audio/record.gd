extends SceneTree
## Plays something nobody hears and keeps what came out as a sound file, for measuring. Beside
## it goes a .json: when each thing began, and how far the master slider would still take it down
## (what is kept is taken in front of that slider).
##
##   python tools/native/gd.py headless res://tests/audio/record.gd <out.wav> <what> [more]
##
##   sounds till_open chime …     each named sound by itself; "all" is every one of them
##   voice moth "Is it wool?" upset 7      one line of talk
##   scene night 3 [seconds]      a scene with nobody in it
##   night <log.json> [seconds] [from]     a night the browser version recorded, see replay.gd
##   work <night> [seconds] [from]         a night by the real rules, worked by their stand-in player

const Kit := preload("res://tests/audio/kit.gd")
const Replay := preload("res://tests/audio/replay.gd")


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var kit := Kit.new(self)
	await kit.wait(0.4)
	kit.clear()
	var all := PackedVector2Array()
	var marks: Array = []
	match a[1]:
		"sounds":
			var list: Array = kit.sound.names() if "all" in a else Array(a.slice(2))
			for n: String in list:
				var endless: bool = kit.sound.endless(n)
				kit.clear()
				var id: int = kit.sound.loop(n, null, {"from": 0.5}) if endless else kit.sound.play(n)
				await kit.wait(2.5 if endless else kit.sound.seconds(n) + 0.35)
				kit.sound.stop(n, 0.05)
				await kit.wait(0.12)
				marks.append([n, all.size() / 44100.0, id])
				all.append_array(kit.heard())
		"voice":
			kit.sound.voice(a[2], a[3], null, a[4] if a.size() > 4 else "plain", 0.0, int(a[5]) if a.size() > 5 else 1)
			await kit.wait(3.0)
		"scene":
			kit.sound.scene(a[2], int(a[3]) if a.size() > 3 else 1)
			var secs := float(a[4]) if a.size() > 4 else 20.0
			kit.clear()
			while kit.clock() < secs:
				await kit.wait(1.0)
				all.append_array(kit.heard())
		"night":
			var r := Replay.new(a[2], float(a[4]) if a.size() > 4 else 0.0)
			var until := (float(a[4]) if a.size() > 4 else 0.0) + (float(a[3]) if a.size() > 3 else 60.0)
			kit.sound.scene("night", r.number)
			kit.clear()
			var kept := 0.0
			while r.now < until:
				await process_frame
				r.go(kit.clock(), kit.sound)
				if r.now - kept > 5.0:
					kept = r.now
					all.append_array(kit.heard())
		"work":
			var n := _a_night(int(a[2]))
			var bot := Bot.new(n, Bot.DECENT, Rng.new(7))
			var skip := float(a[4]) if a.size() > 4 else 0.0
			while n.t < skip:
				n.update(1.0 / 30.0, bot.step(1.0 / 30.0))
				n.events.clear()
			var until := skip + (float(a[3]) if a.size() > 3 else 60.0)
			var players: Node = kit.sound.get_node("Players")
			players.logging = true
			kit.sound.scene("night", n.save.night, false)
			kit.clear()
			var last := 0.0
			var kept := skip
			var owed := 0.0
			while n.t < until and n.phase != "over":
				await process_frame
				var t: float = kit.clock()
				owed += maxf(t - last, 0.0)
				last = maxf(t, last)
				while owed > 1.0 / 60.0:
					owed -= 1.0 / 60.0
					n.update(1.0 / 60.0, bot.step(1.0 / 60.0))
				for e: Dictionary in n.events:
					marks.append([e.e, n.t - skip])
					kit.sound.event(e)
				n.events.clear()
				kit.sound.follow(n, {"hung": {"clock": "flip", "window": "neon_open"}})
				if n.t - kept > 5.0:
					kept = n.t
					all.append_array(kit.heard())
			var tally := {}
			for l: Array in players.log_to:
				tally[l[1]] = tally.get(l[1], 0) + 1
				marks.append([l[1], l[0], l[2], l[3], l[4]])
			print(tally)
	all.append_array(kit.heard())
	Kit.save(a[0], all)
	var side := {"master": AudioServer.get_bus_volume_linear(0), "marks": marks}
	FileAccess.open(a[0].get_basename() + ".json", FileAccess.WRITE).store_string(JSON.stringify(side))
	var l := Kit.level(all)
	print("%.1f s, peak %.1f dB, average %.1f dB, lost %d" % [all.size() / 44100.0, l.x, l.y, kit.missed()])
	quit()


## The shop as it would be by that night, and the night itself.
static func _a_night(number: int) -> Night:
	var s := Shop.new_save(3)
	for k in number:
		if k:
			Daytime.top_up(s)
			Bot.day_shift(s)
		var n := Night.new(s, 300 + k, false, Rules.new())
		if k == number - 1:
			return n
		var bot := Bot.new(n, Bot.EXPERT, Rng.new(3 + k * 7))
		while n.phase != "over":
			n.update(1.0 / 30.0, bot.step(1.0 / 30.0))
			n.events.clear()
		n.finish()
	return null
