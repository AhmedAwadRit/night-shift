class_name Ui
extends RefCounted
## What every piece of the interface shares: its colours, its lettering, the drawn pieces, how
## things move, and the names of the sounds it asks for. Everything is measured in whole pixels
## of a screen 640 wide and 360 high; UiLayer makes those pixels larger.

const At := preload("res://ui/core/atlas.gd")
static var sheet: Texture2D = preload("res://assets/ui/atlas.png")

# ------------------------------------------------------------- colours

## Round everything that is drawn.
const INK := Color("#0b1f1b")
## Words on paper and on tickets.
const TEXT := Color("#15211e")
## Second lines on paper.
const SOFT := Color("#5a5343")
const FAINT := Color("#8a7f66")
## Words on the petrol panel, and second lines there.
const LIGHT := Color("#f3ebd5")
const MINT := Color("#a5d6b8")
const TEAL := Color("#4a9e88")
## Your turn. Nothing else is orange.
const ORANGE := Color("#e86a32")
const RED := Color("#b23c35")
const RED_LIGHT := Color("#f0a79b")
const GREEN := Color("#2f7337")
const AMBER := Color("#ffb84a")
const NIGHT := Color("#071011")
## Odete's pen.
const PEN := Color("#2b1a3a")

# ------------------------------------------------------------- lettering

const _G7: Font = preload("res://assets/fonts/Galmuri7.ttf")
const _G9: Font = preload("res://assets/fonts/Galmuri9.ttf")
const _G11: Font = preload("res://assets/fonts/Galmuri11.ttf")
const _G11B: Font = preload("res://assets/fonts/Galmuri11-Bold.ttf")
const _G14: Font = preload("res://assets/fonts/Galmuri14.ttf")
const _ATK: Font = preload("res://assets/fonts/AtkinsonHyperlegibleNext.ttf")
const _KALAM: Font = preload("res://assets/fonts/Kalam-Regular.ttf")
const _SCRIPT: Font = preload("res://assets/fonts/PlaywritePT.ttf")


class Face:
	var font: Font
	var size: int
	## How high a capital stands, and from one line to the next.
	var cap: int
	var line: int
	## Drawn twice, one pixel apart, because the lettering itself is thin.
	var fat: bool

	func _init(f: Font, s: int, c: int, l: int, fat_ := false) -> void:
		font = f
		size = s
		cap = c
		line = l
		fat = fat_

	func wide(s: String) -> float:
		return font.get_string_size(Ui.nice(s), HORIZONTAL_ALIGNMENT_LEFT, -1, size).x + (1.0 if fat else 0.0)

	## `at` is where the letters stand, on the left.
	func draw(on: CanvasItem, at: Vector2, s: String, c: Color) -> void:
		s = Ui.nice(s)
		on.draw_string(font, at, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, c)
		if fat:
			on.draw_string(font, at + Vector2(1, 0), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, c)


## The words come with typewriter apostrophes. Nobody writes a note or prints a ticket with those.
static func nice(s: String) -> String:
	return s.replace("'", "’") if s.contains("'") else s


static func _weight(w: int) -> Font:
	var v := FontVariation.new()
	v.base_font = _ATK
	v.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): w}
	return v


## By part, three sizes each: as designed, larger, largest.
static var _faces: Dictionary[String, Array] = _cast()


