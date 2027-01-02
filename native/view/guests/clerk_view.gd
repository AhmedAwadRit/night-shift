class_name ClerkView
extends Node3D
## The clerk: whole above the floor, an empty apron below it, with what has been handed back.

const Keepsakes := preload("res://view/guests/keepsakes.gd")
const Models := preload("res://view/room/models.gd")
const Wardrobe := preload("res://view/guests/wardrobe.gd")

## When the hand has reached the shelf, and when it lets go of what it gives or puts down: the
## actions' own marks (docs/native/ANIMATION_LIBRARY.md), for when no mark comes.
const TOUCH := 0.2
const GIVES := 0.37
const PUTS := 0.2
## Across the counter: when it stands there, how long it stays, and how long before that the other
## hand has to be on its way (their `accept` touches at half a second).
const LANDS := 0.47
const REST := 0.16
const TAKEN := 0.34
## A crate off the floor and onto it: when the hands have it, and when they let go.
const HandBasket := preload("res://view/room/hand_basket.gd")
const LIFTS := 0.42
const SETS := 0.46

## Above the floor.
var body: Body
## In it: the apron and whatever has been handed back. The same figure, drawn in part, until they
## part company in the staying ending (split).
var truth: Body
## In the staying ending: the one in the floor waves by themselves, and smiles.
var waving := false : set = _set_waving

# The rest is for World.
var world: World
var was := Vector2()
var place := Vector3()

var _whole := false
var _have: Array[String] = []
## What the one in the floor has of it, once they have parted company.
var _theirs: Array[String] = []
var _loop := ""
## What is in the hands, in the rules' order, and the things themselves.
var _names: Array[String] = []
var _things: Array[Node3D] = []
## Taken but not yet reached: [thing, seconds left].
var _reaching: Array = []
var _mop: Node3D
## How far they stand back from a wall, for the mop to have room in front of it.
var _back := Vector3()
var _crate: Node3D
## The hand basket, while it hangs on the arm with something in it.
var _basket: HandBasket
var _boxes: Dictionary[GoodsBox, Vector3] = {}
## A box on its way to the floor: it, from where, to where, and how far.
var _lowered: Array = []
var _smile := 0.0
var _glance := 0.0
var _wave := 0.0
var _rules: Clerk
var _sold := 0
var _phase := ""


## World calls this once, with the view in its tree.
func dress(w: World, apron: String, found: Array) -> void:
	world = w
	name = "Clerk"
	body = Body.make("clerk")
	add_child(body)
	body.set_process(false)
	wear(body, _look(), apron)
	truth = body
	for sp: String in found:
		_wear(body, sp)
	_whole = "signal" in found
	_see()
	body.mark.connect(_marked)


## Everything somebody has chosen to have on, put on any body made from "clerk". look: save.look, {} for
## the clerk as they come. apron: its colour. As often as you like on the same body.
static func wear(b: Body, look: Dictionary, apron: String) -> void:
	Wardrobe.put_on(b, look, apron)


## The same for the clerk in the shop, without making them anew.
func change(look: Dictionary, apron: String) -> void:
	wear(body, look, apron)
	_see()


func _look() -> Dictionary:
	var l: Variant = world._save.get("look") if world and world._save else null
	return l if l is Dictionary else {}


## The floor admits to the apron, to what the clerk carries and to what has been handed back.
## Once their name is back it admits to all of them.
func _see() -> void:
	var alone := truth == body
	Stage.show_only(body, Stage.BOTH, true)
	for m: MeshInstance3D in body.model.find_children("*", "MeshInstance3D", true, false):
		if not alone or not _whole and not Wardrobe.in_floor(m):
			Stage.show_only(m, Stage.ABOVE, true)
	for k in Keepsakes.worn(body):
		Stage.show_only(k, Stage.BELOW if alone else Stage.ABOVE, true)
	if not alone:
		Stage.show_only(truth, Stage.BELOW, true)
	if not alone or _whole:
		truth.set_meta(Wardrobe.WHOLE, true)
		Wardrobe.make_room(truth, _have if alone else _theirs, Stage.BELOW)
	if not alone:
		Wardrobe.make_room(body, _have, Stage.ABOVE)
	world.stage.hero(body)


