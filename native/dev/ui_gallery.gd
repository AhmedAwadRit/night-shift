extends Node
# Every piece of the interface, in every state, with real words, over a picture of the real shop, at any size.
#
#   python tools/native/gd.py shot res://dev/ui_gallery.tscn --page hud --size 1920x1080 --out hud.png
#   python tools/native/gd.py shot res://dev/ui_gallery.tscn --pages hud,receipt --sizes 1280x720,1920x1080 --dir some/folder
#
# --text 0..2 the lettering, --device keys|xbox|playstation|touch, --calm 1 without movement, --colours blue, --wait seconds before the
# picture is taken, --dry 1 no picture at all, only whatever goes wrong. Paths may be absolute, or from the repository
# root. Pages are the page_* methods below; "all" is every one of them. A page can have its own lettering and device:
# --pages hud:2,day::xbox,badge:1:playstation

const ROOT := "res://../"
const STANDINS := "res://tests/ui/standins/"

var args := {page = "", pages = "", size = "", sizes = "", out = "", dir = "", wait = "0.4", text = "0", device = "keys", calm = "1", dry = "0", colours = ""}
var screen := SubViewport.new()
var back := TextureRect.new()
var ui: UiLayer
## Kept here because a Callable does not keep what it belongs to alive.
var eye: UiShopStandIn.Eye


var worst := 0
var _last := 0


func _process(_dt: float) -> void:
	var now := Time.get_ticks_usec()
	if _last:
		worst = maxi(worst, now - _last)
	_last = now


func _init() -> void:
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	for i in a.size():
		var k := a[i].trim_prefix("--")
		if a[i].begins_with("--") and args.has(k) and i + 1 < a.size():
			args[k] = a[i + 1]
	print("started after %d ms" % Time.get_ticks_msec())
	if args.dry == "1":
		Engine.max_fps = 60
	get_window().size = Vector2i(64, 64)
	add_child(screen)
	# As the project has it. A SubViewport is soft unless told otherwise.
	screen.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	back.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	back.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	back.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	screen.add_child(back)
	# The sheet as it is on the disk now, whether or not the project has taken it in again.
	Ui.sheet = ImageTexture.create_from_image(Image.load_from_file("res://assets/ui/atlas.png"))
	Ui.text_size = int(args.text)
	Ui.motion = args.calm == "0"
	Ui.colours = args.colours
	UiKeys.device = args.device
	photos()
	print("pictures after %d ms" % Time.get_ticks_msec())
	var pages: PackedStringArray = (args.pages if args.pages else args.page).split(",", false)
	if pages == PackedStringArray(["all"]):
		pages.clear()
		for m in get_script().get_script_method_list():
			if m.name.begins_with("page_"):
				pages.append(m.name.trim_prefix("page_"))
	var sizes: PackedStringArray = (args.sizes if args.sizes else args.size if args.size else "1920x1080").split(",", false)
	for s in sizes:
		var wh := s.split("x")
		screen.size = Vector2i(int(wh[0]), int(wh[1]))
		back.size = screen.size
		for p in pages:
			await take(p, args.out if args.out else "%s/%s-%s.png" % [args.dir, p.replace("::", "-").replace(":", "-"), s])
	# Closing in the ordinary way can hang after drawing, and keep a place others are waiting for.
	OS.kill(OS.get_process_id())


static func place(path: String) -> String:
	return path if path.is_absolute_path() else ProjectSettings.globalize_path(ROOT).simplify_path().path_join(path)


## Pictures of the browser version's own models, until the game takes its own.
func photos() -> void:
	for f in DirAccess.get_files_at(STANDINS):
		if f.get_extension() == "png":
			UiPhotos.put(f.get_basename(), ImageTexture.create_from_image(Image.load_from_file(STANDINS + f)))
	# The pictures the game itself has taken go before anything that stands in for them.
	App._hang_photos()


## The shop behind it: start, first, moth, busy, day, day1 or title. Nothing is a plain dark ground.
func shop(name_ := "") -> void:
	back.texture = ImageTexture.create_from_image(Image.load_from_file(STANDINS + "plates/%s.png" % name_)) if name_ else null


func take(page: String, file: String) -> void:
	if ui:
		ui.free()
	var bits := page.split(":")
	page = bits[0]
	Ui.text_size = int(bits[1]) if bits.size() > 1 and bits[1] else int(args.text)
	UiKeys.device = bits[2] if bits.size() > 2 else args.device
	shop()
	ui = UiLayer.new()
	screen.add_child(ui)
	var f := "page_" + page
	if not has_method(f):
		push_error("no page called " + page)
		return
	var t := Time.get_ticks_msec()
	await call(f)
	var up := Time.get_ticks_msec() - t
	worst = 0
	_last = 0
	await get_tree().create_timer(float(args.wait)).timeout
	if args.dry == "1":
		print("%-14s %d ms to put up, slowest frame %d ms" % [page, up, worst / 1000.0])
		return
	await RenderingServer.frame_post_draw
	var im := screen.get_texture().get_image()
	DirAccess.make_dir_recursive_absolute(place(file).get_base_dir())
	if file.ends_with(".jpg"):
		if im.get_width() > 1600:
			im.resize(1600, roundi(im.get_height() * 1600.0 / im.get_width()), Image.INTERPOLATE_LANCZOS)
		im.save_jpg(place(file), 0.92)
	else:
		im.save_png(place(file))
	print("%s  %dx%d  x%s" % [file, im.get_width(), im.get_height(), ui.factor])


