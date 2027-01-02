class_name Coach
extends RefCounted
## Teaches by watching. Each tip appears when it first matters, and goes away once the thing has
## been done rather than once it has been read.
##
## The words come with {act}, {mop} and {notes} still in them, for whatever those are bound to,
## and [b] round anything stressed. Drawing them is somebody else's job.

## There is something new to say, or nothing any more.
signal say(text: String)
## Sent once, when the floor first gives somebody away.
signal reveal(guest: Guest)
## The whole lesson has been seen.
signal taught

var text := ""
## Playing by tapping rather than with keys or a pad.
var touch := false:
	set(v):
		touch = v
		Lessons.touch = v
## Without two faults of the browser version (F-02 and F-03 in FEATURE_PARITY.md): the first night's lesson ends the
## same way for everybody, and a slip goes when the one it speaks of is gone. Off, it is that version word for word,
## which is what recorded nights are compared with.
var mends := false:
	set(v):
		mends = v
		if v and _save.night > 1 and not _save.taught.has(Lessons.AGAIN):
			_once("basics")
		if v:
			teach()
## The first evening shown step by step, where there is a time before opening. Null once it is over.
var lessons: Lessons = null
## mop, wait, take, give, free or moth.
var stage := "free"

var _n: Night
var _save: Save
var _hold := 0.0
var _first: bool
var _seen := 0.0
## Where the thing is that is being talked about: {at, side}. See mark().
var _at := {}
## How long the telephone has been pointed out for.
## The bus has waited longer for the first time, and nobody has said why yet.
var _owes := false
var _shown := 0.0


func _init(n: Night, save: Save) -> void:
	_n = n
	_save = save
	_first = save.night == 1 and not save.taught.has("basics")
	if _first:
		stage = "mop"


## Begin the lessons, if they are wanted: at the start, or because somebody has just asked for them.
func teach() -> void:
	_n.teaching = false
	if lessons:
		lessons.give_back()
	lessons = null
	if not (_n.rules.prep and _n.rules.ask_first):
		return
	_first = false
	stage = "free"
	if Lessons.wanted(_save) or (_save.taught.has("basics") and _save.night == 1 and not Lessons.knows(_save, "morning")):
		lessons = Lessons.new(_n, _save)
		lessons.reveal.connect(func(g: Guest) -> void: reveal.emit(g))
		lessons.finished.connect(func() -> void: taught.emit())


## Where what is being said is, for an arrow: {at, side}, or nothing.
func mark() -> Dictionary:
	if lessons and lessons.words:
		return lessons.mark
	return _at if text else {}


func can_skip() -> bool:
	return lessons != null and lessons.can_skip()


func skip() -> void:
	if lessons:
		lessons.skip()


func _once(id: String) -> bool:
	if _save.taught.has(id):
		return false
	_save.taught.append(id)
	return true


func _tell(words: String, secs := 0.0, at := {}) -> void:
	_hold = secs
	_at = at
	if words != text:
		text = words
		say.emit(text)


func _hint(id: String) -> String:
	return Data.HINTS["touch" if touch else "keys"][id]


## Something worth explaining the first time it happens.
func tip(id: String, words: String, secs := 7.0, at := {}) -> void:
	if stage != "free" and id != "late" or lessons and lessons.words:
		return
	if _once(id):
		_tell(words, secs, at)


