extends "res://dev/bench.gd"
# The whole range where it is sold, all at once, in the shop's own light. It lives outside the
# Godot project and is not shipped. Everything else is as in native/dev/bench.gd.
#
#   python tools/native/gd.py shot C:/…/art/products/shelf.tscn --view all --view back --out shelf_{view}.png
#
#   all      the camera the game is played with
#   back, middle, front, cold    twice as close, one row at a time
#   near     three times closer, as in the hand

## Kind, tile x, tile z, tiles wide, what is on it. A list in a list: some of each.
const RANGE := [
	["coffee", 0, 0, 1, ["coffee"]],
	["grill", 2, 0, 1, ["hotdog"]],
	["fridge", 5, 0, 1, ["sandwich"]],
	["fridge", 6, 0, 1, ["water"]],
	["fridge", 7, 0, 1, ["fizz"]],
	["fridge", 8, 0, 1, ["milk"]],
	["rack", 3, 2, 2, ["newspaper", "painkillers"]],
	["rack", 5, 2, 2, ["socks", "bulb"]],
	["rack", 7, 2, 2, ["crisps", "candles"]],
	["rack", 3, 4, 2, ["fishflakes", "salt"]],
	["rack", 5, 4, 2, ["plantfood", "pickles"]],
	["rack", 7, 4, 2, ["birdseed", "biscuits"]],
	["rack", 3, 6, 2, ["chocolate", "glue"]],
	["rack", 5, 6, 2, ["batteries", "foil"]],
	["freezer", 7, 6, 2, ["ice", ["peas", "lolly"]]],
]
const CAMERAS := {
	all = {},
	back = {target = Vector3(5.6, 0.5, 2.3), view = 4.15},
	middle = {target = Vector3(5.6, 0.5, 4.3), view = 4.15},
	front = {target = Vector3(5.6, 0.5, 6.3), view = 4.15},
	cold = {target = Vector3(6.9, 0.7, 0.8), view = 4.15},
	near = {target = Vector3(5.9, 0.5, 2.5), view = 2.77},
}

var look := {}


func build() -> void:
	stage.room(W, D)
	lay(opt.floor, opt.tier)
	var shell := put("shop", "shell_9x8", Vector3.ZERO)
	counter = put("fixtures", "counter", Vector3(1.485, 0, 3.5))
	stage.lamp("counter", counter)
	front = put("shop", "shell_front", Vector3.ZERO)
	fixed = [shell, front, put("street", "stop", Vector3.ZERO)]
	bus = put("street", "bus", Vector3(4.1, 0, -4.55))
	var solids := [stage.box("counter", counter)]
	var measured: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../docs/native/baseline/measured.json"))).fittings
	for f: Array in RANGE:
		var n := put("fixtures", f[0], Vector3(f[1] + f[3] / 2.0, 0, f[2] + 0.5))
		fittings.append(n)
		for e in n.find_children("empty_*", "", true, false) + n.find_children("once_*", "", true, false) + n.find_children("some_*", "", true, false):
			e.visible = false
		for place in f[4].size():
			var what: Array = f[4][place] if f[4][place] is Array else [f[4][place]]
			var spots: Array = measured[f[0]].slots[place]
			for j in spots.size():
				var id: String = what[j * what.size() / spots.size()]
				var g := load_model("products", id + "_b" if j % 2 and FileAccess.file_exists(ROOT + "products/%s_b.glb" % id) else id)
				g.position = Vector3(spots[j][0], spots[j][1], spots[j][2])
				g.rotation.y = (j % 3) * 0.1 - 0.1
				n.add_child(g)
				goods.append(g)
		if Stage.Lamps.KINDS.has(f[0]):
			stage.lamp(f[0], n)
		solids.append(stage.box(f[0], n))
	stage.furnish(solids)
	stage.still(fixed)
	grime(0)


func calm() -> void:
	super()
	if look:
		stage.go(look)


func shoot(v: String, more := "") -> void:
	if not CAMERAS.has(v):
		await super(v, more)
		return
	var out: String = opt.out
	opt.out = out.replace("{view}", v + more)
	look = CAMERAS[v]
	await super("night")
	look = {}
	opt.out = out
