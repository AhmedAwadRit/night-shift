extends Node3D
# Every light in the game. The stage owns one of these; nothing else makes lights.
#
# All of them are spotlights and plain round lamps: area lights cost five times as much for
# the same picture (docs/native/REFERENCE_BOARD.md). The tubes throw real shadows, and
# through the shopfront they throw the window frames onto the wet pavement by themselves.
# What only the floor shows casts no shadow anybody can see, so a shadow never tells on
# anyone; and the mirror has no shadow maps, so a moth is never in the shade of its own
# parka. Docs: docs/native/LIGHTING_SPECIFICATION.md

const Bounce := preload("res://view/stage/bounce.gd")
# Who sees what, as in stage.gd.
const LIT := 1 | 2      # the shop and everybody's coat
const TRUTH := 4        # what only the floor shows
const CASTERS := 0xFFFFF & ~TRUTH
const SOMEBODY := 32    # whoever looks the same above and below, besides the 1 they have
const HERO := 8         # the clerk, besides whatever else the clerk is

const TUBE := Color("#d9f5e2")
const TUBE_Y := 3.05
const TUBE_LONG := 1.5
const TUBE_POWER := 2.6
const TUBE_REACH := 7.5
const TUBE_FALL := 1.0
const TUBE_WIDE := 79.0     # half the cone, degrees
const TUBE_SOFT := 0.7      # how the cone fades towards its rim
const SHADOW := 0.85        # how much of a lamp's light its shadow takes away. Never all of it:
                            # white paper in the shade of a shelf has to stay white paper
const SODIUM := Color("#ffa040")
const BUS := Color("#ffd08a")

## Small lights that belong to fittings: colour, strength, reach, height above the origin,
## how far in front, and how much they waver.
const KINDS := {
	fridge = {colour = Color("#aadcff"), power = 0.85, reach = 2.6, up = 1.42, ahead = 0.24},
	counter = {colour = Color("#ffc27a"), power = 0.3, reach = 1.3, up = 0.8, ahead = 0.28},
	freezer = {colour = Color("#a8dcff"), power = 0.4, reach = 1.8, up = 0.85, ahead = 0.0},
	coffee = {colour = Color("#ffb45e"), power = 0.32, reach = 1.5, up = 1.15, ahead = 0.4},
	grill = {colour = Color("#ff8a3c"), power = 0.5, reach = 1.6, up = 1.25, ahead = 0.25},
	till = {colour = Color("#ffbe6a"), power = 0.2, reach = 1.1, up = 0.3, ahead = -0.2},
	lamp = {colour = Color("#ffcf87"), power = 1.7, reach = 3.6, up = 1.32, ahead = 0.0, shadow = true},
	aquarium = {colour = Color("#7fe3ff"), power = 0.6, reach = 2.2, up = 1.1, ahead = 0.3, waver = 0.12},
	jukebox = {colour = Color("#ff9ad0"), power = 0.5, reach = 2.0, up = 0.8, ahead = 0.45, waver = 0.2},
	claw = {colour = Color("#fff0c8"), power = 0.5, reach = 2.0, up = 1.2, ahead = 0.4},
	photobooth = {colour = Color("#fff2d8"), power = 0.45, reach = 1.8, up = 1.6, ahead = 0.45},
	heater = {colour = Color("#ff7a30"), power = 0.45, reach = 1.6, up = 0.35, ahead = 0.35, waver = 0.08},
}

## How bright each tube is, 0 to 1. Up to six.
var levels := PackedFloat32Array([1, 1, 1, 1, 1, 1])
var power := 1.0
var dawn := 0.0
var bus_at := 4.1
var bus_lit := 0.0
var head_lit := 0.0
var spots: Array[Vector2] = []
## How bright each street lamp is this moment, and the shop as a whole, 0 to 1.
var street := PackedFloat32Array([1, 1, 1])
var shop := 1.0

var _tubes: Array[SpotLight3D] = []
## What the player has screwed in. White: what was there.
var tint := Color.WHITE : set = _set_tint
var _street: Array[SpotLight3D] = []
var _head := SpotLight3D.new()
var _sun := DirectionalLight3D.new()
var _truth := DirectionalLight3D.new()
var _desk: Array[OmniLight3D] = []
var _hero := OmniLight3D.new()
## The green box over the stockroom door. It runs on a battery and is all the shop has in a power cut.
var _way_out := OmniLight3D.new()
var _hero_on: Node3D
var _small: Array[Dictionary] = []
var _wires: Array = []
var _wired_at := 1.0
var _t := 0.0
var _shadows := 2

## Two small lamps over the staff side of the counter: faces, shoulders and the wall behind.
const DESK := [Vector3(0.72, 2.3, 1.9), Vector3(0.72, 2.3, 4.4)]
const DESK_COLOUR := Color("#ffeccc")

## Where the street lamps' heads are.
const HEADS := [Vector3(-3.2, 4.6, -3.6), Vector3(13.2, 4.6, -3.6), Vector3(4.6, 4.6, -9.5)]


