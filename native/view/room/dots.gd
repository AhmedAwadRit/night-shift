extends RefCounted
# Lettering in lamps, five dots by seven: the bus, the bay, the stockroom. Capitals and figures.

const FONT := "0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649562050 0008070300 001C224100 0041221C00 2A1C7F1C2A 08083E0808 0080703000 0808080808 0000606000 2010080402 3E5149453E 00427F4000 7249494946 2141494D33 1814127F10 2745454539 3C4A494931 4121110907 3649494936 464949291E 0000140000 0040340000 0008142241 1414141414 0041221408 0201590906 3E415D594E 7C1211127C 7F49494936 3E41414122 7F4141413E 7F49494941 7F09090901 3E41415173 7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F021C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E 7F09192946 2649494932 03017F0103 3F4040403F 1F2040201F 3F4038403F 6314081463 0304780403 6159494D43"

static var _glyphs := PackedStringArray()


## The lit dots of some words, a number for each column, the lowest bit on top.
static func columns(words: String) -> PackedInt32Array:
	if _glyphs.is_empty():
		_glyphs = FONT.split(" ")
	var out := PackedInt32Array()
	for ch in words.to_upper():
		if ch == " ":
			out.append_array([0, 0, 0, 0])
			continue
		var i := ch.unicode_at(0) - 32
		var g := _glyphs[i] if i >= 0 and i < _glyphs.size() else _glyphs[31]
		# Narrow ones are drawn narrow, or a line of them looks like a row of boxes.
		var slim := ch in ["1", "I", ":", ".", "!", "'"]
		for c in range(1 if slim else 0, 4 if slim else 5):
			out.append(g.substr(c * 2, 2).hex_to_int())
		out.append(0)
	if out:
		out.resize(out.size() - 1)
	return out


## Write into a picture, one pixel to a dot.
static func write(im: Image, words: String, at: Vector2i, colour: Color) -> void:
	var x := at.x
	for bits in columns(words):
		for r in 8:
			if bits >> r & 1 and x >= 0 and x < im.get_width() and at.y + r < im.get_height():
				im.set_pixel(x, at.y + r, colour)
		x += 1


## In the middle of a picture this wide.
static func centre(im: Image, words: String, y: int, colour: Color) -> void:
	write(im, words, Vector2i(maxi(1, (im.get_width() - columns(words).size()) / 2), y), colour)
