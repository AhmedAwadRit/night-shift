extends "res://tests/sim/kit.gd"
## What the interface's tests start from: a place to put things up, every screen with something real in it, and hands.

const MOVES: Array[String] = ["down", "right", "up", "left"]

var tree: SceneTree
## Every size of window with every size of lettering, and not only the narrowest and the widest.
var every := false
var _up: Array[Node] = []


## An empty screen of so many interface pixels.
func place(size := Vector2(640, 360)) -> Control:
	var c := Control.new()
	tree.root.add_child(c)
	c.size = size
	_up.append(c)
	return c


## Everything put up by a test is taken down after it, and all settings are as they were.
func sweep() -> void:
	for n in _up:
		if is_instance_valid(n):
			n.free()
	_up.clear()
	Ui.text_size = 0
	Ui.plain_hand = false
	Ui.colours = ""
	Ui.cut = null
	UiKeys.device = "keys"
	UiKeys.reset()


func frames(n := 3) -> void:
	for i in n:
		await tree.process_frame


## The first morning, with nothing explained yet.
func untaught() -> Save:
	var s := Shop.new_save(7)
	s.night = 2
	return s


## Next to nothing in the till, and several things missing.
func broke() -> Save:
	var s := untaught()
	Stockroom.open_up(s)
	s.night = 3
	s.money = 2.0
	s.taught.append(UiTour.KNOWN)
	return s


## Late enough for everybody, with something known about each.
func newer() -> Save:
	var s := UiShopStandIn.lived_in(13)
	for sp: String in Data.NEWCOMERS:
		s.met.append(sp)
		s.taught.append("quirk-" + sp)
	s.folk.merge({"oldman": {"visits": 2, "last": 7, "flags": ["saw"], "next": 10, "visit": "hook", "seen": true}}, true)
	s.taught.append("made-coffee")
	return s


## Every screen there is, by a name of its own: [class, data].
func screens() -> Dictionary[String, Array]:
	var sizes := [["1280x720", "1280 × 720"], ["1600x900", "1600 × 900"]]
	var bought := UiShopStandIn.lived_in(6)
	var counted := UiShopStandIn.lived_in(6)
	Stockroom.open_up(counted)
	counted.ordered = {"water": 10} as Dictionary[String, int]
	var known := UiShopStandIn.lived_in(9)
	known.folk.merge({
		"oldman": {"visits": 2, "last": 7, "flags": ["saw", "refused", "towed"], "next": 10, "visit": "hook", "seen": true},
		"headland": {"visits": 3, "last": 8, "flags": ["sign", "asked", "milk"], "next": 11, "visit": "ships"}}, true)
	known.taught.append_array(["mail-card", "mail-tea", "made-coffee", "made-hotdog"])
	return {
		"title": [UiTitle, {"night": 5, "saves": 2, "records": true, "version": "2.0.0"}],
		"title, new": [UiTitle, {}],
		"things": [UiThings, {"save": UiShopStandIn.bought_from(9)}],
		"things, none yet": [UiThings, {"save": UiShopStandIn.shop_on(2)}],
		"load": [UiCards, {"cards": UiShopStandIn.cards(), "now": 2}],
		"new game": [UiCards, {"cards": UiShopStandIn.cards(), "mode": "new"}],
		"records": [UiRecords, {"save": UiShopStandIn.lived_in(9)}],
		"credits": [UiCredits, {}],
		"licences": [preload("res://ui/screens/licences.gd"), {}],
		"pause": [UiSettings, {"where": "night"}],
		"settings, picture": [UiSettings, {"where": "title", "tab": "picture", "sizes": sizes, "start_over": true}],
		"settings, easier": [UiSettings, {"where": "day", "tab": "easier"}],
		"settings, keys": [UiSettings, {"where": "title", "tab": "keys"}],
		"day, shelves": [UiDay, {"save": bought}],
		"day, fittings": [UiDay, {"save": bought, "tab": "fittings"}],
		"day, shown round": [UiDay, {"save": untaught()}],
		"day, improvements": [UiDay, {"save": bought, "tab": "kit"}],
		"day, look": [UiDay, {"save": bought, "tab": "look"}],
		"who wants what": [UiWho, {"save": UiShopStandIn.lived_in(9)}],
		"who is new": [UiWho, {"save": newer(), "start": "vampire"}],
		"who wants what, early": [UiWho, {"save": UiShopStandIn.lived_in(1, [])}],
		"who comes back": [UiWho, {"save": known, "page": "back", "start": "headland"}],
		"how it is made": [UiWho, {"save": known, "page": "made"}],
		"who is on": [UiStart, {"save": bought}],
		"note": [UiNote, {"text": Data.NOTES[1].text, "ps": Data.NOTES[1].ps, "first": true}],
		"the longest note": [UiNote, {"text": Data.REVEAL}],
		"keepsake": [UiKeepsake, {"species": "moth"}],
		"badge": [UiKeepsake, {"species": "signal"}],
		"manual": [UiManual, {"save": UiShopStandIn.lived_in(6)}],
		"stockroom": [UiStockroom, {"save": counted, "size": 5}],
		"stockroom, empty": [UiStockroom, {"save": bought, "size": 5}],
		"supplier": [UiSupplier, {"save": counted, "night": false}],
		"day, nothing in the till": [UiDay, {"save": broke()}],
		"supplier, at night": [UiSupplier, {"save": counted, "night": true, "coming": true}],
		"unlocked": [UiUnlocked, {"night": 5, "items": UiShopStandIn.unlocked()}],
		"unlocked, one thing": [UiUnlocked, {"night": 5, "items": UiShopStandIn.unlocked(1)}],
		"house": [UiHouse, {"night": 5, "rules": UiShopStandIn.card(["boxes", "still", "phone"])}],
		"house, on a special night": [UiHouse, {"night": 6, "rules": UiShopStandIn.card(["boxes", "still", "phone", "glass"]), "special": Data.SPECIALS.convention}],
		"house, with everything at once": [UiHouse, {"night": 13, "rules": UiShopStandIn.card(["boxes", "still", "phone", "glass", "midnight"]), "inspector": Data.INSPECTOR, "special": Data.SPECIALS.moon}],
		"day, a special night": [UiDay, {"save": UiShopStandIn.lived_in(13), "tab": "fittings"}],
		"house, with an inspector": [UiHouse, {"night": 9, "rules": UiShopStandIn.card(["phone_not", "glass", "midnight"]), "inspector": Data.INSPECTOR}],
		"doomed": [UiDoomed, {"by": "moth", "night": 5, "why": Data.DOOM.moth.end, "tip": Data.DOOM.moth.tip}],
		"doomed, the longest": [UiDoomed, {"by": "signal", "night": 28, "why": Data.DOOM.signal.end, "tip": Data.DOOM.person.tip}],
		"change": [UiChange, {"bill": {"price": 7.5, "given": 20.0, "pieces": [20.0], "due": 12.5}, "who": "Moth", "line": "Keep the light on for me."}],
		"change, the first time": [UiChange, {"bill": {"price": 3.5, "given": 10.0, "pieces": [10.0], "due": 6.5}, "line": "Here. It’s all I’ve got on me.", "first": true}],
		"change, with a calculator": [UiChange, {"bill": {"price": 7.5, "given": 20.0, "pieces": [20.0], "due": 12.5}, "who": "Moth", "line": "Keep the light on for me.", "calculator": true}],
		"receipt": [UiReceipt, UiShopStandIn.result(6)],
		"are you sure": [UiAsk, {"text": "This clears the shop you have. It can’t be put back together.", "yes": "Tear it up", "red": true}],
		"ending": [UiLines, {"lines": Data.ENDING_GO}],
	}


