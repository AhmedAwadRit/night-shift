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
				var long: float = kit.sound.seconds(n)
				var endless: bool = long > 6.5
				kit.clear()
				var id: int = kit.sound.loop(n, null, {"from": 1.0}) if endless and kit.sound.loop(n) else kit.sound.play(n)
				await kit.wait(2.5 if endless else long + 0.35)
				kit.sound.stop(n, 0.05)
				await kit.wait(0.12)
				marks.append([n, all.size() / 44100.0, id])
				all.append_array(kit.heard())
		"voice":
			kit.sound.voice(a[2], a[3], null, a[4] if a.size() > 4 else "plain", 0.0, int(a[5]) if a.size() > 5 else 1)
			await kit.wait(3.0)
		"scene":
			kit.sound.scene(a[2], int(a[3]) if a.size() > 3 else 1)
			var left := float(a[4]) if a.size() > 4 else 20.0
			while left > 0.0:
				await kit.wait(minf(5.0, left))
				left -= 5.0
				all.append_array(kit.heard())
		"night":
			var r := Replay.new(a[2], float(a[4]) if a.size() > 4 else 0.0)
			var until := (float(a[4]) if a.size() > 4 else 0.0) + (float(a[3]) if a.size() > 3 else 60.0)
			kit.sound.scene("night", r.number)
			var began := Time.get_ticks_usec()
			var kept := 0.0
			while r.now < until:
				await process_frame
				r.go((Time.get_ticks_usec() - began) / 1e6, kit.sound)
				if r.now - kept > 5.0:
					kept = r.now
					all.append_array(kit.heard())
	all.append_array(kit.heard())
	Kit.save(a[0], all)
	var side := {"master": AudioServer.get_bus_volume_linear(0), "marks": marks}
	FileAccess.open(a[0].get_basename() + ".json", FileAccess.WRITE).store_string(JSON.stringify(side))
	var l := Kit.level(all)
	print("%.1f s, peak %.1f dB, average %.1f dB, lost %d" % [all.size() / 44100.0, l.x, l.y, kit.missed()])
	quit()
