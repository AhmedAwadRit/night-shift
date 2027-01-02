extends Node3D
# What stands in the shop and what is on it: the player's fittings, the counter, the shelves behind
# the till, and every product in its place. Goods hang on the fitting they stand in, so whatever the
# fitting does they do too.

const Models := preload("res://view/room/models.gd")
const Doings := preload("res://view/room/doings.gd")
const Calculator := preload("res://view/room/calculator.gd")
## On the counter, a hand's breadth from the till.
const CALCULATOR := Vector3(1.3, 1.02, 1.86)
const HOP := 3.4
## Goods give a little light of their own: so much of their colour, and they take in more of what
## the room throws back. What is for sale has to be told apart from the door. Not in a power cut.
const SHOWN := 1.0
## And they stand this much nearer to the front of a rack than its middle.
const NEARER := 0.045
## Fittings with one shelf over another. What is left stands where it can be seen from the door:
## in front before behind, up before down. In the others things lie on top of each other.
const SHELVED := ["rack", "fridge"]
const FIGURES := {"0": 0x7B6F, "1": 0x2C97, "2": 0x73E7, "3": 0x73CF, "4": 0x5BC9, "5": 0x79CF, "6": 0x79EF, "7": 0x7252, "8": 0x7BEF, "9": 0x7BCF, "-": 0x01C0, ".": 0x0001}


## A fitting, the counter, or one shelf behind the till.
class One:
	var uid := 0
	var kind := ""
	var node: Node3D
	var model: Node3D
	## Where it stands, as the save has it: x, z, quarter turns.
	var at := Vector3i(-99, 0, 0)
	## For each product place, where its goods stand, seen from `node`.
	var places: Array = []
	var shelves: Array[Shelf] = []
	var doing: Callable
	var hop := 0.0
	var busy := 0.0
	var ready := 0
	var used := 0.0
	## The counter's flap: 1 is up.
	var lifted := 0.0


## One product place.
class Shelf:
	var ref: SlotRef
	var one: One
	var id := ""
	var goods := MultiMesh.new()
	var node := MultiMeshInstance3D.new()
	## Every third one is the product's second model, if it has one.
	var other: MultiMesh
	var other_node: MultiMeshInstance3D
	## Where they stand, the last to go first.
	var spots: Array[Transform3D] = []
	var rot := 0
	## What a sold-out place looks like, if the model has it.
	var gone: Node3D


var fx: WorldFx
var stage: Stage
var counter: One
var _all: Dictionary[int, One] = {}
var _shelves: Dictionary[Vector2i, Shelf] = {}
var _back: Array[One] = []
var _counter_key := ""
var _calculator: Node3D
var _screen: Array[ShaderMaterial] = []
var _shown := ""
var _solids: Array = []
## A place with nothing to sell still has a mesh, or the engine complains.
var _nothing := ArrayMesh.new()
var _lit := -1.0
## Machines that only work when somebody stands at them: no card that says they are empty.
var by_hand := false


func _init(stage_: Stage, fx_: WorldFx) -> void:
	name = "Fittings"
	stage = stage_
	fx = fx_


# ------------------------------------------------------------------ putting them in place

## Show what this save has, and hop whatever is new. True if anything stands elsewhere than before.
func set_out(save: Save, hop_new: bool) -> bool:
	var moved := _counter(save)
	moved = _back_bar(save) or moved
	var live := {}
	for p in save.fixtures:
		live[p.uid] = true
	for uid: int in _all.keys():
		if not live.has(uid):
			_drop(_all[uid])
			_all.erase(uid)
			moved = true
	for p in save.fixtures:
		var o: One = _all.get(p.uid)
		if o and o.kind != p.kind:
			_drop(o)
			o = null
		if not o:
			o = _make(p.uid, p.kind, "fixtures", p.kind)
			_all[p.uid] = o
			if hop_new:
				o.hop = 1.0
			if Stage.Lamps.KINDS.has(p.kind):
				stage.lamp(p.kind, o.node)
			else:
				stage.wire(o.node)
			moved = true
		var at := Vector3i(p.x, p.z, p.rot)
		if o.at != at or not o.node.position.is_equal_approx(spot(p.kind, p.x, p.z, p.rot)) and o.hop <= 0.0:
			o.at = at
			put(o.node, p.kind, p.x, p.z, p.rot)
			moved = true
	if moved:
		_tell_jokes(save)
		_solids = _boxes(save)
	return moved


## For Stage.furnish().
func solids() -> Array:
	return _solids


static func spot(kind: String, x: float, z: float, rot: int) -> Vector3:
	var f := Shop.footprint(kind, rot)
	return Vector3(x + f.w / 2.0, 0, z + f.d / 2.0)


