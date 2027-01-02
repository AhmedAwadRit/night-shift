extends Node
# Something made by hand, heard from close by: follows a Prep and nothing else.
#
# A cup is not one sound but what is in it. The stream climbs as the air above it gets shorter,
# sugar clicks in an empty cup and is swallowed by a full one, and the last drops know how far
# they fall. Each thing that can go in has its own sound; the rules only say what happened.

const Answers := preload("res://audio/answers.gd")
const Players := preload("res://audio/players.gd")
const Shelf := preload("res://audio/shelf.gd")
const SAUCES := ["mustard", "ketchup"]
## How high the stream is over an empty cup and at the brim.
const LOW := 0.74
const HIGH := 1.5
## Louder and higher than coffee, by what comes out.
const STREAM := {"black": [1.0, 1.0], "water": [0.9, 0.95], "milk": [0.62, 1.14], "mustard": [1.0, 0.94], "ketchup": [1.0, 1.05]}
const DROPS := {"sugar": "prep_drop", "bag": "prep_bag", "salt": "prep_pinch", "onions": "prep_onions", "can": "prep_glug", "plantfood": "prep_glug",
	"cheese": "prep_sausage", "pickle": "prep_onions", "salad": "prep_bag", "crisps": "prep_crisps"}

## The machines of the third brief, and what is mended: what each of them sounds like. "what:id" counts before "what";
## a sound may have its own gain, pitch and delay, and several may follow one another.
const OWN := {
	"meal": {
		"cup": [["pick_box"]], "drop": [["bench_fork"]], "shut": [["bench_door", {"delay": 0.04}], ["bench_shut", {"delay": 0.5}]],
		"beep": [["bench_beep"]], "hum": [["bench_beep"]], "stop": [["bench_door"]], "spill": [["bench_burst"]],
		"ring": [["bench_ding"], ["bench_door", {"gain": 0.6, "delay": 1.0}]], "take": [["bench_door"], ["prep_take", {"delay": 0.3}]], "clear": [["prep_bin"]],
	},
	"noodles": {
		"drop:nest": [["bench_nest"]], "cup": [["bench_basket"]], "stop": [["prep_stop", {"pitch": 0.9}]], "drip": [["splash", {"gain": 0.5}]],
		"drop:egg": [["prep_drop", {"pitch": 0.74}]], "drop:greens": [["prep_onions"]], "drop:chilli": [["prep_pinch", {"pitch": 0.8}]],
		"lid": [["prep_lid", {"pitch": 0.82}]], "take": [["prep_take"]], "clear": [["prep_clear"]],
	},
	"slush": {
		"cup": [["prep_cup", {"pitch": 1.2}]], "stop": [["prep_let_go", {"pitch": 0.8}]], "spill": [["prep_spill"]], "lid": [["prep_lid", {"pitch": 1.15}]],
		"drop": [["pick_paper", {"gain": 0.6, "pitch": 1.3}]], "take": [["prep_take"]], "clear": [["prep_clear"]],
	},
	"waffle": {
		"stop": [["prep_let_go", {"gain": 0.7, "pitch": 0.7}]], "drip": [["bench_open", {"gain": 0.7, "pitch": 1.3}]], "lid:shut": [["bench_iron", {"delay": 0.1}]],
		"lid:wrap": [["prep_wrap"]], "turn": [["bench_turn"]], "open": [["bench_open"]], "drop:syrup": [["prep_glug", {"gain": 0.8}]],
		"drop:cream": [["bench_air", {"pitch": 1.7, "gain": 0.7}]], "drop:berries": [["prep_onions", {"pitch": 0.75}]], "take": [["pick_paper"]], "clear": [["prep_bin"]],
	},
	"fuse": {"open": [["bench_tin"]], "cup": [["bench_fuse_out"]], "drop": [["bench_fuse_in"]], "take": [["bench_switch"]], "pop": [["bench_switch"], ["bench_pop", {"delay": 0.06}]]},
	"fridge": {"cup": [["bench_plug"]], "lid": [["bench_plug", {"delay": 0.2}]], "drop": [["bench_chunk"]], "thump": [["bench_thump"]], "take": [["fridge_start", {"delay": 0.15}]]},
	"drain": {
		"open:grate": [["bench_grate"]], "open:find": [["bench_find"]], "thump": [["bench_plunge"]], "drip": [["bench_air"]], "cup": [["bench_open", {"pitch": 0.8}], ["drain_away", {"delay": 0.3}]],
		"take": [["bench_grate"]],
	},
}
## What runs as long as a hand is on it: sound, gain, pitch when it is empty and when it is full.
const RUNS := {"noodles": ["prep_pour", 0.9, 0.7, 1.15], "slush": ["bench_slush", 1.0, 0.85, 1.2], "waffle": ["bench_batter", 1.0, 0.9, 1.1], "fridge": ["bench_scrape", 1.0, 0.95, 1.1]}

var _answers: Answers
var _players: Players
var _shelf: Shelf
var _prep: WeakRef
var _at: Variant = null
var _stream := 0
var _of := ""
var _kind := ""


func _init(answers: Answers, players: Players, shelf: Shelf) -> void:
	name = "Hands"
	_answers = answers
	_players = players
	_shelf = shelf


