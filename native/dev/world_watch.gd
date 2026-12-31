extends Node
## The program itself, with a line every few seconds about what it is doing, to find out what a night waits for:
##
##   python tools/native/gd.py shot res://dev/world_watch.tscn --fresh --seed 4 --bot decent --fast 40 --nights 3
##
## With --room 1 or 2, and --saves with an empty folder: before the ninth night, in one of the bigger rooms.

var _next := 0.0
var _was := ""


func _ready() -> void:
	var said := OS.get_cmdline_user_args()
	if "--room" in said and "--saves" in said:
		var s := Autoplay.catch_up(Shop.new_save(4), 9, "decent", false)
		s.up["room"] = int(said[said.find("--room") + 1])
		SaveIo.dir = said[said.find("--saves") + 1]
		DirAccess.make_dir_recursive_absolute(SaveIo.dir)
		print("kept: ", SaveIo.write(1, s, 0.0), "  ", SaveIo.problem)
	add_child((load("res://main.tscn") as PackedScene).instantiate())


func _process(dt: float) -> void:
	_next -= dt
	if _next > 0.0:
		return
	_next = 4.0
	var app: App = find_children("*", "App", true, false).front() if find_children("*", "App", true, false) else null
	if not app or not app.mode:
		return
	var top := app.ui.stack.top()
	var now := "%s, changing %s, screens %d %s" % [app.mode.name, app.changing, app.ui.stack.depth(), top.get_script().get_global_name() if top else &"-"]
	if app.mode is NightMode and app.mode.night:
		var n: Night = app.mode.night
		now += ", night %d %.0f s, %s, frozen %s, bus %s %s, gifts %d, bot %s, people %s, tally %s" % [app.save.night, n.t, n.phase, n.frozen, n.bus.i, n.bus.phase, app.director.gifts.size(), app.mode.bot != null, n.guests.map(func(g: Guest) -> String: return "%s:%s" % [g.species, g.state]), app.world.tally()]
	if now != _was:
		print("   ", now)
	_was = now
