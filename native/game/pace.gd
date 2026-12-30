class_name Pace
extends RefCounted
## Watches how long pictures take. When a machine can't keep up it asks for a cheaper one, a step at a time,
## and never for the old one back: a steady plain picture beats a good one that comes and goes.

signal slower(level: int)

## Under about 45 pictures a second, for two and a half seconds.
const TOO_LONG := 22.0
const PATIENCE := 2.5

## 2 everything, 0 the least.
var level := 2
var on := true
var _mean := 16.0
var _slow := 0.0
var _settle := 3.0


## Something large was just loaded, so the next few pictures prove nothing.
func rest(secs := 1.5) -> void:
	_settle = maxf(_settle, secs)


## Seconds since the last picture.
func feed(gap: float) -> void:
	if not on or level <= 0:
		return
	if gap > 0.4:
		rest()
		return
	if _settle > 0.0:
		_settle -= gap
		return
	_mean += (gap * 1000.0 - _mean) * 0.05
	_slow = _slow + gap if _mean > TOO_LONG else maxf(0.0, _slow - gap * 2.0)
	if _slow < PATIENCE:
		return
	_slow = 0.0
	_mean = 16.0
	rest(2.0)
	level -= 1
	slower.emit(level)
