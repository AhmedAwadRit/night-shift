class_name UiPrompt
extends Control
## What the buttons would do right now: price tickets with the key on them, side by side in one line at the bottom of
## the screen. Always there and never over the shop. Which thing they are about, the brackets round it say.

## Clicked: the action of that ticket, `act`, `sorry` or `inspect`.
signal used(key: String)

const GAP := 4.0

var _items: Array[Dictionary] = []
var _boxes: Array[Rect2] = []
var _was := ""


func _init() -> void:
	visible = false
	mouse_filter = MOUSE_FILTER_IGNORE


## {text, price, ok, key, kind, picture, more} for whatever the clerk is facing, or nothing. `more`: what other keys would
## do there, [{text, key}, ...]. What is on a shelf it does not say: for that there is UiLook.
static func describe(n: Night) -> Dictionary:
	var o := _main(n)
	var t: Variant = n.clerk.target
	if t == null or n.frozen or n.phase == "over":
		return {}
	var id := n.goes_back(t)
	if id:
		# Which one it is matters only when there is more than one kind.
		var which: String = "it" if n.clerk.hands.count(id) == n.clerk.hands.size() else Data.PRODUCTS[id].name.to_lower()
		var put := {"text": ("Put %s back" if t.kind == "slot" else "Put %s away") % which, "key": "sorry"}
		if not o or o.get("back", false):
			# With full hands the key that takes things puts them back as well. The other one does so at any time.
			return {"text": put.text, "price": "", "ok": true, "kind": t.kind, "picture": "", "key": "act" if o else "sorry", "more": []}
		o.more = [put]
	return o


static func _main(n: Night) -> Dictionary:
	var t: Variant = n.clerk.target
	if t == null or n.frozen or n.phase == "over":
		return {}
	var c := n.clerk
	var top := c.hands[-1] if c.hands else ""
	var o := {"text": "", "price": "", "ok": true, "kind": t.kind, "picture": "", "more": []}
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
		"slot":
			var r: SlotRef = t.ref
			var id := r.state.product
			var machine := Shop.is_machine(r.kind)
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
				var what := n.at_machine(r)
				var word := Handmade.word(id)
				o.text = {"make": "Make %s" if _many(word) else "Make a %s", "take": "Take the %s", "put": "Put the %s down"}[what] % word
				o.back = what == "put"
				return o
			if c.crate and n.rules.finite:
				if c.filling == r:
					return {}
				o.ok = c.box == id and r.state.qty < cap
				o.text = ("Put %s on the shelf" % p.name.to_lower()) if o.ok else "The shelf is full" if c.box == id else ("%s go here" if _many(p.name) else "%s goes here") % p.name
				return o
			if c.crate and not machine and r.state.qty < cap:
				if n.save.money < p.cost:
					o.text = "No money for stock"
					o.ok = false
				else:
					o.text = "Fill up %s" % p.name.to_lower()
					o.price = Ui.euro(-minf((cap - r.state.qty) * p.cost, floorf(n.save.money / p.cost) * p.cost))
			elif full and top == id:
				o.text = "Put it back"
				o.back = true
			elif not r.state.qty:
				o.text = "%d%%" % roundi(n.brewing(r) * 100.0) if machine else "Sold out"
				o.ok = false
			else:
				o.text = "Swap" if full else "Take one"
		"box":
			o.text = "Take the %s" % Data.PRODUCTS[t.box.id].name.to_lower() if t.box.n else "Take the empty basket"
			o.price = "%d in it" % t.box.n if t.box.n else ""
		"computer":
			o.text = "Order goods"
		"oven":
			o.text = "Warm it up"
		"stock":
			o.ok = c.empty or c.crate or not n.rules.orders or not n.basket_out()
			o.text = "Put the basket back" if c.empty else "Bring the empty basket back first" if not o.ok else "Put the box away" if c.crate and n.rules.finite else "Look behind the curtain" if n.rules.finite else "Put the crate back" if c.crate else "Fetch a stock crate"
		"tube":
			o.text = "Fit the new bulb"
		"ice":
			o.text = "Salt the ice"
		"board":
			o.text = "Get on"
		"punch":
			o.text = "Punch the clock" if n.house and n.house.punch else "Clock in"
		"stay":
			o.text = "Stay"
		"till":
			var g: Guest = t.guest
			o.text = "Give change" if g.short else "Take the money"
			o.picture = "small_coin_2"
		"basket":
			o.text = {"down": "Set the basket down", "in": "Into the basket", "up": "Take the basket", "full": "The basket is full"}[n.orders.at_basket()]
			o.ok = n.orders.at_basket() != "full"
		"invite":
			o.text = "Ask them in"
			o.kind = "person"
		"phone":
			o.text = "Pick up the phone"
			o.picture = "small_phone"
		"card":
			o.text = "Read Odete’s notes"
			o.picture = "small_card"
		"fault":
			o.text = {"fuse": "Mend the fuse", "drain": "Clear the drain", "fridge": "Mend the fridge"}.get(n.faults.now.get("kind", ""), "Mend it")
			o.picture = "small_spanner"
		"mop":
			o.text = "Take the mop"
			o.picture = "small_mop"
	return o


