class_name BodyManner
# How each one stands and moves, on top of the actions everybody shares. Plain numbers: change
# one, look at it with res://dev/anim.tscn, keep it or not. What is left out is as in PLAIN.
#
# Nothing here may say more than the rules do. Each customer's tell is in src/sim/data/species.ts.

const PLAIN := {
	stoop = 0.0,      ## degrees the back is bent forward; the head comes back up to look ahead
	head = 0.0,       ## degrees the head hangs. Less than nothing: nose in the air
	shoulders = 0.0,  ## degrees they are drawn up
	waddle = 0.0,     ## degrees tipped over whichever foot has the weight, walking
	sway = 0.0,       ## degrees of slow swaying, standing
	bounce = 1.0,     ## up and down in the walk
	stride = 1.0,     ## length of a step against how often. Less than 1 is short and quick
	tempo = 1.0,      ## how fast everything but walking goes
	wide = 0.0,       ## how much further apart the feet are kept
	arms = 0.0,       ## degrees the arms are held off the body
	notch = 0.0,      ## the head turns in jumps of this many degrees, and is held still between
	fidget = 8.0,     ## seconds between small things done for no reason, more or less
	fidgets = ["glance", "shift", "look_down"],   ## which. The first is the favourite
	eyes = "open",    ## the face when nothing is the matter
	mouth = "shut",
	blink = 4.0,      ## seconds between blinks, more or less
}

const WHO := {
	"clerk": {stoop = 3.0, head = 3.0, eyes = "tired", blink = 3.2, fidget = 9.0, fidgets = ["shift", "glance", "yawn"]},
	"moth": {stoop = 5.0, shoulders = 5.0, stride = 0.9, bounce = 1.2, arms = 4.0, fidget = 4.5, fidgets = ["lamp", "lamp", "shift"], eyes = "wide"},
	"reservoir": {stoop = 9.0, head = 5.0, waddle = 2.5, sway = 1.6, tempo = 0.9, arms = 5.0, fidget = 8.0, fidgets = ["look_down", "shift", "glance"], eyes = "half", blink = 5.5},
	"beetroot": {stoop = -2.0, shoulders = 9.0, stride = 0.8, tempo = 1.15, waddle = 2.0, arms = 8.0, fidget = 2.8, fidgets = ["glance", "glance", "shift"], eyes = "wide", mouth = "wobble", blink = 1.8},
	"pigeons": {stoop = 6.0, head = -3.0, stride = 0.85, bounce = 1.5, waddle = 2.0, arms = 6.0, notch = 24.0, fidget = 2.2, fidgets = ["glance", "glance", "shift"], blink = 6.0},
	"frost": {stoop = -3.0, head = -4.0, stride = 1.08, tempo = 0.9, bounce = 0.8, wide = 0.02, arms = 6.0, fidget = 11.0, fidgets = ["glance", "shift"], eyes = "half", mouth = "small_smile", blink = 5.0},
	"statue": {stoop = -4.0, head = -2.0, waddle = 6.5, bounce = 0.6, stride = 0.95, tempo = 0.78, wide = 0.035, arms = 7.0, fidget = 16.0, fidgets = ["shift", "glance"], blink = 9.0},
	"fossil": {stoop = 15.0, head = 2.0, stride = 1.05, bounce = 1.25, waddle = 2.0, tempo = 1.08, notch = 14.0, fidget = 4.0, fidgets = ["glance", "shift", "look_down"], eyes = "half"},
	"signal": {stoop = 6.0, head = 5.0, bounce = 1.3, sway = 2.2, fidget = 5.0, fidgets = ["nod", "nod", "glance"], eyes = "half", blink = 3.0},
}

const SOMEBODY := [
	{stoop = 6.0, head = 4.0, fidget = 9.0, fidgets = ["look_down", "shift"]},
	{stoop = 0.0, head = -2.0, stride = 0.92, fidget = 6.0, fidgets = ["glance", "shift"]},
	{stoop = 10.0, head = 2.0, stride = 0.82, tempo = 0.88, waddle = 1.5, fidget = 10.0, fidgets = ["shift", "look_down"], eyes = "half"},
	{stoop = 2.0, bounce = 1.3, tempo = 1.08, fidget = 4.0, fidgets = ["glance", "nod", "shift"]},
	{stoop = 4.0, shoulders = 7.0, stride = 0.88, tempo = 1.05, fidget = 5.0, fidgets = ["shift", "glance"]},
	{stoop = -2.0, waddle = 3.0, wide = 0.02, arms = 6.0, tempo = 0.95, fidget = 12.0, fidgets = ["glance", "look_down"]},
	{stoop = 7.0, head = 7.0, stride = 1.05, tempo = 0.92, fidget = 8.0, fidgets = ["look_down", "look_down", "shift"], eyes = "tired"},
	{stoop = 1.0, stride = 0.95, bounce = 1.1, fidget = 5.5, fidgets = ["glance", "shift", "nod"]},
]


static func of(id: String) -> Dictionary:
	var own: Dictionary = WHO.get(id, {})
	if own.is_empty() and id.begins_with("person"):
		own = SOMEBODY[(maxi(1, id.get_slice("_", 1).to_int()) - 1) % SOMEBODY.size()]
	return PLAIN.merged(own, true)


## What a mood does to the way anybody stands, and to the face.
const MOODS := {
	neutral = {chest = 0.0, head = 0.0, shoulders = 0.0, eyes = "", mouth = ""},
	happy = {chest = -4.0, head = -6.0, shoulders = 0.0, eyes = "open", mouth = "smile"},
	upset = {chest = 8.0, head = 11.0, shoulders = -4.0, eyes = "sad", mouth = "frown"},
	worried = {chest = 3.0, head = 1.0, shoulders = 9.0, eyes = "sad", mouth = "wobble"},
}
