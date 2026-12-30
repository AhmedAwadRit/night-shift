class_name WorldFx
extends Node3D
## The small things that move about: crumbs, coins, splashes, feathers, steam, and goods in the air.
##
##   world.fx.burst(at, {n = 14, colours = ["#ffe14a", "#fff6c8"], speed = 1.1, up = 2.6, life = 0.6, size = 0.045})
##   world.fx.fly("sandwich", from, to, 0.2, 0.45)

## Turns the confetti down: 1 all of it, 0 none. World.confetti sets it.
var amount := 1.0


## A handful of small cubes out of one point. All of these may be left out: n (how many), colours
## (any of them), speed (sideways), up (to begin with), gravity, life (seconds), size, spread (how
## far from the point they start) and drag.
func burst(at: Vector3, what: Dictionary) -> void:
	pass


## Send one of a product through the air. `to` is a place, or a Callable that gives one, asked every
## frame, for hands that move. `arc` is how high over the straight line. `done` is called when it lands.
func fly(product: String, from: Vector3, to: Variant, seconds := 0.28, arc := 0.5, done := Callable()) -> void:
	pass


## Take everything out of the air.
func clear() -> void:
	pass
