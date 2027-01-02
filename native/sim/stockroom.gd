class_name Stockroom
extends RefCounted
## What is behind the curtain: pieces of everything, in boxes, what has been ordered and not come yet, and what the
## supplier has. Only numbers, kept in the save. A box on the floor or in somebody's arms is the night's business.
##
## Nothing is made or lost here: a piece is on a shelf, in a box, behind the curtain, in somebody's hands, or sold.

## Pieces in a box. One fills a shelf.
const BOX := 5
## What it costs to have the van come the same night.
const EXPRESS := 3.0
## More than anybody has room for.
const MOST := 200
## How the supplier sorts things, and in this order.
const SHEETS := {
	"Food": ["sandwich", "pickles", "salt", "ice", "peas", "lolly"],
	"Drinks": ["water", "fizz", "milk"],
	"Sweet and salty": ["crisps", "biscuits", "chocolate"],
	"Household": ["newspaper", "painkillers", "socks", "bulb", "candles", "batteries", "glue", "foil"],
	"Animals": ["fishflakes", "plantfood", "birdseed"],
}


## From now on this game counts what it has. One box of everything it has a shelf for to begin with, so that a game from
## before there was a stockroom is not left with nothing.
static func open_up(s: Save) -> void:
	if s.finite:
		return
	s.finite = true
	for r in Shop.all_slots(s):
		if r.state.product and not Shop.is_machine(r.kind) and not s.stock.has(r.state.product):
			s.stock[r.state.product] = BOX


static func has(s: Save, id: String) -> int:
	return s.stock.get(id, 0)


static func put(s: Save, id: String, n: int) -> void:
	if id and n > 0:
		s.stock[id] = has(s, id) + n


## As many as there are, up to `n`. Returns how many that was.
static func fetch(s: Save, id: String, n: int) -> int:
	var got := mini(n, has(s, id))
	if got <= 0:
		return 0
	s.stock[id] -= got
	if not s.stock[id]:
		s.stock.erase(id)
	return got


## {out, room}: pieces on the shelves that sell it, and how many would fit on them altogether.
static func shelves(s: Save, id: String) -> Dictionary:
	var o := {"out": 0, "room": 0}
	for r in Shop.all_slots(s):
		if r.state.product == id and not Shop.is_machine(r.kind):
			o.out += r.state.qty
			o.room += Shop.cap_of(s, r.kind)
	return o


## Everything the supplier has by now.
static func sold(s: Save) -> Array[String]:
	var out: Array[String] = []
	for sheet: String in SHEETS:
		for id: String in SHEETS[sheet]:
			if Data.PRODUCTS[id].night <= s.night:
				out.append(id)
	return out


static func box_price(id: String) -> float:
	return Data.PRODUCTS[id].cost * BOX


## What {id: boxes} comes to, without the van.
static func total(cart: Dictionary) -> float:
	var c := 0.0
	for id: String in cart:
		c += box_price(id) * cart[id]
	return c


## Pays for it. `express`: with the van tonight, and then the night has to send it (Night.send_van). Otherwise it comes
## before the next opening. False if there is not enough in the till, and then nothing has changed.
static func order(s: Save, cart: Dictionary, express := false) -> bool:
	var c := total(cart) + (EXPRESS if express else 0.0)
	if not total(cart) or c > s.money + 0.001:
		return false
	s.money -= c
	if not express:
		for id: String in cart:
			if cart[id] > 0:
				s.ordered[id] = mini(MOST, s.ordered.get(id, 0) + cart[id] * BOX)
	return true


## Takes an order back that has not come yet: all of it, for what it cost.
static func cancel(s: Save) -> float:
	var back := 0.0
	for id: String in s.ordered:
		back += Data.PRODUCTS[id].cost * s.ordered[id]
	s.ordered.clear()
	s.money += back
	return back


## What the supplier gives for something they have sold once already.
const BACK := 0.8


## How many of these would go back, up to a box of them: from behind the curtain first, then off the shelves.
static func spare(s: Save, id: String) -> int:
	return mini(BOX, has(s, id) + shelves(s, id).out)


static func worth(s: Save, id: String) -> float:
	return snappedf(spare(s, id) * Data.PRODUCTS[id].cost * BACK, 0.01)


## A box of it goes back to the supplier, at once and for less than it cost. Returns what came into the till.
static func send_back(s: Save, id: String) -> float:
	var sum := worth(s, id)
	var left := spare(s, id)
	left -= fetch(s, id, left)
	while left > 0:
		var full: SlotRef = null
		for r in Shop.all_slots(s):
			if r.state.product == id and not Shop.is_machine(r.kind) and (not full or r.state.qty > full.state.qty):
				full = r
		full.state.qty -= 1
		left -= 1
	s.money += sum
	return sum


## Boxes that would fill every shelf again, as far as the money goes: what tonight is known to need first, and of that
## one more behind the curtain. `keep`: what has to stay in the till.
static func usual(s: Save, keep := 0.0) -> Dictionary:
	var cart := {}
	var left := s.money - keep
	var wanted := Shop.wanted_by(s.night, true)
	# Every shelf first, then the spare boxes.
	for turn: Array in [[true, 0], [false, 0], [true, BOX]]:
		for id in sold(s):
			var room: int = shelves(s, id).room
			if not room or wanted.has(id) != turn[0]:
				continue
			var there: int = shelves(s, id).out + has(s, id) + s.loose.get(id, 0) + s.ordered.get(id, 0) + cart.get(id, 0) * BOX
			while there < room + turn[1] - 2 and left >= box_price(id):
				cart[id] = cart.get(id, 0) + 1
				there += BOX
				left -= box_price(id)
	return cart


## What is for sale here and is nowhere: not on its shelf, not behind the curtain, not in a box on the floor, not on its way.
static func gone(s: Save) -> Array[String]:
	var out: Array[String] = []
	for r in Shop.all_slots(s):
		var id := r.state.product
		if id and not Shop.is_machine(r.kind) and not out.has(id) and not shelves(s, id).out and not has(s, id) and not s.ordered.get(id, 0) and not s.loose.get(id, 0):
			out.append(id)
	return out
