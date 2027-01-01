class_name Orders
extends RefCounted
## More than one thing at a time. From the fourth night some people want something for somebody at home as well, and say
## so in plain words: only what they came in for has to be worked out. To go with it there is a hand basket for three
## things. It hangs on the clerk's arm, or it stands on the counter and things are handed out of it from there.
##
## Packets can wait in it all night. What was made hot by hand goes cold, until the basket has a lining.
##
## And the clerk can say that the shop has not got something. That costs the sale and nothing else. Saying so when it is
## there is a mistake like any other.
##
## Tells: {e: "half", g, id} for each thing but the last, {e: "basket", on, n} when it is set down or taken up,
## {e: "sorry", g, right, ids}.

const FROM := 4
const CHANCE := 0.26
const HOLDS := 3
## Seconds until something hot is not.
const COLD := 75.0
## Where it stands on the counter, as x and z.
const PLACE := Vector2(1.36, 2.6)
## Ways of wanting things that a list of them would make a mess of.
const PLAIN: Array[String] = ["", "slow", "hot", "invited", "wind"]

var _n: Night
var _luck := RandomNumberGenerator.new()
## Nobody has had a big order yet, on the night they begin.
var _due := false
## On the counter rather than on the arm, and what is in it then. The last one is offered first.
var stands := false
var inside: Array[String] = []
var made: Array[Dictionary] = []


func _init(n: Night, seed_: int) -> void:
	_n = n
	_luck.seed = hash([seed_, "orders"])
	_due = n.save.night == FROM


static func owns(s: Save) -> bool:
	return s.up.get("basket", 0) > 0


func carry() -> int:
	return HOLDS if owns(_n.save) and not stands else 1 + int(Shop.has(_n.save, "frost"))


func step(dt: float) -> void:
	if _n.save.up.get("basket", 0) > 1:
		return
	for all: Array in [_n.clerk.made, made]:
		for m: Dictionary in all:
			m.age = m.get("age", 0.0) + dt


static func cold(m: Dictionary) -> bool:
	return m.get("age", 0.0) > COLD and Data.PRODUCTS[m.id].tags.has("hot")


# ------------------------------------------------------------- the basket

## Something in it, and within reach of whoever stands behind the counter with nothing in their hands.
func at_hand() -> String:
	return inside[-1] if stands and inside and not _n.clerk.hands and _n._staff_side() else ""


## What would be handed over now.
func offered() -> String:
	return _n.clerk.hands[-1] if _n.clerk.hands else at_hand()


## What using it does: "down", "in", "up" or "full".
func at_basket() -> String:
	if not stands:
		return "down"
	if _n.clerk.hands:
		return "in" if inside.size() < HOLDS else "full"
	return "up"


func use() -> void:
	var c := _n.clerk
	match at_basket():
		"down":
			stands = true
			inside = c.hands.duplicate()
			made = c.made.duplicate()
			c.hands.clear()
			c.made.clear()
		"in":
			_into()
		"up":
			stands = false
			c.hands = inside.duplicate()
			c.made = made.duplicate()
			inside.clear()
			made.clear()
		"full":
			_n._emit({"e": "basket-full"})
			return
	_n._emit({"e": "basket", "on": stands, "n": inside.size()})


## The top one out of it into the hand, for as long as it takes to hold it out. True if there was one.
func reach() -> bool:
	if not at_hand():
		return false
	var id: String = inside.pop_back()
	_n.clerk.hands.append(id)
	for i in range(made.size() - 1, -1, -1):
		if made[i].id == id:
			_n.clerk.made.append(made.pop_at(i))
			break
	return true


## Nobody wanted it.
func back() -> void:
	if _n.clerk.hands and inside.size() < HOLDS:
		_into()


func _into() -> void:
	var c := _n.clerk
	var id: String = c.hands.pop_back()
	inside.append(id)
	for i in range(c.made.size() - 1, -1, -1):
		if c.made[i].id == id:
			made.append(c.made.pop_at(i))
			break


func turn(by: int) -> void:
	if at_hand() and inside.size() > 1:
		if by > 0:
			inside.push_front(inside.pop_back())
		else:
			inside.push_back(inside.pop_front())


## Everything in it goes back where it lives, and it hangs on the arm again.
func put_away() -> void:
	if stands:
		use()


# ------------------------------------------------------------- big orders

