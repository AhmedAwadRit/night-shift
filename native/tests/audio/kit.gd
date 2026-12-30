extends RefCounted
# What the sound tests share: a Sound to test, and ears that hear without a loudspeaker.

const RATE := 44100
const KINDS := ["person", "moth", "reservoir", "beetroot", "pigeons", "frost", "statue", "fossil", "signal"]

var sound: Node
var _cap := AudioEffectCapture.new()
var _tree: SceneTree
var _had := 0


## The game's own Sound if there is one, else a new one.
func _init(tree: SceneTree) -> void:
	_tree = tree
	sound = tree.root.get_node_or_null("Sound")
	if sound == null:
		sound = (load("res://audio/sound.gd") as GDScript).new()
		sound.name = "Sound"
		tree.root.add_child(sound)
	_cap.buffer_length = 30.0
	AudioServer.add_bus_effect(0, _cap)


func wait(secs: float) -> void:
	await _tree.create_timer(secs, true, false, true).timeout


func clear() -> void:
	_cap.clear_buffer()
	_had = 0


## Everything that came out since the last time.
func heard() -> PackedVector2Array:
	_had += _cap.get_frames_available()
	return _cap.get_buffer(_cap.get_frames_available())


## Seconds of sound since the last clear(). On a busy machine this runs slower than the clock on
## the wall, and whoever wants pictures and sound to match goes by this one.
func clock() -> float:
	return (_had + _cap.get_frames_available()) / float(RATE) + clampf(AudioServer.get_time_since_last_mix(), 0.0, 0.09)


func missed() -> int:
	return _cap.get_discarded_frames()


## Peak and average level of a stretch, both in decibels.
static func level(b: PackedVector2Array) -> Vector2:
	var top := 0.0
	var sum := 0.0
	for v in b:
		top = maxf(top, maxf(absf(v.x), absf(v.y)))
		sum += v.length_squared()
	return Vector2(linear_to_db(maxf(top, 1e-6)), linear_to_db(maxf(sqrt(sum / maxf(1.0, b.size() * 2.0)), 1e-6)))


## Keep what was heard as a sound file, to look at with something else.
static func save(path: String, b: PackedVector2Array) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_buffer("RIFF".to_ascii_buffer())
	f.store_32(36 + b.size() * 8)
	f.store_buffer("WAVEfmt ".to_ascii_buffer())
	f.store_32(16)
	f.store_16(3)  # numbers with a point
	f.store_16(2)
	f.store_32(RATE)
	f.store_32(RATE * 8)
	f.store_16(8)
	f.store_16(32)
	f.store_buffer("data".to_ascii_buffer())
	f.store_32(b.size() * 8)
	f.store_buffer(b.to_byte_array())
