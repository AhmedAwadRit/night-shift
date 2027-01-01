class_name UiUnlocked
extends UiScreen
## Before the catalogue: what can be had from today. Up to four tags on a rail, hung with their backs to you and turned
## over one after another. Whatever is under your hand is printed below: what it is, what it is for.
##
## In: night, items [{kind, id, part, level, name, blurb, sort, price, free}] as Unlocks.of gives them.
## Out: done.
## The action key turns all of them over at once, and after that goes on. Nothing in here has to be read.

const SORTS := {"food": "Food", "shelf": "For the shelves", "shop": "For the shop", "you": "For you"}
const EVERY := 0.16
const TURNS := 0.2

var _tags: Array[Tag] = []
var _slip: UiDay.Slip


func _init() -> void:
	super()
	veil = 0.86


## A photograph where there is one, else the drawn piece, else one of Odete's notes.
static func picture(d: Dictionary) -> Variant:
	match str(d.get("kind", "")):
		"good", "product":
			return "item_" + str(d.id)
		"look":
			return UiPhotos.take("look_%s_%s" % [d.get("part", ""), d.id])
		"upgrade":
			return UiPhotos.take("upgrade_%s_%d" % [d.id, int(d.get("level", 1))])
		"fixture":
			return UiPhotos.fixture(str(d.id))
		"decor":
			return UiPhotos.take("decor_%s" % d.id)
	return "pink"


func build() -> void:
	var r := foot()
	var t: UiTicket = r.add(UiTicket.new("Carry on", act.bind("done")))
	t.key = "act"
	t.role = "strong"
	t.look = "go"
	t.named("go")
	var items: Array = data.get("items", [])
	var w: float = [126.0, 132.0, 142.0][Ui.text_size]
	var gap := 10.0
	var high := 0.0
	var left := floorf((size.x - items.size() * (w + gap) + gap) / 2.0)
	var was := _tags.map(func(q: Tag) -> float: return q.turned)
	_tags.clear()
	for i in items.size():
		var g := Tag.new(items[i], w, data.get("night", 0))
		g.named("t.%d" % i)
		# A little further round each time, unless they have been turned already.
		g.turned = was[i] if i < was.size() else -EVERY * i - 0.25 if Ui.motion else 1e3
		g.told.connect(func(d: Dictionary) -> void: _slip.info = d)
		high = maxf(high, g.size.y)
		_tags.append(g)
	_slip = UiDay.Slip.new()
	var title := UiWords.new("You’ve unlocked:", "head", Ui.LIGHT)
	var head := Ui.face("head").line
	var room := floor_y() - UiDay.Slip.high() + 6.0
	var y := floorf(maxf(8.0, (room - head - high - 30.0) / 2.0))
	add_child(title)
	title.size = title.get_combined_minimum_size()
	title.position = Vector2(floorf((size.x - title.size.x) / 2.0), y)
	var bar := Control.new()
	bar.mouse_filter = MOUSE_FILTER_IGNORE
	bar.position = Vector2(left - 12.0, y + head + 4.0)
	bar.size = Vector2(size.x - left * 2.0 + 24.0, 9)
	bar.draw.connect(func() -> void: Ui.nine(bar, "rail_lip", Rect2(Vector2.ZERO, bar.size)))
	add_child(bar)
	for i in _tags.size():
		_tags[i].size.y = high
		_tags[i].position = Vector2(left + i * (w + gap), y + head + 23.0)
		add_child(_tags[i])
	_slip.size = Vector2(minf(size.x - 40.0, 430.0), UiDay.Slip.high())
	# On a tall screen it keeps to what it is about, and not to the far end.
	var below := y + head + 23.0 + high + 18.0
	_slip.position = Vector2(floorf((size.x - _slip.size.x) / 2.0), room - 1.0 if room - below < 60.0 else below)
	_slip.usual = {"text": "From today you can have these."}
	add_child(_slip)
	move_child(_slip, r.get_index())


func first() -> Control:
	return _tags[0] if _tags else super()


func press(action: String) -> bool:
	if action == "act":
		var waiting := false
		for g in _tags:
			waiting = waiting or g.turned < TURNS
			g.turned = maxf(g.turned, TURNS)
			g.queue_redraw()
		if waiting:
			Ui.cue("ui_page")
		else:
			Ui.cue("ui_press")
			act("done")
		return true
	return super(action)


func back() -> void:
	act("done")


## Beside the tags there is nothing to press.
func _gui_input(_e: InputEvent) -> void:
	pass


