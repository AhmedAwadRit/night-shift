extends RefCounted
# The mixing desk: which bus runs into which, what hangs on each, and the sliders.
#
#   Master                    the last limiter, and the master slider
#   ├ World                   goes behind a wall while something lies on top of the shop
#   │ ├ Music      ← Radio               slider on Music; the little speaker and all ducking on Radio
#   │ ├ Ambience   ← Air, Rain, Outside  machines indoors; rain on the road; the rest of the night
#   │ ├ Effects    ← Floor, Street       what happens in the shop, with its echo; what happens outdoors
#   │ └ Voices
#   └ Interface               menus. Never muffled
#
# Sliders sit on the named category buses and nothing else ever touches those, so ducking can
# not lose anybody's settings. What the door and the glass do sits on the buses that feed them.

const TREE := [
	["World", "Master"], ["Interface", "Master"],
	["Music", "World"], ["Ambience", "World"], ["Effects", "World"], ["Voices", "World"],
	["Radio", "Music"],
	["Air", "Ambience"], ["Rain", "Ambience"], ["Outside", "Ambience"],
	["Floor", "Effects"], ["Street", "Effects"],
]
const SLIDERS := {
	"master": "Master", "music": "Music", "ambience": "Ambience",
	"effects": "Effects", "voices": "Voices", "interface": "Interface",
}
## The settings sheet and the browser version call it this.
const ALIAS := {"sfx": "effects"}
## The browser version's own settings to begin with.
const DEFAULTS := {"master": 0.8, "music": 0.7, "ambience": 0.7, "effects": 0.9, "voices": 0.8, "interface": 0.8}
## The browser's limiter turned everything up by this much, and the whole mix was made on top of it.
const MAKE_UP := 3.9
const CEILING := -1.5
const OPEN := 20500.0
## The radio's speaker for each amount of tin: shelves fitted to the original's own filters by
## audio/make/speaker.py.
const SPEAKER := "res://audio/data/speaker.json"

var volumes := DEFAULTS.duplicate()

var _at := {}
var _wall := AudioEffectLowPassFilter.new()
var _glass := AudioEffectLowPassFilter.new()
var _yard := AudioEffectLowPassFilter.new()
var _kerb := AudioEffectLowPassFilter.new()
var _in_air := AudioEffectLowPassFilter.new()
var _in_floor := AudioEffectLowPassFilter.new()
var _tin_low: Array[AudioEffectFilter] = [AudioEffectLowShelfFilter.new(), AudioEffectLowShelfFilter.new()]
var _tin_high: Array[AudioEffectFilter] = [AudioEffectHighShelfFilter.new(), AudioEffectHighShelfFilter.new()]
var _tin_gain := AudioEffectAmplify.new()
var _speakers := {}
var _paused := 0.0
var _pause_to := 0.0


func _init() -> void:
	AudioServer.set_bus_name(0, "Master")
	for b: Array in TREE:
		var i := AudioServer.get_bus_index(b[0])
		if i < 0:
			i = AudioServer.bus_count
			AudioServer.add_bus(i)
			AudioServer.set_bus_name(i, b[0])
		while AudioServer.get_bus_effect_count(i):
			AudioServer.remove_bus_effect(i, 0)
		AudioServer.set_bus_send(i, b[1])
		_at[b[0]] = i
	_at.Master = 0
	while AudioServer.get_bus_effect_count(0):
		AudioServer.remove_bus_effect(0, 0)

	var last := AudioEffectHardLimiter.new()
	last.pre_gain_db = MAKE_UP
	last.ceiling_db = CEILING
	last.release = 0.14
	AudioServer.add_bus_effect(0, last)

	for f: AudioEffectLowPassFilter in [_wall, _glass, _yard, _kerb, _in_air, _in_floor]:
		f.cutoff_hz = OPEN
		f.resonance = 0.7
	AudioServer.add_bus_effect(_at.World, _wall)
	AudioServer.add_bus_effect(_at.Rain, _glass)
	AudioServer.add_bus_effect(_at.Outside, _yard)
	AudioServer.add_bus_effect(_at.Street, _kerb)
	AudioServer.add_bus_effect(_at.Air, _in_air)
	for f: AudioEffect in _tin_low + _tin_high:
		AudioServer.add_bus_effect(_at.Radio, f)
	AudioServer.add_bus_effect(_at.Radio, _tin_gain)
	AudioServer.add_bus_effect(_at.Radio, _echo(0.05))
	AudioServer.add_bus_effect(_at.Floor, _in_floor)
	AudioServer.add_bus_effect(_at.Floor, _echo(0.09))
	AudioServer.add_bus_effect(_at.Voices, _echo(0.07))
	_speakers = JSON.parse_string(FileAccess.get_file_as_string(SPEAKER))
	tin(0.0)
	doors(0.0, 0.0)
	set_volumes({})


