class_name UiSettings
extends UiScreen
## Settings, and the same thing with the shop standing still behind it: the pause.
##
## In: values (whatever is not as in USUAL), where: "night", "day" or "title", sizes: [["1920x1080", "1920 × 1080"], ...]
## for the window, without: names of rows this machine has no use for, start_over: whether there is a shop to clear.
## Out: set {what, value} with every change, keys {bound} when a key was changed, notes (Odete's, to read again), leave,
## start_over, back.
##
## What belongs to the interface itself (text_size, plain_hand, colours, motion, flicker) is changed at once. Call
## UiSettings.apply(values) when the game starts, and UiKeys.restore() with the last keys.

const USUAL := {
	"master": 0.8, "music": 0.7, "sfx": 0.9, "voices": 0.8, "ambience": 0.7, "interface": 0.8,
	"detail": 400, "window": "window", "size": "1280x720", "vsync": true,
	"relaxed": false, "need_icons": true, "hints": true, "knows": false, "keys": "learn", "text_size": 0, "plain_hand": false, "colours": "",
	"smaller": 0, "flicker": true, "shake": true, "motion": true,
	# hold the key to mop, or press it once for on and once for off ("toggle")
	"mop": "hold",
	# 0 to 2, or "auto" for whatever this machine can keep up with
	"quality": "auto",
}
const TABS: Array[Array] = [["sound", "Sound"], ["picture", "Picture"], ["easier", "Easier"], ["keys", "Keys"]]
const NIGHT_KEYS: Array[String] = ["up", "left", "down", "right", "act", "mop", "cycle", "sorry", "inspect", "skip", "notes", "pause"]
const DAY_KEYS: Array[String] = ["carry", "turn", "next", "prev", "open", "aside"]

var tab := "sound"
var _sure := false
var _scroll: UiBay.List
var _top := 0
var _taken := ""


static func apply(v: Dictionary) -> void:
	Ui.text_size = int(v.get("text_size", 0))
	Ui.plain_hand = v.get("plain_hand", false)
	Ui.colours = v.get("colours", "")
	Ui.motion = v.get("motion", true)
	Ui.flicker = v.get("flicker", true)


func _init() -> void:
	super()
	veil = 0.66


func open(d: Dictionary) -> void:
	tab = d.get("tab", "sound")
	_sure = false
	_top = 0
	_taken = ""
	super(d)


func get_value(what: String) -> Variant:
	return (data.get("values", {}) as Dictionary).get(what, USUAL.get(what, false))


func _change(what: String, v: Variant) -> void:
	if not data.has("values"):
		data.values = {}
	data.values[what] = v
	act("set", {"what": what, "value": v})
	match what:
		"text_size":
			Ui.text_size = v
		"plain_hand":
			Ui.plain_hand = v
		"colours":
			Ui.colours = v
		"motion":
			Ui.motion = v
		"flicker":
			Ui.flicker = v


