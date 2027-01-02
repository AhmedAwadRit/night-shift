class_name UiNightHud
extends Control
## Everything on the screen while the shop is open. Hand it the night, a way to turn a place in the shop into a place on
## the screen, and what happens as it happens; it draws the rest by itself, every frame.
##
##   hud.open({"night": night, "project": func(p: Vector3) -> Vector2: return camera.unproject_position(p)})
##   coach.say.connect(hud.hint)
##   for e in night.events: hud.hear(e)

## use, sorry and inspect (their tickets were clicked), hand {i}, mop {on}, notes, pause, skip (also for the lesson on the pink note).
signal action_pressed(name: String, data: Dictionary)

const EDGE := 8.0

var night: Night
## A place in the shop (x east, y up, z south, one unit a tile) to a pixel of the viewport.
var project: Callable
## How high somebody's coat reaches, from a Guest. Optional.
var tall: Callable
## The camera is looking at somebody: the news steps aside.
var looking := false
## A sheet lies on top of the counter: everything of the night is put away until it is gone.
var quiet := false
## Seconds until the camera is back from a close-up. What is said finds its place again once it stands still.
var _coming := 0.0
## need_icons, hints: true or false. keys: "always", "learn" (gone once used a few times) or "never".
var settings := {"need_icons": true, "hints": true, "keys": "learn"}

var board := UiBoard.new()
var gain := UiGain.new()
var till := UiTill.new()
var news := UiNews.new()
var streak := UiStreak.new()
var hands := UiHands.new()
var prompt := UiPrompt.new()
var speech := UiSpeech.new()
var pays := UiPays.new()
var pink := UiHint.new()
var keys := UiRail.new()
var look := UiLook.new()
var way := UiWay.new()
var bulbs := UiBulbs.new()
var under := UiUnder.new()
var rings := UiRinging.new()
## What the pointer is on, as the night knows it, or null.
var hover: Variant = null
## What Odete is talking about, and whether that can be put aside: see Coach.
var lesson := {"mark": {}, "skip": false}

var _strip := Control.new()
var _lip := Control.new()
var _used: Dictionary[String, int] = {}
var _tips: Array[Dictionary] = []
## Who has just missed the bus: how many, for how much, and for how long another one still belongs to them.
var _taxis := {"n": 0, "sum": 0.0, "t": 0.0}
var _keys_was := ""
var _mopping := false
var _met := ""
var _cry := UiSlip.new()
## Seconds somebody's cry is still up while nothing else of the night is.
var _alone := 0.0
var _cry_at := Vector3.ZERO


func _init() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	theme = Ui.theme()
	for c: Control in [_strip, _lip]:
		c.mouse_filter = MOUSE_FILTER_IGNORE
	_strip.draw.connect(func() -> void: Ui.nine(_strip, "rail_back", Rect2(0, 0, _strip.size.x, 5)))
	_lip.draw.connect(func() -> void: Ui.nine(_lip, "rail_lip", Rect2(Vector2.ZERO, _lip.size)))
	for r: UiRail in [hands, keys]:
		r.bare_strip()
	for c: Control in [speech, pays, rings, way, gain, board, bulbs, _strip, hands, streak, keys, _lip, prompt, news, pink, till, look, under, _cry]:
		add_child(c)
	prompt.used.connect(func(key: String) -> void: act("use" if key == "act" else key))
	hands.picked.connect(func(i: int) -> void: act("hand", {"i": i}))
	pink.skipped.connect(func() -> void: act("skip"))


func _ready() -> void:
	resized.connect(refit)
	Ui.bus.changed.connect(refit)
	refit()


func act(name_: String, d := {}) -> void:
	action_pressed.emit(name_, d)


func open(d: Dictionary) -> void:
	night = d.night
	project = d.project
	tall = d.get("tall", Callable())
	settings.merge(d.get("settings", {}), true)
	pays.project = _spot
	news.forget()
	speech.forget()
	pays.forget()
	pink.say("")
	look.visible = false
	look.about = ""
	_hush()
	under.visible = false
	rings.visible = false
	if night.danger:
		bulbs.put(night.danger.lamps, night.danger.candles)
	hover = null
	lesson = {"mark": {}, "skip": false}
	_tips.clear()
	_taxis = {"n": 0, "sum": 0.0, "t": 0.0}
	_used.clear()
	till.hold(night.save.money, true)
	board.refresh(night, true)
	refit()


