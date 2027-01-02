extends Node3D
# What the third brief put into the shop: three lamps over the counter, the mop where it leans on the first night, the
# telephone, Odete's card beside the clock, the fuse box, the drain, whoever taps at the window, and what lies on the
# counter: money, and goods nobody has picked up yet. World owns it and tells it what happens; it never changes a rule.

const Kit := preload("res://view/room/kit.gd")
const Models := preload("res://view/room/models.gd")
const HandBasket := preload("res://view/room/hand_basket.gd")
const Works := preload("res://view/room/works.gd")
const Machines := preload("res://view/room/machines.gd")
const LAMP := Vector3(0.24, 2.44, 1.35)
const TOP := 1.03
const CANDLE := Vector3(1.19, TOP, 3.0)
const GLASS_AT := Vector3(6.35, 0, -0.34)
const COPPER := ["#ffe9b8", "#ffb54a", "#fff6dd"]
const SPARKS := {"n": 12, "colours": ["#fff4c2", "#ffd34d", "#9fd8ff"], "speed": 2.3, "up": 1.2, "life": 0.32, "size": 0.022}
const SHARDS := {"n": 10, "colours": ["#ffe9b8", "#c9d8d2", "#8fa39c"], "speed": 1.1, "up": 0.4, "life": 0.5, "size": 0.024}
const GLUG := {"n": 7, "colours": ["#5d6b4a", "#7c8a5c", "#46513a"], "speed": 0.9, "up": 1.5, "life": 0.5, "size": 0.035}

var _oven: Node3D
## {node, bulb, mat, light, want, now, swing, buzz} for each lamp.
var _lamps: Array[Dictionary] = []
var _hang := Node3D.new()
var _mop: Node3D
var _phone: Node3D
## The light it throws round itself with each ring.
var _glow: MeshInstance3D
var _handset: Node3D
var _card: Node3D
var _box: Node3D
var _door: Node3D
var _drain: Node3D
var _tapper: Node3D
var _hand: Node3D
## The hand basket on the counter, and what was in it when it was last looked at.
var _basket: HandBasket
var _inside := ""
## Candles for whoever has lost this night before: {node, flame, left} each.
var _candles: Array[Dictionary] = []
var _lift := 0.0
var _seen := 0.0
var _spark := 0.0
var _t := 0.0
## {guest id: node} for what they have put down, and for what was put down for them, with what it shows.
var _down: Dictionary[int, Node3D] = {}
var _what: Dictionary[int, String] = {}
var _world: World
var _night: Night


func _init() -> void:
	name = "NightThings"
	add_child(_hang)


func clear() -> void:
	for n: Node in get_children():
		if n != _hang:
			n.queue_free()
	for n: Node in _hang.get_children():
		n.queue_free()
	_lamps.clear()
	_candles.clear()
	_down.clear()
	_what.clear()
	_mop = null
	_phone = null
	_oven = null
	_glow = null
	_card = null
	_box = null
	_drain = null
	_tapper = null
	_basket = null
	_inside = ""
	_night = null


func begin(world: World, n: Night) -> void:
	clear()
	_world = world
	_night = n
	var dm := n.dm
	if n.danger:
		for i in 3:
			_lamps.append(_make_lamp(LAMP + Vector3(0, 0, i * 1.5), i))
		for i in n.danger.candles:
			_candles.append(_make_candle(CANDLE + Vector3(0.03 * (i % 2), 0, i * 0.17), i))
	if n.mop_at:
		_mop = Models.get_one("fixtures" if Models.real("fixtures", "mop") else "people", "mop")
		_mop.position = Vector3(n.mop_at[0], 0.02, 0.24)
		_mop.rotation = Vector3(-0.16, 0.5, 0.1)
		add_child(_mop)
		# And the bucket, which stays where it is.
		var b := Kit.new()
		b.round_([[0.0, 0.1], [0.01, 0.105], [0.19, 0.135], [0.2, 0.145], [0.21, 0.145]], "#e3b52c", Vector3(n.mop_at[0] + 0.34, 0.0, 0.26), Vector3.ZERO, 14)
		b.round_([[0.205, 0.128], [0.2115, 0.128]], "#54635a", Vector3(n.mop_at[0] + 0.34, 0.001, 0.26), Vector3.ZERO, 14)
		add_child(b.done())
		world.stage.wire(_mop)
	if Warmth.stands(n):
		_oven = Machines.counter_oven()
		_oven.position = Vector3(Warmth.X, TOP - Machines.TOP, Warmth.place(dm)[1])
		add_child(_oven)
		world.stage.wire(_oven)
	if n.house:
		_make_phone(Vector3(Night.PHONE_X + 0.04, TOP, dm.counter + 0.66))
		_make_card(Vector3(0.03, 1.38, dm.d - Night.CARD))
	if n.faults:
		_make_box(Works.FOOT + Vector3(0, 0, Faults.box_z(dm)))
		var at: PackedFloat64Array = n.faults.drain
		if at:
			_make_drain(Vector3(at[0], 0.0, at[1]))


