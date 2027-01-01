class_name UiSpeech
extends Control
## Everybody's words, each beside whoever is saying them. A ticket may lie on the wall, the glass or the dark outside.
## It keeps off people, off every reflection, off the counter, the door, and the rest of the interface; it stays where it
## is until that place gets clearly worse than another.

## Rectangles with how much it matters that they stay clear: [[Rect2, weight], ...].
var keep: Array = []
var area := Rect2()
var icons := true

var _all: Dictionary[int, UiSlip] = {}


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE


## Whether somebody's words are still up.
static func speaks(g: Guest) -> bool:
	if g.state == "riding" or g.state == "gone":
		return false
	if g.state == "paying":
		return not g.bill.is_empty()
	if not g.says:
		return g.ready
	if g.says.tone == "note" or g.says.tone == "chat":
		return g.says.t < 4.5
	if g.state == "acting":
		return g.says.t < 3.4 and g.says.tone == "upset"
	if g.says.tone == "thanks":
		return g.says.t < 2.2
	return true


## Seconds somebody complains about their change before the coins are to be seen again.
const SAYS_SO := 3.4

## How much better another place has to be before a ticket that is up already goes there.
const ENOUGH := 70.0


## speakers: [{guest, head, body}], head and body in interface pixels.
func refresh(speakers: Array[Dictionary], dt: float) -> void:
	speakers.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.body.end.y > b.body.end.y)
	var up: Array[UiSlip] = []
	var fresh: Array[UiSlip] = []
	for s in speakers:
		var g: Guest = s.guest
		if not speaks(g):
			continue
		var b: UiSlip = _all.get(g.id)
		if not b:
			b = UiSlip.new()
			b.id = g.id
			add_child(b)
			_all[g.id] = b
			fresh.append(b)
		b.who = s
		up.append(b)
		var wait := clampf(g.patience / 48.0, 0.0, 1.0) if g.state == "stranded" else -1.0
		var text := g.says.text if g.says else ""
		var tone := g.says.tone if g.says else "ready"
		var coins: Array = []
		if g.state == "paying" and not (g.says and g.says.t < SAYS_SO):
			tone = "pay"
			text = ""
			coins = g.bill.pieces
		if tone == "ready":
			# Only that there is something, not what: a stub without a ticket.
			wait = -1.0
		var also: Array[String] = []
		if tone != "pay" and tone != "ready" and tone != "thanks" and g.state != "acting":
			also = g.also
		if b.also != also or b.main != g.main.is_empty():
			b.also = also.duplicate()
			b.main = g.main.is_empty()
			if b.text == text and b.tone == tone:
				b.lay()
				b.look_again = 0.0
		if b.text != text or b.tone != tone or b.icons != icons or b.pieces != coins:
			b.patience = wait
			b.pieces = coins
			b.say(text, tone, g.need, icons)
			b.look_again = 0.0
		elif (b.patience < 0.0) != (wait < 0.0):
			b.patience = wait
			b.lay()
		elif absf(b.patience - wait) > 0.004:
			b.patience = wait
			b.queue_redraw()
	for id: int in _all.keys():
		if not up.has(_all[id]):
			_all[id].queue_free()
			_all.erase(id)
	if fresh:
		# Before anything of it is seen, a newcomer and those who are speaking already make room for each other.
		for k in 3:
			var moved := false
			for b in up:
				moved = _settle(b, up, 0.0 if fresh.has(b) else ENOUGH) or moved
			if not moved:
				break
		for i in up.size():
			up[i].look_again = 0.2 + 0.03 * i
		for b in fresh:
			b.off = b.goal
	for b in up:
		b.look_again -= dt
		if b.look_again <= 0.0:
			b.look_again = 0.2
			_settle(b, up, ENOUGH)
		_move(b, dt)
	queue_redraw()


func _draw() -> void:
	for id in _all:
		_all[id].thread(self)


## Say it again.
func again(g: Guest) -> void:
	if _all.has(g.id) and g.says:
		_all[g.id].text = ""