## A control somewhere on the screen.
func at(c: Control, x: float, y: float, w := 0.0, h := 0.0) -> Control:
	ui.root.add_child(c)
	c.position = Vector2(x, y)
	if w:
		c.size = Vector2(w, h)
	return c


class Board extends Control:
	var paint: Callable

	func _init(p: Callable) -> void:
		paint = p
		set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		mouse_filter = MOUSE_FILTER_IGNORE

	func _draw() -> void:
		paint.call(self)


# ------------------------------------------------------------- the parts

func page_parts() -> void:
	ui.root.add_child(Board.new(func(o: Board) -> void:
		o.draw_rect(Rect2(Vector2.ZERO, o.size), Color("#163233"))
		var was := UiKeys.device
		for d: Array in [["keys", 8], ["xbox", 28], ["playstation", 48]]:
			UiKeys.device = d[0]
			var x := 8.0
			for a: String in ["walk", "act", "mop", "cycle", "skip", "notes", "pause", "next", "prev", "turn", "carry", "back", "up", "down", "left", "right"]:
				x += UiKeys.draw(o, UiKeys.cap(a), Vector2(x, d[1])) + 3
		UiKeys.device = was
		var y := 262.0
		Ui.text(o, "tiny", Vector2(8, y), "Tiny 0123 €4.50 Señor, maçã, café −€3 ABCDEFG", Ui.MINT)
		Ui.text(o, "label", Vector2(8, y + 11), "Label 0123 €4.50 Señor, maçã, café −€3", Ui.LIGHT)
		Ui.text(o, "strong", Vector2(8, y + 25), "Strong 0123 €4.50 Señor −€3", Ui.LIGHT)
		Ui.text(o, "head", Vector2(8, y + 41), "Head 0123 €4.50 Señor", Ui.LIGHT)
		UiInk.lay("Read. The driver [b]won’t wait[/b]. Anyone who isn’t served in time misses the bus. Press {act} by them, or {mop} to mop.", "read", 190).draw(o, Vector2(250, y), Ui.LIGHT)
		Ui.nine(o, "pink", Rect2(452, y - 6, 180, 92))
		UiInk.lay("Hold {mop} and walk. The floor by the counter first: they’ll be standing on it in a minute.", "hand", 164).draw(o, Vector2(460, y + 6), Ui.PEN)
		Ui.text(o, "signed", Vector2(546, y + 66), "Odete, days", Ui.PEN)))
	var r: UiRail = at(UiRail.new(), 8, 70, 620, 36)
	r.add(UiTicket.new("Got it")).key = "act"
	var hot: UiTicket = r.add(UiTicket.new("Under your hand"))
	hot.key = "act"
	r.add(UiTicket.new("Can’t be done")).disabled = true
	var go: UiTicket = r.add(UiTicket.new("Open up"))
	go.look = "go"
	go.role = "strong"
	var n: UiTicket = r.add(UiTicket.new("Socks"))
	n.look = "need"
	n.price = "€1.20"
	n.picture = "item_socks"
	r.add(UiTicket.new("Start over")).look = "red"
	var r2: UiRail = at(UiRail.new(), 8, 112, 620, 36)
	for i in 4:
		var t: UiTicket = r2.add(UiTicket.new(["Shelves", "Fittings", "Improvements", "Look"][i]))
		t.toggle_mode = true
		t.button_pressed = i == 0
		t.role = "strong"
	var two: UiTicket = r2.add(UiTicket.new("Patient drivers"))
	two.under = "Buses wait half as long again"
	var l := UiLamps.new(120, 20)
	at(l, 8, 160)
	l.write("N12 LEAVES", 1, 1)
	l.write("LAMP WORKS", 1, 10)
	l.write_big("1:07", 88, 2)
	l.bar(1, 18, 80, 2)
	l.turn(true)
	var l2 := UiLamps.new(88, 23, Color("#0c1a14"))
	at(l2, 180, 160)
	l2.write("NIGHT 4  23:40", 1, 1, Color("#b6e4c5"))
	l2.write_big("€128.50", 24, 9, Color("#b6e4c5"))
	l2.turn(true)
	at(Board.new(func(o: Board) -> void:
		Ui.paper(o, Rect2(0, 0, 120, 60), true, true)
		Ui.text(o, "label", Vector2(6, 10), "Served 14 of 16", Ui.TEXT)
		Ui.text(o, "label", Vector2(6, 24), "€61.00", Ui.TEXT, 2, 108)
		Ui.dashes(o, Vector2(6, 38), 108)
		Ui.text(o, "tiny", Vector2(6, 43), "Right first time", Ui.SOFT)
		var x := 130.0
		for t: String in ["ask", "hint", "thanks", "upset", "note"]:
			Ui.nine(o, "stub_" + t, Rect2(x, 0, 20, 26))
			Ui.nine(o, "slip", Rect2(x + 20, 0, 30, 26))
			Ui.piece(o, "need_hungry", Vector2(x + 4, 6), Ui.INK)
			x += 56.0
		Ui.nine(o, "case_board", Rect2(130, 34, 40, 26))
		Ui.nine(o, "case_till", Rect2(176, 34, 40, 26))
		Ui.nine(o, "card", Rect2(222, 32, 40, 30))
		Ui.nine(o, "tag", Rect2(268, 28, 34, 36))
		Ui.piece(o, "tag_ring", Vector2(280, 32))
		Ui.piece(o, "nail", Vector2(281, 50))
		Ui.tile(o, "slat", Rect2(308, 34, 32, 24))
		Ui.tile(o, "slat_foot", Rect2(308, 58, 32, 14))
		Ui.piece(o, "slat_grip", Vector2(312, 62))), 306, 158)
	hot.grab_focus.call_deferred()