func _init() -> void:
	name = "Lamps"
	for i in HEADS.size():
		var s := SpotLight3D.new()
		s.light_color = SODIUM
		s.position = HEADS[i]
		s.rotation_degrees = Vector3(-90, 0, 0)
		s.spot_range = 8.0
		s.spot_angle = 58.0
		s.spot_angle_attenuation = 1.2
		s.spot_attenuation = 1.0
		s.light_energy = 7.0 if i < 2 else 5.0
		s.shadow_enabled = i < 2
		s.shadow_opacity = SHADOW
		s.shadow_caster_mask = CASTERS
		s.shadow_blur = 1.5
		add_child(s)
		_street.append(s)
	for at: Vector3 in DESK:
		var d := OmniLight3D.new()
		d.light_color = DESK_COLOUR
		d.position = at
		d.omni_range = 2.7
		d.omni_attenuation = 1.0
		add_child(d)
		_desk.append(d)
	_hero.light_color = Color("#fff0da")
	_hero.omni_range = 2.4
	_hero.omni_attenuation = 0.8
	_hero.light_cull_mask = HERO
	_hero.visible = false
	add_child(_hero)
	_way_out.light_color = Color("#8dffc4")
	_way_out.omni_range = 7.5
	_way_out.omni_attenuation = 0.9
	_way_out.visible = false
	add_child(_way_out)
	_head.light_color = Color("#ffeac0")
	_head.spot_range = 11.0
	_head.spot_angle = 24.0
	_head.spot_attenuation = 1.0
	_head.rotation_degrees = Vector3(-7, -90, 0)
	add_child(_head)
	_sun.light_color = Color("#ff9a4a")
	_sun.shadow_enabled = true
	_sun.shadow_opacity = SHADOW
	_sun.shadow_caster_mask = CASTERS
	_sun.light_cull_mask = LIT
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	_sun.directional_shadow_max_distance = 40.0
	_sun.shadow_blur = 0.6
	_sun.look_at_from_position(Vector3(0.5, 0.33, -0.84), Vector3.ZERO)
	_sun.visible = false
	add_child(_sun)
	# What the floor shows is seen from below, where tubes do not reach. This is its key. It never
	# changes: darkness hides people in the floor's own shader, by the rules' own sum.
	_truth.light_color = Color("#e4fff0")
	_truth.light_energy = 0.85
	_truth.light_cull_mask = TRUTH | SOMEBODY
	_truth.layers = TRUTH
	_truth.shadow_enabled = true
	_truth.shadow_caster_mask = TRUTH | SOMEBODY
	_truth.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	_truth.directional_shadow_max_distance = 40.0
	_truth.shadow_blur = 0.6
	_truth.look_at_from_position(Vector3(-0.35, 0.55, 1.0), Vector3.ZERO)
	add_child(_truth)


## Hang the tubes at these places.
func room(at_spots: Array[Vector2]) -> void:
	for l in _tubes:
		l.queue_free()
	_tubes.clear()
	spots = at_spots
	for at in spots:
		var a := _tube(at)
		a.shadow_caster_mask = CASTERS
		_tubes.append(a)
	shadows(_shadows)


func _tube(at: Vector2) -> SpotLight3D:
	var l := SpotLight3D.new()
	l.spot_range = TUBE_REACH
	l.spot_attenuation = TUBE_FALL
	l.spot_angle = TUBE_WIDE
	l.spot_angle_attenuation = TUBE_SOFT
	l.light_color = _tube_colour()
	l.light_specular = 0.5
	l.position = Vector3(at.x, TUBE_Y, at.y)
	l.rotation_degrees = Vector3(-90, 0, 0)
	l.shadow_opacity = SHADOW
	l.shadow_bias = 0.06
	l.shadow_normal_bias = 1.0
	l.shadow_blur = 1.4
	add_child(l)
	return l


## Never all the way: under any tube this is still that shop at night.
func _tube_colour() -> Color:
	return TUBE if tint == Color.WHITE else TUBE.lerp(tint, 0.72)


func _set_tint(c: Color) -> void:
	tint = c
	for l in _tubes:
		l.light_color = _tube_colour()


## Where the light over the stockroom door hangs.
func way_out(at: Vector3) -> void:
	_way_out.position = at


## A fitting's own light. `on` is the fitting's node: the light goes where it goes. It hangs
## at the model's `light_0`, `light_1` … if it has any, else where such a thing usually has it.
func small(kind: String, on: Node3D) -> Light3D:
	var k: Dictionary = KINDS[kind]
	var marks := on.find_children("light_*", "Node3D", true, false)
	var first: Light3D
	for i in maxi(1, marks.size()):
		var l := OmniLight3D.new()
		l.light_color = k.colour
		l.omni_range = k.reach
		l.omni_attenuation = k.get("fall", 1.3)
		l.shadow_enabled = k.get("shadow", false) and _shadows > 0
		l.shadow_caster_mask = CASTERS
		l.shadow_opacity = SHADOW
		l.shadow_bias = 0.05
		# Macs with Intel graphics draw the better kind wrong (godotengine/godot#68875).
		if OS.get_name() == "macOS":
			l.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID
		if marks:
			marks[i].add_child(l)
		else:
			l.position = Vector3(0, k.up, k.ahead)
			on.add_child(l)
		if l.shadow_enabled:
			# Its own shade lets the light through.
			for g: GeometryInstance3D in on.find_children("*", "GeometryInstance3D", true, false):
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_small.append({light = l, power = k.power, waver = k.get("waver", 0.0), kind = kind, level = 1.0})
		first = first if first else l
	return first