## The rows of one page.
func _rows(page: String) -> Array[UiRow]:
	var out: Array[UiRow] = []
	match page:
		"sound":
			for q: Array in [["master", "Everything"], ["music", "Music"], ["sfx", "Sounds"], ["voices", "Voices"], ["ambience", "Rain and hum"], ["interface", "Tickets and paper"]]:
				out.append(UiSlide.new(q[1]).named(q[0]))
		"picture":
			out.append(UiChoice.new("Picture", null, [[300, "Chunky"], [400, "Normal"], [540, "Fine"]]).named("detail"))
			out.append(UiChoice.new("Window", null, [["window", "In a window"], ["borderless", "No frame"], ["full", "Full screen"]]).named("window"))
			if data.get("sizes") and get_value("window") == "window":
				out.append(UiChoice.new("Window size", null, data.sizes).named("size"))
			out.append(UiChoice.new("Light and shadow", null, [["auto", "Automatic"], [2, "Full"], [1, "Less"], [0, "Least"]], "Less is quicker").named("quality"))
			out.append(UiFlip.new("V-sync", null, "Keeps the picture from tearing").named("vsync"))
			out.append(UiFlip.new("Flickering lamps").named("flicker"))
			out.append(UiFlip.new("Camera shake").named("shake"))
			out.append(UiFlip.new("Moving paper", null, "Off: notes and receipts are simply there").named("motion"))
			out.append(UiChoice.new("Everything on the screen", null, [[0, "Large"], [1, "Smaller"]]).named("smaller"))
		"easier":
			out.append(UiFlip.new("Patient drivers", null, "Buses wait half as long again").named("relaxed"))
			out.append(UiChoice.new("Mopping", null, [["hold", "Hold the key"], ["toggle", "Press once"]]).named("mop"))
			out.append(UiFlip.new("Pictures in speech", null, "Shows what kind of thing they’re after").named("need_icons"))
			out.append(UiFlip.new("Odete’s hints", null, "Pink notes on the till while you work").named("hints"))
			out.append(UiFlip.new("Show me the ropes again", null, "Odete’s first evening with you, from the start").named("ropes"))
			out.append(UiChoice.new("Keys on the counter", null, [["learn", "Until I know them"], ["always", "Always"], ["never", "Never"]]).named("keys"))
			out.append(UiChoice.new("Bigger lettering", null, [[0, "Off"], [1, "Bigger"], [2, "Biggest"]]).named("text_size"))
			out.append(UiFlip.new("Plain letters", null, "Smooth print for talk and Odete’s notes").named("plain_hand"))
			out.append(UiFlip.new("Red and green apart", null, "Blue in place of green").named("colours"))
	var without: Array = data.get("without", [])
	out = out.filter(func(r: UiRow) -> bool: return not without.has(r.get_meta("spot")))
	for r in out:
		var what: String = r.get_meta("spot")
		if what == "colours":
			r.value = get_value(what) != ""
			r.changed.connect(func(v: Variant) -> void: _change(what, "blue" if v else ""))
			continue
		r.value = get_value(what)
		r.changed.connect(func(v: Variant) -> void:
			_change(what, v)
			if what == "window":
				_make())
	return out


func build() -> void:
	var w: float = [372.0, 420.0, 470.0][Ui.text_size]
	var x := clampf(floorf((size.x - w) * 0.16), 8.0, 24.0)
	var night: bool = data.get("where", "title") == "night"
	var bay := UiBay.new()
	add_child(bay)
	bay.pad = Vector4(8, 8, 5, 4)
	var tabs := UiRail.new()
	tabs.gap = 4.0
	add_child(tabs)
	for t in TABS:
		var k: UiTicket = tabs.add(UiTicket.new(t[1], _go.bind(t[0])))
		k.toggle_mode = true
		k.button_pressed = tab == t[0]
		k.stays = true
		k.role = "strong"
		k.sound = ""
		k.named("t." + t[0])
	tabs.position = Vector2(x, 26)
	tabs.size = Vector2(w, tabs.get_combined_minimum_size().y)
	var head := UiWords.new("Paused" if night else "Settings", "head", Ui.LIGHT)
	add_child(head)
	head.position = Vector2(x + 3.0, 7)
	bay.position = Vector2(x, tabs.position.y + tabs.size.y - 4.0)
	bay.size = Vector2(w, floor_y() - bay.position.y - 2.0)
	_scroll = UiBay.List.new(2)
	_scroll.get_v_scroll_bar().value_changed.connect(func(v: float) -> void: _top = int(v))
	bay.add_child(_scroll)
	var list := _scroll.rows
	if tab == "keys":
		_key_rows(list, w)
	else:
		for r in _rows(tab):
			list.add_child(r)
		var c := Caps.new()
		list.add_child(c)
	_foot(night)
	_scroll.set_deferred("scroll_vertical", _top)