func page_shelves() -> void:
	shop("day")
	var bay: UiBay = at(UiBay.new(), 372, 8, 262, 330)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 6)
	bay.add_child(col)
	var a := UiShelf.new(3)
	col.add_child(a)
	var looks := ["ticket", "need", "ticket", "mint", "ticket", "behind", "ticket", "ticket"]
	var i := 0
	for id: String in ["sandwich", "socks", "plantfood", "candles", "hotdog", "painkillers", "bulb", "salt"]:
		var g := UiGood.new(Data.PRODUCTS[id].name, "item_" + id)
		g.look = looks[i]
		g.note = ["", "Needed tonight", "", "Here now", "", "Already out", "", "Sells itself"][i]
		g.shut = i == 6
		a.add(g)
		i += 1
	var f := UiShelf.new(3)
	col.add_child(f)
	for k: String in ["rack", "fridge", "coffee"]:
		var g := UiGood.new(Data.FIXTURES[k].name, UiPhotos.take("fixture_" + k))
		g.room = Vector2(70, 38)
		g.note = Ui.euro(Data.FIXTURES[k].price)
		f.add(g)
	var c := UiRail.new()
	c.gap = 3.0
	col.add_child(c)
	for hex: String in Data.COUNTERS:
		(c.add(UiSample.new([Color(hex)] as Array[Color])) as UiSample).button_pressed = hex == Data.COUNTERS[2]
	var c2 := UiRail.new()
	c2.gap = 3.0
	col.add_child(c2)
	for pal: Variant in Data.FLOORS[1].pals:
		var of: Array[Color] = []
		for h: String in pal:
			of.append(Color(h))
		(c2.add(UiSample.new(of.slice(0, 3))) as UiSample).least = 40.0
	var bay2: UiBay = at(UiBay.new(), 10, 8, 340, 330)
	var rows := VBoxContainer.new()
	rows.add_theme_constant_override("separation", 2)
	bay2.add_child(rows)
	rows.add_child(UiSlide.new("Everything", 0.8))
	rows.add_child(UiSlide.new("Music", 0.35))
	rows.add_child(UiSlide.new("Rain and hum", 0.0))
	rows.add_child(UiFlip.new("Pictures in speech", true, "Shows what kind of thing they’re after"))
	rows.add_child(UiFlip.new("Patient drivers", false, "Buses wait half as long again"))
	rows.add_child(UiChoice.new("Picture", 400, [[300, "Chunky"], [400, "Normal"], [540, "Fine"]]))
	rows.add_child(UiChoice.new("Window", 1, [[0, "In a window"], [1, "Without a frame"], [2, "Full screen"]]))
	(a.get_child(1) as Control).grab_focus.call_deferred()


func page_icons() -> void:
	ui.root.add_child(Board.new(func(o: Board) -> void:
		o.draw_rect(Rect2(Vector2.ZERO, o.size), Color("#163233"))
		var i := 0
		for id: String in Data.PRODUCT_IDS + (["crate"] as Array[String]):
			var p := Vector2(10 + i % 9 * 69, 8 + i / 9 * 62)
			Ui.piece(o, "item_" + id, p + Vector2(18, 0))
			Ui.text(o, "tiny", p + Vector2(0, 28), Ui.fit("tiny", Data.PRODUCTS[id].name if Data.PRODUCTS.has(id) else "Stock crate", 66), Ui.LIGHT, 1, 60)
			i += 1
		i = 0
		for id: String in Data.ROUTES:
			var p := Vector2(10 + i * 78, 204)
			Ui.piece(o, "route_" + id, p + Vector2(20, 0))
			Ui.text(o, "tiny", p + Vector2(0, 28), Data.ROUTES[id].no + " " + Data.ROUTES[id].name.capitalize(), Ui.LIGHT, 1, 64)
			i += 1
		i = 0
		for id: String in Data.NEED_LABEL:
			Ui.piece(o, "need_" + id, Vector2(20 + i * 78, 262), Ui.AMBER)
			Ui.text(o, "label", Vector2(38 + i * 78, 264), Data.NEED_LABEL[id], Ui.LIGHT)
			i += 1))


# ------------------------------------------------------------- the night

