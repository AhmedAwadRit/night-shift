class_name UiPointer
extends RefCounted
## The mouse pointer, on the same grid as everything else: an arrow, and over whatever can be pressed the clerk's own
## hand. The shop shows the hand too, with Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND) over whatever can
## be used and CURSOR_DRAG while a fitting is being dragged.

## By piece: the shapes it stands for, and the pixel that points.
const SHAPES: Dictionary[String, Array] = {
	"pointer": [[Input.CURSOR_ARROW], Vector2(0, 0)],
	"pointer_hand": [[Input.CURSOR_POINTING_HAND], Vector2(4, 0)],
	"pointer_grab": [[Input.CURSOR_DRAG, Input.CURSOR_MOVE, Input.CURSOR_CAN_DROP], Vector2(6, 5)],
}


## `factor` real pixels to each of its own.
static func put(factor: float) -> void:
	if DisplayServer.get_name() == "headless":
		return
	var k := maxi(1, roundi(factor))
	for name: String in SHAPES:
		var t := picture(name, k)
		for s: Input.CursorShape in SHAPES[name][0]:
			Input.set_custom_mouse_cursor(t, s, (SHAPES[name][1] as Vector2) * k + Vector2.ONE * floorf(k / 2.0))


static func picture(name: String, k: int) -> ImageTexture:
	var i := Ui.sheet.get_image().get_region(Rect2i(Ui.At.AT[name][0]))
	i.resize(i.get_width() * k, i.get_height() * k, Image.INTERPOLATE_NEAREST)
	return ImageTexture.create_from_image(i)