## A tin toy that has run down, and one is standing where its key is.
static func _stopped(n: Night, g: Guest) -> bool:
	return n.quirks != null and n.quirks.of(g) == "wind" and n.quirks.knows(g.species) and not n._staff_side() and (g.wound <= 0.0 or g.ready and g.wound < 1.0)


## `o` as it comes from describe(). How much room it takes is known after this, and show_for() puts it somewhere.
func take(o: Dictionary) -> void:
	_items.clear()
	if o:
		if o.text:
			_items.append(o)
		for m: Dictionary in o.get("more", []):
			_items.append(m)
	if not _items:
		visible = false
		_was = ""
		return
	var key := "%s|%d" % [UiKeys.device, Ui.text_size]
	for i in _items:
		key += "|%s|%s|%s|%s" % [i.text, i.get("price", ""), i.get("ok", true), i.get("key", "act")]
	if key != _was:
		_was = key
		_lay()


## `mid` is the middle of the line and `foot` its lower edge, `inside` what it may take up.
func show_for(mid: float, foot: float, inside: Rect2) -> void:
	if not _items:
		return
	var fresh := not visible
	visible = true
	var p := Vector2(mid - size.x / 2.0, foot - size.y).clamp(inside.position, (inside.end - size).max(inside.position)).round()
	if fresh:
		position = p
		Ui.shove(self, Vector2(0, 5), 0.07, 2)
	elif not (has_meta("shove") and (get_meta("shove") as Tween).is_running()):
		position = p


func _lay() -> void:
	_boxes.clear()
	for c in get_children():
		remove_child(c)
		c.queue_free()
	var f := Ui.face("label")
	var high := maxf(30.0 if UiKeys.device == "touch" else 22.0, f.cap + 10.0)
	var x := 0.0
	for i in _items:
		var w := 12.0 + f.wide(i.text) + (f.wide(i.price) + 10.0 if i.get("price", "") else 0.0)
		var cap := UiKeys.cap(i.get("key", "act"))
		if cap:
			w += UiKeys.wide(cap) + (4.0 if i.text else 0.0)
		if i.get("picture", ""):
			w += Ui.size_of(i.picture).x + 4.0
		var r := Rect2(x, 0, ceilf(w), high)
		_boxes.append(r)
		x = r.end.x + GAP
		# The gaps between them belong to the shop.
		var b := Control.new()
		b.position = r.position
		b.size = r.size
		Ui.press(b)
		b.gui_input.connect(func(e: InputEvent) -> void:
			if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
				b.accept_event()
				used.emit(i.get("key", "act")))
		add_child(b)
	size = Vector2(x - GAP, high)
	queue_redraw()


func _draw() -> void:
	for k in _items.size():
		var i := _items[k]
		var r := _boxes[k]
		var ok: bool = i.get("ok", true)
		Ui.nine(self, "ticket" if ok else "ticket_off", r)
		var ink := Ui.TEXT if ok else Color("#26241c")
		var x := r.position.x + 6.0
		var cap := UiKeys.cap(i.get("key", "act"))
		if cap:
			# The one that matters most is the one in colour.
			x += UiKeys.draw(self, cap, Vector2(x, floorf((size.y - UiKeys.HIGH) / 2.0)), "off" if not ok else "your" if k == 0 else "") + 4.0
		var picture: String = i.get("picture", "")
		if picture:
			var s := Ui.size_of(picture)
			Ui.piece(self, picture, Vector2(x, floorf((size.y - s.y) / 2.0)), Color.WHITE if picture.contains("coin") else ink)
			x += s.x + 4.0
		var f := Ui.face("label")
		var y := floorf((size.y - f.cap) / 2.0)
		Ui.text(self, "label", Vector2(x, y), i.text, ink)
		var price: String = i.get("price", "")
		if price:
			draw_rect(Rect2(r.end.x - f.wide(price) - 11.0, 4, 1, size.y - 8), Color("#cbbb97") if ok else Color("#74715f"))
			Ui.text(self, "label", Vector2(r.position.x, y), price, Ui.SOFT if ok else ink, 2, r.size.x - 6.0)


## Batteries go here, a light bulb goes here.
static func _many(word: String) -> bool:
	return word.ends_with("s") and not word.ends_with("ss")
