class_name UiLook
extends Control
## What the thing in the brackets is, for whoever asks: a small card that hangs at the right edge of the screen, with its
## picture, its name and what there is to know. Up with one press of the inspect key and gone with the next, or once
## the clerk has turned to something else.

const KINDS := {
	"sandwich": "Cold food", "water": "Cold drink", "fizz": "Cold drink", "milk": "Cold drink", "coffee": "Hot drink", "hotdog": "Hot food",
	"meal": "Hot food", "noodles": "Hot food", "waffle": "Hot food", "slush": "Cold drink",
	"crisps": "Snack", "biscuits": "Snack", "chocolate": "Snack", "lolly": "Frozen", "peas": "Frozen", "ice": "Frozen",
	"salt": "Food", "pickles": "Food", "newspaper": "To read", "painkillers": "Household", "socks": "Household", "bulb": "Household", "candles": "Household",
	"glue": "Household", "batteries": "Household", "foil": "Household", "fishflakes": "For pets", "birdseed": "For pets", "plantfood": "For plants",
}
## What the ticket calls the other things that can be looked at.
const THINGS := {"stock": "stockroom", "computer": "computer", "punch": "clock", "phone": "phone", "card": "notes", "basket": "basket", "mop": "mop", "tube": "lamp", "ice": "ice"}
const PIC := 26.0
## Seconds it waits for the clerk to turn back to it.
const LINGER := 0.5

## Which thing it is about, or nothing.
var about := ""
var _d := {}
var _ink: UiInk
var _was := ""
var _off := 0.0
## Where it was hung up, and for what.
var _y := 0.0
var _hung := ""


func _init() -> void:
	visible = false
	mouse_filter = MOUSE_FILTER_IGNORE


## Two targets are one and the same thing if this is the same.
static func id_of(t: Variant) -> String:
	if t == null:
		return ""
	match t.kind:
		"slot":
			return "slot %d.%d" % [t.ref.uid, t.ref.index]
		"guest", "till", "invite":
			return "guest %d" % t.guest.id
		"box":
			return "box %s" % t.box.id
	return t.kind


## What the ticket with the key for it says.
static func verb(t: Dictionary) -> String:
	match t.kind:
		"slot":
			return "Check %s" % ("machine" if Shop.is_machine(t.ref.kind) else t.ref.kind if t.ref.kind in ["fridge", "freezer"] else "shelf")
		"guest", "till", "invite":
			return "Check customer"
		"box":
			return "Check box" if t.box.n else "Check basket"
	return ("Check %s" % THINGS.get(t.kind, "")).strip_edges()


## {picture, name, kind, left, none, text} for a target of the clerk's, or nothing if there is nothing to say about it.
static func describe(n: Night, t: Variant) -> Dictionary:
	if t == null:
		return {}
	match t.kind:
		"slot":
			return _goods(n, t.ref)
		"guest", "till", "invite":
			return _somebody(n, t.guest)
		"box":
			if not t.box.n:
				return {"name": "Empty basket", "picture": "item_crate", "text": Data.LOOK.empty}
			var p := Data.PRODUCTS[t.box.id]
			return {"name": p.name, "picture": "item_" + p.id, "kind": "A box of them", "left": "%d in it" % t.box.n, "text": p.blurb}
		"fault":
			return Data.LOOK.get(n.faults.now.get("kind", ""), {})
	return Data.LOOK.get(t.kind, {})


static func _goods(n: Night, r: SlotRef) -> Dictionary:
	var id := r.state.product
	if not id:
		return {"name": "Empty shelf", "text": Data.LOOK.bare}
	var p := Data.PRODUCTS[id]
	var machine := Shop.is_machine(r.kind)
	var here := machine and n.rules.by_hand
	var left := ("%d made" % r.state.qty if r.state.qty else "Made here") if here else ("Ready" if r.state.qty else "%d%%" % roundi(n.brewing(r) * 100.0)) if machine else "%d left" % r.state.qty if r.state.qty else "Sold out"
	if n.rules.finite and not machine and Stockroom.has(n.save, id):
		left += ", %d behind" % Stockroom.has(n.save, id)
	return {
		"name": Handmade.word(id).capitalize() if here and id == "sandwich" else p.name, "picture": "item_" + id, "left": left, "none": not r.state.qty and not machine,
		"kind": "%s, %s" % [KINDS.get(id, "Goods"), Ui.euro(p.price + (Handmade.FRESH.get(id, 0.0) if here else 0.0))], "text": p.blurb,
	}


