class_name UiLines
extends UiScreen
## A few plain sentences over the picture, one at a time, and nothing else on the screen: how it ends. Any press after a
## moment goes on to the next.
##
## In: lines (Data.ENDING_GO, Data.ENDING_STAY), wait (seconds before the first). Out: line {i} for each, then done.

var i := -1
var _t := 0.0


func _init() -> void:
	super()
	veil = 0.0
	dismiss = false


func open(d: Dictionary) -> void:
	i = -1
	_t = -float(d.get("wait", 0.0))
	super(d)


func first() -> Control:
	return null


static func secs(s: String) -> float:
	return 2.8 + s.length() * 0.05


func _process(dt: float) -> void:
	if i >= data.lines.size():
		return
	_t += dt
	if _t >= maxf(0.36, 0.0 if i < 0 else secs(data.lines[i])):
		next()


func next() -> void:
	if _t < 0.35 or i >= data.lines.size():
		return
	_t = 0.0
	i += 1
	queue_redraw()
	if i >= data.lines.size():
		act("done")
	else:
		act("line", {"i": i})


func press(a: String) -> bool:
	if a == "act" or a == "back" or a == "pause":
		next()
	return true


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed:
		accept_event()
		next()


func _draw() -> void:
	if i < 0 or i >= data.lines.size():
		return
	var ink := UiInk.even(data.lines[i], "story", minf(430.0, size.x - 60.0), "", 1)
	var f := Ui.face("story")
	var at := Vector2(floorf((size.x - ink.wide) / 2.0), size.y - 52.0 - ink.size.y)
	# A dark edge round the letters instead of a box behind them: the picture is not covered.
	for r in ink.runs:
		draw_string_outline(f.font, (at + r.at).floor() + Vector2(0, f.cap), r.words, HORIZONTAL_ALIGNMENT_LEFT, -1, f.size, 5, Color(Ui.NIGHT, 0.85))
	ink.draw(self, at, Ui.LIGHT)
