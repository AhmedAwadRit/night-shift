extends RefCounted
# The machines of the third brief and what comes out of them, built in code like the clock on the wall: microwave, noodle
# bar, slush machine, waffle iron, and the four dishes. Models.get_one() hands them out until somebody draws better ones
# into assets/models. In a machine's own axes x is right and z is towards whoever works there; the worktop is at TOP.
#
# Parts that move have names, and the benches in native/prep take hold of them by those:
#   microwave  door (hinged at its left), plate, glow, clock, b_min b_half b_power b_clear b_start, forks
#   noodles    water, basket, pot_clear, pot_red
#   slush      auger_blue auger_red, tap_blue tap_red
#   waffle     iron (turns about its middle), upper (hinged at the back of it), jug

const Kit := preload("res://view/room/kit.gd")
const Dots := preload("res://view/room/dots.gd")
const TOP := 0.91
const KINDS := {"fixtures": ["microwave", "noodles", "slush", "waffle"], "products": ["meal", "noodles", "slush", "waffle"]}

## Where the oven stands, and how big it is: foot in the middle of its front.
const OVEN := Vector3(-0.06, TOP + 0.014, 0.0)
const OVEN_W := 0.56
const OVEN_H := 0.31
const OVEN_D := 0.35
const DOOR_W := 0.41
const PLATE := Vector3(-0.135, TOP + 0.04, -0.17)
const BUTTONS := ["min", "half", "power", "clear", "start"]

const POT := Vector3(-0.2, TOP, -0.14)
const SOUP := {"clear": Vector3(0.17, TOP, -0.06), "red": Vector3(0.34, TOP, -0.03)}
const TINS := {"egg": Vector3(0.1, TOP, -0.29), "greens": Vector3(0.235, TOP, -0.29), "chilli": Vector3(0.37, TOP, -0.29)}

const TAPS := {"blue": Vector3(-0.125, 1.135, 0.115), "red": Vector3(0.125, 1.135, 0.115)}
const BLUE := "#2f8fe0"
const RED := "#e0344a"

const IRON := Vector3(0.0, TOP + 0.115, -0.02)
const IRON_W := 0.25


static func has(group: String, id: String) -> bool:
	return KINDS.has(group) and id in KINDS[group]


static func build(group: String, id: String) -> Node3D:
	var n := Node3D.new()
	match group + "/" + id:
		"fixtures/microwave":
			_microwave(n)
		"fixtures/noodles":
			_noodle_bar(n)
		"fixtures/slush":
			_slush_machine(n)
		"fixtures/waffle":
			_waffle_iron(n)
		"products/meal":
			_add(n, "", meal_tray(1.75, "#d8652a", true))
		"products/noodles":
			_noodle_cup(n)
		"products/slush":
			_slush_cup(n)
		"products/waffle":
			_waffle_in_paper(n)
	return n


static func _add(to: Node3D, name_: String, n: Node3D, at := Vector3.ZERO) -> Node3D:
	if name_:
		n.name = name_
	n.position += at
	to.add_child(n)
	return n


static func _mark(to: Node3D, name_: String, at: Vector3, turn := 0.0) -> void:
	var m := Node3D.new()
	m.name = name_
	m.position = at
	m.rotation.y = turn
	to.add_child(m)


## Words in dots on a plate of their own, a line to each. `dot`: how big one dot is.
static func sign_(lines: Array, ink: String, ground: String, dot: float, edge := 2) -> MeshInstance3D:
	var wide := 0
	for l: String in lines:
		wide = maxi(wide, Dots.columns(l).size())
	var im := Image.create_empty(wide + edge * 2, lines.size() * 9 - 2 + edge * 2, false, Image.FORMAT_RGBA8)
	im.fill(Color(ground))
	for i in lines.size():
		Dots.centre(im, lines[i], edge + i * 9, Color(ink))
	im.generate_mipmaps()
	var m := HouseMaterial.plain(Color.WHITE)
	m.set_shader_parameter("albedo_texture", ImageTexture.create_from_image(im))
	var n := MeshInstance3D.new()
	n.mesh = Kit.new().card(Vector2(im.get_width(), im.get_height()) * dot)
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n


## See-through, for cups and tanks.
static func glass(colour: Color) -> ShaderMaterial:
	var out := ShaderMaterial.new()
	out.shader = HouseMaterial.GLASS
	out.render_priority = 1
	out.set_shader_parameter("albedo", colour)
	out.set_shader_parameter("shine", 0.5)
	return out


## What they all stand on: a cupboard with two doors and a worktop that sticks out a little.
static func _cupboard(k: Kit, front: String, frame: String, top: String, knob: String) -> void:
	k.box(Vector3(0.8, 0.09, 0.7), "#1b1f1e", Vector3(0, 0, -0.02))
	k.box(Vector3(0.86, 0.775, 0.745), frame, Vector3(0, 0.09, -0.018))
	for s: float in [-1.0, 1.0]:
		var x := s * 0.21
		k.box(Vector3(0.4, 0.72, 0.02), front, Vector3(x, 0.117, 0.362))
		for e: float in [-1.0, 1.0]:
			k.box(Vector3(0.05, 0.72, 0.014), Color(front).lightened(0.08), Vector3(x + e * 0.175, 0.117, 0.376))
			k.box(Vector3(0.3, 0.05, 0.014), Color(front).lightened(0.08), Vector3(x, 0.117 + (0.67 if e > 0 else 0.0), 0.376))
		k.box(Vector3(0.018, 0.12, 0.022), knob, Vector3(s * 0.045, 0.5, 0.392))
	k.box(Vector3(0.9, 0.046, 0.84), top, Vector3(0, TOP - 0.046, 0))
	k.box(Vector3(0.9, 0.012, 0.012), Color(top).lightened(0.22), Vector3(0, TOP - 0.01, 0.416))


