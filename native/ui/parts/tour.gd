class_name UiTour
extends Control
## The first day: Odete walks through the bay of shelving with you, one pink note at a time, each with an arrow at what it
## is about. A note goes when what it asks for has been done, all of it goes with one button, and it comes only once
## (save.taught, "shop-tour"). Whoever goes off on their own is not held back: what has been found is not explained again.
##
## It stands on the day screen and waits while anything lies on top of that.

const KNOWN := "shop-tour"
## Seconds something stays that is only there to be read.
const READS := 5.0
const SAYS := {
	"need": "They’ll want this tonight and there is none. That button gets it. Under it is what you’d be paying for.",
	"lend": "There isn’t enough in the till. Borrow it from me. You’d do the same.",
	"back": "Back to your shelves a moment.",
	"shelf": "This is what’s out on your shelves. Open one.",
	"replace": "That’s one shelf, and what’s on it. [b]Replace[/b] puts something else there. Go on.",
	"fill": "That’s one shelf, and there’s nothing on it. Put something there.",
	"yellow": "Yellow is what somebody will want tonight. Take one of those, or keep what’s there.",
	"keep": "Yellow is what somebody will want tonight. This is one, so keep it. Nothing else here is needed.",
	"white": "Nobody will miss anything from here tonight. Take what you like, or keep what’s there.",
	"sell": "Bought the wrong thing? [b]Sell[/b] pays back all you gave for it, any day. And [b]Undo[/b] takes back whatever you did last.",
	"order": "[b]Order[/b] is where goods come from, in boxes of five. The van brings them when you go in. What you have too much of goes back there too, for a bit less.",
	"fittings": "[b]Fittings[/b]: more shelves, fridges, machines. Have a look.",
	"kit": "[b]Upgrades[/b]: a wider mop, a better floor, more room.",
	"look": "[b]Look[/b]: the walls, the floor, the sign. They tip better when it’s nice.",
	"you": "[b]You[/b]: apron, hair, a hat. And yes, the floor shows the apron and nobody in it. It always has. Leave it be.",
	"money": "That’s your money. Everything comes out of it, the next box of water too.",
	"open": "And that’s the way in. Order first if you’re running low.",
}
const STEPS: Array[String] = ["need", "shelf", "replace", "pick", "sell", "order", "fittings", "kit", "look", "you", "money", "open"]

## Seen, or put aside.
signal over

var note := UiHint.new()
var way := UiWay.new()
var step := ""
var _day: UiDay
var _t := 0.0
## What was already so when this step began has to be read at least.
var _early := false
var _aimed := ""
## They have had a look at the supplier's list.
var _ordered := false


static func wanted(d: Dictionary) -> bool:
	return d.get("tour", true) and not (d.save as Save).taught.has(KNOWN)


func _init(day: UiDay) -> void:
	_day = day
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	note.can_skip = true
	note.key = "aside"
	note.skipped.connect(stop)
	add_child(note)
	add_child(way)


## Enough, or that was all of it.
func stop() -> void:
	if step == "over":
		return
	step = "over"
	note.say("")
	way.visible = false
	if not (_day.data.save as Save).taught.has(KNOWN):
		(_day.data.save as Save).taught.append(KNOWN)
	over.emit()


func going() -> bool:
	return step != "" and step != "over"


func _go(s: String) -> void:
	step = s
	_t = 0.0
	_aimed = ""
	# Nothing is missing: then there is nothing to say about it either.
	_early = _done() and s != "need"


func _process(dt: float) -> void:
	# Nothing of it while there is a card or a letter in front, or something in the air.
	if step == "over" or _day.covered or not _day._built:
		_ordered = _ordered or step == "order"
		return
	if not step:
		_go(STEPS[0])
		if _done():
			_go(STEPS[1])
	visible = not _day.moving()
	if not visible:
		return
	_t += dt
	if _done() and (_t > READS if _early else true):
		var i := STEPS.find(step)
		if i + 1 >= STEPS.size():
			stop()
			return
		_go(STEPS[i + 1])
	_show(dt)


func _done() -> bool:
	match step:
		"need":
			return not _day.sel.is_empty() or _day.tab != "shelves" or not (UiScreen._named(_day, "errands") or UiScreen._named(_day, "borrow"))
		"shelf":
			return not _day.sel.is_empty()
		"replace":
			return _day.sel.get("swap", false)
		"pick":
			return not _day.sel.get("swap", false)
		"sell":
			return _t > READS * 1.6 or _t > 1.0 and _day.sel.is_empty()
		"order":
			return _ordered or _t > READS * 1.8
		"money":
			return _t > READS
		"open":
			return false
	return _day.tab == step and _day.sel.is_empty() and _day.drawer == ""


