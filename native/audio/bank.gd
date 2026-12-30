extends RefCounted
# One file with many sounds in it, read straight from the disk. Godot need not import it.
# audio/lib/bank.py writes them and says what they look like inside.

const MARK := "NSBANK1\n"

## name: {at, size, as, rate, channels, frames, loop}
var list := {}

var _f: FileAccess
var _from := 0


func _init(path: String) -> void:
	_f = FileAccess.open(path, FileAccess.READ)
	if _f == null or _f.get_buffer(8).get_string_from_ascii() != MARK:
		push_error("no bank of sounds at " + path)
		_f = null
		return
	var n := _f.get_32()
	list = JSON.parse_string(_f.get_buffer(n).get_string_from_utf8())
	_from = 12 + n


## One sound out of it, or nothing.
func fetch(name: String) -> AudioStream:
	var e: Dictionary = list.get(name, {})
	if e.is_empty() or _f == null:
		return null
	_f.seek(_from + int(e.at))
	var b := _f.get_buffer(int(e.size))
	var round_: Variant = e.get("loop")
	if e["as"] == "ogg":
		var o := AudioStreamOggVorbis.load_from_buffer(b)
		if o and round_:
			o.loop = true
			o.loop_offset = float(round_[0]) / float(e.rate)
		return o
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_QOA if e["as"] == "qoa" else AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = int(e.rate)
	w.stereo = int(e.channels) == 2
	w.data = b
	if round_:
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD
		w.loop_begin = int(round_[0])
		w.loop_end = int(round_[1])
	return w
