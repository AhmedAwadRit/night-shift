class_name Clerk
extends RefCounted
## You.

var x: float
var z: float
var vx := 0.0
var vz := 0.0
var heading := 0.5
var speed := 0.0
var dist := 0.0
var mopping := false
## What is in your hands. The last one is offered first.
var hands: Array[String] = []
## How each of those was made that was made by hand: {id, how}, the last one last. See PrepScreen for `how`.
var made: Array[Dictionary] = []
## Shelves a carried crate can still fill, 0 when not carrying one. Where goods are counted it is the pieces left in it.
var crate := 0
## Carrying one with nothing left in it, which still has to go back.
var empty := false
## What is in it, where goods are counted.
var box := ""
## The shelf it is being emptied onto, a piece at a time.
var filling: SlotRef = null
var shoes := 0.1
## Water on them, from walking where it has just been mopped.
var damp := 0.0
var step_at := 0.0
var foot := false
var path: Array[PackedFloat64Array] = []
## What to do on arrival, and what pressing the button would do now. Null, or a Dictionary:
## {kind: "guest", guest}, {kind: "slot", ref}, {kind: "stock"}, {kind: "tube", i},
## {kind: "ice", zone}, {kind: "board", x} or {kind: "stay"}.
var then: Variant = null
var target: Variant = null
var slide := 0.0
var outside := false
## Seconds spent pushing against something without getting anywhere.
var stall := 0.0
## Where the next leg goes, the closest they have come to it, and how long ago that was.
var aim := PackedFloat64Array()
var nearest := INF
var held := 0.0
