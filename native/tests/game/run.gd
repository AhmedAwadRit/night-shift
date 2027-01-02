extends SceneTree
## Every test of the running game: keys, mouse, pad and touch, settings, Odete's post, the coach, and whole nights,
## days and endings through the real program without a picture.
##
##   python tools/native/gd.py headless res://tests/game/run.gd               all of it
##   python tools/native/gd.py headless res://tests/game/run.gd post day      only those files
##   python tools/native/gd.py headless res://tests/game/run.gd flow:first    only tests with that in their name
##
## Exits with 1 if anything is wrong. For many nights in a row there is program.gd.

const FILES := ["post", "coach", "lessons", "prep", "handmade", "stock", "settings", "input", "day", "window", "way_in", "start", "flow", "anything"]


## A mistake in a script stops the test it is in without a word, so listen for the engine's.
class Ears:
	extends Logger
	var heard: Array[String] = []

	func _log_error(_function: String, file: String, line: int, code: String, why: String, _notify: bool, kind: int, _traces: Array[ScriptBacktrace]) -> void:
		if kind != ERROR_TYPE_WARNING:
			heard.append("%s (%s, line %d)" % [why if why else code, file, line])


func _initialize() -> void:
	_run()


func _run() -> void:
	var ears := Ears.new()
	OS.add_logger(ears)
	Engine.max_fps = 120
	var only: Dictionary[String, String] = {}
	for a in OS.get_cmdline_user_args():
		only[a.get_slice(":", 0)] = a.get_slice(":", 1) if a.contains(":") else ""
	var began := Time.get_ticks_msec()
	var tests := 0
	var checks := 0
	var failures: Array[String] = []
	await process_frame
	for file: String in FILES:
		if only and not only.has(file):
			continue
		var script := load("res://tests/game/test_%s.gd" % file) as GDScript
		if not script or not script.can_instantiate():
			failures.append(file + " does not compile")
			print(failures[-1])
			continue
		var t: Object = script.new()
		t.tree = self
		print("\n", file)
		var part: String = only.get(file, "")
		for m in script.get_script_method_list():
			var name: String = m.name
			# Nothing is not contained in anything, as Godot has it.
			if not name.begins_with("test_") or part and not name.contains(part):
				continue
			t.now = name.trim_prefix("test_").replace("_", " ")
			var before: int = t.failures.size()
			var at := Time.get_ticks_msec()
			ears.heard.clear()
			t.expected = ""
			await t.call(name)
			await t.sweep()
			for e in ears.heard:
				if t.expected and e.contains(t.expected):
					continue
				t.failures.append("%s: %s" % [t.now, e])
			tests += 1
			print("  %s  %s  %.1f s" % ["ok   " if t.failures.size() == before else "WRONG", t.now, (Time.get_ticks_msec() - at) / 1000.0])
			for f in t.failures.slice(before):
				print("         - ", f.trim_prefix(t.now + ": "))
			await process_frame
		checks += t.checks
		failures.append_array(t.failures)
	print("\n%d tests, %d checks, %d wrong, %.0f s" % [tests, checks, failures.size(), (Time.get_ticks_msec() - began) / 1000.0])
	var place: String = load("res://tests/game/kit.gd").clean()
	if place.begins_with("user://"):
		DirAccess.remove_absolute(place)
	quit(1 if failures else 0)