# ------------------------------------------------------------------ microwave

static func _microwave(n: Node3D) -> void:
	var k := Kit.new()
	_cupboard(k, "#8f9f8a", "#67766a", "#b98a55", "#e6dfc8")
	var o := OVEN
	# On it: paper plates, and somebody's plant that did not like it there.
	k.round_([[0.0, 0.05], [0.012, 0.085], [0.05, 0.085], [0.05, 0.07]], "#efe9da", o + Vector3(-0.13, OVEN_H, -0.19), Vector3.ZERO, 14)
	k.round_([[0.0, 0.035], [0.06, 0.045], [0.066, 0.045]], "#b8552c", o + Vector3(0.17, OVEN_H, -0.2), Vector3.ZERO, 10)
	for i in 5:
		k.box(Vector3(0.008, 0.07, 0.008), "#8a7a3a", o + Vector3(0.17, OVEN_H + 0.055, -0.2), Vector3(sin(i * 2.1) * 0.7, i, cos(i * 1.7) * 0.8))
	# Spare boxes in the gap beside it, standing like books.
	var shades := ["#c2402a", "#e0a42e", "#3c7fa0", "#d8cdb2", "#8c5aa0"]
	for i in 5:
		k.box(Vector3(0.022, 0.15, 0.12), shades[i], Vector3(0.262 + i * 0.027, TOP, -0.25), Vector3(0, 0, -0.05 if i == 4 else 0.0))
	_oven(n, k, "#d9cfb4")
	_add(n, "", sign_(["PRICK", "FILM"], "#b32c1c", "#efe6c6", 0.0042), Vector3(-0.22, 0.56, 0.3845))
	var f := Kit.new()
	f.round_([[0.0, 0.036], [0.09, 0.04], [0.09, 0.034], [0.01, 0.03]], "#3c6e8f", Vector3.ZERO, Vector3.ZERO, 12)
	for i in 4:
		f.box(Vector3(0.008, 0.13, 0.003), "#c4ccca", Vector3(0.012 * (i - 1.5), 0.03, 0.006 * sin(i * 2.0)), Vector3(0.05 * sin(i), i * 0.6, 0.14 * (i - 1.5)))
	_add(n, "forks", f.done(), Vector3(0.34, TOP, 0.02))
	for i in 3:
		_mark(n, "slot_0_%02d" % i, Vector3(-0.27 + i * 0.27, TOP, 0.23), 0.1 - i * 0.1)


## The one on the counter: nothing but the oven, with Odete's list of how long things take stuck to the top of it.
static func counter_oven() -> Node3D:
	var n := Node3D.new()
	var k := Kit.new()
	var o := OVEN
	k.box(Vector3(0.13, 0.002, 0.1), "#f4a8bd", o + Vector3(-0.1, OVEN_H, -0.15), Vector3(0, 0.12, 0))
	for i in 4:
		k.box(Vector3(0.09 - 0.018 * (i % 2), 0.001, 0.006), "#7a3550", o + Vector3(-0.1, OVEN_H + 0.002, -0.182 + i * 0.02), Vector3(0, 0.12, 0))
	_oven(n, k, "#c9d3cf")
	return n


