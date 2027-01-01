extends RefCounted
# What a guest does while nobody asks anything of them. At a shelf: reads a label, tips a thing
# over, looks at the price. At the counter and while stuck here: whatever is theirs, and the longer
# it takes the more of what people do who have waited too long. Each has their own start, pace and
# order, out of their own number, so that no two do the same together. Nothing here changes the
# rules, and what the rules do not (yet) say is taken as no.
#
# The floor shows its own version of it: `own`, which every creature has, for the one gesture that
# is only theirs, and little for the rest. guest_view.gd asks for a tick of this every frame.

const Models := preload("res://view/room/models.gd")

## Done by who has waited long enough.
const ENOUGH := ["tap", "watch", "look_bus", "sigh", "till"]
## With a hand on a thing in the shelf, and how far from its foot the hand goes.
const ON := {"label": Vector3(0, 0.15, 0), "turn_over": Vector3(0, 0.2, 0)}
## What the reflection of somebody else makes of it. Not in here: the same, if it can.
const BELOW := {
	"label": "accept", "turn_over": "accept", "price": "glance", "till": "till", "watch": "shift", "adjust": "shift",
	"sigh": "shift", "tap": "glance", "yawn": "glance", "look_down": "shift", "look_round": "glance", "worry": "shift",
	"look_bus": "bus", "look_bus_r": "bus", "hail": "talk", "bell": "accept", "knock": "accept", "inspect": "glance",
	"happy": "happy", "bye": "talk", "shrug": "upset", "huff": "upset", "deflate": "upset", "look_over": "own",
}
## What is copied from the clerk by who copies them, and how much later.
const ECHO := ["yawn", "apron", "look_down", "happy", "startle", "salt", "tube", "coin", "give", "put", "take", "till"]
const LATER := Vector2(0.55, 0.9)
## How far across the shop the counter comes, less a hand.
const EDGE := 1.83
## One knuckle on the counter, above it and in the floor: the seconds of the action at which it is up, down and gone.
const KNUCKLE := ["knuckle", 0.27, 0.41, 0.62]
const BELOW_KNUCKLE := ["knock", 0.06, 0.13, 0.22]

var _v: GuestView
var _rng := RandomNumberGenerator.new()
var _pace := 1.0
var _left := 1.0
var _where := ""
var _todo: Array = []
var _last := ""
var _new_here := false
var _downs := 0
var _seen: BodyActions.Clip
## Until a finger that is up and not used goes down again.
var _finger := 0.0


func _init(v: GuestView) -> void:
	_v = v
	_rng.seed = hash([v.guest.seed, v.guest.id])
	_pace = _rng.randf_range(0.75, 1.3)


func tick(dt: float) -> void:
	var g := _v.guest
	var where := "shelf" if g.state == "browsing" else "counter" if g.state == "waiting" else "stuck" if g.state in ["stranded", "idling"] else ""
	if where == "" or g.speed > 0.1 or g.path:
		if _where == "shelf":
			# Nobody walks off with a hand still on the shelf.
			for b in _v._bodies():
				b.stop()
		_where = ""
		return
	if where != _where:
		_where = where
		_new_here = true
		_todo.clear()
		_left = _rng.randf_range(0.02, 0.3) if where == "shelf" else _rng.randf_range(0.35, 1.0) * _v.coat.manner.fidget * _pace * 0.6
	if _new_here and _v.coat._band == 0:
		_new_here = false
		_keep_apart()
	if _v.coat.manner.echo:
		_copy()
	if _v.coat.busy() or _v.truth.busy():
		return
	_left -= dt
	if _left > 0.0:
		return
	var enough := _enough(g)
	_left = _v.coat.manner.fidget * _pace * _rng.randf_range(0.45, 1.5) * lerpf(1.0, 0.45, enough)
	if where == "shelf":
		_left *= 0.35
	do(_rng_pick(ENOUGH) if _rng.randf() < enough * 0.7 else _next())


