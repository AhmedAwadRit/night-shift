class_name Data
extends RefCounted
## Everything printed in the shop: what is sold, who comes in and what they say, the timetable,
## the fittings, the notes on the till. Read from native/data, which is copied out of the browser
## version by tools/native/parity/export_data.ts. Nothing in there is typed by hand.
##
## Names are the browser version's own: Data.PRODUCTS["socks"].price, Data.SPECIES["moth"].notes.


class Product:
	var id: String
	var name: String
	## Where it can be kept: shelf, fridge, freezer, coffee or grill.
	var keep: String
	## What the shop pays for one.
	var cost: float
	## What the customer pays.
	var price: float
	## Night it turns up in the supplier's book.
	var night: int
	var tags: Array[String]
	var blurb: String

	func _init(d: Dictionary) -> void:
		id = d.id
		name = d.name
		keep = d.keep
		cost = d.cost
		price = d.price
		night = d.night
		tags.assign(d.tags)
		blurb = d.blurb


class FixtureDef:
	var kind: String
	var name: String
	## Footprint in tiles before turning.
	var w: int
	var d: int
	## Product places, one per tile of frontage.
	var slots: int
	var keep: Array[String]
	## Units per place.
	var cap: int
	var price: float
	var night: int
	## Raises tips across the shop.
	var charm: float
	## Tall things hide more of the floor behind them.
	var height: float
	## fittings, decor or floor.
	var group: String
	var blurb: String
	## Lies on the floor: walked over, and other things may stand on it.
	var flat: bool
	## The browser version has never heard of it.
	var extra := false

	func _init(j: Dictionary) -> void:
		kind = j.kind
		name = j.name
		w = j.w
		d = j.d
		slots = j.slots
		keep.assign(j.keep)
		cap = j.cap
		price = j.price
		night = j.night
		charm = j.charm
		height = j.height
		group = j.group
		blurb = j.blurb
		flat = j.get("flat", false)


## Something small with a place of its own: on the wall, on the counter, in the window, or the light itself.
class DecorDef:
	var id: String
	var name: String
	## Which kind of place it goes in: poster, clock, counter, window or light.
	var takes: String
	var price: float
	var night: int
	var charm: float
	var blurb: String
	## Not for sale: given to whoever has this in their save's `taught`.
	var has: String
	## For a light.
	var tint: Color

	func _init(id_: String, j: Dictionary) -> void:
		id = id_
		name = j.name
		takes = j.takes
		price = j.price
		night = j.night
		charm = j.charm
		blurb = j.blurb
		has = j.get("has", "")
		tint = Color(j.get("tint", "#ffffff"))


class Want:
	var item: String
	## What Odete has written down about it: to be read before anything has been tried, and naming nothing either.
	var clue: String
	## Said when offered the wrong thing. Points at the answer without naming it.
	var hint: String
	var thanks: String
	## Regulars only start asking for this once they feel at home.
	var from: int

	func _init(d: Dictionary) -> void:
		item = d.item
		clue = d.get("clue", "")
		hint = d.hint
		thanks = d.thanks
		from = d.get("from", 1)


class Keepsake:
	var item: String
	## What they say when they hand it over.
	var line: String
	var perk: String

	func _init(d: Dictionary) -> void:
		item = d.item
		line = d.line
		perk = d.perk


class SpeciesDef:
	var id: String
	## What the notebook calls them once you know.
	var name: String
	## What the clerk calls the regular.
	var nick: String
	var night: int
	## By need.
	var wants: Dictionary[String, Want]
	## Tags that go badly, unless the thing is what they asked for.
	var harm: Array[String]
	var harm_line: String
	## Written in the notebook after it has gone badly once.
	var harm_note: String
	## Above the floor, if you know what to look for.
	var tell: String
	## Kind of footprint.
	@warning_ignore("shadowed_global_identifier")
	var print: String
	## Walking pace, tiles per second.
	var pace: float
	## What they do if they miss the bus and you look after them: mop or stock.
	var job: String
	var job_line: String
	## Null for people.
	var keepsake: Keepsake
	## One line in the notebook per trust level.
	var notes: Array[String]
	## Somebody like you and me, or near enough.
	var human := false
	## How they want to be treated: {kind, from (night), slip, note}. See Quirks.
	var quirk := {}
	## Their own words by need, if they do not use the ones everybody uses.
	var lines := {}
	## The browser version has never met them.
	var extra := false

	func _init(d: Dictionary) -> void:
		id = d.id
		human = d.get("human", id == "person")
		quirk = d.get("quirk", {})
		lines = d.get("lines", {})
		name = d.name
		nick = d.nick
		night = d.night
		for need: String in d.wants:
			wants[need] = Want.new(d.wants[need])
		harm.assign(d.harm)
		harm_line = d.harmLine
		harm_note = d.harmNote
		tell = d.tell
		print = d.print
		pace = d.pace
		job = d.job
		job_line = d.jobLine
		if d.has("keepsake"):
			keepsake = Keepsake.new(d.keepsake)
		notes.assign(d.notes)


