extends Node3D
# The clock that begins the night, on the wall between the end of the counter and the stockroom, with the cards in a
# rack beside it. The artists' own is used as soon as it is there: shop/punch_clock, its back at z = 0, facing +z, with
# its middle at the height of its slot. A part called `card` in it is pushed in; `lamp` is lit while the shop is shut.

const Kit := preload("res://view/room/kit.gd")
const Models := preload("res://view/room/models.gd")
const HIGH := 1.2

var _card: Node3D
var _lamp: Node3D
var _rest := Vector3.ZERO


func _init() -> void:
	name = "punch_clock"
	rotation.y = PI / 2.0
	if Models.real("shop", "punch_clock"):
		var n := Models.get_one("shop", "punch_clock")
		add_child(n)
		_card = Models.part(n, "card")
		_lamp = Models.part(n, "lamp")
	else:
		_ours()
	if _card:
		_rest = _card.position


func _ours() -> void:
	var k := Kit.new()
	k.box(Vector3(0.3, 0.42, 0.14), "#5c6b66", Vector3(0, -0.12, 0.075))
	k.box(Vector3(0.34, 0.05, 0.18), "#3a4643", Vector3(0, 0.3, 0.09))
	k.box(Vector3(0.34, 0.05, 0.2), "#3a4643", Vector3(0, -0.17, 0.1))
	k.box(Vector3(0.2, 0.15, 0.02), "#e8e2cb", Vector3(0, 0.1, 0.146))
	k.box(Vector3(0.016, 0.06, 0.02), "#22262a", Vector3(0, 0.17, 0.158))
	k.box(Vector3(0.05, 0.016, 0.02), "#c23b22", Vector3(0.02, 0.165, 0.158))
	k.box(Vector3(0.16, 0.025, 0.02), "#15181a", Vector3(0, -0.02, 0.148))
	# The rack: four of them have not been in for a while.
	k.box(Vector3(0.16, 0.44, 0.03), "#3a4643", Vector3(0.3, -0.14, 0.015))
	for i in 4:
		k.box(Vector3(0.11, 0.07, 0.02), ["#d8c79a", "#cdbb8c", "#d8c79a", "#c3b184"][i], Vector3(0.3 + [0.0, 0.006, -0.004, 0.003][i], -0.1 + i * 0.1, 0.035))
	add_child(k.done())
	var c := Kit.new()
	c.box(Vector3(0.12, 0.16, 0.012), "#f3e3ac", Vector3.ZERO)
	c.box(Vector3(0.12, 0.03, 0.014), "#c23b22", Vector3(0, 0.115, 0))
	_card = c.done()
	_card.position = Vector3(0, -0.06, 0.2)
	add_child(_card)
	var l := Kit.new()
	l.box(Vector3(0.035, 0.035, 0.02), "#ffb21e", Vector3(0.105, 0.245, 0.146))
	_lamp = l.done(false)
	add_child(_lamp)


## Before opening time the lamp is on and the card sticks out of the slot.
func wait_for_it(on: bool) -> void:
	if _lamp:
		_lamp.visible = on
	if _card:
		_card.visible = on
		_card.position = _rest


## The card goes down, the clock bites, the card comes up again.
func stamp() -> void:
	if _card:
		var t := create_tween()
		t.tween_property(_card, "position", _rest - Vector3(0, 0.12, 0), 0.09).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		t.tween_interval(0.12)
		t.tween_property(_card, "position", _rest + Vector3(0, 0.02, 0.06), 0.1)
		t.tween_interval(0.35)
		t.tween_property(_card, "visible", false, 0.0)
	var b := create_tween()
	b.tween_interval(0.09)
	b.tween_property(self, "scale", Vector3(1.05, 0.93, 1.05), 0.04)
	b.tween_property(self, "scale", Vector3.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if _lamp:
		b.tween_property(_lamp, "visible", false, 0.0)