## New settings, by themselves.
func refresh(d: Dictionary) -> void:
	settings.merge(d.get("settings", {}), true)
	_keys_was = ""


# ------------------------------------------------------------- where everything goes

## The part of a very wide screen everything keeps to, so that nobody has to look from one end of a table to the other.
func _wide() -> Rect2:
	var w := minf(size.x, size.y * 2.0)
	return Rect2(floorf((size.x - w) / 2.0), 0, w, size.y)


func refit() -> void:
	if not is_inside_tree():
		return
	var a := _wide()
	board.position = Vector2(a.position.x + EDGE, 6)
	board.refit()
	bulbs.position = Vector2(board.position.x + board.size.x + 3.0, 6)
	till.refit()
	till.position = Vector2(a.end.x - till.size.x - EDGE, size.y - till.size.y + 3.0)
	var s := till.slot()
	news.size = Vector2(s.size.x, till.position.y - 60.0)
	news.position = Vector2(till.position.x + s.position.x, till.position.y + s.position.y + 1.0 - news.size.y)
	news.refit()
	pink.size.x = maxf(till.size.x + 6.0, [138.0, 160.0, 190.0][Ui.text_size])
	pink.lay()
	streak.lay()
	_strip.position = Vector2(0, size.y - 13)
	_strip.size = Vector2(size.x, 5)
	_lip.position = Vector2(0, size.y - 9)
	_lip.size = Vector2(size.x, 9)
	_strip.queue_redraw()
	_lip.queue_redraw()
	speech.area = Rect2(4, 4, size.x - 8.0, size.y - 60.0)
	speech.relay()
	_keys_was = ""
	hands._was = "again"


## The camera is on its way back from a close-up.
func come_back() -> void:
	_coming = 0.35


## From the shop to interface pixels.
func _spot(p: Vector3) -> Vector2:
	var k := get_global_transform_with_canvas().get_scale().x
	return (project.call(p) as Vector2) / (k if k else 1.0)


