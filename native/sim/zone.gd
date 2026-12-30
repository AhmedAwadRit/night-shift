class_name Zone
extends RefCounted
## A slippery patch.

## ice or puddle.
var kind: String
var x: float
var z: float
var r: float
## Seconds it has left.
var t: float


func _init(kind_: String, x_: float, z_: float, r_: float, t_: float) -> void:
	kind = kind_
	x = x_
	z = z_
	r = r_
	t = t_