func _wear(b: Body, species: String) -> void:
	(_have if b == body else _theirs).append(species)
	Keepsakes.hang(b, species)


## A little flourish when something good happens.
func cheer() -> void:
	_smile = 1.3
	body.mood("happy")
	if not body.busy() and _things.is_empty() and not _mop and not _crate:
		body.act("happy")


## Something new to wear: down one side, down the other, and it will do.
func look_over() -> void:
	_smile = 3.0
	body.face("", "small_smile")
	if _free():
		body.act("look_over")


## It got too much for somebody close by. Not with full hands, and never in the way of the work.
func startled(at: Vector3) -> void:
	body.look(at + Vector3(0, 1.0, 0), 1.6)
	if _free():
		body.act("startle")


func _free() -> bool:
	return not body.busy() and _things.is_empty() and not _mop and not _crate


## Alone at the till again: the money into the drawer, and now and then the paper torn off.
func _cash(top: Vector3) -> void:
	if not _free() or body._going or place.distance_to(top) > 1.7:
		return
	_sold += 1
	if _sold % 3:
		body.act("coin", top)
	else:
		body.act("receipt")


## Something handed back, worn by the reflection from now on. The badge makes the reflection whole.
func add_keepsake(species: String) -> void:
	if species in _have:
		return
	_wear(body, species)
	_whole = _whole or species == "signal"
	_see()


## Between their hands.
func hands_at() -> Vector3:
	if _crate:
		return _crate.global_position + Vector3(0, 0.22, 0)
	if _things and is_instance_valid(_things[-1]):
		return _things[-1].global_position
	return place + Basis(Vector3.UP, body.rotation.y) * Vector3(0, 0.95, 0.36)


## How high they are.
func tall() -> float:
	return 1.62


## For the staying ending only: what the floor shows no longer copies what stands on it. In the
## apron given and everything handed back.
func split(apron: String, found: Array) -> void:
	if truth != body:
		return
	truth = Body.make("clerk")
	add_child(truth)
	truth.set_process(false)
	truth.position = place
	truth.turn_to(body.rotation.y, true)
	wear(truth, _look(), apron)
	for sp: String in found:
		_wear(truth, sp)
	_see()


func _set_waving(on: bool) -> void:
	waving = on
	if truth and truth != body:
		truth.mood("happy" if on else "neutral")
		_wave = 0.0


# ------------------------------------------------------------------ every frame

func tick(c: Clerk, dt: float, between: float) -> void:
	_rules = c
	place = Vector3(lerpf(was.x, c.x, between), 0.0, lerpf(was.y, c.z, between))
	_hands(c, dt)
	var l := "mop" if c.mopping else "idle"
	if l != _loop:
		_loop = l
		body.loop(l)
		_take_mop(c.mopping)
	_lower(dt)
	_fill_up(c)
	_on_the_arm()
	var loaded := c.crate > 0 or c.empty
	if loaded != (_crate != null):
		_take_crate(loaded)
	_lying()
	if world.night and world.night.phase != _phase:        # by day there is none
		_phase = world.night.phase
		_time_to_go()
	body.slip(c.slide > 0.0)
	_back = _back.lerp(_room_for_mop(c), 1.0 - exp(-9.0 * dt)) if c.mopping or not _back.is_zero_approx() else Vector3.ZERO
	body.position = place + _back
	body.turn_to(c.heading)
	body.move(c.speed)
	_eyes(c, dt)
	if _smile > 0.0:
		_smile -= dt
		if _smile <= 0.0:
			body.mood("neutral")
	body.advance(dt)
	if c.mopping and dt > 0.0:
		world.stage.mop(body.mop_head(), c.heading)
	if truth != body:
		truth.position = place + _back
		truth.turn_to(c.heading)
		truth.move(0.0)
		if waving:
			_wave -= dt
			if _wave <= 0.0:
				_wave = maxf(1.2, truth.act("wave"))
				truth.face("happy", "smile")
		truth.advance(dt)


## Up from the floor to whoever is being served, or at whatever the button would do.
func _eyes(c: Clerk, dt: float) -> void:
	_glance -= dt
	if _glance > 0.0:
		return
	_glance = 0.35
	var t: Variant = c.target
	if t == null or c.mopping:
		return
	match t.kind:
		"guest":
			var v := world.guest(t.guest)
			if v:
				body.look(v.place + Vector3(0, v.tall() * 0.88, 0), 0.7)
		"slot":
			body.look(world.slot_place(t.ref), 0.6)
		"tube":
			body.look(Vector3(world.night.tube_at[t.i][0], 2.9, world.night.tube_at[t.i][1]), 0.7)


