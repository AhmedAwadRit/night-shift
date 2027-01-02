class_name UiChoice
extends UiRow
## One of a few tickets in a rail. Left and right move along them; a click picks one. Too many to show at once, and it
## becomes one ticket with an arrow either side.

## [[value, words], ...]
var options: Array = []
## After the last one comes the first again.
var round_ := false


func _init(name_ := "", v: Variant = null, o := [], sub := "") -> void:
	super(name_, v)
	options = o
	under = sub
	share = 0.6


func _at() -> int:
	for i in options.size():
		if _same(options[i][0], value):
			return i
	return 0


func _boxes(r: Rect2) -> Array[Rect2]:
	var f := Ui.face("label")
	var w := 0.0
	var each := PackedFloat64Array()
	for o: Array in options:
		each.append(f.wide(o[1]) + 12.0)
		w += each[-1] + 3.0
	var out: Array[Rect2] = []
	var h := f.cap + 9.0
	var y := floorf((r.size.y - h) / 2.0)
	if w - 3.0 > r.size.x:
		return out
	var x := r.end.x - w + 3.0
	for i in each.size():
		out.append(Rect2(floorf(x), y, ceilf(each[i]), h))
		x += each[i] + 3.0
	return out


func _single(r: Rect2) -> Rect2:
	var f := Ui.face("label")
	var w := 0.0
	for o: Array in options:
		w = maxf(w, f.wide(o[1]))
	w = minf(w + 16.0, r.size.x - 28.0)
	return Rect2(r.end.x - w - 12.0, floorf((r.size.y - f.cap - 9.0) / 2.0), w, f.cap + 9.0)


func paint(r: Rect2) -> void:
	var f := Ui.face("label")
	var b := _boxes(r)
	var now := _at()
	if b:
		for i in b.size():
			var on := i == now
			var q := b[i] if on else Rect2(b[i].position + Vector2(0, 2), b[i].size - Vector2(0, 2))
			Ui.nine(self, "ticket_mint" if on else "ticket_behind", q)
			if on and has_focus():
				edge(q)
			Ui.text(self, "label", q.position + Vector2(0, floorf((q.size.y - f.cap) / 2.0)), options[i][1], Ui.TEXT if on else Color("#4b4638"), 1, q.size.x)
		return
	var q := _single(r)
	Ui.nine(self, "ticket_mint", q)
	if has_focus():
		edge(q)
	Ui.text(self, "label", q.position + Vector2(0, floorf((q.size.y - f.cap) / 2.0)), Ui.fit("label", options[now][1], q.size.x - 8.0), Ui.TEXT, 1, q.size.x)
	var c := Ui.ORANGE if has_focus() else Ui.MINT
	if now > 0 or round_:
		Ui.piece(self, "arrow_left", Vector2(q.position.x - 8, q.position.y + floorf(q.size.y / 2.0) - 3.0), c)
	if now < options.size() - 1 or round_:
		Ui.piece(self, "arrow_right", Vector2(q.end.x + 4, q.position.y + floorf(q.size.y / 2.0) - 3.0), c)


func spoken() -> String:
	return options[_at()][1] if options else ""


func nudge(d: String) -> bool:
	if d != "left" and d != "right":
		return false
	var i := _at() + (1 if d == "right" else -1)
	i = posmod(i, options.size()) if round_ else clampi(i, 0, options.size() - 1)
	if not _same(options[i][0], value):
		Ui.cue("ui_press")
		set_to(options[i][0])
	return true


func push() -> void:
	Ui.cue("ui_press")
	set_to(options[(_at() + 1) % options.size()][0])


func _gui_input(e: InputEvent) -> void:
	if not (e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed):
		return
	accept_event()
	var b := _boxes(right())
	for i in b.size():
		if b[i].has_point(e.position):
			if not _same(options[i][0], value):
				Ui.cue("ui_press")
				set_to(options[i][0])
			return
	if not b:
		var q := _single(right())
		nudge("left" if e.position.x < q.get_center().x else "right")