class Route:
	var id: String
	## As on the front of the bus.
	var no: String
	var name: String
	var night: int
	## Species and how likely each is.
	var mix: Dictionary[String, float]

	func _init(d: Dictionary) -> void:
		id = d.id
		no = d.no
		name = d.name
		night = d.night
		mix.assign(d.mix)


class UpgradeStep:
	var name: String
	var price: float
	## Earliest night it is offered for.
	var night: int
	var blurb: String

	func _init(d: Dictionary) -> void:
		name = d.name
		price = d.price
		night = d.night
		blurb = d.blurb


class UpgradeDef:
	var id: String
	## floor, kit or building.
	var group: String
	## What you have before buying anything.
	var base: String
	var steps: Array[UpgradeStep]

	func _init(d: Dictionary) -> void:
		id = d.id
		group = d.group
		base = d.base
		for s: Dictionary in d.steps:
			steps.append(UpgradeStep.new(s))


class Mop:
	var r: float
	var pace: float
	## Seconds a shine lasts.
	var shine: float

	func _init(d: Dictionary) -> void:
		r = d.r
		pace = d.pace
		shine = d.shine


class FloorStyle:
	var kind: String
	var name: String
	## Flooring tier needed.
	var tier: int
	## Sets of three colours.
	var pals: Array
	var pal_names: Array

	func _init(d: Dictionary) -> void:
		kind = d.kind
		name = d.name
		tier = d.tier
		pals = d.pals
		pal_names = d.pal_names


class WallStyle:
	var kind: String
	var name: String
	var pals: Array
	var pal_names: Array

	func _init(d: Dictionary) -> void:
		kind = d.kind
		name = d.name
		pals = d.pals
		pal_names = d.pal_names


class Note:
	var text: String
	## Extra line in smaller writing, or nothing.
	var ps: String

	func _init(d: Dictionary) -> void:
		text = d.text
		ps = d.get("ps", "")


class Gait:
	## How far apart the feet land.
	var step: float
	## And how far to either side.
	var side: float

	func _init(d: Dictionary) -> void:
		step = d.step
		side = d.side


# ------------------------------------------------------------- products

static var PRODUCTS: Dictionary[String, Product]
static var PRODUCT_IDS: Array[String]
## Nobody comes in for these. They take one on the way past.
static var IMPULSE: Array[String]

# ------------------------------------------------------------- fixtures

static var FIXTURES: Dictionary[String, FixtureDef]
## Small things, and the places for them: {name, takes}.
static var DECOR: Dictionary[String, DecorDef]
static var HOOKS: Dictionary[String, Dictionary]

# ------------------------------------------------------------- species

static var SPECIES: Dictionary[String, SpeciesDef]
static var SPECIES_IDS: Array[String]
static var REGULARS: Array[String]
## What is made by hand and the browser version never sold, in PRODUCTS and FIXTURES but not in PRODUCT_IDS: what people
## say who come in for it, {lines, hint, thanks}.
static var CRAVINGS: Dictionary
## Words for big orders and for what the shop has not got, and what some upgrades are called now. See Orders.
static var ALSO: Dictionary
static var STEPS: Dictionary
## The nights that have something on: {name, card, short}. See Specials.
static var SPECIALS: Dictionary
## Names of what is new, by night: see Unlocks. Those in the second list cost nothing.
static var UNLOCKS: Dictionary[int, Array]
static var UNLOCKS_FREE: Array[String]
## Those who came later. Not in SPECIES_IDS: see Newcomers.
static var NEWCOMERS: Array[String]
static var NEWCOMER_WORDS: Dictionary
## What everybody says, by need. The lines are shared. Only the floor tells you who is talking.
static var LINES: Dictionary[String, Array]
static var NEED_LABEL: Dictionary[String, String]
## Things only the wrong customer would say no to: species, then product.
static var SHRUGS: Dictionary[String, Dictionary]

