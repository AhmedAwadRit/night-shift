class_name UiShelfTag
extends Control
## What stands on a shelf, in print: its picture, what it is called, what kind of thing it is, what it costs and how
## many are left. Up while somebody stands at it or points at it.

const KINDS := {
	"sandwich": "Cold food", "water": "Cold drink", "fizz": "Cold drink", "milk": "Cold drink", "coffee": "Hot drink", "hotdog": "Hot food",
	"crisps": "Snack", "biscuits": "Snack", "chocolate": "Snack", "lolly": "Frozen", "peas": "Frozen", "ice": "Frozen",
	"salt": "Food", "pickles": "Food", "newspaper": "To read", "painkillers": "Household", "socks": "Household", "bulb": "Household", "candles": "Household",
	"glue": "Household", "batteries": "Household", "foil": "Household", "fishflakes": "For pets", "birdseed": "For pets", "plantfood": "For plants",
}
const PIC := 26.0

var _name := ""
var _kind := ""
var _left := ""
var _none := false
var _picture := ""
var _was := ""
var _side := -1


func _init() -> void:
	visible = false
	mouse_filter = MOUSE_FILTER_IGNORE


static func height(r: SlotRef) -> float:
	return 2.0 if r.uid < 0 else Data.FIXTURES[r.kind].height


## `keep`: what should stay clear of it, [[Rect2, weight], ...].
func show_for(r: SlotRef, n: Night, at: Vector2, inside: Rect2, keep: Array) -> void:
	var id := r.state.product
	if not id:
		visible = false
		return
	var p := Data.PRODUCTS[id]
	var machine := Shop.is_machine(r.kind)
	var left := ("%d made" % r.state.qty if r.state.qty else "Made here") if machine and n.rules.by_hand else ("Ready" if r.state.qty else "%d%%" % roundi(n.brewing(r) * 100.0)) if machine else "%d left" % r.state.qty if r.state.qty else "Sold out"
	if n.rules.finite and not machine and Stockroom.has(n.save, id):
		left += ", %d behind" % Stockroom.has(n.save, id)
	var key := "%d.%d|%s|%s|%d" % [r.uid, r.index, id, left, Ui.text_size]
	if key != _was or not visible:
		var other := not _was.begins_with("%d.%d|%s|" % [r.uid, r.index, id]) or not visible
		_was = key
		var here := machine and n.rules.by_hand
		_name = Handmade.word(id).capitalize() if here and id == "sandwich" else p.name
		_kind = "%s  %s" % [KINDS.get(id, ""), Ui.euro(p.price + (Handmade.FRESH.get(id, 0.0) if here else 0.0))]
		_left = left
		_none = not r.state.qty and not machine
		_picture = "item_" + id
		var f := Ui.face("label")
		size = Vector2(ceilf(PIC + 12.0 + maxf(f.wide(_name), f.wide(_kind) + 12.0 + f.wide(_left))), maxf(PIC + 4.0, f.line * 2.0 + 9.0))
		queue_redraw()
		visible = true
		if other:
			_side = -1
		position = _spot(at, inside, keep)
		if other:
			Ui.shove(self, Vector2(0, 4), 0.06, 2)
		return
	if not (has_meta("shove") and (get_meta("shove") as Tween).is_running()):
		position = _spot(at, inside, keep)


## Over the shelf, or a little to one side if somebody is standing there. It stays on the side it is on unless another
## is clearly better.
func _spot(at: Vector2, inside: Rect2, keep: Array) -> Vector2:
	var best := INF
	var here := INF
	var to := Vector2.ZERO
	var stay := Vector2.ZERO
	var side := 0
	for i in 6:
		var p: Vector2 = at + [Vector2(-size.x / 2.0, -size.y - 4.0), Vector2(-14.0, -size.y - 4.0), Vector2(14.0 - size.x, -size.y - 4.0), Vector2(16.0, -size.y / 2.0),
			# Behind the counter: along the wall, where nobody stands.
			Vector2(-size.x - 8.0, -size.y - 4.0), Vector2(-size.x - 18.0, -size.y / 2.0)][i]
		p = p.clamp(inside.position, inside.end - size).round()
		var c := i * 30.0
		for k: Array in keep:
			c += k[1] * Rect2(p, size).intersection(k[0]).get_area()
		if i == _side:
			here = c
			stay = p
		if c < best:
			best = c
			to = p
			side = i
	if here < best + 400.0:
		return stay
	_side = side
	return to


func _draw() -> void:
	Ui.nine(self, "ticket", Rect2(Vector2.ZERO, size))
	Ui.stand(self, _picture, Rect2(4, 2, PIC, size.y - 6.0), Color(0.55, 0.55, 0.55, 0.7) if _none else Color.WHITE)
	var f := Ui.face("label")
	var x := PIC + 7.0
	var y := floorf((size.y - f.line - f.cap) / 2.0) - 1.0
	Ui.text(self, "label", Vector2(x, y), _name, Ui.TEXT)
	Ui.text(self, "label", Vector2(x, y + f.line), _kind, Ui.SOFT)
	Ui.text(self, "label", Vector2(0, y + f.line), _left, Ui.RED if _none else Ui.green(), 2, size.x - 6.0)