func night_on(plate: String, night: int, says := {}, rules := Rules.old()) -> Night:
	shop(plate)
	var n := Night.new(UiShopStandIn.shop_on(night), 11, false, rules)
	UiShopStandIn.people(n, plate, says)
	n.phase = "shift"
	n.bus.phase = "open"
	n.bus.dwell = 60.0
	n.bus.left = 41.0
	n.clock = 23 * 60.0 + 40
	return n


func hud_on(n: Night, plate: String, more := {}) -> UiNightHud:
	var h := UiNightHud.new()
	ui.root.add_child(h)
	h.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	eye = UiShopStandIn.eye(plate, screen.size)
	h.open({"night": n, "project": eye.see, "settings": more})
	return h


func guest(n: Night, species: String) -> Guest:
	for g in n.guests:
		if g.species == species:
			return g
	return null


## Four at the counter, all talking, something in your hands.
func page_hud() -> void:
	var n := night_on("busy", 9)
	n.bus.i = 1
	n.clerk.hands.assign(["bulb", "socks", "hotdog"])
	n.clerk.target = {"kind": "guest", "guest": guest(n, "pigeons")}
	n.streak = 5
	hud_on(n, "busy")


## The last ten seconds, somebody upset, news, the shelf that is empty.
func page_hud_late() -> void:
	var n := night_on("busy", 9, {"moth": ["I’m not a towel.", "upset"], "pigeons": ["Oh! That’s the one. All of us thank you.", "thanks"], "reservoir": ["Something that doesn’t mind getting wet. I do go through things.", "hint"]})
	n.bus.i = 1
	n.bus.left = 7.4
	n.clerk.crate = 3
	n.clerk.target = {"kind": "slot", "ref": n.slots[3]}
	n.streak = 3
	n.slots[3].state.qty = 1
	guest(n, "fossil").state = "stranded"
	guest(n, "fossil").patience = 30.0
	var h := hud_on(n, "busy")
	h.tell(Data.NOTICES.strand, [], true)
	h.tell(Data.NOTICES.met, ["face_frost" if not UiPhotos.has("face_frost") else UiPhotos.take("face_frost"), "item_salt"])


## The first minutes of the first night.
func page_hud_first() -> void:
	var n := night_on("first", 1)
	n.save.money = 40.0
	n.bus.phase = "away"
	n.bus.wait = 21.0
	n.clock = 22 * 60 + 4
	var h := hud_on(n, "first")
	h.hint(Data.HINTS["touch" if UiKeys.device == "touch" else "keys"].mop)


func page_hud_tip() -> void:
	var n := night_on("start", 2)
	n.bus.phase = "away"
	n.bus.wait = 12.0
	n.save.found.append("pigeons")
	n.clerk.target = {"kind": "stock"}
	n.clerk.hands.assign(["sandwich"])
	var h := hud_on(n, "start")
	h.hint(Data.TIPS.empty.shelf)
	h.hear({"e": "restock", "ref": n.slots[3], "cost": 6.0})


func _pays(n: Night, species: String, given: float, price: float) -> Guest:
	var g := guest(n, species)
	g.state = "paying"
	g.says = null
	g.bill = {"price": price, "given": given, "pieces": Bill.pieces(given), "due": given - price}
	return g


## Two with their money on the counter, one lamp gone, and one that has only just begun to go.
func page_hud_lamps() -> void:
	var n := night_on("busy", 9, {}, Rules.new())
	n.bus.i = 1
	_pays(n, "moth", 11.5, 6.5)
	n.clerk.target = {"kind": "till", "guest": _pays(n, "pigeons", 20.0, 3.0)}
	n.danger.lamps = 2.0
	var h := hud_on(n, "busy")
	await get_tree().process_frame
	n.danger.lamps = 1.5
	h.hear({"e": "lamp", "lamps": 2.0, "was": 2.5, "g": null, "why": "wrong"})
	h.hear({"e": "rule", "id": "phone"})
	h.hear({"e": "lamp", "lamps": 1.5, "was": 2.0, "g": null, "why": "rule"})
	h.hear({"e": "lodger", "what": "gone", "x": 5.0, "z": 5.0, "lamp": 1})
	h.hear({"e": "inspect", "x": 6.5, "z": 3.5, "ok": false, "n": 1, "of": 4})
	h.hear({"e": "inspect", "x": 8.5, "z": 2.5, "ok": true, "n": 2, "of": 4})


## People who want more than one thing, and the hand basket on the counter with something in it that has gone cold.
func page_hud_orders() -> void:
	var n := night_on("busy", 9, {}, Rules.new())
	n.bus.i = 1
	n.save.up["basket"] = 1
	var a := guest(n, "moth")
	a.also.assign(["newspaper", "candles"])
	a.says = Guest.Says.new(n.orders.words(a, a.says.text if a.says else "I could eat."), "ask")
	var b := guest(n, "pigeons")
	b.also.assign(["salt"])
	b.main = {"id": "birdseed", "how": {}, "fresh": false}
	b.says = Guest.Says.new(n.orders.words(b, ""), "ask")
	n.orders.stands = true
	n.orders.inside.assign(["newspaper", "candles", "coffee"])
	n.orders.made.assign([{"id": "coffee", "age": 99.0}])
	n.clerk.hands.clear()
	n.clerk.x = 0.6
	n.clerk.z = 2.6
	n.clerk.target = {"kind": "guest", "guest": a}
	var h := hud_on(n, "busy")
	h.hear({"e": "sorry", "g": b, "right": false, "ids": []})


