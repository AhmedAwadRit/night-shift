class_name BodyManner
# How each one stands and moves, on top of the actions everybody shares. Plain numbers: change
# one, look at it with res://dev/anim.tscn, keep it or not. What is left out is as in PLAIN.
#
# Each of the eight regulars has a way to walk, a way to stand (`stands`) and one gesture (`own`)
# that nobody else has, so that they are known by it. It never says what they are: anybody might
# hold their belly or stand on one leg. What may be noticed about each before the floor shows it is
# in docs/native/CHARACTER_ROSTER.md, under "What gives it away". When and in what order the small
# things are done is up to habits.gd.

const PLAIN := {
	stoop = 0.0,      ## degrees the back is bent forward; the head comes back up to look ahead
	head = 0.0,       ## degrees the head hangs. Less than nothing: nose in the air
	shoulders = 0.0,  ## degrees they are drawn up
	ahead = 0.0,      ## degrees they lean into a walk, more or less than most (who do by about 12)
	swing = 1.0,      ## how far the arms swing, walking
	tall = 0.0,       ## 1 walks on straight legs, -1 with the knees well bent
	waddle = 0.0,     ## degrees tipped over whichever foot has the weight, walking
	sway = 0.0,       ## degrees of slow swaying, standing
	bounce = 1.0,     ## up and down in the walk
	stride = 1.0,     ## length of a step against how often. Less than 1 is short and quick
	tempo = 1.0,      ## how fast everything but walking goes
	wide = 0.0,       ## how much further apart the feet are kept
	arms = 0.0,       ## degrees the arms are held off the body
	gaze = 0.0,       ## degrees they look up, standing with nothing to look at
	notch = 0.0,      ## the head turns in jumps of this many degrees, and is held still between
	peck = 0.0,       ## metres the head shoots forward at each step, to be left behind again
	limp = 0.0,       ## how much the right knee is spared. 0.3 shows
	loose = 0.0,      ## how long the body goes on swinging after a stop: 0 to 1
	carved = false,   ## arms that never move, whatever they are given
	waits = "wait",   ## what they do when they are to wait: any loop
	stands = "",      ## a loop for standing about and waiting alike, instead of `idle` and `waits`
	own = "",         ## the gesture nobody else has. Their reflection does its `own`
	let_down = ["upset", "sigh"],   ## what they do when it is not to be had: the first time, the second, and round
	echo = false,     ## does what the clerk does, a little later
	tires = 0.0,      ## seconds of nothing at all before the chin begins to drop. 0: never
	fidget = 8.0,     ## seconds between small things done for no reason, more or less
	fidgets = ["glance", "shift", "look_down"],   ## which. The first is the favourite of those who are left to themselves
	shelf = ["label", "turn_over", "price", "label", "till", "look_bus"],   ## and in front of a shelf
	eyes = "open",    ## the face when nothing is the matter
	mouth = "shut",
	blink = 4.0,      ## seconds between blinks, more or less. Over 90: never
	front = 0.0,      ## degrees the arms are held out in front, walking or not
	asleep = false,   ## eyes shut whatever happens, and nothing is looked at
	counts = false,   ## one finger goes up and down while they stand
	ticks = 0.0,      ## so many poses a second and no more, as clockwork has. 0: as everybody
}