## Listen to this one from now on. `prep` is a Prep: it says what happens through `happened`.
func follow(prep: RefCounted, at: Variant) -> void:
	change()
	_prep = weakref(prep)
	_kind = (prep.get_script() as Script).resource_path.get_file().get_basename()
	if _kind == "warm":
		# The same oven.
		_kind = "meal"
	_at = at
	prep.connect("happened", _on.bind(_prep))


func change() -> void:
	_shut(0.05)
	_prep = null


## How full it is, 0 to 1, or how much sauce is on it.
static func level(p: RefCounted) -> float:
	if p.has_method("level"):
		return clampf(p.call("level"), 0.0, 1.0)
	var held: String = p.get("held")
	return clampf(p.get("made").get(held, 0.0), 0.0, 1.0) if held else 0.0


func _high(p: RefCounted) -> float:
	return lerpf(LOW, HIGH, pow(level(p), 1.3))


func _shut(secs := 0.05) -> void:
	if _stream:
		_players.stop(_stream, secs)
	_stream = 0


func _play(name_: String, o := {}) -> void:
	_answers.play(name_, _at, o)


func _on(what: String, id: String, whose: WeakRef) -> void:
	var p: RefCounted = whose.get_ref()
	if whose != _prep or p == null:
		return
	var made: Dictionary = p.get("made")
	if OWN.has(_kind):
		_own(what, id, p)
		return
	match what:
		"cup":
			if id == "bun" or made.has("bread"):
				_play("prep_bun")
			else:
				_play("prep_cup", {"pitch": 0.88 if id == "large" else 1.06})
		"pour":
			_shut()
			_of = id
			if id == "black" or id == "water":
				# The machine has to push; a carton has not.
				_play("coffee_start", {"gain": 0.45})
			var k := _shelf.find("prep_squeeze" if id in SAUCES else "prep_pour")
			_stream = _players.start(k, _shelf.pick(k), _at, {"fade": 0.06, "gain": STREAM[id][0], "pitch": _bend(p)})
		"stop":
			_shut()
			if id in SAUCES:
				_play("prep_let_go")
			else:
				_play("prep_stop", {"pitch": _high(p), "gain": STREAM[id][0]})
		"spill":
			_shut(0.12)
			_play("prep_spill")
		"drop":
			var n: String = DROPS.get(id, "prep_drop")
			if n == "prep_drop" and level(p) < 0.05:
				n = "prep_drop_dry"
			_play(n, {"pitch": 1.25 if id == "plantfood" else lerpf(0.9, 1.15, level(p))})
		"sausage":
			_play("prep_sausage")
		"top":
			_play("prep_bun", {"pitch": 0.92})
		"cut":
			_play("prep_cut")
		"lid":
			if id == "wrap":
				_play("prep_wrap")
			else:
				_play("prep_lid", {"pitch": 0.9 if made.get("cup") == "large" else 1.05})
		"take":
			_play("pick_paper" if made.has("bun") or made.has("bread") else "prep_take")
		"clear":
			_shut()
			# It has been emptied by now: what was in it has to be remembered.
			_play("prep_bin" if made.has("bun") or made.has("bread") or _full < 0.05 else "prep_clear")
	_full = level(p) if made.has("cup") else 0.0


var _full := 0.0


func _own(what: String, id: String, p: RefCounted) -> void:
	if what in ["stop", "spill", "clear", "ring", "drop"]:
		_shut(0.04)
	for s: Array in OWN[_kind].get(what + ":" + id, OWN[_kind].get(what, [])):
		_play(s[0], (s[1] as Dictionary).duplicate() if s.size() > 1 else {})
	var k := ""
	if what == "hum":
		k = "bench_hum"
	elif what == "pour" and RUNS.has(_kind):
		_shut()
		k = RUNS[_kind][0]
	if k:
		_of = id
		var kind := _shelf.find(k)
		_stream = _players.start(kind, _shelf.pick(kind), _at, {"fade": 0.06, "gain": RUNS[_kind][1] if RUNS.has(_kind) else 1.0, "pitch": _bend(p)})


## How far it has come, 0 to 1, for whatever runs into it.
func _so_far(p: RefCounted) -> float:
	var made: Dictionary = p.get("made")
	match _kind:
		"noodles":
			return clampf(made.clear + made.red, 0.0, 1.0)
		"slush":
			return clampf(made.blue + made.red, 0.0, 1.0)
		"waffle":
			return clampf(made.batter, 0.0, 1.0)
		"fridge":
			return 1.0 - clampf(p.get("ice")[_of.trim_prefix("ice_").to_int()], 0.0, 1.0)
	return 0.0


func _bend(p: RefCounted) -> float:
	if RUNS.has(_kind):
		return lerpf(RUNS[_kind][2], RUNS[_kind][3], _so_far(p))
	if OWN.has(_kind):
		return 1.0
	if _of in SAUCES:
		return STREAM[_of][1] * (1.0 + 0.1 * level(p))
	return STREAM[_of][1] * _high(p)


func tick() -> void:
	var p: RefCounted = _prep.get_ref() if _prep else null
	if p == null:
		if _stream:
			_shut(0.1)
		return
	if p.has_method("level"):
		_full = level(p)
	if _stream:
		if not p.get("made").on if _kind == "meal" else p.get("held") == "":
			_shut()
		else:
			_players.turn(_stream, -1.0, _bend(p))
