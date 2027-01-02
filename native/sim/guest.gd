class_name Guest
extends RefCounted
## Somebody who got off a bus.


class Says:
	var text: String
	## ask, hint, thanks, upset or note.
	var tone: String
	## Seconds since it was said.
	var t := 0.0

	func _init(text_: String, tone_: String) -> void:
		text = text_
		tone = tone_


## In the middle of a scene.
class Act:
	var t := 0.0
	var dur: float
	var x: float
	var z: float
	## The lamp a moth is after, or -1.
	var tube := -1
	## back or leave.
	var then: String
	var fired := false


## Lending a hand until morning.
class Chore:
	## idle, go, fetch or do.
	var step := "idle"
	var t := 1.6
	var ref: SlotRef


var id: int
var species: String
var need: String
## Their opening line. Everyone uses the same ones.
var line: String
@warning_ignore("shadowed_global_identifier")
var seed: int
## No disguise.
var open := false
## riding (still on the bus), coming (on foot, along the pavement), entering, browsing (looking
## round, or no place at the counter yet), waiting (at the counter), thanking, idling (served, and
## early for their bus), leaving, stranded (the bus went without them), helping, acting (in the
## middle of a scene), paying (the money is on the counter), inspecting or gone.
var state := "riding"
## Seconds in this state.
var t := 0.0
var x: float
var z: float
var heading := 0.0
var face := 0.0
var speed := 0.0
var dist := 0.0
## Where they are walking, each [x, z].
var path: Array[PackedFloat64Array] = []
## Counter place, or -1.
var spot := -1
var says: Says
var tries := 0
var harmed := false
var mud := 1.0
## Rain on their shoes.
var damp := 1.0
var step_at := 0.0
var foot := false
## What they are holding, or nothing.
var got := ""
## neutral, happy, upset or worried.
var mood := "neutral"
## The bus they want, or -1 for none.
var bus: int
var delay := 0.0
## Before a stranded guest makes trouble, or somebody who wants no bus has had enough.
var patience := 0.0
## Wants to be spoken to, and has not said yet what for.
var ready := false
## How often they have drawn attention to themselves: a hand first, then the bell.
var calls := 0
## Seconds since they said what they want.
var since := 0.0
## Has been spoken to, and answers in so many seconds.
var answer := 0.0
## Which of the people in data/talk.json, or nobody in particular.
var folk := ""
## What they are in the middle of telling, and what they have told and is not remembered yet.
var tale: Talk
var told: Talk
## Has said whatever they say before the order.
var chatted := false
## Has been served and would like a word. Goes by themself if nobody has time.
var stays := false
## What they want, if it is not what their kind wants, and how: see CoffeePrep, HotdogPrep and SandwichPrep.
var wish: Data.Want
var order := {}
## Wants it "hot" or "cold", or has not said: see Warmth.
var warm := ""
## And got it that way.
var warmed := false
## What the order is for. "?": nobody has worked that out yet.
var order_for := "?"
## Has said how: once somebody goes to make it.
var ordered := false
## Brings exactly this much money, whatever it costs.
var pays := 0.0
## Shelves they still want to look at before they go to the counter.
var looks := 0
## Seconds they have stood at this one.
var looking := 0.0
## Came on foot: -1 from the near end of the street, 1 from the far one, 0 by bus.
var side := 0
var look := 0.0
var seat := false
var act: Act
var chore: Chore
## Things bought on impulse so far this visit.
var bought := 0
var flinched := false
## Comes to work, not to buy: "inspector".
var duty := ""
## What lies on the counter and what they want back: see Bill. Empty while nothing does.
var bill := {}
## How often they have been given too little.
var short := 0
## What they are still owed for, when they buy more than one thing: {price, n}.
var so_far := 0.0
## They want so many more of the same: see Quirks.
var again := 0
## Has seen the floor: see Mess.
var has_looked := false
## Has been treated wrongly this visit.
var minded := false
## Seconds of whatever bothers them, and of being looked at.
var itch := 0.0
var stared := 0.0
## How much of a candle has run away, 0..1, and how far a toy is wound up, 0..1.
var melt := 0.0
var wound := 0.0
## What lies on the counter for them until nobody is looking.
var laid := ""
## Woken up.
var awake := false
## Said somebody else's words before their own.
var mixed := false
## What they want besides, and {id, how, fresh} of what they came in for once they have it. See Orders.
var also: Array[String] = []
## How many things they asked for in all.
var things := 1
var main: Dictionary = {}
## What was put into their hands last.
var last := ""
## Has been asked in, for somebody who cannot come in otherwise.
var asked := false
## What they are dressed up as, for the convention.
var costume := ""


## Where they will be once they get there.
func bound_x() -> float:
	return path[-1][0] if path else x


func bound_z() -> float:
	return path[-1][1] if path else z


## What they are after: {item, hint, thanks}.
func want() -> Data.Want:
	return wish if wish else Data.SPECIES[species].wants[need]
