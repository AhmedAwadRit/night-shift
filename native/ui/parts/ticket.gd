class_name UiTicket
extends BaseButton
## A price ticket: every button in the game. It can carry a key, a picture, words, a smaller second line and a price.
## Under your hand it is pulled up and edged in orange; what cannot be done is grey, struck through, and says why.

@export var text := "":
	set(v):
		text = v
		_new()
## Second line, smaller.
@export var under := "":
	set(v):
		under = v
		_new()
## At the right-hand end.
@export var price := "":
	set(v):
		price = v
		_new()
## An action whose key is printed on it.
@export var key := "":
	set(v):
		key = v
		_new()
## A drawn piece by name, or a texture.
var picture: Variant = null:
	set(v):
		picture = v
		_new()
## ticket, go (the way on), need, mint or red.
@export var look := "ticket":
	set(v):
		look = v
		queue_redraw()
@export var role := "label":
	set(v):
		role = v
		_new()
## 0 left, 1 middle.
@export var align := 0
## How much of its foot is hidden in a rail.
var foot := 0.0
## Stays in when pressed, as tabs and choices do.
var stays := false
## What pressing it sounds like, or nothing if whatever comes of it makes a sound of its own.
var sound := "ui_press"
## How far it still has to come up out of its rail.
var rise := 0.0:
	set(v):
		rise = v
		queue_redraw()
## Never narrower than this.
var least := 0.0:
	set(v):
		least = v
		_new()
var _press := 0.0


func _init(words := "", then := Callable()) -> void:
	text = words
	focus_mode = FOCUS_ALL
	Ui.press(self)
	pressed.connect(func() -> void:
		if sound:
			Ui.cue(sound))
	if then.is_valid():
		pressed.connect(then)


func _ready() -> void:
	mouse_entered.connect(func() -> void:
		if not disabled and focus_mode == FOCUS_ALL and not has_focus():
			grab_focus()
			Ui.cue("ui_move"))
	focus_entered.connect(queue_redraw)
	focus_exited.connect(queue_redraw)
	mouse_exited.connect(queue_redraw)
	button_down.connect(queue_redraw)
	button_up.connect(queue_redraw)
	toggled.connect(func(_on: bool) -> void: queue_redraw())


func _new() -> void:
	Ui.say(self, " ".join([text, price]).strip_edges(), under)
	update_minimum_size()
	queue_redraw()


## Pressed by a key or a pad.
func push() -> void:
	if disabled:
		Ui.cue("ui_no")
		return
	_press = 0.08
	queue_redraw()
	if toggle_mode and not (button_group and button_pressed):
		button_pressed = not button_pressed
	pressed.emit()


func _process(dt: float) -> void:
	if _press > 0.0:
		_press -= dt
		if _press <= 0.0:
			queue_redraw()


func named(id: String) -> UiTicket:
	set_meta("spot", id)
	return self


## Pushed up out of the rail, where there was none before.
func come_up() -> void:
	visible = true
	rise = 0.0
	if Ui.motion and is_inside_tree():
		create_tween().tween_method(func(k: float) -> void: rise = floorf(30.0 * (1.0 - ceilf(k * 4.0) / 4.0)), 0.0, 1.0, 0.13)


func _parts() -> Dictionary:
	var f := Ui.face(role)
	var cap := UiKeys.cap(key) if key else {}
	var pic := Vector2.ZERO
	if picture is String and picture:
		pic = Ui.size_of(picture)
	elif picture is Texture2D:
		pic = (picture as Texture2D).get_size()
	var w := maxf(f.wide(text), Ui.face("tiny").wide(under) if under else 0.0)
	return {"face": f, "cap": cap, "pic": pic, "words": w, "price": f.wide(price) if price else 0.0}


func _get_minimum_size() -> Vector2:
	var p := _parts()
	var w: float = 12.0 + p.words
	if p.cap:
		w += UiKeys.wide(p.cap) + (4.0 if text else 0.0)
	if p.pic.x:
		w += p.pic.x + (4.0 if text else 0.0)
	if price:
		w += p.price + 8.0
	var h: float = p.face.cap + 10.0
	if under:
		h += Ui.face("tiny").line
	h = maxf(h, maxf(p.pic.y + 5.0, 21.0 if p.cap else 0.0))
	return Vector2(maxf(ceilf(w), least), ceilf(h) + foot)


