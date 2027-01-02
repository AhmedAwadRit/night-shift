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
## Three lamps hang over the counter. Mistakes put them out, and whoever puts out the last one ends the night. See Danger.
var danger := true
## Something lives in the dirt nobody mops. See Lodger.
var lodger := true
## Now and then somebody comes to look at the corners. See Inspector.
var inspector := true
## People put money on the counter and want the right change. See Bill.
var change := true
## Odete's card by the clock. See House.
var house := true
## Fuses, fridges and drains. See Faults.
var faults := true
## Each customer has a way they want to be treated, and newer kinds turn up after the eighth night. See Quirks, Newcomers.
var quirks := true
## Every seventh night has something on. See Specials.
var specials := true
## Whoever misses their bus walks out with a bad word for the shop, and it costs money and a lamp. Nobody stays to help.
var missed := true
## A hand basket, orders of more than one thing, and empty baskets go back behind the curtain. See Orders.
var orders := true
## On the first night the mop still stands in its corner.
var fetch_mop := true
## The bus waits longer for whoever does well, and the first nights are calmer. See Night.EARNS.
var earned := true
## The first wrong guess with each kind of customer costs no light.
var first_guess := true
## Customers mind a dirty floor, where they can see it. See Mess.
var picky := true
## From the second night some of them want it hot or cold, and there is a microwave. See Warmth.
var warm := true


static func old() -> Rules:
	var r := Rules.new()
	r.prep = false
	r.walk_ins = false
	r.ask_first = false
	r.dirt = false
	r.by_hand = false
	r.finite = false
	r.stories = false
	r.danger = false
	r.lodger = false
	r.inspector = false
	r.change = false
	r.house = false
	r.faults = false
	r.quirks = false
	r.fetch_mop = false
	r.missed = false
	r.orders = false
	r.specials = false
	r.earned = false
	r.first_guess = false
	r.picky = false
	r.warm = false
	return r
