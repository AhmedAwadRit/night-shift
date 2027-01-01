class_name SaveIo
extends RefCounted
## Games kept on disk, one file for each place: user://saves/slot_1.json and so on. What is in
## them, and what becomes of a damaged one, is written down in docs/native/SAVES.md.
##
## Nothing that was good is ever written over. A new file is written beside the old one and read
## back before it takes its place, and the old one is kept as the backup.

const SLOTS := 5
const GAME := "Night Shift"
## Goes up when the file changes shape. Files from a later version are left alone.
const VERSION := 1


## What a load screen needs to know about one place.
class Card:
	var slot: int
	## empty, good, damaged, newer (written by a later version of the game), or backup (the file
	## itself is damaged or gone, and the one from before it will be used instead).
	var state := "empty"
	## The night about to be worked.
	var night := 1
	var money := 0.0
	## Regulars served at least once, and how many have given something back. Of eight.
	var met := 0
	var found := 0
	## Whatever is on the badge.
	var name := ""
	## How it ended, if it has: stayed or left.
	var ended := ""
	## When it was saved, by the computer's clock: 2026-12-30T11:42:05.
	var saved := ""
	## Minutes played so far, or -1 if nobody was counting.
	var minutes := -1.0
	## What is wrong with it, for the player to read.
	var problem := ""


## Why the last thing asked for could not be done, for the player to read.
static var problem := ""
## Where they are kept. Tests use somewhere else.
static var dir := "user://saves"


# ------------------------------------------------------------- the shelf


static func list() -> Array[Card]:
	var out: Array[Card] = []
	for slot in range(1, SLOTS + 1):
		out.append(card(slot))
	return out


static func card(slot: int) -> Card:
	var c := Card.new()
	c.slot = slot
	var f := _best(slot)
	c.state = f.state
	c.problem = f.problem
	if f.doc:
		var d: Dictionary = f.doc.save
		c.night = d.night
		c.money = d.money
		c.met = d.get("met", []).filter(func(sp: String) -> bool: return sp != "person").size()
		c.found = d.get("found", []).size()
		c.name = d.get("name", "")
		c.ended = d.get("ended", "")
		c.saved = f.doc.get("saved", "")
		c.minutes = f.doc.get("minutes", -1.0)
	return c


## The one played most recently, or 0 if there are none.
static func latest() -> int:
	var best := 0
	var when := ""
	for c in list():
		if (c.state == "good" or c.state == "backup") and (not best or c.saved > when):
			best = c.slot
			when = c.saved
	return best


## Null, with the reason in problem, if there is nothing there that can be used.
static func read(slot: int) -> Save:
	var f := _best(slot)
	problem = f.problem if f.state != "empty" else "There is nothing saved there."
	return Save.from_data(f.doc.save) if f.doc else null


## False, with the reason in problem, if it could not be written. Whatever was there is then
## still there.
static func write(slot: int, save: Save, minutes := -1.0) -> bool:
	problem = ""
	var there := _best(slot)
	if there.state == "newer":
		problem = there.problem
		return false
	var doc := {"game": GAME, "version": VERSION, "saved": Time.get_datetime_string_from_system(), "minutes": minutes, "save": save.to_data()}
	var wrong := _wrong_with(doc.save)
	if wrong:
		# Better to keep yesterday's than to write down nonsense.
		problem = "This game could not be saved: %s." % wrong
		return false
	if DirAccess.make_dir_recursive_absolute(dir) != OK:
		problem = "The folder for saved games could not be made."
		return false
	if not _tidy(slot):
		problem = "There is a damaged file in the way, and it could not be moved."
		return false
	var text := JSON.stringify(doc, "\t", false, true)
	var fresh := _path(slot, "new")
	var f := FileAccess.open(fresh, FileAccess.WRITE)
	if f:
		f.store_string(text)
		f.flush()
		f.close()
	if FileAccess.get_file_as_string(fresh) != text:
		problem = "The disk would not take it. It may be full, or the folder may be locked."
		return false
	var main := _path(slot, "json")
	if FileAccess.file_exists(main) and not _move(main, _path(slot, "backup")):
		problem = "The last save could not be moved out of the way."
		return false
	if not _move(fresh, main):
		problem = "The new save could not be put in its place. It is safe beside it."
		return false
	return true


## Leaves a good file or none in the slot's own place, whatever happened last time.
static func _tidy(slot: int) -> bool:
	var main := _open(_path(slot, "json"))
	if main.state == "damaged" and not _set_aside(slot, "json"):
		return false
	if main.state != "good":
		var fresh := _open(_path(slot, "new"))
		if fresh.state == "damaged" and not _set_aside(slot, "new"):
			return false
		# Switched off halfway through a save: finish it.
		if fresh.state == "good" and not _move(_path(slot, "new"), _path(slot, "json")):
			return false
	return _open(_path(slot, "backup")).state != "damaged" or _set_aside(slot, "backup")


## For good, backup and all. Damaged files that were set aside stay where they are.
static func erase(slot: int) -> void:
	for kind: String in ["json", "new", "backup"]:
		if FileAccess.file_exists(_path(slot, kind)):
			DirAccess.remove_absolute(_path(slot, kind))


