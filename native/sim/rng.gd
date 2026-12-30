class_name Rng
extends RefCounted
## Small seeded generator (mulberry32), so a night can be replayed exactly.

const STEP := 0x6D2B79F5

## Where it has got to, as 32 bits.
var s: int


func _init(seed_: int) -> void:
	s = seed_ & 0xFFFFFFFF


func next() -> float:
	s = (s + STEP) & 0xFFFFFFFF
	var t := ((s ^ (s >> 15)) * (1 | s)) & 0xFFFFFFFF
	t = ((t + (t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF) ^ t
	return (t ^ (t >> 14)) / 4294967296.0


func range(a: float, b: float) -> float:
	return a + (b - a) * next()


func int(n: int) -> int:
	return floori(next() * n)


func chance(p: float) -> bool:
	return next() < p


func pick(a: Array) -> Variant:
	return a[floori(next() * a.size())]


## In place. Gives the same array back.
func shuffle(a: Array) -> Array:
	var i := a.size() - 1
	while i > 0:
		var j := floori(next() * (i + 1))
		var was = a[i]
		a[i] = a[j]
		a[j] = was
		i -= 1
	return a


## Pick a key by weight.
func weighted(w: Dictionary) -> String:
	var r := next()
	var sum := 0.0
	for k in w:
		sum += w[k]
	r *= sum
	var last := ""
	for k in w:
		r -= w[k]
		last = k
		if r <= 0.0:
			break
	return last