## The oven by itself, with everything in it that moves. What `k` has so far goes along.
static func _oven(n: Node3D, k: Kit, body: String) -> void:
	var o := OVEN
	var back := o.z - OVEN_D / 2.0
	# A hollow one: five walls, and the works behind the buttons.
	k.box(Vector3(OVEN_W, 0.014, OVEN_D), body, o + Vector3(0, 0, -OVEN_D / 2.0))
	k.box(Vector3(OVEN_W, 0.016, OVEN_D), body, o + Vector3(0, OVEN_H - 0.016, -OVEN_D / 2.0))
	k.box(Vector3(OVEN_W, OVEN_H, 0.014), body, Vector3(o.x, o.y, o.z - OVEN_D + 0.007))
	k.box(Vector3(0.014, OVEN_H, OVEN_D), body, Vector3(o.x - OVEN_W / 2.0 + 0.007, o.y, back))
	k.box(Vector3(OVEN_W - DOOR_W - 0.014, OVEN_H, OVEN_D), body, Vector3(o.x + OVEN_W / 2.0 - (OVEN_W - DOOR_W - 0.014) / 2.0, o.y, back))
	k.box(Vector3(DOOR_W - 0.03, 0.002, OVEN_D - 0.03), "#8f938c", o + Vector3(-0.07, 0.015, -OVEN_D / 2.0))
	k.box(Vector3(DOOR_W - 0.03, OVEN_H - 0.03, 0.002), "#767b76", Vector3(o.x - 0.07, o.y + 0.014, o.z - OVEN_D + 0.016))
	for x: float in [-0.25, 0.25]:
		k.box(Vector3(0.04, 0.014, 0.04), "#1c1d1c", Vector3(o.x + x, TOP, o.z - 0.05))
	# The panel, and how hot it has been in its time.
	var px := o.x + OVEN_W / 2.0 - 0.072
	k.box(Vector3(0.128, OVEN_H - 0.02, 0.006), "#3a3d38", Vector3(px, o.y + 0.01, o.z + 0.002))
	k.box(Vector3(0.108, 0.058, 0.004), "#0c1410", Vector3(px, o.y + OVEN_H - 0.082, o.z + 0.006))
	k.box(Vector3(0.16, 0.002, 0.1), "#b7a476", o + Vector3(-0.1, OVEN_H, -0.22))
	n.add_child(k.done())

	var d := Kit.new()
	var h := OVEN_H - 0.008
	for s: float in [0.0, 1.0]:
		d.box(Vector3(0.046 if s else 0.04, h, 0.022), "#2e312d", Vector3(0.02 + s * (DOOR_W - 0.043), 0, 0.012))
		d.box(Vector3(DOOR_W, 0.05, 0.022), "#2e312d", Vector3(DOOR_W / 2.0, s * (h - 0.05), 0.012))
	for i in 9:
		d.box(Vector3(DOOR_W - 0.08, 0.0035, 0.004), "#171a18", Vector3(DOOR_W / 2.0, 0.058 + i * 0.0225, 0.006))
	d.box(Vector3(0.016, h - 0.05, 0.02), "#cfc6ab", Vector3(DOOR_W - 0.022, 0.025, 0.034))
	_add(n, "door", d.done(), Vector3(o.x - OVEN_W / 2.0 + 0.002, o.y + 0.004, o.z))

	var p := Kit.new()
	p.round_([[0.0, 0.11], [0.006, 0.125], [0.008, 0.12]], "#a9b9b6", Vector3.ZERO, Vector3.ZERO, 18)
	p.box(Vector3(0.2, 0.0015, 0.006), "#c9d6d3", Vector3(0, 0.008, 0))
	_add(n, "plate", p.done(), PLATE - Vector3(0, 0.016, 0))
	var g := Kit.new()
	g.box(Vector3(DOOR_W - 0.04, OVEN_H - 0.04, 0.003), "#7a4a1c", Vector3(o.x - 0.07, o.y + 0.018, o.z - OVEN_D + 0.02))
	g.box(Vector3(DOOR_W - 0.04, 0.002, OVEN_D - 0.05), "#6b3f16", o + Vector3(-0.07, 0.018, -OVEN_D / 2.0))
	_add(n, "glow", g.done(false)).visible = false
	_add(n, "clock", clock_face("12:00", ""), Vector3(px, o.y + OVEN_H - 0.08, o.z + 0.0088))
	for i in BUTTONS.size():
		var b := Kit.new()
		b.box(Vector3(0.1, 0.024, 0.01), ["#d8d2bd", "#d8d2bd", "#d9a23a", "#a5553c", "#4f9a5a"][i], Vector3.ZERO)
		_add(n, "b_" + BUTTONS[i], b.done(), button(i))


static func button(i: int) -> Vector3:
	return Vector3(OVEN.x + OVEN_W / 2.0 - 0.072, OVEN.y + OVEN_H - 0.12 - i * 0.0345, OVEN.z + 0.008)


## What stands on the oven's little screen: how long, and how hot.
static func clock_face(words: String, under: String) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = Kit.new().card(Vector2(0.1, 0.0531))
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := HouseMaterial.plain(Color.WHITE)
	m.set_shader_parameter("emission", Color.WHITE)
	n.material_override = m
	write_clock(n, words, under)
	return n


static func write_clock(n: MeshInstance3D, words: String, under: String) -> void:
	var im := Image.create_empty(32, 17, false, Image.FORMAT_RGBA8)
	im.fill(Color("#08120d"))
	Dots.centre(im, words, 1, Color("#63ffae"))
	Dots.centre(im, under, 9, Color("#ffb43c"))
	(n.material_override as ShaderMaterial).set_shader_parameter("albedo_texture", ImageTexture.create_from_image(im))
	(n.material_override as ShaderMaterial).set_shader_parameter("emission_texture", ImageTexture.create_from_image(im))


## A plastic tray with something in it. `big`: how many times its real size. `film`: peeled back at one corner.
static func meal_tray(big := 1.0, food := "#d8652a", eaten := false) -> Node3D:
	var k := Kit.new()
	var s := Vector3(0.15, 0.03, 0.105) * big
	k.box(Vector3(s.x - 0.02 * big, s.y, s.z - 0.02 * big), "#24282a", Vector3.ZERO)
	for e: float in [-1.0, 1.0]:
		k.box(Vector3(s.x, 0.005 * big, 0.012 * big), "#3b4144", Vector3(0, s.y, e * (s.z / 2.0 - 0.006 * big)))
		k.box(Vector3(0.012 * big, 0.005 * big, s.z), "#3b4144", Vector3(e * (s.x / 2.0 - 0.006 * big), s.y, 0))
	k.box(Vector3(s.x - 0.026 * big, 0.004 * big, s.z - 0.026 * big), food, Vector3(0, s.y, 0))
	for i in 11:
		var at := Vector3(sin(i * 2.4) * 0.05 * big, s.y + 0.003 * big, cos(i * 1.7) * 0.03 * big)
		k.box(Vector3(0.018, 0.003, 0.014) * big, [Color(food).lightened(0.35), Color(food).darkened(0.25), Color("#f3d98a")][i % 3], at, Vector3(0, i * 0.9, 0))
	if eaten:
		k.box(Vector3(0.05, 0.003, 0.05) * big, "#dfe7e6", Vector3(0.05 * big, s.y + 0.012 * big, -0.03 * big), Vector3(0.5, 0.4, 0.3))
		k.box(Vector3(0.008, 0.004, 0.1) * big, "#f1f1ec", Vector3(-0.02 * big, s.y + 0.022 * big, 0.015 * big), Vector3(-0.5, 0.5, 0))
	return k.done()