func _process(dt: float) -> void:
	if not night or not is_visible_in_tree():
		return
	if _alone > 0.0:
		_cries(dt)
		return
	var n := night
	board.refresh(n)
	bulbs.visible = n.danger != null and not quiet
	if bulbs.visible:
		bulbs.refresh(n.danger.lamps, dt, n.danger.candles)
	till.hold(n.save.money)
	till.idle("NIGHT %d  %s" % [n.save.night, Ui.clock(n.clock)])
	streak.hold(n.streak)
	hands.refresh(n)
	news.visible = not looking and not quiet
	streak.visible = (streak._n > 0 or streak._gone > 0.0) and not quiet
	hands.visible = hands.get_child_count() > 0 and not quiet
	for c: Control in [board, till, keys, speech, pays]:
		c.visible = not quiet
	gain.modulate.a = 0.0 if quiet else 1.0
	gain.position = board.position + Vector2(board.size.x - gain.size.x - 6.0, board.size.y - 4.0)
	pink.modulate.a = 0.0 if quiet else 1.0
	if quiet:
		prompt.visible = false
		look.visible = false
		way.visible = false
		under.visible = false
		rings.visible = false
		return
	hands.size = hands.get_combined_minimum_size()
	hands.position = Vector2(_wide().position.x + 2.0, size.y - hands.size.y)
	_keys(n)
	keys.size = keys.get_combined_minimum_size()
	streak.position = Vector2(till.position.x - streak.size.x - 6.0, size.y - 9.0 + 4.0 - streak.size.y) if not (streak.has_meta("shove") and (streak.get_meta("shove") as Tween).is_running()) else streak.position
	streak.set_meta("shove_to", Vector2(till.position.x - streak.size.x - 6.0, size.y - 5.0 - streak.size.y))
	var from := hands.position.x + hands.size.x if hands.visible else _wide().position.x + 2.0
	var to := streak.position.x if streak.visible else till.position.x
	keys.position = Vector2(clampf(floorf((from + to - keys.size.x) / 2.0), from, maxf(from, to - keys.size.x)), size.y - keys.size.y)
	if pink.visible and pink._gone <= 0.0 and not (pink.has_meta("shove") and (pink.get_meta("shove") as Tween).is_running()):
		pink.position = Vector2(till.position.x + till.size.x - pink.size.x + 2.0, till.position.y + 4.0 - pink.size.y - news.high()).round()
		pink.set_meta("shove_to", pink.position)
	for i in range(_tips.size() - 1, -1, -1):
		_tips[i].t -= dt
		if _tips[i].t <= 0.0:
			till.ring(_tips[i].what, _tips[i].sum)
			_tips.remove_at(i)
	_taxis.t -= dt
	if _coming > 0.0:
		_coming -= dt
		speech.visible = false
		if _coming <= 0.0:
			speech.forget()
	var keep: Array = []
	var who := _people(n, keep)
	_things(n, keep)
	_card(n, keep, dt)
	var all := Rect2(4, 4, size.x - 8.0, size.y - 60.0)
	if n.house and n.house.ringing:
		rings.show_at(_spot(Vector3(n.phone()[0] + 0.1, 1.3, n.phone()[1] + 0.04)), all, dt)
		keep.append([rings.rect(), 12.0])
	else:
		rings.visible = false
	# Never before her words are there, and never longer than they are.
	if lesson.mark and pink.there():
		way.show_at(_spot(lesson.mark.at), int(lesson.mark.side), all, dt)
	else:
		way.visible = false
	# A thank-you, what can be taken next and what it cost go up at the same moment and in the same place.
	for r in pays.rects():
		keep.append([r, 16.0])
	var right_below := n.lodger != null and n.lodger.state == "under" and n.phase != "doom"
	# For these two seconds nothing else is to be read.
	for c: Control in [speech, pays]:
		c.modulate.a = 0.0 if right_below else 1.0
	if right_below:
		look.visible = false
		way.visible = false
		rings.visible = false
		under.text = _word("lodger", "under")
		under.show_at(n.lodger.x, n.lodger.z, Vector3(n.clerk.x, 1.9, n.clerk.z), n.lodger.t / Lodger.REACH, _spot, all, dt)
	else:
		under.visible = false
	if right_below:
		prompt.visible = false
	else:
		_deeds(n, UiPrompt.describe(n))
	if prompt.visible:
		keep.append([Rect2(prompt.position, prompt.size).grow(3.0), 9.0])
	speech.keep = keep
	speech.icons = settings.need_icons
	speech.refresh(who, dt)


## The line of keys at the bottom: what they would do with the thing in the brackets, and what would tell more about it.
func _deeds(n: Night, o: Dictionary) -> void:
	var t: Variant = n.clerk.target
	if t != null and not n.frozen and n.phase != "over" and not look.visible and _asks(n, t) and UiLook.describe(n, t):
		if not o:
			o = {"text": "", "more": []}
		o.more.append({"text": UiLook.verb(t), "key": "inspect"})
	prompt.take(o)
	var a := _wide()
	if UiKeys.device == "touch":
		# By the thumb.
		prompt.show_for(till.position.x - 6.0 - prompt.size.x / 2.0, size.y - 46.0, Rect2(4, 4, size.x - 8.0, size.y - 8.0))
		return
	# Between what is in the hands and the till, or over the hands if that is too narrow.
	var from := hands.position.x + hands.size.x + 4.0 if hands.visible else a.position.x + 4.0
	var to := (pink.position.x if pink.visible and pink._gone <= 0.0 else till.position.x) - 4.0
	var foot := size.y - 30.0
	# What is counted beside the till reaches up to here.
	if streak.visible and streak.get_meta("shove_to", streak.position).y < foot:
		foot = streak.get_meta("shove_to", streak.position).y - 3.0
	if prompt.size.x > to - from:
		from = a.position.x + 4.0
		if hands.visible:
			foot = minf(foot, hands.position.y - 4.0)
	prompt.show_for(a.get_center().x, foot, Rect2(from, 4, maxf(1.0, to - from), size.y - 8.0))


