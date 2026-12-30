class_name Placed
extends RefCounted
## A fitting standing in the shop.

var uid: int
var kind: String
## North-west tile of the footprint.
var x: int
var z: int
## Quarter turns. 0 faces the camera side (south).
var rot: int
var slots: Array[SlotState]


func _init(uid_: int, kind_: String, x_: int, z_: int, rot_ := 0, slots_: Array[SlotState] = []) -> void:
	uid = uid_
	kind = kind_
	x = x_
	z = z_
	rot = rot_
	slots = slots_
