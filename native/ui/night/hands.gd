class_name UiHands
extends UiRail
## What you are carrying: their tickets, taken off the shelf with them, standing at your left hand. The first is the
## one you would give; the rest are in the order they come up.

signal picked(i: int)

var _was := ""


class Held:
	extends UiTicket
	var id := ""
	var ahead := false
	## It was hot, and is not any more.
	var gone := false
	## It has been in the microwave.
	var hot := false

	func _get_minimum_size() -> Vector2:
		if not ahead:
			return Vector2(32, 30 + foot)
		var w := maxf(Ui.face("label").wide(text), Ui.face("tiny").wide(under) + (UiKeys.wide(UiKeys.cap(key)) + 3.0 if key else 0.0))
		return Vector2(36.0 + ceilf(w) + 6.0, maxf(36.0, Ui.face("label").line + (18.0 if under else 0.0) + 8.0) + foot)

	func _draw() -> void:
		var y := -2.0 if is_hovered() else 0.0
		Ui.nine(self, "ticket" if ahead else "ticket_behind", Rect2(0, y, size.x, size.y - y))
		var room := size.y - foot
		Ui.piece(self, "item_" + id, Vector2(4, y + floorf((room - 24.0) / 2.0)), (Color.WHITE if ahead else Color(0.86, 0.86, 0.82)) * (Color(0.66, 0.78, 0.98) if gone else Color.WHITE))
		if gone:
			# No steam left, and a flake on it.
			var at := Vector2(20, y + floorf((room - 24.0) / 2.0) - 1.0)
			draw_rect(Rect2(at - Vector2.ONE, Vector2(11, 11)), Color("#e9f3fb"))
			Ui.piece(self, "small_cold", at, Color("#2c6ea8"))
		if hot:
			var at := Vector2(20, y + floorf((room - 24.0) / 2.0) - 1.0)
			draw_rect(Rect2(at - Vector2.ONE, Vector2(11, 11)), Color("#fbe9d9"))
			for i in 3:
				for j in 7:
					draw_rect(Rect2(at + Vector2(1.0 + i * 3.0 + (1.0 if (j / 2 + i) % 2 else 0.0), 1.0 + j), Vector2.ONE), Color("#c8502e"))
		if not ahead:
			return
		var high := Ui.face("label").cap + (16.0 if under else 0.0)
		var top := y + floorf((room - high) / 2.0)
		Ui.text(self, "label", Vector2(34, top), text)
		if under:
			var x := 34.0
			top += Ui.face("label").cap + 2.0
			if key:
				x += UiKeys.draw(self, UiKeys.cap(key), Vector2(x, top)) + 3.0
			Ui.text(self, "tiny", Vector2(x, top + 8.0 - floorf(Ui.face("tiny").cap / 2.0) - 1.0), under, Ui.SOFT)


## What they are in: the hand basket, and how full it is.
class In:
	extends Control
	var n := 0

	func _init(n_: int) -> void:
		n = n_
		mouse_filter = MOUSE_FILTER_IGNORE

	func _get_minimum_size() -> Vector2:
		return Vector2(maxf(15.0, Ui.face("tiny").wide("%d/%d" % [n, Orders.HOLDS]) + 2.0), 30)

	func _draw() -> void:
		Ui.piece(self, "small_basket", Vector2(floorf((size.x - 9.0) / 2.0), size.y - 21.0 - Ui.face("tiny").cap), Ui.MINT)
		Ui.text(self, "tiny", Vector2(0, size.y - 9.0 - Ui.face("tiny").cap), "%d/%d" % [n, Orders.HOLDS], Ui.MINT, 1, size.x)


func _init() -> void:
	super()
	side = 6.0
	gap = 3.0


func refresh(n: Night) -> void:
	var c := n.clerk
	# What is in the basket on the counter is shown while it is within reach.
	var near := n.orders != null and n.orders.at_hand() != ""
	var held: Array[String] = n.orders.inside if near else c.hands
	var ways: Array[Dictionary] = n.orders.made if near else c.made
	var cold := ways.filter(Orders.cold).size()
	var hot := ways.filter(func(m: Dictionary) -> bool: return m.get("warm", 0.0) > 0.0)
	# In the basket, on the arm or on the counter.
	var basket := n.orders != null and Orders.owns(n.save) and held.size() > 0 and (near or not n.orders.stands)
	var key := "%s|%d|%s|%d|%d|%s|%s|%d|%s|%d" % [",".join(held), c.crate, UiKeys.device, Ui.text_size, ways.size(), c.empty, near, cold, basket, hot.size()]
	if key == _was:
		return
	var came := _was.count(",") < key.count(",") or (not _was.get_slice("|", 0) and held) or (c.crate and _was.get_slice("|", 1) == "0")
	# A box being emptied is the same box.
	if c.box and _was.get_slice("|", 1) != "0":
		came = false
	_was = key
	for t in get_children():
		remove_child(t)
		t.queue_free()
	if c.crate:
		var t := Held.new("Stock crate")
		t.id = "crate"
		t.ahead = true
		t.under = "Fills %d shelves" % c.crate if c.crate > 1 else "Fills one shelf"
		if c.box:
			t.id = c.box
			t.text = "%d × %s" % [c.crate, Data.PRODUCTS[c.box].name.to_lower()]
			t.under = "Set it down" if UiKeys.device != "touch" else ""
			t.key = "cycle" if t.under else ""
		_stand(t, came)
	elif c.empty:
		var t := Held.new("Empty basket")
		t.id = "crate"
		t.ahead = true
		t.under = "Back behind the curtain"
		_stand(t, false)
	elif held:
		var made := ways.map(func(m: Dictionary) -> String: return m.id)
		var gone := ways.filter(Orders.cold).map(func(m: Dictionary) -> String: return m.id)
		var warm := hot.map(func(m: Dictionary) -> String: return m.id)
		if basket:
			add(In.new(held.size()))
		for i in range(held.size() - 1, -1, -1):
			var id: String = held[i]
			var t := Held.new(Data.PRODUCTS[id].name)
			t.id = id
			if warm.has(id):
				warm.erase(id)
				t.text = "Hot " + t.text.to_lower()
				t.hot = true
			if made.has(id) and not t.hot:
				# What was made here goes by its own name.
				made.erase(id)
				t.text = Handmade.word(id).capitalize() if id == "sandwich" else t.text
			t.ahead = i == held.size() - 1
			if gone.has(id):
				gone.erase(id)
				t.gone = true
			if t.ahead and held.size() > 1 and UiKeys.device != "touch":
				t.key = "cycle"
				t.under = "next item"
			if t.ahead and t.gone:
				t.key = ""
				t.under = "gone cold"
			t.pressed.connect(func() -> void: picked.emit(i))
			_stand(t, came and t.ahead)
	visible = get_child_count() > 0


func _stand(t: Held, came: bool) -> void:
	t.focus_mode = FOCUS_NONE
	add(t)
	if came:
		# Pushed in from above, once the row has been laid out.
		(func() -> void:
			if is_instance_valid(t) and t.is_inside_tree():
				Ui.shove(t, Vector2(0, -8), 0.1)).call_deferred()
