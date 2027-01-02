class_name UiRoot
extends Node
## The whole interface in one node: the night's own things, the screens on top of them, and the shutter over everything.
## The game opens screens by name, hands them data, and listens to one signal.
##
##   var ui := UiRoot.new()
##   add_child(ui)
##   UiSettings.apply(settings)
##   ui.action_pressed.connect(func(screen: String, name: String, data: Dictionary) -> void: ...)
##   ui.hud.open({"night": night, "project": camera_eye.see})       # and ui.hud.visible = true
##   ui.open("receipt", {"result": result, "save": save})
##   ui.close("receipt")
##
## What each screen wants and says is in docs/native/UI_DESIGN_SYSTEM.md, part two.

signal action_pressed(screen: String, name: String, data: Dictionary)
## Something is open on top of the shop, or nothing is any more. The shop stands still while something is.
signal covered(yes: bool)

## By path and not by name, so that this runs before Godot has been told of a new class.
const POINTER := preload("res://ui/core/pointer.gd")
const SCREENS: Dictionary[String, GDScript] = {
	"title": preload("res://ui/screens/title.gd"),
	"things": preload("res://ui/screens/things.gd"),
	"saves": preload("res://ui/screens/cards.gd"),
	"records": preload("res://ui/screens/records.gd"),
	"credits": preload("res://ui/screens/credits.gd"),
	"licences": preload("res://ui/screens/licences.gd"),
	"settings": preload("res://ui/screens/settings.gd"),
	"day": preload("res://ui/screens/day.gd"),
	"who": preload("res://ui/screens/who.gd"),
	"note": preload("res://ui/screens/note.gd"),
	"start": preload("res://ui/screens/start.gd"),
	"receipt": preload("res://ui/screens/receipt.gd"),
	"keepsake": preload("res://ui/screens/keepsake.gd"),
	"manual": preload("res://ui/screens/manual.gd"),
	"ask": preload("res://ui/screens/ask.gd"),
	"lines": preload("res://ui/screens/lines.gd"),
	"unlocked": preload("res://ui/screens/unlocked.gd"),
	"house": preload("res://ui/screens/house.gd"),
	"doomed": preload("res://ui/screens/doomed.gd"),
	"change": preload("res://ui/screens/change.gd"),
	"talk": preload("res://talk/talk_screen.gd"),
	"prep": preload("res://prep/prep_screen.gd"),
	"stockroom": preload("res://ui/screens/stockroom.gd"),
	"supplier": preload("res://ui/screens/supplier.gd"),
}
## These put themselves away. Everything else waits for the game, which may want the dark first.
const CLOSES := {
	"things": ["back"], "saves": ["back"], "records": ["back"], "credits": ["back"], "licences": ["back"], "settings": ["back"], "who": ["back"], "manual": ["back"], "note": ["done"],
	"keepsake": ["taken"], "ask": ["yes", "no"], "change": ["done", "back"], "unlocked": ["done"], "house": ["done"], "start": ["done"],
}
## These lie beside the shop rather than over it: it goes on behind them, slowly.
const BESIDE: Array[String] = ["talk", "prep", "stockroom", "supplier", "change"]
## The rest come with a sound of their own.
const PAPERS: Array[String] = ["things", "saves", "records", "credits", "licences", "settings", "who", "manual", "stockroom"]

var layer := UiLayer.new()
var hud := UiNightHud.new()
var stack := UiStack.new()
var shutter := UiShutter.new()
var _names: Dictionary[UiScreen, String] = {}


func _init() -> void:
	name = "Ui"
	process_mode = PROCESS_MODE_ALWAYS
	hud.visible = false
	add_child(layer)
	for c: Control in [hud, stack, shutter]:
		layer.root.add_child(c)
	hud.action_pressed.connect(func(n: String, d: Dictionary) -> void: action_pressed.emit("night", n, d))
	layer.rescaled.connect(func() -> void: POINTER.put(layer.factor))
	stack.action_pressed.connect(_acted)
	stack.changed.connect(func(depth: int) -> void:
		hud.quiet = depth > 0
		covered.emit(depth > 0))


func _input(e: InputEvent) -> void:
	UiKeys.notice(e)


func open(which: String, d := {}) -> UiScreen:
	var s: UiScreen = SCREENS[which].new()
	_names[s] = which
	if PAPERS.has(which):
		Ui.cue("ui_open")
	stack.push(s, d)
	return s


## The uppermost one of that name, or null.
func screen(which: String) -> UiScreen:
	for i in range(stack.depth() - 1, -1, -1):
		var s := stack.at(i)
		if _names.get(s, "") == which:
			return s
	return null


## Only something open that the shop does not stop for.
func beside() -> bool:
	for i in stack.depth():
		var s := stack.at(i)
		if not BESIDE.has(_names.get(s, "")) and not _read(s):
			return false
	return stack.depth() > 0


## Odete's notes, read while the night goes on: nothing waits for that, and nothing slows down.
func reading() -> bool:
	return stack.depth() == 1 and _read(stack.at(0))


func _read(s: UiScreen) -> bool:
	return _names.get(s, "") == "who" and s.data.get("night") != null


func is_open(which: String) -> bool:
	return screen(which) != null


## Puts away the uppermost one of that name and whatever is on top of it. No name: only the top one.
func close(which := "") -> void:
	if not which:
		stack.pop()
		return
	var s := screen(which)
	while s and stack.has(s):
		stack.pop()
	_names.erase(s)


func clear() -> void:
	stack.clear()
	_names.clear()


func _acted(s: UiScreen, n: String, d: Dictionary) -> void:
	var which: String = _names.get(s, "")
	if (CLOSES.get(which, []) as Array).has(n):
		if PAPERS.has(which):
			Ui.cue("ui_shut")
		_names.erase(s)
		stack.pop(s)
	if which == "credits" and n == "licences":
		# Nothing the game would have to know about.
		open("licences")
	action_pressed.emit(which, n, d)