func page_hud_sorry() -> void:
	var n := night_on("busy", 9, {}, Rules.new())
	n.save.up["basket"] = 2
	n.clerk.hands.clear()
	n.clerk.target = {"kind": "guest", "guest": guest(n, "moth")}
	var h := hud_on(n, "busy")
	h.hear({"e": "sorry", "g": guest(n, "pigeons"), "right": true, "ids": ["birdseed"]})
	h.hear({"e": "basket-full"})


## It is right below.
func page_hud_under() -> void:
	var n := night_on("busy", 9, {}, Rules.new())
	n.bus.i = 1
	n.clerk.x = 5.4
	n.clerk.z = 5.2
	n.danger.lamps = 1.0
	n.lodger.state = "under"
	n.lodger.x = 5.4
	n.lodger.z = 5.2
	n.lodger.t = Lodger.REACH * 0.66
	hud_on(n, "busy")


func page_hud_cry() -> void:
	var n := night_on("busy", 9, {}, Rules.new())
	var h := hud_on(n, "busy")
	h.visible = false
	h.cry("I would like to speak to the manager.", Vector3(4.0, 1.8, 4.0))


## Every new thing the button can take hold of, one below the other.
func page_prompts() -> void:
	var n := night_on("busy", 9, {}, Rules.new())
	_pays(n, "moth", 5.0, 3.0).short = 1
	n.faults.now = {"kind": "fuse", "x": 0.2, "z": 1.0, "t": 0.0, "ref": null}
	n.mop_at = PackedFloat64Array([2.3, 0.4])
	var y := 40.0
	for t: Dictionary in [{"kind": "till", "guest": _pays(n, "pigeons", 20.0, 3.0)}, {"kind": "till", "guest": guest(n, "moth")}, {"kind": "phone"}, {"kind": "card"}, {"kind": "fault"}, {"kind": "mop"}]:
		n.clerk.target = t
		var p := UiPrompt.new()
		ui.root.add_child(p)
		p.take(UiPrompt.describe(n))
		p.show_for(300.0, y, Rect2(0, 0, 640, 360))
		y += 34.0


# ------------------------------------------------------------- screens

var stack: UiStack
var keeper: UiKeeperStandIn


## A screen over a picture of the shop, with the night still there underneath if `n` is given.
func sheet(s: UiScreen, d := {}, plate := "", n: Night = null) -> UiScreen:
	if n:
		hud_on(n, plate).quiet = true
	elif plate:
		shop(plate)
	stack = UiStack.new()
	ui.root.add_child(stack)
	return stack.push(s, d)


func page_receipt() -> void:
	(sheet(UiReceipt.new(), UiShopStandIn.result(6), "busy") as UiReceipt).press("act")


func page_receipt_half() -> void:
	var r: UiReceipt = sheet(UiReceipt.new(), UiShopStandIn.result(6), "busy")
	r.set_process(false)
	for i in 13:
		r._print()


func page_note() -> void:
	var o := Data.NOTES[1]
	sheet(UiNote.new(), {"text": o.text, "ps": o.ps, "first": true}, "first")


func page_note_more() -> void:
	var o := Data.NOTES[5]
	sheet(UiNote.new(), {"text": o.text, "ps": o.ps, "more": true}, "day")


func page_note_long() -> void:
	sheet(UiNote.new(), {"text": Data.REVEAL}, "day")


func page_keepsake() -> void:
	sheet(UiKeepsake.new(), {"species": "moth"}, "moth")


func page_badge() -> void:
	sheet(UiKeepsake.new(), {"species": "signal", "name": "Ines"}, "busy")


func page_who() -> void:
	var n := night_on("busy", 9)
	sheet(UiWho.new(), {"save": UiShopStandIn.lived_in(9), "start": "moth"}, "busy", n)


func page_who_new() -> void:
	sheet(UiWho.new(), {"save": UiShopStandIn.lived_in(3, []), "start": "reservoir"}, "day1")


func page_pause() -> void:
	sheet(UiSettings.new(), {"where": "night"}, "busy", night_on("busy", 9))


func page_settings_picture() -> void:
	sheet(UiSettings.new(), {"where": "title", "tab": "picture", "start_over": true, "sizes": [["1280x720", "1280 × 720"], ["1600x900", "1600 × 900"]]}, "title")


func page_settings_easier() -> void:
	sheet(UiSettings.new(), {"where": "day", "tab": "easier"}, "day")


func page_settings_keys() -> void:
	sheet(UiSettings.new(), {"where": "title", "tab": "keys"}, "title")


func _day(night: int, more := {}) -> UiDay:
	var s: Save = more.get("save", UiShopStandIn.lived_in(night))
	var d: UiDay = sheet(UiDay.new(), {"save": s, "tab": more.get("tab", "shelves")}, "day")
	keeper = UiKeeperStandIn.new(s, d)
	return d


func page_day() -> void:
	_day(6)


