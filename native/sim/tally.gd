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
## What those would have paid who left with nothing.
var lost := 0.0


## Everything that came in, less everything it took.
func profit() -> float:
	return sales + tips + impulse + coins - cost - waste - van
var mopped := 0.0
