class_name UiPhotos
extends RefCounted
## Pictures the game takes of its own models, for the interface to stick in. Whatever has not been handed in yet
## is drawn as a shape, so nothing here has to be there. Sizes are in interface pixels, and exact: anything larger is
## squeezed, and loses pixels here and there.
##
##   coat_moth, truth_moth          44 x 60   standing, whole, nothing behind them
##   coatface_moth, face_moth       30 x 30   head and shoulders
##   fixture_rack                   40 x 36
##   upgrade_mop_1                  36 x 36   by level, from 1
##   floor_checker_0                128 x 128, by set of colours, from 0; its middle is shown
##   wall_dado_1                    64 x 86   the same
##   keepsake_moth                  40 x 40

static var _all: Dictionary[String, Texture2D] = {}
static var _shapes: Dictionary[String, Texture2D] = {}


static func put(name: String, picture: Texture2D) -> void:
	_all[name] = picture
	_shapes.erase(name)


static func forget() -> void:
	_all.clear()
	_shapes.clear()


static func has(name: String) -> bool:
	return _all.has(name)


static func take(name: String) -> Texture2D:
	return _all.get(name)


## The picture if there is one, or the drawn piece of that name.
static func or_piece(name: String, piece: String) -> Variant:
	return _all[name] if _all.has(name) else piece


## Something to stand in the shop. Until there is a picture of it: what comes out of it.
static func fixture(kind: String) -> Variant:
	var made: Array = Data.FIXTURES[kind].keep if Data.FIXTURES.has(kind) else []
	return or_piece("fixture_" + kind, "item_" + str(made[0]) if made and UiAtlas.AT.has("item_" + str(made[0])) else "item_crate")


## Somebody nobody has looked at yet: the outline of the coat they come in, or of anybody while there is no picture of it.
static func shape(species: String, face := false) -> Variant:
	var name := ("coatface_" if face else "coat_") + species
	if not _all.has(name):
		return "nobody_face" if face else "nobody"
	if not _shapes.has(name):
		_shapes[name] = _flat(_all[name].get_image())
	return _shapes[name]


static func _flat(of: Image) -> Texture2D:
	if of.is_compressed():
		of.decompress()
	var z := of.get_size()
	var out := Image.create_empty(z.x, z.y, false, Image.FORMAT_RGBA8)
	var there := func(x: int, y: int) -> bool: return x >= 0 and y >= 0 and x < z.x and y < z.y and of.get_pixel(x, y).a > 0.5
	for y in z.y:
		for x in z.x:
			if there.call(x, y):
				var inside: bool = there.call(x - 1, y) and there.call(x + 1, y) and there.call(x, y - 1) and there.call(x, y + 1)
				out.set_pixel(x, y, Color("#2f4a48") if inside else Color("#1b3231"))
	return ImageTexture.create_from_image(out)
