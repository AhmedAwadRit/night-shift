class_name SlotState
extends RefCounted
## One place on a shelf: what goes there and how many are left.

## Product id, or empty for a place nobody has given a product.
var product: String
var qty: int


func _init(product_ := "", qty_ := 0) -> void:
	product = product_
	qty = qty_
