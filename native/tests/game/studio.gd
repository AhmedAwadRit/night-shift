extends Node
## Takes the small pictures of fittings, improvements, floors, walls and customers that the interface sticks in, from
## the models as they are now, and puts them into native/assets/ui/photos. Run it again when models have changed:
##
##   python tools/native/gd.py shot res://tests/game/studio.tscn --sheet x.png        everything, and one sheet to look at
##   python tools/native/gd.py shot res://tests/game/studio.tscn --only fixture_rack,fixture_cat --sheet x.png
##   python tools/native/gd.py import                                                 afterwards, for the built game
##
## UiPhotos says what each is called and how large it is shown.

const Models := preload("res://view/room/models.gd")
const Kit := preload("res://view/room/kit.gd")
const Shell := preload("res://view/room/shell.gd")
const OUT := "res://assets/ui/photos/"
## Drawn this many times larger, then brought down: every pixel is the middle of what it covers.
const K := 6
const EDGE := Color("#0b1f1b")
const STOCK := {
	"rack": ["pickles", "biscuits"], "stand": ["socks"], "fridge": ["milk"], "freezer": ["peas", "ice"], "coffee": ["coffee"], "grill": ["hotdog"],
	"bin": ["socks"], "cooler": ["milk", "peas"], "deli": ["sandwich"],
	"microwave": ["meal", "meal"], "noodles": ["noodles", "noodles"], "slush": ["slush", "slush"], "waffle": ["waffle", "waffle", "waffle"],
}

## How much of what somebody really is counts as their face, from the crown down. 0: all of them.
const HEADS := {"pigeons": 0.0, "beetroot": 0.0, "moth": 0.85, "frost": 1.0, "signal": 0.72, "fossil": 0.5, "sleeper": 0.0, "wax": 1.1}

var _screen := SubViewport.new()
var _cam := Camera3D.new()
var _top := Node3D.new()
var _only: PackedStringArray = []
var _sheet := ""
var _done: Dictionary[String, Image] = {}


func _ready() -> void:
	get_window().size = Vector2i(64, 64)
	var a := OS.get_cmdline_user_args()
	for i in a.size():
		if a[i] == "--only":
			_only = a[i + 1].split(",")
		elif a[i] == "--sheet":
			_sheet = a[i + 1]
	_screen.own_world_3d = true
	_screen.transparent_bg = true
	_screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_screen)
	_screen.add_child(_top)
	_cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	_cam.near = 0.1
	_cam.far = 60.0
	_screen.add_child(_cam)
	# One good lamp over the shoulder, a weaker one from the other side, and a little from below and in front.
	for l: Array in [[Vector3(-3, 7, 6), "#fff6e4", 1.75], [Vector3(7, 3, 2), "#bfe6dc", 0.7], [Vector3(0.6, -0.6, 5), "#cfe0d8", 0.45]]:
		var d := DirectionalLight3D.new()
		d.light_color = Color(l[1])
		d.light_energy = l[2]
		_screen.add_child(d)
		d.look_at_from_position(l[0], Vector3.ZERO)
	_all.call_deferred()


