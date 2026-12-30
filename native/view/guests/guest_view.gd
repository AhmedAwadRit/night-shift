class_name GuestView
extends Node3D
## Somebody from the bus as the player sees them: the coat above the floor, what they are in it, in
## the same place and in step. World makes and moves them; read from here, do not write.

## The guest of the rules.
var guest: Guest
## Their body above the floor, a person or a coat.
var coat: Body
## What the floor shows. The same as `coat` for a person.
var truth: Body


## Just over their head, for a speech bubble.
func anchor() -> Vector3:
	return Vector3()


## How high they are from the floor, coat or no coat.
func tall() -> float:
	return 1.6
