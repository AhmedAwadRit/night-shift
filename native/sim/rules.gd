class_name Rules
extends RefCounted
## What the game does differently from the browser version. The game itself has all of it. Night.new() without any is
## that version exactly, which is what recorded nights are compared with.

## A night begins before opening time and waits for clock_in().
var prep := true
## People come along the pavement too, and not everybody is after a bus.
var walk_ins := true
## Nobody says what they want until somebody asks.
var ask_first := true
## Dirt comes from somewhere, and there is less of it.
var dirt := true
## Coffee and hot dogs are made by hand.
var by_hand := true
## What is not on a shelf is behind the curtain or has to be ordered. See Stockroom.
var finite := true
## Some of them have a story of their own, and the regulars say more than what they want.
var stories := true


static func old() -> Rules:
	var r := Rules.new()
	r.prep = false
	r.walk_ins = false
	r.ask_first = false
	r.dirt = false
	r.by_hand = false
	r.finite = false
	r.stories = false
	return r