# ------------------------------------------------------------------ making them

## A globe of milk glass on a brass arm from the wall behind the counter, high enough to be seen from everywhere in the
## shop. What it throws on the wall says from afar whether it is lit. In the floor they show as well.
func _make_lamp(at: Vector3, i: int) -> Dictionary:
	var n := Node3D.new()
	n.position = at
	_hang.add_child(n)
	var k := Kit.new()
	k.round_([[0.0, 0.05], [0.014, 0.05], [0.022, 0.03]], "#b98436", Vector3(-at.x + 0.005, 0.1, 0), Vector3(0, 0, -PI / 2.0), 12)
	k.box(Vector3(at.x - 0.01, 0.018, 0.018), "#b98436", Vector3(-at.x / 2.0, 0.12, 0))
	k.round_([[0.0, 0.062], [0.018, 0.064], [0.034, 0.046], [0.052, 0.022], [0.064, 0.014]], "#c8954a", Vector3(0, 0.072, 0), Vector3.ZERO, 12)
	var cap := k.done()
	cap.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(cap)
	var g := Kit.new()
	g.round_([[-0.108, 0.02], [-0.097, 0.051], [-0.07, 0.084], [-0.028, 0.106], [0.013, 0.107], [0.052, 0.09], [0.076, 0.062]], "#ffffff", Vector3.ZERO, Vector3.ZERO, 14)
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://view/room/lamp.gdshader")
	var globe := g.done(false)
	globe.material_override = mat
	n.add_child(globe)
	var halo := MeshInstance3D.new()
	halo.mesh = QuadMesh.new()
	(halo.mesh as QuadMesh).size = Vector2(1.1, 1.1)
	halo.material_override = _halo()
	halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	halo.layers = Stage.ABOVE
	n.add_child(halo)
	var l := OmniLight3D.new()
	l.light_color = Color("#ffbe66")
	l.omni_range = 2.0
	l.omni_attenuation = 1.2
	l.position = Vector3(0.14, -0.08, 0)
	l.light_cull_mask = Stage.BOTH | Stage.ABOVE
	n.add_child(l)
	return {"node": n, "mat": mat, "halo": halo, "light": l, "want": 1.0, "now": 1.0, "swing": 0.0, "buzz": 0.0, "phase": i * 1.7}