static func put(node: Node3D, kind: String, x: float, z: float, rot: int) -> void:
	node.position = spot(kind, x, z, rot)
	node.rotation = Vector3(0, rot * PI / 2.0, 0)
	node.scale = Vector3.ONE


func one(uid: int) -> One:
	return _all.get(uid)


func hop(uid: int) -> void:
	if _all.has(uid):
		_all[uid].hop = 1.0


## A machine or a drawer has just been used.
func use(uid: int, index := 0) -> void:
	if uid >= 0 and _all.has(uid):
		_all[uid].used = 1.0
	elif uid < 0 and index < _back.size():
		_back[index].used = 1.0


func _make(uid: int, kind: String, group: String, id: String) -> One:
	var o := One.new()
	o.uid = uid
	o.kind = kind
	o.node = Node3D.new()
	o.node.name = "%s_%d" % [id.to_pascal_case(), uid]
	o.model = Models.get_one(group, id)
	if not Models.real(group, id):
		o.model.set_meta("stand_in", true)
	o.node.add_child(o.model)
	add_child(o.node)
	_find_places(o)
	o.doing = Doings.of(kind, o.model, fx)
	return o


func _drop(o: One) -> void:
	for s in o.shelves:
		_shelves.erase(Vector2i(s.ref.uid, s.ref.index))
	o.node.queue_free()


## slot_<place>_<item>, in the rules' order: the last is the one in front, and the first to go.
func _find_places(o: One) -> void:
	var found := {}
	for s: Node3D in o.model.find_children("slot_*", "Node3D", true, false):
		var n := String(s.name).split("_")
		if n.size() > 2:
			found.get_or_add(int(n[1]), []).append([int(n[2]), Models.within(s, o.node)])
	for i in found.size():
		var list: Array = found.get(i, [])
		list.sort_custom(func(a, b): return a[0] < b[0])
		o.places.append(list.map(func(s): return s[1]))
	var def: Data.FixtureDef = Data.FIXTURES.get(o.kind)
	if def and o.places.size() < def.slots:
		# A model without places: goods stand on top of it, two by two.
		for i in range(o.places.size(), def.slots):
			var x := (i + 0.5) / def.slots * def.w - def.w / 2.0
			o.places.append(range(8).map(func(k): return Transform3D(Basis(), Vector3(x + (k % 2 - 0.5) * 0.36, def.height * (0.55 + 0.45 * (k / 4)), (k / 2 % 2 - 0.5) * 0.3))))


## Jokes are told once: the first of a kind has them, and `some_` only every other one.
func _tell_jokes(save: Save) -> void:
	var seen := {}
	for p in save.fixtures:
		var n: int = seen.get(p.kind, 0)
		seen[p.kind] = n + 1
		for j: Node3D in _all[p.uid].model.find_children("once_*", "Node3D", true, false):
			j.visible = n == 0
		for j: Node3D in _all[p.uid].model.find_children("some_*", "Node3D", true, false):
			j.visible = n % 2 == 0


func _boxes(save: Save) -> Array:
	var out := [stage.box("counter", counter.node, save.style.counter)]
	for uid in _all:
		var o := _all[uid]
		var was := o.node.transform
		put(o.node, o.kind, o.at.x, o.at.y, o.at.z)
		out.append(stage.box(o.kind, o.node))
		o.node.transform = was
	for o in _back:
		out.append({node = o.node, from = Vector3(0.0, 1.3, o.node.position.z - 0.5), to = Vector3(0.31, 2.2, o.node.position.z + 0.5), paint = Color("#8f5b2c").srgb_to_linear(), glow = Color.BLACK, open = 0.4})
	return out


# ------------------------------------------------------------------ the counter and the wall behind it

func _counter(save: Save) -> bool:
	var dm := Shop.dims(save)
	var flap := bool(save.up.get("flap", 0))
	var id := "counter%s%s" % ["_7" if dm.counter > 5 else "", "_flap" if flap else ""]
	_sums(save)
	var key := "%s %d %s" % [id, dm.counter, save.style.counter]
	if key == _counter_key:
		return false
	var anew := key.get_slice(" ", 0) != _counter_key.get_slice(" ", 0)
	_counter_key = key
	if anew:
		if counter:
			counter.node.queue_free()
		counter = _make(-100, "counter", "fixtures", id)
		counter.node.position = Vector3(1.5, 0, 1.0 + dm.counter / 2.0)
		stage.lamp("counter", counter.node)
		var till := Node3D.new()
		till.name = "TillLight"
		till.position = Vector3(1.45, 1.05, 1.42) - counter.node.position
		counter.node.add_child(till)
		stage.lamp("till", till)
		_own_panels(counter.model)
		_screen.clear()
		var show := Models.part(counter.model, "screen") as MeshInstance3D
		if show:
			for i in show.mesh.get_surface_count():
				var m: ShaderMaterial = (show.get_active_material(i) as ShaderMaterial).duplicate()
				show.set_surface_override_material(i, m)
				_screen.append(m)
		_shown = ""
	for m: ShaderMaterial in counter.model.get_meta("panels", []):
		m.set_shader_parameter("albedo", Color(save.style.counter))
	return anew