func _all() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	for kind: String in Data.FIXTURES:
		await _take("fixture_" + kind, _fitting.bind(kind), Vector2i(46, 36), 32.0, 50.0 if Data.FIXTURES[kind].flat else 24.0)
	for part: String in Wardrobe.parts():
		for id: String in Wardrobe.parts()[part].of:
			var cut: Vector2 = CUTS.get("%s.%s" % [part, id], CUTS.get(part, CUTS.hat))
			await _take("look_%s_%s" % [part, id], _clerk.bind(part, id), Vector2i(46, 36), ROUND.get(part + "." + id, 14.0), 8.0, cut.y, cut.x, BESIDE.get(part + "." + id, 0.0))
	for id: String in Data.DECOR:
		var poster := Data.DECOR[id].takes == "poster"
		await _take("decor_" + id, _small_thing.bind(id), Vector2i(46, 36), 78.0 if poster else 18.0, 4.0 if poster else 12.0)
	for hook: String in ["poster_0", "poster_1", "poster_2", "clock"]:
		await _take("decor_no_" + hook, _old_thing.bind(hook), Vector2i(46, 36), 78.0, 4.0)
	for id: String in Data.UPGRADES:
		for i in Data.UPGRADES[id].steps.size():
			await _take("upgrade_%s_%d" % [id, i + 1], _upgrade.bind(id, i), Vector2i(46, 36), 32.0, 38.0 if id in ["floor", "mat"] else 46.0 if id == "calculator" else 24.0)
	for sp: String in Data.SPECIES_IDS + Data.NEWCOMERS:
		for below: bool in [false, true]:
			if below and sp in ["person", "vampire"]:
				continue
			var who := _somebody.bind(sp, below)
			var name_ := "truth_" if below else "coat_"
			await _take(name_ + sp, who, Vector2i(44, 60), 20.0, 10.0)
			await _take(("face_" if below else "coatface_") + sp, who, Vector2i(30, 30), 20.0, 10.0, HEADS.get(sp, 0.5) if below else 0.42)
	for f: String in Folk.book().FOLK:
		for below: bool in [false, true]:
			var who := _folk.bind(f, below)
			await _take(("truth_" if below else "coat_") + f, who, Vector2i(44, 60), 20.0, 10.0)
	# Whoever is what they look like has one face.
	for k: String in ["face_person"]:
		if _done.has("coatface_person"):
			_keep(k, _done.coatface_person)
	for f in Data.FLOORS:
		for i in f.pals.size():
			if _wanted("floor_"):
				_keep("floor_%s_%d" % [f.kind, i], _floor(f.kind, f.pals[i]))
	for w in Data.WALLS:
		for i in w.pals.size():
			if _wanted("wall_"):
				var im: Image = Shell._wallpaper(w.kind, w.pals[i]).get_image()
				im.convert(Image.FORMAT_RGBA8)
				_keep("wall_%s_%d" % [w.kind, i], im)
	_show()
	print("%d pictures in %s" % [_done.size(), OUT])
	OS.kill(OS.get_process_id()) if OS.has_environment("NS_KILL") else get_tree().quit()


func _wanted(name_: String) -> bool:
	if not _only:
		return true
	for o in _only:
		if name_.begins_with(o) or o.begins_with(name_):
			return true
	return false


func _keep(name_: String, im: Image) -> void:
	_done[name_] = im
	im.save_png(ProjectSettings.globalize_path(OUT + name_ + ".png"))


## Everything on one sheet, three times as large, on the panel's own ground.
func _show() -> void:
	if not _sheet or not _done:
		return
	var w := 640
	var at := Vector2i(4, 4)
	var high := 0
	var places: Array = []
	for n in _done:
		var z := _done[n].get_size().min(Vector2i(64, 86))
		if at.x + z.x > w:
			at = Vector2i(4, at.y + high + 4)
			high = 0
		places.append([n, at, z])
		high = maxi(high, z.y)
		at.x += z.x + 4
	var all := Image.create_empty(w, at.y + high + 4, false, Image.FORMAT_RGBA8)
	all.fill(Color("#24504c"))
	for p: Array in places:
		all.blend_rect(_done[p[0]], Rect2i(Vector2i.ZERO, p[2]), p[1])
	all.resize(w * 3, all.get_height() * 3, Image.INTERPOLATE_NEAREST)
	all.save_png(_sheet)


# ------------------------------------------------------------- one picture

## Stands it up, looks where it is, moves in until it fills the picture, and takes it. `top`: only so much of it, from
## the crown down.
func _take(name_: String, make: Callable, size: Vector2i, yaw: float, pitch: float, top := 0.0, from := 0.0, beside := 0.0) -> void:
	if not _wanted(name_):
		return
	var n: Node3D = make.call()
	_top.add_child(n)
	for b in n.find_children("*", "", true, false):
		if b is Body:
			b.mood("neutral")
			for i in 20:
				b.advance(1.0 / 20.0)
	await get_tree().process_frame
	var box := Stage.bounds(n)
	if top:
		box = AABB(Vector3(box.position.x, box.end.y - from - top, box.position.z), Vector3(box.size.x, top, box.size.z))
	var mid := box.get_center()
	var a := deg_to_rad(yaw)
	var p := deg_to_rad(pitch)
	var back := Vector3(sin(a) * cos(p), sin(p), cos(a) * cos(p))
	_cam.look_at_from_position(mid + back * 20.0, mid)
	_screen.size = size * K
	var wide := size.x / float(size.y)
	var ball := maxf(0.4, box.size.length()) * 1.05
	_cam.keep_aspect = Camera3D.KEEP_HEIGHT
	_cam.size = maxf(ball, ball / wide)
	if top:
		# A head, whoever it is on.
		_cam.size = top * 1.25
		_cam.position.y += box.end.y - mid.y - _cam.size * 0.46
	var im := await _look()
	if top:
		var used := im.get_used_rect()
		_cam.position += _cam.basis.x * (used.get_center().x - im.get_width() / 2.0) * _cam.size / im.get_height() + _cam.basis.x * beside
		im = await _look()
	if not top:
		var used := im.get_used_rect()
		if used.has_area():
			var unit := _cam.size / im.get_height()
			var c := Vector2(used.get_center()) - Vector2(im.get_size()) / 2.0
			_cam.position += _cam.basis.x * c.x * unit - _cam.basis.y * c.y * unit
			_cam.size = maxf(used.size.y, used.size.x / wide) * unit * 1.08
			im = await _look()
	n.queue_free()
	_keep(name_, _small(im, size))