# ------------------------------------------------------------------ noodle bar

static func _noodle_bar(n: Node3D) -> void:
	var k := Kit.new()
	_cupboard(k, "#8e2b22", "#5c1a17", "#3a2a20", "#e0b04a")
	# Two posts, a bit of roof and a cloth in strips.
	for s: float in [-1.0, 1.0]:
		k.box(Vector3(0.035, 0.5, 0.035), "#4a2f1e", Vector3(s * 0.41, TOP, -0.38))
	k.box(Vector3(0.94, 0.03, 0.2), "#6e2018", Vector3(0, 1.395, -0.33), Vector3(0.16, 0, 0))
	k.box(Vector3(0.94, 0.02, 0.02), "#e0b04a", Vector3(0, 1.384, -0.235))
	for i in 6:
		k.box(Vector3(0.138, 0.13 + 0.012 * (i % 2), 0.006), "#c23a29" if i % 2 else "#e9dcc0", Vector3(-0.3625 + i * 0.145, 1.25 - 0.012 * (i % 2), -0.243), Vector3(0.05 * sin(i * 2.0), 0, 0))
	# A ring of fire, and the pot on it.
	k.box(Vector3(0.34, 0.03, 0.3), "#2b2f31", POT)
	k.round_([[0.03, 0.14], [0.05, 0.14], [0.05, 0.12]], "#121415", POT, Vector3.ZERO, 16)
	k.round_([[0.05, 0.13], [0.21, 0.135], [0.215, 0.142], [0.225, 0.142], [0.225, 0.128], [0.19, 0.126]], "#aab4b6", POT, Vector3.ZERO, 20)
	for s: float in [-1.0, 1.0]:
		k.box(Vector3(0.035, 0.014, 0.07), "#6f7a7d", POT + Vector3(s * 0.155, 0.17, 0))
	# Three tins with what goes on top.
	for id: String in TINS:
		var at: Vector3 = TINS[id]
		k.box(Vector3(0.125, 0.07, 0.13), "#c5cdcc", at)
		k.box(Vector3(0.11, 0.004, 0.115), "#59625f", at + Vector3(0, 0.07, 0))
		for i in 9:
			var p := at + Vector3(-0.036 + (i % 3) * 0.036, 0.07, -0.036 + (i / 3) * 0.036)
			match id:
				"egg":
					k.round_([[0.0, 0.016], [0.012, 0.019], [0.018, 0.012]], "#f6efdf", p, Vector3(0.2, i, 0), 8)
					k.round_([[0.018, 0.009], [0.021, 0.006]], "#f0a526", p, Vector3(0.2, i, 0), 7)
				"greens":
					k.box(Vector3(0.026, 0.016, 0.024), ["#5fae4b", "#8fce6a", "#3f8a3c"][i % 3], p, Vector3(0.3 * sin(i), i, 0.2))
				"chilli":
					k.box(Vector3(0.03, 0.01, 0.01), ["#d2271c", "#f04a2c", "#a81a15"][i % 3], p + Vector3(0, 0.004 * (i % 2), 0), Vector3(0, i * 1.1, 0.2))
	# A stack of bowls, chopsticks in a tin.
	for i in 4:
		k.round_([[0.0, 0.032], [0.045, 0.052], [0.048, 0.053], [0.048, 0.047]], "#efe6d0" if i % 2 else "#d9442c", Vector3(-0.37, TOP + i * 0.014, 0.05), Vector3.ZERO, 14)
	k.round_([[0.0, 0.028], [0.09, 0.028], [0.09, 0.023]], "#2f6b5e", Vector3(-0.38, TOP, -0.33), Vector3.ZERO, 10)
	for i in 7:
		k.box(Vector3(0.006, 0.16, 0.006), "#d9b27a", Vector3(-0.38 + 0.005 * (i - 3), TOP + 0.02, -0.33), Vector3(0.1 * sin(i * 2.0), 0, 0.06 * (i - 3)))
	n.add_child(k.done())
	var words := sign_(["NOODLES"], "#ffe2a0", "#8e1d16", 0.0062)
	_add(n, "", words, Vector3(0, 0.665, 0.392))

	var w := Kit.new()
	w.round_([[0.0, 0.124], [0.004, 0.12]], "#cfd9c4", Vector3.ZERO, Vector3.ZERO, 18)
	for i in 9:
		w.round_([[0.003, 0.014], [0.009, 0.008]], "#eef3e4", Vector3(sin(i * 2.4) * 0.03 * sqrt(i), 0, cos(i * 2.4) * 0.03 * sqrt(i)), Vector3.ZERO, 6)
	_add(n, "water", w.done(), POT + Vector3(0, 0.195, 0))
	_add(n, "basket", basket(), POT + Vector3(0.0, 0.215, 0.0))
	for id: String in SOUP:
		var p := Kit.new()
		p.round_([[0.0, 0.055], [0.09, 0.062], [0.1, 0.064], [0.1, 0.056], [0.085, 0.054]], "#c7a04a" if id == "clear" else "#7c8a8d", Vector3.ZERO, Vector3.ZERO, 14)
		p.round_([[0.084, 0.055], [0.086, 0.05]], "#e6c46a" if id == "clear" else "#c2331f", Vector3.ZERO, Vector3.ZERO, 14)
		p.box(Vector3(0.02, 0.012, 0.018), "#e6dfc8", Vector3(-0.066, 0.092, 0))
		p.box(Vector3(0.11, 0.014, 0.02), "#2a1c14", Vector3(0.115, 0.08, 0), Vector3(0, 0, 0.16))
		var pot: Node3D = _add(n, "pot_" + id, p.done(), SOUP[id])
		pot.rotation.y = -0.5
	_mark(n, "light_0", Vector3(0, 1.33, -0.12))
	for i in 3:
		_mark(n, "slot_0_%02d" % i, Vector3(-0.2 + i * 0.22, TOP, 0.27))