static func _cast() -> Dictionary[String, Array]:
	var g7 := Face.new(_G7, 8, 7, 10)
	var g9 := Face.new(_G9, 10, 9, 13)
	var g9b := Face.new(_G9, 10, 9, 13, true)
	var g11 := Face.new(_G11, 12, 11, 15)
	var g11b := Face.new(_G11B, 12, 11, 15)
	var g14 := Face.new(_G14, 15, 14, 19)
	var g14b := Face.new(_G14, 15, 14, 19, true)
	return {
		# Printed by a machine: small print, labels, buttons, headings.
		"tiny": [g7, g9, g11],
		"label": [g9, g11, g14],
		"strong": [g11b, g14b, g14b],
		"plain": [g11, g14, g14],
		"head": [g14b, g14b, g14b],
		# Said or explained: the same letters with more air between the lines. Each size is a fount of its own, drawn
		# dot by dot; none of them may be used at any size but the one given here.
		"read": [Face.new(_G9, 10, 9, 14), Face.new(_G11, 12, 11, 17), Face.new(_G14, 15, 14, 20)],
		"bold": [Face.new(_G9, 10, 9, 14, true), Face.new(_G11B, 12, 11, 17), Face.new(_G14, 15, 14, 20, true)],
		"small": [g9, g11, g11],
		"small_bold": [g9b, g11b, g11b],
		"story": [Face.new(_G11, 12, 11, 18), Face.new(_G14, 15, 14, 21), Face.new(_G14, 15, 14, 24)],
		# Written by Odete.
		"hand": [Face.new(_KALAM, 12, 9, 16), Face.new(_KALAM, 14, 10, 19), Face.new(_KALAM, 17, 12, 22)],
		"hand_bold": [Face.new(_KALAM, 12, 9, 16), Face.new(_KALAM, 14, 10, 19), Face.new(_KALAM, 17, 12, 22)],
		"hand_big": [Face.new(_KALAM, 17, 12, 21), Face.new(_KALAM, 19, 13, 24), Face.new(_KALAM, 23, 16, 29)],
		"signed": [Face.new(_SCRIPT, 9, 10, 20), Face.new(_SCRIPT, 10, 11, 22), Face.new(_SCRIPT, 12, 13, 26)],
	}


## What is said or explained, and Odete's notes with it, in smooth print: for whoever finds dots or handwriting hard going.
static var _smooth: Dictionary[String, Array] = _print()


static func _print() -> Dictionary[String, Array]:
	var plain := _weight(460)
	var bold := _weight(720)
	return {
		"read": [Face.new(plain, 11, 8, 14), Face.new(plain, 13, 9, 17), Face.new(plain, 16, 11, 20)],
		"bold": [Face.new(bold, 11, 8, 14), Face.new(bold, 13, 9, 17), Face.new(bold, 16, 11, 20)],
		"small": [Face.new(plain, 10, 7, 13), Face.new(plain, 12, 8, 15), Face.new(plain, 14, 9, 18)],
		"small_bold": [Face.new(bold, 10, 7, 13), Face.new(bold, 12, 8, 15), Face.new(bold, 14, 9, 18)],
		"story": [Face.new(plain, 14, 10, 19), Face.new(plain, 16, 11, 21), Face.new(plain, 19, 13, 25)],
		"hand": [Face.new(plain, 11, 8, 14), Face.new(plain, 13, 9, 17), Face.new(plain, 16, 11, 20)],
		"hand_bold": [Face.new(bold, 11, 8, 14), Face.new(bold, 13, 9, 17), Face.new(bold, 16, 11, 20)],
		"hand_big": [Face.new(bold, 15, 11, 19), Face.new(bold, 17, 12, 22), Face.new(bold, 20, 14, 26)],
	}


## 0 as designed, 1 larger, 2 largest.
static var text_size := 0:
	set(v):
		text_size = clampi(v, 0, 2)
		bus.changed.emit()
## Smooth print instead of letters made of dots and of handwriting. Off unless somebody asks for it.
static var plain_hand := false:
	set(v):
		plain_hand = v
		bus.changed.emit()
## Off: things are simply there, nothing slides, blinks or shakes.
static var motion := true
## The lamps of the board and the till waver a little.
static var flicker := true
## "" or "blue": blue wherever green would have to be told from red. There is always a sign or a word as well.
static var colours := "":
	set(v):
		colours = v
		bus.changed.emit()


## Printed where something went well.
static func green() -> Color:
	return Color("#1f5c99") if colours else GREEN


class Bus:
	extends RefCounted
	## Text size, colours or handwriting were changed: lay everything out again.
	signal changed
	## A sound is wanted. The names are listed in UI_DESIGN_SYSTEM.md.
	signal cue(name: String)


