class_name UiLayer
extends CanvasLayer
## Everything in the interface is laid out on a grid of 640 by 360 and enlarged by a whole
## number: 2 at 1280x720, 3 at 1920x1080, 4 at 2560x1440, 6 at 3840x2160. It has nothing to do
## with how coarse the picture of the shop is. Put controls in `root`.

signal rescaled

const BASE := Vector2(640, 360)

## Real pixels to one interface pixel.
var factor := 3.0
var root := Control.new()
## 1 draws everything one step smaller, for those who like it that way. Never below 2.
var smaller := 0:
	set(v):
		smaller = v
		if is_inside_tree():
			fit()


static func factor_for(px: Vector2, steps_down := 0) -> float:
	var f := minf(px.x / BASE.x, px.y / BASE.y)
	# A window too small for two real pixels each gets an uneven grid instead of tiny letters.
	return maxf(2.0, floorf(f) - steps_down) if f >= 2.0 else maxf(f, 0.5)


func _init() -> void:
	root.name = "Root"
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# Drawn pieces are sampled hard. In a SubViewport they would not be: those have a soft filter of their own.
	root.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(root)


func _ready() -> void:
	get_viewport().size_changed.connect(fit)
	fit()


func fit() -> void:
	var v := get_viewport()
	var px := v.get_visible_rect().size
	factor = factor_for(px, smaller)
	scale = Vector2.ONE * factor
	# Letters are drawn at the size they will be seen, not drawn small and then enlarged.
	v.oversampling_override = factor
	root.position = Vector2.ZERO
	root.size = (px / factor).floor()
	rescaled.emit()