## A stub of candle in a saucer, from upstairs. The one that has been left longest is the shortest.
func _make_candle(at: Vector3, i: int) -> Dictionary:
	var n := Node3D.new()
	n.position = at
	n.rotation.y = i * 1.9
	add_child(n)
	var tall := 0.15 - 0.028 * i
	var k := Kit.new()
	k.round_([[0.0, 0.03], [0.006, 0.05], [0.014, 0.062], [0.017, 0.06]], "#dfe6dc", Vector3.ZERO, Vector3.ZERO, 14)
	k.round_([[0.009, 0.034], [0.016, 0.031], [0.03, 0.025], [tall - 0.02, 0.023], [tall - 0.004, 0.025], [tall, 0.02]], "#f1e6c6", Vector3.ZERO, Vector3.ZERO, 10)
	k.round_([[0.02, 0.006], [tall - 0.03, 0.0075], [tall - 0.006, 0.005]], "#e6d8b0", Vector3(0.022, 0, 0.006), Vector3.ZERO, 6)
	k.box(Vector3(0.004, 0.016, 0.004), "#33291f", Vector3(0, tall, 0))
	n.add_child(k.done())
	_grow(n)
	var flame := MeshInstance3D.new()
	flame.mesh = QuadMesh.new()
	(flame.mesh as QuadMesh).size = Vector2(0.26, 0.26)
	flame.material_override = _halo()
	(flame.material_override as StandardMaterial3D).albedo_color = Color(1.0, 0.66, 0.26, 0.75)
	flame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	flame.layers = Stage.ABOVE
	flame.position.y = tall + 0.03
	n.add_child(flame)
	var f := Kit.new()
	f.round_([[0.0, 0.004], [0.01, 0.0105], [0.022, 0.008], [0.042, 0.001]], "#fff0b8", Vector3(0, tall + 0.008, 0), Vector3.ZERO, 8)
	var tongue := f.done(false)
	tongue.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(tongue)
	var l := OmniLight3D.new()
	l.light_color = Color("#ffab4a")
	l.omni_range = 1.1
	l.omni_attenuation = 1.5
	l.position = Vector3(0, tall + 0.09, 0)
	l.light_cull_mask = Stage.BOTH | Stage.ABOVE
	n.add_child(l)
	return {"flame": flame, "tongue": tongue, "light": l, "at": at + Vector3(0, tall + 0.03, 0), "left": 1.0, "phase": i * 2.3}


func _burn(dt: float) -> void:
	for i in _candles.size():
		var c := _candles[i]
		if i >= _night.danger.candles:
			if c.left == 1.0:
				_world.fx.puff(c.at, "#b9b4a4", 0.035)
			c.left = maxf(0.0, c.left - dt * 7.0)
		var w: float = c.left * (1.0 if _world.calm else 0.88 + 0.12 * sin(_t * 9.0 + c.phase) * sin(_t * 5.3 + c.phase * 2.0))
		c.flame.visible = w > 0.02
		c.tongue.visible = w > 0.02
		c.light.visible = w > 0.02
		c.flame.scale = Vector3.ONE * (0.5 + 0.5 * w)
		c.tongue.scale = Vector3(1, maxf(0.05, w), 1)
		c.light.light_energy = 0.3 * w


## The glow round a bulb: soft, added to what is behind it, always facing us.
static var _soft: GradientTexture2D


static func _halo() -> StandardMaterial3D:
	if not _soft:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.25, 0.6, 1.0])
		g.colors = PackedColorArray([Color(1, 1, 1, 0.85), Color(1, 1, 1, 0.32), Color(1, 1, 1, 0.07), Color(1, 1, 1, 0)])
		_soft = GradientTexture2D.new()
		_soft.gradient = g
		_soft.width = 64
		_soft.height = 64
		_soft.fill = GradientTexture2D.FILL_RADIAL
		_soft.fill_from = Vector2(0.5, 0.5)
		_soft.fill_to = Vector2(1.0, 0.5)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.albedo_texture = _soft
	m.albedo_color = Color(1.0, 0.72, 0.34, 0.5)
	m.no_depth_test = false
	return m


func _make_phone(at: Vector3) -> void:
	_phone = Node3D.new()
	_phone.position = at
	_phone.rotation.y = -0.35
	# A heavy old one. At its real size nobody finds it from across the shop.
	_phone.scale = Vector3.ONE * 1.35
	var k := Kit.new()
	k.round_([[0.0, 0.1], [0.012, 0.104], [0.05, 0.078], [0.078, 0.056]], "#b3261a", Vector3.ZERO, Vector3.ZERO, 12)
	k.round_([[0.0, 0.05], [0.008, 0.05]], "#efe6d0", Vector3(0.0, 0.05, 0.05), Vector3(0.85, 0, 0), 14)
	k.round_([[0.0, 0.02], [0.006, 0.02]], "#b3261a", Vector3(0.0, 0.0555, 0.0555), Vector3(0.85, 0, 0), 10)
	for i in 8:
		var a := TAU * i / 9.0 + 0.6
		k.round_([[0.0, 0.0075], [0.002, 0.0075]], "#2a1512", Vector3(cos(a) * 0.036, 0.0565 - sin(a) * 0.036 * 0.75, 0.0565 + sin(a) * 0.036 * 0.66), Vector3(0.85, 0, 0), 6)
	for s: float in [-1.0, 1.0]:
		k.box(Vector3(0.018, 0.028, 0.05), "#7f1a12", Vector3(s * 0.05, 0.07, -0.01))
	_phone.add_child(k.done())
	_handset = Node3D.new()
	_handset.position = Vector3(0, 0.1, -0.01)
	var h := Kit.new()
	h.box(Vector3(0.17, 0.02, 0.026), "#c8321f", Vector3(0, 0.014, 0))
	for s: float in [-1.0, 1.0]:
		h.round_([[-0.014, 0.027], [0.006, 0.029], [0.022, 0.018]], "#c8321f", Vector3(s * 0.085, 0.004, 0), Vector3.ZERO, 10)
	_handset.add_child(h.done())
	_phone.add_child(_handset)
	add_child(_phone)
	_glow = MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(1.9, 1.9)
	_glow.mesh = q
	_glow.material_override = _halo()
	_glow.position = at + Vector3(0, 0.22, 0)
	_glow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_glow.visible = false
	add_child(_glow)


