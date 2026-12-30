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
	if not g.says or g.state == "riding" or g.state == "gone":
		return false
	if g.says.tone == "note":
		return g.says.t < 4.5
	if g.state == "acting":
		return g.says.t < 3.4 and g.says.tone == "upset"
	if g.says.tone == "thanks":
		return g.says.t < 2.2
	return true


## speakers: [{guest, head, body}], head and body in interface pixels.
func refresh(speakers: Array[Dictionary], dt: float) -> void:
	var seen: Dictionary[int, bool] = {}
	speakers.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.body.end.y > b.body.end.y)
	var laid: Array[Rect2] = []
	for s in speakers:
		var g: Guest = s.guest
		if not speaks(g):
			continue
		seen[g.id] = true
		var b: UiSlip = _all.get(g.id)
		if not b:
			b = UiSlip.new()
			b.id = g.id
			add_child(b)
			_all[g.id] = b
		var wait := clampf(g.patience / 48.0, 0.0, 1.0) if g.state == "stranded" else -1.0
		if b.text != g.says.text or b.tone != g.says.tone or b.icons != icons:
			b.patience = wait
			b.say(g.says.text, g.says.tone, g.need, icons)
			b.look_again = 0.0
		elif (b.patience < 0.0) != (wait < 0.0):
			b.patience = wait
			b.lay()
		elif absf(b.patience - wait) > 0.004:
			b.patience = wait
			b.queue_redraw()
		_place(b, s, laid, dt)
		laid.append(Rect2(b.position, b.size))
	for id: int in _all.keys():
		if not seen.has(id):
			_all[id].queue_free()
			_all.erase(id)
	queue_redraw()


func _draw() -> void:
	for id in _all:
		_all[id].thread(self)


## Say it again.
func again(g: Guest) -> void:
	if _all.has(g.id):
		_all[g.id].text = ""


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


func _place(b: UiSlip, s: Dictionary, laid: Array[Rect2], dt: float) -> void:
	var head: Vector2 = s.head
	b.look_again -= dt
	if b.look_again <= 0.0:
		b.look_again = 0.2
		var best := _best(b, s, laid)
		if b.goal == Vector2.INF:
			b.goal = best[0] - head
			b.off = b.goal
		else:
			var here := cost(Rect2(_inside(head + b.goal, b.size), b.size), s, laid)
			if here > best[1] + 70.0:
				b.goal = best[0] - head
	if b.off != b.goal:
		b.off = b.off.move_toward(b.goal, dt * 420.0) if Ui.motion else b.goal
	var p := _inside(head + b.off, b.size).round()
	if p != b.position or head != b.head:
		b.head = head
		b.position = p
		b.queue_redraw()


func _inside(p: Vector2, z: Vector2) -> Vector2:
	return p.clamp(area.position, (area.end - z).max(area.position))


func _best(b: UiSlip, s: Dictionary, laid: Array[Rect2]) -> Array:
	var head: Vector2 = s.head
	var body: Rect2 = s.body
	var w := b.size.x
	var h := b.size.y
	var best := Vector2.ZERO
	var low := INF
	for up: float in [0.0, 10.0, 22.0, 36.0, 52.0, 70.0, 90.0]:
		for x: float in [head.x - w * 0.5, head.x - w * 0.25, head.x - w * 0.75, head.x - 14.0, head.x - w + 14.0, body.end.x + 7.0, body.position.x - w - 7.0]:
			for y: float in [head.y - h - 9.0 - up, head.y - h * 0.5 + 4.0 - up]:
				var p := _inside(Vector2(x, y), b.size)
				var c := cost(Rect2(p, b.size), s, laid)
				if c < low:
					low = c
					best = p
	return [best, low]


## How bad a place is: what it would hide, and how far it is from whoever is speaking.
func cost(r: Rect2, s: Dictionary, laid: Array[Rect2]) -> float:
	var c := 0.0
	var g := r.grow(2.0)
	for k: Array in keep:
		c += k[1] * g.intersection(k[0]).get_area()
	c += 6.0 * g.intersection(s.body).get_area()
	var head: Vector2 = s.head
	var from := UiSlip.edge_of(r, head)
	for o in laid:
		c += 12.0 * g.intersection(o).get_area()
		# A line through somebody else's words belongs to nobody.
		if crosses(from, head, o):
			c += 160.0
	var near := head.clamp(r.position, r.end)
	return c + head.distance_to(near) * 1.8 + absf(r.get_center().x - head.x) * 0.12


static func crosses(a: Vector2, b: Vector2, r: Rect2) -> bool:
	if r.has_point(a) or r.has_point(b):
		return true
	var c := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	for i in 4:
		if Geometry2D.segment_intersects_segment(a, b, c[i], c[(i + 1) % 4]) != null:
			return true
	return false
