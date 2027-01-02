class_name UiNews
extends Control
## Till roll with something that has just happened on it. It feeds up out of the slot, pushes the one before it higher,
## and is torn off when it has been read. Its lower left corner is the slot.

const MOST := 3

class Strip:
	extends Control
	var text := ""
	var pictures: Array = []
	var warn := false
	## A drawn piece in front of the words: a lamp, a tick. Without one a warning has its "!".
	var mark := ""
	var age := 0.0
	var left := 4.2
	var out := 0.0
	var _ink: UiInk

	func lay(wide: float) -> void:
		_ink = UiInk.lay(text, "label", wide - 14.0 - _before())
		size = Vector2(wide, maxf(_ink.size.y + 15.0, 0.0) + (34.0 if pictures else 0.0))

	## The same line, and more of it has happened.
	func reword(s: String) -> void:
		text = s
		lay(size.x)
		queue_redraw()

	func _before() -> float:
		return 14.0 if warn or mark else 0.0

	func _draw() -> void:
		Ui.paper(self, Rect2(Vector2.ZERO, size), true, false)
		var y := 9.0
		if pictures:
			var x := 7.0
			for p: Variant in pictures:
				var w := 30.0
				Ui.stand(self, p, Rect2(x, y - 2.0, w, 30))
				x += w + 6.0
			y += 33.0
		if mark:
			var s := Ui.size_of(mark)
			Ui.piece(self, mark, Vector2(5.0 + floorf((11.0 - s.x) / 2.0), y - 1.0 + floorf((11.0 - s.y) / 2.0)), Color("#1b5549") if mark == "tick" else Color.WHITE if mark.begins_with("small_lamp") else Ui.RED if warn else Ui.TEXT)
		elif warn:
			# A till's own way of saying something is wrong.
			draw_rect(Rect2(5, y - 1, 11, 11), Ui.RED)
			Ui.text(self, "label", Vector2(5, y), "!", Color.WHITE, 1, 12)
		_ink.draw(self, Vector2(7.0 + _before(), y), Ui.RED if warn else Ui.TEXT)


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	clip_contents = true


## `pictures` are drawn pieces by name, or textures.
func say(text: String, pictures := [], warn := false, secs := 4.2, mark := "") -> void:
	var s := Strip.new()
	s.mouse_filter = MOUSE_FILTER_IGNORE
	s.text = text
	s.pictures = pictures
	s.warn = warn
	s.mark = mark
	s.left = secs
	add_child(s)
	s.lay(size.x)
	while get_child_count() > MOST:
		var old := get_child(0)
		remove_child(old)
		old.queue_free()
	Ui.cue("print_line")
	_place(0.0)


## What has just been said also cost a lamp. True if anything has just been said.
func stamp(mark: String) -> bool:
	if not get_child_count() or (get_child(-1) as Strip).age > 0.05 or (get_child(-1) as Strip).mark:
		return false
	var s: Strip = get_child(-1)
	s.mark = mark
	s.warn = true
	s.lay(size.x)
	s.queue_redraw()
	return true


func forget() -> void:
	for c in get_children():
		remove_child(c)
		c.queue_free()


func refit() -> void:
	for s: Strip in get_children():
		s.lay(size.x)
	_place(0.0)


## How much of the screen above the slot is paper right now.
func high() -> float:
	var h := 0.0
	for s: Strip in get_children():
		h += s.out
	return h


func _process(dt: float) -> void:
	if get_child_count():
		_place(dt)


func _place(dt: float) -> void:
	var y := size.y
	var all := get_children()
	all.reverse()
	for s: Strip in all:
		# A till feeds in jerks, a third of a line at a time.
		s.out = minf(s.size.y, s.out + dt * 260.0) if Ui.motion else s.size.y
		s.left -= dt
		s.age += dt
		if s.left <= 0.0:
			remove_child(s)
			s.queue_free()
			Ui.cue("receipt_tear")
			continue
		y -= floorf(s.out / 4.0) * 4.0 if s.out < s.size.y else s.size.y
		s.position = Vector2(0, y)
