extends SceneTree
## Every test of the interface: keys and pads reach everything, Back always answers, nothing sticks out or is cut off,
## speech covers nobody, the receipt adds up, a whole day goes by without a mouse.
##
##   python tools/native/gd.py headless res://tests/ui/run.gd               all of it
##   python tools/native/gd.py headless res://tests/ui/run.gd day keys      only those files
##   python tools/native/gd.py headless res://tests/ui/run.gd screens:back  only tests with that in their name
##   python tools/native/gd.py headless res://tests/ui/run.gd every         all of it, at every size of window and lettering:
##                                                                          ten minutes and more, so give it NS_LIMIT
##
## Exits with 1 if anything is wrong. Pictures are made by dev/ui_gallery; the words are checked by words.py.

const FILES := ["keys", "root", "screens", "receipt", "day", "speech", "things", "till", "cards", "night", "supplier"]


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
	Engine.max_fps = 240
	Ui.motion = false
	var only: Dictionary[String, String] = {}
	var every := false
	for a in OS.get_cmdline_user_args():
		if a == "every":
			every = true
		else:
			only[a.get_slice(":", 0)] = a.get_slice(":", 1) if a.contains(":") else ""
	var began := Time.get_ticks_msec()
	var tests := 0
	var checks := 0
	var failures: Array[String] = []
	await process_frame
	for file: String in FILES:
		if only and not only.has(file):
			continue
		var script := load("res://tests/ui/test_%s.gd" % file) as GDScript
		if not script or not script.can_instantiate():
			failures.append(file + " does not compile")
			continue
		var t: Object = script.new()
		t.tree = self
		t.every = every
		print("\n", file)
		for m in script.get_script_method_list():
			var name: String = m.name
			if not name.begins_with("test_") or (only.get(file, "") and not name.contains(only[file])):
				continue
			t.now = name.trim_prefix("test_").replace("_", " ")
			var before: int = t.failures.size()
			var at := Time.get_ticks_msec()
			ears.heard.clear()
			await t.call(name)
			t.sweep()
			for e in ears.heard:
				t.failures.append("%s: %s" % [t.now, e])
			tests += 1
			print("  %s  %s  %.1f s" % ["ok   " if t.failures.size() == before else "WRONG", t.now, (Time.get_ticks_msec() - at) / 1000.0])
			for f in t.failures.slice(before):
				print("         - ", f.trim_prefix(t.now + ": "))
			await process_frame
		checks += t.checks
		failures.append_array(t.failures)
	print("\n%d tests, %d checks, %d wrong, %.0f s" % [tests, checks, failures.size(), (Time.get_ticks_msec() - began) / 1000.0])
	quit(1 if failures else 0)
