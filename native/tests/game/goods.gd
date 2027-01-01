extends Node
## Pictures of everything that has to do with goods: the delivery, boxes, the stockroom, the computer, the day's order,
## and coffee made by hand in the running night.
##
##   python tools/native/gd.py shot res://tests/game/goods.tscn --out x.png [--only pile,stockroom]

const Kit := preload("res://tests/game/kit.gd")

var k := Kit.new()
var out := ""
var only: PackedStringArray = []


func _ready() -> void:
	get_window().size = Vector2i(64, 64)
	k.tree = get_tree()
	k.now = "goods"
	_go.call_deferred()


func snap(what: String) -> void:
	if only and not only.has(what):
		return
	await k.frames(3)
	await RenderingServer.frame_post_draw
	var i: Image = k._screen.get_texture().get_image()
	i.convert(Image.FORMAT_RGB8)
	i.save_png("%s_%s.png" % [out.get_basename(), what])
	print(what)


func _walk(n: Night, to: Dictionary, secs := 8.0) -> void:
	n.walk_to(0.0, 0.0, to)
	await k.wait_for(func() -> bool: return n.clerk.path.is_empty(), "there", secs)
	await k.frames(12)


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[a.find("--out") + 1]
	if a.has("--only"):
		only = a[a.find("--only") + 1].split(",")
	await k.start(["--day", "4", "--seed", "4", "--skill", "expert"], Vector2i(1280, 720))
	k._screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	k._screen.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	await k.in_mode("day")
	while k.app.ui.is_open("note"):
		k.app.ui.stack.key("act")
		await k.frames(6)
	var s: Save = k.app.save
	s.money = 64.0
	for r in Shop.all_slots(s):
		if r.state.product == "water" or r.state.product == "socks":
			r.state.qty = 1
	s.stock = {"sandwich": 5, "bulb": 10, "newspaper": 3, "crisps": 5} as Dictionary[String, int]
	s.taught.append_array(["basics", "look", "boxes", "crate", "empty", "way-welcome"])
	k.app.ui.screen("day").refresh({})
	k.app.world.set_save(s)
	await k.frames(20)
	await snap("day")
	k.app.ui.screen("day").act("order")
	await k.on_screen("supplier", 5.0)
	await k.frames(10)
	await snap("order_low")
	var u: UiSupplier = k.app.ui.screen("supplier")
	u._usual()
	await k.frames(6)
	u.press("next")
	await k.frames(6)
	await snap("order_usual")
	u._order()
	await k.frames(10)
	print("ordered ", s.ordered, " left ", s.money)
	k.app.ui.screen("day").act("open_up")
	await k.in_mode("night", 20.0)
	while k.app.ui.is_open("note"):
		k.app.ui.stack.key("act")
		await k.frames(6)
	var n: Night = k.app.mode.night
	k.app.mode.ropes(false)
	await k.frames(40)
	await snap("pile")
	await _walk(n, {"kind": "computer"})
	await k.on_screen("supplier", 5.0)
	u = k.app.ui.screen("supplier")
	u._put(2, "water")
	u._make()
	await k.frames(8)
	await snap("computer")
	k.app.ui.screen("supplier").back()
	await k.frames(6)
	n.walk_to(1.5, n.dm.d - 1.2)
	await k.wait_for(func() -> bool: return n.clerk.path.is_empty(), "there", 8.0)
	await k.frames(12)
	await snap("at_pile")
	var b: GoodsBox = n.boxes.filter(n._on_top)[0]
	for r in n.slots:
		if r.state.product == b.id:
			r.state.qty = 0
	n.interact({"kind": "box", "box": b})
	await k.frames(50)
	await snap("carried")
	var id := n.clerk.box
	for r in n.slots:
		if r.state.product == id:
			n.walk_to(0.0, 0.0, {"kind": "slot", "ref": r})
	await k.wait_for(func() -> bool: return n.clerk.filling != null and n.clerk.crate < 5, "filling", 12.0)
	await k.frames(3)
	await snap("filling")
	await k.wait_for(func() -> bool: return n.clerk.filling == null, "filled", 12.0)
	await k.frames(20)
	await snap("filled")
	n.set_down()
	await _walk(n, {"kind": "stock"})
	await k.on_screen("stockroom", 5.0)
	await k.frames(12)
	await snap("stockroom")
	k.app.ui.screen("stockroom").back()
	await k.frames(6)
	n.walk_to(0.0, 0.0, {"kind": "slot", "ref": n.slots.filter(func(r: SlotRef) -> bool: return r.kind == "coffee")[0]})
	await k.on_screen("prep", 10.0)
	await k.frames(50)
	await snap("prep")
	var p: PrepScreen = k.app.ui.screen("prep")
	p.prep.press("large")
	p.prep.press("black")
	await k.frames(45)
	await snap("pouring")
	# A night that was worked, as far as the numbers go.
	var t := n.tally
	t.served = 12
	t.total = 14
	t.perfect = 9
	t.best = 6
	t.sales = 61.5
	t.tips = 17.0
	t.impulse = 4.5
	t.cost = 27.5
	t.waste = 3.0
	t.van = 3.0
	t.botched = 1
	t.lost = 7.5
	k.app.mode.close_up()
	await k.on_screen("receipt", 5.0)
	k.app.ui.stack.key("act")
	await k.frames(40)
	await snap("receipt")
	for f in k.failures:
		print("WRONG  ", f)
	get_tree().quit()
