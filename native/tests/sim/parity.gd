extends SceneTree
## Does the native game play exactly like the browser version? Plays every recorded night again
## and compares every number at every step.
##
##   python tools/native/gd.py headless res://tests/sim/parity.gd                  all of them
##   python tools/native/gd.py headless res://tests/sim/parity.gd keys- idle       runs that start so
##   python tools/native/gd.py headless res://tests/sim/parity.gd --detail <run> <which night> <file>
##
## The last compares one night with a file from "trace.ts --detail", and names the first number
## that is not the same. The traces are made by tools/native/parity/trace.ts.

const Replay := preload("res://tests/sim/replay.gd")


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	if args and args[0] == "--detail":
		quit(_detail(args[1], int(args[2]), args[3]))
		return
	var began := Time.get_ticks_msec()
	var all := Replay.new()
	for run in Replay.runs():
		if args and not Array(args).any(func(a: String) -> bool: return run.begins_with(a)):
			continue
		var r := Replay.new()
		r.play(run)
		print("%-20s %3d nights %7d steps %5d events %4d daytime actions  %.3f ms a step, worst %.1f  %s" % [
			run, r.nights, r.steps, r.events, r.deeds, r.spent / 1000.0 / maxi(1, r.steps), r.worst / 1000.0, "the same" if not r.wrong else "%d DIFFERENT" % r.wrong.size(),
		])
		for w in r.wrong.slice(0, 6):
			print("   ", w)
		all.nights += r.nights
		all.steps += r.steps
		all.events += r.events
		all.checks += r.checks
		all.deeds += r.deeds
		all.nights_wrong += r.nights_wrong
		all.spent += r.spent
		all.worst = maxi(all.worst, r.worst)
		all.wrong.append_array(r.wrong)
	print("\n%d nights, %d steps, %d events, %d checks of everything, %d daytime actions, in %d s" % [all.nights, all.steps, all.events, all.checks, all.deeds, (Time.get_ticks_msec() - began) / 1000])
	print("%.3f ms a step on average, %.1f ms the worst" % [all.spent / 1000.0 / maxi(1, all.steps), all.worst / 1000.0])
	print("identical" if not all.wrong else "%d differences, in %d nights" % [all.wrong.size(), all.nights_wrong])
	quit(1 if all.wrong or not all.nights else 0)


func _detail(run: String, night: int, file: String) -> int:
	var r := Replay.new()
	r.detail_night = night
	for l in FileAccess.get_file_as_string(file).split("\n", false):
		r.detail[int(l.get_slice("\t", 0))] = l
	r.play(run)
	for w in r.wrong.slice(0, 6):
		print(w)
	print("nothing different" if not r.wrong else "")
	return 1 if r.wrong else 0