static var bus := Bus.new()


static func cue(name: String) -> void:
	bus.cue.emit(name)


static func face(role: String) -> Face:
	if plain_hand and _smooth.has(role):
		return _smooth[role][text_size]
	return _faces[role][text_size]


## Words in one line. `at` is the top left corner of a capital. Returns how wide they were.
static func text(on: CanvasItem, role: String, at: Vector2, s: String, c := TEXT, align := 0, wide := 0.0) -> float:
	var f := face(role)
	var w := f.wide(s)
	var x := at.x
	if align == 1:
		x += floorf((wide - w) / 2.0)
	elif align == 2:
		x += wide - ceilf(w)
	f.draw(on, Vector2(floorf(x), at.y + f.cap), s, c)
	return w


## The first of these that has room for the whole of it, else the last.
static func fitting(roles: Array[String], s: String, wide: float) -> String:
	for r in roles:
		if face(r).wide(s) <= wide:
			return r
	return roles[-1]


## For the tests: everything that had to be cut short, if somebody has set this to an empty list.
static var cut: Variant = null


## As much of it as fits, with three dots if that is not all.
static func fit(role: String, s: String, wide: float) -> String:
	var f := face(role)
	if f.wide(s) <= wide:
		return s
	if cut is Array and not cut.has(s):
		cut.append(s)
	while s and f.wide(s + "…") > wide:
		s = s.left(-1)
	return s.strip_edges(false) + "…"


## Something that can be pressed: the pointer becomes a hand over it.
static func press(c: Control) -> void:
	c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND


## What a screen reader says for something that is drawn and not written.
static func say(c: Control, name: String, more := "") -> void:
	c.accessibility_name = name
	c.accessibility_description = more


# ------------------------------------------------------------- the drawn pieces

static func size_of(piece: String) -> Vector2:
	return (At.AT[piece][0] as Rect2).size


static func piece(on: CanvasItem, name: String, at: Vector2, tint := Color.WHITE) -> void:
	var r: Rect2 = At.AT[name][0]
	on.draw_texture_rect_region(sheet, Rect2(at.floor(), r.size), r, tint)


## A picture stretched between its edges.
static func nine(on: CanvasItem, name: String, box: Rect2, tint := Color.WHITE) -> void:
	var r: Rect2 = At.AT[name][0]
	var m: Vector4i = At.AT[name][1]
	box = Rect2(box.position.floor(), box.size.floor())
	RenderingServer.canvas_item_add_nine_patch(on.get_canvas_item(), box, r, sheet.get_rid(), Vector2(m.x, m.y), Vector2(m.z, m.w),
		RenderingServer.NINE_PATCH_STRETCH, RenderingServer.NINE_PATCH_STRETCH, true, tint)


## A picture repeated across, down, or both. What does not fit is cut off.
static func tile(on: CanvasItem, name: String, box: Rect2, tint := Color.WHITE) -> void:
	var r: Rect2 = At.AT[name][0]
	var y := box.position.y
	while y < box.end.y:
		var h := minf(r.size.y, box.end.y - y)
		var x := box.position.x
		while x < box.end.x:
			var w := minf(r.size.x, box.end.x - x)
			on.draw_texture_rect_region(sheet, Rect2(x, y, w, h), Rect2(r.position, Vector2(w, h)), tint)
			x += r.size.x
		y += r.size.y


## Till roll. Either end can be torn off (`tear`) or cut straight.
static func paper(on: CanvasItem, box: Rect2, torn_top := false, torn_foot := true) -> void:
	box = Rect2(box.position.floor(), box.size.floor())
	var a := 4.0 if torn_top else 0.0
	var b := 4.0 if torn_foot else 0.0
	nine(on, "paper", Rect2(box.position.x, box.position.y + a, box.size.x, box.size.y - a - b))
	if torn_top:
		tile(on, "paper_top", Rect2(box.position.x, box.position.y, box.size.x, 4))
	if torn_foot:
		tile(on, "paper_foot", Rect2(box.position.x, box.end.y - 4, box.size.x, 4))


