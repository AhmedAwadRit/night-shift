extends Node3D
# Things that fall, roll over and lie there: bones, pieces, a mop. Each is a box as far as the floor
# is concerned, and comes to rest on the side it is nearest to.
#
#   var l := Loose.new()
#   l.drop(node, speed, spin)            node stays where it is and belongs to this from now on
#   l.landed.connect(func(node, how_hard): …)

signal landed(node: Node3D, how_hard: float)

const FALL := 9.0


class One:
	var node: Node3D
	var v := Vector3()
	var w := Vector3()
	var box := AABB()
	var still := false
	var slide := 1.0       ## how much of its speed a piece keeps sliding: ice 0.35, wood 4
	var hit := false
	var after := 0.0


var all: Array[One] = []
var ground := 0.0
## What they bounce off and come to lie on, and how big the floor is.
var walls: Array[AABB] = []
var room := Vector2(99, 99)


func drop(n: Node3D, v := Vector3(), w := Vector3(), slide := 4.0, after := 0.0) -> One:
	var o := One.new()
	o.node = n
	o.v = v
	o.w = w
	o.slide = slide
	o.after = after
	if n.get_parent() == null:
		add_child(n)
	elif n.get_parent() != self:
		n.reparent(self)
	o.box = _own_box(n)
	all.append(o)
	return o


static func _own_box(n: Node3D) -> AABB:
	var out := AABB()
	for m: Node in [n] + n.find_children("*", "MeshInstance3D", true, false):
		if m is MeshInstance3D and m.mesh:
			var t := Transform3D()
			var up: Node = m
			while up != n:
				t = (up as Node3D).transform * t
				up = up.get_parent()
			var b: AABB = t * m.get_aabb()
			out = out.merge(b) if out.has_surface() else b
	return out


static func _lowest(o: One) -> float:
	var low := INF
	for i in 8:
		low = minf(low, (o.node.basis * o.box.get_endpoint(i)).y)
	return low


func _bump(o: One, dt: float) -> void:
	var p := o.node.position
	var q := p + o.v * dt
	if (q.x < 0.08 and o.v.x < 0.0) or (q.x > room.x - 0.08 and o.v.x > 0.0):
		o.v.x *= -0.35
	if (q.z < 0.08 and o.v.z < 0.0) or (q.z > room.y - 0.08 and o.v.z > 0.0):
		o.v.z *= -0.35
	for b in walls:
		var big := b.grow(0.05)
		if not big.has_point(Vector3(q.x, minf(q.y, b.end.y + 0.04), q.z)) or q.y > b.end.y:
			continue
		if p.x < big.position.x or p.x > big.end.x:
			o.v.x *= -0.35
		elif p.z < big.position.z or p.z > big.end.z:
			o.v.z *= -0.35


## The floor, or the board they are above.
func _under(o: One) -> float:
	var y := ground
	var p := o.node.position
	for b in walls:
		if p.y > b.end.y - 0.06 and p.x > b.position.x and p.x < b.end.x and p.z > b.position.z and p.z < b.end.z:
			y = maxf(y, b.end.y)
	return y


func tick(dt: float) -> void:
	for o in all:
		if o.still or not is_instance_valid(o.node):
			continue
		if o.after > 0.0:
			o.after -= dt
			continue
		o.v.y -= FALL * dt
		_bump(o, dt)
		o.node.position += o.v * dt
		if o.w.length_squared() > 0.0001:
			o.node.basis = Basis(o.w.normalized(), o.w.length() * dt) * o.node.basis
		var low := o.node.position.y + _lowest(o)
		var ground_ := _under(o)
		if low > ground_:
			continue
		o.node.position.y += ground_ - low
		if o.v.y < -0.6:
			landed.emit(o.node, -o.v.y)
			o.v.y *= -0.24
			o.w *= 0.6
		else:
			o.v.y = 0.0
		var slow := exp(-o.slide * dt)
		o.v.x *= slow
		o.v.z *= slow
		o.w *= exp(-5.0 * dt)
		# Over onto the side it is nearest to, as if it had weight.
		var b := o.node.basis.orthonormalized()
		var best := 0
		var most := 0.0
		for i in 3:
			# The thin way of the box wants to be the upright one.
			var q := absf(b[i].y) / maxf(0.02, o.box.size[i])
			if q > most:
				most = q
				best = i
		var up := b[best] * signf(b[best].y)
		var axis := up.cross(Vector3.UP)
		var off := axis.length()
		if off > 0.01:
			var size := o.node.basis.get_scale()
			o.node.basis = (Basis(axis / off, minf(asin(clampf(off, 0.0, 1.0)), dt * (2.0 + 9.0 * off))) * b).scaled_local(size)
			o.node.position.y = ground_ - _lowest(o)
		elif Vector2(o.v.x, o.v.z).length() < 0.03 and o.v.y == 0.0:
			o.still = true
