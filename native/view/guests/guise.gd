extends RefCounted
# What somebody with a story looks like tonight, and what of it changes while they are here. Their models have loose parts
# (see art/creatures/README.md), and what has happened to them decides which of those are to be seen.

const Models := preload("res://view/room/models.gd")
const BLINDS: Array[String] = ["sorry", "notinservice", "thanks", "n2"]


## Who comes at all: once it is only somebody with a message.
static func choose(l: RefCounted, s: Save, who: String) -> void:
	var b: Dictionary = Folk.book().FOLK[who]
	var m := Folk.of(s, who)
	var node: Dictionary = b.nodes[b.visits[m.visit]]
	if node.has("as"):
		l.coat = node.as if Models.real("people", node.as) else l.coat
		l.truth = ""


## Every loose part of theirs: seen or not.
static func parts(s: Save, who: String) -> Dictionary:
	var m := Folk.of(s, who)
	var f: Array = m.flags
	var out := {}
	match who:
		"oldman":
			var blind := "thanks" if m.visit == "runs2" else "n2" if f.has("helped") else "notinservice" if f.has("retired") else "sorry"
			for b in BLINDS:
				out["blind_" + b] = b == blind
			out.lamp_left = true
			out.lamp_right = f.has("helped")
		"biscuit":
			# Everybody takes one. Nobody rings.
			var left := 0 if f.has("found") else 1 if f.has("strip") else maxi(2, 7 - m.visits * 2)
			for i in 7:
				out["strip_%d" % i] = (i * 3) % 7 < left
		"headland":
			out.beam = true
	return out


static func show(b: Body, all: Dictionary) -> void:
	for id: String in all:
		var n := b.model.find_child(id, true, false) as Node3D
		if n:
			n.visible = all[id]


## They have what they asked for. What it does to them.
static func served(v: GuestView) -> void:
	if v.guest.folk != "oldman" or v.guest.order.get("extra", "") != "can" or v.truth == v.coat:
		return
	var b := v.truth
	v.world.later(0.9, func() -> void:
		b.act("starts")
		show(b, {"blind_sorry": false, "blind_notinservice": false, "blind_n2": true}), [v, b])
	v.world.later(2.2, func() -> void: show(b, {"lamp_right": true}), [v, b])


## One knock, or the end of it. The light goes with it.
static func tap(v: GuestView, down: bool) -> void:
	if v.truth != v.coat:
		show(v.truth, {"beam": down})
	if down and not v.coat.busy():
		v.act("tap")
