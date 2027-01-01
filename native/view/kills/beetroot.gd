extends KillScene
# You have to take hold of them low down, and pull. And twist, with the stubborn ones.

const Limb := preload("res://view/kills/limb.gd")
const Actor := preload("res://view/kills/actor.gd")
const HOLE := preload("res://view/kills/hole.gdshader")
const SOIL := ["#5a3a24", "#3f2a1b", "#7a5230"]
const JUICE := ["#8a0f2c", "#6a0a1e", "#a31238", "#4c0510"]
const MANY := 7

var hole := MeshInstance3D.new()
var earth := ShaderMaterial.new()
var leaf: Actor
var _roots: Array[Limb] = []
var _low := 0.0
var _next := 0.0
var _gone := false


func _begin() -> void:
	secs = 8.6
	from_heading = face_to(from, at)
	heading = face_to(at, from)
	body.look(from + Vector3(0, 1.1, 0), 2.0)
	earth.shader = HOLE
	earth.set_shader_parameter("middle", at)
	earth.render_priority = 1
	var q := QuadMesh.new()
	q.orientation = PlaneMesh.FACE_Y
	q.size = Vector2(1.8, 1.8)
	hole.mesh = q
	hole.material_override = earth
	hole.layers = Stage.ABOVE
	hole.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hole.position = at + Vector3(0, 0.014, 0)
	add_child(hole)
	look((at + from) * 0.5 + Vector3(0, 0.8, 0), 3.3, 0.8, 26.0, 34.0)
	beat(0.5, func() -> void:
		unmask()
		mark("split")
		body.mood("worried"))
	beat(1.05, func() -> void:
		mark("dig")
		key(at, 1.2, "#ffe9d0", 34.0)
		knock(0.15)
		world.fx.burst(from + Vector3(0, 0.1, 0), {n = 22, colours = SOIL, speed = 1.6, up = 2.4, life = 0.8, size = 0.05, spread = 0.3})
		look(at + Vector3(0.1, 0.62, 0.0), 2.6, 1.0, 18.0, 44.0, [at + Vector3(0, 0.15, 0), at + Vector3(0, 0.9, 0), at + Vector3(0, 1.4, 0)]))
	beat(1.35, _up)
	beat(1.9, func() -> void:
		limp("dread", 0.25)
		Carve.dress(body)
		body.face("wide", "o"))
	for i in 3:
		beat(2.65 + 0.42 * i, func() -> void:
			mark("pull")
			knock(0.22)
			if i == 1:
				doll.to("brace", 0.3)
			world.fx.burst(at + Vector3(0, 0.05, 0), {n = 12, colours = SOIL, speed = 1.3, up = 1.8, life = 0.6, size = 0.045, spread = 0.3}))
	beat(4.05, func() -> void:
		mark("wring")
		look(at + Vector3(0.05, 0.5, 0.0), 1.95, 0.9, 14.0, 42.0, [at + Vector3(0, 0.1, 0), at + Vector3(0, 0.8, 0)])
		doll.to("grip", 0.3)
		doll.face("shut", "o")
		cover(body, "blood", 1.3, 1.0, {from = at + Vector3(0, 0.35, 0), reach = 1.5, colour = Color("#8a0f2c"), second = Color("#4c0510")}))
	beat(4.5, func() -> void:
		mark("squeeze")
		knock(0.25)
		splash(at + Vector3(0, 0.6, 0), 1.5)
		blood.pool(Vector2(at.x, at.z), 0.95, 1.8, 1.0))
	beat(5.55, func() -> void:
		mark("gulp")
		knock(0.3)
		_gone = true
		clerk.visible = false
		blood.spurt(at + Vector3(0, 0.1, 0), Vector3.UP, 60, 3.0, 0.5))
	beat(6.35, func() -> void:
		mark("sprout")
		leaf = Actor.new("sprout")
		add_child(leaf)
		leaf.position = at
		leaf.play("sway")
		leaf.scale = Vector3.ONE * 0.01
		cover(leaf, "blood", 0.55, 0.01, {from = at + Vector3(0, 0.1, 0), reach = 0.9})
		look(at + Vector3(0, 0.3, 0), 2.1, 1.2, 16.0, 42.0, [at + Vector3(0, 0.1, 0), at + Vector3(0, 0.4, 0)]))
	beat(7.2, func() -> void: view.truth.act("happy"))


func _up() -> void:
	mark("roots")
	knock(0.2)
	for i in MANY:
		var a := Limb.new("roots", Stage.BOTH)
		a.size = 0.8 + 0.25 * ((i * 37) % 5) / 4.0
		a.begins = -9.0
		Carve.dress(a)
		add_child(a)
		_roots.append(a)


