class_name ClerkView
extends Node3D
## The clerk: whole above the floor, an empty apron below it, with what has been handed back.

## Above the floor.
var body: Body
## In it: the apron and whatever has been handed back.
var truth: Body


## A little flourish when something good happens.
func cheer() -> void:
	pass


## Something handed back, worn by the reflection from now on. The badge makes the reflection whole.
func add_keepsake(species: String) -> void:
	pass


## Between their hands.
func hands_at() -> Vector3:
	return Vector3()


## How high they are.
func tall() -> float:
	return 1.6


## For the staying ending only: what the floor shows no longer copies what stands on it. In the
## apron given and everything handed back.
func split(apron: String, found: Array) -> void:
	pass


## In the staying ending: the one in the floor waves by themselves, and smiles.
var waving := false
