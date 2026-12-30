class_name UiPhotos
extends RefCounted
## Pictures the game takes of its own models, for the interface to stick in. Whatever has not been handed in yet
## is drawn as a shape, so nothing here has to be there. Sizes are in interface pixels; anything larger is made smaller.
##
##   coat_moth, truth_moth          44 x 60   standing, whole, nothing behind them
##   coatface_moth, face_moth       30 x 30   head and shoulders
##   fixture_rack                   40 x 36
##   upgrade_mop_1                  36 x 36   by level, from 1
##   floor_checker_0, wall_dado_1   32 x 32   by set of colours, from 0; repeats
##   keepsake_moth                  40 x 40

static var _all: Dictionary[String, Texture2D] = {}


static func put(name: String, picture: Texture2D) -> void:
	_all[name] = picture


static func forget() -> void:
	_all.clear()


static func has(name: String) -> bool:
	return _all.has(name)


static func take(name: String) -> Texture2D:
	return _all.get(name)


## The picture if there is one, or the drawn piece of that name.
static func or_piece(name: String, piece: String) -> Variant:
	return _all[name] if _all.has(name) else piece
