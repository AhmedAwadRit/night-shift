class_name UiFigure
extends Control
## A customer the way the shop knows them: the coat, the line of the floor, and under it what they are, upside down.
## Until somebody has looked, there is only a shape above and a dirty floor below.

const W := 44.0
const H := 60.0

## The floor shows nothing at all where these stand.
const NOTHING: Array[String] = ["vampire"]

var species := ""
var known := false


func _init(sp := "", k := false) -> void:
	species = sp
	known = k
	mouse_filter = MOUSE_FILTER_IGNORE


func _get_minimum_size() -> Vector2:
	return Vector2(W, H * 2.0 + 2.0)


func _draw() -> void:
	paint(self, Vector2(floorf((size.x - W) / 2.0), 0), species, known)


## `seen`: whether the floor was clean enough, for people whose coat is known without it.
static func paint(on: CanvasItem, at: Vector2, sp: String, knows: bool, seen := knows) -> void:
	at = at.floor()
	var below := Rect2(at.x, at.y + H + 1.0, W, H)
	Ui.piece(on, "dirt", below.position, Color(0.75, 0.95, 0.98) if seen else Color.WHITE)
	if seen:
		# Mopped: the tiles are still there, but they shine.
		on.draw_rect(below, Color("#12363a", 0.72))
	var coat: Variant = UiPhotos.or_piece("coat_" + sp, "nobody") if knows else UiPhotos.shape(sp)
	Ui.stand(on, coat, Rect2(at, Vector2(W, H)))
	if seen and sp not in NOTHING:
		var t: Variant = UiPhotos.or_piece("truth_" + sp, "nobody")
		if t is Texture2D:
			var s := (t as Texture2D).get_size()
			on.draw_texture_rect(t, Rect2(at.x + floorf((W - s.x) / 2.0), at.y + H + 1.0, s.x, -s.y), false, Color(0.9, 0.98, 1.0))
	on.draw_rect(Rect2(at.x - 1.0, at.y + H, W + 2.0, 1), Ui.MINT if seen else Color("#5d6a60"))
