class_name GameMode
extends RefCounted
## One part of the game: the title, a night, a day, an ending. App has one of them on at a time.

## What the settings screen calls it, and tests.
var name := ""
var app: App
## Still on. A mode that waited for something looks here before it goes on.
var on := false


func _init(a: App) -> void:
	app = a


## Behind a dark screen or a closed shutter: put everything in place.
func enter() -> void:
	pass


## Once a picture. `real` is the time since the last one, never more than a tenth of a second.
func tick(_real: float) -> void:
	pass


func leave() -> void:
	pass


## The player did something on a screen of the interface.
func heard(_screen: String, _what: String, _d: Dictionary) -> void:
	pass


## A short press on the shop.
func tapped(_at: Vector2) -> void:
	pass


## See Controls.pointed.
func pointed(_what: String, _at: Vector2) -> void:
	pass


## notes or pause, when nothing is open.
func asked(_what: String) -> void:
	pass
