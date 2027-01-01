class_name UiPrompt
extends Control
## What the button would do right now: a price ticket with the key on it, standing at the thing itself.

signal used

## Set by describe(): what it is about.
var kind := ""
var _side := 0
var _at := Vector2.ZERO
var _about := Vector3.INF
var _text := ""
var _price := ""
var _picture := ""
var _ok := true
var _key := "act"
var _was := ""


func _init() -> void:
	visible = false
	mouse_filter = MOUSE_FILTER_STOP
	Ui.press(self)


## {text, price, ok, at, kind, picture} for whatever the clerk is facing, or nothing. `at` is a place in the shop. `labelled`: the
## shelf already says what is on it and how many.
static func describe(n: Night, labelled := false) -> Dictionary:
	var t: Variant = n.clerk.target
	if t == null or n.frozen or n.phase == "over":
		return {}
	var c := n.clerk
	var top := c.hands[-1] if c.hands else ""
	var o := {"text": "", "price": "", "ok": true, "at": Vector3.ZERO, "kind": t.kind, "picture": ""}
	match t.kind:
		"guest":
			var g: Guest = t.guest
			top = n.offered()
			if g.laid:
				return {}
			if not top and not g.ready and not _stopped(n, g):
				if not n.orders or g.tale or g.state == "paying":
					return {}
				o.text = "We don’t have it"
				o.key = "sorry"
				o.kind = "sorry"
			else:
				o.text = "Turn the key" if _stopped(n, g) else "Talk" if g.ready else "Give %s" % Data.PRODUCTS[top].name.to_lower()
			o.at = Vector3(1.5 if g.state == "waiting" else g.x, 0.95, g.z)
			if g.state != "waiting":
				o.kind = "person"
		"slot":
			var r: SlotRef = t.ref
			var id := r.state.product
			var behind := r.uid < 0
			var machine := Shop.is_machine(r.kind)
			o.at = Vector3(0.3 if behind else r.x, 1.2 if behind else 0.55 if r.kind == "fridge" else 0.6 if machine else 0.2, r.z + (0.0 if behind else 0.5))
			if not id:
				if not c.crate:
					return {}
				o.text = "Nothing is kept here yet" if n.rules.finite else "Nothing is kept here"
				o.ok = false
				return o
			var p := Data.PRODUCTS[id]
			var cap := Shop.cap_of(n.save, r.kind)
			var full := c.hands.size() >= n.carry
			if machine and n.rules.by_hand and (not c.crate or n.rules.finite):
				o.text = {"make": "Make a %s", "take": "Take the %s", "put": "Put the %s down"}[n.at_machine(r)] % Handmade.word(id)
				return o
			if c.crate and n.rules.finite:
				if c.filling == r:
					return {}
				o.ok = c.box == id and r.state.qty < cap
				o.text = ("Put %s on the shelf" % p.name.to_lower()) if o.ok else "The shelf is full" if c.box == id else "%s goes here" % p.name
				return o
			if c.crate and not machine and r.state.qty < cap:
				if n.save.money < p.cost:
					o.text = "No money for stock"
					o.ok = false
				else:
					o.text = "Fill up %s" % p.name.to_lower()
					o.price = Ui.euro(-minf((cap - r.state.qty) * p.cost, floorf(n.save.money / p.cost) * p.cost))
			elif full and top == id:
				o.text = "Put %s back" % p.name.to_lower()
			elif not r.state.qty:
				if labelled:
					return {}
				o.text = "%s, %d%%" % [p.name, roundi(n.brewing(r) * 100.0)] if machine else "%s, sold out" % p.name
				o.ok = false
			elif labelled:
				o.text = "Swap" if full else "Take one"
			else:
				o.text = "Swap for %s" % p.name.to_lower() if full else p.name
				o.price = "" if machine else "%d left" % r.state.qty
		"box":
			o.text = "Take the %s" % Data.PRODUCTS[t.box.id].name.to_lower() if t.box.n else "Take the empty basket"
			o.price = "%d in it" % t.box.n if t.box.n else ""
			o.at = Vector3(t.box.x, t.box.level * 0.236 + 0.3, t.box.z)
		"computer":
			o.text = "Order goods"
			o.at = Vector3(0.3, 1.2, n.where(t)[1])
		"stock":
			o.ok = c.empty or c.crate or not n.rules.orders or not n.basket_out()
			o.text = "Put the basket back" if c.empty else "Bring the empty basket back first" if not o.ok else "Put the box away" if c.crate and n.rules.finite else "Look behind the curtain" if n.rules.finite else "Put the crate back" if c.crate else "Fetch a stock crate"
			o.at = Vector3(Shop.STOCK_X, 1.1, Shop.stock_z(n.dm.d))
		"tube":
			o.text = "Fit the new bulb"
			o.at = Vector3(n.tube_at[t.i][0], 1.0, n.tube_at[t.i][1])
		"ice":
			o.text = "Salt the ice"
			o.at = Vector3(t.zone.x, 0.1, t.zone.z)
		"board":
			o.text = "Get on"
			o.at = Vector3(t.x, 1.2, Night.BUS.side)
		"punch":
			o.text = "Punch the clock" if n.house and n.house.punch else "Clock in"
			o.at = Vector3(0.2, 1.2, n.punch_clock()[1])
		"stay":
			o.text = "Stay"
			o.at = Vector3(1.4, 1.2, 1.42)
		"till":
			var g: Guest = t.guest
			o.text = "Give change" if g.short else "Take the money"
			o.picture = "small_coin_2"
			o.at = Vector3(1.5, 0.95, g.z)
		"basket":
			o.text = {"down": "Set the basket down", "in": "Into the basket", "up": "Take the basket", "full": "The basket is full"}[n.orders.at_basket()]
			o.ok = n.orders.at_basket() != "full"
			o.at = Vector3(Orders.PLACE.x, 1.1, Orders.PLACE.y)
		"invite":
			o.text = "Ask them in"
			o.kind = "person"
			o.at = Vector3(t.guest.x, 1.1, t.guest.z)
		"phone":
			o.text = "Pick up the phone"
			o.picture = "small_phone"
			o.at = Vector3(n.where(t)[0], 1.3, n.where(t)[1])
		"card":
			o.text = "Read the card"
			o.picture = "small_card"
			o.at = Vector3(0.15, 1.5, n.where(t)[1])
		"fault":
			o.text = {"fuse": "Mend the fuse", "drain": "Clear the drain", "fridge": "Mend the fridge"}.get(n.faults.now.get("kind", ""), "Mend it")
			o.picture = "small_spanner"
			o.at = Vector3(n.where(t)[0], {"fuse": 1.4, "fridge": 0.9}.get(n.faults.now.get("kind", ""), 0.1), n.where(t)[1])
		"mop":
			o.text = "Take the mop"
			o.picture = "small_mop"
			o.at = Vector3(n.where(t)[0], 0.7, n.where(t)[1])
	return o