func page_day_first() -> void:
	var s := Shop.new_save(7)
	s.night = 2
	s.money = 61.0
	s.met.assign(["person", "moth"])
	_day(2, {"save": s})


func page_day_one() -> void:
	var d := _day(6)
	d.pick(_rack(d).uid, 0)


func _rack(d: UiDay) -> Placed:
	return (d.data.save as Save).fixtures.filter(func(f: Placed) -> bool: return f.kind == "rack")[0]


## Nothing left in the till, and what they will ask for is not there.
func page_day_broke() -> void:
	_day(3, {"save": _broke(9.5)})


func page_day_wanted() -> void:
	_day(3, {"save": _broke(70.0)})


func _broke(money: float) -> Save:
	var s := Shop.new_save(7)
	Stockroom.open_up(s)
	s.night = 3
	s.money = money
	s.met.assign(["person", "moth"])
	s.taught.append(UiTour.KNOWN)
	return s


func page_day_back() -> void:
	var s := _broke(9.5)
	var d := _day(3, {"save": s})
	d.pick(_rack(d).uid, 0)
	for i in 10:
		await get_tree().process_frame
	d.hand_on("back.0")


func page_supplier_back() -> void:
	var s := UiShopStandIn.lived_in(6)
	Stockroom.open_up(s)
	var u: UiSupplier = sheet(UiSupplier.new(), {"save": s, "night": false}, "day")
	(UiScreen._named(u, "sendback") as UiTicket).push()


func page_receipt_loan() -> void:
	var d := UiShopStandIn.result(6)
	d.merge({"paid_back": 12.0, "owed": 23.0})
	(d.result as Night.Result).tally.sorry = 2
	(sheet(UiReceipt.new(), d, "busy") as UiReceipt).press("act")


func page_day_swap() -> void:
	var d := _day(6)
	d.pick(_rack(d).uid, 1)
	for i in 10:
		await get_tree().process_frame
	(UiScreen._named(d, "swap.1") as UiTicket).push()


func page_day_empty() -> void:
	var d := _day(6)
	var f := _rack(d)
	f.slots[0].product = ""
	d.pick(f.uid, 0)


func page_day_till() -> void:
	var s := UiShopStandIn.lived_in(6)
	for id in ["newspaper", "", "socks", "bulb"]:
		s.backbar.append(SlotState.new(id, 2 if id else 0))
	_day(6, {"save": s}).pick(-1, 0)


## Odete's walk through it, at any of its steps: day_tour:0:keys shows the first. The others follow below.
func _tour(step: String) -> void:
	var s := Shop.new_save(7)
	s.finite = true
	s.night = 2
	s.money = 61.0
	s.met.assign(["person", "moth"])
	var d := _day(2, {"save": s})
	for i in 20:
		await get_tree().process_frame
	match step:
		"replace":
			d.pick(_rack(d).uid, 0)
		"pick":
			d.pick(_rack(d).uid, 0)
			d.sel.swap = true
			d._make()
	d._tour._go(step)


func page_tour_need() -> void:
	await _tour("need")


func page_tour_shelf() -> void:
	await _tour("shelf")


func page_tour_replace() -> void:
	await _tour("replace")


func page_tour_pick() -> void:
	await _tour("pick")


func page_tour_fittings() -> void:
	await _tour("fittings")


func page_tour_money() -> void:
	await _tour("money")


func page_tour_open() -> void:
	await _tour("open")


func page_day_fittings() -> void:
	_day(6, {"tab": "fittings"})


func page_day_kit() -> void:
	_day(6, {"tab": "kit"})


func page_day_look() -> void:
	_day(6, {"tab": "look"})


func page_day_move() -> void:
	var d := _day(6, {"tab": "fittings"})
	d.act("buy", {"kind": "bench"})


func page_day_wrong() -> void:
	var d := _day(6)
	d.act("move", {"uid": (d.data.save as Save).fixtures[0].uid})
	for i in 20:
		if keeper.mv.get("why", ""):
			break
		d.press(["left", "down"][i % 2])


func page_day_sure() -> void:
	var s := UiShopStandIn.lived_in(8)
	s.money = 22.0
	var d := _day(8, {"save": s})
	# Its lists need a few frames to know their sizes, and then take the hand.
	for i in 10:
		await get_tree().process_frame
	d.press("open")


func page_title() -> void:
	sheet(UiTitle.new(), {"night": 5, "saves": 2, "records": true, "version": "2.0.0"}, "title")


func page_title_new() -> void:
	sheet(UiTitle.new(), {}, "title")


func page_things() -> void:
	sheet(UiTitle.new(), {"night": 9, "saves": 2, "records": true, "version": "2.0.0"}, "title")
	stack.hand_on_name("things")
	await get_tree().process_frame
	await get_tree().process_frame
	stack.push(UiThings.new(), {"save": UiShopStandIn.bought_from(9)})


func page_things_none() -> void:
	sheet(UiTitle.new(), {"night": 2, "saves": 1, "records": true, "version": "2.0.0"}, "title")
	stack.push(UiThings.new(), {"save": UiShopStandIn.shop_on(2)})


