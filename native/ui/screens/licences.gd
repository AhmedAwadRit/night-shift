class_name UiLicences
extends UiScreen
## The terms of everything in the game that somebody else made, word for word, because that is what those terms ask for:
## the lettering, Godot, and the parts Godot is made of.
##
## In: nothing. Out: back.

const WIDE := 452.0
const FONTS := {"Atkinson Hyperlegible Next": "AtkinsonHyperlegibleNext", "Galmuri": "Galmuri", "Kalam": "Kalam", "Playwrite Portugal": "PlaywritePT"}

var i := 0
var _all: Array[Dictionary] = []
var _list: ScrollContainer


func _init() -> void:
	super()
	veil = 0.78


## {name, text} for each, and list for what is a list and not running text.
static func all() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for f: String in FONTS:
		out.append({"name": f, "text": FileAccess.get_file_as_string("res://assets/fonts/licences/%s.txt" % FONTS[f])})
	out.append({"name": "Godot Engine", "text": Engine.get_license_text()})
	var parts := PackedStringArray()
	for c: Dictionary in Engine.get_copyright_info():
		parts.append(c.name)
		for p: Dictionary in c.parts:
			parts.append("\n".join((p.copyright as PackedStringArray)) + "\nLicence: " + p.license)
		parts.append("")
	out.append({"name": "What Godot is made of", "text": "\n".join(parts), "list": true})
	var terms := Engine.get_license_info()
	for k: String in terms:
		out.append({"name": k, "text": terms[k]})
	return out


## Most of them were broken into lines for a narrower page than this one, or a wider.
static func reflow(s: String) -> String:
	const MARKS := " -=*#\t"
	var out := PackedStringArray()
	var last := ""
	for l in s.replace("\r", "").split("\n"):
		var on := last.length() > 56 and l and not MARKS.contains(l[0]) and not MARKS.contains(last[0]) and not (l[0].is_valid_int() and l.substr(1, 2).contains("."))
		if on:
			out[-1] = out[-1].strip_edges(false) + " " + l.strip_edges()
		else:
			out.append(l)
		last = l
	return "\n".join(out)


func open(d: Dictionary) -> void:
	i = 0
	_all = all()
	super(d)


func build() -> void:
	var o := _all[i]
	var wide := minf(WIDE + 40.0 * Ui.text_size, size.x - 16.0)
	var x := floorf((size.x - wide) / 2.0)
	var head := UiWords.new(Ui.fit("head", o.name, wide - 80.0), "head", Ui.LIGHT)
	add_child(head)
	head.position = Vector2(x + 2.0, 10)
	var no := UiWords.new("%d of %d" % [i + 1, _all.size()], "label", Ui.MINT)
	add_child(no)
	no.position = Vector2(x + wide - no.get_combined_minimum_size().x, 15)
	var page := Control.new()
	page.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(page)
	page.position = Vector2(x, 34)
	page.size = Vector2(wide, floor_y() - 40.0)
	page.draw.connect(func() -> void: Ui.paper(page, Rect2(Vector2.ZERO, page.size), true, true))
	_list = ScrollContainer.new()
	_list.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	page.add_child(_list)
	_list.position = Vector2(12, 9)
	var f := Ui.face("small")
	_list.size = Vector2(page.size.x - 18.0, floorf((page.size.y - 16.0) / f.line) * f.line)
	var l := Label.new()
	l.text = o.text if o.get("list", false) else reflow(o.text)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = SIZE_EXPAND_FILL
	l.add_theme_font_override("font", f.font)
	l.add_theme_font_size_override("font_size", f.size)
	l.add_theme_color_override("font_color", Ui.TEXT)
	l.add_theme_constant_override("line_spacing", f.line - ceili(f.font.get_height(f.size)))
	_list.add_child(l)
	var r := foot()
	for q: Array in [["Before", -1, "left"], ["After", 1, "right"]]:
		var t: UiTicket = r.add(UiTicket.new(q[0], _turn.bind(q[1])))
		t.sound = ""
		t.key = q[2]
		t.disabled = i + q[1] < 0 or i + q[1] >= _all.size()
		t.focus_mode = FOCUS_NONE
	var b: UiTicket = r.add(UiTicket.new("Back", back))
	b.key = "back"
	b.role = "strong"
	b.named("back")


func _turn(d: int) -> void:
	if i + d < 0 or i + d >= _all.size():
		return
	i += d
	Ui.cue("ui_page")
	_make()


func press(a: String) -> bool:
	match a:
		"left", "right":
			_turn(1 if a == "right" else -1)
		"up", "down":
			_list.scroll_vertical += Ui.face("small").line * (-4 if a == "up" else 4)
		_:
			return super(a)
	return true