## Whether to say which key looks closer: always at a shelf or a machine, and at anything else until it has been used a
## few times, on whichever night that is.
func _asks(n: Night, t: Dictionary) -> bool:
	return UiKeys.device == "touch" or settings.keys == "always" or settings.keys != "never" and (t.kind == "slot" or not n.save.taught.has("inspect"))


## What is being inspected: what the pointer is on, or else what is in the brackets.
func _subject(n: Night) -> Variant:
	var on: bool = hover != null and UiKeys.device == "keys" and not (hover.has("guest") and hover.guest.state in ["gone", "riding"])
	return hover if on and not n.clerk.path else n.clerk.target


## The inspect key: up with the card, or down with it. True if there is something to be read now.
func inspect() -> bool:
	if not night or quiet or looking or night.frozen:
		return false
	var t: Variant = _subject(night)
	if look.visible and look.about in [UiLook.id_of(t), UiLook.id_of(night.clerk.target)]:
		look.away()
		return false
	if not UiLook.describe(night, t):
		t = night.clerk.target
	var d := UiLook.describe(night, t)
	if not d:
		return false
	look.visible = false
	look.about = UiLook.id_of(t)
	_hang(d, t, 0.0)
	return true


func _card(n: Night, keep: Array, dt: float) -> void:
	if not look.about:
		look.visible = false
		return
	if n.frozen or looking or n.phase == "over":
		look.away()
		return
	var d := {}
	var on: Variant = null
	for t: Variant in [n.clerk.target, _subject(n)]:
		if UiLook.id_of(t) == look.about:
			d = UiLook.describe(n, t)
			on = t
			break
	_hang(d, on, dt)
	if look.visible:
		keep.append([look.rect().grow(2.0), 14.0])


func _hang(d: Dictionary, t: Variant, dt: float) -> void:
	var foot := till.position.y - news.high()
	if pink.visible and pink._gone <= 0.0:
		foot = minf(foot, pink.position.y)
	var off := Rect2()
	if t != null:
		var p := night.where(t)
		off = _body(p[0], p[1], 1.5)
	look.show_for(d, look.about, _wide().end.x - EDGE, size.y * 0.26, foot, off, dt)


# ------------------------------------------------------------- who is speaking, and what has to stay clear

## A box round somebody standing at x, z and `h` high, and the same upside down in the floor.
func _body(x: float, z: float, h: float, up := 1.0) -> Rect2:
	var a := _spot(Vector3(x, 0, z))
	var b := _spot(Vector3(x, h * up, z))
	var w := absf(_spot(Vector3(x + 0.3, 0, z)).x - _spot(Vector3(x - 0.3, 0, z)).x)
	return Rect2(minf(a.x, b.x) - w / 2.0, minf(a.y, b.y), maxf(w, absf(a.x - b.x) + w), absf(a.y - b.y))


## Everybody in the shop, with what of them has to stay clear.
func _people(n: Night, keep: Array) -> Array[Dictionary]:
	var who: Array[Dictionary] = []
	for g in n.guests:
		if g.state == "riding" or g.state == "gone":
			continue
		var h: float = tall.call(g) if tall.is_valid() else 1.72
		var body := _body(g.x, g.z, h)
		keep.append([body, 4.0])
		# Whoever is spoken over may well be speaking too: heads before anything else.
		keep.append([Rect2(body.position, Vector2(body.size.x, body.size.y * 0.4)), 14.0])
		keep.append([_body(g.x, g.z, h, -1.0), 7.0 if g.state == "waiting" or g.state == "stranded" else 3.0])
		who.append({"guest": g, "head": _spot(Vector3(g.x, h + 0.03, g.z)), "body": body})
	keep.append([_body(n.clerk.x, n.clerk.z, 1.7), 1.6])
	return who