## The shop's own echo. This size and damping dies away as fast as the original's room did.
static func _echo(wet: float) -> AudioEffectReverb:
	var r := AudioEffectReverb.new()
	r.room_size = 0.1
	r.damping = 0.5
	r.predelay_msec = 20.0
	r.predelay_feedback = 0.0
	r.spread = 1.0
	r.dry = 1.0
	r.wet = wet
	return r


## Sliders from 0 to 1, any of: master music ambience effects voices interface.
func set_volumes(v: Dictionary) -> void:
	for q: String in v:
		var k: String = ALIAS.get(q, q)
		if SLIDERS.has(k):
			volumes[k] = clampf(v[q], 0.0, 1.0)
	for k: String in SLIDERS:
		var i: int = _at[SLIDERS[k]]
		var x: float = volumes[k]
		AudioServer.set_bus_mute(i, x <= 0.0)
		AudioServer.set_bus_volume_linear(i, x * x)


## How loud one of the inner buses is, 1 as it was made. Not for the sliders' own.
func level(bus: String, v: float) -> void:
	AudioServer.set_bus_volume_linear(_at[bus], maxf(v, 0.0))


## How much of the radio goes through its little speaker: 0 open air, 1 all of it. Takes the
## nearest amount there is a speaker for.
func tin(k: float) -> void:
	var best := ""
	for s: String in _speakers:
		if best == "" or absf(float(s) - k) < absf(float(best) - k):
			best = s
	var on := k > 0.05
	for i in 5:
		AudioServer.set_bus_effect_enabled(_at.Radio, i, on)
	if not on:
		return
	var d: Dictionary = _speakers[best]
	for i in 2:
		_set_shelf(_tin_low[i], d.low[i])
		_set_shelf(_tin_high[i], d.high[i])
	_tin_gain.volume_db = d.db


static func _set_shelf(f: AudioEffectFilter, v: Array) -> void:
	f.cutoff_hz = v[0]
	f.gain = v[1]
	f.resonance = v[2]


## How much of the street comes in (0 door shut, 0.55 door open, 1 out there), and whether the
## one listening is out there themself. Shut glass leaves only the low half of the rain. As the
## door slides, the top of it comes in: fitted to the browser version's two layers of rain.
func doors(open: float, out: float) -> void:
	_glass.cutoff_hz = 620.0 * pow(10.7, open / 0.55) if open < 0.55 else lerpf(6634.0, 8400.0, (open - 0.55) / 0.45)
	_yard.cutoff_hz = 1700.0 + open * open * 17000.0
	_kerb.cutoff_hz = 2300.0 + open * open * 17000.0
	level("Outside", 0.8 + 0.2 * open)
	level("Street", 0.8 + 0.2 * open)
	_in_air.cutoff_hz = lerpf(OPEN, 1400.0, out)
	_in_floor.cutoff_hz = lerpf(OPEN, 3000.0, out)
	level("Air", lerpf(1.0, 0.35, out))


## Something lies on top of the shop: everything in it goes behind a wall.
func pause(on: bool, now := false) -> void:
	_pause_to = 1.0 if on else 0.0
	if now:
		_paused = _pause_to
		_wall_now()


func tick(dt: float) -> void:
	if _paused == _pause_to:
		return
	_paused = move_toward(lerpf(_pause_to, _paused, exp(-dt / (0.06 if _pause_to else 0.12))), _pause_to, dt * 0.05)
	_wall_now()


func _wall_now() -> void:
	_wall.cutoff_hz = OPEN * pow(620.0 / OPEN, _paused)
	level("World", lerpf(1.0, 0.6, _paused))
