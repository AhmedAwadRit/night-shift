extends Node3D
# The small things the player has put up: on the wall behind the till, on the counter, in the window. Each place has
# one; what was there before goes away for as long. Models: assets/models/decor/<id>.glb, standing or hanging where the
# thing they replace did. Names that mean something in them:
#   glow_…              lit by itself, and out when the power is
#   hand_second         turns once a minute
#   peeks               comes out on the hour, for a few seconds
#   figures             a dark pane on which the time is written out. Such a clock has no use for hands

const Models := preload("res://view/room/models.gd")
const Shell := preload("res://view/room/shell.gd")
const Fittings := preload("res://view/room/fittings.gd")
## Where there is nothing to replace. The counter's is seen from its middle.
const ON_COUNTER := Vector3(-0.27, 1.0, 1.52)
const IN_WINDOW := Vector3(6.05, 1.55, 0.02)

var _by: Dictionary[String, Node3D] = {}
var _ids: Dictionary[String, String] = {}
var _for: Node3D
var _second: Node3D
var _peeks: Node3D
var _figures: ShaderMaterial
var _written := ""
var _t := 0.0
var _out := 0.0


## Show what this save has up. `counter` is the counter's own node.
func set_out(save: Save, shell: Shell, counter: Node3D, stage: Stage) -> void:
	if shell != _for:
		# Another building: everything hangs on walls that are no longer there.
		for h: String in _by.keys():
			_drop(h)
		_for = shell
	for h: String in Data.HOOKS:
		var id: String = save.hung.get(h, "")
		if h == "light" or h.begins_with("poster_") and int(h) < save.backbar.size():
			id = ""
		if _ids.get(h, "") == id:
			continue
		_drop(h)
		_bare(shell, h, id != "")
		if not id or not Models.has("decor", id):
			continue
		var n := Models.get_one("decor", id)
		var was := Models.part(shell, h)
		if was:
			shell.add_child(n)
			n.transform = Models.within(was, shell)
		elif h == "counter" and counter:
			counter.add_child(n)
			n.position = ON_COUNTER
		else:
			add_child(n)
			n.position = IN_WINDOW
		_by[h] = n
		_ids[h] = id
		stage.wire(n)
		if h == "clock":
			_second = Models.part(n, "hand_second")
			_peeks = Models.part(n, "peeks")
			var pane := Models.part(n, "figures") as MeshInstance3D
			if pane:
				_figures = pane.get_active_material(0).duplicate()
				pane.material_override = _figures
				_written = ""
				for hand in HANDS:
					Models.part(shell, hand).visible = false


const HANDS := ["clock_hour", "clock_minute"]


## What was there when you came.
func _bare(shell: Shell, hook: String, away: bool) -> void:
	var was := Models.part(shell, "clock_body" if hook == "clock" else hook)
	if was and (hook == "clock" or hook.begins_with("poster_")):
		was.visible = not away
	if hook == "clock":
		for hand in HANDS:
			var h := Models.part(shell, hand)
			if h:
				h.visible = true


func _drop(h: String) -> void:
	if _by.has(h) and is_instance_valid(_by[h]):
		_by[h].queue_free()
	_by.erase(h)
	_ids.erase(h)
	if h == "clock":
		_second = null
		_peeks = null
		_figures = null


func at(hook: String) -> Node3D:
	return _by.get(hook)


## `minutes` since midnight, as on the clock.
func tick(dt: float, minutes: float) -> void:
	_t += dt
	if is_instance_valid(_second):
		# It waits at the top until the minute has really gone by, as in every station.
		_second.rotation.z = -minf(1.0, fposmod(_t, 60.0) / 57.5) * TAU
	if _figures:
		_write("%02d:%02d" % [int(minutes / 60.0) % 24, int(minutes) % 60])
	if is_instance_valid(_peeks):
		_out = move_toward(_out, 1.0 if fposmod(minutes, 60.0) < 9.0 else 0.0, dt * 2.5)
		_peeks.position.z = lerpf(-0.06, 0.1, smoothstep(0.0, 1.0, _out))


## Three dots by five to a figure, as on the till.
func _write(time: String) -> void:
	if time == _written:
		return
	_written = time
	var im := Image.create_empty(24, 7, false, Image.FORMAT_RGB8)
	im.fill(Color("#0c0f10"))
	var x := 2
	for ch in time:
		if ch == ":":
			im.set_pixel(x, 2, Color("#e9dcc0"))
			im.set_pixel(x, 4, Color("#e9dcc0"))
			x += 3
			continue
		for b in 15:
			if Fittings.FIGURES[ch] >> (14 - b) & 1:
				im.set_pixel(x + b % 3, 1 + b / 3, Color("#e9dcc0"))
		x += 4 if x != 6 else 5
	var t := ImageTexture.create_from_image(im)
	_figures.set_shader_parameter("albedo_texture", t)
	_figures.set_shader_parameter("emission_texture", t)