func _make_card(at: Vector3) -> void:
	_card = Node3D.new()
	_card.position = at
	_card.rotation.y = PI / 2.0
	var rules := _night.house.tonight.size()
	var k := Kit.new()
	k.box(Vector3(0.3, 0.36, 0.012), "#6e5236", Vector3(0, 0.0, 0.006))
	k.box(Vector3(0.25, 0.3, 0.004), "#f3b0c3", Vector3(0.004, 0.025, 0.014), Vector3(0, 0, 0.02))
	k.box(Vector3(0.15, 0.014, 0.003), "#4b1730", Vector3(-0.015, 0.275, 0.017), Vector3(0, 0, 0.02))
	for r in rules:
		var y := 0.215 - r * 0.07
		k.box(Vector3(0.018, 0.018, 0.003), "#4b1730", Vector3(-0.09, y, 0.017))
		k.box(Vector3(0.15, 0.008, 0.003), "#7a3a56", Vector3(0.014, y + 0.01, 0.017))
		k.box(Vector3(0.11, 0.008, 0.003), "#7a3a56", Vector3(-0.006, y - 0.01, 0.017))
	k.round_([[0.0, 0.012], [0.01, 0.014]], "#c8321f", Vector3(0, 0.325, 0.016), Vector3(PI / 2.0, 0, 0), 8)
	_card.add_child(k.done())
	add_child(_card)


func _make_box(at: Vector3) -> void:
	_box = Node3D.new()
	_box.position = at
	_box.rotation.y = PI / 2.0
	var k := Kit.new()
	k.box(Vector3(0.34, 0.42, 0.07), "#6f7d77", Vector3(0, 0, 0.035))
	k.box(Vector3(0.28, 0.36, 0.01), "#1a2422", Vector3(0, 0.03, 0.071))
	k.round_([[0.0, 0.018], [0.74, 0.018]], "#48544f", Vector3(0.0, 0.42, 0.03), Vector3.ZERO, 6)
	_box.add_child(k.done())
	# The bench in prep/fuse_bench.gd puts its own in their place, and hides these as long as it is there.
	var works := Works.fuses(Mend.of("fuse", _night.save.seed + _night.save.night) as FuseMend)
	works.add_to_group("fuse_works")
	_box.add_child(works)
	_door = Node3D.new()
	_door.position = Vector3(-0.17, 0, 0.11)
	var d := Kit.new()
	d.box(Vector3(0.34, 0.42, 0.012), "#8a9a93", Vector3(0.17, 0, 0.006))
	d.box(Vector3(0.11, 0.1, 0.004), "#ffd34d", Vector3(0.17, 0.2, 0.013), Vector3(0, 0, PI / 4.0))
	d.box(Vector3(0.022, 0.05, 0.005), "#1a1f1e", Vector3(0.178, 0.225, 0.0145), Vector3(0, 0, -0.35))
	d.box(Vector3(0.022, 0.05, 0.005), "#1a1f1e", Vector3(0.162, 0.187, 0.0145), Vector3(0, 0, -0.35))
	d.box(Vector3(0.018, 0.05, 0.02), "#2b3431", Vector3(0.31, 0.18, 0.016))
	_door.add_child(d.done())
	_box.add_child(_door)
	add_child(_box)


