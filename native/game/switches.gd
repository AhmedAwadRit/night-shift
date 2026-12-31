class_name Switches
extends RefCounted
## What the program was started with, after a lone --. Nobody needs any of it to play.
##
##   --night 14          start in night 14; a bot has played the nights before it, unseen
##   --day 5             start in the day before night 5
##   --fresh             start in the first night of a new game
##   --title             start at the title, as always, even with other switches that would not. With turn, walk,
##                       board, tube or bus after it: that is what goes on there first (modes/title_idle.gd)
##   --seed 4            the luck of the first night
##   --bot decent        novice, decent or expert plays: the night, the receipt, the day, the next night
##   --skill decent      who has played the nights before
##   --fast 8            the clock goes this many times faster
##   --ending stayed     what the bot does about the last bus: stayed or left
##   --nights 15         leave after this many nights, with a line about each
##   --shot x.png        take a picture and leave. .jpg works as well
##   --after 95          … when the night, or whatever is on, is so many seconds old
##   --strip 8x0.5       … not one picture but eight, half a second apart: x_00.png, x_01.png …
##   --until keepsake    … counted from this instead: any event of the rules (incident:moth for one kind of
##                       customer), or title, way_in, day, receipt, reveal, card, note, ending
##   --size 1920x1080    draw this large, whatever the window is
##   --set text_size=2   a setting, for this time only. Again for more of them
##   --device xbox       show its buttons: keys, xbox, playstation or touch
##   --saves DIR         keep games and settings there, not where the player's own are
##   --quiet-window      never seen and never heard, and takes nothing away from anybody
##   --check             prove that it starts, and leave
##
## With any of night, day, fresh or bot nothing is kept, and what the player keeps is not looked at,
## unless --saves says where.

var night := 0
var day := 0
var fresh := false
var title := false
var show := ""
var luck := -1
var bot := ""
var skill := "decent"
var ending := "stayed"
var fast := 1.0
var nights := 0
var shot := ""
var after := -1.0
var until := ""
var strip := 1
var strip_gap := 0.5
var size := Vector2i.ZERO
var set_to := {}
var device := ""
var saves := ""
var quiet := false
var check := false
## Whatever made no sense, to say so.
var odd: Array[String] = []

var _args: PackedStringArray
var _i := 0


func _init(args := PackedStringArray()) -> void:
	_args = args
	while _i < _args.size():
		var a := _args[_i]
		_i += 1
		match a:
			"--night":
				night = int(_next("6"))
			"--day":
				day = int(_next("2"))
			"--fresh":
				fresh = true
			"--title":
				title = true
				show = _next("")
			"--seed":
				luck = int(_next("1"))
			"--bot":
				bot = _next("decent")
			"--skill":
				skill = _next("decent")
			"--ending":
				ending = _next("stayed")
			"--fast":
				fast = maxf(0.1, float(_next("8")))
			"--nights":
				nights = int(_next("1"))
			"--shot":
				shot = _next("shot.png")
			"--after":
				after = float(_next("0"))
			"--strip":
				var by := _next("8x0.5").split("x")
				strip = int(by[0])
				strip_gap = float(by[-1])
			"--until":
				until = _next("")
			"--size":
				var wh := _next("1920x1080").split("x")
				size = Vector2i(int(wh[0]), int(wh[-1]))
			"--set":
				var kv := _next("").split("=", true, 1)
				if kv.size() == 2:
					set_to[kv[0]] = _value(kv[1])
			"--device":
				device = _next("keys")
			"--saves":
				saves = _next("")
			"--quiet-window":
				quiet = true
			"--check":
				check = true
			_:
				odd.append(a)


func _next(otherwise: String) -> String:
	if _i < _args.size() and not _args[_i].begins_with("--"):
		_i += 1
		return _args[_i - 1]
	return otherwise


static func _value(s: String) -> Variant:
	if s in ["true", "on", "yes"]:
		return true
	if s in ["false", "off", "no"]:
		return false
	return int(s) if s.is_valid_int() else float(s) if s.is_valid_float() else s


## Whether the player's own games and settings are left alone.
func apart() -> bool:
	return not saves and (night > 0 or day > 0 or fresh or bot != "" or quiet)


static func who(name: String) -> Bot.Skill:
	return {"novice": Bot.NOVICE, "poor": Bot.NOVICE, "expert": Bot.EXPERT, "best": Bot.EXPERT}.get(name, Bot.DECENT)
