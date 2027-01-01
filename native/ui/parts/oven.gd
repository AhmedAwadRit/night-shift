class_name UiOven
extends Control
## The microwave, as far as it is to be read: what is printed on the box you took out of the freezer, and below it what
## the oven shows. The box stays in sight while you press the buttons, so that nobody has to keep a number in their head.

const GREEN := Color("#b9f2cf")
const DIM := Color("#7cc49e")
const CARTON := Color("#2f6b4f")
const W := 74

var lamps := UiLamps.new(W, 27, Color("#0b1b14"))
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
	size = Vector2(lamps.size.x + 16.0, lamps.position.y + lamps.size.y + 8.0).ceil()
	custom_minimum_size = size
	queue_redraw()


## How high the piece of the box is.
func _box() -> float:
	return _band() + 11.0 + Ui.face("strong").line + Ui.face("label").line


func _band() -> float:
	return Ui.face("tiny").cap + 9.0


## `dish` is what the box in your hand, or under it, says it is; `prep` the oven.
func show_(prep: MealPrep, dish: String) -> void:
	if dish != _dish:
		_dish = dish
		queue_redraw()
	var left := prep.screen()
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


func _draw() -> void:
	var h := _box()
	var w := size.x
	# The side of the carton with the printing on it.
	draw_rect(Rect2(2, 3, w, h), Color(Ui.NIGHT, 0.4))
	draw_rect(Rect2(0, 0, w, h), Ui.INK)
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