func put_up(what: Array, size := Vector2(640, 360)) -> UiStack:
	var s := UiStack.new()
	place(size).add_child(s)
	s.push((what[0] as GDScript).new(), what[1])
	return s


func held(s: UiStack) -> Control:
	var f := tree.root.gui_get_focus_owner()
	return f if f and s.top().is_ancestor_of(f) else null


## Everything in it that a hand can rest on.
static func holds(n: Node, out: Array[Control] = []) -> Array[Control]:
	for c in n.get_children():
		if c is Control and not c.visible:
			continue
		if c is Control and c.focus_mode == Control.FOCUS_ALL:
			out.append(c)
		holds(c, out)
	return out


static func called(c: Control) -> String:
	if not c:
		return "nothing"
	var t := str(c.get_meta("spot")) if c.has_meta("spot") else ""
	return t if t else str(c.get("text")) if c is UiTicket else str(c.get("label")) if c is UiGood or c is UiRow else c.get_class()


## Whatever goes by this name on that screen now. Screens are put up anew when something changes, names stay.
static func find(n: Node, name: String) -> Control:
	for c in holds(n):
		if called(c) == name:
			return c
	return null


## Names of everything arrows alone get to, starting from wherever the hand is. Nothing outside the screen on top may
## ever be under it.
func reachable(s: UiStack) -> Array[String]:
	var seen: Array[String] = []
	var todo: Array[String] = [called(held(s))]
	while todo:
		var name: String = todo.pop_back()
		if seen.has(name):
			continue
		seen.append(name)
		for m in MOVES:
			var c := find(s.top(), name)
			if not c:
				break
			c.grab_focus()
			s.key(m)
			if not held(s):
				await frames(2)
			var on := tree.root.gui_get_focus_owner()
			check(not on or s.top().is_ancestor_of(on), "%s from %s leads out of the screen" % [m, name])
			var to := called(held(s))
			if to != "nothing" and not seen.has(to):
				todo.append(to)
	return seen
