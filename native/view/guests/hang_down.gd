extends Node3D
# Something hung on an arm: it goes where the arm goes and always hangs straight down, a little late.

var _swing := Vector2()
var _v := Vector2()
var _was := Vector3.INF


func _process(dt: float) -> void:
	if dt <= 0.0:
		return
	var at := global_position
	if _was == Vector3.INF or _was.distance_squared_to(at) > 1.0:
		_was = at
	var moved := (at - _was) / dt
	_was = at
	# A weight on a string: what the hook does, it does the other way round.
	_v += (Vector2(-moved.x, -moved.z) * 0.9 - _swing * 60.0 - _v * 5.0) * minf(dt, 0.05)
	_swing = (_swing + _v * minf(dt, 0.05)).limit_length(0.5)
	global_basis = Basis(Vector3.BACK, -_swing.x) * Basis(Vector3.RIGHT, _swing.y)