## Morning. Whoever happens to stand at the clock then gives the lever a pat.
func _time_to_go() -> void:
	if not _phase in ["dawn", "over"] or not _free() or not world.night.has_method("punch_clock"):
		return
	var at: PackedFloat64Array = world.night.call("punch_clock")
	if Vector2(at[0] - place.x, at[1] - place.z).length() < 1.1:
		body.act("clock_out", Vector3(at[0] + 0.04, 1.2, at[1]))


# ------------------------------------------------------------------ mop and crate

## The head of the mop is so far in front of them, and it must not come closer to a wall than this.
const AHEAD := 0.5
const SKIRTING := 0.2
const STEP_BACK := 0.3


## The mop stays inside the shop: what there is not enough room for in front of them, they stand further back.
func _room_for_mop(c: Clerk) -> Vector3:
	var dm := world.night.dm if world.night else null
	if not c.mopping or not dm or c.z < 0.0:
		body.walls = Rect2()
		return Vector3.ZERO
	body.walls = Rect2(0, 0, dm.w, dm.d).grow(-SKIRTING)
	var head := Vector2(place.x + sin(c.heading) * AHEAD, place.z + cos(c.heading) * AHEAD)
	var over := (head.clamp(body.walls.position, body.walls.end) - head).limit_length(STEP_BACK)
	return Vector3(over.x, 0.0, over.y)


func _take_mop(on: bool) -> void:
	if on == (_mop != null):
		return
	if on:
		_mop = Models.get_one("fixtures" if Models.real("fixtures", "mop") else "people", "mop")
		body.hold(_mop, "mop")
		Stage.show_only(_mop, Stage.BOTH)
	else:
		body.release(null, _mop)
		_mop.queue_free()
		_mop = null


func _take_crate(on: bool) -> void:
	if on:
		_crate = Models.get_one("fixtures", "crate")
		# Whatever was being put back gets there by itself: this takes both arms.
		body.stop()
		if _behind_curtain() and _where_from() == Vector3.INF:
			# Out through the strips and into both arms.
			add_child(_crate)
			_crate.position = _in_the_dark()
			_crate.rotation.y = PI / 2.0
			body.hold(_crate, "crate")
		elif body._going:
			body.hold(_crate, "crate")
		else:
			var at := _from_where()
			add_child(_crate)
			_crate.position = at
			_crate.rotation.y = body.rotation.y
			body.act("lift", at + Vector3(0, 0.235, 0))
			world.later(LIFTS, _have_it.bind(_crate), [self, _crate])
		Stage.show_only(_crate, Stage.BOTH)
	else:
		var n := _crate
		_crate = null
		var to := _where_now()
		if to == Vector3.INF and n.get_parent() == body and _behind_curtain():
			# In through the strips with it, and let go of where nobody sees.
			body.act("give", Vector3(0.05, 0.95, place.z))
			body.release(self, n)
			_lowered = [n, n.transform, Transform3D(Basis(Vector3.UP, PI / 2.0), _in_the_dark()), 0.0]
			return
		if n.get_parent() != body or body._going or body.busy():
			if to == Vector3.INF or n.get_parent() != body:
				_let_go(n)
				return
			# In passing: from the arms to the floor in one go.
			body.release(self, n)
			_lowered = [n, n.transform, Transform3D(Basis(Vector3.UP, n.rotation.y), to), 0.0]
			return
		body.act("set_down", (_on_the_floor() if to == Vector3.INF else to) + Vector3(0, 0.235, 0), n)
		world.later(SETS, body.release.bind(self, n), [self, n])
		# An empty one is folded up. One with something in it goes on standing there by itself (room/boxes.gd).
		world.later(SETS + (0.7 if to == Vector3.INF else 0.0), n.queue_free, [self, n])


## Piece after piece out of the box on the left arm, for as long as the rules are at it.
func _fill_up(c: Clerk) -> void:
	var at_it := body._act != null and body._act.name == "stock"
	if c.filling and _crate and not body._going:
		if not body.busy():
			body.act("stock", world.slot_place(c.filling) + Vector3(0, 0.12, 0))
	elif at_it:
		body.stop()