## Tell the coach what just happened, straight from night.events.
func hear(e: Dictionary) -> void:
	if lessons:
		lessons.hear(e)
	match e.e:
		"bus-honk":
			_tip("late")
		"empty":
			tip("empty", Data.TIPS.empty["machine" if Shop.is_machine(e.ref.kind) else "shelf" if _save.finite else "uncounted"], Data.TIPS.empty.secs)
		"crate":
			if e.on:
				tip("crate", Data.TIPS.crate["text" if _save.finite else "uncounted"], Data.TIPS.crate.secs)
		"refuse":
			tip("wrong", Data.TIPS.wrong["free" if e.get("free", false) else "text"], Data.TIPS.wrong.secs)
		"earned":
			_owes = not _save.taught.has("earned")
		"tube":
			if not e.on:
				_tip("tube")
		"power":
			if not e.on:
				_tip("power")
		"strand":
			tip("strand", Data.TIPS.strand["text" if _n.rules.missed else "stays"], Data.TIPS.strand.secs)
		"incident":
			if e.species == "frost":
				_tip("ice")
		"doorstep":
			_tip("doorstep")
		"clock-in":
			if _n.special:
				tip("special-" + _n.special, Data.SPECIALS[_n.special].card, 11.0)
		"ask":
			if _n.orders and not _n.orders.wanted(e.g).all(_n.orders.in_shop):
				_tip("sorry")
			elif e.g.warm == "hot" and Warmth.can(e.g.want().item):
				var say_: Dictionary = Data.TIPS.hot
				tip("hot", say_.touch if touch else say_.keys, say_.secs, _oven())
			elif e.g.also:
				_tip("list")
		"take":
			if _n.orders and Orders.owns(_save) and _n.clerk.hands.size() > 1:
				_tip("basket")
		"no-basket":
			notice(Data.TIPS["no-basket"].text, Data.TIPS["no-basket"].secs)
		"no-mop":
			notice(Data.TIPS["no-mop"].text, Data.TIPS["no-mop"].secs)
		"lamp":
			_tip("lamp" if e.lamps < e.was else "streak")
		"lodger":
			match e.what:
				"comes":
					_tip("lodger")
				"blink":
					_tip("lodger-near")
		"pays":
			_tip("pays")
		"change":
			if (not e.right or e.over > 0.01) and not _save.up.get("calculator", 0):
				_tip("calculator")
		"fault":
			if e.on:
				# The box is somewhere on the wall. What drips or has gone quiet is to be found.
				_tip(e.kind, {"at": Vector3(_n.faults.now.x, 1.7, _n.faults.now.z), "side": 0} if e.kind == "fuse" else {})
			elif text == Data.TIPS[e.kind].text:
				_tell("")
		"phone":
			_ringing(e.n)
		"phone-answer", "phone-stop":
			if text in [_phone("ring"), _phone("leave")]:
				_tell("")
		"glass", "midnight", "three", "still":
			if e.get("on", true):
				_rule(e.e)
		"remark", "put-off":
			var words: Dictionary = Data.TIPS.dirty
			tip("dirty", words.touch if touch else words.keys, words.secs)
		"inspector":
			_tip("inspector")
		"laid":
			_tip("laid")
		"stopped":
			_tip("wind")
		"quirk":
			if e.first:
				notice(Data.SPECIES[e.species].quirk.note, 8.0)
		"last-bus":
			# Straight onto the screen: a tip that is still up will take it down again when it goes.
			text = Data.TIPS["last-bus"].text
			_at = {}
			say.emit(text)
			if mends:
				_hold = 0.0
		"dawn":
			if mends and _first:
				_lesson_over()


## Something that has just happened, in a few words, unless the lesson is talking.
func notice(words: String, secs := 5.0) -> void:
	if not (lessons and lessons.words):
		_tell(words, secs)


## Each of them is pointed out once. What to do about it is on the card.
func _rule(id: String) -> void:
	tip("card-" + id, Data.TIPS.card.text, Data.TIPS.card.secs)


func _tip(id: String, at := {}) -> void:
	tip(id, Data.TIPS[id].text, Data.TIPS[id].secs, at)


func _phone(which: String) -> String:
	var o: Variant = Data.TIPS.phone[which]
	return o["touch" if touch else "keys"] if o is Dictionary else o


## The first time it rings she says where it is and what to do, once for each of its two rules. The sign that it is
## ringing stands over it, so the arrow comes from the side.
func _ringing(n: int) -> void:
	if n > 1:
		return
	var which := "ring" if _n.house.tonight.has("phone") else "leave"
	tip("phone-" + which, _phone(which), Data.TIPS.phone.secs, {"at": Vector3(_n.phone()[0] + 0.3, 1.12, _n.phone()[1] + 0.04), "side": 1})
	if text == _phone(which):
		_once("phone-here")