## A wire basket on a long handle, for lifting them out.
static func basket() -> Node3D:
	var k := Kit.new()
	for i in 12:
		var a := TAU * i / 12.0
		k.box(Vector3(0.004, 0.07, 0.004), "#9aa6a8", Vector3(cos(a) * 0.064, -0.07, sin(a) * 0.064))
	skin(k, [[0.0, 0.07], [0.008, 0.07], [0.008, 0.062], [0.0, 0.062]], "#c9d2d3", 14)
	skin(k, [[-0.072, 0.0], [-0.072, 0.056], [-0.068, 0.06]], "#8b979a", 12)
	k.box(Vector3(0.012, 0.01, 0.17), "#9aa6a8", Vector3(0, 0.012, 0.14), Vector3(-0.3, 0, 0))
	k.box(Vector3(0.022, 0.02, 0.09), "#6b3d22", Vector3(0, 0.046, 0.25), Vector3(-0.3, 0, 0))
	return k.done()


## A nest of them. `soft`: lying down and shiny, not standing up and dry.
static func nest(soft := false, wide := 0.05) -> Node3D:
	var k := Kit.new()
	for i in 26:
		var a := i * 2.4
		var out := wide * sqrt((i + 1) / 26.0)
		k.box(Vector3(wide * 0.8, 0.005, 0.006), ["#f2d98c", "#e2bd62", "#f8e7ad"][i % 3], Vector3(cos(a) * out * 0.75, 0.004 + (i % 5) * (0.003 if soft else 0.006), sin(a) * out * 0.75), Vector3(0.2 * sin(i), -a + PI / 2.0, 0.12 * cos(i * 3.0)))
	return k.done()


## A turned thing without lids, for whatever one looks into.
static func skin(k: Kit, rings: Array, colour: Variant, sides := 18) -> void:
	var all: Array = []
	for r: Array in rings:
		var ring: Array[Vector3] = []
		for i in sides:
			var a := TAU * i / sides
			ring.append(Vector3(cos(a) * r[1], r[0], sin(a) * r[1]))
		all.append(ring)
	k.loft(all, colour)


static func bowl(big := 1.0) -> Node3D:
	var k := Kit.new()
	var b := big
	k.round_([[0.0, 0.04 * b], [0.012 * b, 0.043 * b]], "#b2301f", Vector3.ZERO, Vector3.ZERO, 18)
	skin(k, [[0.012 * b, 0.043 * b], [0.05 * b, 0.062 * b]], "#d9442c")
	skin(k, [[0.05 * b, 0.0622 * b], [0.064 * b, 0.068 * b]], "#f2e5c4")
	skin(k, [[0.064 * b, 0.068 * b], [0.07 * b, 0.072 * b], [0.07 * b, 0.066 * b]], "#d9442c")
	skin(k, [[0.07 * b, 0.066 * b], [0.05 * b, 0.059 * b], [0.0125 * b, 0.04 * b], [0.0125 * b, 0.0]], "#f0e2c6")
	return k.done()


static func _noodle_cup(n: Node3D) -> void:
	var b := 1.75
	n.add_child(bowl(b))
	var k := Kit.new()
	k.round_([[0.058 * b, 0.064 * b], [0.061 * b, 0.064 * b]], "#d9a542", Vector3.ZERO, Vector3.ZERO, 16)
	k.round_([[0.064 * b, 0.02 * b], [0.072 * b, 0.014 * b]], "#f6efdf", Vector3(0.05, 0, 0.03), Vector3.ZERO, 9)
	k.round_([[0.072 * b, 0.009 * b], [0.075 * b, 0.006 * b]], "#f0a526", Vector3(0.05, 0, 0.03), Vector3.ZERO, 8)
	for i in 6:
		k.box(Vector3(0.022, 0.012, 0.02), "#6cb552" if i % 2 else "#3f8a3c", Vector3(-0.05 + sin(i * 2.0) * 0.03, 0.068 * b, -0.02 + cos(i * 2.0) * 0.03), Vector3(0, i, 0.2))
	for s: float in [0.0, 1.0]:
		k.box(Vector3(0.009, 0.2, 0.009), "#d9b27a", Vector3(-0.02 + s * 0.03, 0.09, -0.04), Vector3(-0.35, 0, 0.12 - s * 0.1))
	n.add_child(k.done())
	_add(n, "", nest(true, 0.085), Vector3(0, 0.06 * b, 0))