## A box put down in passing. Where it ends it goes on standing by itself (room/boxes.gd).
func _lower(dt: float) -> void:
	if _lowered.is_empty():
		return
	_lowered[3] += dt / 0.36
	var k: float = _lowered[3]
	var n: Node3D = _lowered[0]
	if k >= 1.0:
		n.queue_free()
		_lowered = []
		return
	n.transform = (_lowered[1] as Transform3D).interpolate_with(_lowered[2], k * k * (3.0 - 2.0 * k))


## The boxes that stand about, as they stood a moment ago.
func _lying() -> void:
	_boxes.clear()
	if world.night:
		for b: GoodsBox in world.night.boxes:
			_boxes[b] = Vector3(b.x, b.level * 0.236, b.z)


## Which of them has just been taken up: that is where it comes from.
func _from_where() -> Vector3:
	var at := _where_from()
	return _on_the_floor() if at == Vector3.INF else at


func _where_from() -> Vector3:
	if world.night:
		for b in _boxes:
			if not b in world.night.boxes and _near(_boxes[b]):
				return _boxes[b]
	return Vector3.INF


func _behind_curtain() -> bool:
	return world._from_curtain() < 1.25


## Where baskets are kept, behind the strips.
func _in_the_dark() -> Vector3:
	return Vector3(-0.72, 0.62, Shop.stock_z(world.night.dm.d))


## And which has just been put there. INF: none.
func _where_now() -> Vector3:
	if world.night:
		for b: GoodsBox in world.night.boxes:
			var at := Vector3(b.x, b.level * 0.236, b.z)
			if not _boxes.has(b) and _near(at):
				return at
	return Vector3.INF


func _near(at: Vector3) -> bool:
	return Vector2(at.x - place.x, at.z - place.z).length() < 1.1


func _have_it(n: Node3D) -> void:
	if n == _crate:
		body.hold(n, "crate")
		body._busy_with = n


func _on_the_floor() -> Vector3:
	return place + Basis(Vector3.UP, body.rotation.y) * Vector3(0, 0, 0.42)


# ------------------------------------------------------------------ what is in the hands

## The hands as the rules have them. Most changes were told of beforehand (take, give, put), and
## then there is nothing left to do.
func _hands(c: Clerk, dt: float) -> void:
	for r: Array in _reaching:
		r[1] -= dt
	while _reaching and _reaching[0][1] <= 0.0:
		_reach()
	if c.hands == _names:
		return
	var old := _things
	var ids := _names
	_names = c.hands.duplicate()
	_things = []
	for id in _names:
		var i := ids.find(id)
		if i >= 0:
			_things.append(old[i])
			old.remove_at(i)
			ids.remove_at(i)
		else:
			var n := GuestView.thing(id)
			_things.append(n)
	for n in old:
		_let_go(n)
	# The one offered next is the last in the hands, so all are taken up again in order.
	for n in _things:
		if n.get_parent() == body:
			body.release(null, n)
		elif n.get_parent():
			n.get_parent().remove_child(n)
		body.hold(n)
		Stage.show_only(n, Stage.BOTH)
	_reaching.clear()


## With a hand basket of one's own, what has been taken goes into it as soon as the hand is free.
func _on_the_arm() -> void:
	var n := world.night
	var on := n != null and n.orders != null and Orders.owns(n.save) and not n.orders.stands and not _things.is_empty() and not _mop
	if on and not _basket and _reaching.is_empty():
		_basket = HandBasket.new()
		# In both arms: hung on one, whoever looks from the other side never sees it.
		body.hold(_basket, "crate")
		Stage.show_only(_basket, Stage.BOTH)
	elif not on and _basket:
		for t in _things:
			if t.get_parent() == _basket:
				_basket.remove_child(t)
				body.hold(t)
		_let_go(_basket)
		_basket = null
	if _basket and _reaching.is_empty():
		for i in _things.size():
			if _things[i].get_parent() == body:
				body.release(null, _things[i])
				_basket.stow(_things[i], i)