func page_unlocked() -> void:
	sheet(UiUnlocked.new(), {"night": 5, "items": UiShopStandIn.unlocked()}, "day")


func page_unlocked_one() -> void:
	sheet(UiUnlocked.new(), {"night": 5, "items": UiShopStandIn.unlocked(1)}, "day")


## Half-way through turning them over.
func page_unlocked_turning() -> void:
	var s: UiUnlocked = sheet(UiUnlocked.new(), {"night": 5, "items": UiShopStandIn.unlocked()}, "day")
	for i in 4:
		s._tags[i].turned = [0.2, 0.17, 0.04, -1.0][i]
		s._tags[i].set_process(false)


func page_house() -> void:
	sheet(UiHouse.new(), {"night": 5, "rules": UiShopStandIn.card(["boxes", "still", "phone"]), "inspector": ""}, "start")


func page_house_special() -> void:
	sheet(UiHouse.new(), {"night": 6, "rules": UiShopStandIn.card(["boxes", "still", "phone", "glass"]), "inspector": "", "special": Data.SPECIALS.convention}, "start")


## The one night with everything at once.
func page_house_both() -> void:
	sheet(UiHouse.new(), {"night": 13, "rules": UiShopStandIn.card(["boxes", "still", "phone", "glass", "midnight"]), "inspector": Data.INSPECTOR, "special": Data.SPECIALS.moon}, "start")


func _newer() -> Save:
	var s := UiShopStandIn.lived_in(13)
	for sp: String in Data.NEWCOMERS:
		if sp != "windup":
			s.met.append(sp)
			s.learned.append(Shop.learned_key(sp, "hungry"))
			s.taught.append("quirk-" + sp)
	s.taught.append("quirk-moth")
	return s


func page_who_newer() -> void:
	sheet(UiWho.new(), {"save": _newer(), "start": "vampire"}, "busy")


func page_who_newer_not_met() -> void:
	sheet(UiWho.new(), {"save": _newer(), "start": "windup"}, "busy")


## The machines for hand work, all of them for sale, and one of each in the shop.
func page_day_machines() -> void:
	var s := UiShopStandIn.lived_in(12)
	s.money = 900.0
	var d := _day(12, {"save": s, "tab": "fittings"})
	for i in 8:
		await get_tree().process_frame
	d.hand_on("f.waffle")


## One of them, opened.
func page_day_microwave() -> void:
	var s := UiShopStandIn.lived_in(12)
	s.money = 900.0
	var p := Daytime.buy_fixture(s, "microwave")
	print("the microwave holds: ", p.slots[0].product, " ", p.slots[0].qty)
	var d := _day(12, {"save": s})
	d.pick(p.uid)


func page_day_special() -> void:
	var s := UiShopStandIn.lived_in(6)
	for id in Errands.missing(s):
		s.money = 900.0
		Errands.run(s, [id])
	_day(6, {"save": s})


func page_house_inspector() -> void:
	sheet(UiHouse.new(), {"night": 9, "rules": UiShopStandIn.card(["phone_not", "glass", "midnight"]), "inspector": Data.INSPECTOR}, "start")


## Half-way through the new line.
func page_house_writing() -> void:
	var s: UiHouse = sheet(UiHouse.new(), {"night": 2, "rules": UiShopStandIn.card(["still", "phone"]), "inspector": ""}, "start")
	s._card.set_process(false)
	s._card.written = 42.0


func page_doomed() -> void:
	doomed_("moth")


func page_doomed_water() -> void:
	doomed_("reservoir")


func page_doomed_signal() -> void:
	doomed_("signal")


func doomed_(by: String) -> void:
	var d: Dictionary = Data.DOOM[by]
	sheet(UiDoomed.new(), {"by": by, "night": 5, "why": d.end, "tip": d.tip}, "busy")


## Who is on tonight, before the first night.
func page_start() -> void:
	sheet(UiStart.new(), {"save": UiShopStandIn.lived_in(1, [])}, "busy")


## Somebody has paid with a note and a coin; two things are in the tray already.
func page_change() -> void:
	till_({"bill": {"price": 7.5, "given": 20.0, "pieces": [20.0], "due": 12.5}, "who": "Moth", "line": "Keep the light on for me."}, [0.5, 2.0, 10.0])


func page_change_first() -> void:
	till_({"bill": {"price": 3.5, "given": 10.0, "pieces": [10.0], "due": 6.5}, "line": "Here. It’s all I’ve got on me.", "first": true}, [0.5])


func page_change_start() -> void:
	till_({"bill": {"price": 3.5, "given": 10.0, "pieces": [10.0], "due": 6.5}, "line": "Here. It’s all I’ve got on me.", "first": true}, [])


func page_change_coins() -> void:
	till_({"bill": {"price": 2.5, "given": 5.5, "pieces": [2.0, 2.0, 1.0, 0.5], "due": 3.0}, "who": "Pigeons", "line": "We had a whip-round."}, [0.5, 0.5, 1.0, 2.0, 5.0, 5.0, 20.0, 1.0, 2.0])


func page_change_calculator() -> void:
	till_({"bill": {"price": 7.5, "given": 20.0, "pieces": [20.0], "due": 12.5}, "who": "Moth", "line": "Keep the light on for me.", "calculator": true}, [0.5, 2.0])