## The counter, the door, and the rest of what is on the screen.
func _things(n: Night, keep: Array) -> void:
	for i in n.dm.counter:
		var r := Rect2(_spot(Vector3(1.0, 1.0, 1.0 + i)), Vector2.ZERO)
		for q: Vector2 in [Vector2(2, 2 + i), Vector2(2, 1 + i), Vector2(1, 2 + i)]:
			r = r.expand(_spot(Vector3(q.x, 1.0, q.y)))
		keep.append([r.grow(-minf(r.size.x, r.size.y) * 0.12), 2.0])
	var door := Rect2(_spot(Vector3(Shop.DOOR.x - 0.8, 0, 0)), Vector2.ZERO)
	for q: Vector2 in [Vector2(0.8, 0), Vector2(-0.8, 2.1), Vector2(0.8, 2.1)]:
		door = door.expand(_spot(Vector3(Shop.DOOR.x + q.x, q.y, 0)))
	keep.append([door, 1.2])
	for c: Control in [board, bulbs, till, pink]:
		if c.visible:
			keep.append([Rect2(c.position, c.size).grow(3.0), 9.0])
	var h := news.high()
	if h:
		keep.append([Rect2(news.position.x, news.position.y + news.size.y - h, news.size.x, h), 9.0])


# ------------------------------------------------------------- the keys in the rail

## What the bell would do: hurry the next bus along, or shut up shop at dawn. Nothing if it would do nothing.
static func skippable(n: Night, taught := false) -> String:
	if taught:
		# The key belongs to the pink note for now.
		return ""
	if n.phase == "prep":
		return "Order and arrange"
	if n.phase == "dawn":
		return "Close up now"
	return ("Next, please" if n.visits else "Next bus, please") if n.quiet() and n.save.taught.has("basics") else ""


func _wants(action: String) -> bool:
	if UiKeys.device == "touch" or settings.keys == "always":
		return true
	if settings.keys == "never":
		return false
	return night.save.night <= 3 and _used.get(action, 0) < 3


func _keys(n: Night) -> void:
	var touch := UiKeys.device == "touch"
	var skip := skippable(n, lesson.skip)
	var show_: Array[String] = []
	if skip:
		show_.append("skip")
	for a: String in ["mop", "notes", "pause"]:
		if _wants(a):
			show_.append(a)
	var room := floorf((streak.position.x if streak.visible else till.position.x) - (hands.position.x + hands.size.x if hands.visible else 2.0))
	var key := "%s|%s|%s|%d|%s|%d" % [",".join(show_), skip, UiKeys.device, Ui.text_size, _mopping, room]
	if key == _keys_was:
		return
	_keys_was = key
	for c in keys.get_children():
		keys.remove_child(c)
		c.queue_free()
	for a in show_:
		var t := UiTicket.new({"skip": skip, "mop": "Mop", "notes": "Notes" if touch else "Odete’s notes", "pause": "Pause"}[a])
		t.focus_mode = FOCUS_NONE
		t.role = "label"
		if touch:
			t.picture = {"mop": "small_mop", "notes": "small_book", "pause": "small_pause"}.get(a)
			t.least = 44.0
		else:
			t.key = a
		if a == "mop" and _mopping:
			t.look = "mint"
		t.pressed.connect(func() -> void:
			if a == "mop":
				_mopping = not _mopping
				act("mop", {"on": _mopping})
			else:
				act(a))
		keys.add(t)
	while keys.get_child_count() > 1 and keys.get_combined_minimum_size().x > room:
		var last := keys.get_child(-1)
		keys.remove_child(last)
		last.queue_free()


func _unhandled_input(e: InputEvent) -> void:
	# Only counting: the game itself listens to these.
	if night and not e.is_echo():
		var a := UiKeys.meaning(e, ["mop", "notes", "pause"] as Array[String])
		if a:
			_used[a] = _used.get(a, 0) + 1


# ------------------------------------------------------------- what just happened

## One instruction at a time, or nothing.
func hint(s: String) -> void:
	pink.say(s if settings.hints else "")


