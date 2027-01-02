class_name NightInput
extends RefCounted
## What the player wants this step. The browser version calls it Input, which Godot has taken.

## Wanted direction on the floor, length 0..1.
var mx := 0.0
var mz := 0.0
var mop := false
var act := false
## Turn through what is in your hands.
var cycle := 0
var skip := false
## "We haven't got that", to whoever is in front of the clerk. In front of a shelf: put it back.
var sorry := false