func _oven() -> Dictionary:
	var at := Warmth.place(_n.dm)
	return {"at": Vector3(at[0] - 0.06, 1.42, at[1] - 0.17), "side": 0}


## The evening it stands there for the first time, while the shop is still shut.
func _point_at_oven() -> void:
	if _n.phase == "prep" and Warmth.stands(_n) and not text and stage == "free" and not (lessons and lessons.stage) and not _save.taught.has("oven"):
		_tip("oven", _oven())


## Before it ever rings: there is one, and it stands there. As soon as there is nothing else to be said, and again if
## something came in between.
func _point_out(dt: float) -> void:
	if _save.taught.has("phone-here") or stage != "free" or not _n.house or not _n.house.phoned() or not _n.phase in ["prep", "shift"]:
		return
	if text == _phone("here"):
		_shown += dt
		if _shown > 4.0:
			_once("phone-here")
	elif not text and not (lessons and lessons.stage):
		_shown = 0.0
		_tell(_phone("here"), Data.TIPS.phone.secs, {"at": Vector3(_n.phone()[0] + 0.1, 1.3, _n.phone()[1] + 0.04), "side": 0})


## The last thing the first night teaches: the notebook, and with it the bell for the next bus.
func _lesson_over() -> void:
	stage = "free"
	if _once("basics"):
		_tell(_hint("reads" if _n.rules.earned else "notes"), 8.0)


func _waiting(species := "") -> Guest:
	for g in _n.guests:
		if g.state == "waiting" and not g.ready and (not species or g.species == species):
			return g
	return null


## Somebody stands at the counter and nobody has asked them anything yet.
func _unasked() -> bool:
	return _n.guests.any(func(g: Guest) -> bool: return g.ready)


func update(dt: float) -> void:
	var n := _n
	if n.frozen:
		return
	if lessons:
		var had := lessons.words
		lessons.update(dt)
		if lessons.words:
			_tell(lessons.words)
			return
		if had and text == had:
			_tell("")
	if _hold > 0.0:
		_hold -= dt
		if _hold <= 0.0:
			_tell("")
	if _owes and not text and stage == "free" and not (lessons and lessons.stage):
		# More is usually being said at that moment, and this can wait.
		_owes = false
		_tip("earned")
	_point_at_oven()
	_point_out(dt)
	var c := n.clerk
	match stage:
		"mop":
			if n.tally.mopped > 1.4:
				stage = "wait"
				_tell(_hint("mopped"), 6.0)
			elif _waiting() or _unasked():
				stage = "wait"
			else:
				_tell(_hint("mop"))
		"wait":
			if _waiting():
				stage = "take"
			elif _unasked():
				_tell(_hint("talk"))
			elif n.phase == "prep" and _hold <= 0.0:
				_tell(_hint("clock"))
			elif text and _hold <= 0.0:
				_tell("")
		"take":
			if c.hands:
				stage = "give"
			elif not _waiting():
				stage = "free"
				if mends:
					_tell("")
			else:
				_tell(_hint("take"))
		"give":
			if n.tally.served:
				stage = "free"
				_tell(_hint("easy"), 4.0)
			elif not c.hands:
				stage = "take"
			else:
				_tell(_hint("give").replace("{item}", Data.PRODUCTS[c.hands[-1]].name.to_lower()))
		"free":
			if _first and _waiting("moth") and _once("look"):
				stage = "moth"
		"moth":
			var m := _waiting("moth")
			if not m and mends:
				_tell("")
				_lesson_over()
			elif not m:
				stage = "free"
				if n.tally.served >= 4 and _once("basics"):
					_tell(_hint("reads" if _n.rules.earned else "notes"), 8.0)
			elif _seen > 0.0:
				_seen += dt
				if _seen > 2.6:
					_tell(_hint("same"))
			elif n.sight(m) > 0.24:
				_seen = 0.001
				_tell("")
				reveal.emit(m)
			else:
				_tell(_hint("look"))