## For good: everything in the hands belongs to somebody else from now on, and is where it was. For view/kills/.
func let_go(to: Node3D) -> Array[Node3D]:
	var out: Array[Node3D] = []
	for n: Node3D in _things + [_mop, _crate, _basket]:
		if not n or not is_instance_valid(n):
			continue
		n.set_meta("mop", n == _mop)
		if n.get_parent() == body:
			body.release(to, n)
		else:
			n.reparent(to)
		out.append(n)
	_things.clear()
	_names.clear()
	_reaching.clear()
	_lowered = []
	_mop = null
	_crate = null
	_basket = null
	return out


func _let_go(n: Node3D) -> void:
	_reaching = _reaching.filter(func(r: Array) -> bool: return r[0] != n)
	if n.get_parent() == body:
		body.release(null, n)
	n.queue_free()


## The first thing reached for is in the hand now.
func _reach() -> void:
	var r: Array = _reaching.pop_front()
	if is_instance_valid(r[0]):
		body.hold(r[0])


## Off a shelf: the thing waits where it stood until the hand is there, and then comes along.
func take(id: String, from: Vector3) -> void:
	var n := GuestView.thing(id)
	add_child(n)
	n.position = from
	Stage.show_only(n, Stage.BOTH)
	_names.append(id)
	_things.append(n)
	while _reaching:
		_reach()
	body.act("take", from)
	_reaching.append([n, TOUCH])


## Hands over the last thing of this kind. Across the counter it is put down at `top` and taken up
## from there; anywhere else it goes from hand to hand.
func give(id: String, v: GuestView, top: Variant = null, paid := true) -> void:
	v.expect()
	var i := _names.rfind(id)
	var n: Node3D = _things[i] if i >= 0 else null
	if i >= 0:
		_names.remove_at(i)
		_things.remove_at(i)
	while _reaching:
		_reach()
	if top != null:
		body.act("give", top, n)
		world.later(LANDS - TAKEN, v.act.bind("accept", top), [self, v])
		world.later(GIVES, _send_off.bind(id, _id_of(n), top, LANDS - GIVES, 0.04, v.receive.bind(id, top, REST)), [self, v], _drop.bind(_id_of(n)))
		if paid:
			world.later(1.3, _cash.bind(top), [self])
		return
	var mid := (hands_at() + v.hands_at()) * 0.5
	body.act("give", Vector3(mid.x, 1.03, mid.z), n)
	v.act("accept", Vector3(mid.x, 1.0, mid.z).lerp(v.place + Vector3(0, 1.0, 0), 0.25))
	world.later(GIVES, _send_off.bind(id, _id_of(n), v.hands_at, 0.18, 0.12, v.receive.bind(id)), [self, v], _drop.bind(_id_of(n)))


## It leaves the hand and goes through the air from there.
func _send_off(id: String, thing: int, to: Variant, secs: float, arc: float, done: Callable) -> void:
	var n := instance_from_id(thing) as Node3D if thing else null
	var from := n.global_position if n and n.is_inside_tree() else hands_at()
	_drop(thing)
	world.fx.fly(id, from, to, secs, arc, done)


static func _id_of(n: Node3D) -> int:
	return n.get_instance_id() if n and is_instance_valid(n) else 0


func _drop(thing: int) -> void:
	var n := instance_from_id(thing) as Node3D if thing else null
	if n:
		_let_go(n)


## Back onto a shelf, or into the bin.
func put(id: String, to: Vector3, done: Callable) -> void:
	var i := _names.rfind(id)
	var n: Node3D = _things[i] if i >= 0 else null
	if i >= 0:
		_names.remove_at(i)
		_things.remove_at(i)
	body.act("put", to, n)
	world.later(PUTS, _send_off.bind(id, _id_of(n), to, 0.18, 0.2, done), [self], done)


## Out of the crate, an armful at a time.
func fill(id: String, to: Vector3, done: Callable) -> void:
	body.act("put", to)
	for i in 3:
		var last := i == 2
		world.later(0.08 + i * 0.07, _send_off.bind(id, 0, to + Vector3((i - 1) * 0.12, 0, 0), 0.2, 0.34, done if last else Callable()), [self], done if last else Callable())


func _marked(m: String) -> void:
	if m == "touch" and _reaching:
		_reach()
	if _rules:
		world.marked.emit(m, _rules)
		if m == "step_l" or m == "step_r":
			world.stepped.emit("person", place)