# ------------------------------------------------------------- routes

static var ROUTES: Dictionary[String, Route]
## Passengers per bus, night by night.
static var SHAPE: Array
## Route order, night by night. After these, the board is drawn at random.
static var RUN: Array
## The first night's needs and lines, bus by bus.
static var OPENING: Array

# ------------------------------------------------------------- upgrades

static var UPGRADES: Dictionary[String, UpgradeDef]
static var UPGRADE_IDS: Array[String]
## Reflection when clean and dry, and how blurred it is, by flooring.
static var FLOOR_GLOSS: PackedFloat64Array
static var FLOOR_BLUR: PackedFloat64Array
static var MOP: Array[Mop]

# ------------------------------------------------------------- style

static var FLOORS: Array[FloorStyle]
static var WALLS: Array[WallStyle]
static var COUNTERS: Array[String]
static var APRONS: Array[String]
static var SIGNS: Array[String]
## What each of these is called. The clerk's own colours have theirs in looks.json: see Wardrobe.colour_name.
static var COLOUR_NAMES: Dictionary

# ------------------------------------------------------------- story

static var NOTES: Dictionary[int, Note]
static var FOUND_NOTES: Dictionary[String, String]
static var REVEAL: String
## {name} is whatever was on the badge.
static var LAST_NOTE: String
static var AFTER_LEFT: Note
static var AFTER_STAYED: Note
static var FLOAT_NOTE: Note
static var ENDING_GO: Array[String]
static var ENDING_STAY: Array[String]

# ------------------------------------------------------------- the floor, the night, the coach

## Footprints, one character per cell, toes at the top.
static var MASKS: Dictionary[String, Array]
static var GAIT: Dictionary[String, Gait]
## What people say on their way home.
static var HOME: Dictionary[String, String]
## What somebody who wanted no bus says when nobody asks them anything.
static var NO_MORE: Array[String]
## What they say about a dirty floor: says as they come in, turns when they do not.
static var DIRTY: Dictionary
## Hot or cold, and for how long: see Warmth.
static var WARM: Dictionary
## What they say who missed their bus, by who they are.
static var MISSED: Dictionary
static var GOALS: Dictionary
## {act}, {mop} and {notes} stand for whatever those are bound to; {item} is a product; [b] is stress.
static var HINTS: Dictionary
## What Odete shows on the first evening, by line.
static var LESSONS: Dictionary
static var TIPS: Dictionary
static var NOTICES: Dictionary
## What the inspect key says about things that are not for sale.
static var LOOK: Dictionary

# ------------------------------------------------------------- what can go wrong

## What is on Odete's card: {night, card, broke}, by id. See House.
static var HOUSE: Dictionary
static var HOUSE_WORDS: Dictionary
static var INSPECTOR: String
## What is said afterwards: {end, tip}, by whoever it was.
static var DOOM: Dictionary
## What Odete writes about the candles she leaves, for one, two and three of them.
static var CANDLES: Array