# ------------------------------------------------------------------ slush

static func _slush_machine(n: Node3D) -> void:
	var k := Kit.new()
	_cupboard(k, "#dfe6e4", "#9fb0b2", "#4b5a60", "#2f8fe0")
	var steel := "#b9c5c8"
	k.box(Vector3(0.62, 0.2, 0.34), steel, Vector3(0, TOP, -0.2))
	k.box(Vector3(0.6, 0.012, 0.36), "#333b3f", Vector3(0, TOP + 0.2, -0.19))
	k.box(Vector3(0.54, 0.02, 0.21), "#4f5b60", Vector3(0, TOP, 0.1))
	for i in 8:
		k.box(Vector3(0.5, 0.004, 0.01), "#9aa8ac", Vector3(0, TOP + 0.02, 0.018 + i * 0.023))
	for i in 5:
		k.box(Vector3(0.44, 0.008, 0.004), "#6d7b80", Vector3(0, TOP + 0.05 + i * 0.022, -0.029))
	# The roof over the tanks, with what it is.
	k.box(Vector3(0.6, 0.075, 0.4), "#22313a", Vector3(0, 1.425, -0.17))
	for s: float in [-1.0, 0.0, 1.0]:
		k.box(Vector3(0.018, 0.3, 0.02), steel, Vector3(s * 0.285, 1.125, 0.02 if s else 0.03))
		k.box(Vector3(0.018, 0.3, 0.02), steel, Vector3(s * 0.285, 1.125, -0.35))
	k.box(Vector3(0.58, 0.3, 0.02), "#8b999d", Vector3(0, 1.125, -0.365))
	for id: String in TAPS:
		var at: Vector3 = TAPS[id]
		k.box(Vector3(0.05, 0.045, 0.1), "#2a3338", at + Vector3(0, 0.0, -0.055))
		k.round_([[-0.022, 0.014], [0.004, 0.017]], "#dfe6e4", at, Vector3.ZERO, 10)
	# Cups, lids and straws at the sides.
	k.round_([[0.0, 0.034], [0.1, 0.036], [0.1, 0.031]], "#31444c", Vector3(0.38, TOP, 0.06), Vector3.ZERO, 12)
	for i in 8:
		k.box(Vector3(0.007, 0.2, 0.007), ["#e0344a", "#f4f4ee", "#2f8fe0"][i % 3], Vector3(0.38 + 0.008 * sin(i * 2.0), TOP + 0.01, 0.06 + 0.008 * cos(i * 2.0)), Vector3(0.12 * sin(i * 1.7), 0, 0.1 * cos(i * 2.2)))
	n.add_child(k.done())
	for id: String in TAPS:
		var x: float = TAPS[id].x
		var c: String = BLUE if id == "blue" else RED
		# What is in the tank: a heap that shines a little, and the paddle in front of it that never stops.
		var s := Kit.new()
		s.box(Vector3(0.235, 0.2, 0.33), Color(c).darkened(0.1), Vector3(x + signf(x) * 0.015, 1.13, -0.17))
		s.box(Vector3(0.2, 0.03, 0.27), c, Vector3(x + signf(x) * 0.015, 1.33, -0.17))
		for i in 14:
			s.box(Vector3.ONE * (0.016 + 0.01 * (i % 3)), Color(c).lightened(0.3 + 0.12 * (i % 3)), Vector3(x + signf(x) * 0.015 + sin(i * 2.4) * 0.085, 1.335 + 0.012 * (i % 2), -0.17 + cos(i * 1.9) * 0.1), Vector3(i, i * 2.0, i * 0.7))
		var glow: MeshInstance3D = s.done()
		glow.material_override = glow.material_override.duplicate()
		(glow.material_override as ShaderMaterial).set_shader_parameter("emission", Color(c) * 0.35)
		glow.name = "juice_" + id
		n.add_child(glow)
		var paddle := Node3D.new()
		var blades: MeshInstance3D = _blades(c)
		paddle.add_child(blades)
		_add(n, "auger_" + id, paddle, Vector3(x + signf(x) * 0.015, 1.235, 0.002))
		var t := Kit.new()
		t.box(Vector3(0.02, 0.085, 0.014), "#e8eeee", Vector3(0, 0, 0))
		t.round_([[0.075, 0.016], [0.085, 0.022], [0.105, 0.02], [0.112, 0.01]], c, Vector3.ZERO, Vector3.ZERO, 10)
		_add(n, "tap_" + id, t.done(), TAPS[id] + Vector3(0, 0.03, 0.0))
	_add(n, "", sign_(["SLUSH"], "#eafcff", "#2f8fe0", 0.0078), Vector3(0, 1.424, 0.0335))
	_mark(n, "light_0", Vector3(0, 1.3, 0.2))
	for i in 3:
		_mark(n, "slot_0_%02d" % i, Vector3(-0.28 + i * 0.28, TOP, 0.3))


