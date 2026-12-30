class_name SlotRef
extends RefCounted
## A product place and where it is. Shares its state with the save.

## Fixture uid, or -1 for the shelves behind the till.
var uid: int
var index: int
var state: SlotState
## Kind of fixture, or "backbar".
var kind: String
## Centre of the place on the floor plan.
var x: float
var z: float


func _init(uid_: int, index_: int, state_: SlotState, kind_: String, x_: float, z_: float) -> void:
	uid = uid_
	index = index_
	state = state_
	kind = kind_
	x = x_
	z = z_