## Somebody else here stands just like this: then half a round behind them, or ahead.
func _keep_apart() -> void:
	var mine := _v.coat
	for v: GuestView in _v.world._views.values():
		if v != _v and v.visible and v.coat._base == mine._base and v.coat._band == 0:
			mine._change(6)
			mine._base_t = fposmod(v.coat._base_t + mine._base.seconds * _rng.randf_range(0.35, 0.65), mine._base.seconds)
			return


## How much of their patience is gone, 0 to 1. Those who have not been spoken to yet lose it sooner.
func _enough(g: Guest) -> float:
	if g.state != "waiting":
		return 0.0
	return clampf((g.t - 4.0) / 16.0, 0.0, 1.0) if g.get("ready") else clampf((g.t - 14.0) / 30.0, 0.0, 1.0)


## Everything on their list once, in an order of their own, and then again in another.
func _next() -> String:
	if _todo.is_empty():
		var m := _v.coat.manner
		_todo = (m.shelf if _where == "shelf" else m.fidgets).duplicate()
		if m.own != "" and _where != "shelf":
			_todo.append(m.own)
		for i in range(_todo.size() - 1, 0, -1):
			var j := _rng.randi_range(0, i)
			var x: String = _todo[i]
			_todo[i] = _todo[j]
			_todo[j] = x
		if _todo.size() > 1 and _todo[-1] == _last:
			_todo.push_front(_todo.pop_back())
	_last = _todo.pop_back()
	return _last


func _rng_pick(list: Array) -> String:
	return list[_rng.randi() % list.size()]


## Do this, the coat its way and the floor its own.
func do(what: String) -> void:
	var at := Vector3.INF
	if ON.has(what):
		at = _thing()
		if at == Vector3.INF:
			what = "price"
		else:
			at += ON[what]
	elif what == "look_bus":
		what += "_r" if _bus_is() < 0.0 else ""
	for b in _v._bodies():
		if b == _v.coat and _v.bare and _v.truth != _v.coat:
			continue
		var it: String = what
		if b == _v.truth and b != _v.coat:
			it = "own" if what == _v.coat.manner.own else BELOW.get(what, what)
		var size := _v.look.size if b == _v.coat else 1.0
		match it:
			"till":
				b.look((_v.world.till_place() + Vector3(0, 0.15, 0)) / size, 1.6)
			"bus":
				b.look(Vector3(6.1, 1.6, -3.2) / size, 2.0)
			"glance", "lamp", "nod", "shiver", "shift":
				b.whim(it)
			_:
				if at == Vector3.INF:
					b.act(it)
				else:
					b.act(it, at / size)


## Something on the shelf in front of them that a hand gets to without kneeling.
func _thing() -> Vector3:
	var g := _v.guest
	var can: Array[Vector3] = []
	for s in _v.world.night.slots:
		if absf(s.x - g.x) > 1.3 or absf(s.z - g.z) > 1.3 or not s.state.product or s.state.qty < 1:
			continue
		var p := _v.world.slot_place(s)
		var d := Vector2(p.x - g.x, p.z - g.z)
		if p.y > 0.55 and p.y < 1.25 and d.length() < 0.95 and absf(wrapf(atan2(d.x, d.y) - g.heading, -PI, PI)) < 0.75:
			can.append(p)
	return can[_rng.randi() % can.size()] if can else Vector3.INF


## Which side of them the bus stops: more than nothing is left.
func _bus_is() -> float:
	return wrapf(atan2(6.1 - _v.guest.x, -3.2 - _v.guest.z) - _v.guest.heading, -PI, PI)


## Who can get to the bell rings it, and who cannot knocks. Where it stands on the counter now, nobody can.
func ring() -> void:
	var g := _v.guest
	var counter: Node3D = _v.world._fittings.counter.model
	var bell := Models.part(counter, "bell") if counter else null
	var d := (bell.global_position - _v.place).rotated(Vector3.UP, -g.heading) if bell else Vector3.ZERO
	if d.x > 0.2 and Vector2(d.x, d.z).length() < 1.12:
		_both("bell", bell.global_position + Vector3(0, 0.07, 0))
	else:
		_both("knock", _counter())