func _look() -> Image:
	for i in 2:
		await RenderingServer.frame_post_draw
	var im := _screen.get_texture().get_image()
	im.convert(Image.FORMAT_RGBA8)
	return im


## Down to the size it is shown at, whole colours, and a dark line round it.
static func _small(im: Image, size: Vector2i) -> Image:
	var out := Image.create_empty(size.x, size.y, false, Image.FORMAT_RGBA8)
	for y in size.y:
		for x in size.x:
			var c := Vector3.ZERO
			var there := 0.0
			for v in K:
				for u in K:
					var q := im.get_pixel(x * K + u, y * K + v)
					var a := 1.0 if q.a > 0.35 else 0.0
					there += a
					c += Vector3(q.r, q.g, q.b) * a
			if there < K * K * 0.34:
				continue
			c /= there
			var g := c.x * 0.299 + c.y * 0.587 + c.z * 0.114
			c = (Vector3.ONE * g + (c - Vector3.ONE * g) * 1.18).clamp(Vector3.ZERO, Vector3.ONE)
			# A little more light on light and dark on dark, for a picture this small.
			c = c.lerp(c * c * (Vector3.ONE * 3.0 - c * 2.0), 0.35)
			out.set_pixel(x, y, Color(roundf(c.x * 31.0) / 31.0, roundf(c.y * 31.0) / 31.0, roundf(c.z * 31.0) / 31.0))
	var was := out.duplicate() as Image
	for y in size.y:
		for x in size.x:
			if was.get_pixel(x, y).a > 0.0:
				continue
			for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
				var q := Vector2i(x, y) + d
				if Rect2i(Vector2i.ZERO, size).has_point(q) and was.get_pixelv(q).a > 0.0:
					out.set_pixel(x, y, EDGE)
					break
	return out


# ------------------------------------------------------------- what is in them

static func _good(on: Node3D, id: String, at: Transform3D) -> void:
	var m := MeshInstance3D.new()
	m.mesh = Models.goods(id)
	m.transform = at
	on.add_child(m)


static func _fitting(kind: String) -> Node3D:
	var n := Node3D.new()
	var model := Models.get_one("fixtures", kind)
	n.add_child(model)
	for e in model.find_children("empty_*", "Node3D", true, false):
		e.visible = false
	if kind == "lamp":
		# Its pole is thinner than a pixel.
		var k := Kit.new()
		k.box(Vector3(0.06, 1.2, 0.06), "#5a6a64", Vector3(0, 0.1, 0))
		n.add_child(k.done())
	var goods: Array = STOCK.get(kind, [])
	for s: Node3D in model.find_children("slot_*", "Node3D", true, false):
		var i := int(String(s.name).split("_")[1])
		if i < goods.size():
			_good(n, goods[i], Models.within(s, n) * Transform3D(Basis(Vector3.UP, -0.1), Vector3.ZERO))
	return n


## Which part of the clerk a picture of this is of: from how far under the crown, and how much.
const CUTS := {
	"body": Vector2(-0.06, 1.3),
	"hat": Vector2(-0.04, 0.5), "hair": Vector2(-0.02, 0.46), "face": Vector2(0.12, 0.32), "glasses": Vector2(0.1, 0.34),
	"shirt": Vector2(0.38, 0.66), "apron": Vector2(0.5, 0.9), "trousers": Vector2(1.14, 0.62), "shoes": Vector2(1.5, 0.32),
	"badge": Vector2(0.52, 0.26), "extra": Vector2(0.06, 0.5), "extra.gloves": Vector2(0.82, 0.24), "extra.watch": Vector2(0.78, 0.22),
	"extra.scarf": Vector2(-0.04, 0.72), "extra.pin": Vector2(0.42, 0.26), "extra.pencil": Vector2(0.06, 0.34), "extra.plaster": Vector2(0.1, 0.34), "extra.none": Vector2(-0.04, 0.9),
}


