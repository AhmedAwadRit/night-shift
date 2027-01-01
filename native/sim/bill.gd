class_name Bill
extends RefCounted
## What somebody puts on the counter for what they have been given, and what they are due back. Money comes in halves:
## 50 cents, 1 and 2 in coins, 5, 10 and 20 in notes.

const PIECES: Array[float] = [20.0, 10.0, 5.0, 2.0, 1.0, 0.5]


## {price, given, pieces, due}. `plain`: the first ones anybody ever does, one note and little to give back.
static func of(price: float, luck: RandomNumberGenerator, night: int, plain := false) -> Dictionary:
	var given := price
	if plain:
		given = 5.0 if price < 5.0 else 10.0
	elif luck.randf() > 0.3:
		var ways: Array[float] = []
		for note: float in [5.0, 10.0, 20.0]:
			if note > price and (note < 20.0 or night >= 4):
				ways.append(note)
		if night >= 3:
			# Somebody who wants to get rid of their coins, or would like one particular one back.
			for more: float in [5.0, 10.0]:
				var odd := price - floorf(price / 5.0) * 5.0
				if odd > 0.0 and more > price:
					ways.append(more + odd)
			ways.append(ceilf(price) + 1.0)
		if ways:
			given = ways[luck.randi() % ways.size()]
	return {"price": price, "given": given, "pieces": pieces(given, price), "due": given - price}


## How that is put down. An odd amount on top of a note stays what it is: a note and the coins beside it.
static func pieces(sum: float, _price := 0.0) -> Array[float]:
	var out: Array[float] = []
	for p in PIECES:
		while sum >= p - 0.001:
			out.append(p)
			sum -= p
	return out
