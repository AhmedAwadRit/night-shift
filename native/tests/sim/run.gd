extends SceneTree
## Every test of the rules.
##
##   python tools/native/gd.py headless res://tests/sim/run.gd               all but the longest
##   python tools/native/gd.py headless res://tests/sim/run.gd night shop    only those files
##   python tools/native/gd.py headless res://tests/sim/run.gd all           everything there is
##
## Exits with 1 if anything is wrong. The full comparison with the browser version is parity.gd.

const FILES := ["sums", "words", "shop", "night", "saves", "replays", "campaign"]


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var thorough := args.has("all")
	var began := Time.get_ticks_msec()
	var tests := 0
	var checks := 0
	var failures: Array[String] = []
	for file: String in FILES:
		if args and not thorough and not args.has(file):
			continue
		var path := "res://tests/sim/test_%s.gd" % file
		var script := load(path) as GDScript
		if not script or not script.can_instantiate():
			failures.append(file + " does not compile")
			continue
		var t: Object = script.new()
		if "thorough" in t:
			t.set("thorough", thorough)
		print("\n", file)
		for m in script.get_script_method_list():
			var name: String = m.name
			if not name.begins_with("test_"):
				continue
			var was: int = t.failures.size()
			var from := Time.get_ticks_msec()
			t.now = "%s, %s" % [file, name.trim_prefix("test_").replace("_", " ")]
			var had: int = t.checks
			t.call(name)
			tests += 1
			if t.checks == had:
				t.failures.append(t.now + ": stopped before it checked anything")
			print("  %s  %s  (%.1f s)" % ["ok   " if t.failures.size() == was else "WRONG", name.trim_prefix("test_").replace("_", " "), (Time.get_ticks_msec() - from) / 1000.0])
		checks += t.checks
		failures.append_array(t.failures)
	print("\n%d tests, %d checks, %d s" % [tests, checks, (Time.get_ticks_msec() - began) / 1000])
	for f in failures:
		# Not every place this gets printed to knows every letter.
		print("  WRONG ", RegEx.create_from_string("[^ -~\\n]").sub(f, "?", true))
	print("all right" if not failures and tests else "%d wrong" % failures.size() if tests else "no such tests")
	quit(1 if failures or not tests else 0)
