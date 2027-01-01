class_name PrepBench
extends Node3D
## What one works with while something is made by hand, standing on the real machine in the shop. It shows a Prep and
## decides nothing. Everything is in the machine's own axes: x right, z towards whoever works there.
##
##   var bench := PrepBench.make(prep, world.fx)
##   machine.add_child(bench); stage.go(PrepBench.pose(machine, bench))
##   bench.place("sugar")      where a thing is, in the world

const Models := preload("res://view/room/models.gd")
const Kit := preload("res://view/room/kit.gd")

var prep: Prep
var fx: WorldFx
var _t := 0.0
## What the machine shows by itself and is in the way meanwhile: its own goods, and the card for when there are none.
var _away: Array[Node3D] = []


## The worktop that goes with this kind of work.
static func make(p: Prep, fx_: WorldFx) -> PrepBench:
	return load("res://prep/%s_bench.gd" % ("hotdog" if p is HotdogPrep else "sandwich" if p is SandwichPrep else "coffee")).new(p, fx_)


func _init(p: Prep, fx_: WorldFx) -> void:
	name = "PrepBench"
	prep = p
	fx = fx_
	prep.happened.connect(_on)


## How the camera stands for this, looking at `on`, the machine.
static func pose(on: Node3D, bench: PrepBench = null) -> Dictionary:
	var p := {target = on.global_position + Vector3(0.02, 1.1, 0.2), yaw = 20.0, pitch = 27.0, view = 0.98}
	return p.merged(bench._pose(on), true) if bench else p


func _pose(_on_: Node3D) -> Dictionary:
	return {}


func place(_id: String) -> Vector3:
	return global_position


func _on(_what: String, _id: String) -> void:
	pass


func _enter_tree() -> void:
	for n: Node in get_parent().find_children("*", "Node3D", true, false):
		if (n.name.begins_with("Goods") or n.name.begins_with("empty_")) and not is_ancestor_of(n):
			_away.append(n)
			n.set_meta("was", n.visible)


func _exit_tree() -> void:
	for n in _away:
		if is_instance_valid(n):
			n.visible = n.get_meta("was", true)
	_away.clear()


func _process(dt: float) -> void:
	_t += dt
	for n in _away:
		n.visible = false


## Nothing of this is seen in the floor.
static func _above(n: Node) -> void:
	Stage.show_only(n, Stage.ABOVE)


## From where it is to there, in an arc.
func _hop(n: Node3D, to: Vector3, secs: float, high: float) -> Tween:
	var from := n.position
	var t := create_tween()
	t.tween_method(func(k: float) -> void: n.position = from.lerp(to, k) + Vector3(0, sin(k * PI) * high, 0), 0.0, 1.0, secs).set_ease(Tween.EASE_IN_OUT).set_trans(Tween.TRANS_SINE)
	return t