static func _blades(c: String) -> MeshInstance3D:
	var k := Kit.new()
	for i in 3:
		var a := PI * i / 3.0
		k.box(Vector3(0.017, 0.17, 0.012), Color(c).lightened(0.5), -Vector3(-sin(a), cos(a), 0) * 0.085, Vector3(0, 0, a))
	k.round_([[-0.008, 0.024], [0.012, 0.02]], "#e8eeee", Vector3.ZERO, Vector3(PI / 2.0, 0, 0), 10)
	return k.done()


## A clear cup: foot, rim, height. What is in it is somebody else's business.
static func clear_cup(foot: float, rim: float, high: float) -> Node3D:
	var n := Node3D.new()
	var k := Kit.new()
	skin(k, [[0.0, foot], [high, rim]], "#ffffff")
	var wall: MeshInstance3D = k.done(false)
	wall.material_override = glass(Color(0.8, 0.95, 1.0, 0.2))
	n.add_child(wall)
	var r := Kit.new()
	skin(r, [[high - 0.004, rim + 0.0005], [high + 0.002, rim + 0.003], [high + 0.005, rim], [high + 0.004, rim - 0.003]], "#eef6f6")
	r.round_([[0.0, foot], [0.006, foot + 0.001]], "#dbe8e9", Vector3.ZERO, Vector3.ZERO, 18)
	n.add_child(r.done())
	return n


static func dome(rim: float) -> Node3D:
	var n := Node3D.new()
	var k := Kit.new()
	k.round_([[0.0, rim], [0.018, rim * 0.93], [0.034, rim * 0.72], [0.043, rim * 0.36]], "#ffffff", Vector3.ZERO, Vector3.ZERO, 16)
	var d: MeshInstance3D = k.done(false)
	d.material_override = glass(Color(0.85, 0.96, 1.0, 0.3))
	n.add_child(d)
	var r := Kit.new()
	r.round_([[-0.006, rim + 0.004], [0.004, rim + 0.004], [0.005, rim - 0.004]], "#eef6f6", Vector3.ZERO, Vector3.ZERO, 16)
	n.add_child(r.done())
	return n


static func straw(c := "#e0344a", long := 0.2) -> Node3D:
	var k := Kit.new()
	for i in 7:
		k.box(Vector3(0.008, long / 7.0, 0.008), c if i % 2 else "#f7f5ec", Vector3(0, i * long / 7.0, 0))
	return k.done()


static func _slush_cup(n: Node3D) -> void:
	var k := Kit.new()
	k.round_([[0.0, 0.06], [0.01, 0.062]], "#dbe8e9", Vector3.ZERO, Vector3.ZERO, 16)
	k.round_([[0.01, 0.062], [0.1, 0.073]], BLUE, Vector3.ZERO, Vector3.ZERO, 16)
	k.round_([[0.1, 0.073], [0.18, 0.083]], RED, Vector3.ZERO, Vector3.ZERO, 16)
	k.round_([[0.18, 0.09], [0.19, 0.09], [0.192, 0.082]], "#eef6f6", Vector3.ZERO, Vector3.ZERO, 16)
	k.round_([[0.19, 0.08], [0.215, 0.07], [0.235, 0.04], [0.24, 0.015]], "#ff7f8c", Vector3.ZERO, Vector3.ZERO, 14)
	for i in 8:
		k.box(Vector3.ONE * 0.014, "#ffc3c9" if i % 2 else "#a9dcff", Vector3(cos(i * 2.4) * 0.078, 0.03 + i * 0.019, sin(i * 2.4) * 0.078), Vector3(i, i, i))
	n.add_child(k.done())
	var s := straw("#2f8fe0", 0.2)
	s.rotation.z = -0.22
	_add(n, "", s, Vector3(0.01, 0.13, 0))


# ------------------------------------------------------------------ waffle

static func _waffle_iron(n: Node3D) -> void:
	var k := Kit.new()
	_cupboard(k, "#d99a3e", "#8c5a22", "#efe3c6", "#5b2f14")
	# The stand: a foot and two arms, with the iron hung between them.
	k.box(Vector3(0.38, 0.022, 0.32), "#2c2f31", Vector3(IRON.x, TOP, IRON.z - 0.01))
	for s: float in [-1.0, 1.0]:
		k.box(Vector3(0.03, 0.14, 0.05), "#4a4f52", Vector3(IRON.x + s * 0.175, TOP + 0.01, IRON.z))
		k.round_([[-0.012, 0.03], [0.012, 0.03]], "#8e979a", Vector3(IRON.x + s * 0.175, IRON.y, IRON.z), Vector3(0, 0, PI / 2.0), 12)
	# What goes on it, and a stack of paper.
	for i in 5:
		k.box(Vector3(0.19, 0.003, 0.15), ["#f6ecd2", "#e9dcb9"][i % 2], Vector3(-0.3, TOP + i * 0.003, 0.26), Vector3(0, 0.03 * sin(i * 2.0), 0))
	# A little board at the back, cut like one of them.
	k.box(Vector3(0.3, 0.3, 0.022), "#b8752a", Vector3(0.0, 1.1, -0.38))
	for i in 9:
		k.box(Vector3(0.07, 0.07, 0.012), "#e6b057", Vector3(-0.088 + (i % 3) * 0.088, 1.127 + (i / 3) * 0.088, -0.366))
	k.box(Vector3(0.03, 0.2, 0.02), "#5b2f14", Vector3(0, TOP, -0.39))
	n.add_child(k.done())
	_add(n, "", sign_(["WAFFLES"], "#fff3d0", "#8c3f14", 0.0062), Vector3(0, 0.665, 0.392))
	var iron := Node3D.new()
	var low := _plate()
	iron.add_child(low)
	var up := Node3D.new()
	up.name = "upper"
	up.position = Vector3(0, 0, -IRON_W / 2.0 - 0.01)
	var lid := _plate()
	lid.rotation.z = PI
	lid.position = Vector3(0, 0, IRON_W / 2.0 + 0.01)
	up.add_child(lid)
	iron.add_child(up)
	_add(n, "iron", iron, IRON)
	_add(n, "jug", jug(), Vector3(-0.3, TOP, 0.03))
	_mark(n, "light_0", Vector3(0.1, 1.35, 0.1))
	for i in 3:
		_mark(n, "slot_0_%02d" % i, Vector3(-0.27 + i * 0.27, TOP, 0.33))