const WHO := {
	"clerk": {stoop = 3.0, head = 3.0, eyes = "tired", blink = 3.2, fidget = 9.0, fidgets = ["shift", "glance", "yawn", "apron"], tires = 22.0},
	# Light, on its toes, almost in one line; up at the lamps whenever it stands.
	"moth": {stoop = 3.0, shoulders = 4.0, ahead = -7.0, swing = 0.55, tall = 0.9, stride = 0.8, bounce = 1.2, wide = -0.03, arms = 5.0, gaze = 19.0, fidget = 5.5, eyes = "wide", stands = "stand_light", own = "hair", waits = "idle", let_down = ["deflate", "upset"], fidgets = ["lamp", "shift", "lamp", "adjust"], shelf = ["label", "lamp", "price"]},
	# Full to the neck: heavy, slow to start, and goes on swinging when it has stopped.
	"reservoir": {stoop = 8.0, head = 5.0, ahead = 2.0, swing = 0.8, tall = -0.6, waddle = 5.0, sway = 1.6, loose = 0.75, tempo = 0.9, stride = 0.94, wide = 0.02, arms = 6.0, fidget = 8.0, eyes = "half", blink = 5.5, stands = "stand_full", own = "belly", let_down = ["sigh", "deflate"], fidgets = ["look_down", "shift", "glance", "yawn", "sigh"], shelf = ["price", "turn_over", "glance"]},
	# Small, tight and quick: shoulders by the ears, arms like handles.
	"beetroot": {stoop = -2.0, shoulders = 9.0, ahead = -7.0, swing = 0.3, tall = 0.5, stride = 0.76, bounce = 1.3, tempo = 1.15, waddle = 3.5, wide = 0.02, arms = 12.0, fidget = 2.6, eyes = "wide", mouth = "wobble", blink = 1.8, stands = "stand_small", own = "bask", let_down = ["huff", "upset"], waits = "idle", fidgets = ["glance", "shiver", "glance", "look_round", "till"], shelf = ["glance", "label", "price", "glance"]},
	# Chest out, sleeves that only hang there, and a head with plans of its own.
	"pigeons": {stoop = 1.0, head = -3.0, ahead = -9.0, swing = 0.35, tall = 0.4, stride = 0.78, bounce = 1.1, waddle = 3.0, arms = 6.0, notch = 14.0, peck = 0.11, waits = "idle", fidget = 6.0, blink = 6.0, stands = "stand_perch", own = "ruffle", let_down = ["huff", "ruffle"], fidgets = ["shift", "glance", "look_down"], shelf = ["price", "turn_over", "look_down"]},
	# The biggest: leans back, legs wide apart, in no hurry, one bad knee.
	"frost": {stoop = -4.0, head = -4.0, ahead = -11.0, swing = 1.15, tall = 0.9, stride = 0.9, tempo = 0.9, bounce = 0.8, waddle = 2.5, limp = 0.3, wide = 0.07, arms = 9.0, waits = "idle", fidget = 11.0, eyes = "half", mouth = "small_smile", blink = 5.0, stands = "stand_wide", own = "side", let_down = ["shrug", "sigh"], fidgets = ["glance", "shift", "watch", "sigh"], shelf = ["turn_over", "label", "till"]},
	# A column that somebody walks from one foot to the other.
	"statue": {stoop = -4.0, head = -2.0, ahead = -13.0, tall = 1.0, waddle = 6.0, bounce = 0.4, stride = 0.94, tempo = 0.78, wide = -0.03, carved = true, waits = "idle", fidget = 16.0, blink = 9.0, stands = "stand_still", own = "profile", let_down = ["profile", "deflate"], fidgets = ["glance"], shelf = ["glance", "till"]},
	# Bent under the hump, arms kept in where nobody will remark on them, the quickest of them all.
	"fossil": {stoop = 15.0, head = 3.0, ahead = 5.0, swing = 0.35, tall = -0.5, stride = 0.95, bounce = 1.4, waddle = 2.0, tempo = 1.08, fidget = 4.0, eyes = "half", stands = "stand_kept", own = "card", let_down = ["shrug", "upset"], fidgets = ["glance", "adjust", "look_down", "look_round"], shelf = ["label", "price", "label"]},
	# Hears music. Tireless.
	"signal": {stoop = 4.0, head = 5.0, ahead = -4.0, swing = 1.3, tall = 0.3, bounce = 1.6, sway = 2.2, fidget = 5.0, eyes = "half", blink = 3.0, stands = "stand_beat", own = "tune", let_down = ["shrug", "tune"], fidgets = ["nod", "nod", "glance", "look_bus"], shelf = ["label", "nod", "turn_over"]},
	# Forty-one years in service: bent, slow off the mark, a roll in the bends. His chest will not turn over.
	"cardigan": {stoop = 10.0, head = 5.0, shoulders = 2.0, ahead = 3.0, swing = 0.45, tall = -0.5, stride = 0.82, tempo = 0.84, waddle = 3.5, sway = 0.9, loose = 0.45, bounce = 0.7, arms = 3.0, fidget = 7.0, eyes = "tired", mouth = "small_smile", blink = 5.0, tires = 18.0, own = "cough", let_down = ["deflate", "sigh"], fidgets = ["look_down", "shift", "glance", "adjust"], shelf = ["label", "label", "price", "glance"]},
	# As upright as anybody can be, still, and looks at everything from one end to the other.
	"taps": {stoop = -5.0, head = -3.0, ahead = -12.0, swing = 0.4, tall = 1.0, stride = 0.9, tempo = 0.9, bounce = 0.5, waddle = 1.5, wide = -0.02, fidget = 9.0, blink = 7.0, waits = "idle", own = "sweep", let_down = ["deflate", "sweep"], fidgets = ["glance", "look_bus", "glance", "shift"], shelf = ["glance", "price", "look_bus"]},
	# Thin, light, never quite standing on the floor; smooths down what has been folded.
	"anyone": {stoop = 1.0, head = 4.0, shoulders = 5.0, ahead = -2.0, swing = 0.7, tall = 0.4, stride = 0.86, tempo = 1.06, bounce = 1.3, sway = 1.8, wide = -0.02, fidget = 4.5, eyes = "wide", blink = 3.0, waits = "worry", own = "smooth", let_down = ["upset", "deflate"], fidgets = ["look_round", "glance", "look_down", "watch"], shelf = ["look_down", "label", "look_round", "price"]},
	# ---- who comes later on
	# Arms out, a little to one side, a little to the other. Somebody else is doing the walking.
	"sleeper": {front = 58.0, asleep = true, stoop = -1.0, head = 9.0, swing = 0.0, tall = 0.2, stride = 0.74, tempo = 0.72, bounce = 0.7, waddle = 2.5, sway = 3.2, loose = 0.5, mouth = "o", blink = 99.0, waits = "idle", stands = "idle", own = "yawn", let_down = ["sigh", "deflate"], fidget = 15.0, fidgets = ["shift", "yawn", "shift"], shelf = ["shift"]},
	# As if there were a ribbon to be cut. Everything is looked at once, from a distance, and counted.
	"vampire": {counts = true, stoop = -6.0, head = -4.0, ahead = -13.0, swing = 0.2, tall = 1.0, stride = 0.92, tempo = 0.74, bounce = 0.4, wide = -0.02, blink = 12.0, eyes = "half", mouth = "small_smile", waits = "idle", stands = "stand_kept", own = "coins", let_down = ["sigh", "shrug"], fidget = 12.0, fidgets = ["glance", "shift", "look_round"], shelf = ["label", "price", "glance"]},
	# Warm, and trying not to be.
	"wax": {stoop = -2.0, head = 2.0, shoulders = 3.0, ahead = -8.0, swing = 0.35, tall = 0.7, stride = 0.84, tempo = 0.8, bounce = 0.5, waddle = 2.0, sway = 0.8, arms = 4.0, blink = 8.0, eyes = "half", waits = "idle", own = "neck", let_down = ["deflate", "sigh"], fidget = 8.0, fidgets = ["lamp", "shift", "look_down", "adjust"], shelf = ["price", "glance"]},
	# Looks over its shoulder a great deal, which for it is straight ahead.
	"backwards": {stoop = 2.0, swing = 0.8, tall = 0.1, stride = 0.84, waits = "idle", own = "look_round", let_down = ["shrug", "huff"], fidget = 6.0, fidgets = ["look_round", "glance", "shift", "watch"], shelf = ["price", "look_round"]},
	# Bent a little, for the seams. The sleeves are never quite still.
	"tailor": {stoop = 7.0, head = 6.0, shoulders = 6.0, ahead = -4.0, swing = 0.3, tall = 0.1, stride = 0.76, tempo = 1.14, bounce = 1.2, arms = 12.0, blink = 9.0, eyes = "half", mouth = "small_smile", waits = "idle", stands = "stand_small", own = "smooth", let_down = ["huff", "upset"], fidget = 3.6, fidgets = ["adjust", "glance", "look_down", "smooth"], shelf = ["turn_over", "label", "turn_over", "price"]},
	# Seven positions a second, all of them correct.
	"windup": {ticks = 7.0, stoop = -2.0, swing = 0.9, tall = 1.0, stride = 0.72, bounce = 0.5, waddle = 4.0, arms = 9.0, blink = 99.0, eyes = "wide", mouth = "small_smile", ahead = -11.0, waits = "idle", stands = "idle", own = "nod", let_down = ["deflate", "shrug"], fidget = 7.0, fidgets = ["glance", "nod", "glance"], shelf = ["glance", "price"]},
	# As you do, a little later.
	"ditto": {stoop = 3.0, head = 3.0, tall = 0.2, fidget = 9.0, eyes = "open", blink = 3.2, waits = "idle", own = "apron", echo = true, let_down = ["shrug", "shrug"], fidgets = ["shift", "glance", "yawn"], shelf = ["turn_over", "turn_over", "price", "price"]},
}