## A line of dashes, as receipts have between their parts.
static func dashes(on: CanvasItem, at: Vector2, wide: float, c := FAINT) -> void:
	var x := 0.0
	while x < wide:
		on.draw_rect(Rect2(at.x + x, at.y, minf(3.0, wide - x), 1), c)
		x += 5.0


## A drawn picture or one the game has taken, standing in the middle of `box` with its feet on the lower edge.
static func stand(on: CanvasItem, what: Variant, box: Rect2, tint := Color.WHITE) -> void:
	if what is Texture2D:
		var t: Texture2D = what
		var s := t.get_size()
		var k := minf(1.0, minf(box.size.x / s.x, box.size.y / s.y))
		s = (s * k).floor()
		on.draw_texture_rect(t, Rect2((box.position + Vector2((box.size.x - s.x) / 2.0, box.size.y - s.y)).floor(), s), false, tint)
	elif what is String and At.AT.has(what):
		var s := size_of(what)
		piece(on, what, box.position + Vector2((box.size.x - s.x) / 2.0, box.size.y - s.y), tint)


# ------------------------------------------------------------- movement

## Move something from `from` to where it belongs, in a few whole steps. A new call stops the one before.
static func shove(node: Control, from: Vector2, secs := 0.09, steps := 3) -> void:
	var to := node.position
	if node.has_meta("shove"):
		var was: Tween = node.get_meta("shove")
		if was and was.is_valid():
			was.kill()
			to = node.get_meta("shove_to")
	node.set_meta("shove_to", to)
	if not motion or not node.is_inside_tree():
		node.position = to
		return
	node.position = to + from
	var t := node.create_tween()
	node.set_meta("shove", t)
	t.tween_method(func(k: float) -> void:
		node.position = (to + from * (1.0 - ceilf(k * steps) / steps)).round(), 0.0, 1.0, secs)


# ------------------------------------------------------------- money and time

## €4, €4.50. A real minus for what goes out.
static func euro(v: float) -> String:
	var a := absf(v)
	return ("−" if v < 0.0 else "") + "€" + (str(roundi(a)) if is_equal_approx(a, roundf(a)) else "%.2f" % a)


static func euro2(v: float) -> String:
	return ("−" if v < 0.0 else "") + "€%.2f" % absf(v)


## 0:07, 1:30.
static func minutes(secs: float) -> String:
	var s := maxi(0, ceili(secs))
	@warning_ignore("integer_division")
	return "%d:%02d" % [s / 60, s % 60]


static func clock(mins: float) -> String:
	var m := floori(mins) % 1440
	@warning_ignore("integer_division")
	return "%02d:%02d" % [m / 60, m % 60]


# ------------------------------------------------------------- what Godot's own controls look like

static var _theme: Theme


## Only scroll bars are Godot's own. Everything else is drawn here.
static func theme() -> Theme:
	if _theme:
		return _theme
	_theme = Theme.new()
	_theme.default_font = _G9
	_theme.default_font_size = 10
	for bar: String in ["VScrollBar", "HScrollBar"]:
		_theme.set_stylebox("scroll", bar, _box("groove"))
		_theme.set_stylebox("scroll_focus", bar, _box("groove"))
		for k: String in ["grabber", "grabber_highlight", "grabber_pressed"]:
			_theme.set_stylebox(k, bar, _box("grip"))
	_theme.set_stylebox("panel", "ScrollContainer", StyleBoxEmpty.new())
	_theme.set_stylebox("focus", "ScrollContainer", StyleBoxEmpty.new())
	return _theme


static func _box(name: String) -> StyleBoxTexture:
	var b := StyleBoxTexture.new()
	b.texture = sheet
	b.region_rect = At.AT[name][0]
	var m: Vector4i = At.AT[name][1]
	b.texture_margin_left = m.x
	b.texture_margin_top = m.y
	b.texture_margin_right = m.z
	b.texture_margin_bottom = m.w
	return b