## Round and round, from out of the floor to as far up as they have got.
func _root(i: int, a: Limb) -> void:
	var p := []
	var turn := TAU * i / MANY + 0.4 * i
	var way := 1.0 if i % 3 else -1.0
	var tight := lerpf(0.235, 0.15, soft(4.0, 4.5))
	# Up to the hips at first; with the hips in the ground, round the ribs.
	var high := lerpf(lerpf(0.62, 0.95, (i * 29 % 7) / 6.0), lerpf(0.40, 0.66, (i * 29 % 7) / 6.0), soft(3.3, 4.2))
	high = maxf(0.2, high - 0.8 * soft(5.35, 5.6))
	for k in 9:
		var u := k / 8.0
		var r := lerpf(0.50, tight, smoothstep(0.0, 0.45, u)) + 0.02 * sin(k * 2.0 + i)
		var b := turn + way * u * TAU * lerpf(0.85, 1.35, soft(3.6, 5.2)) + 0.2 * sin(t * 2.0 + i) * (1.0 - u)
		p.append(at + Vector3(sin(b) * r, lerpf(-0.35, high, pow(u, 1.15)), cos(b) * r))
	a.way = Limb.through(p, 0.36)
	var l := a.long()
	var k := smoothstep(0.0, 1.0, span(1.35 + 0.07 * i, 2.35 + 0.06 * i))
	a.out = lerpf(-0.1, l, k)
	if t > 5.55:
		a.out = l * (1.0 - smoothstep(0.0, 1.0, span(5.6 + 0.04 * i, 6.3))) - 0.3 * soft(5.6, 6.3)
	a.toward = Vector3.DOWN
	a.visible = a.out > -0.05 and t < 6.35
	a.lay()


func _frame(dt: float) -> void:
	_low = 0.0
	for i in 3:
		_low -= 0.27 * smoothstep(0.0, 1.0, span(2.65 + 0.42 * i, 2.85 + 0.42 * i))
	_low -= 0.9 * pow(span(5.35, 5.6), 2.0)
	earth.set_shader_parameter("r", 0.40 * soft(2.5, 3.0) * (1.0 - soft(6.0, 6.5)))
	earth.set_shader_parameter("red", soft(4.4, 5.2))
	earth.set_shader_parameter("now", t)
	earth.set_shader_parameter("boil", 0.0)
	# Both hands in the ground.
	var k := soft(0.85, 1.1) * (1.0 - soft(6.6, 7.1))
	if k > 0.01:
		var f := Vector3(sin(from_heading), 0, cos(from_heading))
		var s := Vector3(f.z, 0, -f.x)
		bends["hips"] = Vector3(30.0 * k, 0, 0)
		for q: Array in [["arm_l", 1.0], ["arm_r", -1.0]]:
			reach(q[0], from + f * 0.45 + s * 0.22 * q[1] + Vector3(0, 0.05 + 0.03 * sin(t * 14.0 + q[1]) * (1.0 - soft(5.6, 6.0)), 0), Vector3(1.0, 0.2, 0), k)
	elif bends:
		bends.clear()
		let_arm("arm_l")
		let_arm("arm_r")
	for i in _roots.size():
		_root(i, _roots[i])
	if doll and not _gone:
		var wring := smoothstep(0.0, 1.0, span(4.05, 5.35))
		var thin := 1.0 - 0.34 * wring
		body.global_transform = Transform3D(Basis(Vector3.UP, heading).scaled(Vector3(thin, 1.0 + 0.10 * wring, thin)), at + Vector3(0.012 * sin(t * 40.0) * wring, _low, 0))
		var a := 58.0 * wring
		doll.more = {
			spine_01 = Vector3(0, a, 0), spine_02 = Vector3(0, a, 0), spine_03 = Vector3(0, a, 0), neck_01 = Vector3(0, a * 0.5, 0),
			head = Vector3(-6, 10 * sin(t * 9.0) * (1.0 - wring), 0),
			upperarm = [Vector3(9 * sin(t * 11.0), 0, 0), Vector3(-9 * sin(t * 11.0), 0, 0)],
		}
		_next -= dt
		if wring > 0.15 and _next <= 0.0:
			_next = 0.045
			var b := t * 9.0
			blood.spurt(at + Vector3(0, 0.55 + 0.5 * _rng.randf(), 0), Vector3(sin(b), 0.45, cos(b)), 5, 2.4 + wring, 0.5, 0.024)
	if leaf:
		var g := span(6.35, 7.1)
		var s := 1.0 - pow(1.0 - g, 3.0) + 0.14 * sin(g * PI)
		leaf.scale = Vector3.ONE * maxf(0.01, s)
		leaf.rotation.y = (1.0 - g) * 1.6
		leaf.tick(dt)