## Only what anybody could see or hear. Who they really are, the floor says.
static func _somebody(n: Night, g: Guest) -> Dictionary:
	var name_: String = Folk.book().FOLK[g.folk].name if g.folk else "Customer"
	var o := {"name": name_, "kind": Data.LOOK.guest.get(g.state, Data.LOOK.guest.other), "text": Data.LOOK.guest.floor}
	if g.state == "waiting" and not g.ready and g.line:
		o.text = "“%s” %s" % [n.orders.words(g, g.line) if n.orders else g.line, Data.LOOK.guest.floor]
	return o


## Every frame. `edge` is its right edge, `top` where it would like to hang, `foot` what it must stay above, and `off`
## where the thing itself is, which it does not cover if there is room elsewhere along that edge.
func show_for(d: Dictionary, which: String, edge: float, top: float, foot: float, off: Rect2, dt: float) -> void:
	if not d:
		_off += dt
		if _off > LINGER:
			away()
		return
	_off = 0.0
	about = which
	var key := "%s|%s|%d|%s" % [which, d, Ui.text_size, UiKeys.device]
	if key != _was:
		_was = key
		_d = d
		var f := Ui.face("label")
		var w := 156.0 + 18.0 * Ui.text_size
		var x := PIC + 9.0 if d.get("picture", "") else 7.0
		w = maxf(w, x + maxf(f.wide(d.name), f.wide(d.get("kind", ""))) + 8.0)
		_ink = UiInk.lay(d.get("text", ""), "read", w - 15.0)
		size = Vector2(w, _top() + _ink.size.y + 9.0)
		queue_redraw()
	var fresh := not visible
	visible = true
	var low := maxf(6.0, foot - size.y - 5.0)
	var p := Vector2(edge - size.x, minf(top, low)).round()
	if fresh or which != _hung:
		_hung = which
		_y = p.y
		for y: float in [p.y, 6.0, low]:
			if not Rect2(p.x, y, size.x, size.y).grow(3.0).intersects(off):
				_y = roundf(y)
				break
	p.y = minf(_y, low)
	if fresh:
		position = p
		Ui.cue("ui_page")
		Ui.shove(self, Vector2(14, 0), 0.09, 3)
	elif not (has_meta("shove") and (get_meta("shove") as Tween).is_running()):
		position = p


func away() -> void:
	if visible:
		Ui.cue("ui_page")
	visible = false
	about = ""
	_was = ""
	_off = 0.0


func rect() -> Rect2:
	return Rect2(position, size)


func _top() -> float:
	var f := Ui.face("label")
	return maxf(PIC + 8.0 if _d.get("picture", "") else 0.0, 8.0 + f.line * (1.0 + float(_d.has("kind")) + float(_d.has("left"))) + 2.0)


func _draw() -> void:
	Ui.nine(self, "ticket", Rect2(Vector2.ZERO, size))
	var f := Ui.face("label")
	var x := 7.0
	if _d.get("picture", ""):
		Ui.stand(self, _d.picture, Rect2(5, 5, PIC, PIC), Color(0.55, 0.55, 0.55, 0.7) if _d.get("none", false) else Color.WHITE)
		x = PIC + 9.0
	var y := 7.0
	Ui.text(self, "label", Vector2(x, y), _d.name, Ui.TEXT)
	if _d.has("kind"):
		y += f.line
		Ui.text(self, "label", Vector2(x, y), _d.kind, Ui.SOFT)
	if _d.has("left"):
		y += f.line
		Ui.text(self, "label", Vector2(x, y), _d.left, Ui.RED if _d.get("none", false) else Ui.green())
	var t := _top()
	Ui.dashes(self, Vector2(6, t - 3.0), size.x - 12.0)
	_ink.draw(self, Vector2(7, t + 3.0), Ui.TEXT)