## The strangers, by the number of their face. Each of them has a habit too; it only says that they are tired, cold or broke.
const SOMEBODY := [
	{own = "back", let_down = ["sigh", "deflate"], stoop = 6.0, head = 4.0, swing = 0.8, tall = -0.3, fidget = 9.0, fidgets = ["look_down", "shift", "yawn", "sigh"], shelf = ["price", "label", "price"]},
	{own = "pockets", let_down = ["huff", "watch"], head = -2.0, ahead = -7.0, swing = 1.15, tall = 0.8, stride = 0.92, waits = "tap", fidget = 6.0, fidgets = ["glance", "look_bus", "watch", "till"], shelf = ["price", "till", "label"]},
	{own = "warm", let_down = ["deflate", "sigh"], stoop = 11.0, head = 2.0, swing = 0.5, tall = -0.6, stride = 0.8, tempo = 0.88, waddle = 2.5, fidget = 10.0, fidgets = ["yawn", "shift", "look_down", "sigh"], eyes = "half", tires = 16.0, shelf = ["label", "label", "turn_over"]},
	{own = "rock", let_down = ["shrug", "look_bus"], stoop = 2.0, ahead = 3.0, swing = 1.35, bounce = 1.4, tempo = 1.08, waits = "idle", fidget = 5.0, fidgets = ["look_bus", "glance", "nod", "shift"], shelf = ["turn_over", "look_bus", "price"]},
	{own = "nails", let_down = ["upset", "worry"], stoop = 4.0, shoulders = 7.0, swing = 0.4, tall = 0.3, stride = 0.84, tempo = 1.05, waits = "worry", fidget = 5.0, fidgets = ["glance", "look_round", "watch"], shelf = ["label", "glance", "price", "look_bus"]},
	{own = "hitch", let_down = ["huff", "shrug"], stoop = -3.0, ahead = -9.0, swing = 0.9, tall = 0.6, waddle = 4.5, wide = 0.03, arms = 9.0, tempo = 0.95, waits = "idle", fidget = 10.0, fidgets = ["adjust", "glance", "look_down", "till"]},
	{own = "neck", let_down = ["sigh", "neck"], stoop = 7.0, head = 8.0, ahead = 2.0, swing = 0.6, stride = 1.05, tempo = 0.92, fidget = 8.0, fidgets = ["look_down", "watch", "shift", "sigh", "yawn"], eyes = "tired", tires = 20.0, shelf = ["price", "turn_over"]},
	{own = "coins", let_down = ["shrug", "coins"], stoop = 1.0, ahead = -3.0, swing = 1.1, tall = 0.5, stride = 0.95, bounce = 1.1, fidget = 7.0, fidgets = ["watch", "glance", "shift", "nod", "adjust"], shelf = ["turn_over", "label", "till"]},
]