func _make_drain(at: Vector3) -> void:
	_drain = Node3D.new()
	_drain.position = at + Vector3(0, 0.002, 0)
	var k := Kit.new()
	k.box(Vector3(0.34, 0.008, 0.34), "#6d7b75", Vector3.ZERO)
	k.box(Vector3(0.25, 0.003, 0.25), "#0b100f", Vector3(0, 0.007, 0))
	for i in 6:
		k.box(Vector3(0.25, 0.006, 0.014), "#82918a", Vector3(0, 0.008, -0.105 + i * 0.042))
	_drain.add_child(k.done())
	_drain.add_to_group("drain_works")
	add_child(_drain)


## Somebody tall outside, close to the pane. One sees a coat, no face, and one hand on the glass.
func _make_tapper() -> void:
	_tapper = Node3D.new()
	_tapper.position = Vector3(minf(GLASS_AT.x, _night.dm.w - 1.4), 0, GLASS_AT.z)
	var k := Kit.new()
	k.round_([[0.0, 0.3], [0.9, 0.24], [1.5, 0.27], [1.72, 0.1], [1.8, 0.07], [1.86, 0.11], [2.02, 0.12], [2.12, 0.05]], "#0c1113", Vector3.ZERO, Vector3.ZERO, 12)
	k.round_([[0.0, 0.2], [0.02, 0.21], [0.035, 0.12], [0.16, 0.11], [0.17, 0.04]], "#07090a", Vector3(0, 2.03, 0), Vector3.ZERO, 12)
	var body := k.done()
	body.scale = Vector3(1, 1, 0.55)
	_tapper.add_child(body)
	_hand = Node3D.new()
	_hand.position = Vector3(-0.24, 1.5, 0.27)
	var h := Kit.new()
	h.box(Vector3(0.075, 0.085, 0.014), "#cfd6c8", Vector3(0, -0.04, 0))
	for i in 4:
		var long: float = [0.13, 0.15, 0.145, 0.11][i]
		h.box(Vector3(0.0135, long, 0.012), "#dfe5d8", Vector3(-0.03 + i * 0.02, 0.04, 0.002), Vector3(0, 0, 0.14 - i * 0.09))
	h.box(Vector3(0.014, 0.085, 0.012), "#cfd6c8", Vector3(0.05, -0.01, 0), Vector3(0, 0, -0.8))
	h.box(Vector3(0.05, 0.3, 0.03), "#0c1113", Vector3(0.02, -0.33, -0.05), Vector3(-0.3, 0, 0.1))
	_hand.add_child(h.done())
	_hand.scale = Vector3.ONE * 1.35
	_tapper.add_child(_hand)
	# Two small lights under the brim, and breath on the pane.
	var eyes := Kit.new()
	for s: float in [-1.0, 1.0]:
		eyes.box(Vector3(0.018, 0.012, 0.01), "#e9f2d8", Vector3(s * 0.035, 1.965, 0.075))
	_tapper.add_child(eyes.done(false))
	_tapper.visible = false
	add_child(_tapper)
	Stage.show_only(_tapper, Stage.ABOVE)


# ------------------------------------------------------------------ on the counter

func _money(pieces: Array) -> Node3D:
	var n := Node3D.new()
	var k := Kit.new()
	var coins := 0
	var notes := 0
	for p: float in pieces:
		if p >= 5.0:
			var c: String = {5.0: "#7fa08a", 10.0: "#c4735a", 20.0: "#6b86b5"}.get(p, "#7fa08a")
			var at := Vector3(-0.02 + notes * 0.018, 0.002 + notes * 0.003, -0.05 + notes * 0.02)
			k.box(Vector3(0.155, 0.0025, 0.085), c, at, Vector3(0, 0.25 - notes * 0.3, 0))
			k.box(Vector3(0.13, 0.0008, 0.06), Color(c).lightened(0.35), at + Vector3(0, 0.0025, 0), Vector3(0, 0.25 - notes * 0.3, 0))
			k.round_([[0.0, 0.019], [0.0007, 0.019]], c, at + Vector3(0, 0.0034, 0), Vector3.ZERO, 10)
			notes += 1
		else:
			var r: float = {2.0: 0.024, 1.0: 0.021, 0.5: 0.017}[p]
			var at := Vector3(0.07 - (coins % 3) * 0.05, 0.001 + (coins / 3) * 0.005, 0.055 + (coins % 2) * 0.022)
			k.round_([[0.0, r], [0.0055, r]], "#e9c04a" if p != 1.0 else "#d5dad6", at, Vector3.ZERO, 12)
			k.round_([[0.0055, r * 0.66], [0.0066, r * 0.66]], "#d5dad6" if p == 2.0 else "#f4d672" if p != 1.0 else "#eef1ee", at, Vector3.ZERO, 12)
			coins += 1
	n.add_child(k.done())
	return n