## A tin toy that has run down, and one is standing where its key is.
static func _stopped(n: Night, g: Guest) -> bool:
	return n.quirks != null and n.quirks.of(g) == "wind" and n.quirks.knows(g.species) and not n._staff_side() and (g.wound <= 0.0 or g.ready and g.wound < 1.0)


## `at` is the thing itself in interface pixels, `keep` what should stay clear: [[Rect2, weight], ...].
func show_for(o: Dictionary, at: Vector2, inside: Rect2, keep := []) -> void:
	if not o:
		visible = false
		_was = ""
		return
	var key := "%s|%s|%s|%s|%d" % [o.text, o.price, o.ok, UiKeys.device, Ui.text_size]
	var fresh := _was == "" or not visible
	if key != _was:
		_was = key
		kind = o.kind
		_text = o.text
		_price = o.price
		_ok = o.ok
		_picture = o.get("picture", "")
		var f := Ui.face("label")
		var w := 12.0 + f.wide(_text) + (f.wide(_price) + 10.0 if _price else 0.0)
		_key = o.get("key", "act")
		var cap := UiKeys.cap(_key)
		if cap:
			w += UiKeys.wide(cap) + 4.0
		if _picture:
			w += Ui.size_of(_picture).x + 4.0
		size = Vector2(ceilf(w), maxf(22.0, f.cap + 10.0))
		queue_redraw()
	var side := _side if not fresh and o.at == _about else -1
	_about = o.at
	var best := INF
	var here := INF
	var places := _around(at, o.kind)
	for i in places.size():
		var q := _in(places[i], inside)
		var c := i * 6.0 + q.distance_to(places[i]) * 3.0
		for k: Array in keep:
			c += k[1] * Rect2(q, size).grow(1.0).intersection(k[0]).get_area()
		if i == side:
			here = c
		if c < best:
			best = c
			_side = i
	# It stays on the side it is on unless another is clearly better.
	if here < best + 120.0:
		_side = side
	var p := _in(places[_side], inside).round()
	if at != _at:
		_at = at
		queue_redraw()
	visible = true
	if fresh:
		position = p
		Ui.shove(self, Vector2(0, 5), 0.07, 2)
	elif has_meta("shove") and (get_meta("shove") as Tween).is_running():
		pass
	else:
		position = p