static func of(id: String) -> Dictionary:
	# moth_2 and fossil_shirt walk like the moth and the fossil.
	var own: Dictionary = WHO.get(id.get_slice("_", 0), {})
	if own.is_empty() and id.begins_with("person"):
		own = SOMEBODY[(maxi(1, id.get_slice("_", 1).to_int()) - 1) % SOMEBODY.size()]
	return PLAIN.merged(own, true)


## Degrees the arms are kept off a body that is mostly foam.
const SUITS := {"costume_moth": 10.0, "costume_reservoir": 7.0, "costume_beetroot": 22.0, "costume_pigeons": 20.0, "costume_frost": 16.0,
	"costume_statue": 14.0, "costume_fossil": 6.0, "costume_signal": 9.0, "costume_wax": 7.0, "costume_tailor": 9.0, "costume_windup": 9.0, "costume_vampire": 0.0}


## Somebody in something they have made themselves: their own walk, as far as it lets them.
static func in_costume(id: String, who: Dictionary) -> Dictionary:
	var m := who.duplicate()
	m.arms = maxf(m.arms, SUITS.get(id, 10.0))
	return m


## What a mood does to the way anybody stands, and to the face.
const MOODS := {
	neutral = {chest = 0.0, head = 0.0, shoulders = 0.0, eyes = "", mouth = ""},
	happy = {chest = -4.0, head = -6.0, shoulders = 0.0, eyes = "open", mouth = "smile"},
	upset = {chest = 8.0, head = 11.0, shoulders = -4.0, eyes = "sad", mouth = "frown"},
	worried = {chest = 3.0, head = 1.0, shoulders = 9.0, eyes = "sad", mouth = "wobble"},
}