func _on_the_counter() -> void:
	var o := _night.orders
	if not o or not o.stands:
		if _basket:
			_basket.queue_free()
			_basket = null
			_inside = ""
		return
	var key := ",".join(o.inside) + "."
	if _basket and key == _inside:
		return
	if not _basket:
		_basket = HandBasket.new()
		_basket.position = Vector3(Orders.PLACE.x, TOP, Orders.PLACE.y)
		_basket.rotation.y = PI / 2.0
		add_child(_basket)
		_grow(_basket)
	_inside = key
	for n in _basket.get_children():
		if n.has_meta("thing"):
			n.queue_free()
	for i in o.inside.size():
		var n := GuestView.thing(o.inside[i])
		n.set_meta("thing", true)
		_basket.stow(n, i)


func _counter() -> void:
	var still := {}
	for g in _night.guests:
		var what := ""
		if g.laid:
			what = g.laid
		elif g.state == "paying" and g.bill:
			what = "money %s" % [g.bill.pieces]
		if not what:
			continue
		still[g.id] = true
		if _what.get(g.id, "") == what:
			continue
		if _down.has(g.id):
			_down[g.id].queue_free()
		var n: Node3D
		if g.laid:
			n = Models.get_one("products", g.laid)
			_grow(n)
		else:
			n = _money(g.bill.pieces)
			_grow(n)
		n.position = _world.serve_place(g) + Vector3(0.0, 0.0, 0.0)
		add_child(n)
		_down[g.id] = n
		_what[g.id] = what
	for id: int in _down.keys():
		if not still.has(id):
			_down[id].queue_free()
			_down.erase(id)
			_what.erase(id)


