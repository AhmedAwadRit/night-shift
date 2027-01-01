class_name GoodsBox
extends RefCounted
## A box of one thing, standing somewhere on the floor of the shop.

var id: String
## Pieces left in it.
var n: int
var x: float
var z: float
## How many stand under it.
var level := 0


func _init(id_ := "", n_ := 0, x_ := 0.0, z_ := 0.0, level_ := 0) -> void:
	id = id_
	n = n_
	x = x_
	z = z_
	level = level_
