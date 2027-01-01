class_name GuestView
extends Node3D
## Somebody from the bus as the player sees them: the coat above the floor, what they are in it, in
## the same place and in step. World makes and moves them; read from here, do not write.

const Looks := preload("res://view/guests/looks.gd")
const Scenes := preload("res://view/guests/scenes.gd")
const Tells := preload("res://view/guests/tells.gd")
const WaxPool := preload("res://view/guests/wax_pool.gd")
const Cloth := preload("res://view/guests/cloth.gd")
const BusStep := preload("res://view/bodies/bus_step.gd")
const Habits := preload("res://view/bodies/habits.gd")
const Guise := preload("res://view/guests/guise.gd")
const Models := preload("res://view/room/models.gd")

## Seconds from the step of the bus until they are out of sight in it.
const UP := 0.4
const NOBODY := Vector3(0, -99, 0)

## The guest of the rules.
var guest: Guest
## Their body above the floor, a person or a coat.
var coat: Body
## What the floor shows. The same as `coat` for a person.
var truth: Body

# The rest is for World and the files beside this one.
var world: World
var look: Looks.Look
## Where the rules had them before their last step, and where they are drawn.
var was := Vector2()
var place := Vector3()
## How high and half how wide what the floor shows of them is.
var high := 1.6
var half := 0.3
## No coat on: a scene, or somebody who no longer bothers.
var bare := false
## What a scene does to the whole of them: how far from their place, and turned or squeezed how.
var lift := Vector3()
var shape := Basis()
## Seconds since they were first seen, for whatever they do by themselves.
var age := 0.0
var next := 0.0
var fired := 0

## Shorter and wider than they came: a candle.
var squash := Vector3.ONE
## What stands around their reflection and nowhere else: a bed.
var beside: Node3D
var _wax: WaxPool

var _coat_high := 1.6
var _said: Guest.Says
var _loop := ""
var _mood := ""
var _got := ""
var _coming := 0.0
var _things: Array[Node3D] = []
var _mop: Array[Node3D] = []
var _glance := 0.0
var _cloth: Cloth
var _on_board := -1.0
var _hauled := false
var _was_acting := false
var _thanked := false
var _habits: Habits
var _pleased := false
var _waved := false
## Until the light is back after the last knock.
var _lit := 0.0
## In a conversation: where it is, and how long what is being said takes.
var _told := ""
var _saying := 0.0


static func files(species: String) -> PackedStringArray:
	return Looks.files(species)


## World calls this once, with the view in its tree.
func meet(g: Guest, w: World) -> void:
	guest = g
	world = w
	name = "%s_%d" % [g.species.to_pascal_case(), g.id]
	was = Vector2(g.x, g.z)
	var there: Array[int] = []
	for v: GuestView in w._views.values():
		if v.guest.species == g.species:
			there.append(v.look.face)
	look = Looks.of(g, there, w.night.save.found)
	if g.folk:
		Guise.choose(look, w.night.save, g.folk)
	coat = _body(look.coat, false)
	coat.begin(hash([g.seed, g.id, "coat"]))
	Looks.dress(coat, look.coat_paint, look.tint)
	_coat_high = Stage.bounds(coat).end.y
	truth = coat
	if look.odd == "turned":
		truth = _body(look.coat, false)
		truth.begin(hash([g.seed, g.id, "coat"]))
		coat.back = true
	elif look.odd == "dressed_up":
		# Whoever is inside does everything, and the costume does it with them, a little wider.
		truth = _body(look.wearer, false)
		truth.begin(hash([g.seed, g.id, "coat"]))
		coat.manner = BodyManner.in_costume(look.coat, truth.manner)
		_keep_step()
	elif look.odd == "bed":
		beside = Body.scene(Models.path("creatures", "bed"))
		coat.add_child(beside)
		Looks.repaint(beside, "creatures", "bed", look.face % 2)
	if look.truth:
		truth = _body(look.truth, true)
		truth.begin(hash([g.seed, g.id, "truth"]))
		Looks.dress(truth, look.truth_paint, Color.WHITE)
		_keep_step()
		if g.folk:
			Guise.show(truth, Guise.parts(w.night.save, g.folk))
	var b := Stage.bounds(truth)
	high = b.end.y
	half = minf(1.05, maxf(b.size.x, b.size.z) * 0.44)
	bare = g.open and truth != coat
	coat.get_parent_node_3d().visible = not bare or truth == coat
	coat.mark.connect(_marked.bind(coat))
	if truth != coat:
		truth.mark.connect(_marked.bind(truth))
	for each in _bodies():
		each.whims = false
	_habits = Habits.new(self)
	_see()
	visible = false