## Every frame, from the coach: where the arrow goes, and whether the key puts the note aside.
func teach(mark: Dictionary, skip: bool) -> void:
	lesson.mark = mark if settings.hints else {}
	lesson.skip = skip
	pink.can_skip = skip


func tell(text: String, pictures := [], warn := false, secs := 4.2, mark := "") -> void:
	if text:
		news.say(text, pictures, warn, secs, mark)


## The short words for something that happened, or nothing.
func _word(about: String, which := "") -> String:
	var w: Variant = Data.NOTICES.get(about, "")
	return str(w.get(which, "")) if w is Dictionary else str(w)


## Somebody cries out while the camera is on them and the whole rest of the display is put away. `at` is over their head.
func cry(text: String, at: Vector3) -> void:
	if not visible or _alone > 0.0:
		visible = true
		for c: Control in get_children():
			c.visible = c == _cry
	_alone = clampf(0.9 + text.length() * 0.05, 1.4, 4.0)
	_cry_at = at
	_cry.visible = true
	_cry.say(text, "upset", "", false)
	_cries(0.0)


func _cries(dt: float) -> void:
	var at := _spot(_cry_at)
	_cry.position = (at - Vector2(_cry.size.x / 2.0, _cry.size.y + 9.0)).clamp(Vector2(4, 4), (size - _cry.size - Vector2(4, 4)).max(Vector2(4, 4))).round()
	_alone -= dt
	if _alone <= 0.0:
		_hush()
		visible = false


func _hush() -> void:
	_alone = 0.0
	_cry.visible = false
	_strip.visible = true
	_lip.visible = true


func _face(species: String) -> Variant:
	return UiPhotos.or_piece("face_" + species, "nobody_face")