## The calculator lies beside the till, on the side of whoever does the counting.
func _sums(save: Save) -> void:
	var mine: bool = save.up.get("calculator", 0) > 0
	if mine == (_calculator != null):
		return
	if mine:
		_calculator = Calculator.make()
		_calculator.position = CALCULATOR
		_calculator.rotation.y = -PI / 2.0 + 0.16
		add_child(_calculator)
	else:
		_calculator.queue_free()
		_calculator = null


## Whatever is painted in greys for the player to colour gets a material of its own.
static func _own_panels(model: Node3D) -> void:
	var mine := {}
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat := m.get_active_material(i) as ShaderMaterial
			if mat and mat.resource_name.begins_with("tint_panel"):
				if not mine.has(mat):
					mine[mat] = mat.duplicate()
				m.set_surface_override_material(i, mine[mat])
	model.set_meta("panels", mine.values())


func _back_bar(save: Save) -> bool:
	if _back.size() == save.backbar.size():
		return false
	while _back.size() > save.backbar.size():
		_drop(_back.pop_back())
	for i in range(_back.size(), save.backbar.size()):
		var o := _make(-1, "backbar", "fixtures", "backbar")
		o.node.position = Vector3(0, 0, Shop.backbar_z(i))
		for k in 3:
			var u := Models.part(o.model, "unit_%d" % k)
			if u:
				u.visible = k == i
		o.doing = Doings.of("backbar", o.model, fx)
		stage.lamp("counter", o.node).light_color = Color("#ffc98a")
		_back.append(o)
	return true


## Euros on the customers' side of the till, three dots by five to a figure.
func till(money: float) -> void:
	var words := "%.2f" % money if absf(money) < 1000.0 else "%d" % roundi(money)
	if words == _shown or _screen.is_empty():
		return
	_shown = words
	var im := Image.create_empty(26, 8, false, Image.FORMAT_RGB8)
	im.fill(Color("#05201c"))
	var x := 25
	for i in range(words.length() - 1, -1, -1):
		var wide := 1 if words[i] == "." else 3
		x -= wide
		for b in 15:
			var c := b % 3 - 3 + wide
			if c >= 0 and x + c >= 0 and FIGURES[words[i]] >> (14 - b) & 1:
				im.set_pixel(x + c, 2 + b / 3, Color("#8dfcc0"))
		x -= 1
	var t := ImageTexture.create_from_image(im)
	for m in _screen:
		m.set_shader_parameter("albedo_texture", t)
		m.set_shader_parameter("emission_texture", t)


# ------------------------------------------------------------------ goods

## Everything on its shelf, as the save has it now. `planned`: as it will be after the delivery.
func stock(save: Save, planned: bool) -> void:
	for ref in Shop.all_slots(save):
		var o: One = _all.get(ref.uid) if ref.uid >= 0 else _back[ref.index] if ref.index < _back.size() else null
		if not o:
			continue
		var place := ref.index if ref.uid >= 0 else 0
		if place >= o.places.size():
			continue
		var key := Vector2i(ref.uid, ref.index)
		var s: Shelf = _shelves.get(key)
		if not s:
			s = _shelf(o, place)
			_shelves[key] = s
		s.ref = ref
		if s.id != ref.state.product or s.spots.is_empty() or s.rot != o.at.z:
			s.id = ref.state.product
			s.rot = o.at.z
			_lay(s, o.places[place])
		_fill(s, save, planned)


func _shelf(o: One, place: int) -> Shelf:
	var s := Shelf.new()
	s.one = o
	s.gone = Models.part(o.model, "empty_%d" % place)
	s.node.name = "Goods_%d" % place
	_many(s.goods, s.node, o)
	o.shelves.append(s)
	return s


func _many(m: MultiMesh, n: MultiMeshInstance3D, o: One) -> void:
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.mesh = _nothing
	n.multimesh = m
	# The shelf they stand on throws the shadow. Theirs would be drawn again for every tube
	# whenever anybody moves, and nobody would see the difference.
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.set_instance_shader_parameter("lift", maxf(0.0, _lit))
	o.node.add_child(n)