static func _static_init() -> void:
	var j := _read("products")
	for id: String in j.PRODUCTS:
		PRODUCTS[id] = Product.new(j.PRODUCTS[id])
	PRODUCT_IDS.assign(j.PRODUCT_IDS)
	IMPULSE.assign(j.IMPULSE)

	j = _read("fixtures")
	for kind: String in j.FIXTURES:
		FIXTURES[kind] = FixtureDef.new(j.FIXTURES[kind])
	j = _read("decor")
	for kind: String in j.FIXTURES:
		FIXTURES[kind] = FixtureDef.new(j.FIXTURES[kind])
		FIXTURES[kind].extra = true
	for id: String in j.DECOR:
		DECOR[id] = DecorDef.new(id, j.DECOR[id])
	HOOKS.assign(j.HOOKS)
	j = _read("extras")
	for id: String in j.PRODUCTS:
		PRODUCTS[id] = Product.new(j.PRODUCTS[id])
	for kind: String in j.FIXTURES:
		FIXTURES[kind] = FixtureDef.new(j.FIXTURES[kind])
		FIXTURES[kind].extra = true
	CRAVINGS = j.CRAVINGS
	ALSO = j.ALSO
	STEPS = j.STEPS
	for id: String in j.TAGS:
		for t: String in j.TAGS[id]:
			if not PRODUCTS[id].tags.has(t):
				PRODUCTS[id].tags.append(t)

	j = _read("species")
	for id: String in j.SPECIES:
		SPECIES[id] = SpeciesDef.new(j.SPECIES[id])
	SPECIES_IDS.assign(j.SPECIES_IDS)
	REGULARS.assign(j.REGULARS)
	LINES.assign(j.LINES)
	NEED_LABEL.assign(j.NEED_LABEL)
	SHRUGS.assign(j.SHRUGS)
	j = _read("newcomers")
	for id: String in j.SPECIES:
		SPECIES[id] = SpeciesDef.new(j.SPECIES[id])
		SPECIES[id].extra = true
	for id: String in j.QUIRKS:
		SPECIES[id].quirk = j.QUIRKS[id]
	NEWCOMERS.assign(j.IDS)
	NEWCOMER_WORDS = j.WORDS

	j = _read("routes")
	for id: String in j.ROUTES:
		ROUTES[id] = Route.new(j.ROUTES[id])
	SHAPE = j.SHAPE
	RUN = j.RUN
	OPENING = j.OPENING

	j = _read("upgrades")
	for id: String in j.UPGRADES:
		UPGRADES[id] = UpgradeDef.new(j.UPGRADES[id])
	for id: String in STEPS:
		for i in STEPS[id].size():
			UPGRADES[id].steps[i].name = STEPS[id][i].name
			UPGRADES[id].steps[i].blurb = STEPS[id][i].blurb
	UPGRADE_IDS.assign(j.UPGRADE_IDS)
	_spread()
	FLOOR_GLOSS = PackedFloat64Array(j.FLOOR_GLOSS)
	FLOOR_BLUR = PackedFloat64Array(j.FLOOR_BLUR)
	for m: Dictionary in j.MOP:
		MOP.append(Mop.new(m))

	j = _read("style")
	for f: Dictionary in j.FLOORS:
		FLOORS.append(FloorStyle.new(f))
	for w: Dictionary in j.WALLS:
		WALLS.append(WallStyle.new(w))
	COUNTERS.assign(j.COUNTERS)
	APRONS.assign(j.APRONS)
	SIGNS.assign(j.SIGNS)
	COLOUR_NAMES = j.COLOUR_NAMES

	j = _read("story")
	for n: String in j.NOTES:
		NOTES[int(n)] = Note.new(j.NOTES[n])
	FOUND_NOTES.assign(j.FOUND_NOTES)
	REVEAL = j.REVEAL
	LAST_NOTE = j.LAST_NOTE
	AFTER_LEFT = Note.new(j.AFTER_LEFT)
	AFTER_STAYED = Note.new(j.AFTER_STAYED)
	FLOAT_NOTE = Note.new(j.FLOAT_NOTE)
	ENDING_GO.assign(j.ENDING_GO)
	ENDING_STAY.assign(j.ENDING_STAY)

	j = _read("grime")
	MASKS.assign(j.MASKS)
	for kind: String in j.GAIT:
		GAIT[kind] = Gait.new(j.GAIT[kind])

	j = _read("night")
	HOME.assign(j.HOME)
	NO_MORE.assign(j.NO_MORE)
	DIRTY = j.DIRTY
	WARM = j.WARM
	MISSED = j.MISSED
	GOALS = j.GOALS

	j = _read("coach")
	HINTS = j.HINTS
	LESSONS = j.LESSONS
	TIPS = j.TIPS
	NOTICES = j.NOTICES
	LOOK = j.LOOK

	j = _read("house")
	HOUSE = j.HOUSE
	HOUSE_WORDS = j.WORDS
	INSPECTOR = j.INSPECTOR
	DOOM = _read("doom").DOOM
	CANDLES = _read("doom").CANDLES
	SPECIALS = _read("specials")


## When what becomes available, all from one table.
static func _spread() -> void:
	var j := _read("unlocks")
	UNLOCKS_FREE.assign(j.FREE)
	for n: String in j.UNLOCKS:
		var night := int(n)
		UNLOCKS[night] = j.UNLOCKS[n]
		for id: String in j.UNLOCKS[n]:
			var at := id.split(".")
			match at[0]:
				"product":
					PRODUCTS[at[1]].night = night
				"fixture":
					FIXTURES[at[1]].night = night
				"decor":
					DECOR[at[1]].night = night
				"upgrade":
					UPGRADES[at[1]].steps[int(at[2]) - 1].night = night


static func _read(name: String) -> Dictionary:
	return (load("res://data/%s.json" % name) as JSON).data