## They would like to be noticed.
func nudge(g: Guest) -> void:
	if _all.has(g.id) and Ui.motion:
		_all[g.id].shake = 0.5


func forget() -> void:
	for id in _all:
		_all[id].queue_free()
	_all.clear()


func relay() -> void:
	for id in _all:
		_all[id].lay()
		_all[id].look_again = 0.0


func rects() -> Array[Rect2]:
	var out: Array[Rect2] = []
	for id in _all:
		out.append(Rect2(_all[id].position, _all[id].size))
	return out


func _inside(p: Vector2, z: Vector2) -> Vector2:
	return p.clamp(area.position, (area.end - z).max(area.position))


func _move(b: UiSlip, dt: float) -> void:
	var head: Vector2 = b.who.head
	if b.off != b.goal:
		b.off = b.off.move_toward(b.goal, dt * 420.0) if Ui.motion else b.goal
	var p := _inside(head + b.off, b.size).round()
	if p != b.position or head != b.head:
		b.head = head
		b.position = p
		b.queue_redraw()


## Goes somewhere else if that is better by more than `enough`. True if it does.
func _settle(b: UiSlip, all: Array[UiSlip], enough: float) -> bool:
	var rest: Array[Dictionary] = []
	for o in all:
		if o != b and o.goal != Vector2.INF:
			var r := Rect2(_inside(o.who.head + o.goal, o.size), o.size)
			rest.append({"r": r, "from": UiSlip.edge_of(r, o.who.head), "to": o.who.head})
	var head: Vector2 = b.who.head
	var low := INF
	if b.goal != Vector2.INF:
		low = cost(Rect2(_inside(head + b.goal, b.size), b.size), b.who, rest) - enough
	var w := b.size.x
	var h := b.size.y
	var body: Rect2 = b.who.body
	var xs: Array[float] = [head.x - w * 0.5, head.x - w * 0.25, head.x - w * 0.75, head.x - 14.0, head.x - w + 14.0, body.end.x + 7.0, body.position.x - w - 7.0]
	var ys: Array[float] = []
	for up: float in [0.0, 10.0, 22.0, 36.0, 52.0, 70.0, 90.0]:
		ys.append_array([head.y - h - 9.0 - up, head.y - h * 0.5 + 4.0 - up])
	# Right up against what the others have on the wall already.
	for o in rest:
		xs.append_array([o.r.end.x + 4.0, o.r.position.x - w - 4.0])
		ys.append_array([o.r.end.y + 4.0, o.r.position.y - h - 4.0])
	var best := Vector2.INF
	for y in ys:
		for x in xs:
			var p := _inside(Vector2(x, y), b.size)
			var c := cost(Rect2(p, b.size), b.who, rest, low)
			if c < low:
				low = c
				best = p
	if best == Vector2.INF:
		return false
	b.goal = best - head
	return true


## How bad a place is: how far it is from whoever is speaking, and what it would hide. Anything from `limit` up is as
## good as endless.
func cost(r: Rect2, s: Dictionary, rest: Array[Dictionary], limit := INF) -> float:
	var head: Vector2 = s.head
	var c := head.distance_to(head.clamp(r.position, r.end)) * 1.8 + absf(r.get_center().x - head.x) * 0.12
	if c >= limit:
		return INF
	var g := r.grow(2.0)
	c += 6.0 * g.intersection(s.body).get_area()
	var from := UiSlip.edge_of(r, head)
	for o in rest:
		c += 12.0 * g.intersection(o.r).get_area()
		# A line through somebody else's words belongs to nobody.
		if crosses(from, head, o.r):
			c += 160.0
		if crosses(o.from, o.to, r):
			c += 160.0
	if c >= limit:
		return INF
	for k: Array in keep:
		c += k[1] * g.intersection(k[0]).get_area()
		if c >= limit:
			return INF
	return c


static func crosses(a: Vector2, b: Vector2, r: Rect2) -> bool:
	if r.has_point(a) or r.has_point(b):
		return true
	var c := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	for i in 4:
		if Geometry2D.segment_intersects_segment(a, b, c[i], c[(i + 1) % 4]) != null:
			return true
	return false