## From another side, and off to one side of the middle.
const ROUND := {"hair.tail": 118.0, "hair.bun": 60.0, "extra.pencil": -40.0}
const BESIDE := {"extra.gloves": -0.17, "extra.watch": 0.26, "extra.pin": 0.1, "badge.smile": 0.02}


static func _clerk(part: String, id: String) -> Node3D:
	var n := Node3D.new()
	var b := Body.make("clerk")
	n.add_child(b)
	b.set_process(false)
	var look := {part: id}
	if part == "body":
		look.merge(Wardrobe.USUAL[id])
	if part in ["hair", "face", "glasses", "body"]:
		look.hat = "none"
	if part == "shirt" or part == "trousers":
		look.apron = "waist"
	ClerkView.wear(b, look, Data.APRONS[0])
	return n


static func _small_thing(id: String) -> Node3D:
	if Data.DECOR[id].takes == "light":
		# Two tubes in their tray. All that differs is the colour.
		var k := Kit.new()
		k.box(Vector3(1.5, 0.06, 0.34), "#5f6f6a", Vector3(0, 0.05, 0))
		k.box(Vector3(1.4, 0.05, 0.07), Data.DECOR[id].tint, Vector3(0, 0, 0.09))
		k.box(Vector3(1.4, 0.05, 0.07), Data.DECOR[id].tint, Vector3(0, 0, -0.09))
		var n := Node3D.new()
		n.add_child(k.done())
		n.rotation.x = -0.9
		n.position = Vector3(3, 1.2, 3)
		return n
	var at := Node3D.new()
	var thing := Models.get_one("decor", id)
	at.add_child(thing)
	# Inside the building and off its floor, where the paint is as it should be.
	thing.position = Vector3(3, 1.2, 3)
	return at


## What hangs there when you come.
static func _old_thing(hook: String) -> Node3D:
	var all := Models.get_one("shop", "shell_9x8")
	var was := Models.part(all, hook)
	var n := Node3D.new()
	var t := Models.within(was, all)
	was.get_parent().remove_child(was)
	was.owner = null
	n.add_child(was)
	was.transform = Transform3D(t.basis, Vector3(3, 1.2, 3))
	all.free()
	return n


static func _folk(f: String, below: bool) -> Node3D:
	var n := Node3D.new()
	var b := Body.make(Folk.book().FOLK[f]["truth" if below else "coat"], below)
	n.add_child(b)
	b.set_process(false)
	b.rotation.y = 0.12
	return n


static func _somebody(sp: String, below: bool) -> Node3D:
	var n := Node3D.new()
	if below and sp == "sleeper":
		# In the floor they have not got up yet.
		n.add_child(Models.get_one("creatures", "bed"))
		return n
	if below and sp == "backwards":
		var who := _somebody(sp, false)
		who.rotation.y = PI
		n.add_child(who)
		return n
	var b := Body.make("person_1" if sp == "person" else sp, below)
	n.add_child(b)
	b.set_process(false)
	b.rotation.y = 0.12
	return n


