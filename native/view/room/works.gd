extends RefCounted
# What is inside the things that break: fuses in their row, the grate over the drain, and what comes up out of it.
# Used by the shop itself (night_things.gd) and by the benches where they are mended (prep/*_bench.gd).

const Kit := preload("res://view/room/kit.gd")
const Machines := preload("res://view/room/machines.gd")
const COLOURS := {"green": Color("#3fae5a"), "red": Color("#e0402c"), "grey": Color("#aab4b0"), "blue": Color("#2f8fe0")}
## In the box's own space: x along the wall, y up from its foot, z out of it.
## The box hangs clear of the fire extinguisher.
const FOOT := Vector3(0.02, 1.0, 0.0)
const ROW := 0.295
const SPARES := 0.165
const FACE := 0.0765


static func at_row(i: int) -> Vector3:
	return Vector3(-0.106 + i * 0.053, ROW, FACE)


static func at_spare(i: int) -> Vector3:
	return Vector3(-0.09 + i * 0.06, SPARES, FACE)


## A screwed-in one, its face towards z: porcelain, with a window in its colour. Burnt, it is as black as what did it.
static func fuse(colour: String, dead := false) -> Node3D:
	var k := Kit.new()
	var turn := Vector3(PI / 2.0, 0, 0)
	k.round_([[0.0, 0.0225], [0.014, 0.0225], [0.022, 0.018]], "#1d1917" if dead else "#efe8d8", Vector3.ZERO, turn, 14)
	k.round_([[0.022, 0.012], [0.0245, 0.011]], "#0b0908" if dead else COLOURS[colour], Vector3.ZERO, turn, 12)
	if dead:
		for i in 5:
			k.box(Vector3(0.011, 0.005, 0.0015), "#3a2a20" if i % 2 else "#0b0908", Vector3(cos(i * 1.3) * 0.024, sin(i * 1.3) * 0.024, 0.001), Vector3(0, 0, i * 1.3))
	return k.done()


## The plate they sit in, its printing and its copper.
static func plate(row: Array) -> Node3D:
	var n := Node3D.new()
	var k := Kit.new()
	k.box(Vector3(0.276, 0.08, 0.003), "#35423e", Vector3(0, ROW - 0.04, FACE - 0.004))
	k.box(Vector3(0.276, 0.066, 0.003), "#2c3734", Vector3(0, SPARES - 0.033, FACE - 0.004))
	k.box(Vector3(0.25, 0.008, 0.003), "#c98a45", Vector3(0, ROW + 0.047, FACE - 0.003))
	for i in row.size():
		var p := at_row(i)
		# What belongs in it is painted over each place.
		k.box(Vector3(0.03, 0.011, 0.002), COLOURS[row[i]], p + Vector3(0, 0.0275, -0.001))
		k.round_([[0.0, 0.0235], [0.001, 0.0235]], "#0c1110", p + Vector3(0, 0, -0.001), Vector3(PI / 2.0, 0, 0), 14)
		k.box(Vector3(0.006, 0.012, 0.003), "#c98a45", p + Vector3(0, 0.038, -0.002))
	n.add_child(k.done())
	return n


static func lever() -> Node3D:
	var k := Kit.new()
	k.box(Vector3(0.016, 0.052, 0.014), "#d23a26", Vector3(0, -0.004, 0.006))
	k.box(Vector3(0.024, 0.016, 0.018), "#f2e9d6", Vector3(0, 0.04, 0.008))
	return k.done()


static func fuses(m: FuseMend) -> Node3D:
	var n := Node3D.new()
	n.add_child(plate(m.row))
	for i in m.row.size():
		var f := fuse(m.row[i], i == m.dead)
		f.position = at_row(i)
		n.add_child(f)
	return n


## Cast iron, a hand's breadth and a half wide.
static func grate() -> Node3D:
	var k := Kit.new()
	for s: float in [-1.0, 1.0]:
		k.box(Vector3(0.27, 0.012, 0.016), "#93a29a", Vector3(0, 0, s * 0.127))
		k.box(Vector3(0.016, 0.012, 0.27), "#93a29a", Vector3(s * 0.127, 0, 0))
	for i in 5:
		k.box(Vector3(0.25, 0.011, 0.016), "#82918a", Vector3(0, 0, -0.084 + i * 0.042))
	k.box(Vector3(0.014, 0.01, 0.25), "#74837c", Vector3.ZERO)
	return k.done()