## One half of the iron, lying with its squares up at y 0.
static func _plate() -> Node3D:
	var k := Kit.new()
	k.box(Vector3(IRON_W + 0.03, 0.03, IRON_W + 0.03), "#3a3f42", Vector3(0, -0.036, 0))
	k.box(Vector3(IRON_W + 0.012, 0.006, IRON_W + 0.012), "#23272a", Vector3(0, -0.008, 0))
	for x in 4:
		for z in 4:
			k.box(Vector3(0.036, 0.007, 0.036), "#565e62", Vector3((x - 1.5) * 0.06, -0.003, (z - 1.5) * 0.06))
	k.box(Vector3(0.03, 0.018, 0.12), "#1a1c1d", Vector3(0, -0.03, IRON_W / 2.0 + 0.07))
	return k.done()


static func jug() -> Node3D:
	var k := Kit.new()
	k.round_([[0.0, 0.044], [0.09, 0.05], [0.12, 0.046], [0.125, 0.05], [0.125, 0.043], [0.1, 0.042]], "#f2efe4", Vector3.ZERO, Vector3.ZERO, 14)
	k.round_([[0.04, 0.0494], [0.055, 0.05]], "#3c7fa0", Vector3.ZERO, Vector3.ZERO, 14)
	k.round_([[0.1005, 0.0425], [0.104, 0.04]], "#f0d48a", Vector3.ZERO, Vector3.ZERO, 14)
	k.box(Vector3(0.024, 0.012, 0.024), "#f2efe4", Vector3(0.05, 0.112, 0))
	k.box(Vector3(0.012, 0.07, 0.016), "#f2efe4", Vector3(-0.074, 0.03, 0))
	for y: float in [0.03, 0.09]:
		k.box(Vector3(0.03, 0.012, 0.016), "#f2efe4", Vector3(-0.06, y, 0))
	return k.done()


## One waffle, lying, its middle at the foot of it: how big, and its colour.
static func waffle(wide := 0.24, colour := Color("#e0a04a")) -> Node3D:
	var k := Kit.new()
	var cell := wide / 4.0
	k.box(Vector3(wide, 0.012 * wide / 0.24, wide), colour.darkened(0.16), Vector3.ZERO)
	for i in 5:
		var at := (i - 2) * cell * 0.97
		k.box(Vector3(wide, 0.022 * wide / 0.24, 0.016 * wide / 0.24), colour, Vector3(0, 0.0, at))
		k.box(Vector3(0.016 * wide / 0.24, 0.022 * wide / 0.24, wide), colour.lightened(0.07), Vector3(at, 0.0005, 0))
	return k.done()


static func _waffle_in_paper(n: Node3D) -> void:
	var w := waffle(0.2, Color("#e0a04a"))
	w.rotation = Vector3(PI / 2.0 - 0.1, 0, 0.0)
	_add(n, "", w, Vector3(0, 0.15, -0.01))
	var k := Kit.new()
	k.box(Vector3(0.22, 0.13, 0.012), "#f6ecd2", Vector3(0, 0.0, 0.03), Vector3(-0.1, 0, 0))
	k.box(Vector3(0.22, 0.1, 0.012), "#e3d5b0", Vector3(0, 0.0, -0.03), Vector3(0.05, 0, 0))
	k.box(Vector3(0.22, 0.018, 0.014), "#d9442c", Vector3(0, 0.07, 0.0305), Vector3(-0.1, 0, 0))
	k.round_([[0.0, 0.05], [0.03, 0.055], [0.055, 0.035], [0.07, 0.01]], "#fffaf0", Vector3(0.015, 0.215, 0.0), Vector3.ZERO, 10)
	for i in 4:
		k.round_([[0.0, 0.012], [0.014, 0.014], [0.022, 0.006]], "#b3203c" if i % 2 else "#3b2f78", Vector3(0.015 + cos(i * 1.7) * 0.03, 0.25, sin(i * 1.7) * 0.03), Vector3.ZERO, 7)
	n.add_child(k.done())
