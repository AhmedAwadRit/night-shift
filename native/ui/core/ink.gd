class_name UiInk
extends RefCounted
## Words laid out in lines. [b]stress[/b] is heavier, {act} becomes the key it is on, and the first so many letters
## can be drawn alone, for paper that is still coming out of a printer.

const HIGH := UiKeys.HIGH


class Run:
	var words: String
	## Top left corner of the capitals.
	var at: Vector2
	var face: Ui.Face
	var strong: bool
	## The button this is, instead of words.
	var cap: Dictionary
	## Letters that come before it.
	var first: int


var runs: Array[Run] = []
var size := Vector2.ZERO
## The width it was laid out in: what it is centred on.
var wide := 0.0
var letters := 0
var lines := 0
## Written with a pen: what is stressed has a line drawn under it, where print would be heavier.
var pen := false


## Where the next word goes, and what stands in the line so far.
var _x := 0.0
var _y := 0.0
var _tall := false
var _row: Array[Run] = []


## `strong` is the lettering for what is between [b] and [/b].
static func lay(s: String, role := "read", room := 1e6, strong := "", align := 0) -> UiInk:
	var out := UiInk.new()
	out.wide = room
	out.pen = role.begins_with("hand") and not strong and not Ui.plain_hand
	var face := Ui.face(role)
	var heavy := Ui.face(strong if strong else "bold" if role == "read" else "small_bold" if role == "small" else "hand_bold" if role == "hand" else role)
	var bold := false
	for part in s.split("\n"):
		for word in _split(part):
			if word == "[b]" or word == "[/b]":
				bold = word == "[b]"
				continue
			var f: Ui.Face = heavy if bold else face
			var c := {}
			if word.begins_with("{") and word.ends_with("}"):
				c = UiKeys.cap(word.substr(1, word.length() - 2))
				if not c:
					continue
			# A full stop stays with what it ends, even if it hangs over by a dot.
			if out._x > 0.0 and not word[0] in ".,:;!?" and out._x + (UiKeys.wide(c) if c else f.wide(word.strip_edges(false))) > room:
				out._close(face.line, align)
			if not c and out._x == 0.0:
				word = word.strip_edges(true, false)
			if word:
				out._put(word, f, bold, c)
		out._close(face.line, align)
	out.size.y = out._y - face.line + face.cap
	return out


## The same in as many lines, but no wider than they need: no word is left alone on the last one.
static func even(s: String, role := "read", room := 1e6, strong := "", align := 0) -> UiInk:
	var best := lay(s, role, room, strong, align)
	if best.lines < 2 or s.contains("\n"):
		return best
	var lo := room * 0.4
	var hi := room
	while hi - lo > 3.0:
		var mid := (lo + hi) / 2.0
		var other := lay(s, role, mid, strong, align)
		if other.lines > best.lines or other.size.x > mid:
			lo = mid
		else:
			hi = mid
			best = other
	return best


func _put(word: String, f: Ui.Face, bold: bool, c: Dictionary) -> void:
	var last: Run = _row[-1] if _row else null
	if last and not c and not last.cap and last.strong == bold:
		last.words += word
		_x = last.at.x + f.wide(last.words)
	else:
		var r := Run.new()
		r.words = "" if c else word
		r.at = Vector2(ceilf(_x), _y)
		r.face = f
		r.strong = bold
		r.cap = c
		r.first = letters
		_row.append(r)
		runs.append(r)
		_x = r.at.x + (UiKeys.wide(c) if c else f.wide(word))
	_tall = _tall or not c.is_empty()
	letters += 1 if c else word.length()


## The line is full.
func _close(line: int, align: int) -> void:
	# A key in a line needs more room than letters do.
	if _tall and line < HIGH + 2:
		var more := float(HIGH + 2 - line)
		for r in _row:
			r.at.y += floorf(more / 2.0)
		_y += more
	var w := 0.0
	for r in _row:
		w = maxf(w, r.at.x + (UiKeys.wide(r.cap) if r.cap else r.face.wide(r.words.strip_edges(false))))
	if align:
		var push := floorf((wide - w) / (2.0 if align == 1 else 1.0))
		for r in _row:
			r.at.x += push
	size.x = maxf(size.x, w)
	_y += line
	_x = 0.0
	_tall = false
	_row.clear()
	lines += 1


## Words with the space in front of them, and marks on their own.
static func _split(s: String) -> PackedStringArray:
	var out := PackedStringArray()
	var word := ""
	var i := 0
	while i < s.length():
		var ch := s[i]
		var mark := ""
		if ch == "[":
			mark = "[b]" if s.substr(i, 3) == "[b]" else "[/b]" if s.substr(i, 4) == "[/b]" else ""
		elif ch == "{":
			var j := s.find("}", i)
			mark = s.substr(i, j - i + 1) if j > 0 else ""
		if mark:
			if word:
				out.append(word)
			out.append(mark)
			word = ""
			i += mark.length()
			continue
		if ch == " " and word and word != " ":
			out.append(word)
			word = ""
		word += ch
		i += 1
	if word:
		out.append(word)
	return out


## `upto` letters of it, or all.
func draw(on: CanvasItem, at: Vector2, c := Ui.TEXT, upto := -1) -> void:
	for r in runs:
		if upto >= 0 and r.first >= upto:
			break
		if r.cap:
			UiKeys.draw(on, r.cap, at + r.at + Vector2(0, floorf((r.face.cap - HIGH) / 2.0)), "your")
			continue
		var s := r.words if upto < 0 else r.words.left(upto - r.first)
		var foot := (at + r.at).floor() + Vector2(0, r.face.cap)
		r.face.draw(on, foot, s, c)
		if pen and r.strong and s.strip_edges():
			# In one go, and a little higher at the end than where it began.
			var from := roundf(r.face.wide(s) - r.face.wide(s.strip_edges(true, false)))
			var long := roundf(r.face.wide(s.strip_edges())) + 1.0
			var half := floorf(long * 0.55)
			var thick := 1.0 if r.face.cap < 12 else 2.0
			on.draw_rect(Rect2(foot + Vector2(from, 3), Vector2(half, thick)), c)
			on.draw_rect(Rect2(foot + Vector2(from + half, 2), Vector2(long - half, thick)), c)
