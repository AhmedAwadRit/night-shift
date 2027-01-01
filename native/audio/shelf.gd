extends RefCounted
# Every sound there is. The table comes from audio/build.py; nothing in it is typed in by hand.
# The sounds themselves lie in one bank for each family: till.bank, goods.bank and so on.

const Bank := preload("res://audio/bank.gd")
const TABLE := "res://audio/data/sounds.json"
const FILES := "res://assets/audio/"

## Heard from outdoors, wherever the one listening stands.
const OUTDOORS := [
	"rain_gutter", "drip", "wind", "gust", "traffic", "announcement", "thunder", "dawn_birds",
	"town", "car_pass", "bus_idle", "bus_wipers", "van_in", "van_door", "van_out",
]

## Other names for the same thing: the browser version's own, and what one might guess.
const ALSO := {
	"move": "ui_move", "tab": "ui_tab", "open": "ui_open", "shut": "ui_shut",
	"print": "print_line", "take": "pick_box", "putback": "put_box",
	"crate": "crate_lift", "drop": "crate_set", "open_up": "shutter_up", "honk": "bus_honk",
	"step": "step_lino", "squeak": "mop_squeak",
	"till_drawer": "till_open", "drawer": "till_open", "scanner": "scan", "receipt": "receipt_print",
	"tear": "receipt_tear", "card": "card_tap", "coins": "coins_in",
	"fridge": "fridge_run", "freezer": "freezer_run", "tube": "tube_hum", "coffee": "coffee_brew",
	"grill": "grill_sizzle", "aquarium": "tank_bubbles", "cat": "cat_purr", "heater": "drying_fan",
	"fan": "ceiling_fan", "clock": "clock_tick", "bus": "bus_idle", "mop": "mop_wet",
	"buffer": "buffer_run", "rain": "rain_street", "birds": "dawn_birds", "door": "door_open",
	"wring": "mop_wring", "jukebox": "record_change", "photobooth": "photo_flash",
}


class Kind:
	var name: String
	## effects, ambience, voices or interface.
	var bus: String
	## Its takes: bank/name.
	var files: Array
	var streams: Array[AudioStream] = []
	## What brings the file to the loudness it was meant to have.
	var db: float
	## How far one time may differ from another: half-tones, decibels.
	var bend: float
	var sway: float
	## At most so many at once, and at least so long between two.
	var limit: int
	var gap: float
	## 0 gives way first when it gets crowded, 3 never does.
	var weight: int
	var secs: float
	var loop: bool
	## Always equally loud and in the middle, wherever it happens.
	var near: bool
	var outdoors: bool
	## Two channels.
	var wide: bool
	var last := -1
	var played := -100.0


var kinds := {}
var _todo: Array[Kind] = []
var _banks := {}


func _init() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(TABLE))
	for n: String in d:
		var e: Dictionary = d[n]
		var k := Kind.new()
		k.name = n
		k.bus = e.bus
		k.files = e.files
		k.db = e.db
		k.bend = e.vary[0]
		k.sway = e.vary[1]
		k.limit = int(e.limit)
		k.gap = e.gap
		k.weight = int(e.weight)
		k.secs = e.secs
		k.loop = e.get("loop", false)
		k.near = e.get("near", false)
		k.wide = e.get("wide", false)
		k.outdoors = n in OUTDOORS
		kinds[n] = k
		_todo.append(k)


static func proper(name: String) -> String:
	name = name.replace("-", "_")
	return ALSO.get(name, name)


func find(name: String) -> Kind:
	return kinds.get(name) if kinds.has(name) else kinds.get(proper(name))


## Take one sound out of its bank, all takes of it. That is well under a millisecond, except
## the first out of a bank.
func fetch(k: Kind) -> void:
	if k.streams:
		return
	for f: String in k.files:
		var s := bank(f.get_slice("/", 0)).fetch(f.get_slice("/", 1))
		if s:
			k.streams.append(s)


func bank(which: String) -> Bank:
	if not _banks.has(which):
		_banks[which] = Bank.new(FILES + which + ".bank")
	return _banks[which]


## Fetch the next few that nobody has asked for yet, so that nothing has to be fetched in a hurry.
## True when there is nothing left.
func stock_up(most_usec := 1500) -> bool:
	var t := Time.get_ticks_usec()
	while _todo and Time.get_ticks_usec() - t < most_usec:
		fetch(_todo.pop_back())
		if _todo.is_empty():
			_banks.clear()  # everything is out of them
	return _todo.is_empty()


## Any take but the one before.
func pick(k: Kind, step := -1) -> AudioStream:
	fetch(k)
	var n := k.streams.size()
	if n == 0:
		return null
	if step >= 0:
		return k.streams[mini(step, n - 1)]
	var i := 0
	if n == 2:
		i = randi() % 2
	elif n > 2:
		i = randi() % (n - 1)
		if i >= k.last and k.last >= 0:
			i += 1
	k.last = i
	return k.streams[i]

