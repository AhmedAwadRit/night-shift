extends RefCounted
## Somebody at the screen. Plays a night and everything between with keys and mouse, or with a pad: whatever this does
## arrives in the program as an event of the keyboard, the mouse or the controller, and in no other way.
## It knows what everybody wants, but it has to walk there, turn to it and press the button itself.

const ARROWS := {"up": KEY_W, "down": KEY_S, "left": KEY_A, "right": KEY_D}
const PAD := {"up": JOY_BUTTON_DPAD_UP, "down": JOY_BUTTON_DPAD_DOWN, "left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT}

## The kit of the test this is in.
var t: Object
## keys, mouse or pad.
var how := "keys"
## What has been done, for the summary.
var did := {}
## Wishes given up because nothing came of them.
var gave_up: Array[String] = []

var _down: Array[int] = []
var _stick := Vector2.ZERO
var _wish := {}
var _since := 0.0
var _next := 0.0
var _mopping := false
var _route: Array[Vector2] = []
var _mouse_held := false
var _tap := -1
## Which box to take once behind the curtain.
var fetch := ""


func _init(kit: Object) -> void:
	t = kit


func n() -> Night:
	return t.app.mode.night


func count(what: String) -> void:
	did[what] = did.get(what, 0) + 1


# ------------------------------------------------------------- hands

## Press and let go of whatever this action is on.
func press(action: String) -> void:
	count(action)
	if how == "pad":
		var b: String = UiKeys.bound[action][1][0]
		if b == "rt" or b == "lt":
			t.axis(JOY_AXIS_TRIGGER_RIGHT if b == "rt" else JOY_AXIS_TRIGGER_LEFT, 1.0)
			await t.frames(2)
			t.axis(JOY_AXIS_TRIGGER_RIGHT if b == "rt" else JOY_AXIS_TRIGGER_LEFT, 0.0)
		else:
			var code: JoyButton = UiKeys.PAD_BUTTONS.find_key(b)
			t.pad(code)
			await t.frames(2)
			t.pad(code, false)
	else:
		var k: Key = UiKeys.bound[action][0][0]
		t.key(k)
		await t.frames(2)
		t.key(k, false)


func _keys(want: Array[int]) -> void:
	for k in _down.duplicate():
		if not want.has(k):
			t.key(k, false)
			_down.erase(k)
	for k in want:
		if not _down.has(k):
			t.key(k)
			_down.append(k)


func let_go() -> void:
	_keys([])
	if how == "pad" and _mopping:
		t.pad(JOY_BUTTON_X, false)
	_mopping = false
	if _stick:
		_stick = Vector2.ZERO
		t.axis(JOY_AXIS_LEFT_X, 0.0)
		t.axis(JOY_AXIS_LEFT_Y, 0.0)
	if _mouse_held:
		_mouse_held = false
		t.mouse(Vector2.ZERO, false, MOUSE_BUTTON_RIGHT)


# ------------------------------------------------------------- a night

## Once a picture. False when the night is over.
func tick(real: float) -> bool:
	var app: App = t.app
	if app.mode.name != "night" or not app.mode.running() or app.changing:
		let_go()
		return app.mode.name == "night"
	if app.ui.stack.depth() > 0:
		let_go()
		return true
	_since += real
	_next -= real
	var c := n().clerk
	if n().frozen or c.filling:
		_steer(Vector2.ZERO)
		return true
	if not _wish or _done():
		if _next > 0.0:
			_steer(Vector2.ZERO)
			return true
		_wish = _decide()
		_since = 0.0
		_next = 0.15
		_tap = -1
	if _since > 14.0:
		gave_up.append("%s at %.1f %.1f, by %s" % [_says(_wish), c.x, c.z, how])
		_wish = {}
		_route.clear()
		return true
	if how == "mouse":
		_by_mouse()
	else:
		_by_hand()
	return true


## For whoever wonders why nothing happens.
func doing() -> String:
	var c := n().clerk
	return "%s, %s, by %s, at %.1f %.1f, %s, holding %s, a box of %d %s, %d given up: %s, waiting: %s" % [n().phase, _says(_wish), how, c.x, c.z, t.top(), c.hands, c.crate, c.box, gave_up.size(), gave_up.slice(-3),
		n().guests.filter(func(g: Guest) -> bool: return g.state == "waiting").map(func(g: Guest) -> String: return g.species + "/" + g.want().item)]


static func _says(w: Dictionary) -> String:
	if w.is_empty():
		return "nothing"
	if w.get("do") == "use":
		var a: Dictionary = w.target
		return "%s %s" % [a.kind, a.guest.species if a.kind == "guest" else a.ref.state.product if a.kind == "slot" else ""]
	return str(w.do)


func _decide() -> Dictionary:
	var c := n().clerk
	if n().phase == "prep":
		var job := _errand(0.99)
		return job if job else {"do": "use", "target": {"kind": "punch"}, "had": c.hands.size(), "crate": c.crate}
	var live := n().guests.filter(func(g: Guest) -> bool: return (g.state == "waiting" or g.state == "stranded") and not g.tale)
	for g: Guest in live:
		if g.ready:
			return {"do": "use", "target": {"kind": "guest", "guest": g}, "had": c.hands.size(), "ask": true}
	for g: Guest in live:
		var id: String = g.want().item
		if c.hands.has(id):
			if c.hands[-1] != id:
				return {"do": "cycle", "id": id}
			return {"do": "use", "target": {"kind": "guest", "guest": g}, "had": c.hands.size()}
	for g: Guest in live:
		var id: String = g.want().item
		var full: SlotRef = null
		var empty: SlotRef = null
		for r in n().slots:
			if r.state.product == id:
				empty = r
				if (r.state.qty > 0 or n().rules.by_hand and Shop.is_machine(r.kind)) and (not full or Vector2(r.x - c.x, r.z - c.z).length() < Vector2(full.x - c.x, full.z - c.z).length()):
					full = r
		if full:
			return {"do": "use", "target": {"kind": "slot", "ref": full}, "had": c.hands.size(), "crate": c.crate}
		if empty and not Shop.is_machine(empty.kind):
			if n().rules.finite:
				if c.crate and c.box != id:
					return _errand(0.99)
				if not c.crate:
					var left := n().boxes.filter(func(b: Variant) -> bool: return b.id == id and n()._on_top(b))
					if left:
						return {"do": "use", "target": {"kind": "box", "box": left[0]}, "had": c.hands.size(), "crate": c.crate}
					if not Stockroom.has(n().save, id):
						# There is none of it in the building.
						continue
					fetch = id
			if c.crate:
				return {"do": "use", "target": {"kind": "slot", "ref": empty}, "had": c.hands.size(), "crate": c.crate}
			return {"do": "use", "target": {"kind": "stock"}, "had": c.hands.size(), "crate": c.crate}
	var job := _errand(0.45)
	if job:
		return job
	if c.crate:
		return {"do": "use", "target": {"kind": "stock"}, "had": c.hands.size(), "crate": c.crate}
	_route.clear()
	for x: float in [2.6, 3.4, 4.2]:
		var col: Array[Vector2] = []
		for z: float in [1.0, 1.8, 2.6, 3.4, 4.2, 5.0, 5.8]:
			if n().nav.open(floori(x), floori(z), true) and n().grime.dirt_near(x, z, 0.4) > 0.1:
				col.append(Vector2(x, z))
		if x == 3.4:
			col.reverse()
		_route.append_array(col)
	if _route:
		return {"do": "mop"}
	if Vector2(c.x - 0.5, c.z - 3.3).length() > 0.7:
		return {"do": "walk", "to": Vector2(0.5, 3.3)}
	return {"do": "wait"}


## Something to carry from behind the curtain to a shelf, or nothing.
func _errand(under: float) -> Dictionary:
	var c := n().clerk
	var with := {"do": "use", "had": c.hands.size(), "crate": c.crate}
	if not n().rules.finite:
		return {}
	if c.crate:
		for r in n().slots:
			if r.state.product == c.box and r.state.qty < Shop.cap_of(n().save, r.kind) and n().frontage(r, c.x, c.z):
				return with.merged({"target": {"kind": "slot", "ref": r}})
		return with.merged({"target": {"kind": "stock"}})
	for b in n().boxes:
		if n()._on_top(b):
			return with.merged({"target": {"kind": "box", "box": b}})
	var best: SlotRef = null
	for r in n().slots:
		if r.state.product and not Shop.is_machine(r.kind) and Stockroom.has(n().save, r.state.product) and float(r.state.qty) / Shop.cap_of(n().save, r.kind) < under and (not best or r.state.qty < best.state.qty):
			best = r
	if not best:
		return {}
	fetch = best.state.product
	return with.merged({"target": {"kind": "stock"}})


func _done() -> bool:
	var c := n().clerk
	match _wish.do:
		"use":
			if _wish.target.kind == "punch":
				return n().phase != "prep"
			if _wish.target.kind == "guest":
				var g: Guest = _wish.target.guest
				if _wish.has("ask"):
					return not g.ready or g.state != "waiting"
				return not (g.state == "waiting" or g.state == "stranded") or c.hands.size() != _wish.had
			return c.hands.size() != _wish.had or c.crate != _wish.get("crate", c.crate)
		"cycle":
			return c.hands.is_empty() or c.hands[-1] == _wish.id
		"mop":
			return _route.is_empty() or n().guests.any(func(g: Guest) -> bool: return g.state == "waiting" and g.t > 3.0) and _since > 3.0
		"walk":
			return Vector2(c.x - _wish.to.x, c.z - _wish.to.y).length() < 0.6
	return _since > 0.6


func _matches(a: Variant) -> bool:
	if a == null or a.kind != _wish.target.kind:
		return false
	match a.kind:
		"guest":
			return a.guest == _wish.target.guest
		"box":
			return n()._on_top(a.box)
		"slot":
			return a.ref == _wish.target.ref or a.ref.state.product == _wish.target.ref.state.product and a.ref.state.qty > 0
	return true


## Where the feet have to be for it, as the rules would walk there.
func _feet_for(a: Dictionary) -> Vector2:
	var c := n().clerk
	var p: PackedFloat64Array = [0.6, Shop.stock_z(n().dm.d)]
	if a.kind == "punch":
		p = [0.62, n().punch_clock()[1]]
	elif a.kind == "guest":
		p = [0.52, a.guest.z] if a.guest.state == "waiting" else n()._beside(a.guest.x, a.guest.z)
	elif a.kind == "slot":
		p = n().frontage(a.ref, c.x, c.z)
	elif a.kind == "box":
		p = [a.box.x, a.box.z - 0.55] if a.box.z > n().dm.d - 0.6 else [a.box.x, a.box.z]
	if not p:
		return Vector2(c.x, c.z)
	p = n()._room_for(p[0], p[1])
	return Vector2(p[0], p[1])


# ------------------------------------------------------------- with keys or a pad

func _by_hand() -> void:
	match _wish.do:
		"use":
			if _matches(n().clerk.target):
				_steer(Vector2.ZERO)
				if _tap < 0:
					_tap = 12
					press("act")
				_tap -= 1
			else:
				_walk(_feet_for(_wish.target), false)
		"cycle":
			_steer(Vector2.ZERO)
			if _tap < 0:
				_tap = 12
				press("cycle")
			_tap -= 1
		"mop":
			if _route and _walk(_route[0], true):
				_route.pop_front()
		"walk":
			_walk(_wish.to, false)
		"wait":
			_steer(Vector2.ZERO)


## Along the way there, round the corners. True once there.
func _walk(to: Vector2, mop: bool) -> bool:
	var c := n().clerk
	var here := Vector2(c.x, c.z)
	if here.distance_to(to) < 0.24:
		_steer(Vector2.ZERO)
		return true
	var way: Variant = n().nav.find(c.x, c.z, to.x, to.y, true)
	var at := to
	if way:
		for p: PackedFloat64Array in way:
			at = Vector2(p[0], p[1])
			if here.distance_to(at) > 0.3:
				break
	_steer(at - here, mop)
	return false


## Which way in the shop, turned into what is pressed for it: the camera's yaw is where up is.
func _steer(d: Vector2, mop := false) -> void:
	var v := Vector2.ZERO
	if d.length() > 0.05:
		d = d.normalized()
		var yaw := deg_to_rad(t.app.world.stage._pose.yaw)
		v = Vector2(d.x * cos(yaw) - d.y * sin(yaw), -d.x * sin(yaw) - d.y * cos(yaw))
	if how == "pad":
		if v != _stick:
			_stick = v
			t.axis(JOY_AXIS_LEFT_X, v.x)
			t.axis(JOY_AXIS_LEFT_Y, -v.y)
		if mop != _mopping:
			_mopping = mop
			t.pad(JOY_BUTTON_X, mop)
		return
	var want: Array[int] = []
	if v.y > 0.38:
		want.append(ARROWS.up)
	if v.y < -0.38:
		want.append(ARROWS.down)
	if v.x < -0.38:
		want.append(ARROWS.left)
	if v.x > 0.38:
		want.append(ARROWS.right)
	if mop:
		want.append(KEY_SPACE)
	_keys(want)


# ------------------------------------------------------------- with the mouse

func _by_mouse() -> void:
	var w: World = t.app.world
	var c := n().clerk
	match _wish.do:
		"use":
			if _tap > 0:
				_tap -= 1
				return
			# On the way there already.
			if c.path or c.then != null:
				return
			var a: Dictionary = _wish.target
			var at := Vector2.ZERO
			if a.kind == "guest":
				at = w.on_screen(Vector3(a.guest.x, 1.0, a.guest.z))
			elif a.kind == "stock":
				at = w.on_screen(Vector3(0.1, 1.1, n().dm.d - 0.85))
			elif a.kind == "box":
				at = w.on_screen(Vector3(a.box.x, 0.25, a.box.z))
			elif a.kind == "punch":
				at = w.on_screen(Vector3(0.15, 1.2, n().punch_clock()[1]))
			else:
				at = w.on_screen(w.slot_place(a.ref))
			_tap = 20
			count("click")
			t.click(at)
		"cycle":
			if _tap < 0:
				_tap = 12
				press("cycle")
			_tap -= 1
		"mop":
			# The right button held: mop, and follow the pointer.
			if not _route:
				return
			var at := w.on_screen(Vector3(_route[0].x, 0, _route[0].y))
			if not _mouse_held:
				_mouse_held = true
				count("drag")
				t.move(at)
				t.mouse(at, true, MOUSE_BUTTON_RIGHT)
			t.move(at)
			if Vector2(c.x, c.z).distance_to(_route[0]) < 0.35:
				_route.pop_front()
			if not _route or _since > 13.0:
				let_go()
		"walk":
			if _tap <= 0 and not c.path:
				_tap = 30
				count("click")
				t.click(w.on_screen(Vector3(_wish.to.x, 0, _wish.to.y)))
			_tap -= 1
	if _wish.do != "mop" and _mouse_held:
		let_go()


# ------------------------------------------------------------- made by hand

## At the machine: the next thing that has to be done, and the button for it held as long as it takes.
func make(s: PrepScreen) -> void:
	if _tap > 0:
		_tap -= 1
		return
	var next := s.prep.next()
	if s._down:
		if not s.prep.held or next != s.prep.held:
			t.key(KEY_E, false)
			_tap = 4
	elif not next:
		pass
	elif s.at == next:
		t.key(KEY_E)
		_tap = 2
	else:
		press("right")
		_tap = 6