func _key_rows(list: VBoxContainer, w: float) -> void:
	var say := UiWords.new("%s had that, and has nothing now." % UiKeys.NAMES.get(_taken, _taken) if _taken else "Two keys and two buttons each. Press one, then whatever it should be. Delete takes it away.", "small",
		Ui.RED_LIGHT if _taken else Ui.MINT, w - 66.0)
	say.size_flags_horizontal = SIZE_EXPAND_FILL
	list.add_child(say)
	for part: Array in [["At night", NIGHT_KEYS], ["By day", DAY_KEYS]]:
		var t := UiWords.new(part[0], "strong", Ui.LIGHT)
		t.lead = 5.0
		list.add_child(t)
		for a: String in part[1]:
			var b := UiBind.new(a)
			b.named("k." + a)
			b.bound.connect(func(_a: String, from: String) -> void:
				_taken = from
				act("keys", {"bound": UiKeys.dump()})
				_make())
			list.add_child(b)
	var r := UiRail.new()
	list.add_child(r)
	var t: UiTicket = r.add(UiTicket.new("As they were at first", func() -> void:
		UiKeys.reset()
		_taken = ""
		Ui.cue("receipt_tear")
		act("keys", {"bound": {}})
		_make()))
	t.named("k.reset")


func _foot(night: bool) -> void:
	var where: String = data.get("where", "title")
	var r := foot()
	r.align = 0
	r.side = 14.0
	var b: UiTicket = r.add(UiTicket.new("Back to the counter" if night else "Done", back))
	b.key = "back"
	b.role = "strong"
	b.look = "go"
	b.named("back")
	if where != "title":
		var n: UiTicket = r.add(UiTicket.new("Odete’s notes", func() -> void: act("notes")))
		n.named("notes")
		var q: UiTicket = r.add(UiTicket.new("Leave for the title screen", func() -> void: act("leave")))
		if night:
			q.under = "Tonight starts again next time"
		q.named("leave")
	elif data.get("start_over", false):
		var o: UiTicket = r.add(UiTicket.new("This clears the shop you have. Press again to do it" if _sure else "Start over from night 1", func() -> void:
			if _sure:
				act("start_over")
				return
			_sure = true
			Ui.cue("ui_no")
			_make()))
		if _sure:
			o.look = "red"
		o.named("start_over")


func first() -> Control:
	var f := UiScreen._find_first(_scroll)
	return f if f else UiScreen._named(self, "back")


func _go(t: String) -> void:
	tab = t
	_top = 0
	_taken = ""
	_sure = false
	Ui.cue("ui_tab")
	_make()


func wants(e: InputEvent) -> bool:
	var f := get_viewport().gui_get_focus_owner()
	return f is UiBind and f.hears(e)


func press(a: String) -> bool:
	if a == "next" or a == "prev":
		var i := 0
		for k in TABS.size():
			if TABS[k][0] == tab:
				i = k
		_go(TABS[posmod(i + (1 if a == "next" else -1), TABS.size())][0])
		hand_on("")
		return true
	return super(a)


class Caps:
	extends Control
	## The keys that matter, for whoever stopped to look them up.
	const ALL: Array[Array] = [["walk", "walk"], ["act", "use"], ["mop", "mop"], ["cycle", "next item"], ["notes", "notes"]]

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		custom_minimum_size = Vector2(100, 34.0 if UiKeys.device != "touch" else 0.0)

	func _draw() -> void:
		if UiKeys.device == "touch":
			return
		var x := 8.0
		var f := Ui.face("small")
		for q in ALL:
			var c := UiKeys.cap(q[0])
			if not c:
				continue
			x += UiKeys.draw(self, c, Vector2(x, 14)) + 4.0
			x += Ui.text(self, "small", Vector2(x, 14.0 + floorf((13.0 - f.cap) / 2.0)), q[1], Ui.MINT) + 12.0