## Straight from night.events.
func hear(e: Dictionary) -> void:
	match e.e:
		"talk":
			speech.again(e.g)
		"hail", "bell":
			speech.nudge(e.g)
		"broke":
			tell(Data.NOTICES.broke, [], true, 2.5)
		"strand":
			# They want the money for a taxi. By the old rules there is no fee, and they stay.
			var fee: float = e.get("fee", 0.0)
			if fee:
				# Whoever got off together has missed it together: one bill for all of them.
				if _taxis.t <= 0.0:
					_taxis = {"n": 0, "sum": 0.0, "t": 2.0}
				_taxis.n += 1
				_taxis.sum += fee
				var said := "%s. Taxi: %s." % [_word("lamp", "missed") if _taxis.n == 1 else _word("lamp", "missed_all") % _taxis.n, Ui.euro(_taxis.sum)]
				till.ring("TAXI", -_taxis.sum)
				if _taxis.n == 1:
					pays.pay(Vector3(e.g.x, 1.5, e.g.z), -fee, "", 0.5, "taxi")
					tell(said, [], true)
					_taxis.says = news.get_child(-1)
				else:
					pays.more("taxi", -fee)
					if is_instance_valid(_taxis.says):
						_taxis.says.reword(said)
			else:
				tell(Data.NOTICES.strand, [], true)
		"walkout":
			tell(Data.NOTICES.walkout, [], true)
		"put-off":
			tell(Data.NOTICES["put-off"], [], true)
		"restock":
			pays.pay(Vector3(e.ref.x, 1.3, e.ref.z), -e.cost)
			till.ring("STOCK", -e.cost)
		"serve":
			var g: Guest = e.g
			var at := Vector3(1.7, 1.25, Shop.spot_z(g.spot, night.dm)) if g.spot >= 0 else Vector3(g.x, 1.25, g.z)
			pays.pay(at, e.price, "+%s tip" % Ui.euro(e.tip) if e.tip else "", 1.0)
			till.ring(Data.PRODUCTS[e.id].name, e.price)
			if e.tip:
				_tips.append({"what": "TIP", "sum": e.tip, "t": 0.9})
		"earned":
			gain.show_gain(e.secs, _word("earned", e.why))
			board.glad()
		"refuse":
			if e.get("free", false):
				tell(Data.NOTICES.free, [], false, 4.0, "small_lamp_full")
		"candle":
			tell(str(Data.NOTICES.candle) % _word("lamp", e.why), [], true, 3.6, "small_lamp_dim")
		"lamp":
			var i := UiBulbs.changed(e.lamps, e.was)
			var mark: String = "small_" + UiBulbs.SHAPES[UiBulbs.state(e.lamps, i)]
			if e.lamps > e.was:
				tell(_word("lamp", e.why), [], false, 3.0, mark)
			elif not news.stamp(mark):
				tell(_word("lamp", e.why), [], true, 3.6, mark)
		"lodger":
			if e.what != "under" and e.what != "takes":
				tell(_word("lodger", e.what), [], e.what != "gone", 3.4, "tick" if e.what == "gone" else "")
		"inspect":
			pays.note(Vector3(e.x, 0.6, e.z), _word("inspect", "ok" if e.ok else "bad"), 1 if e.ok else -1)
		"inspected":
			if e.pay:
				pays.pay(Vector3(e.g.x, 1.5, e.g.z), e.pay)
				till.ring("INSPECTION", e.pay)
			tell(_word("inspected", "bad" if e.bad else "clean").replace("{bad}", str(e.bad)).replace("{of}", str(e.of)), [], e.bad > 0, 4.6, "" if e.bad else "tick")
		"change":
			if e.short > 0.0:
				tell(_word("change", "short").replace("{sum}", Ui.euro(e.short)), [], true, 3.4)
			elif e.over > 0.0:
				tell(_word("change", "over").replace("{sum}", Ui.euro(e.over)), [], true, 3.4)
		"unpaid":
			tell(_word("change", "unpaid"), [], true)
		"rule":
			tell(Data.HOUSE[e.id].broke if Data.HOUSE.has(e.id) else _word("rule"), [], true, 5.0)
		"kept":
			tell(_word("kept"), [], false, 2.8, "tick")
		"fault":
			var two: Array = (Data.NOTICES.get("fault", {}) as Dictionary).get(e.kind, ["", ""])
			tell(two[0 if e.on else 1], [], e.on, 4.6 if e.on else 2.6, "small_spanner" if e.on else "tick")
		"spoilt":
			pays.note(Vector3(e.ref.x, 1.2, e.ref.z), _word("spoilt"), -1)
		"sorry":
			if e.right:
				pays.note(Vector3(1.7, 1.25, Shop.spot_z(e.g.spot, night.dm)) if e.g.spot >= 0 else Vector3(e.g.x, 1.25, e.g.z), "Not in stock")
			else:
				tell("There is some in the shop", [], true, 3.4)
		"basket-full":
			tell("It only holds three", [], true, 2.6, "small_basket")
		"half":
			pays.note(Vector3(1.7, 1.25, Shop.spot_z(e.g.spot, night.dm)) if e.g.spot >= 0 else Vector3(e.g.x, 1.25, e.g.z), _word("half"))
		"wind":
			if e.turns:
				pays.note(Vector3(e.g.x, 1.2, e.g.z), "%d of %d" % [e.turns, Quirks.TURNS], int(e.turns >= Quirks.TURNS))
		"phone":
			rings.ring()
		"glass":
			if e.on:
				pays.note(Vector3(night.dm.w * 0.62, 1.5, 0.0), "Tap, tap")
		"impulse":
			pays.pay(Vector3(e.ref.x, 1.2, e.ref.z), e.price)
			till.ring(Data.PRODUCTS[e.id].name, e.price)
		"coin":
			pays.pay(Vector3(e.x, 1.5, e.z), e.amount)
			till.ring("COINS", e.amount)
		"met":
			_met = e.species
		"learned":
			var item := "item_" + Data.SPECIES[e.species].wants[e.need].item
			if _met:
				tell(Data.NOTICES.met, [_face(_met), item], false, 3.6)
			else:
				tell(Data.NOTICES.learned, [item], false, 2.6)
			_met = ""
		"trust":
			if e.level <= 2:
				var words: Array = Data.NOTICES.trust["many" if e.species == "pigeons" else "one"]
				tell(words[e.level - 1].replace("{name}", Data.SPECIES[e.species].name.to_lower()), [_face(e.species)], false, 4.0)