## Where it could stand, best first: on the counter left of whoever is being served, or under a thing, then the rest.
func _around(at: Vector2, what: String) -> Array[Vector2]:
	var below := at + Vector2(-size.x / 2.0, 5.0)
	var above := at + Vector2(-size.x / 2.0, -size.y - 5.0)
	var left := at + Vector2(-size.x - 6.0, -size.y / 2.0)
	var right := at + Vector2(6.0, -size.y / 2.0)
	if what == "guest" or what == "till" or what == "sorry":
		return [left, above, right, below]
	return [below, right, left, above]


func _in(p: Vector2, inside: Rect2) -> Vector2:
	return p.clamp(inside.position, (inside.end - size).max(inside.position))


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		used.emit()


func _draw() -> void:
	_point()
	Ui.nine(self, "ticket" if _ok else "ticket_off", Rect2(Vector2.ZERO, size))
	var ink := Ui.TEXT if _ok else Color("#26241c")
	var x := 6.0
	var cap := UiKeys.cap(_key)
	if cap:
		x += UiKeys.draw(self, cap, Vector2(x, floorf((size.y - UiKeys.HIGH) / 2.0)), "your" if _ok else "off") + 4.0
	if _picture:
		var s := Ui.size_of(_picture)
		Ui.piece(self, _picture, Vector2(x, floorf((size.y - s.y) / 2.0)), Color.WHITE if _picture.contains("coin") else ink)
		x += s.x + 4.0
	var f := Ui.face("label")
	var y := floorf((size.y - f.cap) / 2.0)
	Ui.text(self, "label", Vector2(x, y), _text, ink)
	if _price:
		var w := f.wide(_price)
		draw_rect(Rect2(size.x - w - 11.0, 4, 1, size.y - 8), Color("#cbbb97") if _ok else Color("#74715f"))
		Ui.text(self, "label", Vector2(0, y), _price, Ui.SOFT if _ok else ink, 2, size.x - 6.0)


## A small corner of the ticket turned towards what it is about.
func _point() -> void:
	if UiKeys.device == "touch":
		return
	var to := _at - position
	var paper := Color("#f3ebd5") if _ok else Color("#8d8872")
	var d := Vector2.ZERO
	var from := Vector2.ZERO
	if to.y < 0.0 or to.y > size.y:
		d = Vector2(0, -1 if to.y < 0.0 else 1)
		from = Vector2(clampf(to.x, 8.0, size.x - 8.0), 0.0 if to.y < 0.0 else size.y - 1.0)
	elif to.x < 0.0 or to.x > size.x:
		d = Vector2(-1 if to.x < 0.0 else 1, 0)
		from = Vector2(0.0 if to.x < 0.0 else size.x - 1.0, clampf(to.y, 7.0, size.y - 7.0))
	else:
		return
	from = from.floor()
	var across := Vector2(absf(d.y), absf(d.x))
	for pass_: Array in [[5, Ui.INK], [4, paper]]:
		for i: int in pass_[0]:
			var w: float = (pass_[0] - i) * 2.0 - 1.0
			var p: Vector2 = from + d * i - across * (w - 1.0) / 2.0
			draw_rect(Rect2(p, across * w + Vector2.ONE - across), pass_[1])