## One of the improvements, as the wholesaler's list has it.
static func _upgrade(id: String, level: int) -> Node3D:
	var n := Node3D.new()
	var k := Kit.new()
	match id:
		"floor":
			var c: Array = [["#dfe3d2", "#3f7a68"], ["#dfe2d8", "#4f8a78"], ["#eef0ea", "#a9b8b0"]][level]
			for i in 4:
				k.box(Vector3(0.46, 0.05, 0.46), c[1] if i % 3 else c[0], Vector3(0.24 if i % 2 else -0.24, 0, -0.24 if i < 2 else 0.24))
			k.box(Vector3(0.46, 0.05, 0.46), c[0], Vector3(0.05, 0.28, -0.3), Vector3(1.15, 0, 0))
			for i in 26 if level == 1 else 0:
				k.box(Vector3(0.06, 0.006, 0.05), ["#c8713f", "#2f6a58", "#f3f0e4"][i % 3], Vector3(Kit.chance(i, 1, 3) - 0.5, 0.05, Kit.chance(i, 2, 3) - 0.5) * Vector3(0.9, 1, 0.9), Vector3(0, i, 0))
			for i in 5 if level == 2 else 0:
				for j in 3:
					k.box(Vector3(0.02, 0.006, 0.34), "#7f9389", Vector3(-0.42 + i * 0.18 + j * 0.03 * (i % 3 - 1), 0.05, -0.32 + j * 0.32), Vector3(0, 0.14 * (i % 3 - 1), 0))
		"mop":
			if level == 0:
				k.round_([[0.0, 0.026], [1.1, 0.026]], "#c79a5b", Vector3(0, 0.08, 0), Vector3(-0.1, 0, -0.09), 6)
				k.box(Vector3(0.78, 0.06, 0.14), "#2766c4", Vector3(0, 0.07, 0))
				for i in 13:
					k.box(Vector3(0.052, 0.05, 0.26), "#cfd6cc" if i % 2 else "#eef0e6", Vector3(-0.36 + i * 0.06, 0.01, 0.13), Vector3(0.12, (i - 6) * 0.02, 0))
			else:
				k.round_([[0.0, 0.38], [0.05, 0.4], [0.09, 0.38]], "#dfe5e2", Vector3.ZERO, Vector3.ZERO, 16)
				k.round_([[0.0, 0.34], [0.16, 0.3], [0.24, 0.16]], "#e4572e", Vector3(0, 0.09, 0), Vector3.ZERO, 14)
				k.round_([[0.0, 0.034], [0.9, 0.034]], "#9aa7a4", Vector3(0, 0.3, 0), Vector3(-0.42, 0, 0), 6)
				k.box(Vector3(0.5, 0.06, 0.07), "#22332f", Vector3(0, 1.1, -0.38))
				k.box(Vector3(0.18, 0.12, 0.11), "#22332f", Vector3(0, 0.96, -0.33))
		"basket":
			var s := 1.22 if level else 1.0
			var c := "#2766c4" if level else "#e4572e"
			k.box(Vector3(0.56 * s, 0.03, 0.38 * s), c, Vector3(0, 0.02, 0))
			for e: float in [-1.0, 1.0]:
				for i in 7:
					k.box(Vector3(0.03, 0.34, 0.03), c, Vector3((-0.28 + i * 0.0933) * s, 0.02, e * 0.2 * s), Vector3(e * 0.12, 0, 0))
				for i in 4:
					k.box(Vector3(0.03, 0.34, 0.03), c, Vector3(e * 0.29 * s, 0.02, (-0.15 + i * 0.1) * s), Vector3(0, 0, -e * 0.12))
				for y: float in [0.18, 0.36]:
					k.box(Vector3(0.68 * s, 0.045, 0.035), c, Vector3(0, y, e * (0.2 + y * 0.12) * s))
					k.box(Vector3(0.035, 0.045, 0.46 * s), c, Vector3(e * (0.29 + y * 0.12) * s, y, 0))
				k.box(Vector3(0.04, 0.26, 0.04), "#22332f", Vector3(e * 0.3 * s, 0.37, 0.03), Vector3(0, 0, e * 0.25))
			k.box(Vector3(0.52 * s, 0.04, 0.04), "#22332f", Vector3(0, 0.6, 0.03))
			_good(n, "socks", Transform3D(Basis(Vector3.BACK, 0.3), Vector3(-0.12, 0.1, 0)))
			_good(n, "candles", Transform3D(Basis(Vector3.BACK, -0.2), Vector3(0.14, 0.12, 0.02)))
			if level:
				_good(n, "biscuits", Transform3D(Basis(), Vector3(0.02, 0.1, -0.12)))
		"calculator":
			n.add_child(preload("res://view/room/calculator.gd").make())
		"mat":
			var w := 1.5 if level else 0.9
			k.box(Vector3(w, 0.05, 0.62), "#22332f", Vector3.ZERO)
			k.box(Vector3(w - 0.1, 0.03, 0.52), "#8a6a42", Vector3(0, 0.045, 0))
			for i in roundi(w * 42):
				k.box(Vector3(0.04, 0.04, 0.04), "#a98452" if i % 3 else "#74572f", Vector3((Kit.chance(i, 1, 5) - 0.5) * (w - 0.14), 0.06, (Kit.chance(i, 2, 5) - 0.5) * 0.46))
			for e: float in [-1.0, 1.0]:
				k.box(Vector3(w - 0.18, 0.06, 0.05), "#e4572e", Vector3(0, 0.055, e * 0.18))
		"backbar":
			for i in level + 1:
				var b := Models.get_one("fixtures", "backbar")
				b.rotation.y = -PI / 2.0
				b.position.x = i * 1.1
				for q in b.find_children("*", "Node3D", true, false):
					if String(q.name).begins_with("unit_") or q.name in ["cable", "empty_0"]:
						q.visible = false
				n.add_child(b)
				var goods: Array = ["candles", "biscuits", "pickles"]
				for s: Node3D in b.find_children("slot_*", "Node3D", true, false):
					_good(n, goods[i], Models.within(s, n) * Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3.ZERO))
		"deep":
			k.box(Vector3(0.72, 0.03, 1.05), "#e9eeee", Vector3(0, 0.12, 0))
			for a: float in [-1.0, 1.0]:
				for b: float in [-1.0, 1.0]:
					k.box(Vector3(0.04, 0.62, 0.04), "#b9c6c4", Vector3(a * 0.36, 0, b * 0.52))
			for i in 8:
				_good(n, "fishflakes", Transform3D(Basis(), Vector3(0.16 if i % 2 else -0.16, 0.15, 0.4 - i / 2 * 0.26)))
			k.box(Vector3(0.72, 0.08, 0.02), "#ffe14a", Vector3(0, 0.08, 0.535))
		"flap":
			k.box(Vector3(0.7, 0.72, 0.6), "#c8553d", Vector3(-0.52, 0, 0))
			k.box(Vector3(0.76, 0.06, 0.68), "#f1eee2", Vector3(-0.52, 0.72, 0))
			k.box(Vector3(0.5, 0.72, 0.6), "#c8553d", Vector3(0.68, 0, 0))
			k.box(Vector3(0.56, 0.06, 0.68), "#f1eee2", Vector3(0.68, 0.72, 0))
			k.box(Vector3(0.05, 0.6, 0.66), "#f1eee2", Vector3(0.4, 0.78, 0), Vector3(0, 0, -0.12))
			k.box(Vector3(0.42, 0.02, 0.5), "#22332f", Vector3(0.14, 0, 0))
		"brew":
			_good(n, "coffee", Transform3D(Basis(), Vector3(-0.13, 0, 0.05)))
			_good(n, "coffee", Transform3D(Basis(), Vector3(0.13, 0, -0.02)))
			k.box(Vector3(0.56, 0.03, 0.34), "#9aa7a4", Vector3(0, -0.03, 0))
		"trolley":
			n.add_child(Models.get_one("fixtures", "trolley"))
		"room":
			for r in 7:
				for i in 6:
					var x := -0.72 + i * 0.27 + (0.13 if r % 2 else 0.0)
					if Vector2(x - 0.02, (r * 0.13 - 0.4) * 1.1).length() < 0.36:
						continue
					k.box(Vector3(0.25, 0.115, 0.16), "#b5452f" if Kit.chance(i, r, 2) > 0.6 else "#c8553d", Vector3(x, r * 0.13, 0))
			for i in 6:
				k.box(Vector3(0.22, 0.1, 0.13), "#c8553d" if i % 2 else "#a63d28", Vector3(-0.3 + Kit.chance(i, 1, 7) * 0.6, 0.1 if i > 3 else 0.0, 0.24 + Kit.chance(i, 2, 7) * 0.24), Vector3(0, i, 0))
			n.add_child(k.done())
			k = Kit.new()
			k.box(Vector3(1.3, 0.85, 0.02), "#ffe9a8" if level else "#dcefe4", Vector3(0, 0.02, -0.12))
			n.add_child(k.done(false))
			return n
	n.add_child(k.done())
	return n


## The pattern in the player's colours, 128 dots to two tiles of room. See shaders/floor.gdshader for what is in it.
static func _floor(kind: String, pal: Array) -> Image:
	var from := (load("res://assets/textures/floor_%s.png" % kind) as Texture2D).get_image()
	if from.is_compressed():
		from.decompress()
	var out := Image.create_empty(128, 128, false, Image.FORMAT_RGBA8)
	for y in 128:
		for x in 128:
			var q := from.get_pixel(x, y)
			var c := Color(pal[0]) * (1.0 - q.r - q.g) + Color(pal[1]) * q.r + Color(pal[2]) * q.g
			c = c * (1.0 + (q.b - 0.5) * 1.3)
			c = c.lerp(c.darkened(0.45), clampf(2.0 - 2.0 * q.a, 0.0, 1.0))
			c.a = 1.0
			out.set_pixel(x, y, c.clamp())
	return out