static func _path(slot: int, kind: String) -> String:
	return "%s/slot_%d.json" % [dir, slot] if kind == "json" else "%s/slot_%d.%s.json" % [dir, slot, kind]


## The file itself, or whatever a crash or a bad disk has left instead.
static func _best(slot: int) -> Dictionary:
	var main := _open(_path(slot, "json"))
	if main.state == "good" or main.state == "newer":
		return main
	for kind: String in ["new", "backup"]:
		var other := _open(_path(slot, kind))
		if other.state == "newer":
			return other
		if other.state == "damaged" and main.state == "empty":
			main = other
		if other.state != "good":
			continue
		# Being switched off between the two moves of a save leaves the new one beside its place.
		if kind == "backup" or main.state != "empty":
			other.state = "backup"
			other.problem = "The last save %s. This is the one from before it." % ("was damaged" if main.state == "damaged" else "is missing")
		return other
	return main


static func _open(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {"state": "empty", "doc": null, "problem": ""}
	var doc: Variant = _parsed(FileAccess.get_file_as_string(path))
	if doc is Dictionary and doc.get("game") is String and doc.game == GAME:
		var v: Variant = doc.get("version")
		if (v is float or v is int) and v > VERSION:
			return {"state": "newer", "doc": null, "problem": "This game was saved by a newer version of Night Shift."}
		var wrong := _wrong_with(doc.get("save"))
		if not wrong and (v is float or v is int) and v == VERSION:
			if not doc.get("saved") is String:
				doc.saved = ""
			if not (doc.get("minutes") is float or doc.get("minutes") is int):
				doc.minutes = -1.0
			return {"state": "good", "doc": doc, "problem": ""}
	return {"state": "damaged", "doc": null, "problem": "This game is damaged and cannot be opened."}


## A damaged file is never written over. It gets a name of its own and is left for somebody
## cleverer.
static func _set_aside(slot: int, kind: String) -> bool:
	var stamp := Time.get_datetime_string_from_system().replace(":", "").replace("-", "").replace("T", "-")
	var to := "%s/slot_%d.damaged-%s.json" % [dir, slot, stamp]
	var n := 2
	while FileAccess.file_exists(to):
		to = "%s/slot_%d.damaged-%s-%d.json" % [dir, slot, stamp, n]
		n += 1
	return _move(_path(slot, kind), to)


## Virus scanners like to look at a new file for a moment, and nothing can be moved while they do.
static func _move(from: String, to: String) -> bool:
	for i in 6:
		if DirAccess.rename_absolute(from, to) == OK:
			return true
		OS.delay_msec(25)
	return false


## Null if it is not JSON at all. Says nothing about it in the console.
static func _parsed(text: String) -> Variant:
	var j := JSON.new()
	return j.data if j.parse(text) == OK else null


# ------------------------------------------------------------- from the browser version


## Reads what the browser version keeps in localStorage under night-shift.save, however it was
## copied out. Null, with the reason in problem, if it will not do.
static func from_browser(text: String) -> Save:
	problem = ""
	text = text.trim_prefix("\uFEFF").strip_edges()
	if not text:
		problem = "There is nothing to read."
		return null
	var d: Variant = _parsed(text)
	if d == null and text.length() > 2 and text[0] == "'" and text[-1] == "'":
		# The console shows a string in single quotes, with its own marks in front of any inside.
		d = _parsed(text.substr(1, text.length() - 2).replace("\\'", "'").replace("\\\\", "\\"))
	# A string with the save written inside it, or everything the page keeps.
	for layer in 3:
		if d is String:
			d = _parsed(d)
		elif d is Dictionary and d.has("night-shift.save"):
			d = d["night-shift.save"]
	if not d is Dictionary or not d.get("fixtures") is Array or not (d.get("v") is float or d.get("v") is int):
		problem = "That is not a Night Shift save."
		return null
	if d.v != Save.V:
		problem = "That save is from a version of the browser game that this one does not know."
		return null
	d = _filled_in(d)
	var wrong := _wrong_with(d)
	if wrong:
		problem = "That save is damaged: %s." % wrong
		return null
	return Save.from_data(d)


## The browser gives anything added since a save was written its starting value. So does this.
static func _filled_in(d: Dictionary) -> Dictionary:
	var out := Shop.new_save(1).to_data()
	var style: Dictionary = out.style
	for k in d:
		out[k] = d[k]
	if d.get("style") is Dictionary:
		for k in d.style:
			style[k] = d.style[k]
		out.style = style
	if not d.has("nextUid"):
		for f: Variant in out.fixtures:
			if f is Dictionary and (f.get("uid") is float or f.get("uid") is int):
				out.nextUid = maxi(out.nextUid, int(f.uid) + 1)
	return out


# ------------------------------------------------------------- is it any good


static func _is_number(v: Variant, least := -INF, most := INF) -> bool:
	return (v is float or v is int) and is_finite(v) and v >= least and v <= most


static func _is_whole(v: Variant, least := -INF, most := INF) -> bool:
	return _is_number(v, least, most) and v == floorf(v)


static func _all(v: Variant, ok: Callable) -> bool:
	return v is Array and v.all(ok)


## What is wrong with a save, as the end of a sentence. Nothing if it is all there and makes
## sense: whatever gets past this, the rules can play.
static func _wrong_with(d: Variant) -> String:
	if not d is Dictionary:
		return "there is no game in it"
	if not _is_whole(d.get("v"), Save.V, Save.V):
		return "it is not a kind this game knows"
	if not _is_whole(d.get("night"), 1, 1e6):
		return "the night is not a number"
	if not _is_number(d.get("money"), 0, 1e12):
		return "the money is not a number"
	if not _is_whole(d.get("nextUid"), 0, 1e9) or not _is_whole(d.get("seed"), -1e15, 1e15):
		return "a number is missing"
	var up: Variant = d.get("up")
	if not up is Dictionary or not up.keys().all(func(k: String) -> bool: return Data.UPGRADES.has(k) and _is_whole(up[k], 0, Data.UPGRADES[k].steps.size())):
		return "the improvements make no sense"
	var slot_ok := func(q: Variant) -> bool:
		return q is Dictionary and q.has("product") and (q.product == null or q.product is String and Data.PRODUCTS.has(q.product)) and _is_whole(q.get("qty"), 0, 99)
	if not _all(d.get("backbar"), slot_ok) or d.backbar.size() != up.get("backbar", 0):
		return "the shelves behind the counter make no sense"
	if not d.get("fixtures") is Array:
		return "there are no fittings"
	var seen: Dictionary[int, bool] = {}
	var size := Vector2i(11 if up.get("room", 0) >= 1 else 9, 10 if up.get("room", 0) >= 2 else 8)
	for f: Variant in d.fixtures:
		if not f is Dictionary or not f.get("kind") is String or not Data.FIXTURES.has(f.kind):
			return "there is a fitting nobody has heard of"
		var what := "the %s" % Data.FIXTURES[f.kind].name.to_lower()
		if not _is_whole(f.get("rot"), 0, 3) or not _is_whole(f.get("x"), 0, size.x - 1) or not _is_whole(f.get("z"), 0, size.y - 1):
			return what + " is not in the shop"
		var fp := Shop.footprint(f.kind, f.rot)
		if f.x + fp.w > size.x or f.z + fp.d > size.y:
			return what + " is not in the shop"
		if not _is_whole(f.get("uid"), 0, d.nextUid - 1) or seen.has(int(f.uid)):
			return what + " is there twice"
		seen[int(f.uid)] = true
		if not _all(f.get("slots"), slot_ok) or f.slots.size() != Data.FIXTURES[f.kind].slots:
			return what + " has something on it nobody has heard of"
	var y: Variant = d.get("style")
	if not y is Dictionary or not ["counter", "apron", "sign", "signColor", "floor", "wall"].all(func(k: String) -> bool: return y.get(k) is String):
		return "the paint makes no sense"
	if not Data.FLOORS.any(func(q: Data.FloorStyle) -> bool: return q.kind == y.floor and _is_whole(y.get("floorPal"), 0, q.pals.size() - 1)):
		return "the floor makes no sense"
	if not Data.WALLS.any(func(q: Data.WallStyle) -> bool: return q.kind == y.wall and _is_whole(y.get("wallPal"), 0, q.pals.size() - 1)):
		return "the walls make no sense"
	var trust: Variant = d.get("trust")
	if not trust is Dictionary or not trust.keys().all(func(k: String) -> bool: return Data.SPECIES.has(k) and _is_number(trust[k], 0, 1e6)):
		return "nobody can tell who trusts you"
	var someone := func(q: Variant) -> bool: return q is String and Data.SPECIES.has(q)
	if not _all(d.get("met"), someone) or not _all(d.get("burned"), someone) or not _all(d.get("found"), someone):
		return "there is somebody in it nobody has heard of"
	if not _all(d.get("learned"), func(q: Variant) -> bool:
		return q is String and Data.SPECIES.has(q.get_slice(".", 0)) and Data.SPECIES[q.get_slice(".", 0)].wants.has(q.get_slice(".", 1))):
		return "the notes make no sense"
	if not d.get("name") is String or not d.get("ended") in ["", "stayed", "left"] or not d.get("revealed") is bool or not _all(d.get("taught"), func(q: Variant) -> bool: return q is String):
		return "the story makes no sense"
	if not _all(d.get("history"), func(q: Variant) -> bool:
		return q is Dictionary and ["night", "served", "total", "goals"].all(func(k: String) -> bool: return _is_whole(q.get(k), 0, 1e6)) and _is_number(q.get("takings"))):
		return "the record of past nights makes no sense"
	for k: String in ["stock", "ordered"]:
		var q: Variant = d.get(k, {})
		if not q is Dictionary or not q.keys().all(func(id: Variant) -> bool: return id is String and Data.PRODUCTS.has(id) and _is_whole(q[id], 0, 1e5)):
			return "the stockroom makes no sense"
	return ""
