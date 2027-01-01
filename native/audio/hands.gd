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

var _answers: Answers
var _players: Players
var _shelf: Shelf
var _prep: WeakRef
var _at: Variant = null
var _stream := 0
var _of := ""


func _init(answers: Answers, players: Players, shelf: Shelf) -> void:
	name = "Hands"
	_answers = answers
	_players = players
	_shelf = shelf


## Listen to this one from now on. `prep` is a Prep: it says what happens through `happened`.
func follow(prep: RefCounted, at: Variant) -> void:
	change()
	_prep = weakref(prep)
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


func _bend(p: RefCounted) -> float:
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
		if p.get("held") == "":
			_shut()
		else:
			_players.turn(_stream, -1.0, _bend(p))