func more(g: Guest) -> void:
	if _n.save.night < FROM or g.also or g.main or g.folk or g.duty or g.stays or g.tale:
		return
	if _n.quirks and not PLAIN.has(_n.quirks.of(g)):
		return
	if not _due and _luck.randf() > CHANCE + 0.015 * minf(10.0, _n.save.night - FROM):
		return
	var here := _on_sale(g)
	if here.size() < 2:
		return
	for i in 1 + int(_luck.randf() < (0.0 if _due else 0.35)):
		g.also.append(here.pop_at(_luck.randi() % here.size()))
	_due = false


## What they could take along: packets, of which there is more than the last one, and nothing that does them harm.
func _on_sale(g: Guest) -> Array[String]:
	var out: Array[String] = []
	for s in _n.slots:
		var id := s.state.product
		if not id or Shop.is_machine(s.kind) or out.has(id) or id == g.want().item or Night._upsets(id, g.species) or Handmade.makes(id) or not Data.ALSO.things.has(id):
			continue
		if s.state.qty > 1:
			out.append(id)
	return out


static func things(ids: Array) -> String:
	var all := ids.map(func(id: String) -> String: return Data.ALSO.things.get(id, Data.PRODUCTS[id].name.to_lower()))
	return all[0] if all.size() == 1 else "%s and %s" % [", ".join(all.slice(0, -1)), all[-1]]


## All they say, or what is still missing of it.
func words(g: Guest, first: String) -> String:
	if not g.also:
		return first
	if g.main:
		return Data.ALSO.rest % things(g.also)
	return "%s %s" % [first, Data.ALSO.and[g.seed % Data.ALSO.and.size()] % things(g.also)]


## One of the things they take along. True if it was one.
func takes_along(g: Guest, id: String) -> bool:
	if not g.also.has(id) or not g.main and id == g.want().item:
		return false
	_n.clerk.hands.pop_back()
	g.also.erase(id)
	g.so_far += _n._price(g, id, false)
	_n.tally.cost += Data.PRODUCTS[id].cost
	_part(g, id)
	return true


## What they came in for, when there is more to come. True if there is.
func keeps(g: Guest, id: String, how: Dictionary, fresh: bool) -> bool:
	if not g.also:
		return false
	g.main = {"id": id, "how": how, "fresh": fresh}
	_part(g, id)
	return true


func _part(g: Guest, id: String) -> void:
	g.t = 0.0
	g.last = id
	if g.main and not g.also:
		_n._takes(g, g.main.id, g.main.how, g.main.fresh)
		return
	g.says = Guest.Says.new(words(g, g.line), "ask")
	_n._emit({"e": "half", "g": g, "id": id})


# ------------------------------------------------------------- we haven't got it

func wanted(g: Guest) -> Array[String]:
	var out := g.also.duplicate()
	if not g.main:
		out.push_front(g.want().item)
	return out


func in_shop(id: String) -> bool:
	if _n.clerk.hands.has(id) or inside.has(id) or Stockroom.has(_n.save, id) or _n.save.loose.get(id, 0) > 0:
		return true
	return _n.slots.any(func(s: SlotRef) -> bool: return s.state.product == id and (s.state.qty > 0 or Shop.is_machine(s.kind)))


func sorry(g: Guest) -> void:
	if g.state != "waiting" and g.state != "stranded" or g.ready or g.tale or g.laid:
		return
	var short := wanted(g).filter(func(id: String) -> bool: return not in_shop(id))
	g.t = 0.0
	if not short:
		g.tries += 1
		_n._lose_streak()
		g.says = Guest.Says.new(Data.ALSO.there % (Data.ALSO.rest % things(g.also) if g.main else g.want().hint), "hint")
		_n._emit({"e": "sorry", "g": g, "right": false, "ids": []})
		if _n.danger:
			_n.danger.slip("wrong", g)
		return
	_n.tally.sorry += 1
	for id: String in short:
		_n.tally.lost += Data.PRODUCTS[id].price
		g.also.erase(id)
	_n._emit({"e": "sorry", "g": g, "right": true, "ids": short})
	if g.main or not g.want().item in short:
		if g.main and not g.also:
			_n._takes(g, g.main.id, g.main.how, g.main.fresh)
		else:
			g.says = Guest.Says.new("%s %s" % [Data.ALSO.without, words(g, g.line)], "ask")
		return
	if g.so_far > 0.0:
		# What they have in their bag already they pay for, to the cent.
		_n.save.money += g.so_far
		_n.tally.sales += g.so_far
		g.so_far = 0.0
	_n._depart(g)
	g.says = Guest.Says.new(Data.ALSO.none[g.seed % Data.ALSO.none.size()], "note")