func _both(what: String, at: Vector3) -> void:
	for b in _v._bodies():
		if b == _v.coat and _v.bare and _v.truth != _v.coat:
			continue
		b.act(BELOW[what] if b != _v.coat else what, at / (_v.look.size if b == _v.coat else 1.0))


## No. The first time it is only said; after that it depends on who it is.
func refuse(times: int) -> void:
	if times < 2:
		for b in _v._bodies():
			b.act("reject")
	else:
		let_down()


## It is not to be had, or it has taken too long. Everybody has their own way of showing it, and another for the next time.
func let_down() -> void:
	var list: Array = _v.coat.manner.let_down
	var what: String = list[_downs % list.size()]
	_downs += 1
	_left = maxf(_left, 1.5)
	for b in _v._bodies():
		if b == _v.coat and _v.bare and _v.truth != _v.coat:
			continue
		if b == _v.coat and what == "look_bus" and _bus_is() < 0.0:
			b.act("look_bus_r")
		else:
			b.act(what if b == _v.coat else "upset")


## Whatever the clerk has just begun, once the clerk is in the middle of it.
func _copy() -> void:
	var c := _v.world.clerk
	var now: BodyActions.Clip = c.body._act if c else null
	if now == _seen:
		return
	_seen = now
	if now == null or not now.name in ECHO or _rng.randf() < 0.25:
		return
	var v := _v
	var what := now.name
	v.world.later(_rng.randf_range(LATER.x, LATER.y), func() -> void:
		if not v.coat.busy() and v.guest.state in ["waiting", "stranded", "idling"] and not v.guest.seat:
			v.coat.act(what)
			if v.truth != v.coat:
				v.truth.act(what if v.truth.actions.has(what) else "talk" if what == "yawn" else "own" if what == "apron" else "accept"), [v])


## The hand goes up and waits for the first sign.
func ready() -> void:
	_finger = 1.4
	_hand(1, false)


## A sign begins or ends: the knuckle is on the counter for just as long as it lasts.
func tap(down: bool) -> void:
	_finger = 1.1
	_hand(2 if down else 1, down)


func _hand(at: int, now: bool) -> void:
	for b in _v._bodies():
		if b == _v.coat and _v.bare and _v.truth != _v.coat:
			continue
		var k: Array = KNUCKLE if b == _v.coat else BELOW_KNUCKLE
		if b == _v.coat or b.actions.has(k[0]):
			b.stay(k[0], k[at], _counter() / (_v.look.size if b == _v.coat else 1.0), now)


## The place to knock on: a hand's breadth in from the edge of the counter, or what there is of a reach.
func _counter() -> Vector3:
	var h := _v.guest.heading
	var far := clampf((_v.place.x - EDGE) / maxf(0.2, -sin(h)), 0.52, 0.78) if _v.place.x < 3.2 else 0.52
	return _v.place + Vector3(sin(h) * far, 1.07, cos(h) * far)


## Nothing more to say: the hand goes back where it was.
func rest(dt := 99.0) -> void:
	if _finger <= 0.0:
		return
	_finger -= dt
	if _finger <= 0.0:
		for b in _v._bodies():
			b.go_on((KNUCKLE if b == _v.coat else BELOW_KNUCKLE)[3])


## Something has happened right beside them. Not at the same moment for everybody.
func shock(from: Vector3) -> void:
	var v := _v
	v.world.later(_rng.randf_range(0.04, 0.4), func() -> void:
		for b in v._bodies():
			b.look((from + Vector3(0, 1.0, 0)) / (v.look.size if b == v.coat else 1.0), 2.4)
			b.act("startle"), [v])
