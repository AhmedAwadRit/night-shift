extends "res://tests/sim/kit.gd"
## A few recorded runs of the browser version, played again and compared number by number.
## parity.gd does this with all of them.

const Replay := preload("res://tests/sim/replay.gd")

var thorough := false


func test_plays_the_same_nights_as_the_browser_version() -> void:
	var runs: Array = Array(Replay.runs()) if thorough else ["keys-1", "tapping-1", "last-bus-walk", "pickles"]
	for run: String in runs:
		var r := Replay.new()
		r.play(run)
		over(r.nights, 0, run + ": nights")
		for w in r.wrong:
			check(false, w)