func _body(id: String, below: bool) -> Body:
	var holder := Node3D.new()
	add_child(holder)
	var b := Body.make(id, below)
	holder.add_child(b)
	b.set_process(false)
	if not b.skeleton:
		# The floor spares whoever is somebody, and knows them by their bones. This one has none.
		for m: MeshInstance3D in b.model.find_children("*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				var mat := m.get_active_material(i) as ShaderMaterial
				if mat:
					mat.set_shader_parameter("body", 1.0)
	return b


## Who sees which of the two.
func _see() -> void:
	if truth == coat:
		Stage.show_only(coat, Stage.ABOVE if look.odd == "nothing" else Stage.BOTH, true)
		if beside:
			Stage.show_only(beside, Stage.BELOW, true)
		return
	Stage.show_only(coat, Stage.ABOVE, true)
	Stage.show_only(truth, Stage.BOTH if bare else Stage.BELOW, true)


## Just over their head, for a speech bubble.
func anchor() -> Vector3:
	return place + lift + Vector3(0, tall() * 1.02, 0)


## How high they are from the floor, coat or no coat.
func tall() -> float:
	return (high if bare or truth == coat else _coat_high) * squash.y


## Between their hands.
func hands_at() -> Vector3:
	if _things and is_instance_valid(_things[0]) and _things[0].is_inside_tree():
		return _things[0].global_position
	var a := guest.heading
	return place + Vector3(sin(a) * 0.36, 0.98, cos(a) * 0.36)


## They knock: a beat begins or ends.
func tap(down: bool) -> void:
	Guise.tap(self, down)
	_lit = 0.35
	_habits.tap(down)


func carries(id: String) -> bool:
	return _got == id


# ------------------------------------------------------------------ every frame

func tick(dt: float, between: float) -> void:
	var g := guest
	if g.state == "riding" or g.state == "gone":
		visible = false
		return
	if not visible:
		visible = true
		was = Vector2(g.x, g.z)
		for b in _bodies():
			b.turn_to(g.heading, true)
	var acting := g.state == "acting" and g.act != null
	place = Vector3(lerpf(was.x, g.x, between), 0.0, lerpf(was.y, g.z, between))
	_wears_down(g, dt)
	if BusStep.near(g):
		_step_of_the_bus()
	var sits := g.seat and g.state in ["stranded", "idling"] and not g.path
	if sits:
		place.y = 0.02
	age += dt
	if _lit > 0.0:
		_lit -= dt
		if _lit <= 0.0:
			Guise.show(truth, {"beam": true})
	_coat(acting)
	if acting:
		Scenes.play(self, world, dt)
	elif _was_acting:
		lift = Vector3()
		shape = Basis()
		fired = 0
	if acting and not _was_acting:
		_everybody_looks()
	_was_acting = acting
	_doing(g, sits, acting, dt)
	if not acting and not sits and not g.tale:
		_habits.tick(dt)
	_carry(g, dt)
	_eyes(g, dt)
	# While somebody else does it to the clerk nobody takes another step.
	_move(g.heading, 0.0 if world.kill else g.speed, dt)
	if _cloth:
		_cloth.tick(dt)
	if not bare and truth != coat:
		Tells.tick(self, world, dt)


## A candle gets shorter; clockwork gets slower, and stops.
func _wears_down(g: Guest, dt: float) -> void:
	if g.melt > 0.0:
		squash = squash.lerp(Vector3(1.0 + 0.10 * g.melt, 1.0 - 0.42 * g.melt, 1.0 + 0.10 * g.melt), 1.0 - exp(-dt * 3.0))
		if not _wax:
			_wax = WaxPool.new(place, g.seed * 1.7)
			add_child(_wax)
		_wax.tick(g.melt, g.state == "waiting", dt)
	if g.species != "windup":
		return
	var runs := 1.0
	if g.state == "waiting" and world.night.quirks and world.night.quirks.of(g) == "wind":
		runs = 0.0 if g.wound <= 0.0 else clampf(0.3 + g.wound * 1.4, 0.0, 1.0)
	for b in _bodies():
		b.power = move_toward(b.power, runs, dt * (1.6 if runs > b.power else 0.9))


func _bodies() -> Array[Body]:
	# In full: Godot 4.6, which the Mac version is made with, does not know the kind of an array chosen with if and else.
	var all: Array[Body] = [coat]
	if truth != coat:
		all.append(truth)
	return all


## Between the shop's door and the bus: straight through its doorway, over real steps. `gone` is how
## far they are gone since the rules were done with them. See bus_step.gd.
func _step_of_the_bus(gone := 0.0) -> void:
	var kneel := world.road().doors * BusStep.Street.KNEEL
	var on := BusStep.of(guest, place, gone, kneel)
	place = on.place
	for b in _bodies():
		var size := look.size if b == coat else 1.0
		b.lead(on.way + (PI if b.back else 0.0), on.fast / size, func(z: float) -> float: return BusStep.floor_at(z * size, kneel) / size)
	if not _hauled and guest.state != "entering" and place.z < BusStep.POLE:
		_hauled = true
		act("board")


func _move(heading: float, speed: float, dt: float) -> void:
	_put(coat, look.size, heading, speed, dt)
	if truth != coat:
		_in_step()
		_put(truth, 1.0, heading + (PI if coat.back else 0.0), speed, dt)
	if beside:
		_tuck_in(dt)


## The bed goes where their hips are: they lie in the middle of it, however they stand.
func _tuck_in(dt: float) -> void:
	var s := coat.skeleton
	var hips := s.find_bone("pelvis")
	var off := coat.global_transform.affine_inverse() * s.global_transform * s.get_bone_global_pose(hips).origin
	off.y = 0.0
	beside.position = off if age < 0.2 else beside.position.lerp(off, 1.0 - exp(-dt * 9.0))


func _put(b: Body, size: float, heading: float, speed: float, dt: float) -> void:
	b.position = place / size
	if b == coat and bare and truth != coat:
		return
	# Turned and squeezed about the place they stand on; a coat is only ever on or off, or shorter.
	var own := Basis.from_scale(squash)
	var up := Vector3()
	if b == truth and (lift or shape != Basis()):
		own = shape * own
		up = lift
	b.get_parent_node_3d().transform = Transform3D(own * Basis.from_scale(Vector3.ONE * size), place + up - own * place)
	b.turn_to(heading)
	b.move(speed / size)
	b.advance(dt)


## A coat and what is in it put their feet down together: the longer legs take what steps the
## shorter ones take. Body keeps its own time, so the one below is given the other's.
func _keep_step() -> void:
	truth._beat = coat._beat
	truth._time = coat._time
	if not coat.actions.has("walk") or not truth.actions.has("walk"):
		return
	var a := coat.actions.clip("walk")
	var b := truth.actions.clip("walk")
	var ca := coat.size * look.size
	if a.stride <= 0.0 or b.stride <= 0.0:
		return
	truth.manner.stride = clampf(coat.manner.stride * (a.stride * ca) / (b.stride * truth.size) * pow((b.pace * truth.size) / (a.pace * ca), 0.36), 0.6, 1.5)


func _in_step() -> void:
	if bare or not coat._going or not truth._going or not coat._base or not truth._base:
		return
	if coat._base.stride > 0.0 and truth._base.stride > 0.0:
		var u := coat._base_t / coat._base.seconds
		# The other way round and the other way on, the same foot comes down in the same place.
		truth._base_t = (fposmod(1.1 - u, 1.0) if coat.back else u) * truth._base.seconds


# ------------------------------------------------------------------ what they are doing

func _doing(g: Guest, sits: bool, acting: bool, dt: float) -> void:
	var l := "idle"
	_converse(g, dt)
	if sits:
		l = "sit"
	elif _saying > 0.0:
		l = "talk"
	elif acting:
		l = "wait"
	elif g.state in ["waiting", "stranded", "idling", "doorstep"]:
		l = "wait"
	elif g.state == "browsing" and g.speed < 0.1:
		l = "browse"
	elif _mops(g):
		l = "mop"
	if l != _loop:
		_loop = l
		for b in _bodies():
			b.loop(l)
	var m := g.mood
	if m != _mood:
		_mood = m
		for b in _bodies():
			b.mood(m)
	if g.says != _said:
		_said = g.says
		if g.says and g.says.tone != "note":
			for b in _bodies():
				b.say(1.3)
	_going_home(g)


## Listened to: what they say they say with their hands, for as long as it takes to read; who knocks has a finger ready;
## and it shows when something did them good, or did not.
func _converse(g: Guest, dt: float) -> void:
	_saying -= dt
	_habits.rest(dt)
	var t := g.tale
	if t == null:
		if _told:
			_told = ""
			_saying = 0.0
			_habits.rest()
		return
	if t.at == _told:
		return
	var first := _told == ""
	_told = t.at
	_saying = clampf(t.said().length() / 26.0, 0.9, 5.0) if t.said() else 0.0
	for b in _bodies():
		if _saying > 0.0:
			b.say(_saying)
	if t.morse():
		_habits.ready()
		return
	_habits.rest()
	if first:
		return
	var does: Array = t.node().get("do", [])
	if "mood:upset" in does:
		_habits.let_down()
	elif does.any(func(d: String) -> bool: return d.begins_with("trust")):
		for b in _bodies():
			b.whim("nod")


## Served and on the way out. Some look at what they have got, some are simply pleased, most turn
## round at the door; each a little later or sooner than the next.
func _going_home(g: Guest) -> void:
	_pleased = _pleased or g.state == "thanking" and g.mood == "happy"
	if not _pleased or g.state != "leaving" and g.state != "idling" or coat.busy():
		return
	var kind := g.seed % 3
	if not _thanked and kind != 2:
		_thanked = true
		act("inspect" if kind == 0 and g.got != "" and _got == g.got else "happy")
	elif not _waved and kind != 1 and g.state == "leaving" and g.z > 0.0 and g.z < 1.9 + (g.id % 4) * 0.25:
		_waved = true
		act("bye")


func _mops(g: Guest) -> bool:
	return g.state == "helping" and g.chore != null and g.chore.step == "do" and g.chore.ref == null


## Do something once, coat and all.
func act(what: String, at := NOBODY) -> void:
	match what:
		"reject":
			_habits.refuse(guest.tries)
			return
		"bell", "tap":
			_habits.ring()
			return
		"upset":
			_habits.let_down()
			return
		"wave":
			what = "hail"
	for b in _bodies():
		if b == coat and bare and truth != coat:
			continue
		var size := look.size if b == coat else 1.0
		var it := what if b == coat or truth.actions.has(what) else Habits.BELOW.get(what, what) as String
		if it == "glance" or it == "shift":
			b.whim(it)
		elif at == NOBODY or b.back:
			b.act(it)
		else:
			b.act(it, at / size)


## When it gets too much for one of them, whoever stands close by jumps. Each in their own time.
func _everybody_looks() -> void:
	for v: GuestView in world._views.values():
		if v != self and v.visible and v.place.distance_to(place) < 3.4 and not v.guest.act and v.guest.state != "helping":
			v._habits.shock(place)
	if world.clerk and world.clerk.place.distance_to(place) < 3.4:
		world.later(0.12, world.clerk.startled.bind(place), [world.clerk])


## Where they look. At whoever serves them, and up from the shelf when the clerk goes by.
func _eyes(g: Guest, dt: float) -> void:
	_glance -= dt
	if _glance > 0.0 or not world.clerk or g.state == "acting":
		return
	_glance = 0.4
	var c := world.clerk.place
	var near := Vector2(c.x - place.x, c.z - place.z).length()
	var at := NOBODY
	if g.state == "doorstep" or g.state == "waiting" and (g.look > -0.2 or near < 1.9 or g.get("ready") and int(age * 0.5) % 2 == 0) or g.state == "thanking":
		at = c + Vector3(0, 1.4, 0)
	elif g.state == "stranded" and near < 2.2:
		at = c + Vector3(0, 1.4, 0)
	elif g.speed > 0.4 and near < 1.5 and g.state != "leaving" and int(age * 0.4) % 3 == 0:
		at = c + Vector3(0, 1.35, 0)
	if at != NOBODY:
		for b in _bodies():
			b.look(at / (look.size if b == coat else 1.0), 0.7)


# ------------------------------------------------------------------ the coat

## When it all gets too much, the coat comes off by itself. It is back on when it is over.
func _coat(acting: bool) -> void:
	if truth == coat:
		return
	var off := guest.open or acting
	if off == bare:
		return
	bare = off
	coat.get_parent_node_3d().visible = not off
	_see()
	var cloth: Array = Looks.CLOTH.get(look.kind, ["#4f585c", "#8b9496"])
	if not _cloth:
		_cloth = Cloth.new(cloth[0], cloth[1])
		add_child(_cloth)
	if off:
		# Away from the counter, and never on top of whoever stands next to them.
		_cloth.throw(place, guest.heading, 2.5 if guest.id % 2 else -2.5)
		world.fx.burst(place + Vector3(0, 1.0, 0), {n = 7, colours = [cloth[1], "#cfd2cc"], speed = 1.1, up = 1.4, gravity = 5.0, life = 0.55, size = 0.045, spread = 0.25})
	else:
		_cloth.fetch(place, guest.heading)
		coat.turn_to(guest.heading, true)


# ------------------------------------------------------------------ what they carry

func _carry(g: Guest, dt: float) -> void:
	var mops := _mops(g)
	if mops != not _mop.is_empty():
		if mops:
			for b in _bodies():
				# The shop's spare: an old one. The good one stays with the clerk.
				var m := Models.get_one("fixtures" if Models.real("fixtures", "mop") else "people", "mop")
				for i: GeometryInstance3D in m.find_children("*", "GeometryInstance3D", true, false):
					i.set_instance_shader_parameter("tint", Color(0.72, 0.7, 0.66))
				b.hold(m, "mop")
				_mop.append(m)
			_see()
		else:
			for i in _mop.size():
				_bodies()[i].release(null, _mop[i])
				_mop[i].queue_free()
			_mop.clear()
	if _coming > 0.0:
		_coming -= dt
		if _coming > 0.0:
			return
	if g.got != _got:
		_give(g.got)


## Put this in their hands, or take away what is in them. `lies`: it is lying here and is taken up
## in so many seconds.
func _give(id: String, lies := NOBODY, wait := 0.0) -> void:
	_got = id
	for i in _things.size():
		_bodies()[i].release(null, _things[i])
		_things[i].queue_free()
	_things.clear()
	if id == "":
		return
	for b in _bodies():
		var n := thing(id)
		_things.append(n)
		if lies == NOBODY:
			b.hold(n)
			continue
		b.add_child(n)
		n.global_position = lies
		world.later(wait, b.hold.bind(n), [self, n])
	_see()


static func thing(id: String) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = Models.goods(id)
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.set_instance_shader_parameter("lift", 0.6)
	return n


## Something is on its way to them: the hands stay empty until it is there.
func expect() -> void:
	_coming = 1.4


func receive(id: String, lies := NOBODY, wait := 0.0) -> void:
	_coming = 0.0
	if guest.got == id:
		_give(id, lies, wait)


## Coins out of their pocket, to a place or to whoever a Callable finds.
func pay(to: Variant, n: int) -> void:
	world.later(0.62, func() -> void: world.fx.coins(hands_at(), to, n), [self])


## Something off a shelf, bought in passing.
func pick(id: String, from: Vector3) -> void:
	# Out of a fridge the door comes first.
	var cold := coat.actions.has("fridge") and not coat._going and world.night.slots.any(func(s: SlotRef) -> bool: return s.kind.contains("fridge") and world.slot_place(s).distance_to(from) < 0.3)
	act("fridge" if cold else "pick", from)
	world.later(0.56 if cold else 0.2, func() -> void: world.fx.fly(id, from, hands_at, 0.22, 0.1), [self])


## Out of their hands onto a shelf.
func put(id: String, to: Vector3, done: Callable) -> void:
	act("put", to)
	_coming = 0.2
	world.later(0.2, func() -> void:
		var from := hands_at()
		_give("")
		world.fx.fly(id, from, to, 0.2, 0.18, done), [self], done)


# ------------------------------------------------------------------ on and off the bus

## The rules are done with them: they go up into the bus by themselves. True once they are gone.
func board(dt: float) -> bool:
	if _on_board < 0.0:
		if guest.z > -2.6 or absf(guest.x - Night.BUS.on) > 0.9:
			return true
		_on_board = 0.0
		_loop = ""
	_on_board += dt / UP
	place = Vector3(guest.x, 0.0, guest.z)
	_step_of_the_bus(minf(1.0, _on_board))
	_move(PI, 1.6, dt)
	return _on_board >= 1.0


func _marked(m: String, b: Body) -> void:
	if not visible or (b == coat) == (bare and truth != coat):
		return
	world.marked.emit(m, guest)
	if m == "step_l" or m == "step_r":
		world.stepped.emit(guest.species, place)