static func plunger() -> Node3D:
	var n := Node3D.new()
	var k := Kit.new()
	Machines.skin(k, [[0.0, 0.068], [0.03, 0.066], [0.058, 0.045], [0.072, 0.02]], "#b5382a", 14)
	k.round_([[0.07, 0.022], [0.09, 0.018]], "#8f2a1f", Vector3.ZERO, Vector3.ZERO, 12)
	k.round_([[0.088, 0.0105], [0.46, 0.0105]], "#d9a866", Vector3.ZERO, Vector3.ZERO, 8)
	n.add_child(k.done())
	return n


## What comes up, lying on its back, about a hand long.
static func finding(what: String) -> Node3D:
	var k := Kit.new()
	match what:
		"hair":
			for i in 30:
				var a := i * 2.4
				var r := 0.012 * sqrt(i)
				k.box(Vector3(0.06 + 0.02 * (i % 3), 0.007, 0.006), ["#2b1d18", "#3d2a20", "#1a1210"][i % 3], Vector3(cos(a) * r, 0.006 + (i % 6) * 0.006, sin(a) * r), Vector3(0.2 * sin(i), a + 0.8, 0.2 * cos(i * 2.0)))
			k.box(Vector3(0.05, 0.008, 0.014), "#d0528a", Vector3(0.02, 0.046, 0.01), Vector3(0, 0.6, 0.1))
		"glove":
			k.box(Vector3(0.08, 0.026, 0.09), "#7a5233", Vector3(0, 0, 0))
			for i in 4:
				k.box(Vector3(0.016, 0.02, 0.065 if i == 1 or i == 2 else 0.055), "#8a5f3c", Vector3(-0.03 + i * 0.02, 0.003, -0.068), Vector3(0.1 * i, 0.05 * (i - 1.5), 0))
			k.box(Vector3(0.05, 0.02, 0.018), "#8a5f3c", Vector3(0.054, 0.003, 0.0), Vector3(0, 0.6, 0))
			k.box(Vector3(0.09, 0.03, 0.03), "#d8cdb2", Vector3(0, -0.001, 0.055))
			k.round_([[0.0, 0.02], [0.004, 0.02]], "#c0392b", Vector3(0, 0.026, 0.0), Vector3.ZERO, 10)
		"teeth":
			for s: float in [0.0, 1.0]:
				for i in 9:
					if s == 0.0 and i == 2 or s == 1.0 and i == 6:
						continue
					var a := PI * (0.08 + 0.84 * i / 8.0)
					var p := Vector3(cos(a) * 0.042, 0.012 + s * 0.022, sin(a) * 0.05 - 0.02)
					k.box(Vector3(0.0125, 0.013, 0.011), "#f4ecd2" if i != 4 or s == 0.0 else "#e0b04a", p, Vector3(0, -a + PI / 2.0, 0))
				for i in 9:
					var a := PI * (0.05 + 0.9 * i / 8.0)
					k.box(Vector3(0.018, 0.012, 0.017), "#d2707a", Vector3(cos(a) * 0.041, s * 0.047, sin(a) * 0.049 - 0.021), Vector3(0, -a + PI / 2.0, 0))
		"key":
			k.box(Vector3(0.012, 0.008, 0.095), "#d9a83c", Vector3(0, 0.004, -0.02))
			for i in 3:
				k.box(Vector3(0.022, 0.008, 0.011), "#d9a83c", Vector3(0.014, 0.004, -0.058 + i * 0.016))
			Machines.skin(k, [[0.004, 0.022], [0.012, 0.022], [0.012, 0.013], [0.004, 0.013]], "#d9a83c", 12)
			k.box(Vector3(0.045, 0.006, 0.07), "#a8322a", Vector3(0.03, 0.002, 0.05), Vector3(0, 0.5, 0))
			k.box(Vector3(0.03, 0.002, 0.026), "#f6ecd2", Vector3(0.032, 0.0085, 0.054), Vector3(0, 0.5, 0))
	return k.done()
