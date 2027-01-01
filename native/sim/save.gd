class_name Save
extends RefCounted
## Everything that survives until tomorrow: the building, its contents, and who trusts you.


class Style:
	@warning_ignore("shadowed_global_identifier")
	var floor := "lino"
	var floor_pal := 0
	var wall := "dado"
	var wall_pal := 0
	var counter := "#c8553d"
	var apron := "#e4572e"
	var sign := "BAY 4"
	var sign_color := "#e4572e"


const V := 1

## The night about to be worked.
var night := 1
var money := Shop.START_MONEY
var fixtures: Array[Placed] = []
var backbar: Array[SlotState] = []
## Levels bought, by upgrade.
var up: Dictionary[String, int] = {}
var style := Style.new()
var trust: Dictionary[String, float] = {}
## Answers worked out so far, as "species.need".
var learned: Array[String] = []
## Species whose bad reaction has been seen.
var burned: Array[String] = []
## Species that have been served at least once.
var met: Array[String] = []
## Things handed back, in order.
var found: Array[String] = []
var name := ""
## How it ended, if it has: stayed or left.
var ended := ""
var revealed := false
## One entry a night: night, served, total, takings, goals.
var history: Array[Dictionary] = []
var next_uid := 6
@warning_ignore("shadowed_global_identifier")
var seed := 1
## One-off prompts already shown.
var taught: Array[String] = []
## What people remember, by who they are. See Folk.
var folk: Dictionary = {}
## Furniture paid for and not in the shop, by kind.
var stored: Dictionary[String, int] = {}
## What hangs or stands where, by place. See Data.HOOKS. A place that isn't in here is as it was when you came.
var hung: Dictionary[String, String] = {}
## Small things and clothes that have been paid for: "decor.ferns", "hat.cap".
var owned: Array[String] = []
## What the clerk looks like, by part. Whatever isn't in here is as it was when you came.
var look: Dictionary = {}
## Goods are counted, and none of this means anything until they are: see Stockroom.
var finite := false
## Pieces behind the curtain, and pieces paid for that come before the next opening.
var stock: Dictionary[String, int] = {}
var ordered: Dictionary[String, int] = {}
## What Odete has lent, and has not had back yet. See Daytime.borrow.
var owed := 0.0
## Pieces in boxes about the shop, while a night is under way. On the disk they are behind the curtain.
var loose: Dictionary[String, int] = {}
## How often this night has been lost already. See Danger.candles.
var again := 0


## The shape the browser version keeps, key for key, so that either can be read the same way.
func to_data() -> Dictionary:
	var out := {
		"v": V, "night": night, "money": money,
		"fixtures": fixtures.map(func(f: Placed) -> Dictionary: return {"uid": f.uid, "kind": f.kind, "x": f.x, "z": f.z, "rot": f.rot, "slots": f.slots.map(_slot_data)}),
		"backbar": backbar.map(_slot_data), "up": up.duplicate(),
		"style": {
			"floor": style.floor, "floorPal": style.floor_pal, "wall": style.wall, "wallPal": style.wall_pal,
			"counter": style.counter, "apron": style.apron, "sign": style.sign, "signColor": style.sign_color,
		},
		"trust": trust.duplicate(), "learned": learned.duplicate(), "burned": burned.duplicate(), "met": met.duplicate(), "found": found.duplicate(),
		"name": name, "ended": ended, "revealed": revealed, "history": history.duplicate(true), "nextUid": next_uid, "seed": seed, "taught": taught.duplicate(),
	}
	# Nothing the browser version would not know, unless there is something in it.
	for k: String in ["folk", "stored", "hung", "owned", "look"]:
		if get(k):
			out[k] = get(k).duplicate(true)
	if finite:
		var all := stock.duplicate()
		for id in loose:
			all[id] = all.get(id, 0) + loose[id]
		out.stock = all
		out.ordered = ordered.duplicate()
	if owed > 0.0:
		out.owed = owed
	if again > 0:
		out.again = again
	return out


static func _slot_data(s: SlotState) -> Dictionary:
	return {"product": s.product if s.product else null, "qty": s.qty}


## Reads what to_data wrote. Whatever is missing keeps its starting value. SaveIo checks
## a file before it comes this far; this only turns it into the right kinds of thing.
static func from_data(d: Dictionary) -> Save:
	var s := Save.new()
	s.night = d.get("night", s.night)
	s.money = d.get("money", s.money)
	for f: Dictionary in d.get("fixtures", []):
		s.fixtures.append(Placed.new(f.uid, f.kind, f.x, f.z, f.rot, _slots(f.slots)))
	s.backbar = _slots(d.get("backbar", []))
	s.up.assign(d.get("up", {}))
	var y: Dictionary = d.get("style", {})
	s.style.floor = y.get("floor", s.style.floor)
	s.style.floor_pal = y.get("floorPal", s.style.floor_pal)
	s.style.wall = y.get("wall", s.style.wall)
	s.style.wall_pal = y.get("wallPal", s.style.wall_pal)
	s.style.counter = y.get("counter", s.style.counter)
	s.style.apron = y.get("apron", s.style.apron)
	s.style.sign = y.get("sign", s.style.sign)
	s.style.sign_color = y.get("signColor", s.style.sign_color)
	s.trust.assign(d.get("trust", {}))
	s.learned.assign(d.get("learned", []))
	s.burned.assign(d.get("burned", []))
	s.met.assign(d.get("met", []))
	s.found.assign(d.get("found", []))
	s.name = d.get("name", "")
	s.ended = d.get("ended", "")
	s.revealed = d.get("revealed", false)
	for h: Dictionary in d.get("history", []):
		s.history.append({"night": int(h.night), "served": int(h.served), "total": int(h.total), "takings": float(h.takings), "goals": int(h.goals)})
	s.next_uid = d.get("nextUid", s.next_uid)
	s.seed = d.get("seed", s.seed)
	s.taught.assign(d.get("taught", []))
	if d.get("folk") is Dictionary:
		s.folk = d.folk.duplicate(true)
	if d.get("look") is Dictionary:
		s.look = d.look.duplicate(true)
	# Whatever a newer game put in here that this one doesn't know is left out, not the whole save.
	if d.get("stored") is Dictionary:
		for k: Variant in d.stored:
			if k is String and Data.FIXTURES.has(k) and int(d.stored[k]) > 0:
				s.stored[k] = int(d.stored[k])
	if d.get("hung") is Dictionary:
		for k: Variant in d.hung:
			if k is String and Data.HOOKS.has(k) and d.hung[k] is String and Data.DECOR.has(d.hung[k]):
				s.hung[k] = d.hung[k]
	if d.get("owned") is Array:
		s.owned.assign(d.owned.filter(func(q: Variant) -> bool: return q is String))
	s.owed = clampf(float(d.owed), 0.0, 1000.0) if d.get("owed") is float or d.get("owed") is int else 0.0
	s.again = clampi(int(d.again), 0, 99) if d.get("again") is float or d.get("again") is int else 0
	s.finite = d.has("stock")
	for id: String in d.get("stock", {}):
		s.stock[id] = int(d.stock[id])
	for id: String in d.get("ordered", {}):
		s.ordered[id] = int(d.ordered[id])
	return s


static func _slots(from: Array) -> Array[SlotState]:
	var out: Array[SlotState] = []
	for q: Dictionary in from:
		out.append(SlotState.new(q.product if q.product else "", q.qty))
	return out