## Stand this shelf's product in its places.
func _lay(s: Shelf, places: Array) -> void:
	var o := s.one
	var list := places.duplicate()
	if o.kind in SHELVED:
		# A rack has two sides, and the one that counts is the one towards us.
		var us := Vector3(0.4, 0.5, 0.9).rotated(Vector3.UP, -s.rot * PI / 2.0) if o.kind == "rack" else Vector3(0, 0.5, 0.9)
		us.x *= 0.1
		list.sort_custom(func(a: Transform3D, b: Transform3D) -> bool: return a.origin.dot(us) > b.origin.dot(us))
	s.spots.clear()
	for i in list.size():
		# Set down by hand: nothing stands quite square.
		var turn := (((i * 13 + s.ref.uid * 5) % 7) - 3) * 0.05 if s.ref.uid >= 0 else PI / 2.0 + (i * 7 % 5) * 0.06 - 0.12
		s.spots.append((list[i] as Transform3D) * Transform3D(Basis(Vector3.UP, turn), Vector3(0, 0, NEARER if o.kind == "rack" else 0.0)))
	var two := s.id != "" and Models.has("products", s.id + "_b")
	if two and not s.other:
		s.other = MultiMesh.new()
		s.other_node = MultiMeshInstance3D.new()
		s.other_node.name = "Others"
		_many(s.other, s.other_node, o)
	for k in 2 if s.other else 1:
		var m: MultiMesh = s.other if k else s.goods
		var mine := range(list.size()).filter(func(i: int) -> bool: return (i % 3 == 1) == (k == 1)) if two else range(list.size()) if k == 0 else []
		m.instance_count = 0
		m.mesh = Models.goods(s.id + "_b" if k else s.id) if s.id and mine else _nothing
		m.instance_count = mine.size()
		m.visible_instance_count = 0
		for i in mine.size():
			m.set_instance_transform(i, s.spots[mine[i]])


func _fill(s: Shelf, save: Save, planned: bool) -> void:
	var n := Shop.cap_of(save, s.ref.kind) if planned else s.ref.state.qty
	var there := mini(n, s.spots.size()) if s.id else 0
	var others := (there + 1) / 3 if s.other and s.other.instance_count else 0
	s.goods.visible_instance_count = there - others
	if s.other:
		s.other.visible_instance_count = others
	if s.gone:
		s.gone.visible = s.id != "" and n <= 0 and not (by_hand and Shop.is_machine(s.one.kind))


## As many of this product as the rules say, in all its places.
func count(product: String, save: Save, planned: bool) -> void:
	for key in _shelves:
		var s := _shelves[key]
		if s.ref.state.product == product:
			_fill(s, save, planned)


## Where the thing in front stands, or where the next one would.
func front_of(ref: SlotRef) -> Vector3:
	var s: Shelf = _shelves.get(Vector2i(ref.uid, ref.index))
	if not s or s.spots.is_empty():
		return Vector3(ref.x, 0.8, ref.z)
	return s.one.node.global_transform * s.spots[clampi(ref.state.qty, 0, s.spots.size() - 1)].origin


## Where somebody is served across the counter: the place on its top that belongs to this spot.
func serve_at(spot: int, z: float) -> Vector3:
	var s := Models.part(counter.model, "serve_%d" % spot)
	return s.global_position if s else Vector3(1.69, 1.02, z)


## How many things stand on the shelves as drawn. For the tests.
func shown() -> int:
	var n := 0
	for key in _shelves:
		n += _shelves[key].goods.visible_instance_count
		if _shelves[key].other:
			n += _shelves[key].other.visible_instance_count
	return n


# ------------------------------------------------------------------ every frame

func tick(t: float, dt: float, power: float) -> void:
	if _lit != SHOWN * power:
		_lit = SHOWN * power
		for key in _shelves:
			_shelves[key].node.set_instance_shader_parameter("lift", _lit)
			if _shelves[key].other_node:
				_shelves[key].other_node.set_instance_shader_parameter("lift", _lit)
	for uid in _all:
		var o := _all[uid]
		if o.hop > 0.0:
			_jump(o, dt)
		_go_on(o, t, dt, power)
	_go_on(counter, t, dt, power)
	for o in _back:
		_go_on(o, t, dt, power)


func _go_on(o: One, t: float, dt: float, power: float) -> void:
	o.used = maxf(0.0, o.used - dt * 1.25)
	if o.doing.is_valid():
		o.doing.call(o, t, dt, power)


## Set down with a bounce, goods and all.
func _jump(o: One, dt: float) -> void:
	o.hop = maxf(0.0, o.hop - dt * HOP)
	var k := o.hop
	o.node.position.y = absf(sin(k * PI * 1.5)) * 0.3 * k
	o.node.scale = Vector3(1.0 + sin(k * 9.0) * 0.06 * k, 1.0 - sin(k * 9.0) * 0.08 * k, 1.0 + sin(k * 9.0) * 0.06 * k)


func each() -> Array[One]:
	return _all.values()
