extends "res://tests/sim/kit.gd"
## The arithmetic underneath: random numbers and curves have to match the browser to the last bit,
## or two nights drift apart. The right answers come from tools/native/parity/trace.ts.

const Replay := preload("res://tests/sim/replay.gd")

## All million of each, rather than the first fifty thousand.
var thorough := false
var _want: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tests/sim/traces/sums.json"))


static func _bits(v: float) -> String:
	var b := PackedFloat64Array([v]).to_byte_array()
	b.reverse()
	return b.hex_encode().to_upper()


func test_reads_every_constant_as_it_was_published() -> void:
	var have: Dictionary = (load("res://sim/js_math.gd") as GDScript).get_script_constant_map()
	for k: String in _want.bits:
		same(_bits(have[k]), _want.bits[k], k)


func test_random_numbers_and_curves_match_the_browser_to_the_last_bit() -> void:
	var ways: Dictionary[String, Callable] = {
		"rng": func(r: Rng) -> float: return r.next(), "rng_below_zero": func(r: Rng) -> float: return r.next(), "rng_int": func(r: Rng) -> float: return r.int(100000),
		"sin": func(r: Rng) -> float: return JsMath.sin(r.range(-7, 7)), "sin_far": func(r: Rng) -> float: return JsMath.sin(r.range(-9000, 9000)),
		"cos": func(r: Rng) -> float: return JsMath.cos(r.range(-7, 7)), "cos_far": func(r: Rng) -> float: return JsMath.cos(r.range(-9000, 9000)),
		"exp": func(r: Rng) -> float: return JsMath.exp(r.range(-4, 1)), "atan2": func(r: Rng) -> float: return JsMath.atan2(r.range(-9, 9), r.range(-9, 9)),
		"hypot": func(r: Rng) -> float: return JsMath.hypot(r.range(-9, 9), r.range(-9, 9)), "round": func(r: Rng) -> float: return JsMath.round(r.range(-9, 9) * 8.0) / 8.0,
	}
	var want: Dictionary = _want.million if thorough else _want.first
	same(ways.size(), want.size(), "how many there are")
	for k in ways:
		var r := Rng.new({"rng_below_zero": -123456789, "rng_int": 3}.get(k, 1))
		var a := PackedFloat64Array()
		a.resize(1000000 if thorough else 50000)
		var f := ways[k]
		for i in a.size():
			a[i] = f.call(r)
		var h := HashingContext.new()
		h.start(HashingContext.HASH_MD5)
		h.update(a.to_byte_array())
		same(h.finish().hex_encode(), want[k], "%d of %s" % [a.size(), k])


func test_awkward_numbers_match_too() -> void:
	var got: Array[String] = []
	var put := func(v: float) -> void: got.append(Replay.hex(v))
	# Written out, -0.0 loses its sign.
	var nought := 0.0
	for q in range(-70, 71):
		for by in range(-3, 4):
			var x := _next(q * PI / 2.0, by if q else 0)
			put.call(JsMath.sin(x))
			put.call(JsMath.cos(x))
	for y: float in [0.0, -nought, 1.0, -1.0, 1e-19, -1e-19, 1e-300, 3.0]:
		for x: float in [0.0, -nought, 1.0, -1.0, 1e-19, -1e-19, 1e-300, -3.0]:
			put.call(JsMath.atan2(y, x))
			put.call(JsMath.hypot(y, x))
	for x: float in [0.0, -nought, 1.0, -1.0, 1e-10, -1e-10, 0.5, -0.5, 1.0397, -1.0398, 0.34657, -0.34658]:
		put.call(JsMath.exp(x))
	for x: float in [0.5, -0.5, 1.5, -1.5, 2.5, -2.5, _next(0.5, -1), -0.2]:
		put.call(JsMath.round(x))
	if same(got.size(), _want.edges.size(), "how many"):
		for i in got.size():
			same(got[i], _want.edges[i], "number %d" % i)


## The number so many steps further on, there being nothing in between.
static func _next(x: float, by: int) -> float:
	var b := PackedFloat64Array([x]).to_byte_array()
	b.encode_s64(0, b.decode_s64(0) + by)
	return b.decode_double(0)