func till_(d: Dictionary, put: Array) -> void:
	var n := night_on("busy", 9)
	var s: UiChange = sheet(UiChange.new(), d, "busy", n)
	for v: float in put:
		s._put(v)


func page_saves() -> void:
	sheet(UiCards.new(), {"cards": UiShopStandIn.cards(), "now": 2}, "title")


func page_saves_new() -> void:
	sheet(UiCards.new(), {"cards": UiShopStandIn.cards(), "mode": "new"}, "title")


func page_records() -> void:
	sheet(UiRecords.new(), {"save": UiShopStandIn.lived_in(9)}, "title")


func page_credits() -> void:
	sheet(UiCredits.new(), {}, "title")


func page_licences() -> void:
	sheet(preload("res://ui/screens/licences.gd").new(), {}, "title")


func page_licences_parts() -> void:
	var l: UiScreen = sheet(preload("res://ui/screens/licences.gd").new(), {}, "title")
	for i in 5:
		l.press("right")


func page_ask() -> void:
	sheet(UiAsk.new(), {"text": "This clears the shop on card 2, night 5. It can’t be put back together.", "yes": "Tear it up", "no": "Keep it", "red": true}, "title")


func page_notice() -> void:
	sheet(UiAsk.new(), {"text": "That file is not a game of Night Shift, or it is broken.", "yes": "Got it", "no": ""}, "title")


func page_lines() -> void:
	(sheet(UiLines.new(), {"lines": Data.ENDING_GO}, "title") as UiLines)._t = 1.0


func page_manual() -> void:
	sheet(UiManual.new(), {"save": UiShopStandIn.lived_in(6)}, "day")


func page_shutter() -> void:
	shop("day")
	var s := UiShutter.new()
	ui.root.add_child(s)
	s.visible = true
	s._word = "Night 6"
	s._to = 14
	s._n = 14


func page_shutter_down() -> void:
	shop("day")
	var s := UiShutter.new()
	ui.root.add_child(s)
	s.visible = true
	s._word = "Night 6"
	s._to = s._all()
	s._n = s._all()


# ------------------------------------------------------------- made by hand

## Only what is laid over the picture: the machines themselves are in dev/prep_try.
func _making(id: String, order: Dictionary, made: Dictionary, at := "") -> void:
	var p := Handmade.prep(id, order)
	p.made.merge(made, true)
	var ids: Array = p.things().map(func(t: Dictionary) -> String: return t.id)
	var where := func(one: String) -> Vector2:
		var room := ui.root.size
		var i := ids.find(one)
		return ui.root.get_global_transform_with_canvas() * Vector2(room.x * 0.38 + i * room.x * 0.5 / maxi(1, ids.size() - 1), room.y * (0.52 + 0.1 * (i % 2)))
	sheet(PrepScreen.new(), {"prep": p, "place": where, "title": Handmade.title(id, order)}, "busy")
	(stack.top() as PrepScreen).set_process(false)
	if at:
		(stack.top() as PrepScreen).at = at
		(stack.top() as PrepScreen).refresh({})


func page_make_meal() -> void:
	_making("meal", {"dish": "pie", "more": 30}, {}, "pie")


func page_make_meal_set() -> void:
	_making("meal", {"dish": "pie", "more": 30}, {"dish": "pie", "pricked": true, "in": true, "set": 150, "power": "mid"}, "half")


func page_make_meal_on() -> void:
	_making("meal", {"dish": "pie", "more": 30}, {"dish": "pie", "pricked": true, "in": true, "set": 180, "power": "mid", "on": true, "ran": 112.0}, "open")


func page_make_noodles() -> void:
	_making("noodles", {"how": "bite", "soup": "red", "egg": true, "greens": false, "chilli": false}, {"in": true, "cook": 0.55}, "lift")


func page_make_waffle() -> void:
	_making("waffle", {"how": "golden", "syrup": true, "cream": false, "berries": false}, {"batter": 0.9, "shut": true, "a": 0.5}, "open")


func page_make_slush() -> void:
	_making("slush", {"cup": "large", "mix": "both", "straw": true}, {"cup": "large", "blue": 0.45, "red": 0.2}, "lid")


## Odete's notes at night: about somebody who has never been served, and the card for tonight in front.
func page_notes_unmet() -> void:
	sheet(UiWho.new(), {"save": UiShopStandIn.lived_in(3, []), "start": "reservoir", "night": night_on("busy", 9), "tonight": {"rules": UiShopStandIn.card(["boxes", "still", "phone"])}}, "busy")


func page_notes_tonight() -> void:
	sheet(UiWho.new(), {"save": _newer(), "page": "tonight", "night": night_on("busy", 9), "tonight": {"rules": UiShopStandIn.card(["boxes", "still", "phone"]), "special": Data.SPECIALS[Data.SPECIALS.keys()[0]], "inspector": Data.INSPECTOR}}, "busy")


func page_notes_later() -> void:
	sheet(UiWho.new(), {"save": _newer(), "start": "windup", "night": night_on("busy", 9), "tonight": {"rules": UiShopStandIn.card(["boxes"])}}, "busy")
