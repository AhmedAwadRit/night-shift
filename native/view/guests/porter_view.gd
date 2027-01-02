class_name PorterView
extends Node3D
## Whoever drives the wholesaler's van, for as long as they are out of it, with the boxes in their arms. An ordinary
## person, above the floor and in it. Where they are and what they carry is the rules' business (Delivery).

const Models := preload("res://view/room/models.gd")
const Boxes := preload("res://view/room/boxes.gd")
const ID := "driver"
const INSTEAD := "person_3"

var body: Body
var place := Vector3()
## Where the rules had them a step before, and which way.
var was := Vector2()
var _stack: Node3D
var _shown: Array[String] = []
var _phase := ""
## One on its way from their arms to the floor: [it, from where, to where, how far].
var _down: Array = []


func _init() -> void:
	name = "Porter"
	body = Body.make(ID if Models.real("people", ID) else INSTEAD)
	add_child(body)
	body.set_process(false)
	Stage.show_only(body, Stage.BOTH, true)


func tick(d: Delivery, dt: float, between: float) -> void:
	place = Vector3(lerpf(was.x, d.x, between), 0.0, lerpf(was.y, d.z, between))
	if d.phase != _phase:
		_phase = d.phase
		match _phase:
			"loads":
				body.act("take", Vector3(Delivery.BACK.x + 0.62, 0.85, Delivery.BACK.y - 0.45))
			"sets":
				_set_one(d)
	_carry(d)
	body.position = place
	body.turn_to(d.heading)
	body.move(d.speed)
	body.advance(dt)
	if _down:
		_down[3] = minf(1.0, _down[3] + dt / (Delivery.SETS * 0.9))
		var k: float = _down[3]
		(_down[0] as Node3D).global_transform = (_down[1] as Transform3D).interpolate_with(_down[2], k * k * (3.0 - 2.0 * k))


## The boxes in their arms, the one that goes down first on top.
func _carry(d: Delivery) -> void:
	var now: Array[String] = []
	var from := 1 if _phase == "sets" else 0
	for i in range(from, d.arms.size()):
		now.append("%s %d" % [d.arms[i].id, d.arms[i].n])
	if _phase != "sets" and _down:
		(_down[0] as Node3D).queue_free()
		_down = []
	if now == _shown:
		return
	_shown = now
	if _stack:
		body.release(null, _stack)
		_stack.queue_free()
		_stack = null
	if not now:
		return
	_stack = Node3D.new()
	for i in now.size():
		var c := Models.get_one("fixtures", "crate")
		c.position.y = (now.size() - 1 - i) * Boxes.HIGH
		c.rotation.y = 0.05 * (i % 2)
		_stack.add_child(c)
		Boxes.fill(c, now[i].get_slice(" ", 0), int(now[i].get_slice(" ", 1)))
	Stage.show_only(_stack, Stage.BOTH)
	body.hold(_stack, "crate")


func _set_one(d: Delivery) -> void:
	if not _stack or not d.at():
		return
	var at := d.at()
	var c := Models.get_one("fixtures", "crate")
	add_child(c)
	Boxes.fill(c, d.arms[0].id, d.arms[0].n)
	Stage.show_only(c, Stage.BOTH)
	c.global_transform = (_stack.get_child(0) as Node3D).global_transform
	var to := Transform3D(Basis(Vector3.UP, Boxes.turned(at.level)), Vector3(at.x, at.level * Boxes.HIGH, at.z))
	_down = [c, c.global_transform, to, 0.0]
	body.act("set_down", to.origin + Vector3(0, 0.235, 0))
