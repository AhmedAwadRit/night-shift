class_name UiStockroom
extends UiScreen
## Behind the curtain: a bay of boxes, what a shelf needs most first. The shop goes on slowly meanwhile.
##
## In: save, size (pieces one can carry). Out: take {id}, back.

const COLUMNS := 4

var _slip: UiDay.Slip


func _init() -> void:
	super()
	veil = 0.5


func build() -> void:
	var s: Save = data.save
	var w: float = minf(size.x - 20.0, [372.0, 424.0, 480.0][Ui.text_size])
	var x := floorf((size.x - w) / 2.0)
	var ids := s.stock.keys()
	var need := {}
	for id: String in ids:
		var q := Stockroom.shelves(s, id)
		need[id] = float(q.out) / q.room if q.room else 9.0
	ids.sort_custom(func(a: String, b: String) -> bool: return need[a] < need[b] if need[a] != need[b] else Data.PRODUCT_IDS.find(a) < Data.PRODUCT_IDS.find(b))
	_slip = UiDay.Slip.new()
	add_child(_slip)
	_slip.size = Vector2(w - 24.0, UiDay.Slip.high() - Ui.face("small").line)
	_slip.position = Vector2(x + 12.0, floor_y() - _slip.size.y + 6.0)
	_slip.usual = {"name": "Nothing back here but mops", "text": "Order more at the computer, by the clock."} if not ids else {"name": "Behind the curtain", "text": "One box at a time." if data.get("size", 5) <= Stockroom.BOX else "Two boxes of the same go on the trolley."}
	var bay := UiBay.new()
	add_child(bay)
	move_child(bay, 0)
	bay.position = Vector2(x, 12)
	bay.size = Vector2(w, _slip.position.y - 8.0)
	bay.pad = Vector4(5, 8, 3, 2)
	var list := UiBay.List.new(7)
	bay.add_child(list)
	var shelf := UiShelf.new(COLUMNS)
	list.rows.add_child(shelf)
	for id: String in ids:
		var q := Stockroom.shelves(s, id)
		var p := Data.PRODUCTS[id]
		var g := UiGood.new(p.name, "item_" + id, func() -> void: act("take", {"id": id}))
		g.count = "×%d" % s.stock[id]
		g.note = "No shelf for it" if not q.room else "Shelf %d of %d" % [q.out, q.room]
		g.look = "behind" if not q.room else "need" if q.out <= q.room / 2 else "ticket"
		g.info = {"name": p.name, "text": "There is no shelf for it yet." if not q.room else "All of it fits." if q.room - q.out >= mini(s.stock[id], data.get("size", 5)) else "The shelf has room for %d." % (q.room - q.out) if q.room > q.out else "The shelf is full."}
		g.named(id)
		g.told.connect(func(d: Dictionary) -> void: _slip.info = d)
		shelf.add(g)
	var r := foot()
	var b: UiTicket = r.add(UiTicket.new("Back to the shop", back))
	b.key = "back"
	b.named("back")