## The one the player follows carries a little light that falls on nobody else, so that a
## white shirt and an orange visor are the first thing you see wherever they are.
func hero(n: Node3D) -> void:
	_hero_on = n
	for v in n.find_children("*", "VisualInstance3D", true, false):
		if not v is Light3D:
			v.layers |= HERO


## Everything that glows under this node goes out when the power does.
func wire(n: Node) -> void:
	if n is GeometryInstance3D:
		_wires.append(n)
	for c in n.get_children():
		wire(c)


## Everything the bounced light has to know about lamps.
func for_bounce() -> Array:
	var out := []
	for i in spots.size():
		out.append({at = Vector3(spots[i].x, TUBE_Y, spots[i].y), half = TUBE_LONG / 2.0, reach = TUBE_REACH, fall = TUBE_FALL, into = i, strength = TUBE_POWER, wide = TUBE_WIDE, soft = TUBE_SOFT})
	for h: Vector3 in HEADS:
		out.append({at = h, half = 0.1, reach = 8.0, fall = 1.0, into = Bounce.NIGHT, strength = 2.2, wide = 58.0, soft = 1.2})
	return out


## 2 every shadow; 1 from every other tube and none from the street lamps; 0 none. Somebody who
## moves makes every lamp near them draw its shadows again, so what counts is how many do.
## The one that shows people in the floor keeps its own: they look the same at every level.
func shadows(level: int) -> void:
	_shadows = level
	var row := maxi(1, _tubes.size() / 2)
	for i in _tubes.size():
		_tubes[i].shadow_enabled = level > 1 or level == 1 and (i % row + i / row) % 2 == 0
	_sun.shadow_enabled = level > 0
	for i in 2:
		_street[i].shadow_enabled = level > 1


func tick(dt: float, bounce: Bounce) -> void:
	_t += dt
	var all := 0.0
	for i in _tubes.size():
		var k := levels[i] * power
		_tubes[i].light_energy = TUBE_POWER * k
		_tubes[i].visible = k > 0.003
		bounce.level[i] = k
		all += k / _tubes.size()
	for i in range(_tubes.size(), 6):
		bounce.level[i] = 0.0
	bounce.level[Bounce.GLOW] = power
	# In the dark one sees by what was always there: eyes get used to it, and the bus shines further in.
	var dark := 1.0 - power
	bounce.level[Bounce.NIGHT] = (1.0 - 0.6 * dawn) * (1.0 + 0.35 * dark)
	bounce.level[Bounce.DAWN] = 2.0 * dawn * dawn
	bounce.level[Bounce.BUS] = bus_lit * (1.0 + 2.6 * dark)
	_way_out.visible = dark > 0.003
	_way_out.light_energy = 1.5 * dark
	var lin := TUBE.srgb_to_linear()
	bounce.tint = lin
	for i in _street.size():
		# The first one has been about to go for years.
		var f := 1.0 if i > 0 or sin(_t * 2.1) + sin(_t * 5.3) * 0.6 < 1.45 else 0.35 + 0.65 * float(sin(_t * 61.0) > 0.0)
		street[i] = f * (1.0 - 0.85 * dawn) * power
		_street[i].light_energy = (7.0 if i < 2 else 5.0) * street[i]
	shop = all
	for d in _desk:
		d.light_energy = 0.55 * (0.25 * power + 0.75 * all)
		d.visible = power > 0.003
	_hero.visible = is_instance_valid(_hero_on)
	if _hero.visible:
		_hero.position = _hero_on.global_position + Vector3(-0.15, 2.0, 0.95)
		_hero.light_energy = 0.16 + 0.5 * all
	_head.position = Vector3(bus_at + 5.25, 0.75, -5.2)
	_head.light_energy = 9.0 * head_lit
	_head.visible = head_lit > 0.003
	_sun.light_energy = 2.4 * smoothstep(0.35, 1.0, dawn)
	_sun.visible = dawn > 0.35
	RenderingServer.global_shader_parameter_set("ns_lit", all)
	_small = _small.filter(func(s): return is_instance_valid(s.light))
	for s in _small:
		var w: float = 1.0 + s.waver * (sin(_t * 1.7) * 0.6 + sin(_t * 3.9 + 1.0) * 0.4)
		s.light.light_energy = s.power * s.level * w * power
	if absf(_wired_at - power) > 0.01:
		_wired_at = power
		_wires = _wires.filter(func(g): return is_instance_valid(g))
		for g in _wires:
			g.set_instance_shader_parameter("glow", power)