class Tag:
	extends BaseButton
	signal told(info: Dictionary)
	var item := {}
	var night := 0
	## Seconds since it began to turn.
	var turned := 0.0
	var _name: UiInk
	var _sort := ""
	var _pic: Variant

	func _init(d: Dictionary, w: float, n: int) -> void:
		item = d
		night = n
		focus_mode = FOCUS_ALL
		Ui.press(self)
		_sort = SORTS.get(d.get("sort", ""), "For the shop")
		_pic = UiUnlocked.picture(d)
		_name = UiInk.lay(str(d.get("name", "")), "strong", w - 18.0, "", 1)
		size = Vector2(w, 24.0 + 66.0 + 8.0 + _name.size.y + 8.0 + Ui.face("tiny").line + 7.0)
		var price: float = d.get("price", 0.0)
		Ui.say(self, "%s. %s" % [d.get("name", ""), _sort], str(d.get("blurb", "")))
		set_meta("info", {"name": d.get("name", ""), "text": d.get("blurb", ""),
			"sum": "%s. %s" % [_sort, "It’s there already, it comes with the job." if d.get("free", false) else Ui.euro(price) + (" each." if str(d.get("kind", "")) in ["good", "product"] else ", if you want it.") if price else "It costs nothing."]})

	func named(id: String) -> void:
		set_meta("spot", id)

	func _ready() -> void:
		focus_entered.connect(func() -> void:
			queue_redraw()
			told.emit(get_meta("info")))
		focus_exited.connect(queue_redraw)
		mouse_entered.connect(func() -> void:
			if not has_focus():
				grab_focus()
				Ui.cue("ui_move"))

	func _process(dt: float) -> void:
		if turned < TURNS:
			var had := turned
			turned += dt
			if had < 0.0 and turned >= 0.0:
				Ui.cue("ui_page")
			queue_redraw()

	func _draw() -> void:
		var k := clampf(turned / TURNS, 0.0, 1.0)
		k = floorf(k * 6.0) / 6.0
		var front := k >= 0.5
		# Seen from the edge half-way round: a tag is thin, but never nothing.
		var w := maxf(4.0, roundf(size.x * absf(k * 2.0 - 1.0)))
		var mine := has_focus()
		var at := Vector2(floorf((size.x - w) / 2.0), -2.0 if mine else 0.0)
		var mid := floorf(size.x / 2.0)
		if mine and w > 60.0:
			var a := at - Vector2(2, 2)
			var b := at + Vector2(w + 2.0, size.y + 2.0)
			draw_colored_polygon([Vector2(a.x, a.y + 8.0), Vector2(a.x + 8.0, a.y), Vector2(b.x - 8.0, a.y), Vector2(b.x, a.y + 8.0), b, Vector2(a.x, b.y)], Ui.ORANGE)
		Ui.nine(self, "tag", Rect2(at, Vector2(maxf(w, 17.0), size.y)) if w >= 17.0 else Rect2(at, Vector2(w, size.y)))
		for x: float in [mid - 1.0, mid + 1.0]:
			draw_rect(Rect2(x, -12.0, 1, at.y + 22.0), Color("#e6d2a4") if x < mid else Color("#8a7443"))
		if w < 60.0:
			return
		draw_set_transform(Vector2(at.x, at.y), 0.0, Vector2(w / size.x, 1.0))
		Ui.piece(self, "tag_ring", Vector2(mid - 5.0, 5))
		if front:
			_front()
		else:
			_stamp()
		draw_set_transform(Vector2.ZERO)

	func _front() -> void:
		var box := Rect2(9, 22, size.x - 18.0, 66)
		draw_rect(box, Color("#8a7443"))
		draw_rect(box.grow(-1.0), Color("#24504c"))
		draw_rect(Rect2(box.position.x + 1.0, box.end.y - 12.0, box.size.x - 2.0, 11), Color("#17393a"))
		Ui.nine(self, "shelf", Rect2(box.position.x + 1.0, box.end.y - 13.0, box.size.x - 2.0, 4))
		var stand := Rect2(box.position.x + 3.0, box.position.y + 2.0, box.size.x - 6.0, box.size.y - 14.0)
		if _pic is String and (_pic as String).begins_with("item_"):
			# The goods are drawn small, for tickets. Twice as large they fill the niche like everything else.
			var s := Ui.size_of(_pic) * 2.0
			var r: Rect2 = Ui.At.AT[_pic][0]
			draw_texture_rect_region(Ui.sheet, Rect2(floorf(stand.get_center().x - s.x / 2.0), stand.end.y - s.y + 2.0, s.x, s.y), r)
		else:
			Ui.stand(self, _pic if _pic else "empty", stand)
		_name.draw(self, Vector2(9, box.end.y + 8.0), Ui.TEXT)
		var y := size.y - Ui.face("tiny").line - 8.0
		Ui.dashes(self, Vector2(9, y - 4.0), size.x - 18.0)
		Ui.text(self, "tiny", Vector2(0, y + 1.0), _sort, Color("#4d4026"), 1, size.x)

	## The back: a rubber stamp that has seen better days.
	func _stamp() -> void:
		var c := Color("#a8483a")
		var box := Rect2(floorf(size.x / 2.0) - 32.0, floorf(size.y / 2.0) - 12.0, 64, 30)
		for q: Rect2 in [Rect2(box.position, Vector2(box.size.x, 2)), Rect2(box.position + Vector2(0, box.size.y - 2.0), Vector2(box.size.x, 2)), Rect2(box.position, Vector2(2, box.size.y)), Rect2(box.position + Vector2(box.size.x - 2.0, 0), Vector2(2, box.size.y))]:
			draw_rect(q, c)
		Ui.text(self, Ui.fitting(["strong", "label", "tiny"], "Night %d" % night, 58.0), Vector2(box.position.x, box.position.y + floorf((30.0 - Ui.face("strong").cap) / 2.0)), "Night %d" % night, c, 1, 64)
