class_name UiBoard
extends Control
## The bus board, hung in the top left corner where the passengers can read it too: the bus, where it goes, how long
## in large figures, and the same time as a row of lamps. In the last ten seconds the figures turn inside out.

const AMBER := Color("#ffb21e")
const EDGE := Vector2(7, 7)

var lamps := UiLamps.new(120, 20)
var _was := ""
var _glad := 0.0


static func red() -> Color:
	return Color("#ff4a2a")


static func green() -> Color:
	return Color("#6dff8f") if not Ui.colours else Color("#7fd0ff")


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	add_child(lamps)


func _ready() -> void:
	refit()


func refit() -> void:
	lamps.fit()
	lamps.position = EDGE
	size = (lamps.size + EDGE * 2.0).ceil()
	custom_minimum_size = size
	queue_redraw()


func _draw() -> void:
	for x: float in [22.0, size.x - 26.0]:
		Ui.tile(self, "hanger", Rect2(x, -position.y, 4, position.y + 3))
	Ui.nine(self, "case_board", Rect2(Vector2.ZERO, size))


## What the board says at this moment: {left, right, place, clock, fill, tint, who, late}.
static func read(n: Night) -> Dictionary:
	var b := n.bus
	var plan := n.planned_bus
	var o := {"left": "", "right": "", "place": "", "clock": "", "fill": 0.0, "tint": AMBER, "who": [], "late": false}
	if n.phase == "prep":
		o.left = "CLOSED"
		o.place = "OPENS WHEN YOU DO"
	elif n.phase == "dawn":
		o.left = "LAST BUS GONE"
		o.place = "CLOSING"
		o.fill = maxf(0.0, n.dawn / Night.DAWN)
	elif n.phase == "last":
		o.left = "NOT IN SERVICE"
		o.fill = 1.0
	elif n.phase == "over" or not plan:
		o.left = "NO SERVICE"
	else:
		o.left = plan.route.no
		o.place = plan.route.name
		if b.phase == "away" or b.phase == "coming":
			o.right = "DUE"
			o.clock = Ui.minutes(b.wait + Night.BUS.coming if b.phase == "away" else Night.BUS.coming - b.t)
			if Shop.has(n.save, "pigeons"):
				o.who = plan.pax.map(func(p: Routes.Passenger) -> String: return p.species)
		else:
			var t := maxf(0.0, b.left)
			var going := b.phase != "open" or t <= 0.0
			o.right = "LEAVING" if going else "LEAVES"
			if not going:
				o.clock = Ui.minutes(t)
				o.fill = t / b.dwell
				if t < 10.0:
					o.tint = red()
					o.late = true
				elif t / b.dwell > 0.5:
					o.tint = green()
	return o


## The bus waits a little longer: the figures turn green for a moment.
func glad() -> void:
	_glad = 1.4


func _process(dt: float) -> void:
	_glad = maxf(0.0, _glad - dt)


## Two lines of its own, when no bus is due.
func lines(a: String, b: String, now := false) -> void:
	if a + "|" + b == _was:
		return
	_was = a + "|" + b
	lamps.clear()
	lamps.write(a, 1, 1, AMBER)
	lamps.write(b, 1, 10, AMBER)
	lamps.turn(now)


func refresh(n: Night, now := false) -> void:
	var o := read(n)
	if _glad > 0.0 and o.right == "LEAVES":
		o.tint = green()
		o.late = false
	# Twice a second it changes over, or stays inside out for anybody who asked for no blinking.
	var inside_out: bool = o.late and (not Ui.motion or floori(n.bus.left * 2.0) % 2 == 0)
	var lit := roundi(o.fill * 118.0)
	var key := "%s|%s|%s|%s|%d|%s|%d|%s" % [o.left, o.right, o.place, o.clock, lit, o.tint, o.who.size(), inside_out]
	if key == _was:
		return
	_was = key
	var l := lamps
	l.clear()
	var x := l.write(o.left, 1, 1, o.tint if o.late else AMBER)
	if o.right:
		# With faces behind it there is only just room.
		x = l.write(o.right, x + (2 if o.who else 4), 1, o.tint if o.late or o.right == "LEAVING" else AMBER)
	if o.place:
		l.write(o.place, 1, 10, o.tint if o.late else AMBER)
	if o.clock:
		l.write_big(o.clock, 119 - UiLamps.big_wide(o.clock), 2, o.tint)
	var at := x + 3
	for s: String in o.who:
		l.who(s, at, 1)
		at += 8
	if inside_out:
		var from := 117 - UiLamps.big_wide(o.clock)
		l.invert(from, 0, 120 - from, 17, o.tint)
	if lit:
		l.bar(1, 18, lit, 2, o.tint)
	l.turn(now)