## {say, at, side, tip}: the words, what they are about, from where the arrow comes (0 above, 1 the right, 2 below), and
## for one from the right how far across it ends.
func _now() -> Dictionary:
	var on_shelf: bool = not _day.sel.is_empty() and _day.sel.uid != UiDay.NOWHERE
	match step:
		"need":
			var get_ := UiScreen._named(_day, "errands") != null
			return {"say": SAYS.need if get_ else SAYS.lend, "at": "errands" if get_ else "borrow", "side": 1, "tip": Vector2(0.55, 0.5)}
		"shelf":
			if _day.tab != "shelves":
				return {"say": SAYS.back, "at": "t.shelves", "side": 2}
			return {"say": SAYS.shelf, "at": _shelf(), "side": 0}
		"replace":
			if not on_shelf:
				return {"say": SAYS.back, "at": "t.shelves", "side": 2} if _day.tab != "shelves" else {"say": SAYS.shelf, "at": _shelf(), "side": 0}
			var b := UiScreen._named(_day, "swap.%d" % _day.sel.index)
			if not b:
				# A machine makes the one thing it makes.
				return {"say": SAYS.back, "at": "t.shelves", "side": 2}
			return {"say": SAYS.replace if (b as UiTicket).look == "ticket" else SAYS.fill, "at": "swap.%d" % _day.sel.index, "side": 2}
		"pick":
			var first := UiDay._first_good(_day._scroll, "p.")
			var keep: UiGood = UiScreen._named(_day, "keep")
			if first and first.look == "need":
				return {"say": SAYS.yellow, "at": str(first.get_meta("spot")), "side": 0}
			if keep and keep.look == "need":
				return {"say": SAYS.keep, "at": "keep", "side": 0}
			return {"say": SAYS.white, "at": str(first.get_meta("spot")) if first else "", "side": 0}
		"sell":
			return {"say": SAYS.sell, "at": "sell" if on_shelf else "undo", "side": 0}
		"order":
			return {"say": SAYS.order, "at": "order" if _day.sel.is_empty() else "back", "side": 0}
		"money":
			return {"say": SAYS.money, "at": "till", "side": 1, "tip": Vector2(0.8, 0.66)}
		"open":
			return {"say": SAYS.open, "at": "open", "side": 0}
	return {"say": SAYS[step], "at": "t." + step, "side": 2}


## The first thing on the list of what is out.
func _shelf() -> String:
	var g := UiDay._first_good(_day._scroll, "s.")
	return str(g.get_meta("spot")) if g else ""


func _show(dt: float) -> void:
	var n := _now()
	note.size.x = [150.0, 176.0, 214.0][Ui.text_size]
	note.say(n.say)
	var c: Control = _day._till if n.at == "till" else UiScreen._named(_day, n.at) if n.at else null
	if c and _aimed != n.at:
		_aimed = n.at
		# Under your hand already, and on the part of the page that can be seen.
		if n.at != "till" and not (n.at as String).begins_with("t.") and n.at != "open" and c.focus_mode == FOCUS_ALL:
			c.grab_focus()
	var box := Rect2()
	if c:
		box = Rect2(c.get_global_rect().position - get_global_rect().position, c.size)
		if _day._scroll and _day._scroll.is_ancestor_of(c):
			var seen := Rect2(_day._scroll.get_global_rect().position - get_global_rect().position, _day._scroll.size)
			if not seen.grow(3.0).encloses(box):
				_day._scroll.ensure_control_visible(c)
			if not seen.has_point(box.get_center()):
				c = null
	# Beside the bay, as high up as what it is about.
	if note.visible and note._gone <= 0.0 and not (note.has_meta("shove") and (note.get_meta("shove") as Tween).is_running()):
		var x := size.x - _day.wide() - 16.0 - note.size.x
		var y := clampf(box.get_center().y - 20.0 if c else 60.0, 8.0, size.y - 36.0 - note.size.y)
		if n.at == "open":
			x = clampf(box.get_center().x - note.size.x / 2.0, 8.0, x)
			y = box.position.y - 24.0 - note.size.y
		note.position = Vector2(maxf(8.0, x), y).round()
		note.set_meta("shove_to", note.position)
	if c and note.there():
		var tip := Vector2(box.get_center().x, box.end.y if n.side == 2 else box.position.y) if n.side != 1 else box.position + box.size * (n.tip as Vector2)
		way.show_at(tip, n.side, Rect2(Vector2.ZERO, size), dt)
	else:
		way.visible = false
