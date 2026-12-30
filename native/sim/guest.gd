class_name Guest
extends RefCounted
## Somebody who got off a bus.


class Says:
	var text: String
	## ask, hint, thanks, upset or note.
	var tone: String
	## Seconds since it was said.
	var t := 0.0

	func _init(text_: String, tone_: String) -> void:
		text = text_
		tone = tone_


## In the middle of a scene.
class Act:
	var t := 0.0
	var dur: float
	var x: float
	var z: float
	## The lamp a moth is after, or -1.
	var tube := -1
	## back or leave.
	var then: String
	var fired := false


## Lending a hand until morning.
class Chore:
	## idle, go, fetch or do.
	var step := "idle"
	var t := 1.6
	var ref: SlotRef


var id: int
var species: String
var need: String
## Their opening line. Everyone uses the same ones.
var line: String
@warning_ignore("shadowed_global_identifier")
var seed: int
## No disguise.
var open := false
## riding (still on the bus), entering, browsing (no place at the counter yet), waiting (at the
## counter, has said what they want), thanking, leaving, stranded (the bus went without them),
## helping, acting (in the middle of a scene) or gone.
var state := "riding"
## Seconds in this state.
var t := 0.0
var x: float
var z: float
var heading := 0.0
var face := 0.0
var speed := 0.0
var dist := 0.0
## Where they are walking, each [x, z].
var path: Array[PackedFloat64Array] = []
## Counter place, or -1.
var spot := -1
var says: Says
var tries := 0
var harmed := false
var mud := 1.0
var step_at := 0.0
var foot := false
## What they are holding, or nothing.
var got := ""
## neutral, happy, upset or worried.
var mood := "neutral"
var bus: int
var delay := 0.0
## Before a stranded guest makes trouble.
var patience := 0.0
var look := 0.0
var seat := false
var act: Act
var chore: Chore
## Things bought on impulse so far this visit.
var bought := 0
var flinched := false


## Where they will be once they get there.
func bound_x() -> float:
	return path[-1][0] if path else x


func bound_z() -> float:
	return path[-1][1] if path else z
