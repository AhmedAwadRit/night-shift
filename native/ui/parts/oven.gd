class_name UiOven
extends Control
## The microwave, as far as it is to be read: what is printed on the box you took out of the freezer, and below it what
## the oven shows. The box stays in sight while you press the buttons, so that nobody has to keep a number in their head.

const GREEN := Color("#b9f2cf")
const DIM := Color("#7cc49e")
const CARTON := Color("#2f6b4f")
const W := 74

var lamps := UiLamps.new(W, 27, Color("#0b1b14"))
## What is stuck to the door of the one on the counter: {name, secs} for each thing that goes in there.
var _list: Array[Dictionary] = []
var _dish := ""
var _was := ""


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	add_child(lamps)


func _ready() -> void:
	refit()


func refit() -> void:
	lamps.fit()
	lamps.position = Vector2(8, _box() + 10.0)
	size = Vector2(maxf(lamps.size.x + 16.0, _list_wide()), lamps.position.y + lamps.size.y + 8.0).ceil()
	custom_minimum_size = size
	queue_redraw()


## How high the piece of the box is.
func _box() -> float:
	if _list:
		return _band() + 9.0 + _list.size() * (Ui.face("label").line + 1.0)
	return _band() + 11.0 + Ui.face("strong").line + Ui.face("label").line


func _list_wide() -> float:
	var out := 0.0
	for o in _list:
		out = maxf(out, Ui.face("label").wide(o.name) + 12.0 + Ui.face("label").wide(MealPrep.clock(o.secs)) + 14.0)
	return out


func _band() -> float:
	return Ui.face("tiny").cap + 9.0


## `dish` is what the box in your hand, or under it, says it is; `prep` the oven.
func show_(prep: Prep, dish: String) -> void:
	if prep is WarmPrep:
		_show_warm(prep)
		return
	if dish != _dish:
		_dish = dish
		queue_redraw()
	var left: String = (prep as MealPrep).screen()
	var heat: String = MealPrep.WORDS[prep.made.power]
	var k: float = prep.made.ran / prep.made.set if prep.made.on and prep.made.set else 1.0 if prep.made.rang else 0.0
	var on := roundi(k * (W - 2))
	var key := "%s|%s|%d|%s" % [left, heat, on, prep.made.in]
	if key == _was:
		return
	_was = key
	lamps.clear()
	lamps.write("Ready" if prep.made.rang else heat, 1, 1, GREEN if prep.made.rang else DIM)
	var figures := "0:00" if prep.made.rang else left
	lamps.write_big(figures, W - 1 - UiLamps.big_wide(figures), 9, GREEN if prep.made.set or prep.made.rang else DIM)
	lamps.bar(1, 24, on, 2, GREEN)
	lamps.turn(true)


func _show_warm(prep: WarmPrep) -> void:
	if not _list:
		for id: String in Data.WARM.secs:
			_list.append({"name": Data.PRODUCTS[id].name, "secs": Data.WARM.secs[id]})
		refit()
	var left := prep.screen()
	var on := roundi(prep.along() * (W - 2))
	var key := "%s|%d|%s|%s" % [left, on, prep.made.rang, prep.made.on]
	if key == _was:
		return
	_was = key
	lamps.clear()
	lamps.write("Ready" if prep.made.rang else "ON" if prep.made.on else "TIME", 1, 1, GREEN if prep.made.rang else DIM)
	lamps.write_big(left, W - 1 - UiLamps.big_wide(left), 9, GREEN if prep.made.set or prep.made.rang else DIM)
	lamps.bar(1, 24, on, 2, GREEN)
	lamps.turn(true)


func _draw() -> void:
	var h := _box()
	var w := size.x
	# The side of the carton with the printing on it.
	draw_rect(Rect2(2, 3, w, h), Color(Ui.NIGHT, 0.4))
	draw_rect(Rect2(0, 0, w, h), Ui.INK)
	if _list:
		_draw_list(h, w)
		Ui.nine(self, "case_till", Rect2(0, h + 4.0, w, size.y - h - 4.0))
		return
	draw_rect(Rect2(1, 1, w - 2, h - 2), CARTON)
	draw_rect(Rect2(1, 1, w - 2, 1), Color("#86c9a0"))
	var y := _band()
	draw_rect(Rect2(5, y, w - 10, h - y - 5.0), Ui.LIGHT)
	Ui.text(self, "tiny", Vector2(6, 5), "On the box", Ui.LIGHT)
	if _dish:
		var d: Dictionary = MealPrep.DISHES[_dish]
		Ui.text(self, "label", Vector2(10, y + 4.0), d.name, Ui.TEXT)
		var says := MealPrep.label(_dish)
		Ui.text(self, Ui.fitting(["strong", "label"] as Array[String], says, w - 20.0), Vector2(10, y + 6.0 + Ui.face("label").line), says, Ui.INK)
	else:
		Ui.text(self, "label", Vector2(10, y + 4.0), "Take one", Ui.SOFT)
	Ui.nine(self, "case_till", Rect2(0, h + 4.0, w, size.y - h - 4.0))


## Odete's note on the door: how long each of them takes.
func _draw_list(h: float, w: float) -> void:
	draw_rect(Rect2(1, 1, w - 2, h - 2), Color("#f4a8bd"))
	Ui.text(self, "tiny", Vector2(7, 5), "On the door", Color("#7a3550"))
	var y := _band() + 3.0
	draw_rect(Rect2(6, y - 3.0, w - 12.0, 1), Color("#c9798f"))
	for o in _list:
		var at := MealPrep.clock(o.secs)
		Ui.text(self, "label", Vector2(7, y + 2.0), o.name, Ui.INK)
		Ui.text(self, "label", Vector2(w - 7.0 - Ui.face("label").wide(at), y + 2.0), at, Ui.INK)
		y += Ui.face("label").line + 1.0