func _draw() -> void:
	if rise:
		draw_set_transform(Vector2(0, rise))
	var p := _parts()
	var mine := has_focus() or (is_hovered() and not disabled)
	var down := _press > 0.0 or (button_pressed and not toggle_mode) or is_pressed() and not toggle_mode
	var stuck := toggle_mode and button_pressed
	var y := 0.0
	if down:
		y = 1.0
	elif mine and not disabled:
		y = -2.0
	elif foot and not stuck and toggle_mode:
		y = 2.0
	var box := Rect2(0, y, size.x, size.y - minf(0.0, y) - maxf(0.0, y))
	if not foot:
		box.size.y = size.y
	var face := look
	var ink := Ui.TEXT
	var soft := Ui.SOFT
	if disabled:
		face = "ticket_off"
		ink = Color("#2d2a20")
		soft = Color("#3f3b2e")
	elif look == "ticket" and stuck:
		face = "ticket_mint"
	elif look == "ticket" and toggle_mode and not stuck:
		face = "ticket_behind"
	elif look != "ticket":
		face = "ticket_" + look
	if look == "red" and not disabled:
		ink = Ui.LIGHT
		soft = Ui.LIGHT
	if down and look == "ticket" and not disabled and not stuck:
		face = "ticket_down"
	Ui.nine(self, face, box)
	if mine and not disabled:
		_edge(box, Ui.ORANGE if look != "go" else Ui.LIGHT)
	elif mine:
		_edge(box, Color("#c0b8a0"))
	var room := box.size.y - foot + minf(0.0, y)
	var x := 6.0
	var free: float = p.words
	if p.cap:
		free += UiKeys.wide(p.cap) + (4.0 if text else 0.0)
	if p.pic.x:
		free += p.pic.x + (4.0 if text else 0.0)
	if align == 1 and not price:
		x = floorf((size.x - free) / 2.0)
	var mid := box.position.y + room / 2.0
	if p.cap:
		x += UiKeys.draw(self, p.cap, Vector2(x, floorf(mid - 8.0)), "off" if disabled else "") + 4.0
	if p.pic.x:
		# The small signs are drawn white, to take the colour of the words beside them.
		var tint := ink if picture is String and ((picture as String).begins_with("small_") or picture == "eye") else Color.WHITE
		Ui.stand(self, picture, Rect2(Vector2(x, floorf(mid - p.pic.y / 2.0)), p.pic), Color(0.55, 0.55, 0.5, 0.8) if disabled else tint)
		x += p.pic.x + 4.0
	var f: Ui.Face = p.face
	var high := float(f.cap)
	if under:
		high += Ui.face("tiny").line
	var top := floorf(mid - high / 2.0)
	var room_x: float = size.x - x - 6.0 - (p.price + 8.0 if price else 0.0)
	Ui.text(self, role, Vector2(x, top), Ui.fit(role, text, room_x + 1.0), ink)
	if under:
		Ui.text(self, "tiny", Vector2(x, top + f.cap + Ui.face("tiny").line - Ui.face("tiny").cap), Ui.fit("tiny", under, room_x + 1.0), soft)
	if price:
		Ui.text(self, role, Vector2(0, floorf(mid - f.cap / 2.0)), price, ink, 2, size.x - 6.0)
	if disabled and text:
		draw_rect(Rect2(x - 1.0, top + floorf(f.cap / 2.0), minf(p.words, room_x) + 2.0, 1), ink)


## The orange edge, two wide, just outside.
func _edge(box: Rect2, c: Color) -> void:
	var b := box.grow(1.0)
	draw_rect(Rect2(b.position.x + 1, b.position.y, b.size.x - 2, 2), c)
	draw_rect(Rect2(b.position.x + 1, b.end.y - 2, b.size.x - 2, 2), c)
	draw_rect(Rect2(b.position.x, b.position.y + 1, 2, b.size.y - 2), c)
	draw_rect(Rect2(b.end.x - 2, b.position.y + 1, 2, b.size.y - 2), c)