func _grow(n: Node3D) -> void:
	var to := n.scale
	n.scale = to * 0.3
	n.create_tween().tween_property(n, "scale", to, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


# ------------------------------------------------------------------ what happens

func oven() -> Node3D:
	return _oven


func lamp_at(i: int) -> Vector3:
	return _lamps[i].light.global_position if i < _lamps.size() else Vector3(1.5, 2.1, 3.0)


func hear(e: Dictionary) -> void:
	match e.e:
		"lamp", "lamp-shown":
			for i in _lamps.size():
				var l := _lamps[i]
				var was: float = l.want
				l.want = clampf(e.lamps - i, 0.0, 1.0)
				if l.want == was:
					continue
				l.swing = 1.0
				l.buzz = 0.0 if _world.calm else 0.9
				if l.want <= 0.0:
					_world.fx.burst(lamp_at(i), SHARDS)
		"lodger":
			if e.what in ["blink", "under"]:
				for l in _lamps:
					l.swing = maxf(l.swing, 0.5)
		"phone":
			_seen = 1.35
		"phone-answer":
			_seen = 0.0
			_lift = 1.0
		"phone-stop":
			_seen = 0.0
		"fault":
			_spark = 0.2
			if not e.on and e.kind == "fuse" and _box:
				_world.fx.burst(_box.position + Vector3(0.14, 0.2, 0), SPARKS)
		"glass":
			if e.on and not _tapper:
				_make_tapper()
		"spoilt":
			_world.fx.burst(Vector3(e.ref.x, 0.7, e.ref.z), GLUG)


func tick(dt: float, power: float) -> void:
	if not _night:
		return
	_t += dt
	for l in _lamps:
		var want: float = l.want
		l.buzz = maxf(0.0, l.buzz - dt)
		var k: float = want * (0.42 if want < 0.9 else 1.0)
		if l.buzz > 0.0:
			k = maxf(k, 0.9) if sin(_t * 47.0 + l.phase) + sin(_t * 31.0) > 0.0 else k * 0.25
		elif want > 0.0 and want < 0.9 and not _world.calm and sin(_t * 1.3 + l.phase * 3.0) > 0.93:
			k *= 0.45 if sin(_t * 61.0) > 0.0 else 1.0
		l.now = lerpf(l.now, k * power, 1.0 - exp(-26.0 * dt))
		l.mat.set_shader_parameter("lit", l.now)
		(l.halo.material_override as StandardMaterial3D).albedo_color.a = 0.5 * l.now
		l.halo.visible = l.now > 0.02
		l.light.light_energy = 1.1 * l.now
		l.light.visible = l.now > 0.02
		l.swing = maxf(0.0, l.swing - dt * 0.35)
		l.node.rotation = Vector3(sin(_t * 3.1 + l.phase), 0, cos(_t * 2.7 + l.phase)) * 0.2 * l.swing * l.swing
	if _mop and not _night.mop_at:
		_mop.queue_free()
		_mop = null
	_burn(dt)
	_counter()
	_on_the_counter()
	if _phone:
		_seen = maxf(0.0, _seen - dt)
		_lift = maxf(0.0, _lift - dt * 0.5)
		var ring := _seen > 0.25 and _night.house.ringing > 0
		var up := smoothstep(0.0, 0.25, _lift)
		_handset.position = Vector3(0, 0.1 + up * 0.2 + (0.03 * absf(sin(_t * 37.0)) if ring else 0.0), -0.01)
		_handset.rotation.z = (sin(_t * 55.0) * 0.2 if ring else 0.0) + up * 0.7
		# It hops about on the spot.
		_phone.position.y = TOP + (0.022 * absf(sin(_t * 29.0)) if ring else 0.0)
		_phone.rotation = Vector3(0, -0.35 + (sin(_t * 41.0) * 0.1 if ring else 0.0), sin(_t * 58.0) * 0.07 if ring else 0.0)
		_glow.visible = _night.house.ringing > 0
		var bright := 0.0 if not ring else 0.75 if _world.calm else 0.7 + 0.2 * sin(_t * 13.0)
		(_glow.material_override as StandardMaterial3D).albedo_color = Color(1.0, 0.36, 0.2, lerpf(0.16, 1.0, bright))
	_faults(dt)
	_at_the_window(dt)


func _faults(dt: float) -> void:
	if not _night.faults:
		return
	var f := _night.faults.now
	var kind: String = f.get("kind", "")
	if _door:
		_door.rotation.y = lerpf(_door.rotation.y, -2.0 if kind == "fuse" else 0.0, 1.0 - exp(-9.0 * dt))
	if not kind:
		return
	_spark -= dt
	if _spark > 0.0:
		return
	match kind:
		"fuse":
			_spark = randf_range(0.35, 1.1)
			_world.fx.burst(_box.position + Vector3(0.14, randf_range(0.12, 0.3), randf_range(-0.1, 0.1)), SPARKS)
		"drain":
			_spark = randf_range(0.5, 0.9)
			_world.fx.burst(Vector3(f.x, 0.04, f.z), GLUG)
		"fridge":
			_spark = randf_range(0.2, 0.4)
			_world.fx.puff(Vector3(f.ref.x + randf_range(-0.3, 0.3), randf_range(0.5, 1.5), f.ref.z + randf_range(-0.2, 0.2)), "#cfe6e2", 0.07)


func _at_the_window(dt: float) -> void:
	if not _tapper:
		return
	var here := _night.house and _night.house.tapping > 0.0
	var z := lerpf(_tapper.position.z, GLASS_AT.z if here else GLASS_AT.z - 2.6, 1.0 - exp(-(3.0 if here else 1.2) * dt))
	_tapper.position.z = z
	_tapper.visible = here or z > GLASS_AT.z - 2.2
	# Two taps and a rest, like somebody with all night.
	var beat := fmod(_t, 1.7)
	var tap := maxf(0.0, sin(clampf(beat / 0.24, 0.0, 1.0) * PI)) + maxf(0.0, sin(clampf((beat - 0.3) / 0.24, 0.0, 1.0) * PI))
	_hand.position.z = 0.29 - 0.07 * tap
	_hand.rotation.x = -0.35 * tap
