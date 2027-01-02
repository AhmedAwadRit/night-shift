class_name Tally
extends RefCounted
## The night in numbers.

var sales := 0.0
var tips := 0.0
var impulse := 0.0
var coins := 0.0
## Restocking paid for during the night.
var stock := 0.0
var served := 0
var total := 0
var perfect := 0
var refused := 0
var harmed := 0
var stranded := 0
var helped := 0
var walkouts := 0
var best := 0
## What the goods that went over the counter had cost, and what was given away, broken or used up.
var cost := 0.0
var waste := 0.0
## The van, when it had to come the same night.
var van := 0.0
## Made by hand, and not as they asked for it.
var botched := 0
## Given back by mistake, and what was taken out of the door without being paid for.
var over := 0.0
var unpaid := 0.0
## What those wanted back who missed their bus.
var fined := 0.0
## Seconds the bus has waited longer for good work.
var earned := 0.0
## Mistakes at the till, rules of the house broken, things mended, and how often the Lodger was mopped away.
var miscounted := 0
var rules := 0
var mended := 0
var lodgers := 0
## Told that the shop hasn't got it.
var sorry := 0
## Said something about the dirty floor, and turned round at the door because of it.
var remarks := 0
var put_off := 0
## What those would have paid who left with nothing.
var lost := 0.0


## Everything that came in, less everything it took.
func profit() -> float:
	return sales + tips + impulse + coins - cost - waste - van - over - fined
var mopped := 0.0
